package service

import (
	"context"
	"time"

	"booking/internal/config"
	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
	holdTTL  time.Duration // berapa lama kursi ditahan sebelum dibayar
}

func NewBookingService(bookings repository.BookingRepository, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, holdTTL: cfg.HoldTTL}
}

// Book: booking baru milik userID, berstatus pending, dan kursinya ditahan sampai ExpiresAt
func (s *BookingService) Book(ctx context.Context, userID, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	err := s.bookings.Book(ctx, &b, in.Seats)
	return b, err
}

func (s *BookingService) Get(ctx context.Context, id int64) (model.Booking, error) {
	return s.bookings.Get(ctx, id)
}

// Cancel: hanya booking pending yang boleh dibatalkan (lihat model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	return s.bookings.Cancel(ctx, id)
}

func (s *BookingService) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	return s.bookings.TakenSeats(ctx, eventID)
}
