package model

import (
	"errors"
	"slices"
	"time"
)

// Payment status
const (
	PaymentPending   = "pending"   // waiting to hear from the payment gateway
	PaymentSucceeded = "succeeded" // money received
	PaymentFailed    = "failed"    // rejected, e.g. insufficient balance
	// PaymentRefundNeeded: money received, but the booking is already expired or cancelled: the money must be returned
	PaymentRefundNeeded = "refund_needed"
)

// paymentFlow: the payment state machine. Only pending may change.
var paymentFlow = map[string][]string{
	PaymentPending: {PaymentSucceeded, PaymentFailed, PaymentRefundNeeded},
}

// CanMovePayment: may a payment move from status from to status to?
func CanMovePayment(from, to string) bool {
	return slices.Contains(paymentFlow[from], to)
}

// Payment: one payment for one booking
type Payment struct {
	ID        int64     `json:"id"`
	BookingID int64     `json:"booking_id"`
	Amount    int64     `json:"amount"` // ticket price x number of seats, in rupiah
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
}

// IdempotencyKey: the key from the Idempotency-Key header, and the payment created with that key
type IdempotencyKey struct {
	Key       string `gorm:"primaryKey"`
	BookingID int64
	PaymentID *int64 // filled in after the payment is saved
	CreatedAt time.Time
}

// WebhookResult: the response for the payment gateway. Result "ignored" = a repeated or late webhook.
type WebhookResult struct {
	Result  string  `json:"result"`
	Payment Payment `json:"payment"`
}

// WebhookEvent: the webhook content from the payment gateway
type WebhookEvent struct {
	PaymentID int64  `json:"payment_id" binding:"required,gt=0"`
	Status    string `json:"status" binding:"required,oneof=succeeded failed"`
}

var (
	// ErrNotPayable: the booking cannot be paid, e.g. already paid or already expired
	ErrNotPayable = errors.New("booking cannot be paid")
	// ErrKeyReused: the same Idempotency-Key was used for another booking
	ErrKeyReused = errors.New("idempotency key was used for another request")
	// ErrPaymentExists: this booking already has a payment that is in progress or has succeeded
	ErrPaymentExists = errors.New("booking already has an active payment")
	// ErrBadSignature: the webhook cannot be proven to come from the payment gateway
	ErrBadSignature = errors.New("invalid webhook signature")
)
