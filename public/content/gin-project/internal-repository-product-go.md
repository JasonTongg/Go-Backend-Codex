**Kegunaan:** interface `ProductRepository`: daftar method untuk menyimpan produk (`List`, `Get`, `Create`, `Update`, `Delete`). Service hanya mengenal interface ini, bukan PostgreSQL. Karena itu ada dua implementasi yang bisa saling menggantikan:

| Implementasi | File | Dipakai oleh |
|---|---|---|
| `gormRepo` (PostgreSQL) | `repository/gorm.go` | aplikasi (`NewGorm`, lewat Wire) |
| `memoryRepo` (slice di memori) | `repository/memory.go` | test (`NewMemory` di `server/router_test.go`) |

Setiap method menerima `context.Context` sebagai parameter pertama, supaya query ikut berhenti saat request dibatalkan atau waktunya habis.

**Di slide:** dibuat di langkah 6 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: cara menyimpan produk. Service hanya mengenal interface ini,
// jadi tempat penyimpanannya (memori, PostgreSQL) bisa diganti tanpa mengubah service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
}
```
