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
	// Confirm mencatat hasil dari webhook, hanya kalau perpindahan statusnya boleh
	Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error)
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
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini.
		//    Index payments_one_active_per_booking menolak pembayaran aktif kedua untuk booking yang sama.
		err := tx.Create(p).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrPaymentExists // ROLLBACK: key ini juga batal, jadi boleh dipakai lagi
		}
		if err != nil {
			return err
		}
		return tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error
	})
	return replayed, err
}

// Confirm mengikuti state machine. Baris pembayaran dan booking dikunci (FOR UPDATE),
// jadi dua webhook untuk pembayaran yang sama diproses satu per satu.
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error) {
	var out model.WebhookResult
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		p := &out.Payment
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// webhook ulangan, atau datang setelah status akhir: tidak mengubah apa pun
		if !model.CanMovePayment(p.Status, status) {
			out.Result = "ignored"
			return nil
		}
		if status == model.PaymentSucceeded {
			var b model.Booking
			if err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, p.BookingID).Error; err != nil {
				return err
			}
			if !model.CanMove(b.Status, model.StatusPaid) {
				status = model.PaymentRefundNeeded // booking sudah expired/cancelled: kursinya mungkin sudah milik orang lain
			} else if err := tx.Model(&b).Update("status", model.StatusPaid).Error; err != nil {
				return err
			}
		}
		out.Result = "updated"
		return tx.Model(p).Update("status", status).Error
	})
	return out, err
}
