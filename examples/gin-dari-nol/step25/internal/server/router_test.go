package server_test

import (
	"context"
	"errors"
	"io"
	"log"
	"log/slog"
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
)

const secret = "test-secret"

// newTestRouter: router yang sama persis dengan aplikasi, tapi tanpa PostgreSQL dan Redis.
func newTestRouter() *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // wajib diisi untuk cors.New
		Rate:   config.RateConfig{PerMinute: 60},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute},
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
	log.SetOutput(io.Discard) // log "Redis mati" dari kode kita tidak perlu ikut di output test
	logging.Disable()         // begitu juga log dari library go-redis

	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
	authSvc := service.NewAuthService(nil, cfg.Auth) // repository user tidak dipakai di test ini
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache)
	return server.NewRouter(cfg, logger, platform.NewLimiter(rdb), authSvc,
		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc))
}

// token membuat JWT yang sah untuk user 1, ditandatangani dengan secret yang sama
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
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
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
			r := newTestRouter() // router baru per kasus: data selalu mulai dari Kopi dan Teh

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
	r := newTestRouter()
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
