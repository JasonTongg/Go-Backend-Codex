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
