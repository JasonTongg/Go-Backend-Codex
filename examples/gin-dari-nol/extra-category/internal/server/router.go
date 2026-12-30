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
	categories *handler.CategoryHandler, // fitur baru: kategori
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
	// fitur baru: kategori. GET untuk semua orang, POST harus admin
	categories.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
