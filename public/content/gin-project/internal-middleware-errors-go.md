**Kegunaan:** satu tempat yang mengubah error menjadi response JSON, dalam bahasa client. Handler cukup memanggil `c.Error(err)` lalu `return`. Middleware ini menjalankan handler dulu (`c.Next()`), memilih bahasa dari header `Accept-Language`, lalu memilih jawaban dari error terakhir:

```anim
{
  "title": "ErrorHandler: yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`", "sub": "bahasa dari `Accept-Language`"},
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
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "Bahasa dipilih sekali dari `Accept-Language` dan ditulis di header `Content-Language`. Lalu error terakhir di `c.Errors` diperiksa dari atas, yang cocok pertama menang."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: kalau ini `AppError`, client menerima `Status` dan `Code` milik error itu, dengan `Message` (dan isian `Params`) yang sudah diterjemahkan."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "Aturan `binding` dilanggar → 400 `validation_failed`, dengan satu objek per field di `fields`: `field`, `rule`, `param`, dan `message`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "Error binding lain (JSON rusak, tipe salah) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: produknya tidak ada → 404 `not_found`."},
    {"nodes": ["to", "s504"], "edges": ["nf>to", "to>s504"], "token": {"edge": "nf>to", "label": "err"}, "text": "`errors.Is(last.Err, context.DeadlineExceeded)`: batas waktu dari `Timeout` habis → 504 `timeout`."},
    {"nodes": ["s500"], "edges": ["to>s500"], "token": {"edge": "to>s500", "label": "500"}, "text": "Bukan semuanya: 500 `internal` dengan pesan umum. Detail error hanya ditulis ke log, bersama `request_id`."}
  ]
}
```

- Semua error punya bentuk yang sama: `{"error": {"code": "...", "message": "..."}}`. Error validasi ditambah `fields`.
- `code` selalu bahasa Inggris dan tidak berubah, jadi program client membaca `code`. `message` untuk manusia, dan bahasanya mengikuti client.
- Isi `fields` untuk body `{"email":"budi","password":"123"}`: `{"field":"password","rule":"min","param":"8","message":"..."}`. `field` adalah path lengkap dari tag `json` (`fieldPath`), jadi input bertingkat menjadi misalnya `items[2].qty`.
- `writeError` memakai `validation.Message`: kalimat bahasa Inggris di kode dicari terjemahannya di `validation/messages.go`. Kalau tidak ada, kalimat Inggrisnya yang dipakai.
- `Vary: Accept-Language` memberi tahu cache di tengah jalan bahwa isi jawaban berbeda per bahasa.
- Teks asli error yang tidak dikenal tidak pernah dikirim ke client. `c.Writer.Written()`: kalau handler sudah menulis response sendiri, middleware ini diam.

Test: `errors_test.go`. Lihat [Error Handling](#gin--error-handling) dan [Pesan Error & Terjemahan](#gin-validation--terjemahan).

**Di slide:** dibuat di langkah 25, `AppError` di langkah 26, timeout (504) di langkah 36, lalu kalimat validasi di langkah 49 sampai 51, `fields` berupa objek di langkah 52, dan semua pesan ikut bahasa client di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler cukup memanggil c.Error(err) lalu return.
func ErrorHandler(uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau handler sudah menulis response sendiri
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. bahasa client dari Accept-Language, dipakai untuk SEMUA pesan
		trans := validation.Translator(uni, c.GetHeader("Accept-Language"))
		c.Header("Content-Language", trans.Locale())     // "en" atau "id"
		c.Writer.Header().Add("Vary", "Accept-Language") // isi jawaban berbeda per bahasa

		// 4. pilih jawaban dari error terakhir; yang cocok pertama menang
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, trans, appErr.Status, appErr.Code, appErr.Message, appErr.Params...)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code":    "validation_failed",
				"message": validation.Message(trans, "input is not valid"),
				"fields":  fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, dll.
			writeError(c, trans, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, trans, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // batas waktu Timeout habis
			writeError(c, trans, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 5. error lain: detailnya hanya ke log, client menerima pesan umum
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id ikut otomatis
			writeError(c, trans, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}.
// message ditulis dalam bahasa Inggris, lalu diterjemahkan ke bahasa client.
func writeError(c *gin.Context, trans ut.Translator, status int, code, message string, params ...string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": validation.Message(trans, message, params...)}})
}

// fieldError: satu kesalahan untuk satu field.
type fieldError struct {
	Field   string `json:"field"`           // path lengkap, misalnya "items[1].qty"
	Rule    string `json:"rule"`            // aturan yang gagal, misalnya "min" (sama di semua bahasa)
	Param   string `json:"param,omitempty"` // nilai aturannya, misalnya "8"
	Message string `json:"message"`         // kalimat untuk manusia, ikut bahasa client
}

// fieldErrors: [{"field":"password","rule":"min","param":"8","message":"..."}, ...]
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) []fieldError {
	fields := make([]fieldError, 0, len(ve))
	for _, fe := range ve {
		fields = append(fields, fieldError{
			Field:   fieldPath(fe),
			Rule:    fe.Tag(),
			Param:   fe.Param(),
			Message: fe.Translate(trans),
		})
	}
	return fields
}

// fieldPath: "orderInput.items[1].qty" -> "items[1].qty" (buang nama struct di depan).
func fieldPath(fe validator.FieldError) string {
	_, path, ok := strings.Cut(fe.Namespace(), ".")
	if !ok {
		return fe.Field()
	}
	return path
}
```
