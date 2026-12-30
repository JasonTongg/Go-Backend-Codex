package service

import (
	"context"
	"time"

	"booking/internal/model"
	"booking/internal/repository"
)

// PaymentService: pays for bookings
type PaymentService struct {
	bookings repository.BookingRepository
	events   repository.EventRepository
	payments repository.PaymentRepository
}

func NewPaymentService(bookings repository.BookingRepository, events repository.EventRepository, payments repository.PaymentRepository) *PaymentService {
	return &PaymentService{bookings: bookings, events: events, payments: payments}
}

// Pay creates a payment (status pending) once per key. A repeated request with the same key
// gets the same payment (replayed = true). The result comes later via webhook.
func (s *PaymentService) Pay(ctx context.Context, userID int64, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. only the booking owner may pay for it
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Payment{}, false, model.ErrNotFound
	}
	// 2. has this key been used? send back the first result
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 3. the booking must still be able to become paid, and not be past its deadline
	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 4. compute the total: ticket price x number of seats
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 5. the payment waits to hear from the payment gateway; the key and payment are saved together
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentPending}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: one key is only for one booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}

// HandleWebhook records the payment result sent by the payment gateway
func (s *PaymentService) HandleWebhook(ctx context.Context, ev model.WebhookEvent) (model.WebhookResult, error) {
	return s.payments.Confirm(ctx, ev.PaymentID, ev.Status)
}
