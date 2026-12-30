package repository

import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan qty tiket untuk satu event: cek sisa tiket dan simpan, dalam satu transaksi
	Book(ctx context.Context, eventID int64, qty int) (model.Booking, error)
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

// Book (PERCOBAAN): optimistic locking untuk memesan tiket.
// Baca tanpa kunci, lalu UPDATE hanya kalau version belum diubah orang lain.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		var e model.Event
		if err := tx.First(&e, eventID).Error; err != nil {
			return err
		}
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut
		}
		res := tx.Model(&model.Event{}).
			Where("id = ? AND version = ?", eventID, e.Version).
			Updates(map[string]any{"sold": e.Sold + qty, "version": gorm.Expr("version + 1")})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // ada request lain yang lebih dulu mengubah event ini
			return model.ErrConflict
		}
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
	})
	return b, err
}

// whyNot membedakan "event tidak ada" (404) dan "tiket habis" (409)
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64) error {
	var n int64
	if err := tx.Model(&model.Event{}).Where("id = ?", eventID).Count(&n).Error; err != nil {
		return err
	}
	if n == 0 {
		return model.ErrNotFound
	}
	return model.ErrSoldOut
}
