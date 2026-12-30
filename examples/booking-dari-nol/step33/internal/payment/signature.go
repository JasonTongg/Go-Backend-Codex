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

// Sign membuat tanda tangan webhook: HMAC-SHA256(secret, timestamp + "." + body), ditulis sebagai hex.
// Hanya yang tahu secret yang bisa membuatnya. Dipakai payment gateway (dan cmd/fakepay).
func Sign(secret, timestamp string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write([]byte(timestamp + "."))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify dipakai API kita: tanda tangan harus cocok, dan timestamp tidak boleh terlalu lama
// (supaya webhook lama yang direkam orang tidak bisa dikirim ulang).
func Verify(secret, timestamp, signature string, body []byte, now time.Time, tolerance time.Duration) error {
	sec, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return fmt.Errorf("%w: bad timestamp", model.ErrBadSignature)
	}
	if age := now.Sub(time.Unix(sec, 0)); age > tolerance || age < -tolerance {
		return fmt.Errorf("%w: timestamp too old or in the future", model.ErrBadSignature)
	}
	want := Sign(secret, timestamp, body)
	// hmac.Equal membandingkan dengan waktu yang sama panjang, jadi tidak membocorkan berapa huruf yang cocok
	if !hmac.Equal([]byte(want), []byte(signature)) {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
