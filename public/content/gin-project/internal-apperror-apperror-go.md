**Kegunaan:** satu tipe error, `AppError`, yang sudah tahu jawabannya untuk client: status HTTP, kode, dan pesan. Handler atau service membuatnya dengan `apperror.New(...)`, lalu cukup memanggil `c.Error(err)`. Middleware `ErrorHandler` menulis response dari isinya.

| Field | Contoh | Untuk siapa |
|---|---|---|
| `Status` | `409` | status HTTP |
| `Code` | `"email_taken"` | program client |
| `Message` | `"email already registered"` | manusia |
| `Err` | error asli dari database | tidak pernah dikirim ke client |

- `Error()` membuat `*AppError` memenuhi interface `error`.
- `Unwrap()` membuat `errors.Is` dan `errors.As` bisa melihat error aslinya.

Dipakai di `handler/response.go` (400, 404, 405), `handler/upload.go` (413, 400), `service/auth.go` (401, 409), dan `service/upload.go` (400, 413, 415).

**Di slide:** dibuat di langkah 16 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package apperror

// AppError: error yang sudah tahu jawabannya untuk client.
// Dibuat di handler atau service kalau butuh status khusus, misalnya 400 atau 409.
type AppError struct {
	Status  int    // status HTTP, contoh 400
	Code    string // untuk dibaca program client, contoh "bad_request"
	Message string // untuk dibaca manusia
	Err     error  // penyebab asli (boleh nil), hanya untuk log
}

// Error membuat *AppError memenuhi interface error
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap membuat errors.Is dan errors.As bisa melihat penyebab aslinya
func (e *AppError) Unwrap() error { return e.Err }

// New: cara singkat membuat AppError
func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```
