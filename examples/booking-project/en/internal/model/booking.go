package model

import (
	"errors"
	"slices"
	"time"
)

// Booking status
const (
	StatusPending   = "pending" // seats held, waiting for payment until ExpiresAt
	StatusPaid      = "paid"
	StatusExpired   = "expired"   // not paid in time; its seats have been released
	StatusCancelled = "cancelled" // canceled by the buyer; its seats have been released
)

// bookingFlow: which statuses a booking may move to from each status (state machine).
// paid, expired, and cancelled are final statuses: they cannot move anywhere.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
}

// CanMove: may a booking move from status from to status to?
func CanMove(from, to string) bool {
	return slices.Contains(bookingFlow[from], to)
}

// Booking: one ticket booking for one event
type Booking struct {
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	UserID    *int64     `json:"user_id"`        // booking owner; nil for old bookings
	Quantity  int        `json:"quantity"`       // number of tickets in this booking
	Seats     []int      `json:"seats" gorm:"-"` // seat numbers; stored in the seats table, not in bookings
	Status    string     `json:"status"`
	ExpiresAt *time.Time `json:"expires_at"` // payment deadline; nil for old bookings
	CreatedAt time.Time  `json:"created_at"`
}

// Seat: one booked seat
type Seat struct {
	ID        int64
	EventID   int64
	SeatNo    int
	BookingID int64
}

// BookingInput: what the client sends when booking
type BookingInput struct {
	// 1 to 10 seats, no duplicate numbers, every number > 0
	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
	// ErrInvalidTransition: a status change that is not in bookingFlow, e.g. paid -> cancelled
	ErrInvalidTransition = errors.New("status change not allowed")
)
