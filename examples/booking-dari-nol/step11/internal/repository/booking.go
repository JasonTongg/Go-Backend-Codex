package repository

import (
	"context"
	"errors"
	"slices"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan beberapa kursi sekaligus: semuanya berhasil, atau tidak ada yang tersimpan
	Book(ctx context.Context, eventID int64, seats []int) (model.Booking, error)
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

func (r *BookingGorm) Book(ctx context.Context, eventID int64, seats []int) (model.Booking, error) {
	var b model.Booking
	n := len(seats)
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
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
		b = model.Booking{EventID: eventID, Quantity: n}
		if err := tx.Create(&b).Error; err != nil {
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
	return b, err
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

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
	err := r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("event_id = ?", eventID).Order("seat_no").Pluck("seat_no", &seats).Error
	return seats, err
}
