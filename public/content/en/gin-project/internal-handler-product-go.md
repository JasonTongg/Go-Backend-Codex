**What it is for:** the product routes. A handler only deals with HTTP: read the request, call the service, send the response.

| Route | Handler method | Who | On success |
|---|---|---|---|
| `GET /products` | `list` | everyone | 200 + the list, query `q`, `after_id`, `limit` |
| `GET /products/:id` | `get` | everyone | 200 + the `X-Cache` header |
| `POST /products` | `create` | admin | 201 |
| `PUT /products/:id` | `update` | admin | 200 |
| `DELETE /products/:id` | `delete` | admin | 204 with no body |
| `POST /products/:id/image` | `image` | admin | 200 + the product with `image_url` |

Every method follows the same pattern:

1. Read the input: `ShouldBindJSON` (body), `ShouldBindQuery` (query string), or `paramID`.
2. Call the service with `c.Request.Context()`.
3. On error: `c.Error(err)` and `return`. Binding errors are marked with `SetType(gin.ErrorTypeBind)` so `ErrorHandler` knows the input was wrong (400).
4. On success: `c.JSON(...)`.

- `Register` takes two middleware, `auth` (`RequireLogin`) and `admin` (`RequireAdmin`), and puts them only on the write routes.
- `get` sets `X-Cache` **before** checking the error. So a 404 that comes from the cache ("this product does not exist", remembered for a short time) also carries `X-Cache: HIT`.
- `image` limits the body with `limitBody` (from `upload.go`), reads the `image` field, then hands everything to `ProductService.SetImage`: save the new image, set `image_url`, delete the old image.

**In the slides:** created in step 8, the `X-Cache` header in step 16 (set before the error check since step 19), `c.Error` in steps 25 and 26, the auth middleware in step 32, admin in step 33, the product image route in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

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
	svc     *service.ProductService
	uploads *service.UploadService // only for the image upload body limit
}

func NewProductHandler(svc *service.ProductService, uploads *service.UploadService) *ProductHandler {
	return &ProductHandler{svc: svc, uploads: uploads}
}

// Register adds all product routes to the router.
// GET is open to everyone; POST, PUT, DELETE must pass the auth and admin middleware first.
func (h *ProductHandler) Register(r gin.IRouter, auth, admin gin.HandlerFunc) {
	g := r.Group("/products")
	g.GET("", h.list)
	g.GET("/:id", h.get)
	g.POST("", auth, admin, h.create)
	g.PUT("/:id", auth, admin, h.update)
	g.DELETE("/:id", auth, admin, h.delete)
	g.POST("/:id/image", auth, admin, h.image)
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
	status := "MISS"
	if hit {
		status = "HIT"
	}
	c.Header("X-Cache", status) // set first, so a 404 from the cache shows it too
	if err != nil {
		c.Error(err)
		return
	}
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

// image: POST /products/:id/image, one image file from the field "image"
func (h *ProductHandler) image(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	limitBody(c, h.uploads.MaxBody())
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err)) // same as a normal upload
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // delete temporary files, if any
	p, err := h.svc.SetImage(c.Request.Context(), id, file)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```
