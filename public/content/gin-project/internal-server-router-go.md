**Kegunaan:** menyusun Gin: mode, middleware, lalu semua route. Dipanggil oleh Wire, dan dipakai apa adanya oleh `router_test.go`.

Middleware berjalan sesuai urutan dipasang:

| No | Middleware | Tugas |
|---|---|---|
| 1 | `RequestID` | ID per request |
| 2 | `Logger` | satu baris log per request |
| 3 | `ErrorHandler` | `c.Errors` → response JSON |
| 4 | `gin.CustomRecovery(handler.Panic)` | panic → `c.Error` → 500 |
| 5 | `cors.New` | izin untuk frontend di origin lain (`cors.origins`) |
| 6 | `RateLimit` | batas request per IP |
| 7 | `Timeout` | batas waktu per request |

Lalu `Auth` hanya di route tulis.

- Urutan penting: `ErrorHandler` di luar `Recovery` supaya panic juga dijawab JSON, dan `Logger` di luar `ErrorHandler` supaya log mencatat status akhir.
- `gin.New()`: Gin kosong, tanpa Logger dan Recovery bawaan; semuanya dipasang sendiri.
- `HandleMethodNotAllowed = true`: method salah dijawab 405, bukan 404.
- `SetTrustedProxies(nil)`: header `X-Forwarded-For` tidak dipercaya, jadi IP client (dipakai rate limit) tidak bisa dipalsukan.
- CORS, hasil asli: preflight dari `http://localhost:3000` dijawab 204 dengan `Access-Control-Allow-Origin`, dari origin lain dijawab 403.
- `r.Static("/uploads", cfg.Upload.Dir)`: file di folder upload bisa dibuka siapa saja di `/uploads/<nama>`.

Lihat [Middleware](#gin--middleware).

**Di slide:** dibuat di langkah 27 (dipindah dari `main.go`), translator `uni` ditambah di langkah 32 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // kosong, tanpa middleware bawaan
	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	r.Use(
		middleware.RequestID(),               // 1. ID dulu, supaya semua log punya request_id
		middleware.Logger(logger),            // 2. satu baris log per request
		middleware.ErrorHandler(logger, uni), // 3. c.Errors -> response JSON
		gin.CustomRecovery(handler.Panic),    // 4. panic -> c.Error -> 500 lewat ErrorHandler
		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
			AllowOrigins:  cfg.CORS.Origins, // dari config.yaml
			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders:  []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{"X-Request-ID"}, // header yang boleh dibaca JavaScript
			MaxAge:        10 * time.Minute,         // browser menyimpan hasil preflight
		}),
		middleware.RateLimit(limiter, cfg.Rate),       // 6. batas request per IP
		middleware.Timeout(cfg.Server.RequestTimeout), // 7. batas waktu per request
	)
	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
	requireLogin := middleware.Auth(authSvc)
	products.Register(r, requireLogin) // auth untuk route tulis
	auth.Register(r)
	uploads.Register(r, requireLogin) // upload juga wajib login
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
```
