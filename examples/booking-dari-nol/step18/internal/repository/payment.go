package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// PaymentRepository: menyimpan pembayaran
type PaymentRepository interface {
	// FindByKey: pembayaran yang dulu dibuat dengan key ini; found = false kalau key belum pernah dipakai
	FindByKey(ctx context.Context, key string) (p model.Payment, found bool, err error)
	// CreateWithKey menyimpan key dan pembayaran dalam satu transaksi.
	// Kalau request lain dengan key yang sama lebih dulu, pembayarannya yang dikembalikan (replayed = true).
	CreateWithKey(ctx context.Context, key string, p *model.Payment) (replayed bool, err error)
	// Confirm mencatat hasil dari webhook
	Confirm(ctx context.Context, paymentID int64, status string) (model.Payment, error)
}

type PaymentGorm struct {
	db *gorm.DB
}

func NewPaymentGorm(db *gorm.DB) *PaymentGorm {
	return &PaymentGorm{db: db}
}

func (r *PaymentGorm) FindByKey(ctx context.Context, key string) (model.Payment, bool, error) {
	return findByKey(r.db.WithContext(ctx), key)
}

func findByKey(db *gorm.DB, key string) (model.Payment, bool, error) {
	var k model.IdempotencyKey
	err := db.Where("key = ? AND payment_id IS NOT NULL", key).First(&k).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Payment{}, false, nil
	}
	if err != nil {
		return model.Payment{}, false, err
	}
	var p model.Payment
	err = db.First(&p, *k.PaymentID).Error
	return p, err == nil, err
}

func (r *PaymentGorm) CreateWithKey(ctx context.Context, key string, p *model.Payment) (bool, error) {
	replayed := false
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT key ... ON CONFLICT DO NOTHING.
		//    Kalau transaksi lain baru saja memasukkan key yang sama, PostgreSQL menunggu sampai transaksi itu selesai.
		res := tx.Clauses(clause.OnConflict{DoNothing: true}).
			Create(&model.IdempotencyKey{Key: key, BookingID: p.BookingID})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // key sudah ada: kembalikan pembayaran yang dibuat request itu
			old, found, err := findByKey(tx, key)
			if err != nil {
				return err
			}
			if !found {
				return model.ErrKeyReused
			}
			*p, replayed = old, true
			return nil
		}
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini
		if err := tx.Create(p).Error; err != nil {
			return err
		}
		return tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error
	})
	return replayed, err
}

// Confirm (versi sederhana): langsung ikuti isi webhook
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.Payment, error) {
	var p model.Payment
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.First(&p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if err := tx.Model(&p).Update("status", status).Error; err != nil {
			return err
		}
		if status == model.PaymentSucceeded { // uang masuk: booking lunas
			return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
		}
		return nil
	})
	return p, err
}
