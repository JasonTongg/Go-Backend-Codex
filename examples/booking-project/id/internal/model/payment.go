package model

import (
	"errors"
	"slices"
	"time"
)

// Status pembayaran
const (
	PaymentPending   = "pending"   // menunggu kabar dari payment gateway
	PaymentSucceeded = "succeeded" // uang sudah diterima
	PaymentFailed    = "failed"    // ditolak, misalnya saldo kurang
	// PaymentRefundNeeded: uang masuk, tapi bookingnya sudah expired atau cancelled: uang harus dikembalikan
	PaymentRefundNeeded = "refund_needed"
)

// paymentFlow: state machine pembayaran. Hanya pending yang boleh berubah.
var paymentFlow = map[string][]string{
	PaymentPending: {PaymentSucceeded, PaymentFailed, PaymentRefundNeeded},
}

// CanMovePayment: bolehkah pembayaran pindah dari status from ke status to?
func CanMovePayment(from, to string) bool {
	return slices.Contains(paymentFlow[from], to)
}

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

// WebhookResult: jawaban untuk payment gateway. Result "ignored" = webhook ulangan atau terlambat.
type WebhookResult struct {
	Result  string  `json:"result"`
	Payment Payment `json:"payment"`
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
	// ErrPaymentExists: booking ini sudah punya pembayaran yang sedang berjalan atau sudah berhasil
	ErrPaymentExists = errors.New("booking already has an active payment")
	// ErrBadSignature: webhook tidak bisa dibuktikan berasal dari payment gateway
	ErrBadSignature = errors.New("invalid webhook signature")
)
