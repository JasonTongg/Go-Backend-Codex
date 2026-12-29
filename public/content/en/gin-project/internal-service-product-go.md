**What it is for:** the business rules for products. The service knows nothing about HTTP or Gin; it only calls the repository and Redis.

- `Create` and `Update` remove spaces at the start and end of the name (`strings.TrimSpace`): `"  Teh  "` is stored as `"Teh"`.
- `List` is not cached: it goes straight to the repository.
- `Get` uses the **cache-aside** pattern: check Redis first with the key `product:<id>`. If it is not there (a MISS), read the database and store the result in Redis for `cache.ttl` (60 seconds). The second value, `hit`, is used by the handler for the `X-Cache` header.
- `Update` and `Delete` change the database **first**, then delete the cache with `forget`, so the next `GET` reads the new data.
- A Redis problem doesn't make the request fail: the error is logged and the data still comes from the database. `redis.Nil` means the key isn't there yet, which is normal.

```anim
{
  "title": "Cache-aside in ProductService: a MISS, a HIT, then an update",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database", "sub": "through `s.repo`"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "id": "get1", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "miss", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "id": "read", "label": "`s.repo.Get`"},
    {"from": "db", "to": "svc", "label": "product", "dashed": true},
    {"from": "svc", "to": "redis", "id": "set", "label": "store, TTL 60 s"},
    {"from": "svc", "to": "redis", "id": "get2", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "hit", "label": "HIT", "dashed": true},
    {"from": "svc", "to": "db", "id": "upd", "label": "`s.repo.Update`"},
    {"from": "svc", "to": "redis", "id": "del", "label": "delete key"}
  ],
  "steps": [
    {"nodes": ["svc", "redis"], "edges": ["get1"], "token": {"edge": "get1", "label": "key"}, "text": "`Get` checks Redis first with the key `product:<id>`."},
    {"nodes": ["redis", "svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "The key isn't there yet (`redis.Nil`), so it's a MISS. If Redis has a problem, the service also goes on to the database."},
    {"nodes": ["svc", "db"], "edges": ["read", "db>svc"], "token": {"edge": "db>svc", "label": "product"}, "text": "The service reads the product from the database through `s.repo.Get`."},
    {"nodes": ["svc", "redis"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "The product is stored in Redis as JSON for 60 seconds, then returned with `hit = false`."},
    {"nodes": ["svc", "redis"], "edges": ["get2", "hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "The next request: the key is there (a HIT), so the product is returned right away with `hit = true`, without the database."},
    {"nodes": ["svc", "db"], "edges": ["upd"], "token": {"edge": "upd", "label": "new"}, "text": "On `Update` (and `Delete`), the service changes the database first."},
    {"nodes": ["svc", "redis"], "edges": ["del"], "token": {"edge": "del", "label": "key"}, "text": "After that succeeds, `forget` deletes the key, so the next `GET` is a MISS again and reads the new data."}
  ]
}
```

Real results: the first `GET /products/1` answers `X-Cache: MISS`, the second `X-Cache: HIT`, and after `PUT /products/1` it is `MISS` again ([docs/curl.md](#gin-project--docs-curl-md)). See [Cache-Aside in Go](#caching--cache-aside) and [Invalidation](#caching--invalidasi).

**In the slides:** created in step 7, the Redis cache added in step 11 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package service

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"strings"

	"github.com/redis/go-redis/v9"

	"toko/internal/config"
	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo  repository.ProductRepository
	cache *redis.Client
	cfg   config.CacheConfig
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg}
}

func cacheKey(id int64) string {
	return fmt.Sprintf("product:%d", id)
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.Limit)
}

// Get uses the cache-aside pattern: check Redis first, and only on a miss go to the database.
// hit is true when the data came from Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		log.Printf("cache get %s: %v", key, err) // Redis is in trouble: still serve from the database
	}

	p, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, false, err
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.cfg.TTL).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return p, false, nil
}

// forget deletes the cache so the next GET reads fresh data
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		log.Printf("cache del %d: %v", id, err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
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
```
