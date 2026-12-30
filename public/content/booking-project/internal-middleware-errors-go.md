**Kegunaan:** satu tempat yang mengubah error menjadi response JSON. Handler dan middleware lain cukup memanggil `c.Error(err)` lalu `return` (atau `c.Abort()`); middleware ini yang memilih status, `code`, dan pesannya. Sebelumnya setiap handler memanggil `fail(...)` sendiri, dan satu handler yang lupa membuat error-nya hilang.

`ErrorHandler` menjalankan handler dulu (`c.Next()`), lalu memeriksa error terakhir di `c.Errors` dari atas ke bawah. Yang cocok pertama menang:

```anim
{
  "title": "ErrorHandler: yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`", "sub": "setelah `c.Next()`"},
    {"id": "app", "label": "`AppError`?", "kind": "decision"},
    {"id": "appS", "label": "status dan code", "sub": "milik error itu", "kind": "end"},
    {"id": "ve", "label": "aturan `binding` dilanggar?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "JSON rusak?", "sub": "`ErrorTypeBind`", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "known", "label": "ada di tabel `known`?", "kind": "decision"},
    {"id": "sk", "label": "404, 409, 401, ...", "sub": "dari tabel", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, detail ke log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "ya", "beside": true},
    {"from": "app", "to": "ve", "label": "tidak"},
    {"from": "ve", "to": "s400v", "label": "ya", "beside": true},
    {"from": "ve", "to": "bind", "label": "tidak"},
    {"from": "bind", "to": "s400b", "label": "ya", "beside": true},
    {"from": "bind", "to": "known", "label": "tidak"},
    {"from": "known", "to": "sk", "label": "ya", "beside": true},
    {"from": "known", "to": "s500", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "Kalau tidak ada error, atau response sudah ditulis, middleware ini diam. Kalau ada, error terakhir di `c.Errors` diperiksa dari atas."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: error dari sisi HTTP (token, header, id, tanda tangan, rate limit) membawa `Status`, `Code`, dan `Message`-nya sendiri."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "Aturan `binding` dilanggar: 400 `validation_failed`, dengan `fields` berisi nama field dan aturannya, misalnya `{\"seats\":\"min=1\"}`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "Error lain yang ditandai `badInput` (JSON rusak, tipe salah, body kosong): 400 `bad_request`."},
    {"nodes": ["known", "sk"], "edges": ["bind>known", "known>sk"], "token": {"edge": "bind>known", "label": "err"}, "text": "Error dari `model` dicari di tabel `known` dengan `errors.Is`, misalnya `ErrSeatTaken` menjadi 409 `seat_taken`."},
    {"nodes": ["s500"], "edges": ["known>s500"], "token": {"edge": "known>s500", "label": "500"}, "text": "Tidak ada yang cocok: client hanya menerima 500 `internal` dengan pesan umum. Detail error ditulis ke log bersama `request_id`."}
  ]
}
```

| Error dari `model` | Status | `code` |
|---|---|---|
| `ErrNotFound` | 404 | `not_found` |
| `ErrEmailTaken` | 409 | `email_taken` |
| `ErrBadLogin` | 401 | `bad_login` |
| `ErrConflict` | 409 | `version_conflict` |
| `ErrQuotaBelowSold` | 409 | `quota_below_sold` |
| `ErrSoldOut` | 409 | `sold_out` |
| `ErrSeatTaken` | 409 | `seat_taken` |
| `ErrNotPayable` | 409 | `not_payable` |
| `ErrPaymentExists` | 409 | `payment_exists` |
| `ErrKeyReused` | 422 | `idempotency_key_reused` |
| `ErrInvalidTransition` | 409 | `invalid_transition` |
| `ErrInvalidSeat` | 400 | `invalid_seat` |

- `known` berupa tabel, bukan `switch` panjang: menambah error baru = menambah satu baris. `errors.Is` juga cocok untuk error yang dibungkus dengan `%w`.
- Kenapa banyak 409 Conflict: request-nya benar, tapi bertabrakan dengan keadaan data saat ini (kursi sudah diambil, versi sudah berubah). `ErrKeyReused` mendapat 422 karena request-nya sendiri tidak masuk akal: key itu milik booking lain.
- Error yang tidak dikenal (database mati, bug) dijawab pesan umum. Teks error asli bisa berisi alamat database atau isi query, jadi hanya ditulis ke log lewat `logging.From`, lengkap dengan `request_id`.
- `c.Writer.Written()`: kalau response sudah ditulis (misalnya oleh `Recovery`), middleware ini diam, supaya tidak ada dua JSON di satu response.
- `fieldErrors` memakai nama field JSON (`starts_at`, bukan `StartsAt`) berkat `JSONFieldNames` di [handler/response.go](#booking-project--internal-handler-response-go).
- `Recovery`: panic di handler tetap dijawab JSON 500, bukan koneksi yang terputus, dan panic-nya dicatat dengan `request_id`. Di router ia dipasang sesudah `ErrorHandler`, jadi berjalan di dalamnya.
- `NotFound` dipasang di `r.NoRoute`: alamat yang tidak ada juga dijawab dengan bentuk JSON yang sama.

Hasil asli di langkah 24:

| Request | Status | Response |
|---|---|---|
| `GET /tidak-ada` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |
| `POST /auth/login` `{"email":"x"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"required"},"message":"input is not valid"}}` |
| `GET /events` saat PostgreSQL mati | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

Penyebab 500 itu hanya ada di log server: `level=ERROR msg="request failed" request_id=S26XS5LNZBG2JUFG5XP7FBJY42 error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"`. Lihat [Golang Gin: Error Handling](#gin--error-handling).

**Di slide:** dibuat di langkah 24, dari `fail` dan `failBind` yang sejak langkah 2 tinggal di `handler/response.go`; setiap `case` di `fail` kini menjadi satu baris di `known` ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package middleware

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"booking/internal/apperror"
	"booking/internal/logging"
	"booking/internal/model"
)

// known: error dari model, dan jawabannya untuk client. Yang cocok pertama dipakai.
var known = []struct {
	err     error
	status  int
	code    string
	message string
}{
	{model.ErrNotFound, http.StatusNotFound, "not_found", "not found"},
	{model.ErrEmailTaken, http.StatusConflict, "email_taken", "email is already registered"},
	{model.ErrBadLogin, http.StatusUnauthorized, "bad_login", "wrong email or password"},
	{model.ErrConflict, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry"},
	{model.ErrQuotaBelowSold, http.StatusConflict, "quota_below_sold", "quota cannot be lower than tickets sold"},
	{model.ErrSoldOut, http.StatusConflict, "sold_out", "not enough tickets left"},
	{model.ErrSeatTaken, http.StatusConflict, "seat_taken", "seat is already taken"},
	{model.ErrNotPayable, http.StatusConflict, "not_payable", "booking is not pending or its hold has expired"},
	{model.ErrPaymentExists, http.StatusConflict, "payment_exists", "this booking already has a payment in progress or paid"},
	{model.ErrKeyReused, http.StatusUnprocessableEntity, "idempotency_key_reused", "this Idempotency-Key was used for another booking"},
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
}

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler dan middleware lain cukup memanggil c.Error(err) lalu return (atau c.Abort()).
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau response sudah ditulis
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
			return
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
			return
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, body kosong
			writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
			return
		}
		for _, k := range known {
			if errors.Is(last.Err, k.err) {
				writeError(c, k.status, k.code, k.message)
				return
			}
		}
		// 4. error lain: detailnya hanya ke log (request_id ikut otomatis), client menerima pesan umum
		logging.From(c.Request.Context()).Error("request failed", "error", last.Err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"seats": "min=1", "quota": "gt=0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	return fields
}

// Recovery: kalau ada panic, client tetap menerima JSON 500 (bukan koneksi terputus)
func Recovery() gin.HandlerFunc {
	return gin.CustomRecovery(func(c *gin.Context, err any) {
		logging.From(c.Request.Context()).Error("panic", "error", err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		c.Abort()
	})
}

// NotFound: route yang tidak ada dijawab JSON juga
func NotFound(c *gin.Context) {
	writeError(c, http.StatusNotFound, "not_found", "route not found")
}
```
