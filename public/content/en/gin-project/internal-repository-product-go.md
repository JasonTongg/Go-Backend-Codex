**What it is for:** the `ProductRepository` interface: the list of methods for storing products (`List`, `Get`, `Create`, `Update`, `Delete`). The service only knows this interface, not PostgreSQL. That is why there are two implementations that can replace each other:

| Implementation | File | Used by |
|---|---|---|
| `gormRepo` (PostgreSQL) | `repository/gorm.go` | the app (`NewGorm`, through Wire) |
| `memoryRepo` (a slice in memory) | `repository/memory.go` | the tests (`NewMemory` in `server/router_test.go`) |

Every method takes a `context.Context` as its first parameter, so a query stops when the request is cancelled or runs out of time.

**In the slides:** created in step 6 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: how products are stored. The service only knows this interface,
// so the storage (memory, PostgreSQL) can be swapped without changing the service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
}
```
