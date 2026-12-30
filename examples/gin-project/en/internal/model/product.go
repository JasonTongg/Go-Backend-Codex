package model

import (
	"errors"
	"time"
)

// Product: the product data that is stored and sent to the client.
// The table is created by the migration files in internal/migrations.
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
	// set through POST /products/:id/image; omitempty: left out when empty
	ImageURL string `json:"image_url,omitempty"`
	// filled automatically by GORM; omitzero: left out when empty
	CreatedAt time.Time `json:"created_at,omitzero"`
	UpdatedAt time.Time `json:"updated_at,omitzero"`
}

// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&after_id=...&limit=...
type ListQuery struct {
	Q       string `form:"q"`
	AfterID int64  `form:"after_id" binding:"min=0"` // next page: products with id > after_id
	Limit   int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound is used by every layer for "no such product"
var ErrNotFound = errors.New("product not found")
