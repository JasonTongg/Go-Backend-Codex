package model

import (
	"errors"
	"slices"
	"time"
)

// Status booking
const (
	StatusPending   = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
	StatusPaid      = "paid"
	StatusExpired   = "expired"   // tidak dibayar tepat waktu; kursinya sudah dilepas
	StatusCancelled = "cancelled" // dibatalkan pembeli; kursinya sudah dilepas
)

// bookingFlow: ke status mana booking boleh pindah dari setiap status (state machine).
// paid, expired, dan cancelled adalah status akhir: tidak bisa pindah ke mana pun.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
}

// CanMove: bolehkah booking pindah dari status from ke status to?
func CanMove(from, to string) bool {
	return slices.Contains(bookingFlow[from], to)
}

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	UserID    *int64     `json:"user_id"`        // pemilik booking; nil untuk booking lama
	Quantity  int        `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int      `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
	Status    string     `json:"status"`
	ExpiresAt *time.Time `json:"expires_at"` // batas waktu bayar; nil untuk booking lama
	CreatedAt time.Time  `json:"created_at"`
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
	// 1 sampai 10 kursi, tidak boleh ada nomor yang sama, setiap nomor > 0
	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
	// ErrInvalidTransition: perpindahan status yang tidak ada di bookingFlow, misalnya paid -> cancelled
	ErrInvalidTransition = errors.New("status change not allowed")
)
