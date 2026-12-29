**What it is for:** a test for `ErrorHandler`: every error recorded with `c.Error` must become the right status and JSON.

| Case | Error recorded | Status | `code` |
|---|---|---|---|
| `AppError` | `apperror.New(409, "email_taken", ...)` | 409 | `email_taken` |
| a wrapped `ErrNotFound` | `fmt.Errorf("get product 9: %w", model.ErrNotFound)` | 404 | `not_found` |
| timeout | `fmt.Errorf("query: %w", context.DeadlineExceeded)` | 504 | `timeout` |
| another error | `errors.New("wrong database password")` | 500 | `internal`, its original text is not sent |

- It is a **table test**: a list of cases, then one loop with `t.Run` per case.
- Each case builds a tiny router: only `ErrorHandler` and one route that calls `c.Error`. `httptest.NewRecorder` captures the response without opening a port.
- `package middleware_test`: the test uses the package the way an outside user would.

See [Testing](#gin--testing).

**In the slides:** created in step 30, `validation.Setup` added in step 32 ([Online Shop API: From Zero](#dari-nol--slides)).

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

// Every error a handler records with c.Error must become the right status and JSON.
func TestErrorHandler(t *testing.T) {
	gin.SetMode(gin.TestMode)
	uni, err := validation.Setup() // same as the app: sentences en + id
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
				c.Error(tt.err) // exactly like our handlers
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
