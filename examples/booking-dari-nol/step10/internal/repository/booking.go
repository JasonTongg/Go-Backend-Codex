package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan satu kursi: tambah sold, simpan booking dan kursinya, dalam satu transaksi
	Book(ctx context.Context, eventID int64, seat int) (model.Booking, error)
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

func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil satu tiket, hanya kalau masih ada dan nomor kursinya tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
			Update("sold", gorm.Expr("sold + 1"))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, seat)
		}
		// 2. simpan booking
		b = model.Booking{EventID: eventID, Quantity: 1}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. simpan kursinya; UNIQUE (event_id, seat_no) menolak kursi yang sudah dipesan
		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: sold dan booking di atas ikut dibatalkan
		}
		b.Seats = []int{seat}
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
