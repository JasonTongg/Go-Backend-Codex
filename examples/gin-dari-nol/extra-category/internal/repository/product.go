package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: cara menyimpan produk. Service hanya mengenal interface ini,
// jadi tempat penyimpanannya (memori, PostgreSQL) bisa diganti tanpa mengubah service.
type ProductRepository interface {
	List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
	UpdateImage(ctx context.Context, id int64, url string) (model.Product, error)
}
