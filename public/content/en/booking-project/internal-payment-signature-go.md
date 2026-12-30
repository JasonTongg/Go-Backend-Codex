**What it is for:** making sure the `POST /webhooks/payments` webhook really comes from the payment gateway. Anyone can call the webhook address, so without a signature a prankster only has to send "payment 6 `succeeded`" to get seats without paying.

| Function | Used by | What it does |
|---|---|---|
| `Sign` | the payment gateway (in this project: `cmd/fakepay`) | HMAC-SHA256 of `timestamp + "." + body` with `secret`, written as hex |
| `Verify` | the webhook handler in `handler/payment.go` | check the timestamp, compute the signature again, then compare |

- **HMAC** needs a `secret` that only the payment gateway and our API know (`payment.webhook_secret`, set through the env `APP_PAYMENT_WEBHOOK_SECRET`). Without that secret, a correct signature cannot be made. Change a single letter of the body and the signature changes completely.
- The timestamp is signed too, so it cannot be swapped without breaking the signature.
- A webhook older (or further in the "future") than `tolerance` is rejected (`payment.webhook_tolerance`, 5 minutes). Without this, someone who once intercepted one real webhook could resend it at any time (a **replay attack**).
- `hmac.Equal`, not `==`: `==` stops at the first letter that differs, so the time it takes leaks how many letters already match. `hmac.Equal` always takes the same time.
- Every failure wraps `model.ErrBadSignature` with `%w` and a different reason (`bad timestamp`, `timestamp too old or in the future`, `signature mismatch`). The handler writes the reason to the log, and the client only gets `401 bad_signature`.
- The signature is computed from the **exact** body bytes. That is why the handler reads the raw body first (`io.ReadAll`), and only turns it into a struct after `Verify` passes.
- This package knows nothing about Gin or the database, so it is easy to test: [payment/signature_test.go](#booking-project--internal-payment-signature-test-go) tries a correct signature, a wrong secret, a changed body, a timestamp that is too old, and a timestamp that is not a number.

```anim
{
  "title": "A signed webhook",
  "layout": "sequence",
  "nodes": [
    {"id": "gw", "label": "gateway"},
    {"id": "api", "label": "our API", "sub": "Verify"},
    {"id": "evil", "label": "prankster"}
  ],
  "edges": [
    {"from": "gw", "to": "gw", "id": "sign", "label": "Sign"},
    {"from": "gw", "to": "api", "id": "send", "label": "body + ts + sig"},
    {"from": "api", "to": "gw", "id": "ok", "label": "200", "dashed": true},
    {"from": "evil", "to": "api", "id": "fake", "label": "guessed sig"},
    {"from": "api", "to": "evil", "id": "rej", "label": "401", "dashed": true},
    {"from": "evil", "to": "api", "id": "old", "label": "replayed"},
    {"from": "api", "to": "evil", "id": "rej2", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["gw"], "edges": ["sign"], "text": "The payment gateway computes `Sign(secret, timestamp, body)`: HMAC-SHA256 of `timestamp + \".\" + body`, written as hex."},
    {"nodes": ["gw", "api"], "edges": ["send"], "token": {"edge": "send", "label": "sig"}, "text": "The body is sent with the headers `X-Webhook-Timestamp` and `X-Webhook-Signature`."},
    {"nodes": ["api", "gw"], "edges": ["ok"], "token": {"edge": "ok", "label": "200"}, "text": "`Verify` checks the timestamp's age, computes the signature again with the same secret, then compares them with `hmac.Equal`. They match, so the webhook is processed."},
    {"nodes": ["evil", "api"], "edges": ["fake", "rej"], "token": {"edge": "rej", "label": "401"}, "text": "Someone who doesn't know the secret can only guess the signature. The recomputed one doesn't match (`signature mismatch`), so the answer is 401."},
    {"nodes": ["evil", "api"], "edges": ["old", "rej2"], "token": {"edge": "rej2", "label": "401"}, "text": "A real webhook that was recorded and resent later is rejected too, because its timestamp is older than `tolerance`."}
  ]
}
```

Real result from the slides, step 20: curl with `X-Webhook-Signature: 1234abcd`, then `fakepay -age 10m` (a webhook that looks as if it was sent 10 minutes ago). Both get `401 bad_signature`, and the server log writes the reason: `webhook rejected: invalid webhook signature: signature mismatch` and `webhook rejected: invalid webhook signature: timestamp too old or in the future`.

How the handler uses it is in [handler/payment.go](#booking-project--internal-handler-payment-go), and the fake sender is in [cmd/fakepay/main.go](#booking-project--cmd-fakepay-main-go).

**In the slides:** created in step 19 (HMAC over the body), then the timestamp and `hmac.Equal` in step 20 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package payment

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"strconv"
	"time"

	"booking/internal/model"
)

// Sign creates the webhook signature: HMAC-SHA256(secret, timestamp + "." + body), written as hex.
// Only someone who knows the secret can create it. Used by the payment gateway (and cmd/fakepay).
func Sign(secret, timestamp string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write([]byte(timestamp + "."))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify is used by our API: the signature must match, and the timestamp must not be too old
// (so an old webhook someone recorded cannot be sent again).
func Verify(secret, timestamp, signature string, body []byte, now time.Time, tolerance time.Duration) error {
	sec, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return fmt.Errorf("%w: bad timestamp", model.ErrBadSignature)
	}
	if age := now.Sub(time.Unix(sec, 0)); age > tolerance || age < -tolerance {
		return fmt.Errorf("%w: timestamp too old or in the future", model.ErrBadSignature)
	}
	want := Sign(secret, timestamp, body)
	// hmac.Equal compares in constant time, so it does not leak how many characters match
	if !hmac.Equal([]byte(want), []byte(signature)) {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
```
