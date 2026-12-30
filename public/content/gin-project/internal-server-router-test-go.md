**Kegunaan:** test untuk seluruh API lewat router yang sama persis dengan aplikasi (`server.NewRouter`), tetapi **tanpa PostgreSQL dan tanpa Redis**.

`newTestRouter` menyiapkan:

- repository produk di memori (`repository.NewMemory()`), jadi setiap kasus mulai dari Kopi dan Teh;
- client Redis yang setiap koneksinya langsung gagal. Cache dan rate limit sudah dibuat tetap jalan saat Redis mati, jadi semua request tetap dilayani, dan `X-Cache` selalu `MISS`;
- folder upload sementara (`t.TempDir()`) yang dihapus otomatis setelah test;
- `new(server.Health)` tanpa database, karena `/readyz` tidak dipanggil di test ini.

| Test | Yang dicek |
|---|---|
| `TestProductRoutes` | 17 kasus: CRUD, 401 tanpa token dan dengan token palsu, 403 untuk customer, validasi (setiap kesalahan field berupa objek `field`, `rule`, `param`, `message`), JSON rusak, 404, 405, dan `/healthz`. Status dan body harus sama persis |
| `TestGetSetsCacheHeader` | header `X-Cache` dan `X-Request-ID` |
| `TestUpload` | PNG asli (201), teks bernama `.png` (415), file terlalu besar (413), tanpa file (400), tanpa token (401), customer (403); file yang tersimpan harus bisa diunduh lagi dengan isi yang sama |
| `TestValidationLanguage` | body dan header `Content-Language` untuk `en`, `id`, header dari browser, dan bahasa yang tidak didukung (`ja`, jatuh ke bahasa Inggris) |

- `token(t, role)` membuat JWT yang sah untuk user 1 dengan role `admin` atau `customer`, ditandatangani dengan secret yang sama, tanpa perlu register dan login.
- Service diuji terpisah dengan Redis palsu: `service/product_test.go` dan `service/auth_test.go`.
- Jalankan semua test dengan `go test ./...` (hasil asli ada di [README.md](#gin-project--readme-md)).

Lihat [Testing](#gin--testing).

**Di slide:** dibuat di langkah 47, kalimat error berubah di langkah 49 sampai 51, kesalahan field menjadi objek di langkah 52, `Content-Language` ikut dicek di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package server_test

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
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

// newTestRouter: router yang sama persis dengan aplikasi, tapi tanpa PostgreSQL dan Redis.
func newTestRouter(t *testing.T) *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // wajib diisi untuk cors.New
		Rate:   config.RateConfig{PerMinute: 60, LoginPerMinute: 10, LoginEmailPerMinute: 5},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute, RefreshTTL: time.Hour},
		// folder upload sementara, dihapus otomatis setelah test; batas kecil supaya body test kecil
		Upload: config.UploadConfig{Dir: t.TempDir(), MaxFileSize: 1 << 10, MaxFiles: 2},
	}
	// Redis sengaja tidak ada: setiap koneksi langsung gagal, tanpa coba ulang.
	// Cache dan rate limit sudah dibuat tetap jalan saat Redis mati.
	rdb := redis.NewClient(&redis.Options{
		Dialer: func(ctx context.Context, network, addr string) (net.Conn, error) {
			return nil, errors.New("no redis in tests")
		},
		MaxRetries:    -1,
		DialerRetries: 1,
	})
	slog.SetDefault(slog.New(slog.DiscardHandler)) // log "Redis mati" dari kode kita tidak perlu ikut di output test
	logging.Disable()                              // begitu juga log dari library go-redis

	logger := slog.New(slog.DiscardHandler)
	uni, err := validation.Setup() // kalimat error en + id, sama seperti aplikasi
	if err != nil {
		t.Fatal(err)
	}
	limiter := platform.NewLimiter(rdb)
	authSvc := service.NewAuthService(nil, rdb, limiter, cfg.Rate, cfg.Auth) // repository user tidak dipakai di test ini
	uploadSvc := service.NewUploadService(cfg.Upload)
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache, uploadSvc)
	return server.NewRouter(cfg, logger, uni, limiter, authSvc,
		handler.NewProductHandler(productSvc, uploadSvc), handler.NewAuthHandler(authSvc),
		handler.NewUploadHandler(uploadSvc),
		new(server.Health)) // tanpa database: /readyz tidak dipanggil di test ini
}

// token membuat JWT yang sah untuk user 1 dengan role tertentu, ditandatangani dengan secret yang sama
func token(t *testing.T, role string) string {
	claims := jwt.MapClaims{"sub": "1", "role": role, "exp": time.Now().Add(time.Hour).Unix()}
	s, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func TestProductRoutes(t *testing.T) {
	tok := token(t, "admin")
	tests := []struct {
		name   string
		method string
		path   string
		body   string
		token  string
		status int
		want   string // body yang diharapkan, persis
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
		{"create as customer", "POST", "/products", `{"name":"Susu","price":18000}`, token(t, "customer"), 403,
			`{"error":{"code":"forbidden","message":"admin only"}}`},
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}}`},
		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"name must be at least 2 characters in length"}],"message":"input is not valid"}}`},
		{"limit too small", "GET", "/products?limit=0", "", "", 400,
			`{"error":{"code":"validation_failed","fields":[{"field":"limit","rule":"min","param":"1","message":"limit must be 1 or greater"}],"message":"input is not valid"}}`},
		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
			`{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
			`{"error":{"code":"bad_request","message":"invalid request"}}`},
		{"create ok", "POST", "/products", `{"name":"  Susu  ","price":18000}`, tok, 201,
			`{"id":3,"name":"Susu","price":18000}`},
		{"delete ok", "DELETE", "/products/2", "", tok, 204, ``},
		{"route not found", "GET", "/nope", "", "", 404,
			`{"error":{"code":"route_not_found","message":"route not found"}}`},
		{"wrong method", "PATCH", "/products", "", "", 405,
			`{"error":{"code":"method_not_allowed","message":"method not allowed"}}`},
		{"health check", "GET", "/healthz", "", "", 200, `{"status":"ok"}`},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t) // router baru per kasus: data selalu mulai dari Kopi dan Teh

			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", "application/json")
			if tt.token != "" {
				req.Header.Set("Authorization", "Bearer "+tt.token)
			}
			w := httptest.NewRecorder() // menangkap response, tanpa membuka port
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

func TestGetSetsCacheHeader(t *testing.T) {
	r := newTestRouter(t)
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))

	// Redis mati: data tetap datang dari repository, jadi selalu MISS
	if got := w.Header().Get("X-Cache"); got != "MISS" {
		t.Errorf("X-Cache = %q, want MISS", got)
	}
	if w.Header().Get("X-Request-ID") == "" {
		t.Error("X-Request-ID is empty")
	}
}

// tanda PNG di awal file; http.DetectContentType hanya melihat byte awal
const pngHead = "\x89PNG\r\n\x1a\n"

// multipartBody: body multipart/form-data dengan satu file di field "image".
// Kalau file kosong, form hanya berisi field teks (tanpa file).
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
		file    string // nama file yang dikirim; kosong = tanpa file
		content string
		role    string // kosong = tanpa token
		status  int
		code    string // error.code yang diharapkan; kosong kalau berhasil
	}{
		{"valid png", "kopi.png", pngHead + "pixels", "admin", 201, ""},
		{"text named .png", "virus.png", "echo hacked", "admin", 415, "unsupported_type"},
		{"file too large", "besar.png", pngHead + strings.Repeat("x", 2<<10), "admin", 413, "file_too_large"},
		{"no file", "", "", "admin", 400, "no_file"},
		{"without token", "kopi.png", pngHead + "pixels", "", 401, "unauthorized"},
		{"customer", "kopi.png", pngHead + "pixels", "customer", 403, "forbidden"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t)
			body, contentType := multipartBody(t, tt.file, tt.content)
			req := httptest.NewRequest(http.MethodPost, "/images", body)
			req.Header.Set("Content-Type", contentType)
			if tt.role != "" {
				req.Header.Set("Authorization", "Bearer "+token(t, tt.role))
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
			// file yang tersimpan harus bisa diunduh lagi dari URL-nya, isinya sama
			w = httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, got.URL, nil))
			if w.Code != http.StatusOK || w.Body.String() != tt.content {
				t.Errorf("GET %s = %d, body %q", got.URL, w.Code, w.Body)
			}
		})
	}
}

// Pesan validasi mengikuti header Accept-Language; bahasa yang tidak didukung jatuh ke bahasa Inggris.
func TestValidationLanguage(t *testing.T) {
	en := `{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}`
	tests := []struct {
		lang string // isi header Accept-Language
		want string
		resp string // header Content-Language yang diharapkan
	}{
		{"en", en, "en"},
		{"id", id, "id"},
		{"id-ID,id;q=0.9,en;q=0.8", id, "id"}, // contoh header dari browser
		{"ja", en, "en"},                      // tidak didukung: bahasa cadangan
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
			if got := w.Header().Get("Content-Language"); got != tt.resp {
				t.Errorf("Content-Language = %q, want %q", got, tt.resp)
			}
		})
	}
}
```
