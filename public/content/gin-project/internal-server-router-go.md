**Kegunaan:** menyusun Gin: mode, health check, middleware, lalu semua route. Dipanggil oleh Wire, dan dipakai apa adanya oleh `router_test.go`.

`/healthz` dan `/readyz` didaftarkan **sebelum** `r.Use`, jadi tidak lewat middleware apa pun: tidak kena rate limit, tidak butuh token, dan tidak memenuhi log.

Middleware untuk semua route lain berjalan sesuai urutan dipasang:

| No | Middleware | Tugas |
|---|---|---|
| 1 | `RequestID` | ID per request, supaya semua log punya `request_id` |
| 2 | `Logger` | satu baris log per request |
| 3 | `ErrorHandler(uni)` | `c.Errors` → response JSON, dalam bahasa client |
| 4 | `gin.CustomRecovery(handler.Panic)` | panic → `c.Error` → 500 |
| 5 | `cors.New` | izin untuk frontend di origin lain (`cors.origins`) |
| 6 | `Authenticate` | siapa yang login, kalau ada token; token salah → 401 |
| 7 | `RateLimit(..., "api", ..., ByUser)` | batas per user, atau per IP untuk tamu |
| 8 | `Timeout` | batas waktu per request |

| Route | Penjaga |
|---|---|
| `/products` | `GET` untuk semua orang; tulis harus `RequireLogin` + `RequireAdmin` |
| `/auth` | `/auth/login` dapat rate limit `"login"` per IP (`rate.login_per_minute`) |
| `/images` | `RequireLogin` + `RequireAdmin` |
| `/uploads/<nama>` | `r.Static`: file upload, boleh dibaca siapa saja |

- Urutan penting: `ErrorHandler` di luar `Recovery` supaya panic juga dijawab JSON, `Logger` di luar `ErrorHandler` supaya log mencatat status akhir, dan `Authenticate` sebelum `RateLimit` supaya hitungannya bisa per user.
- `gin.New()`: Gin kosong, tanpa Logger dan Recovery bawaan; semuanya dipasang sendiri.
- `HandleMethodNotAllowed = true`: method salah dijawab 405, bukan 404.
- `SetTrustedProxies(nil)`: header `X-Forwarded-For` tidak dipercaya, jadi IP client (dipakai rate limit) tidak bisa dipalsukan.
- CORS mengizinkan header `Authorization`, dan `ExposeHeaders` membuat JavaScript boleh membaca `X-Request-ID`, `X-RateLimit-Limit`, `X-RateLimit-Remaining`, dan `Retry-After`. Hasil asli: preflight dari `http://localhost:3000` dijawab 204 dengan `Access-Control-Allow-Origin`, dari origin lain dijawab 403.

Lihat [Middleware](#gin--middleware).

**Di slide:** dibuat di langkah 43 (dipindah dari `main.go`, termasuk urutan middleware yang dibangun di langkah 21 sampai 36), health check ditambah di langkah 46, translator `uni` di langkah 50 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package server

import (
	"log/slog"
	"time"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/middleware"
	"toko/internal/service"
)

// NewRouter menyusun Gin: mode, middleware, lalu semua route
func NewRouter(
	cfg *config.Config,
	logger *slog.Logger,
	uni *ut.UniversalTranslator,
	limiter *redis_rate.Limiter,
	authSvc *service.AuthService,
	products *handler.ProductHandler,
	auth *handler.AuthHandler,
	uploads *handler.UploadHandler,
	health *Health,
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // kosong, tanpa middleware bawaan
	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	// health check didaftarkan SEBELUM r.Use, jadi tanpa middleware:
	// tidak kena rate limit, tidak butuh token, dan tidak memenuhi log
	r.GET("/healthz", health.Live)
	r.GET("/readyz", health.Ready)
	r.Use(
		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
		middleware.Logger(logger),         // 2. satu baris log per request
		middleware.ErrorHandler(uni),      // 3. c.Errors -> response JSON
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
			AllowOrigins: cfg.CORS.Origins, // dari config.yaml
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{ // header yang boleh dibaca JavaScript
				"X-Request-ID",
				"X-RateLimit-Limit", "X-RateLimit-Remaining", "Retry-After", // dari RateLimit
			},
			MaxAge: 10 * time.Minute, // browser menyimpan hasil preflight
		}),
		middleware.Authenticate(authSvc),                                            // 6. siapa yang login (kalau ada token)
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute, middleware.ByUser), // 7. batas per user, atau per IP untuk tamu
		middleware.Timeout(cfg.Server.RequestTimeout),                               // 8. batas waktu per request
	)
	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
	// route tulis produk (POST, PUT, DELETE) wajib login, dan harus admin
	products.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// login: rate limit per IP yang lebih ketat dari batas umum
	auth.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	// upload gambar produk juga wajib login, dan harus admin
	uploads.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
```
