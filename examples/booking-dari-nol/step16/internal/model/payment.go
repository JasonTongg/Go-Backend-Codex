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

// IdempotencyKey: key dari header Idempotency-Key, dan pembayaran yang dibuat dengan key itu
type IdempotencyKey struct {
	Key       string `gorm:"primaryKey"`
	BookingID int64
	PaymentID *int64 // diisi setelah pembayarannya tersimpan
	CreatedAt time.Time
}

var (
	// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
	ErrNotPayable = errors.New("booking cannot be paid")
	// ErrKeyReused: Idempotency-Key yang sama dipakai untuk booking lain
	ErrKeyReused = errors.New("idempotency key was used for another request")
)
