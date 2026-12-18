**Kegunaan:** menyusun router dan `http.Server`. Di sinilah terlihat **urutan middleware** dan **grup route**:

- `Recovery` dan `ErrorHandler` dipasang di semua route.
- Grup `/api/v1` mendapat rate limit `api` (60 per menit). Route login mendapat rate limit `login` **tambahan** (5 per menit), jadi header `X-RateLimit-*` di response login adalah milik limiter login.
- Route baca produk publik. Route tulis ada di grup `admin` yang diberi `Auth`.
- `SetTrustedProxies(nil)` membuat `ClientIP()` memakai alamat koneksi, bukan header `X-Forwarded-For` yang bisa dipalsukan client. Kalau di depan aplikasi ada reverse proxy, isi daftar proxy yang dipercaya (lihat [Server](#gin--server)).
- `http.Server` diberi timeout supaya koneksi lambat tidak menggantung selamanya.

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
	_ = r.SetTrustedProxies(nil) // ClientIP() = alamat koneksi, bukan header X-Forwarded-For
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
