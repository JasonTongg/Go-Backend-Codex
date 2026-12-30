package repository

import (
	"context"
	"errors"
	"slices"
	"time"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// BookingRepository: stores ticket bookings
type BookingRepository interface {
	// Book books several seats at once: all succeed, or nothing is saved
	// b already has EventID, Status, and ExpiresAt; Quantity and ID are filled in here
	Book(ctx context.Context, b *model.Booking, seats []int) error
	Get(ctx context.Context, id int64) (model.Booking, error)
	// ListByUser: all bookings owned by one user, newest first
	ListByUser(ctx context.Context, userID int64) ([]model.Booking, error)
	// Cancel cancels a pending booking and releases its seats
	Cancel(ctx context.Context, id int64) (model.Booking, error)
	// ExpireDue releases the seats of pending bookings past expires_at; returns the released bookings
	ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error)
	// TakenSeats: seat numbers already booked for one event
	TakenSeats(ctx context.Context, eventID int64) ([]int, error)
}

// BookingGorm stores bookings in PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Book(ctx context.Context, b *model.Booking, seats []int) error {
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. take n tickets, only if enough are left and the highest seat number does not exceed quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. save the booking
		b.Quantity = n
		if err := tx.Create(b).Error; err != nil {
			return err
		}
		// 3. save all seats in one INSERT; if even one is already booked, everything is canceled
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: no seats, booking, or sold are saved
		}
		b.Seats = seats
		return err
	})
}

// whyNot: why did the UPDATE change no rows?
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

// Get: one booking with its seat numbers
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

func (r *BookingGorm) ListByUser(ctx context.Context, userID int64) ([]model.Booking, error) {
	list := []model.Booking{}
	if err := r.db.WithContext(ctx).Where("user_id = ?", userID).Order("id DESC").Find(&list).Error; err != nil {
		return nil, err
	}
	// all seats in one query (not one query per booking)
	var seats []model.Seat
	ids := make([]int64, len(list))
	for i, b := range list {
		ids[i] = b.ID
	}
	if err := r.db.WithContext(ctx).Where("booking_id IN ?", ids).Order("seat_no").Find(&seats).Error; err != nil {
		return nil, err
	}
	for i := range list {
		list[i].Seats = []int{}
		for _, s := range seats {
			if s.BookingID == list[i].ID {
				list[i].Seats = append(list[i].Seats, s.SeatNo)
			}
		}
	}
	return list, nil
}

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
	err := r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("event_id = ?", eventID).Order("seat_no").Pluck("seat_no", &seats).Error
	return seats, err
}

// ExpireDue takes at most 100 overdue bookings, then releases them, in one transaction.
// FOR UPDATE SKIP LOCKED: rows locked by another worker are skipped, so two workers
// never process the same booking, and never wait for each other.
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
			Where("status = ? AND expires_at < ?", model.StatusPending, now).
			Order("event_id, id"). // events are locked in order from the smallest id: two workers never deadlock each other
			Limit(100).Find(&due).Error
		if err != nil {
			return err
		}
		for _, b := range due {
			if err := release(tx, b, model.StatusExpired); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	return due, nil
}

// Cancel: lock the booking, check the state machine, then release its seats
func (r *BookingGorm) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, id).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if !model.CanMove(b.Status, model.StatusCancelled) { // e.g. already paid or expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: return the tickets, delete the seats, then change the status (expired or cancelled).
// Same order as Book: the event row first, then the seats, to avoid deadlock.
func release(tx *gorm.DB, b model.Booking, status string) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", status).Error
}
