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
	categories *handler.CategoryHandler,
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
	uploads.Register(r, requireLogin)    // upload juga wajib login
	categories.Register(r, requireLogin) // fitur baru: kategori
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
