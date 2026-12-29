**What it is for:** the product routes. A handler only deals with HTTP: read the request, call the service, send the response.

| Route | Handler method | Login | On success |
|---|---|---|---|
| `GET /products` | `list` | no | 200 + the list |
| `GET /products/:id` | `get` | no | 200 + the `X-Cache` header |
| `POST /products` | `create` | yes | 201 |
| `PUT /products/:id` | `update` | yes | 200 |
| `DELETE /products/:id` | `delete` | yes | 204 with no body |

Every method follows the same pattern:

1. Read the input: `ShouldBindJSON` (body), `ShouldBindQuery` (query string), or `paramID`.
2. Call the service with `c.Request.Context()`.
3. On error: `c.Error(err)`, then `return`. Binding errors are marked with `SetType(gin.ErrorTypeBind)` so `ErrorHandler` knows the input was wrong (400).
4. On success: `c.JSON(...)`.

`Register` takes the `auth` middleware and attaches it to the write routes only.

**In the slides:** created in step 8, the `X-Cache` header in step 11, `c.Error` in steps 15 and 16, the auth middleware in step 20 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// ProductHandler: HTTP only (read the request, send the response).
// The real work is handed to the service.
type ProductHandler struct {
	svc *service.ProductService
}

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

// Register adds all product routes to the router.
// GET is open to everyone; POST, PUT, DELETE must pass the auth middleware first.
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
		c.Error(err).SetType(gin.ErrorTypeBind) // mark it: a binding error
		return
	}
	out, err := h.svc.List(c.Request.Context(), q)
	if err != nil {
		c.Error(err) // the ErrorHandler middleware answers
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
	c.Header("X-Cache", status) // makes it easy to see where the data came from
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
	c.Status(http.StatusNoContent) // 204: success, no body
}
```
