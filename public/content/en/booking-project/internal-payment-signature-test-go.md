```go
package payment

import (
	"errors"
	"strconv"
	"testing"
	"time"

	"booking/internal/model"
)

func TestVerify(t *testing.T) {
	const secret = "rahasia-untuk-tes-saja-panjang-sekali"
	now := time.Unix(1_800_000_000, 0)
	ts := strconv.FormatInt(now.Unix(), 10)
	body := []byte(`{"payment_id":1,"status":"succeeded"}`)
	good := Sign(secret, ts, body)

	tests := []struct {
		name      string
		secret    string
		timestamp string
		signature string
		body      []byte
		wantErr   bool
	}{
		{"valid", secret, ts, good, body, false},
		{"wrong secret", "rahasia-lain", ts, good, body, true},
		{"body changed", secret, ts, good, []byte(`{"payment_id":2,"status":"succeeded"}`), true},
		{"too old", secret, strconv.FormatInt(now.Add(-6*time.Minute).Unix(), 10), good, body, true},
		{"not a number", secret, "kemarin", good, body, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := Verify(tt.secret, tt.timestamp, tt.signature, tt.body, now, 5*time.Minute)
			if tt.wantErr && !errors.Is(err, model.ErrBadSignature) {
				t.Errorf("err = %v, want ErrBadSignature", err)
			}
			if !tt.wantErr && err != nil {
				t.Errorf("err = %v, want nil", err)
			}
		})
	}
}
```

**What it is for:** a unit test for `Verify` in [payment/signature.go](#booking-project--internal-payment-signature-go): a correct webhook is accepted, and every way of forging or resending a webhook is rejected with `ErrBadSignature` (which the handler answers with `401 bad_signature`).

| Case | What changes | Result |
|---|---|---|
| `valid` | nothing | accepted (`nil`) |
| `wrong secret` | the server uses another secret | `ErrBadSignature` |
| `body changed` | `payment_id` 1 changed to 2, the old signature kept | `ErrBadSignature` |
| `too old` | timestamp 6 minutes ago, tolerance 5 minutes | `ErrBadSignature` (replay attack) |
| `not a number` | timestamp `"kemarin"` | `ErrBadSignature` |

- `now` is fixed (`time.Unix(1_800_000_000, 0)`) and passed to `Verify` as a parameter. Because `Verify` doesn't call `time.Now()` itself, the test gives the same result whenever it runs, and the "too old" case needs no 6-minute wait.
- The `good` signature is made with `Sign`, the function [cmd/fakepay](#booking-project--cmd-fakepay-main-go) uses too.
- `errors.Is(err, model.ErrBadSignature)`: `Verify` wraps the reason (for example `signature mismatch`) with `%w`, but the test only needs to check the kind of error.
- `t.Run(tt.name, ...)` creates a **subtest**: each case has its own name in the output, and can be run on its own with `go test -run TestVerify/too_old`.

Real result in the slides (step 37), `go test ./... -count=1` without a database:

```text
ok  	booking/internal/payment	0.003s
```

See [Testing Basics](#dasar-go--testing).

**In the slides:** created in step 37, for the HMAC signature from steps 19 and 20 ([Ticket Booking API: From Zero](#booking--slides)).
