```go
package model

import "testing"

// The table holds all the important cases; one row = one case
func TestCanMove(t *testing.T) {
	tests := []struct {
		from, to string
		want     bool
	}{
		{StatusPending, StatusPaid, true},
		{StatusPending, StatusExpired, true},
		{StatusPending, StatusCancelled, true},
		{StatusPaid, StatusCancelled, false}, // already paid cannot be canceled
		{StatusExpired, StatusPaid, false},   // late payment
		{StatusCancelled, StatusPending, false},
	}
	for _, tt := range tests {
		if got := CanMove(tt.from, tt.to); got != tt.want {
			t.Errorf("CanMove(%q, %q) = %v, want %v", tt.from, tt.to, got, tt.want)
		}
	}
}
```

**What it is for:** a unit test for `CanMove`, the booking status transition rule in [model/booking.go](#booking-project--internal-model-booking-go). If someone changes `bookingFlow` one day and accidentally lets an `expired` booking become `paid`, this test fails right away.

The **table-driven test** pattern: each row in `tests` is one case, and one `for` checks them all. Adding a case only means adding one row.

| From | To | Result | Why |
|---|---|---|---|
| `pending` | `paid` | allowed | the payment succeeded in time |
| `pending` | `expired` | allowed | the worker releases unpaid seats |
| `pending` | `cancelled` | allowed | the buyer cancels |
| `paid` | `cancelled` | not allowed | a paid booking can't be cancelled |
| `expired` | `paid` | not allowed | the money came too late, the seats may already belong to someone else |
| `cancelled` | `pending` | not allowed | a finished booking doesn't come back to life |

- The `expired` → `paid` row guards against the bug from step 20: a booking became `paid` **without seats** because the webhook arrived after the deadline.
- `t.Errorf`, not `t.Fatalf`: if one row is wrong, the other rows are still checked, so every broken case shows up at once.
- The failure message uses the format `CanMove(%q, %q) = %v, want %v`, so you see right away which case broke.
- This test needs no database or anything besides Go, so it finishes in milliseconds.

Real result in the slides (step 37), `go test ./... -count=1` without a database:

```text
ok  	booking/internal/model	0.003s
```

See [Testing Basics](#dasar-go--testing).

**In the slides:** created in step 37, for the state machine from steps 21 and 22 ([Ticket Booking API: From Zero](#booking--slides)).
