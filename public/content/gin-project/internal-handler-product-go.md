**Kegunaan:** route produk. Handler hanya urusan HTTP: baca request, panggil service, kirim response.

| Route | Method handler | Login | Berhasil |
|---|---|---|---|
| `GET /products` | `list` | tidak | 200 + daftar |
| `GET /products/:id` | `get` | tidak | 200 + header `X-Cache` |
| `POST /products` | `create` | ya | 201 |
| `PUT /products/:id` | `update` | ya | 200 |
| `DELETE /products/:id` | `delete` | ya | 204 tanpa body |

Pola setiap method sama:

1. Baca input: `ShouldBindJSON` (body), `ShouldBindQuery` (query string), atau `paramID`.
2. Panggil service dengan `c.Request.Context()`.
3. Kalau error: `c.Error(err)` lalu `return`. Error binding diberi tanda `SetType(gin.ErrorTypeBind)` supaya `ErrorHandler` tahu ini input yang salah (400).
4. Kalau berhasil: `c.JSON(...)`.

`Register` menerima middleware `auth` dan memasangnya hanya di route tulis.

**Di slide:** dibuat di langkah 8, header `X-Cache` di langkah 11, `c.Error` di langkah 15 dan 16, middleware auth di langkah 20 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// ProductHandler: hanya urusan HTTP (baca request, kirim response).
// Pekerjaan sebenarnya diserahkan ke service.
type ProductHandler struct {
	svc *service.ProductService
}

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

// Register memasang semua route produk di router.
// GET boleh untuk semua orang; POST, PUT, DELETE harus lewat middleware auth dulu.
func (h *ProductHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	g := r.Group("/products")
	g.GET("", h.list)
	g.GET("/:id", h.get)
	g.POST("", auth, h.create)
	g.PUT("/:id", auth, h.update)
	g.DELETE("/:id", auth, h.delete)
}

func (h *ProductHandler) list(c *gin.Context) {
	var q model.ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind) // tandai: error dari binding
		return
	}
	out, err := h.svc.List(c.Request.Context(), q)
	if err != nil {
		c.Error(err) // middleware ErrorHandler yang menjawab
		return
	}
	c.JSON(http.StatusOK, out)
}

func (h *ProductHandler) get(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		c.Error(err)
		return
	}
	status := "MISS"
	if hit {
		status = "HIT"
	}
	c.Header("X-Cache", status) // memudahkan melihat data datang dari mana
	c.JSON(http.StatusOK, p)
}

func (h *ProductHandler) create(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, p)
}

func (h *ProductHandler) update(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func (h *ProductHandler) delete(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
		c.Error(err)
		return
	}
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
```
