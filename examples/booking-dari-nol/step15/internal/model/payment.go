package model

import (
	"errors"
	"time"
)

// Status pembayaran
const (
	PaymentSucceeded = "succeeded" // uang sudah diterima
)

// Payment: satu pembayaran untuk satu booking
type Payment struct {
	ID        int64     `json:"id"`
	BookingID int64     `json:"booking_id"`
	Amount    int64     `json:"amount"` // harga tiket x jumlah kursi, dalam rupiah
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
}

// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
var ErrNotPayable = errors.New("booking cannot be paid")
