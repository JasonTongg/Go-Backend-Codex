package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: a ProductRepository that stores in PostgreSQL through GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}

func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // translate GORM's error into ours
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM fills p.ID from the database
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // no row with that id
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
