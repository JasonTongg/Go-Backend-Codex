**Kegunaan:** satu tipe error, `AppError`, yang sudah tahu jawabannya untuk client: status HTTP, kode, dan pesan. Handler, middleware, atau service membuatnya dengan `apperror.New(...)`, lalu cukup memanggil `c.Error(err)` atau mengembalikannya. Middleware `ErrorHandler` menulis response dari isinya, dalam bahasa client.

| Field | Contoh | Untuk siapa |
|---|---|---|
| `Status` | `409` | status HTTP |
| `Code` | `"email_taken"` | program client, sama di semua bahasa |
| `Message` | `"email already registered"` | manusia. Ditulis dalam bahasa Inggris, lalu diterjemahkan `ErrorHandler` lewat `validation/messages.go` |
| `Params` | `[]string{"virus.png"}` | isian untuk `{0}`, `{1}` di `Message`, misalnya `"{0}: only PNG and JPEG images are allowed"` |
| `Err` | error asli dari database | hanya untuk log, tidak pernah dikirim ke client |

- `Error()` membuat `*AppError` memenuhi interface `error`.
- `Unwrap()` membuat `errors.Is` dan `errors.As` bisa melihat error aslinya.
- `New` tidak mengisi `Params`. Pesan yang butuh isian mengisinya sesudah `New` (lihat `service/upload.go`).

Hasil asli untuk file `virus.png`: tanpa header bahasa, `message` berisi `virus.png: only PNG and JPEG images are allowed`, dan dengan `Accept-Language: id` berisi `virus.png: hanya gambar PNG dan JPEG yang boleh`. `code` tetap `unsupported_type`.

Dipakai di `handler/response.go` (400, 404, 405), `handler/upload.go` (413, 400), `middleware/auth.go` (401, 403), `middleware/ratelimit.go` (429), `service/auth.go` (401, 409, 429), dan `service/upload.go` (400, 413, 415).

**Di slide:** dibuat di langkah 26, `Params` ditambah di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package apperror

// AppError: error yang sudah tahu jawabannya untuk client.
// Dibuat di handler atau service kalau butuh status khusus, misalnya 400 atau 409.
type AppError struct {
	Status  int      // status HTTP, contoh 400
	Code    string   // untuk dibaca program client, contoh "bad_request"
	Message string   // untuk dibaca manusia, dalam bahasa Inggris
	Params  []string // isian untuk {0}, {1} di Message, misalnya nama file
	Err     error    // penyebab asli (boleh nil), hanya untuk log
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
