package model

import "errors"

// Category: kategori produk, misalnya "Minuman"
type Category struct {
	ID   int64  `json:"id"`
	Name string `json:"name"`
}

// CategoryInput: yang boleh dikirim client saat membuat kategori
type CategoryInput struct {
	Name string `json:"name" binding:"required,min=2,max=50"`
}

// ErrCategoryExists: nama kategori sudah dipakai
var ErrCategoryExists = errors.New("category already exists")
