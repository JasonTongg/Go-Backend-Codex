**Kegunaan:** aturan bisnis produk. Service tidak tahu apa-apa soal HTTP atau Gin; ia hanya memanggil repository dan Redis.

- `Create` dan `Update` membuang spasi di awal dan akhir nama (`strings.TrimSpace`): `"  Teh  "` disimpan sebagai `"Teh"`.
- `List` tidak di-cache: langsung ke repository.
- `Get` memakai pola **cache-aside**: cek Redis dulu dengan key `product:<id>`. Kalau tidak ada (MISS), baca database lalu simpan ke Redis selama `cache.ttl` (60 detik). Nilai kedua, `hit`, dipakai handler untuk header `X-Cache`.
- `Update` dan `Delete` mengubah database **dulu**, baru menghapus cache dengan `forget`, supaya `GET` berikutnya membaca data baru.
- Redis bermasalah tidak membuat request gagal: errornya dicatat di log, data tetap diambil dari database. `redis.Nil` artinya key belum ada, itu normal.

```anim
{
  "title": "Cache-aside di ProductService: MISS, HIT, lalu ubah",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database", "sub": "lewat `s.repo`"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "id": "get1", "label": "cek key"},
    {"from": "redis", "to": "svc", "id": "miss", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "id": "read", "label": "`s.repo.Get`"},
    {"from": "db", "to": "svc", "label": "produk", "dashed": true},
    {"from": "svc", "to": "redis", "id": "set", "label": "simpan, TTL 60 dtk"},
    {"from": "svc", "to": "redis", "id": "get2", "label": "cek key"},
    {"from": "redis", "to": "svc", "id": "hit", "label": "HIT", "dashed": true},
    {"from": "svc", "to": "db", "id": "upd", "label": "`s.repo.Update`"},
    {"from": "svc", "to": "redis", "id": "del", "label": "hapus key"}
  ],
  "steps": [
    {"nodes": ["svc", "redis"], "edges": ["get1"], "token": {"edge": "get1", "label": "key"}, "text": "`Get` mengecek Redis dulu dengan key `product:<id>`."},
    {"nodes": ["redis", "svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "Key belum ada (`redis.Nil`), jadi MISS. Kalau Redis bermasalah, service juga lanjut ke database."},
    {"nodes": ["svc", "db"], "edges": ["read", "db>svc"], "token": {"edge": "db>svc", "label": "produk"}, "text": "Service membaca produk dari database lewat `s.repo.Get`."},
    {"nodes": ["svc", "redis"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "Produk disimpan ke Redis sebagai JSON selama 60 detik, lalu dikembalikan dengan `hit = false`."},
    {"nodes": ["svc", "redis"], "edges": ["get2", "hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "Request berikutnya: key ada (HIT), produk langsung dikembalikan dengan `hit = true`, tanpa database."},
    {"nodes": ["svc", "db"], "edges": ["upd"], "token": {"edge": "upd", "label": "baru"}, "text": "Saat `Update` (juga `Delete`), service mengubah database dulu."},
    {"nodes": ["svc", "redis"], "edges": ["del"], "token": {"edge": "del", "label": "key"}, "text": "Setelah berhasil, `forget` menghapus key itu, jadi `GET` berikutnya kembali MISS dan membaca data baru."}
  ]
}
```

Hasil asli: `GET /products/1` pertama menjawab `X-Cache: MISS`, yang kedua `X-Cache: HIT`, dan setelah `PUT /products/1` kembali `MISS` ([docs/curl.md](#gin-project--docs-curl-md)). Lihat [Cache-Aside di Go](#caching--cache-aside) dan [Invalidasi](#caching--invalidasi).

**Di slide:** dibuat di langkah 7, cache Redis ditambah di langkah 11 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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

// ProductService: aturan bisnis produk. Tidak tahu apa-apa soal HTTP atau Gin.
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

// Get memakai pola cache-aside: cek Redis dulu, kalau tidak ada baru ke database.
// hit bernilai true kalau data datang dari Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
		log.Printf("cache get %s: %v", key, err) // Redis bermasalah: tetap layani dari database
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

// forget menghapus cache supaya GET berikutnya membaca data terbaru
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
