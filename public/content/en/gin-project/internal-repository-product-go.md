**What it is for:** the `ProductRepository` interface: the list of methods for storing products (`List`, `Get`, `Create`, `Update`, `Delete`, `UpdateImage`). The service only knows this interface, not PostgreSQL. That is why there are two implementations that can replace each other:

| Implementation | File | Used by |
|---|---|---|
| `gormRepo` (PostgreSQL) | `repository/gorm.go` | the app (`NewGorm`, through Wire) |
| `memoryRepo` (a slice in memory) | `repository/memory.go` | the tests (`NewMemory` in `server/router_test.go` and `service/product_test.go`) |

- `List(ctx, q, afterID, limit)`: find names that contain `q`, starting after id `afterID`, at most `limit` products (keyset pagination).
- `UpdateImage` only changes the image address, then returns the latest product.
- Every method takes a `context.Context` as its first parameter, so the query stops too when the request is canceled or runs out of time.

**In the slides:** created in step 6, `afterID` added in step 13, `UpdateImage` in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: how products are stored. The service only knows this interface,
// so the storage (memory, PostgreSQL) can be swapped without changing the service.
type ProductRepository interface {
	List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
	UpdateImage(ctx context.Context, id int64, url string) (model.Product, error)
}
```
