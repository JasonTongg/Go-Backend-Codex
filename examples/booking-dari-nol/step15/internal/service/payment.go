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

// Pay (versi sederhana): cek booking, "tarik" uangnya, lalu tandai lunas.
// Uangnya pura-pura: belum ada payment gateway sungguhan.
func (s *PaymentService) Pay(ctx context.Context, bookingID int64) (model.Payment, error) {
	// 1. booking harus masih pending dan belum lewat batas waktu
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, model.ErrNotPayable
	}
	// 2. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, err
	}
	// 3. simulasi: anggap uangnya langsung diterima
	p := model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	if err := s.payments.Create(ctx, &p); err != nil {
		return model.Payment{}, err
	}
	// 4. booking lunas
	return p, s.bookings.SetStatus(ctx, b.ID, model.StatusPaid)
}
