**Kegunaan:** test untuk `ErrorHandler`: setiap error yang dicatat dengan `c.Error` harus menjadi status dan JSON yang benar.

| Kasus | Error yang dicatat | Status | `code` |
|---|---|---|---|
| `AppError` | `apperror.New(409, "email_taken", ...)` | 409 | `email_taken` |
| `ErrNotFound` yang dibungkus | `fmt.Errorf("get product 9: %w", model.ErrNotFound)` | 404 | `not_found` |
| timeout | `fmt.Errorf("query: %w", context.DeadlineExceeded)` | 504 | `timeout` |
| error lain | `errors.New("wrong database password")` | 500 | `internal`, teks aslinya tidak dikirim |

- Bentuknya **table test**: daftar kasus, lalu satu loop dengan `t.Run` per kasus.
- Setiap kasus membuat router kecil: hanya `ErrorHandler` dan satu route yang memanggil `c.Error`. `httptest.NewRecorder` menangkap response tanpa membuka port.
- `package middleware_test`: test memakai package ini seperti pengguna dari luar.

Lihat [Testing](#gin--testing).

**Di slide:** dibuat di langkah 30, `validation.Setup` ditambah di langkah 32 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware_test

import (
	"context"
	"errors"
	"fmt"
	"io"
	"log/slog"
	"net/http/httptest"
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
	uni, err := validation.Setup() // sama seperti aplikasi: kalimat en + id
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
			r.Use(middleware.ErrorHandler(slog.New(slog.NewTextHandler(io.Discard, nil)), uni))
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
```
