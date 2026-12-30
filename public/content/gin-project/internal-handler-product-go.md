**Kegunaan:** route produk. Handler hanya urusan HTTP: baca request, panggil service, kirim response.

| Route | Method handler | Siapa | Berhasil |
|---|---|---|---|
| `GET /products` | `list` | semua orang | 200 + daftar, query `q`, `after_id`, `limit` |
| `GET /products/:id` | `get` | semua orang | 200 + header `X-Cache` |
| `POST /products` | `create` | admin | 201 |
| `PUT /products/:id` | `update` | admin | 200 |
| `DELETE /products/:id` | `delete` | admin | 204 tanpa body |
| `POST /products/:id/image` | `image` | admin | 200 + produk dengan `image_url` |

Pola setiap method sama:

1. Baca input: `ShouldBindJSON` (body), `ShouldBindQuery` (query string), atau `paramID`.
2. Panggil service dengan `c.Request.Context()`.
3. Kalau error: `c.Error(err)` lalu `return`. Error binding diberi tanda `SetType(gin.ErrorTypeBind)` supaya `ErrorHandler` tahu ini input yang salah (400).
4. Kalau berhasil: `c.JSON(...)`.

- `Register` menerima dua middleware, `auth` (`RequireLogin`) dan `admin` (`RequireAdmin`), dan memasangnya hanya di route tulis.
- `get` memasang `X-Cache` **sebelum** mengecek error. Jadi 404 yang diambil dari cache ("produk ini tidak ada" yang diingat sebentar) juga membawa `X-Cache: HIT`.
- `image` membatasi body dengan `limitBody` (dari `upload.go`), membaca field `image`, lalu menyerahkan semuanya ke `ProductService.SetImage`: simpan gambar baru, pasang `image_url`, hapus gambar lama.

**Di slide:** dibuat di langkah 8, header `X-Cache` di langkah 16 (dipasang sebelum cek error sejak langkah 19), `c.Error` di langkah 25 dan 26, middleware auth di langkah 32, admin di langkah 33, route gambar produk di langkah 42 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
	svc     *service.ProductService
	uploads *service.UploadService // hanya untuk batas body upload gambar
}

func NewProductHandler(svc *service.ProductService, uploads *service.UploadService) *ProductHandler {
	return &ProductHandler{svc: svc, uploads: uploads}
}

// Register memasang semua route produk di router.
// GET boleh untuk semua orang; POST, PUT, DELETE harus lewat middleware auth dan admin dulu.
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
	status := "MISS"
	if hit {
		status = "HIT"
	}
	c.Header("X-Cache", status) // dipasang dulu, supaya 404 dari cache juga terlihat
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
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}

// image: POST /products/:id/image, satu file gambar dari field "image"
func (h *ProductHandler) image(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	limitBody(c, h.uploads.MaxBody())
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err)) // sama seperti upload biasa
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // hapus file sementara, kalau ada
	p, err := h.svc.SetImage(c.Request.Context(), id, file)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```
