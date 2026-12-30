package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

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

// Book: semua langkah di dalam SATU transaksi, dan baris event dikunci dulu.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. SELECT ... FOR UPDATE: kunci baris event ini.
		//    Request lain untuk event yang sama menunggu di sini sampai transaksi kita selesai.
		var e model.Event
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// 2. cek: masih cukup? (angka sold pasti terbaru, karena barisnya kita kunci)
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut // return error = ROLLBACK
		}
		// 3. simpan booking
		b = model.Booking{EventID: eventID, Quantity: qty}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 4. tulis jumlah terjual yang baru
		return tx.Model(&e).Update("sold", e.Sold+qty).Error // return nil = COMMIT, kunci dilepas
	})
	return b, err
}
