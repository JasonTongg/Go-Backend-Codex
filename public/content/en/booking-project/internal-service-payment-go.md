**What it is for:** the rules for paying a booking: who may pay, which bookings can still be paid, what the total is, and making sure a double click or a retry with the same `Idempotency-Key` never creates a second payment. The payment's result arrives later from the payment gateway through a webhook (`HandleWebhook`).

`Pay(ctx, userID, key, bookingID)`, in order:

1. Read the booking. If it is not owned by `userID` (or it is an old booking without an owner), answer `model.ErrNotFound` (404), just like `BookingService.Get`: others must not learn that the booking exists.
2. Has the key been used (`FindByKey`)? Send back the first payment, with `replayed = true`. This is checked **before** the booking status: a retry that arrives after the webhook has set the booking to `paid` still gets a copy of the first answer, not `409 not_payable`.
3. The booking must still be able to become `paid` (`model.CanMove`) and must not be past `ExpiresAt`. Otherwise, `model.ErrNotPayable` (409).
4. Total = the event price × the number of seats. The price is **always** taken from the database, never from the request, because a client could send a fake price.
5. Save a `pending` payment together with its key (`CreateWithKey`, one transaction). If another request with the same key won first, the repository returns that request's payment (`replayed = true`).

- `sameBooking`: one key is for one booking only. A key already used for another booking gets `model.ErrKeyReused` (422 `idempotency_key_reused`), both at item 2 and at item 5.
- Item 2 is only a fast path. What really protects requests arriving **at the same time** is the `PRIMARY KEY` on the `idempotency_keys` table and the one-active-payment-per-booking index, in [repository/payment.go](#booking-project--internal-repository-payment-go).
- `Pay` does not set the booking to `paid`. Our API doesn't know whether the money arrived; the payment gateway does. `HandleWebhook` passes the webhook content (whose signature the handler has already checked) to `Confirm`, which picks `updated` or `ignored` according to the state machine.
- The service depends only on three repository interfaces, so it can be tested without a database using fake in-memory repositories: [service/payment_test.go](#booking-project--internal-service-payment-test-go).

Real result from the slides, step 37, `go test` with `-v` and no database: all six cases pass (`--- PASS: TestPay/owner_pays`, `same_key_again`, `same_key,_other_booking`, `not_the_owner`, `hold_expired`, `already_paid`). If the `ExpiresAt` check at item 3 is removed, the test fails right away with `--- FAIL: TestPay/hold_expired` and `payment_test.go:84: err = <nil>, want booking cannot be paid`.

Examples with curl are in [docs/curl.md](#booking-project--docs-curl-md).

**In the slides:** created in step 16 (simulated: the money counts as received right away, the booking becomes `paid` immediately), the `Idempotency-Key` with `FindByKey`, `CreateWithKey`, and `sameBooking` in step 17, `pending` payments and `HandleWebhook` in step 18, `model.CanMove` and `WebhookResult` in step 21, then the owner check at the start of `Pay` in step 26 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package service

import (
	"context"
	"time"

	"booking/internal/model"
	"booking/internal/repository"
)

// PaymentService: pays for bookings
type PaymentService struct {
	bookings repository.BookingRepository
	events   repository.EventRepository
	payments repository.PaymentRepository
}

func NewPaymentService(bookings repository.BookingRepository, events repository.EventRepository, payments repository.PaymentRepository) *PaymentService {
	return &PaymentService{bookings: bookings, events: events, payments: payments}
}

// Pay creates a payment (status pending) once per key. A repeated request with the same key
// gets the same payment (replayed = true). The result comes later via webhook.
func (s *PaymentService) Pay(ctx context.Context, userID int64, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. only the booking owner may pay for it
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Payment{}, false, model.ErrNotFound
	}
	// 2. has this key been used? send back the first result
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 3. the booking must still be able to become paid, and not be past its deadline
	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 4. compute the total: ticket price x number of seats
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 5. the payment waits to hear from the payment gateway; the key and payment are saved together
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentPending}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: one key is only for one booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}

// HandleWebhook records the payment result sent by the payment gateway
func (s *PaymentService) HandleWebhook(ctx context.Context, ev model.WebhookEvent) (model.WebhookResult, error) {
	return s.payments.Confirm(ctx, ev.PaymentID, ev.Status)
}
```
