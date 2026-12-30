package repository

import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
)

// PaymentRepository: menyimpan pembayaran
type PaymentRepository interface {
	Create(ctx context.Context, p *model.Payment) error
}

type PaymentGorm struct {
	db *gorm.DB
}

func NewPaymentGorm(db *gorm.DB) *PaymentGorm {
	return &PaymentGorm{db: db}
}

func (r *PaymentGorm) Create(ctx context.Context, p *model.Payment) error {
	return r.db.WithContext(ctx).Create(p).Error
}
