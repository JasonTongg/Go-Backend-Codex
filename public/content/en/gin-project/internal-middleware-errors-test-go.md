**What it is for:** tests for `ErrorHandler`: every error recorded with `c.Error` must become the right status and JSON, in the right language.

| Test | What it checks |
|---|---|
| `TestErrorHandler` | a 409 `email_taken` `AppError`, a wrapped `ErrNotFound` → 404, a timeout → 504, any other error → 500 `internal` without its original text |
| `TestNestedFieldPath` | nested input (an order with many items): two items wrong in the same field both still show, for example `items[0].qty` and `items[2].qty` |
| `TestErrorLanguage` | an `AppError` with a `{0}` value (`virus.exe`) is answered in English for `en`, Indonesian for `id`, English for `ja` (not supported), with the matching `Content-Language` header |

- The shape is a **table test**: a list of cases, then one loop with `t.Run` per case.
- Each test builds a small router: only `ErrorHandler` and one route. `httptest.NewRecorder` captures the response without opening a port.
- `orderInput` and `orderItem` exist only in this test, as an example of nested input. `binding:"dive"` makes the validator check every item.
- `validation.Setup()` is called just like the app does, so the en and id sentences are exactly the same.
- `slog.SetDefault(slog.New(slog.DiscardHandler))`: the `request failed` log doesn't fill the test output.
- `package middleware_test`: the test uses this package like an outside user.

See [Testing](#gin--testing) and [Slices, Maps & Nested Structs](#gin-validation--nested).

**In the slides:** created in step 47, `validation.Setup` added in step 50, `TestNestedFieldPath` in step 52, `TestErrorLanguage` in step 53 ([Online Shop API: From Zero](#dari-nol--slides)).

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

// Every error a handler records with c.Error must become the right status and JSON.
func TestErrorHandler(t *testing.T) {
	gin.SetMode(gin.TestMode)
	slog.SetDefault(slog.New(slog.DiscardHandler)) // the "request failed" log does not need to show in the test output
	uni, err := validation.Setup()                 // same as the app: en + id sentences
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

// An example of nested input: an order with many items.
type orderItem struct {
	ProductID int `json:"product_id" binding:"required"`
	Qty       int `json:"qty" binding:"min=1"`
}

type orderInput struct {
	Items []orderItem `json:"items" binding:"required,dive"` // dive: check every item too
}

// Two items wrong in the same field both still show, each with its item number.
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

// Every message, including those with a {0} placeholder, follows the client's language.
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
