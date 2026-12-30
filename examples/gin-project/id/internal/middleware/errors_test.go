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
