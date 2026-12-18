**What it is for:** builds the router and the `http.Server`. This is where the **middleware order** and the **route groups** are visible:

- `Recovery` and `ErrorHandler` are attached to every route.
- The `/api/v1` group gets the `api` rate limit (60 per minute). The login route gets an **extra** `login` rate limit (5 per minute), so the `X-RateLimit-*` headers on a login response belong to the login limiter.
- Product read routes are public. Write routes are in the `admin` group, which has `Auth`.
- `SetTrustedProxies(nil)` makes `ClientIP()` use the connection address, not the `X-Forwarded-For` header, which a client can fake. If a reverse proxy sits in front of the app, list the proxies you trust (see [Server](#gin--server)).
- The `http.Server` has timeouts so slow connections cannot hang forever.

```go
package server

import (
	"net/http"
	"time"

	"example.com/shop/internal/config"
	"example.com/shop/internal/handler"
	"example.com/shop/internal/middleware"
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
)

func NewRouter(
	cfg config.Server,
	rl config.RateLimit,
	limiter *redis_rate.Limiter,
	verifier middleware.TokenVerifier,
	auth *handler.AuthHandler,
	products *handler.ProductHandler,
	health *handler.HealthHandler,
) *gin.Engine {
	gin.SetMode(cfg.Mode)
	middleware.UseJSONFieldNames()

	r := gin.New()
	_ = r.SetTrustedProxies(nil) // ClientIP() = the connection address, not the X-Forwarded-For header
	r.Use(gin.Recovery(), middleware.ErrorHandler())

	r.GET("/healthz", health.Check)

	v1 := r.Group("/api/v1", middleware.RateLimit(limiter, "api", redis_rate.PerMinute(rl.APIPerMinute)))
	v1.POST("/auth/register", auth.Register)
	v1.POST("/auth/login",
		middleware.RateLimit(limiter, "login", redis_rate.PerMinute(rl.LoginPerMinute)),
		auth.Login)

	v1.GET("/products", products.List)
	v1.GET("/products/:id", products.Get)

	admin := v1.Group("", middleware.Auth(verifier))
	admin.POST("/products", products.Create)
	admin.PUT("/products/:id", products.Update)
	admin.DELETE("/products/:id", products.Delete)
	return r
}

func NewHTTPServer(cfg config.Server, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 3 * time.Second,
		ReadTimeout:       cfg.ReadTimeout,
		WriteTimeout:      cfg.WriteTimeout,
	}
}
```
