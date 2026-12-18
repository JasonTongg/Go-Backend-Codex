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
