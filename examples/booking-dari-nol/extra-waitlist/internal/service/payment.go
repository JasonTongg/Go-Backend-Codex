package service

import (
	"context"
	"time"

	"booking/internal/model"
	"booking/internal/repository"
)

// PaymentService: membayar booking
type PaymentService struct {
	bookings repository.BookingRepository
	events   repository.EventRepository
	payments repository.PaymentRepository
}

func NewPaymentService(bookings repository.BookingRepository, events repository.EventRepository, payments repository.PaymentRepository) *PaymentService {
	return &PaymentService{bookings: bookings, events: events, payments: payments}
}

// Pay membuat pembayaran (status pending) satu kali untuk satu key. Request ulang dengan key yang sama
// mendapat pembayaran yang sama (replayed = true). Hasilnya datang nanti lewat webhook.
func (s *PaymentService) Pay(ctx context.Context, userID int64, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. hanya pemilik booking yang boleh membayarnya
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Payment{}, false, model.ErrNotFound
	}
	// 2. key ini pernah dipakai? kirim ulang hasil pertama
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 3. booking harus masih bisa menjadi paid, dan belum lewat batas waktu
	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 4. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 5. pembayaran menunggu kabar dari payment gateway; key dan pembayaran disimpan bersama
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentPending}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: satu key hanya untuk satu booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}

// HandleWebhook mencatat hasil pembayaran yang dikirim payment gateway
func (s *PaymentService) HandleWebhook(ctx context.Context, ev model.WebhookEvent) (model.WebhookResult, error) {
	return s.payments.Confirm(ctx, ev.PaymentID, ev.Status)
}
