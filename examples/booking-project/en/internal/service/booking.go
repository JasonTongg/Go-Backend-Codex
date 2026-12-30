package service

import (
	"context"
	"time"

	"booking/internal/config"
	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: rules for booking tickets
type BookingService struct {
	bookings repository.BookingRepository
	cache    *EventCache
	holdTTL  time.Duration // how long seats are held before payment
}

func NewBookingService(bookings repository.BookingRepository, cache *EventCache, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, cache: cache, holdTTL: cfg.HoldTTL}
}

// Book: a new booking owned by userID, with status pending, and its seats held until ExpiresAt
func (s *BookingService) Book(ctx context.Context, userID, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
		return model.Booking{}, err
	}
	s.cache.Forget(ctx, eventID) // sold changed
	return b, nil
}

// Get: someone else's booking gets "not found" (404), so we do not leak whether that id is in use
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

// Cancel: only pending bookings may be canceled (see model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
	if _, err := s.Get(ctx, userID, id); err != nil { // owner only
		return model.Booking{}, err
	}
	b, err := s.bookings.Cancel(ctx, id)
	if err == nil {
		s.cache.Forget(ctx, b.EventID) // sold changed
	}
	return b, err
}

func (s *BookingService) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	return s.bookings.TakenSeats(ctx, eventID)
}
