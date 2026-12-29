**Kegunaan:** satu tempat yang mengubah error menjadi response JSON. Handler cukup memanggil `c.Error(err)` lalu `return`. Middleware ini menjalankan handler dulu (`c.Next()`), lalu memilih jawaban dari error terakhir:

```anim
{
  "title": "ErrorHandler: yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`"},
    {"id": "app", "label": "`AppError`?", "kind": "decision"},
    {"id": "appS", "label": "`Status` dan `Code` milik error itu", "kind": "end"},
    {"id": "ve", "label": "aturan `binding` dilanggar?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "error binding lain?", "sub": "JSON rusak, tipe salah", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "nf", "label": "produknya tidak ada?", "sub": "`ErrNotFound`", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "to", "label": "waktunya habis?", "sub": "`DeadlineExceeded`", "kind": "decision"},
    {"id": "s504", "label": "504", "sub": "`timeout`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, detail hanya di log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "ya", "beside": true},
    {"from": "app", "to": "ve", "label": "tidak"},
    {"from": "ve", "to": "s400v", "label": "ya", "beside": true},
    {"from": "ve", "to": "bind", "label": "tidak"},
    {"from": "bind", "to": "s400b", "label": "ya", "beside": true},
    {"from": "bind", "to": "nf", "label": "tidak"},
    {"from": "nf", "to": "s404", "label": "ya", "beside": true},
    {"from": "nf", "to": "to", "label": "tidak"},
    {"from": "to", "to": "s504", "label": "ya", "beside": true},
    {"from": "to", "to": "s500", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "Yang dipakai adalah error terakhir di `c.Errors`. Pertanyaannya dibaca dari atas, yang cocok pertama menang."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: kalau ini `AppError`, client menerima `Status`, `Code`, dan `Message` milik error itu."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "Aturan `binding` dilanggar → 400 `validation_failed`, dengan satu kalimat per field dalam bahasa dari `Accept-Language`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "Error binding lain (JSON rusak, tipe salah) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: produknya tidak ada → 404 `not_found`."},
    {"nodes": ["to", "s504"], "edges": ["nf>to", "to>s504"], "token": {"edge": "nf>to", "label": "err"}, "text": "`errors.Is(last.Err, context.DeadlineExceeded)`: batas waktu dari `Timeout` habis → 504 `timeout`."},
    {"nodes": ["s500"], "edges": ["to>s500"], "token": {"edge": "to>s500", "label": "500"}, "text": "Bukan semuanya: 500 `internal` dengan pesan umum. Detail error hanya ditulis ke log, bersama `request_id`."}
  ]
}
```

- Semua error punya bentuk yang sama: `{"error": {"code": "...", "message": "..."}}`. Error validasi ditambah `fields`.
- Teks asli error yang tidak dikenal tidak pernah dikirim ke client.
- `c.Writer.Written()`: kalau handler sudah menulis response sendiri, middleware ini diam.

Test: `errors_test.go`. Lihat [Error Handling](#gin--error-handling).

**Di slide:** dibuat di langkah 15, `AppError` di langkah 16, timeout (504) di langkah 21, lalu kalimat validasi di langkah 31 sampai 33 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"context"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler cukup memanggil c.Error(err) lalu return.
func ErrorHandler(log *slog.Logger, uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau handler sudah menulis response sendiri
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir; yang cocok pertama menang
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // bahasa client
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, dll.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // batas waktu Timeout habis
			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 4. error lain: detailnya hanya ke log, client menerima pesan umum
			log.Error("request failed", "error", last.Err, "request_id", c.GetString("request_id"))
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"name": "name is a required field", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		fields[fe.Field()] = fe.Translate(trans) // Field() sudah nama dari tag json/form
	}
	return fields
}
```
