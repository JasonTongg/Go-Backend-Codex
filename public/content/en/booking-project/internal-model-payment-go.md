**What it is for:** the shape of a payment, the rules for moving its status, the idempotency key, and the body of a webhook from the payment gateway.

| Status | Meaning | May move to |
|---|---|---|
| `pending` | payment created, waiting for news from the payment gateway | `succeeded`, `failed`, `refund_needed` |
| `succeeded` | money received, the booking becomes `paid` | (final status) |
| `failed` | declined, for example not enough balance | (final status) |
| `refund_needed` | money came in, but the booking is already `expired` or `cancelled` | (final status) |

- `CanMovePayment` is used by `Confirm` in [repository/payment.go](#booking-project--internal-repository-payment-go). A repeated or late webhook (for example `failed` after `succeeded`) doesn't pass: nothing changes, and `WebhookResult.Result` holds `"ignored"`. The answer is still 200, so the payment gateway stops resending.
- The payment gateway never sends `refund_needed`: `WebhookEvent.Status` only accepts `oneof=succeeded failed`. `Confirm` picks it itself, when the booking can no longer become `paid`.
- `Amount` = ticket price x number of seats, computed by the server from the database. The client never sends a price.
- `IdempotencyKey`: one row per `Idempotency-Key` header. `PaymentID` is a pointer, because the key is stored first, then the payment. This struct has no `json` tags, because it is never sent to the client.

| Error | HTTP answer | When |
|---|---|---|
| `ErrNotPayable` | 409 `not_payable` | the booking is no longer `pending`, or its deadline has passed |
| `ErrKeyReused` | 422 `idempotency_key_reused` | the same key is used for another booking |
| `ErrPaymentExists` | 409 `payment_exists` | the booking already has a `pending` or `succeeded` payment |
| `ErrBadSignature` | 401 `bad_signature` | the webhook signature is wrong, or its timestamp is outside `webhook_tolerance` |

Real result in step 22: the webhook `{"payment_id":9,"status":"succeeded"}` is sent twice, then a late `failed`. The answers are `"result":"updated"`, then `"result":"ignored"` twice, and payment 9 stays `succeeded`. Payment 10, whose money arrived after booking 11 was `expired`, became `"status":"refund_needed"`.

**In the slides:** created in step 16 (`Payment`, `PaymentSucceeded`, `ErrNotPayable`), `IdempotencyKey` and `ErrKeyReused` in step 17, `PaymentPending`, `PaymentFailed`, and `WebhookEvent` in step 18, `ErrBadSignature` in step 19, `PaymentRefundNeeded`, `paymentFlow`, `CanMovePayment`, and `WebhookResult` in step 21, `ErrPaymentExists` in step 23 ([Ticket Booking API: From Zero](#booking--slides)).

```go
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
```
