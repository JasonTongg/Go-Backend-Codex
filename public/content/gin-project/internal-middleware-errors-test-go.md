**Kegunaan:** test untuk `ErrorHandler`: setiap error yang dicatat dengan `c.Error` harus menjadi status dan JSON yang benar, dalam bahasa yang benar.

| Test | Yang dicek |
|---|---|
| `TestErrorHandler` | `AppError` 409 `email_taken`, `ErrNotFound` yang dibungkus → 404, timeout → 504, error lain → 500 `internal` tanpa teks aslinya |
| `TestNestedFieldPath` | input bertingkat (pesanan dengan banyak barang): dua barang salah di field yang sama tetap terlihat dua-duanya, misalnya `items[0].qty` dan `items[2].qty` |
| `TestErrorLanguage` | `AppError` dengan isian `{0}` (`virus.exe`) dijawab dalam bahasa Inggris untuk `en`, Indonesia untuk `id`, Inggris untuk `ja` (tidak didukung), dan header `Content-Language` sesuai |

- Bentuknya **table test**: daftar kasus, lalu satu loop dengan `t.Run` per kasus.
- Setiap test membuat router kecil: hanya `ErrorHandler` dan satu route. `httptest.NewRecorder` menangkap response tanpa membuka port.
- `orderInput` dan `orderItem` hanya ada di test ini, sebagai contoh input bertingkat. `binding:"dive"` membuat validator memeriksa setiap barang.
- `validation.Setup()` dipanggil sama seperti aplikasi, jadi kalimat en dan id-nya sama persis.
- `slog.SetDefault(slog.New(slog.DiscardHandler))`: log `request failed` tidak ikut memenuhi output test.
- `package middleware_test`: test memakai package ini seperti pengguna dari luar.

Lihat [Testing](#gin--testing) dan [Slice, Map & Struct Bertingkat](#gin-validation--nested).

**Di slide:** dibuat di langkah 47, `validation.Setup` ditambah di langkah 50, `TestNestedFieldPath` di langkah 52, `TestErrorLanguage` di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware_test

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"net/http/httptest"
	"strings"
	"testing"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
	"toko/internal/middleware"
	"toko/internal/model"
	"toko/internal/validation"
)

// Setiap error yang dicatat handler dengan c.Error harus menjadi status dan JSON yang benar.
func TestErrorHandler(t *testing.T) {
	gin.SetMode(gin.TestMode)
	slog.SetDefault(slog.New(slog.DiscardHandler)) // log "request failed" tidak perlu ikut di output test
	uni, err := validation.Setup()                 // sama seperti aplikasi: kalimat en + id
	if err != nil {
		t.Fatal(err)
	}
	tests := []struct {
		name   string
		err    error
		status int
		want   string
	}{
		{"AppError carries its own answer",
			apperror.New(409, "email_taken", "email already registered", nil), 409,
			`{"error":{"code":"email_taken","message":"email already registered"}}`},
		{"sentinel ErrNotFound, even when wrapped",
			fmt.Errorf("get product 9: %w", model.ErrNotFound), 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"timeout",
			fmt.Errorf("query: %w", context.DeadlineExceeded), 504,
			`{"error":{"code":"timeout","message":"server took too long to respond"}}`},
		{"other error: details are not sent",
			errors.New("wrong database password"), 500,
			`{"error":{"code":"internal","message":"something went wrong"}}`},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := gin.New()
			r.Use(middleware.ErrorHandler(uni))
			r.GET("/", func(c *gin.Context) {
				c.Error(tt.err) // persis seperti handler kita
			})

			w := httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest("GET", "/", nil))

			if w.Code != tt.status {
				t.Errorf("status = %d, want %d", w.Code, tt.status)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}

// Contoh input bertingkat: pesanan berisi banyak barang.
type orderItem struct {
	ProductID int `json:"product_id" binding:"required"`
	Qty       int `json:"qty" binding:"min=1"`
}

type orderInput struct {
	Items []orderItem `json:"items" binding:"required,dive"` // dive: cek juga setiap barang
}

// Dua barang salah di field yang sama tetap terlihat dua-duanya, lengkap dengan nomor barangnya.
func TestNestedFieldPath(t *testing.T) {
	gin.SetMode(gin.TestMode)
	uni, err := validation.Setup()
	if err != nil {
		t.Fatal(err)
	}
	r := gin.New()
	r.Use(middleware.ErrorHandler(uni))
	r.POST("/orders", func(c *gin.Context) {
		var in orderInput
		if err := c.ShouldBindJSON(&in); err != nil {
			c.Error(err)
		}
	})

	body := `{"items":[{"product_id":1,"qty":0},{"product_id":2,"qty":3},{"qty":-1}]}`
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest("POST", "/orders", strings.NewReader(body)))

	want := `{"error":{"code":"validation_failed","fields":[` +
		`{"field":"items[0].qty","rule":"min","param":"1","message":"qty must be 1 or greater"},` +
		`{"field":"items[2].product_id","rule":"required","message":"product_id is a required field"},` +
		`{"field":"items[2].qty","rule":"min","param":"1","message":"qty must be 1 or greater"}` +
		`],"message":"input is not valid"}}`
	if got := w.Body.String(); got != want {
		t.Errorf("body = %s\nwant   %s", got, want)
	}
}

// Semua pesan, termasuk yang punya isian {0}, mengikuti bahasa client.
func TestErrorLanguage(t *testing.T) {
	gin.SetMode(gin.TestMode)
	uni, err := validation.Setup()
	if err != nil {
		t.Fatal(err)
	}
	r := gin.New()
	r.Use(middleware.ErrorHandler(uni))
	r.GET("/", func(c *gin.Context) {
		err := apperror.New(415, "unsupported_type", "{0}: only PNG and JPEG images are allowed", nil)
		err.Params = []string{"virus.exe"}
		c.Error(err)
	})

	tests := []struct {
		lang, want, contentLang string
	}{
		{"en", `{"error":{"code":"unsupported_type","message":"virus.exe: only PNG and JPEG images are allowed"}}`, "en"},
		{"id", `{"error":{"code":"unsupported_type","message":"virus.exe: hanya gambar PNG dan JPEG yang boleh"}}`, "id"},
		{"ja", `{"error":{"code":"unsupported_type","message":"virus.exe: only PNG and JPEG images are allowed"}}`, "en"},
	}
	for _, tt := range tests {
		t.Run(tt.lang, func(t *testing.T) {
			req := httptest.NewRequest("GET", "/", nil)
			req.Header.Set("Accept-Language", tt.lang)
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
			if got := w.Header().Get("Content-Language"); got != tt.contentLang {
				t.Errorf("Content-Language = %q, want %q", got, tt.contentLang)
			}
		})
	}
}
```
