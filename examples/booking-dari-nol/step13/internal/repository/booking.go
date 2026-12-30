package repository

import (
	"context"
	"errors"
	"slices"
	"time"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan beberapa kursi sekaligus: semuanya berhasil, atau tidak ada yang tersimpan
	// b sudah berisi EventID, Status, dan ExpiresAt; Quantity dan ID diisi di sini
	Book(ctx context.Context, b *model.Booking, seats []int) error
	Get(ctx context.Context, id int64) (model.Booking, error)
	// ExpireDue melepas kursi dari booking pending yang sudah lewat expires_at
	ExpireDue(ctx context.Context, now time.Time) (int, error)
	// TakenSeats: nomor kursi yang sudah dipesan di satu event
	TakenSeats(ctx context.Context, eventID int64) ([]int, error)
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Book(ctx context.Context, b *model.Booking, seats []int) error {
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. simpan booking
		b.Quantity = n
		if err := tx.Create(b).Error; err != nil {
			return err
		}
		// 3. simpan semua kursi dalam satu INSERT; satu saja yang sudah dipesan = semuanya batal
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: tidak ada kursi, booking, atau sold yang tersimpan
		}
		b.Seats = seats
		return err
	})
}

// whyNot: kenapa UPDATE tidak mengubah baris apa pun?
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64, seat int) error {
	var e model.Event
	err := tx.First(&e, eventID).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.ErrNotFound
	}
	if err != nil {
		return err
	}
	if seat > e.Quota {
		return model.ErrInvalidSeat
	}
	return model.ErrSoldOut
}

// Get: satu booking beserta nomor kursinya
func (r *BookingGorm) Get(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).First(&b, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return b, model.ErrNotFound
	}
	if err != nil {
		return b, err
	}
	err = r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("booking_id = ?", id).Order("seat_no").Pluck("seat_no", &b.Seats).Error
	return b, err
}

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
	err := r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("event_id = ?", eventID).Order("seat_no").Pluck("seat_no", &seats).Error
	return seats, err
}

// ExpireDue (versi sederhana): cari booking yang lewat waktu, lalu lepas satu per satu
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).
		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
	if err != nil {
		return 0, err
	}
	for _, b := range due {
		if err := r.release(ctx, b); err != nil {
			return 0, err
		}
	}
	return len(due), nil
}

// release: kembalikan tiket, hapus kursi, tandai expired; dalam satu transaksi.
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
		if err != nil {
			return err
		}
		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
			return err
		}
		return tx.Model(&b).Update("status", model.StatusExpired).Error
	})
}
