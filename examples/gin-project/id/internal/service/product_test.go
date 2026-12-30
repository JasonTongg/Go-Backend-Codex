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

// countingRepo: repository memori yang menghitung berapa kali Get dipanggil.
// Embedding: semua method lain diambil dari repository memori apa adanya.
type countingRepo struct {
	repository.ProductRepository
	gets  atomic.Int64
	delay time.Duration // pura-pura database lambat
}

func (r *countingRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.gets.Add(1)
	time.Sleep(r.delay)
	return r.ProductRepository.Get(ctx, id)
}

// newService: ProductService dengan Redis palsu di memori (miniredis) dan repository yang dihitung
func newService(t *testing.T) (*service.ProductService, *countingRepo, *miniredis.Miniredis) {
	mr := miniredis.RunT(t) // Redis palsu, berhenti sendiri setelah test
	rdb := redis.NewClient(&redis.Options{Addr: mr.Addr()})
	repo := &countingRepo{ProductRepository: repository.NewMemory()}
	cfg := config.CacheConfig{TTL: time.Minute, NegativeTTL: 10 * time.Second}
	return service.NewProductService(repo, rdb, cfg, nil), repo, mr // upload tidak dipakai di sini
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
	// TTL 60 detik + acak sampai 10%
	if ttl := mr.TTL("toko:product:v2:1"); ttl < time.Minute || ttl >= 66*time.Second {
		t.Errorf("TTL = %s, want between 60s and 66s", ttl)
	}
}

func TestUpdateForgetsCache(t *testing.T) {
	svc, _, _ := newService(t)
	ctx := context.Background()

	svc.Get(ctx, 1) // sekarang Kopi ada di cache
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
	for range 20 { // 20 request bersamaan untuk produk yang sama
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
