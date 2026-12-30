**What it is for:** the business rules for products: list, get one (with a Redis cache), create, update, delete, and attach an image. The service knows nothing about HTTP or Gin; it only calls the repository, Redis, and `UploadService`.

- `List` is not cached: it goes straight to the repository with `q`, `after_id`, and `limit` (keyset pagination).
- `Get` uses the **cache-aside** pattern with the key `toko:product:v2:<id>`. The second value, `hit`, is used by the handler for the `X-Cache` header.
- The value `"-"` means "looked up before, and it really does not exist" (a **negative cache**). For `cache.negative_ttl` (10 seconds), that id is answered with `ErrNotFound` without going to the database.
- On a MISS, `singleflight` merges simultaneous requests: for one id, `load` runs only **once**, and the others wait for its result.
- `context.WithoutCancel`: if the first request is canceled, the other requests waiting on it still get a result. A request that is itself canceled leaves through `ctx.Done()`.
- The key has the prefix `toko:` and a version. The version went from `v1` to `v2` when `Product` got `image_url`, so old cache entries are no longer read.
- `ttl()` = `cache.ttl` (60 seconds) plus up to 10% random, so keys created at the same time don't all expire in the same second.
- `Create`, `Update`, `Delete`, and `SetImage` change the database **first**, then remove the cache entry with `forget`. In `Create`, `forget` drops the "does not exist" mark for the id that was just used.
- `SetImage`: check the product exists, save the file through `UploadService` (the same checks as `POST /images`), then store its address. If the database fails, the new file is removed; if it succeeds, the old image is deleted.
- A Redis problem does not make the request fail: the error is logged through `logging.From(ctx)` (so it carries the `request_id`), and the data still comes from the database.

```anim
{
  "title": "Get and Update in ProductService",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database", "sub": "through `s.repo`"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "id": "get1", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "miss", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "id": "read", "label": "one `load`"},
    {"from": "db", "to": "svc", "id": "back", "label": "product", "dashed": true},
    {"from": "svc", "to": "redis", "id": "set", "label": "store, 60-66 s"},
    {"from": "svc", "to": "redis", "id": "get2", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "hit", "label": "HIT", "dashed": true},
    {"from": "svc", "to": "redis", "id": "neg", "label": "store \"-\", 10 s"},
    {"from": "svc", "to": "db", "id": "upd", "label": "`s.repo.Update`"},
    {"from": "svc", "to": "redis", "id": "del", "label": "delete key"}
  ],
  "steps": [
    {"nodes": ["svc", "redis"], "edges": ["get1"], "token": {"edge": "get1", "label": "key"}, "text": "`Get` checks Redis first with the key `toko:product:v2:<id>`."},
    {"nodes": ["redis", "svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "The key isn't there yet (`redis.Nil`), so it's a MISS. If Redis has a problem, the service also goes on to the database."},
    {"nodes": ["svc", "db"], "edges": ["read", "back"], "token": {"edge": "back", "label": "product"}, "text": "Through `singleflight`, only one `load` reads the database, even when many requests for the same id arrive at once."},
    {"nodes": ["svc", "redis"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "The product is stored in Redis as JSON for 60 seconds plus up to 10% random, then returned with `hit = false`."},
    {"nodes": ["svc", "redis"], "edges": ["get2", "hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "The next request: the key is there (HIT), and the product is returned right away with `hit = true`, without the database."},
    {"nodes": ["svc", "redis"], "edges": ["neg"], "token": {"edge": "neg", "label": "-"}, "text": "If the database answers \"not found\", what is stored is the mark `\"-\"` for 10 seconds. That id stops hitting the database over and over."},
    {"nodes": ["svc", "db"], "edges": ["upd"], "token": {"edge": "upd", "label": "new"}, "text": "On `Update` (also `Create`, `Delete`, `SetImage`), the service changes the database first."},
    {"nodes": ["svc", "redis"], "edges": ["del"], "token": {"edge": "del", "label": "key"}, "text": "Once that succeeds, `forget` deletes the key, so the next `GET` is a MISS again and reads the new data."}
  ]
}
```

Real result in the slides: 100 simultaneous requests for the same product ran only 1 database query (step 20). Examples with curl are in [docs/curl.md](#gin-project--docs-curl-md). See [Cache-Aside in Go](#caching--cache-aside), [Key & TTL Design](#caching--key-ttl), [Stampede, Penetration & Avalanche](#caching--masalah-klasik), and [Invalidation](#caching--invalidasi).

**In the slides:** created in step 7, the Redis cache in step 16, versioned keys and random TTLs in step 18, the negative cache in step 19, `singleflight` in step 20, logging through the context in step 23, then `SetImage` in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package service

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"math/rand/v2"
	"mime/multipart"
	"path"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
	"golang.org/x/sync/singleflight"

	"toko/internal/config"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo    repository.ProductRepository
	cache   *redis.Client
	cfg     config.CacheConfig
	group   singleflight.Group // merges simultaneous MISSes for the same key
	uploads *UploadService     // stores product images
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig, uploads *UploadService) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg, uploads: uploads}
}

// notFound: the cache value for a product that does not exist
const notFound = "-"

// cacheKey: app prefix + version of the data shape. When the Product struct changes,
// bump v1 to v2, so old cache entries are no longer read.
// v2: Product now has image_url.
func cacheKey(id int64) string {
	return fmt.Sprintf("toko:product:v2:%d", id)
}

// ttl: the TTL from config plus up to 10% random, so keys created
// at the same time do not expire in the same second.
func (s *ProductService) ttl() time.Duration {
	return s.cfg.TTL + rand.N(s.cfg.TTL/10)
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.AfterID, q.Limit)
}

// Get uses the cache-aside pattern: check Redis first, and only on a miss go to the database.
// hit is true when the data came from Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		if string(b) == notFound { // looked up before, and it really does not exist
			return model.Product{}, true, model.ErrNotFound
		}
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		// Redis has a problem: log it, then still serve from the database
		logging.From(ctx).Warn("cache get failed", "key", key, "error", err)
	}

	// MISS: other requests for the same id wait for this ONE query only
	ch := s.group.DoChan(key, func() (any, error) {
		// WithoutCancel: if the first request is canceled, the ones waiting still get a result
		return s.load(context.WithoutCancel(ctx), key, id)
	})
	select {
	case res := <-ch:
		if res.Err != nil {
			return model.Product{}, false, res.Err
		}
		return res.Val.(model.Product), false, nil
	case <-ctx.Done(): // this request itself was canceled or ran out of time
		return model.Product{}, false, ctx.Err()
	}
}

// load reads from the database, then stores it in Redis.
// Through singleflight, load runs only once for many simultaneous requests.
func (s *ProductService) load(ctx context.Context, key string, id int64) (model.Product, error) {
	p, err := s.repo.Get(ctx, id)
	if errors.Is(err, model.ErrNotFound) {
		// store a short "does not exist" mark, so the same id stops going to the database
		s.save(ctx, key, notFound, s.cfg.NegativeTTL)
		return model.Product{}, err
	}
	if err != nil {
		return model.Product{}, err
	}
	if b, err := json.Marshal(p); err == nil {
		s.save(ctx, key, b, s.ttl())
	}
	return p, nil
}

// save stores into Redis. On failure just log it: the cache only speeds things up.
func (s *ProductService) save(ctx context.Context, key string, value any, ttl time.Duration) {
	if err := s.cache.Set(ctx, key, value, ttl).Err(); err != nil {
		logging.From(ctx).Warn("cache set failed", "key", key, "error", err)
	}
}

// forget deletes the cache so the next GET reads fresh data
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		logging.From(ctx).Warn("cache delete failed", "id", id, "error", err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, p.ID) // delete the "does not exist" mark for this id, if it was looked up before
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.forget(ctx, id)
	return nil
}

// SetImage saves a new image, then attaches it to the product. The old image is deleted.
func (s *ProductService) SetImage(ctx context.Context, id int64, file *multipart.FileHeader) (model.Product, error) {
	// check the product first, before any file is saved
	old, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, err
	}
	names, err := s.uploads.Save([]*multipart.FileHeader{file}) // the same checks as POST /images
	if err != nil {
		return model.Product{}, err
	}
	p, err := s.repo.UpdateImage(ctx, id, "/uploads/"+names[0])
	if err != nil {
		s.uploads.Remove(names) // the database failed: the new file is unused, remove it
		return model.Product{}, err
	}
	if old.ImageURL != "" {
		s.uploads.Remove([]string{path.Base(old.ImageURL)}) // the old image is no longer used
	}
	s.forget(ctx, id)
	return p, nil
}
```
