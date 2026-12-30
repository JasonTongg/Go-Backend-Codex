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
	cache    *EventCache
	holdTTL  time.Duration // berapa lama kursi ditahan sebelum dibayar
}

func NewBookingService(bookings repository.BookingRepository, cache *EventCache, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, cache: cache, holdTTL: cfg.HoldTTL}
}

// Book: booking baru milik userID, berstatus pending, dan kursinya ditahan sampai ExpiresAt
func (s *BookingService) Book(ctx context.Context, userID, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
		return model.Booking{}, err
	}
	s.cache.Forget(ctx, eventID) // sold berubah
	return b, nil
}

// Get: booking milik orang lain dijawab "tidak ada" (404), supaya tidak bocor apakah id itu dipakai
func (s *BookingService) Get(ctx context.Context, userID, id int64) (model.Booking, error) {
	b, err := s.bookings.Get(ctx, id)
	if err != nil {
		return model.Booking{}, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

func (s *BookingService) ListMine(ctx context.Context, userID int64) ([]model.Booking, error) {
	return s.bookings.ListByUser(ctx, userID)
}

// Cancel: hanya booking pending yang boleh dibatalkan (lihat model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
	if _, err := s.Get(ctx, userID, id); err != nil { // hanya pemiliknya
		return model.Booking{}, err
	}
	b, err := s.bookings.Cancel(ctx, id)
	if err == nil {
		s.cache.Forget(ctx, b.EventID) // sold berubah
	}
	return b, err
}

func (s *BookingService) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	return s.bookings.TakenSeats(ctx, eventID)
}
