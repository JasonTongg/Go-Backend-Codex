**Kegunaan:** memastikan webhook `POST /webhooks/payments` benar-benar dari payment gateway. Alamat webhook bisa dipanggil siapa saja, jadi tanpa tanda tangan orang iseng cukup mengirim "pembayaran 6 `succeeded`" untuk mendapat kursi tanpa membayar.

| Fungsi | Dipakai oleh | Yang dilakukan |
|---|---|---|
| `Sign` | payment gateway (di project ini: `cmd/fakepay`) | HMAC-SHA256 dari `timestamp + "." + body` dengan `secret`, ditulis sebagai hex |
| `Verify` | handler webhook di `handler/payment.go` | cek timestamp, hitung ulang tanda tangan, lalu bandingkan |

- **HMAC** butuh `secret` yang hanya diketahui payment gateway dan API kita (`payment.webhook_secret`, diisi lewat env `APP_PAYMENT_WEBHOOK_SECRET`). Tanpa secret itu, tanda tangan yang benar tidak bisa dibuat. Satu huruf saja di body diubah, tanda tangannya berubah total.
- Timestamp ikut ditandatangani, jadi tidak bisa diganti tanpa merusak tanda tangan.
- Webhook yang lebih tua (atau lebih "masa depan") dari `tolerance` ditolak (`payment.webhook_tolerance`, 5 menit). Tanpa ini, orang yang pernah menyadap satu webhook asli bisa mengirimnya ulang kapan saja (**replay attack**).
- `hmac.Equal`, bukan `==`: `==` berhenti di huruf pertama yang berbeda, jadi lama prosesnya membocorkan berapa huruf yang sudah cocok. `hmac.Equal` selalu butuh waktu yang sama.
- Semua kegagalan membungkus `model.ErrBadSignature` dengan `%w` dan alasan yang berbeda (`bad timestamp`, `timestamp too old or in the future`, `signature mismatch`). Handler menulis alasannya di log, dan client hanya menerima `401 bad_signature`.
- Tanda tangan dihitung dari byte body yang **persis**. Karena itu handler membaca body mentah dulu (`io.ReadAll`), baru mengubahnya menjadi struct setelah `Verify` lolos.
- Package ini tidak tahu apa-apa soal Gin atau database, jadi mudah dites: [payment/signature_test.go](#booking-project--internal-payment-signature-test-go) mencoba tanda tangan benar, secret salah, body diubah, timestamp terlalu lama, dan timestamp yang bukan angka.

```anim
{
  "title": "Webhook bertanda tangan",
  "layout": "sequence",
  "nodes": [
    {"id": "gw", "label": "gateway"},
    {"id": "api", "label": "API kita", "sub": "Verify"},
    {"id": "evil", "label": "orang iseng"}
  ],
  "edges": [
    {"from": "gw", "to": "gw", "id": "sign", "label": "Sign"},
    {"from": "gw", "to": "api", "id": "send", "label": "body + ts + sig"},
    {"from": "api", "to": "gw", "id": "ok", "label": "200", "dashed": true},
    {"from": "evil", "to": "api", "id": "fake", "label": "sig tebakan"},
    {"from": "api", "to": "evil", "id": "rej", "label": "401", "dashed": true},
    {"from": "evil", "to": "api", "id": "old", "label": "rekaman lama"},
    {"from": "api", "to": "evil", "id": "rej2", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["gw"], "edges": ["sign"], "text": "Payment gateway menghitung `Sign(secret, timestamp, body)`: HMAC-SHA256 dari `timestamp + \".\" + body`, ditulis sebagai hex."},
    {"nodes": ["gw", "api"], "edges": ["send"], "token": {"edge": "send", "label": "sig"}, "text": "Body dikirim bersama header `X-Webhook-Timestamp` dan `X-Webhook-Signature`."},
    {"nodes": ["api", "gw"], "edges": ["ok"], "token": {"edge": "ok", "label": "200"}, "text": "`Verify` mengecek umur timestamp, menghitung ulang tanda tangan dengan secret yang sama, lalu membandingkannya dengan `hmac.Equal`. Cocok, jadi webhook diproses."},
    {"nodes": ["evil", "api"], "edges": ["fake", "rej"], "token": {"edge": "rej", "label": "401"}, "text": "Orang yang tidak tahu secret hanya bisa menebak tanda tangan. Hasil hitungan ulang tidak cocok (`signature mismatch`), jadi dijawab 401."},
    {"nodes": ["evil", "api"], "edges": ["old", "rej2"], "token": {"edge": "rej2", "label": "401"}, "text": "Webhook asli yang direkam lalu dikirim ulang nanti juga ditolak, karena timestamp-nya lebih tua dari `tolerance`."}
  ]
}
```

Hasil asli di slide langkah 20: curl dengan `X-Webhook-Signature: 1234abcd`, lalu `fakepay -age 10m` (webhook seolah-olah dikirim 10 menit lalu). Keduanya dijawab `401 bad_signature`, dan log server menulis alasannya: `webhook rejected: invalid webhook signature: signature mismatch` dan `webhook rejected: invalid webhook signature: timestamp too old or in the future`.

Cara handler memakainya ada di [handler/payment.go](#booking-project--internal-handler-payment-go), dan pengirim palsunya di [cmd/fakepay/main.go](#booking-project--cmd-fakepay-main-go).

**Di slide:** dibuat di langkah 19 (HMAC atas body), lalu timestamp dan `hmac.Equal` di langkah 20 ([API Booking Tiket: Dari Nol](#booking--slides)).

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
```
