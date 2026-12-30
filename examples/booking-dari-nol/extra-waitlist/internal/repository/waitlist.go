package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"booking/internal/model"
)

type WaitlistRepository interface {
	Join(ctx context.Context, w *model.WaitlistEntry) error
}

type WaitlistGorm struct {
	db *gorm.DB
}

func NewWaitlistGorm(db *gorm.DB) *WaitlistGorm {
	return &WaitlistGorm{db: db}
}

// Join: masuk daftar tunggu, hanya kalau tiket event sudah habis
func (r *WaitlistGorm) Join(ctx context.Context, w *model.WaitlistEntry) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT bersyarat: syarat "tiket habis" dicek database di perintah yang sama,
		// seperti UPDATE bersyarat di Book (langkah 7)
		res := tx.Exec(`INSERT INTO waitlist (event_id, user_id)
			SELECT id, ? FROM events WHERE id = ? AND sold >= quota`, w.UserID, w.EventID)
		if errors.Is(res.Error, gorm.ErrDuplicatedKey) { // UNIQUE (event_id, user_id)
			return model.ErrAlreadyWaiting
		}
		if res.Error != nil {
			return res.Error
		}
		// 2. tidak ada baris masuk: event tidak ada, atau tiketnya masih ada
		if res.RowsAffected == 0 {
			var n int64
			if err := tx.Model(&model.Event{}).Where("id = ?", w.EventID).Count(&n).Error; err != nil {
				return err
			}
			if n == 0 {
				return model.ErrNotFound
			}
			return model.ErrTicketsLeft
		}
		if err := tx.Where("event_id = ? AND user_id = ?", w.EventID, w.UserID).First(w).Error; err != nil {
			return err
		}
		// 3. urutan = berapa orang yang masuk lebih dulu, ditambah dirinya sendiri
		return tx.Model(&model.WaitlistEntry{}).
			Where("event_id = ? AND id <= ?", w.EventID, w.ID).
			Count(&w.Position).Error
	})
}
