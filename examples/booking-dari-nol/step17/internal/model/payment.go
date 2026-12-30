package model

import (
	"errors"
	"time"
)

// Status pembayaran
const (
	PaymentPending   = "pending"   // menunggu kabar dari payment gateway
	PaymentSucceeded = "succeeded" // uang sudah diterima
	PaymentFailed    = "failed"    // ditolak, misalnya saldo kurang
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

// WebhookEvent: isi webhook dari payment gateway
type WebhookEvent struct {
	PaymentID int64  `json:"payment_id" binding:"required,gt=0"`
	Status    string `json:"status" binding:"required,oneof=succeeded failed"`
}

var (
	// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
	ErrNotPayable = errors.New("booking cannot be paid")
	// ErrKeyReused: Idempotency-Key yang sama dipakai untuk booking lain
	ErrKeyReused = errors.New("idempotency key was used for another request")
	// ErrBadSignature: webhook tidak bisa dibuktikan berasal dari payment gateway
	ErrBadSignature = errors.New("invalid webhook signature")
)
