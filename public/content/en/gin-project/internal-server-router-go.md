**What it is for:** builds Gin: mode, health checks, middleware, then every route. Called by Wire, and used as is by `router_test.go`.

`/healthz` and `/readyz` are registered **before** `r.Use`, so they pass no middleware at all: no rate limit, no token needed, and they don't flood the log.

The middleware for every other route runs in the order it is added:

| No | Middleware | Job |
|---|---|---|
| 1 | `RequestID` | an ID per request, so every log line has a `request_id` |
| 2 | `Logger` | one log line per request |
| 3 | `ErrorHandler(uni)` | `c.Errors` → a JSON response, in the client's language |
| 4 | `gin.CustomRecovery(handler.Panic)` | panic → `c.Error` → 500 |
| 5 | `cors.New` | permission for a frontend on another origin (`cors.origins`) |
| 6 | `Authenticate` | who is logged in, if there is a token; a bad token → 401 |
| 7 | `RateLimit(..., "api", ..., ByUser)` | a limit per user, or per IP for guests |
| 8 | `Timeout` | a time limit per request |

| Route | Guard |
|---|---|
| `/products` | `GET` for everyone; writes need `RequireLogin` + `RequireAdmin` |
| `/auth` | `/auth/login` gets the `"login"` rate limit per IP (`rate.login_per_minute`) |
| `/images` | `RequireLogin` + `RequireAdmin` |
| `/uploads/<name>` | `r.Static`: uploaded files, readable by anyone |

- Order matters: `ErrorHandler` sits outside `Recovery` so a panic is also answered in JSON, `Logger` sits outside `ErrorHandler` so the log records the final status, and `Authenticate` comes before `RateLimit` so the count can be per user.
- `gin.New()`: an empty Gin, without the built-in Logger and Recovery; everything is added by hand.
- `HandleMethodNotAllowed = true`: a wrong method gets 405, not 404.
- `SetTrustedProxies(nil)`: the `X-Forwarded-For` header is not trusted, so the client IP (used by the rate limit) can't be faked.
- CORS allows the `Authorization` header, and `ExposeHeaders` lets JavaScript read `X-Request-ID`, `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `Retry-After`. Real result: a preflight from `http://localhost:3000` got 204 with `Access-Control-Allow-Origin`, one from another origin got 403.

See [Middleware](#gin--middleware).

**In the slides:** created in step 43 (moved out of `main.go`, including the middleware order built in steps 21 to 36), the health checks added in step 46, the `uni` translator in step 50 ([Online Shop API: From Zero](#dari-nol--slides)).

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
```
