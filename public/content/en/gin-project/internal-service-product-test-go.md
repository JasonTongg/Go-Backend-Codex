**What it is for:** tests for the cache in `ProductService`, without PostgreSQL and without a real Redis. They catch mistakes you can't see from outside, like forgetting to clear the cache or losing `singleflight`.

| Test | What it checks |
|---|---|
| `TestGetUsesCache` | the first `Get` is a MISS, the second a HIT, the repository is called only once, and the TTL is between 60 and 66 seconds |
| `TestUpdateForgetsCache` | after `Update`, the next `Get` is a MISS and reads the new name (`Kopi Susu`) |
| `TestNotFoundIsCached` | 3 `Get`s for the missing id 99, the repository is called only once |
| `TestConcurrentMissLoadsOnce` | 20 simultaneous `Get`s for the same product, the repository is called only once |

- **miniredis**: a fake in-memory Redis. `miniredis.RunT(t)` starts it and stops it by itself after the test. `mr.TTL(...)` reads a key's TTL.
- `countingRepo`: the memory repository, wrapped (**embedding**). Every method comes from `repository.NewMemory()`; only `Get` is replaced, to count calls (`atomic.Int64`, safe for many goroutines) and to add a pause (`delay`) so it acts like a slow database.
- `wg.Go` runs 20 goroutines, then `wg.Wait()` waits for all of them.
- `UploadService` is `nil`, because this test uses no images.

Real result in the slides: if `s.forget` is removed from `Update`, the test fails with `after Update: name="Kopi" hit=true`, and if `singleflight` is removed, it fails with `repository called 20 times, want 1 (singleflight)`. See [Testing](#gin--testing).

**In the slides:** created in step 48 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package service_test

import (
	"context"
	"errors"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"github.com/alicebob/miniredis/v2"
	"github.com/redis/go-redis/v9"

	"toko/internal/config"
	"toko/internal/model"
	"toko/internal/repository"
	"toko/internal/service"
)

// countingRepo: a memory repository that counts how many times Get is called.
// Embedding: every other method comes from the memory repository as is.
type countingRepo struct {
	repository.ProductRepository
	gets  atomic.Int64
	delay time.Duration // pretend the database is slow
}

func (r *countingRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.gets.Add(1)
	time.Sleep(r.delay)
	return r.ProductRepository.Get(ctx, id)
}

// newService: a ProductService with a fake in-memory Redis (miniredis) and a counting repository
func newService(t *testing.T) (*service.ProductService, *countingRepo, *miniredis.Miniredis) {
	mr := miniredis.RunT(t) // fake Redis, stops by itself after the test
	rdb := redis.NewClient(&redis.Options{Addr: mr.Addr()})
	repo := &countingRepo{ProductRepository: repository.NewMemory()}
	cfg := config.CacheConfig{TTL: time.Minute, NegativeTTL: 10 * time.Second}
	return service.NewProductService(repo, rdb, cfg, nil), repo, mr // uploads are not used here
}

func TestGetUsesCache(t *testing.T) {
	svc, repo, mr := newService(t)
	ctx := context.Background()

	if _, hit, err := svc.Get(ctx, 1); err != nil || hit {
		t.Fatalf("first Get: hit=%v err=%v, want MISS", hit, err)
	}
	if _, hit, err := svc.Get(ctx, 1); err != nil || !hit {
		t.Fatalf("second Get: hit=%v err=%v, want HIT", hit, err)
	}
	if n := repo.gets.Load(); n != 1 {
		t.Errorf("repository called %d times, want 1", n)
	}
	// TTL 60 seconds + up to 10% random
	if ttl := mr.TTL("toko:product:v2:1"); ttl < time.Minute || ttl >= 66*time.Second {
		t.Errorf("TTL = %s, want between 60s and 66s", ttl)
	}
}

func TestUpdateForgetsCache(t *testing.T) {
	svc, _, _ := newService(t)
	ctx := context.Background()

	svc.Get(ctx, 1) // now Kopi is in the cache
	if _, err := svc.Update(ctx, 1, model.ProductInput{Name: "Kopi Susu", Price: 25000}); err != nil {
		t.Fatal(err)
	}
	p, hit, err := svc.Get(ctx, 1)
	if err != nil || hit || p.Name != "Kopi Susu" {
		t.Errorf("after Update: name=%q hit=%v err=%v, want fresh Kopi Susu", p.Name, hit, err)
	}
}

func TestNotFoundIsCached(t *testing.T) {
	svc, repo, _ := newService(t)
	ctx := context.Background()

	for range 3 {
		if _, _, err := svc.Get(ctx, 99); !errors.Is(err, model.ErrNotFound) {
			t.Fatalf("err = %v, want ErrNotFound", err)
		}
	}
	if n := repo.gets.Load(); n != 1 {
		t.Errorf("repository called %d times, want 1", n)
	}
}

func TestConcurrentMissLoadsOnce(t *testing.T) {
	svc, repo, _ := newService(t)
	repo.delay = 50 * time.Millisecond

	var wg sync.WaitGroup
	for range 20 { // 20 simultaneous requests for the same product
		wg.Go(func() {
			if _, _, err := svc.Get(context.Background(), 1); err != nil {
				t.Error(err)
			}
		})
	}
	wg.Wait()
	if n := repo.gets.Load(); n != 1 {
		t.Errorf("repository called %d times, want 1 (singleflight)", n)
	}
}
```
