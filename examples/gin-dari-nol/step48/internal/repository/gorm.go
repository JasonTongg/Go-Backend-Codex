package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"toko/internal/model"
)

// gormRepo: ProductRepository yang menyimpan ke PostgreSQL lewat GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: query ikut batal kalau request-nya batal
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Where("id > ?", afterID). // keyset: lanjut setelah id terakhir yang sudah dilihat
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}

func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // error GORM diterjemahkan ke error kita
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	// RETURNING: p diisi lagi dari database (id, created_at, updated_at)
	return r.db.WithContext(ctx).Clauses(clause.Returning{}).Create(p).Error
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	// updated_at ikut diubah GORM; RETURNING mengisi p dengan isi baris terbaru
	res := r.db.WithContext(ctx).Model(p).Clauses(clause.Returning{}).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // tidak ada baris dengan id itu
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

func (r *gormRepo) UpdateImage(ctx context.Context, id int64, url string) (model.Product, error) {
	p := model.Product{ID: id}
	// hanya kolom image_url (dan updated_at); RETURNING mengisi p dengan isi baris terbaru
	res := r.db.WithContext(ctx).Model(&p).Clauses(clause.Returning{}).Update("image_url", url)
	if res.Error != nil {
		return model.Product{}, res.Error
	}
	if res.RowsAffected == 0 {
		return model.Product{}, model.ErrNotFound
	}
	return p, nil
}
