**What it is for:** sets up Gin: the mode, the middleware, then every route. Called by Wire, and used as it is by `router_test.go`.

The middleware runs in the order it is added:

| No | Middleware | Job |
|---|---|---|
| 1 | `RequestID` | an ID per request |
| 2 | `Logger` | one log line per request |
| 3 | `ErrorHandler` | `c.Errors` → JSON response |
| 4 | `gin.CustomRecovery(handler.Panic)` | panic → `c.Error` → 500 |
| 5 | `cors.New` | permission for a frontend on another origin (`cors.origins`) |
| 6 | `RateLimit` | request limit per IP |
| 7 | `Timeout` | time limit per request |

Then `Auth` on the write routes only.

- The order matters: `ErrorHandler` sits outside `Recovery` so a panic is answered in JSON too, and `Logger` sits outside `ErrorHandler` so the log records the final status.
- `gin.New()`: an empty Gin, without the built-in Logger and Recovery; everything is added by hand.
- `HandleMethodNotAllowed = true`: a wrong method gets 405, not 404.
- `SetTrustedProxies(nil)`: the `X-Forwarded-For` header is not trusted, so the client IP (used by the rate limit) can't be faked.
- CORS, real results: a preflight from `http://localhost:3000` got 204 with `Access-Control-Allow-Origin`; one from another origin got 403.
- `r.Static("/uploads", cfg.Upload.Dir)`: files in the upload folder can be opened by anyone at `/uploads/<name>`.

See [Middleware](#gin--middleware).

**In the slides:** created in step 27 (moved out of `main.go`), the `uni` translator added in step 32 ([Online Shop API: From Zero](#dari-nol--slides)).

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
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
	r.Use(
		middleware.RequestID(),               // 1. ID first, so every log has a request_id
		middleware.Logger(logger),            // 2. one log line per request
		middleware.ErrorHandler(logger, uni), // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic),    // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
			AllowOrigins:  cfg.CORS.Origins, // from config.yaml
			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders:  []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{"X-Request-ID"}, // headers JavaScript may read
			MaxAge:        10 * time.Minute,         // the browser keeps the preflight result
		}),
		middleware.RateLimit(limiter, cfg.Rate),       // 6. request limit per IP
		middleware.Timeout(cfg.Server.RequestTimeout), // 7. time limit per request
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	requireLogin := middleware.Auth(authSvc)
	products.Register(r, requireLogin) // auth for the write routes
	auth.Register(r)
	uploads.Register(r, requireLogin) // uploads require login too
	// GET /uploads/<name>: files from the upload folder, readable by anyone
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
```
