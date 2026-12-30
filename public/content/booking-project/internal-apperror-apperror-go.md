**Kegunaan:** satu tipe error, `AppError`, untuk kesalahan yang lahir di sisi HTTP: token salah, header `Idempotency-Key` tidak ada, id bukan angka, tanda tangan webhook salah, atau terlalu banyak request. Error ini sudah membawa jawabannya untuk client, jadi `ErrorHandler` tinggal menuliskannya.

| Field | Contoh | Untuk siapa |
|---|---|---|
| `Status` | `401` | status HTTP |
| `Code` | `"unauthorized"` | program client, tidak pernah berubah |
| `Message` | `"login required: send a valid Bearer token"` | manusia yang membaca response |
| `Err` | error dari `ParseToken` atau `payment.Verify` | hanya untuk log, tidak pernah dikirim ke client |

- `Error()` membuat `*AppError` memenuhi interface `error`, jadi bisa dikirim lewat `c.Error(err)` seperti error lain. Kalau ada `Err`, teksnya memakai penyebab asli, supaya log menunjukkan alasan sebenarnya.
- `Unwrap()` membuat `errors.Is` dan `errors.As` bisa melihat penyebab aslinya. [middleware/errors.go](#booking-project--internal-middleware-errors-go) memakai `errors.As` untuk mengenali `AppError`.
- Error aturan bisnis (`ErrSoldOut`, `ErrSeatTaken`, ...) **tidak** memakai `AppError`. Service tetap mengembalikan error biasa dari `model`, dan tabel `known` di `middleware/errors.go` yang memberinya status. Jadi service tidak perlu tahu apa-apa soal HTTP.

| Dipakai di | Status dan `code` |
|---|---|
| `handler/response.go` (`parseID`) | 400 `bad_request` |
| `handler/payment.go` | 400 `idempotency_key_required`, 400 `bad_request`, 401 `bad_signature` |
| `middleware/auth.go` | 401 `unauthorized`, 403 `forbidden` |
| `middleware/ratelimit.go` | 429 `rate_limited` |

Hasil asli di langkah 24: `GET /events/abc` dijawab `400` dengan `{"error":{"code":"bad_request","message":"id must be a positive number"}}`.

**Di slide:** dibuat di langkah 24, saat semua error mulai dijawab di satu middleware ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package apperror

// AppError: error yang sudah tahu jawabannya untuk client, misalnya 400 atau 401.
// Dipakai handler dan middleware untuk kesalahan di sisi HTTP (header, id, tanda tangan).
type AppError struct {
	Status  int    // status HTTP, contoh 400
	Code    string // untuk dibaca program client, contoh "bad_request"
	Message string // untuk dibaca manusia
	Err     error  // penyebab asli (boleh nil), hanya untuk log
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap membuat errors.Is dan errors.As bisa melihat penyebab aslinya
func (e *AppError) Unwrap() error { return e.Err }

func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```
