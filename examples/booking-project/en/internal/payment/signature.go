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
