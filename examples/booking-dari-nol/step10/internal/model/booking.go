package model

import (
	"errors"
	"time"
)

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int     `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
	CreatedAt time.Time `json:"created_at"`
}

// Seat: satu kursi yang sudah dipesan
type Seat struct {
	ID        int64
	EventID   int64
	SeatNo    int
	BookingID int64
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Seat int `json:"seat" binding:"required,gt=0"` // nomor kursi, 1 sampai quota
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
)
