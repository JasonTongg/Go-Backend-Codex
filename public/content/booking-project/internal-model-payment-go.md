**Kegunaan:** bentuk data pembayaran, aturan perpindahan statusnya, key idempotency, dan isi webhook dari payment gateway.

| Status | Artinya | Boleh pindah ke |
|---|---|---|
| `pending` | pembayaran dibuat, menunggu kabar dari payment gateway | `succeeded`, `failed`, `refund_needed` |
| `succeeded` | uang diterima, booking menjadi `paid` | (status akhir) |
| `failed` | ditolak, misalnya saldo kurang | (status akhir) |
| `refund_needed` | uang masuk, tapi booking sudah `expired` atau `cancelled` | (status akhir) |

- `CanMovePayment` dipakai `Confirm` di [repository/payment.go](#booking-project--internal-repository-payment-go). Webhook ulangan atau terlambat (misalnya `failed` setelah `succeeded`) tidak lolos: tidak ada yang diubah, dan `WebhookResult.Result` berisi `"ignored"`. Jawabannya tetap 200, supaya payment gateway berhenti mengirim ulang.
- `refund_needed` tidak pernah dikirim payment gateway: `WebhookEvent.Status` hanya menerima `oneof=succeeded failed`. `Confirm` sendiri yang memilihnya, kalau booking-nya sudah tidak bisa menjadi `paid`.
- `Amount` = harga tiket x jumlah kursi, dihitung server dari database. Client tidak pernah mengirim harga.
- `IdempotencyKey`: satu baris per header `Idempotency-Key`. `PaymentID` berupa pointer, karena key disimpan dulu, baru pembayarannya. Struct ini tidak punya tag `json`, karena tidak pernah dikirim ke client.

| Error | Jawaban HTTP | Kapan |
|---|---|---|
| `ErrNotPayable` | 409 `not_payable` | booking tidak `pending` lagi, atau batas waktunya sudah lewat |
| `ErrKeyReused` | 422 `idempotency_key_reused` | key yang sama dipakai untuk booking lain |
| `ErrPaymentExists` | 409 `payment_exists` | booking sudah punya pembayaran `pending` atau `succeeded` |
| `ErrBadSignature` | 401 `bad_signature` | tanda tangan webhook salah, atau timestamp-nya di luar batas `webhook_tolerance` |

Hasil asli di langkah 22: webhook `{"payment_id":9,"status":"succeeded"}` dikirim dua kali, lalu `failed` yang terlambat. Jawabannya `"result":"updated"`, lalu `"result":"ignored"` dua kali, dan pembayaran 9 tetap `succeeded`. Pembayaran 10 yang uangnya masuk setelah booking 11 `expired` menjadi `"status":"refund_needed"`.

**Di slide:** dibuat di langkah 16 (`Payment`, `PaymentSucceeded`, `ErrNotPayable`), `IdempotencyKey` dan `ErrKeyReused` di langkah 17, `PaymentPending`, `PaymentFailed`, dan `WebhookEvent` di langkah 18, `ErrBadSignature` di langkah 19, `PaymentRefundNeeded`, `paymentFlow`, `CanMovePayment`, dan `WebhookResult` di langkah 21, `ErrPaymentExists` di langkah 23 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package model

import (
	"errors"
	"slices"
	"time"
)

// Status pembayaran
const (
	PaymentPending   = "pending"   // menunggu kabar dari payment gateway
	PaymentSucceeded = "succeeded" // uang sudah diterima
	PaymentFailed    = "failed"    // ditolak, misalnya saldo kurang
	// PaymentRefundNeeded: uang masuk, tapi bookingnya sudah expired atau cancelled: uang harus dikembalikan
	PaymentRefundNeeded = "refund_needed"
)

// paymentFlow: state machine pembayaran. Hanya pending yang boleh berubah.
var paymentFlow = map[string][]string{
	PaymentPending: {PaymentSucceeded, PaymentFailed, PaymentRefundNeeded},
}

// CanMovePayment: bolehkah pembayaran pindah dari status from ke status to?
func CanMovePayment(from, to string) bool {
	return slices.Contains(paymentFlow[from], to)
}

// Payment: satu pembayaran untuk satu booking
type Payment struct {
	ID        int64     `json:"id"`
	BookingID int64     `json:"booking_id"`
	Amount    int64     `json:"amount"` // harga tiket x jumlah kursi, dalam rupiah
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
}

// IdempotencyKey: key dari header Idempotency-Key, dan pembayaran yang dibuat dengan key itu
type IdempotencyKey struct {
	Key       string `gorm:"primaryKey"`
	BookingID int64
	PaymentID *int64 // diisi setelah pembayarannya tersimpan
	CreatedAt time.Time
}

// WebhookResult: jawaban untuk payment gateway. Result "ignored" = webhook ulangan atau terlambat.
type WebhookResult struct {
	Result  string  `json:"result"`
	Payment Payment `json:"payment"`
}

// WebhookEvent: isi webhook dari payment gateway
type WebhookEvent struct {
	PaymentID int64  `json:"payment_id" binding:"required,gt=0"`
	Status    string `json:"status" binding:"required,oneof=succeeded failed"`
}

var (
	// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
	ErrNotPayable = errors.New("booking cannot be paid")
	// ErrKeyReused: Idempotency-Key yang sama dipakai untuk booking lain
	ErrKeyReused = errors.New("idempotency key was used for another request")
	// ErrPaymentExists: booking ini sudah punya pembayaran yang sedang berjalan atau sudah berhasil
	ErrPaymentExists = errors.New("booking already has an active payment")
	// ErrBadSignature: webhook tidak bisa dibuktikan berasal dari payment gateway
	ErrBadSignature = errors.New("invalid webhook signature")
)
```
