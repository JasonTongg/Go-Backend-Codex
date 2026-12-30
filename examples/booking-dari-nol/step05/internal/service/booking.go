package service

import (
	"context"

	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: aturan memesan tiket
type BookingService struct {
	events   repository.EventRepository
	bookings repository.BookingRepository
}

func NewBookingService(events repository.EventRepository, bookings repository.BookingRepository) *BookingService {
	return &BookingService{events: events, bookings: bookings}
}

// Book: versi paling sederhana. Baca sisa tiket, cek, lalu simpan.
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	// 1. baca event: berapa kuota dan berapa yang sudah terjual
	e, err := s.events.Get(ctx, eventID)
	if err != nil {
		return model.Booking{}, err
	}
	// 2. cek: masih cukup?
	if e.Sold+in.Quantity > e.Quota {
		return model.Booking{}, model.ErrSoldOut
	}
	// 3. simpan booking
	b := model.Booking{EventID: eventID, Quantity: in.Quantity}
	if err := s.bookings.Create(ctx, &b); err != nil {
		return model.Booking{}, err
	}
	// 4. tulis jumlah terjual yang baru
	if err := s.events.SetSold(ctx, eventID, e.Sold+in.Quantity); err != nil {
		return model.Booking{}, err
	}
	return b, nil
}
