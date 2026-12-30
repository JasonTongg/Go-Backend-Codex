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

**Kegunaan:** unit test untuk `Verify` di [payment/signature.go](#booking-project--internal-payment-signature-go): webhook yang benar diterima, dan setiap cara memalsukan atau mengirim ulang webhook ditolak dengan `ErrBadSignature` (yang dijawab handler dengan `401 bad_signature`).

| Kasus | Yang diubah | Hasil |
|---|---|---|
| `valid` | tidak ada | diterima (`nil`) |
| `wrong secret` | server memakai secret lain | `ErrBadSignature` |
| `body changed` | `payment_id` 1 diganti 2, tanda tangan tetap yang lama | `ErrBadSignature` |
| `too old` | timestamp 6 menit lalu, toleransi 5 menit | `ErrBadSignature` (replay attack) |
| `not a number` | timestamp `"kemarin"` | `ErrBadSignature` |

- `now` tetap (`time.Unix(1_800_000_000, 0)`) dan dikirim sebagai parameter ke `Verify`. Karena `Verify` tidak memanggil `time.Now()` sendiri, hasil test selalu sama kapan pun dijalankan, dan kasus "terlalu lama" bisa dibuat tanpa menunggu 6 menit.
- Tanda tangan `good` dibuat dengan `Sign`, fungsi yang juga dipakai [cmd/fakepay](#booking-project--cmd-fakepay-main-go).
- `errors.Is(err, model.ErrBadSignature)`: `Verify` membungkus alasannya (misalnya `signature mismatch`) dengan `%w`, tapi test cukup memeriksa jenis error-nya.
- `t.Run(tt.name, ...)` membuat **subtest**: setiap kasus punya nama sendiri di output, dan bisa dijalankan sendirian dengan `go test -run TestVerify/too_old`.

Hasil asli di slide (langkah 37), `go test ./... -count=1` tanpa database:

```text
ok  	booking/internal/payment	0.003s
```

Lihat [Testing Dasar](#dasar-go--testing).

**Di slide:** dibuat di langkah 37, untuk tanda tangan HMAC dari langkah 19 dan 20 ([API Booking Tiket: Dari Nol](#booking--slides)).
