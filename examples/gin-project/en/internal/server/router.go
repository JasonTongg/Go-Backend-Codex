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

// NewRouter sets up Gin: mode, middleware, then every route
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
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
	// health checks are registered BEFORE r.Use, so without middleware:
	// no rate limit, no token needed, and they do not flood the log
	r.GET("/healthz", health.Live)
	r.GET("/readyz", health.Ready)
	r.Use(
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
		middleware.Logger(logger),         // 2. one log line per request
		middleware.ErrorHandler(uni),      // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
			AllowOrigins: cfg.CORS.Origins, // from config.yaml
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{ // headers JavaScript may read
				"X-Request-ID",
				"X-RateLimit-Limit", "X-RateLimit-Remaining", "Retry-After", // from RateLimit
			},
			MaxAge: 10 * time.Minute, // the browser keeps the preflight result
		}),
		middleware.Authenticate(authSvc),                                            // 6. who is logged in (if there is a token)
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute, middleware.ByUser), // 7. a limit per user, or per IP for guests
		middleware.Timeout(cfg.Server.RequestTimeout),                               // 8. a time limit per request
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	// product write routes (POST, PUT, DELETE) need login, and must be admin
	products.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// login: a per-IP rate limit stricter than the general one
	auth.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	// product image uploads also need login, and must be admin
	uploads.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<name>: files from the upload folder, readable by anyone
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
