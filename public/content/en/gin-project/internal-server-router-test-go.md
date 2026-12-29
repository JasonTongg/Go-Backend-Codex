**What it is for:** tests for the whole API through exactly the same router as the app (`server.NewRouter`), but **without PostgreSQL and without Redis**.

`newTestRouter` sets up:

- an in-memory product repository (`repository.NewMemory()`), so each case starts from Kopi and Teh;
- a Redis client whose every connection fails right away. The cache and the rate limit already keep working when Redis is down, so every request is still served, and `X-Cache` is always `MISS`;
- a temporary upload folder (`t.TempDir()`) that is deleted automatically after the test.

| Test | What it checks |
|---|---|
| `TestProductRoutes` | 15 cases: CRUD, 401, validation, broken JSON, 404, 405. The status and body must match exactly |
| `TestValidationLanguage` | validation messages for `en`, `id`, a browser header, and an unsupported language (falls back to English) |
| `TestGetSetsCacheHeader` | the `X-Cache` and `X-Request-ID` headers |
| `TestUpload` | a real PNG, text named `.png` (415), a file that is too large (413), no file, no token; a stored file must download again with the same contents |

- `token(t)` makes a valid JWT with the same secret, without needing register and login.
- Run every test with `go test ./...` (the real output is in [README.md](#gin-project--readme-md)).

See [Testing](#gin--testing).

**In the slides:** created in step 30, then changed in steps 31, 32, and 33 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package server_test

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"log"
	"log/slog"
	"mime/multipart"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/golang-jwt/jwt/v5"
	"github.com/redis/go-redis/v9"
	"github.com/redis/go-redis/v9/logging"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
	"toko/internal/validation"
)

const secret = "test-secret"

// newTestRouter: exactly the same router as the app, but without PostgreSQL and Redis.
func newTestRouter(t *testing.T) *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // required by cors.New
		Rate:   config.RateConfig{PerMinute: 60},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute},
		// a temporary upload folder, deleted automatically after the test; small limits keep test bodies small
		Upload: config.UploadConfig{Dir: t.TempDir(), MaxFileSize: 1 << 10, MaxFiles: 2},
	}
	// Redis is missing on purpose: every connection fails at once, with no retries.
	// The cache and the rate limit were built to keep working when Redis is down.
	rdb := redis.NewClient(&redis.Options{
		Dialer: func(ctx context.Context, network, addr string) (net.Conn, error) {
			return nil, errors.New("no redis in tests")
		},
		MaxRetries:    -1,
		DialerRetries: 1,
	})
	log.SetOutput(io.Discard) // our own "Redis is down" logs don't belong in the test output
	logging.Disable()         // nor do the logs from the go-redis library

	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
	uni, err := validation.Setup() // error sentences en + id, same as the app
	if err != nil {
		t.Fatal(err)
	}
	authSvc := service.NewAuthService(nil, cfg.Auth) // the user repository is not used in this test
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache)
	return server.NewRouter(cfg, logger, uni, platform.NewLimiter(rdb), authSvc,
		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc),
		handler.NewUploadHandler(service.NewUploadService(cfg.Upload)))
}

// token makes a valid JWT for user 1, signed with the same secret
func token(t *testing.T) string {
	claims := jwt.RegisteredClaims{Subject: "1", ExpiresAt: jwt.NewNumericDate(time.Now().Add(time.Hour))}
	s, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func TestProductRoutes(t *testing.T) {
	tok := token(t)
	tests := []struct {
		name   string
		method string
		path   string
		body   string
		token  string
		status int
		want   string // the exact expected body
	}{
		{"list products", "GET", "/products", "", "", 200,
			`[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]`},
		{"one product", "GET", "/products/1", "", "", 200,
			`{"id":1,"name":"Kopi","price":20000}`},
		{"product not found", "GET", "/products/99", "", "", 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"id is not a number", "GET", "/products/abc", "", "", 400,
			`{"error":{"code":"bad_request","message":"id must be a number"}}`},
		{"create without token", "POST", "/products", `{"name":"Susu","price":18000}`, "", 401,
			`{"error":{"code":"unauthorized","message":"login required"}}`},
		{"create with fake token", "POST", "/products", `{"name":"Susu","price":18000}`, "abc", 401,
			`{"error":{"code":"unauthorized","message":"invalid or expired token"}}`},
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}`},
		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters in length"},"message":"input is not valid"}}`},
		{"limit too small", "GET", "/products?limit=0", "", "", 400,
			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be 1 or greater"},"message":"input is not valid"}}`},
		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
			`{"error":{"code":"bad_request","message":"invalid request"}}`},
		{"create ok", "POST", "/products", `{"name":"  Susu  ","price":18000}`, tok, 201,
			`{"id":3,"name":"Susu","price":18000}`},
		{"delete ok", "DELETE", "/products/2", "", tok, 204, ``},
		{"route not found", "GET", "/nope", "", "", 404,
			`{"error":{"code":"route_not_found","message":"route not found"}}`},
		{"wrong method", "PATCH", "/products", "", "", 405,
			`{"error":{"code":"method_not_allowed","message":"method not allowed"}}`},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t) // a new router per case: the data always starts with Kopi and Teh

			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", "application/json")
			if tt.token != "" {
				req.Header.Set("Authorization", "Bearer "+tt.token)
			}
			w := httptest.NewRecorder() // captures the response, without opening a port
			r.ServeHTTP(w, req)

			if w.Code != tt.status {
				t.Errorf("status = %d, want %d", w.Code, tt.status)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}

// Validation messages follow the Accept-Language header; an unsupported language falls back to English.
func TestValidationLanguage(t *testing.T) {
	en := `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}`
	tests := []struct {
		lang string // the Accept-Language header value
		want string
	}{
		{"en", en},
		{"id", id},
		{"id-ID,id;q=0.9,en;q=0.8", id}, // an example header from a browser
		{"ja", en},                      // not supported: the backup language
	}
	for _, tt := range tests {
		t.Run(tt.lang, func(t *testing.T) {
			r := newTestRouter(t)
			body := strings.NewReader(`{"email":"budi","password":"123"}`)
			req := httptest.NewRequest(http.MethodPost, "/auth/register", body)
			req.Header.Set("Content-Type", "application/json")
			req.Header.Set("Accept-Language", tt.lang)
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			if w.Code != http.StatusBadRequest {
				t.Errorf("status = %d, want 400", w.Code)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}

func TestGetSetsCacheHeader(t *testing.T) {
	r := newTestRouter(t)
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))

	// Redis is down: the data still comes from the repository, so it is always a MISS
	if got := w.Header().Get("X-Cache"); got != "MISS" {
		t.Errorf("X-Cache = %q, want MISS", got)
	}
	if w.Header().Get("X-Request-ID") == "" {
		t.Error("X-Request-ID is empty")
	}
}

// the PNG mark at the start of a file; http.DetectContentType only looks at the first bytes
const pngHead = "\x89PNG\r\n\x1a\n"

// multipartBody: a multipart/form-data body with one file in the "image" field.
// If file is empty, the form only holds a text field (no file).
func multipartBody(t *testing.T, file, content string) (*bytes.Buffer, string) {
	var buf bytes.Buffer
	w := multipart.NewWriter(&buf)
	if file == "" {
		w.WriteField("title", "kopi")
	} else {
		part, err := w.CreateFormFile("image", file)
		if err != nil {
			t.Fatal(err)
		}
		part.Write([]byte(content))
	}
	w.Close()
	return &buf, w.FormDataContentType() // "multipart/form-data; boundary=..."
}

func TestUpload(t *testing.T) {
	tests := []struct {
		name    string
		file    string // the file name sent; empty = no file
		content string
		login   bool
		status  int
		code    string // the expected error.code; empty on success
	}{
		{"valid png", "kopi.png", pngHead + "pixels", true, 201, ""},
		{"text named .png", "virus.png", "echo hacked", true, 415, "unsupported_type"},
		{"file too large", "besar.png", pngHead + strings.Repeat("x", 2<<10), true, 413, "file_too_large"},
		{"no file", "", "", true, 400, "no_file"},
		{"without token", "kopi.png", pngHead + "pixels", false, 401, "unauthorized"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t)
			body, contentType := multipartBody(t, tt.file, tt.content)
			req := httptest.NewRequest(http.MethodPost, "/images", body)
			req.Header.Set("Content-Type", contentType)
			if tt.login {
				req.Header.Set("Authorization", "Bearer "+token(t))
			}
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			var got struct {
				URL   string `json:"url"`
				Error struct {
					Code string `json:"code"`
				} `json:"error"`
			}
			json.Unmarshal(w.Body.Bytes(), &got)
			if w.Code != tt.status || got.Error.Code != tt.code {
				t.Fatalf("got %d %q, want %d %q (body %s)", w.Code, got.Error.Code, tt.status, tt.code, w.Body)
			}
			if tt.status != http.StatusCreated {
				return
			}
			// the saved file must be downloadable again from its URL, with the same content
			w = httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, got.URL, nil))
			if w.Code != http.StatusOK || w.Body.String() != tt.content {
				t.Errorf("GET %s = %d, body %q", got.URL, w.Code, w.Body)
			}
		})
	}
}
```
