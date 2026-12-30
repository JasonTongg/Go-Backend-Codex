package model

import (
	"errors"
	"time"
)

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"` // jumlah tiket di pesanan ini
	CreatedAt time.Time `json:"created_at"`
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
}

var ErrSoldOut = errors.New("not enough tickets left")
