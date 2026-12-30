package repository

import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	Create(ctx context.Context, b *model.Booking) error
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Create(ctx context.Context, b *model.Booking) error {
	return r.db.WithContext(ctx).Create(b).Error
}
