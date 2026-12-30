**Kegunaan:** `ProductRepository` yang menyimpan produk di slice di memori. Aplikasi tidak memakainya lagi sejak langkah 9 (PostgreSQL), tetapi test memakainya: `server/router_test.go` dan `service/product_test.go` membuatnya dengan `NewMemory()`, jadi `go test` tidak butuh database.

- Data awal selalu dua produk: Kopi (20000) dan Teh (15000). Test bergantung pada data ini.
- `sync.RWMutex` mencegah data race: banyak pembaca boleh bersamaan (`RLock`), penulis harus sendirian (`Lock`).
- `List` mengikuti aturan yang sama dengan versi PostgreSQL: hanya produk dengan `ID > afterID`, nama dicari tanpa peduli huruf besar/kecil, dan berhenti setelah `limit` produk. `List` dimulai dari `[]model.Product{}`, bukan `nil`, supaya JSON-nya `[]`, bukan `null`.
- `Update` menyalin `ImageURL` yang lama, sama seperti versi GORM yang hanya mengubah `name` dan `price`. Gambar hanya berubah lewat `UpdateImage`.
- `index` mencari posisi produk. Pemanggilnya harus sudah memegang `mu`.

**Di slide:** dibuat di langkah 6 dari isi `main.go` langkah sebelumnya (slice + mutex), `afterID` ditambah di langkah 13, `UpdateImage` di langkah 42 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"strings"
	"sync"

	"toko/internal/model"
)

// memoryRepo: isi main.go langkah 5 (slice + mutex), sekarang di balik interface
type memoryRepo struct {
	mu       sync.RWMutex
	products []model.Product
	nextID   int64
}

func NewMemory() ProductRepository {
	return &memoryRepo{
		products: []model.Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}},
		nextID:   3,
	}
}

func (r *memoryRepo) List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	needle := strings.ToLower(q)
	out := []model.Product{}
	for _, p := range r.products {
		if len(out) == limit {
			break
		}
		if p.ID > afterID && strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
	}
	return out, nil
}

// index mencari posisi produk; -1 kalau tidak ada. Pemanggil memegang r.mu.
func (r *memoryRepo) index(id int64) int {
	for i, p := range r.products {
		if p.ID == id {
			return i
		}
	}
	return -1
}

func (r *memoryRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	i := r.index(id)
	if i < 0 {
		return model.Product{}, model.ErrNotFound
	}
	return r.products[i], nil
}

func (r *memoryRepo) Create(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = r.nextID
	r.nextID++
	r.products = append(r.products, *p)
	return nil
}

func (r *memoryRepo) Update(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(p.ID)
	if i < 0 {
		return model.ErrNotFound
	}
	p.ImageURL = r.products[i].ImageURL // Update tidak mengubah gambar
	r.products[i] = *p
	return nil
}

func (r *memoryRepo) Delete(ctx context.Context, id int64) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(id)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products = append(r.products[:i], r.products[i+1:]...)
	return nil
}

func (r *memoryRepo) UpdateImage(ctx context.Context, id int64, url string) (model.Product, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(id)
	if i < 0 {
		return model.Product{}, model.ErrNotFound
	}
	r.products[i].ImageURL = url
	return r.products[i], nil
}
```
