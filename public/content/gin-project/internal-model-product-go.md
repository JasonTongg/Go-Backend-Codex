**Kegunaan:** bentuk data produk, dan aturan untuk input dari client.

| Struct | Dipakai untuk | Tag penting |
|---|---|---|
| `Product` | data di tabel `products`, dan yang dikirim ke client | `gorm` (kolom tabel), `json` |
| `ProductInput` | body `POST` dan `PUT /products` | `binding:"required,min=2,max=100"`, `gt=0` |
| `ListQuery` | query string `GET /products?q=...&limit=...` | `form:"limit,default=10"`, `min=1,max=100` |

- `ProductInput` sengaja tidak punya `ID`: client tidak boleh menentukan ID sendiri.
- `ErrNotFound` adalah satu nilai error yang dipakai semua lapisan untuk "produk tidak ada". `ErrorHandler` mengubahnya menjadi 404.

Arahkan kursor ke setiap bagian tag untuk melihat artinya. Lihat [Model & Tag](#gorm--model-tag) dan [Tag binding & Sumber Data](#gin-validation--binding-sumber).

**Di slide:** dibuat di langkah 6 (memecah `main.go`), tag `gorm` ditambah di langkah 9 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package model

import "errors"

// Product: data produk yang disimpan dan dikirim ke client.
// Tag gorm dipakai AutoMigrate untuk membuat kolom tabel products.
type Product struct {
	ID    int64  `json:"id" gorm:"primaryKey"`
	Name  string `json:"name" gorm:"size:100;not null"`
	Price int64  `json:"price" gorm:"not null"`
}

// ProductInput: hanya field yang boleh dikirim client, lengkap dengan aturannya
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound dipakai semua lapisan untuk "produk tidak ada"
var ErrNotFound = errors.New("product not found")
```
