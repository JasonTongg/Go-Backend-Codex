package payment

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"fmt"

	"booking/internal/model"
)

// Sign membuat tanda tangan webhook: HMAC-SHA256(secret, body), ditulis sebagai hex.
// Hanya yang tahu secret yang bisa membuatnya. Dipakai payment gateway (dan cmd/fakepay).
func Sign(secret string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify dipakai API kita: hitung ulang tanda tangan dari body, lalu bandingkan dengan yang dikirim
func Verify(secret, signature string, body []byte) error {
	if Sign(secret, body) != signature {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
