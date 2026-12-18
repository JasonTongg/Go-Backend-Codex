Bab ini berisi lapisan HTTP: middleware (error handler, JWT, rate limit), handler dengan validasi, dan router beserta `http.Server`.

## `internal/middleware/middleware.go`

**Kegunaan:** tiga hal yang berlaku untuk banyak route sekaligus.

- **`ErrorHandler`**: handler cukup `c.Error(err)`. Di sini `errors.Is` / `errors.As` memetakan error ke status code. Error validasi menjadi **422 dengan daftar per field**, JSON rusak menjadi 400, dan error yang tidak dikenal menjadi **500 tanpa detail** (detail hanya masuk log). Lihat [Error Handling Validasi](#gin-validation--error-handling).
- **`UseJSONFieldNames`**: membuat nama field di pesan validasi sama dengan yang dikirim client (`price`, bukan `Price`).
- **`Auth`**: membaca `Authorization: Bearer <token>`, memanggil `Verify`, dan menghentikan request dengan 401 jika gagal. Middleware ini hanya bergantung pada interface `TokenVerifier` yang punya satu method, jadi ia tidak tahu apa-apa tentang JWT. Lihat [JWT Middleware](#jwt--middleware).
- **`RateLimit`**: satu middleware, dipakai dua kali dengan nama berbeda (`api` dan `login`) sehingga hitungannya terpisah. Key-nya per IP. Jika Redis bermasalah, request dibiarkan lewat (*fail open*). Header `X-RateLimit-*` dan `Retry-After` ditulis dari hasil `Allow`. Lihat [Rate Limit Middleware](#rate-limit--middleware) dan [Library](#rate-limit--library).

```go
package middleware

import (
	"encoding/json"
	"errors"
	"io"
	"log/slog"
	"math"
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"example.com/shop/internal/model"
	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
	"github.com/go-redis/redis_rate/v10"
)

// ---- error handler ----

// UseJSONFieldNames membuat pesan validasi memakai nama yang dikenal client
// ("price" dari tag json, "page" dari tag form), bukan nama field Go.
func UseJSONFieldNames() {
	v := binding.Validator.Engine().(*validator.Validate)
	v.RegisterTagNameFunc(func(f reflect.StructField) string {
		for _, tag := range []string{"json", "form", "uri"} {
			if name, _, _ := strings.Cut(f.Tag.Get(tag), ","); name != "" {
				return name
			}
		}
		return f.Name
	})
}

// ErrorHandler: handler cukup memanggil c.Error(err). Di sini semua error
// diubah menjadi status code dan JSON yang seragam.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 {
			return
		}
		err := c.Errors.Last().Err
		status, code, msg := http.StatusInternalServerError, "internal_error", "terjadi kesalahan di server"
		body := gin.H{}

		var (
			verrs  validator.ValidationErrors
			synErr *json.SyntaxError
			numErr *strconv.NumError
		)
		switch {
		case errors.As(err, &verrs):
			fields := map[string]string{}
			for _, fe := range verrs {
				fields[fe.Field()] = strings.TrimSpace(fe.Tag() + " " + fe.Param())
			}
			status, code, msg = http.StatusUnprocessableEntity, "validation_failed", "data tidak valid"
			body["fields"] = fields
		case errors.As(err, &synErr), errors.Is(err, io.EOF), errors.As(err, &numErr):
			status, code, msg = http.StatusBadRequest, "bad_request", "request tidak bisa dibaca"
		case errors.Is(err, model.ErrNotFound):
			status, code, msg = http.StatusNotFound, "not_found", "data tidak ditemukan"
		case errors.Is(err, model.ErrEmailTaken):
			status, code, msg = http.StatusConflict, "email_taken", "email sudah terdaftar"
		case errors.Is(err, model.ErrInvalidCredentials):
			status, code, msg = http.StatusUnauthorized, "invalid_credentials", "email atau password salah"
		case errors.Is(err, model.ErrUnauthorized):
			status, code, msg = http.StatusUnauthorized, "unauthorized", "token tidak ada atau tidak valid"
		case errors.Is(err, model.ErrTooManyRequests):
			status, code, msg = http.StatusTooManyRequests, "rate_limited", "terlalu banyak request"
		default:
			// Detail error hanya masuk log, tidak pernah dikirim ke client.
			slog.Error("unhandled error", "err", err)
		}
		body["code"], body["message"] = code, msg
		c.AbortWithStatusJSON(status, gin.H{"error": body})
	}
}

// ---- auth ----

type TokenVerifier interface {
	Verify(token string) error
}

func Auth(v TokenVerifier) gin.HandlerFunc {
	return func(c *gin.Context) {
		scheme, token, _ := strings.Cut(c.GetHeader("Authorization"), " ")
		if !strings.EqualFold(scheme, "Bearer") {
			_ = c.Error(model.ErrUnauthorized)
			c.Abort()
			return
		}
		if err := v.Verify(token); err != nil {
			_ = c.Error(err)
			c.Abort()
			return
		}
		c.Next()
	}
}

// ---- rate limit ----

// RateLimit membatasi request per IP. Nama yang berbeda berarti hitungan
// yang berbeda, jadi login punya jatah sendiri.
func RateLimit(l *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := l.Allow(c.Request.Context(), "shop:rl:"+name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis bermasalah: biarkan request lewat (fail open).
			slog.Warn("rate limit", "err", err)
			c.Next()
			return
		}
		h := c.Writer.Header()
		h.Set("X-RateLimit-Limit", strconv.Itoa(limit.Rate))
		h.Set("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			h.Set("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			_ = c.Error(model.ErrTooManyRequests)
			c.Abort()
			return
		}
		c.Next()
	}
}
```

## `internal/handler/handler.go`

**Kegunaan:** menerjemahkan HTTP ke pemanggilan service, dan sebaliknya. Pola setiap handler sama: **bind + validasi**, panggil service, tulis response. Kalau ada error, `c.Error(err)` lalu `return`.

Satu request bisa membawa data dari beberapa tempat, dan tiap tempat punya tag dan method sendiri:

| Sumber data | Tag | Method | Dipakai di |
|---|---|---|---|
| body JSON | `json` | `ShouldBindJSON` | `productBody`, `credentials` |
| path (`/products/:id`) | `uri` | `ShouldBindUri` | `productURI` |
| query string (`?page=2`) | `form` | `ShouldBindQuery` | `listQuery` |

Aturan validasi ada di tag `binding` (`required`, `min`, `gt`, `email`, ...). Perhatikan `max=72` pada password: bcrypt hanya membaca 72 byte pertama. Header `X-Cache: HIT|MISS` ditulis supaya cache terlihat saat belajar. Lihat [Binding Sumber](#gin-validation--binding-sumber) dan [Pengantar Validasi](#gin-validation--pengantar).

```go
package handler

import (
	"context"
	"net/http"
	"strconv"
	"time"

	"example.com/shop/internal/service"
	"github.com/gin-gonic/gin"
	"github.com/redis/go-redis/v9"
	"gorm.io/gorm"
)

// ---- auth ----

type AuthHandler struct{ svc *service.AuthService }

func NewAuthHandler(svc *service.AuthService) *AuthHandler { return &AuthHandler{svc: svc} }

type credentials struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt hanya membaca 72 byte
}

func (h *AuthHandler) Register(c *gin.Context) {
	var in credentials
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in.Email, in.Password)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"data": u})
}

func (h *AuthHandler) Login(c *gin.Context) {
	var in credentials
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	token, err := h.svc.Login(c.Request.Context(), in.Email, in.Password)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": gin.H{"access_token": token, "token_type": "Bearer"}})
}

// ---- products ----

type ProductHandler struct{ svc *service.ProductService }

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

type productURI struct {
	ID uint `uri:"id" binding:"required,gt=0"`
}

type productBody struct {
	Name  string `json:"name" binding:"required,min=3,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
	Stock int    `json:"stock" binding:"gte=0"`
}

func (b productBody) input() service.ProductInput {
	return service.ProductInput{Name: b.Name, Price: b.Price, Stock: b.Stock}
}

type listQuery struct {
	Page    int `form:"page,default=1" binding:"gte=1"`
	PerPage int `form:"per_page,default=10" binding:"gte=1,lte=50"`
}

func cacheHeader(c *gin.Context, hit bool) {
	if hit {
		c.Header("X-Cache", "HIT")
	} else {
		c.Header("X-Cache", "MISS")
	}
}

func (h *ProductHandler) List(c *gin.Context) {
	var q listQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		_ = c.Error(err)
		return
	}
	page, hit, err := h.svc.List(c.Request.Context(), q.Page, q.PerPage)
	if err != nil {
		_ = c.Error(err)
		return
	}
	cacheHeader(c, hit)
	c.JSON(http.StatusOK, gin.H{"data": page})
}

func (h *ProductHandler) Get(c *gin.Context) {
	var uri productURI
	if err := c.ShouldBindUri(&uri); err != nil {
		_ = c.Error(err)
		return
	}
	p, hit, err := h.svc.Get(c.Request.Context(), uri.ID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	cacheHeader(c, hit)
	c.JSON(http.StatusOK, gin.H{"data": p})
}

func (h *ProductHandler) Create(c *gin.Context) {
	var in productBody
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in.input())
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.Header("Location", "/api/v1/products/"+strconv.FormatUint(uint64(p.ID), 10))
	c.JSON(http.StatusCreated, gin.H{"data": p})
}

func (h *ProductHandler) Update(c *gin.Context) {
	var uri productURI
	var in productBody
	if err := c.ShouldBindUri(&uri); err != nil {
		_ = c.Error(err)
		return
	}
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	p, err := h.svc.Update(c.Request.Context(), uri.ID, in.input())
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": p})
}

func (h *ProductHandler) Delete(c *gin.Context) {
	var uri productURI
	if err := c.ShouldBindUri(&uri); err != nil {
		_ = c.Error(err)
		return
	}
	if err := h.svc.Delete(c.Request.Context(), uri.ID); err != nil {
		_ = c.Error(err)
		return
	}
	c.Status(http.StatusNoContent)
}

// ---- health ----

type HealthHandler struct {
	db  *gorm.DB
	rdb *redis.Client
}

func NewHealthHandler(db *gorm.DB, rdb *redis.Client) *HealthHandler {
	return &HealthHandler{db: db, rdb: rdb}
}

func (h *HealthHandler) Check(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 2*time.Second)
	defer cancel()

	status, code := gin.H{"database": "ok", "redis": "ok"}, http.StatusOK
	if sqlDB, err := h.db.DB(); err != nil || sqlDB.PingContext(ctx) != nil {
		status["database"], code = "down", http.StatusServiceUnavailable
	}
	if h.rdb.Ping(ctx).Err() != nil {
		status["redis"], code = "down", http.StatusServiceUnavailable
	}
	c.JSON(code, status)
}
```

## `internal/server/server.go`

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
