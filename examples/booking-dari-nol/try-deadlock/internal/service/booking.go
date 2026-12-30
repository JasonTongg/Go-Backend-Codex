package service

import (
	"context"

	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
}

func NewBookingService(bookings repository.BookingRepository) *BookingService {
	return &BookingService{bookings: bookings}
}

// Book: cek dan simpan terjadi di repository, di dalam satu transaksi
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	return s.bookings.Book(ctx, eventID, in.Seats)
}

func (s *BookingService) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	return s.bookings.TakenSeats(ctx, eventID)
}
