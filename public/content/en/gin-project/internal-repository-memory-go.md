**What it is for:** a `ProductRepository` that keeps products in a slice in memory. The app hasn't used it since step 9 (PostgreSQL), but the tests do: `server/router_test.go` and `service/product_test.go` create it with `NewMemory()`, so `go test` needs no database.

- The starting data is always two products: Kopi (20000) and Teh (15000). The tests depend on it.
- `sync.RWMutex` prevents data races: many readers may read at once (`RLock`), a writer must be alone (`Lock`).
- `List` follows the same rules as the PostgreSQL version: only products with `ID > afterID`, names matched regardless of upper or lower case, and it stops after `limit` products. `List` starts from `[]model.Product{}`, not `nil`, so the JSON is `[]`, not `null`.
- `Update` copies the old `ImageURL`, just like the GORM version only changes `name` and `price`. The image only changes through `UpdateImage`.
- `index` finds a product's position. Its caller must already hold `mu`.

**In the slides:** created in step 6 from the previous step's `main.go` (slice + mutex), `afterID` added in step 13, `UpdateImage` in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"strings"
	"sync"

	"toko/internal/model"
)

// memoryRepo: step 5's main.go (slice + mutex), now behind an interface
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

// index finds a product's position; -1 if missing. The caller holds r.mu.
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
	p.ImageURL = r.products[i].ImageURL // Update does not change the image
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
