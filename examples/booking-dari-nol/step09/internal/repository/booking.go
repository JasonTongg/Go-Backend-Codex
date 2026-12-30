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

// Book: satu UPDATE yang mengecek dan menambah sekaligus, lalu simpan booking.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
		//    PostgreSQL mengecek dan menambah dalam satu perintah, jadi tidak ada celah di antaranya.
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota", eventID, qty).
			Update("sold", gorm.Expr("sold + ?", qty))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // tidak ada baris yang berubah: event tidak ada, atau tiket kurang
			return r.whyNot(tx, eventID)
		}
		// 2. simpan booking; kalau gagal, UPDATE di atas ikut dibatalkan (ROLLBACK)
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
