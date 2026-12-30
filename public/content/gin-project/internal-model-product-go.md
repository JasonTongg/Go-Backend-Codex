**Kegunaan:** bentuk data produk, dan aturan untuk input dari client.

| Struct | Dipakai untuk | Tag penting |
|---|---|---|
| `Product` | baris tabel `products`, dan yang dikirim ke client | hanya `json`: tabelnya dibuat file migration, bukan dari struct |
| `ProductInput` | body `POST` dan `PUT /products` | `binding:"required,min=2,max=100"`, `gt=0` |
| `ListQuery` | query string `GET /products?q=...&after_id=...&limit=...` | `form:"limit,default=10"`, `min=1,max=100`, `after_id` dengan `min=0` |

- `ProductInput` sengaja tidak punya `ID`, `ImageURL`, atau waktu: client tidak boleh mengisinya sendiri. Gambar dipasang lewat `POST /products/:id/image`.
- `ImageURL` memakai `omitempty`, `CreatedAt` dan `UpdatedAt` memakai `omitzero`: nilai kosong tidak ikut dikirim. Untuk `time.Time` harus `omitzero`, karena `omitempty` tidak menganggap waktu nol sebagai kosong.
- `AfterID` untuk pagination: halaman berikutnya meminta produk dengan `id > after_id`, jadi tidak ada produk yang terlewat walaupun ada yang dihapus di tengah jalan.
- `ErrNotFound` adalah satu nilai error untuk "produk tidak ada" di semua lapisan. `ErrorHandler` mengubahnya menjadi 404.

Arahkan kursor ke setiap bagian tag untuk melihat artinya. Lihat [Tag binding & Sumber Data](#gin-validation--binding-sumber).

**Di slide:** dibuat di langkah 6 (memecah `main.go`), tag `gorm` ditambah di langkah 9 lalu dibuang lagi di langkah 10 (tabel dari migration), `CreatedAt` dan `UpdatedAt` di langkah 11, `AfterID` di langkah 13, `ImageURL` di langkah 42 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package model

import (
	"errors"
	"time"
)

// Product: data produk yang disimpan dan dikirim ke client.
// Tabelnya dibuat oleh file migration di internal/migrations.
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
	// diisi lewat POST /products/:id/image; omitempty: kalau kosong, tidak ikut dikirim
	ImageURL string `json:"image_url,omitempty"`
	// diisi otomatis oleh GORM; omitzero: kalau kosong, tidak ikut dikirim
	CreatedAt time.Time `json:"created_at,omitzero"`
	UpdatedAt time.Time `json:"updated_at,omitzero"`
}

// ProductInput: hanya field yang boleh dikirim client, lengkap dengan aturannya
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: query string ?q=...&after_id=...&limit=...
type ListQuery struct {
	Q       string `form:"q"`
	AfterID int64  `form:"after_id" binding:"min=0"` // halaman berikutnya: produk dengan id > after_id
	Limit   int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound dipakai semua lapisan untuk "produk tidak ada"
var ErrNotFound = errors.New("product not found")
```
