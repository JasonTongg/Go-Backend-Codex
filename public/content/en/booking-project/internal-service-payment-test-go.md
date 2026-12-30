```go
package service

import (
	"context"
	"errors"
	"testing"
	"time"

	"booking/internal/model"
	"booking/internal/repository"
)

// Fake in-memory repository: service tests are fast and need no database.
// The interface is embedded, so we only write the methods Pay uses;
// other methods we did not write will panic if called (a sign the test is wrong).
type fakeBookings struct {
	repository.BookingRepository
	rows map[int64]model.Booking
}

func (f *fakeBookings) Get(_ context.Context, id int64) (model.Booking, error) {
	b, ok := f.rows[id]
	if !ok {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

type fakeEvents struct {
	repository.EventRepository
}

func (f *fakeEvents) Get(_ context.Context, id int64) (model.Event, error) {
	return model.Event{ID: id, Price: 150000}, nil
}

type fakePayments struct {
	repository.PaymentRepository
	byKey map[string]model.Payment
}

func (f *fakePayments) FindByKey(_ context.Context, key string) (model.Payment, bool, error) {
	p, ok := f.byKey[key]
	return p, ok, nil
}

func (f *fakePayments) CreateWithKey(_ context.Context, key string, p *model.Payment) (bool, error) {
	p.ID = int64(len(f.byKey) + 1)
	f.byKey[key] = *p
	return false, nil
}

func TestPay(t *testing.T) {
	ani, budi := int64(1), int64(2)
	later, earlier := time.Now().Add(5*time.Minute), time.Now().Add(-time.Minute)
	bookings := &fakeBookings{rows: map[int64]model.Booking{
		10: {ID: 10, EventID: 1, UserID: &ani, Quantity: 2, Status: model.StatusPending, ExpiresAt: &later},
		11: {ID: 11, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPending, ExpiresAt: &earlier},
		12: {ID: 12, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPaid, ExpiresAt: &later},
	}}
	svc := NewPaymentService(bookings, &fakeEvents{}, &fakePayments{byKey: map[string]model.Payment{}})
	ctx := context.Background()

	// row order matters: the "same key again" row uses the key from the first row
	tests := []struct {
		name         string
		user         int64
		key          string
		booking      int64
		wantErr      error
		wantReplayed bool
	}{
		{"owner pays", ani, "key-1", 10, nil, false},
		{"same key again", ani, "key-1", 10, nil, true},
		{"same key, other booking", ani, "key-1", 12, model.ErrKeyReused, false},
		{"not the owner", budi, "key-2", 10, model.ErrNotFound, false},
		{"hold expired", ani, "key-3", 11, model.ErrNotPayable, false},
		{"already paid", ani, "key-4", 12, model.ErrNotPayable, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			p, replayed, err := svc.Pay(ctx, tt.user, tt.key, tt.booking)
			if !errors.Is(err, tt.wantErr) {
				t.Fatalf("err = %v, want %v", err, tt.wantErr)
			}
			if replayed != tt.wantReplayed {
				t.Errorf("replayed = %v, want %v", replayed, tt.wantReplayed)
			}
			if err == nil && p.Amount != 300000 { // 2 seats x 150000
				t.Errorf("amount = %d, want 300000", p.Amount)
			}
		})
	}
}
```

**What it is for:** a unit test for `PaymentService.Pay` in [service/payment.go](#booking-project--internal-service-payment-go), **without a database**: the owner, deadline, status, and `Idempotency-Key` rules are checked in milliseconds with fake in-memory repositories.

The fake repositories use **interface embedding**: `fakeBookings` holds a `repository.BookingRepository` (with a nil value), so it automatically satisfies that interface. We only write the methods `Pay` really uses:

| Fake | Methods written | Contents |
|---|---|---|
| `fakeBookings` | `Get` | a booking from the `rows` map, or `ErrNotFound` |
| `fakeEvents` | `Get` | any event, priced 150000 |
| `fakePayments` | `FindByKey`, `CreateWithKey` | the `byKey` map; a new payment gets the next id |

- Any other method that isn't written panics when called, because the interface inside is nil. That is a sign the test needs updating because `Pay` changed.
- This trick works because `NewPaymentService` asks for repository **interfaces**, not GORM structs.

The data: booking 10 can still be paid (2 seats, deadline 5 minutes from now), booking 11 is past its deadline, booking 12 is already `paid`. All three belong to `ani` (user 1).

| Case | User | Key | Booking | Must |
|---|---|---|---|---|
| `owner pays` | `ani` | `key-1` | 10 | succeed, `amount` 300000 (2 seats x 150000) |
| `same key again` | `ani` | `key-1` | 10 | resend the first result, `replayed = true` |
| `same key, other booking` | `ani` | `key-1` | 12 | `ErrKeyReused` |
| `not the owner` | `budi` | `key-2` | 10 | `ErrNotFound`, not 403, so others can't tell the booking exists |
| `hold expired` | `ani` | `key-3` | 11 | `ErrNotPayable` |
| `already paid` | `ani` | `key-4` | 12 | `ErrNotPayable` |

- The row order matters: `same key again` and `same key, other booking` use the key stored by the first row (it says so in the comment).
- `t.Fatalf` when the error is wrong: the `replayed` and `amount` checks after it no longer mean anything. `amount` is only checked when there is no error.
- What this test does **not** prove: two simultaneous clicks with the same key still produce one payment. The database guards that (the `idempotency_keys` table), and `fakePayments` doesn't imitate that behaviour.

Real result in the slides (step 37):

```text
=== RUN   TestPay
--- PASS: TestPay (0.00s)
    --- PASS: TestPay/owner_pays (0.00s)
    --- PASS: TestPay/same_key_again (0.00s)
    --- PASS: TestPay/same_key,_other_booking (0.00s)
    --- PASS: TestPay/not_the_owner (0.00s)
    --- PASS: TestPay/hold_expired (0.00s)
    --- PASS: TestPay/already_paid (0.00s)
PASS
```

Then the deadline check in `Pay` was removed. The integration test from step 36 still passed, but this test catches it right away, with a case name that says what broke:

```text
--- FAIL: TestPay (0.00s)
    --- FAIL: TestPay/hold_expired (0.00s)
        payment_test.go:84: err = <nil>, want booking cannot be paid
FAIL
```

See [Binding Interfaces](#wire--binding-interface) and [Testing Basics](#dasar-go--testing).

**In the slides:** created in step 37 ([Ticket Booking API: From Zero](#booking--slides)).
