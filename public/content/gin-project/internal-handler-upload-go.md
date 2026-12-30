**Kegunaan:** route upload gambar. Handler hanya membaca form multipart; pemeriksaan dan penyimpanan ada di `UploadService` (`service/upload.go`).

| Route | Field form | Berhasil |
|---|---|---|
| `POST /images` | `image` (satu file) | 201 `{"url":"/uploads/<nama acak>.png"}` |
| `POST /images/many` | `images` (sampai `upload.max_files`, yaitu 5) | 201 `{"urls":[...]}` |

- Keduanya khusus admin: `auth` (`RequireLogin`) lalu `admin` (`RequireAdmin`). Tanpa token → 401, customer → 403.
- `limitBody` membungkus body dengan `http.MaxBytesReader`: body yang lebih besar dari `MaxBody()` berhenti dibaca, tidak ditampung dulu. Fungsi ini juga dipakai `ProductHandler` untuk `POST /products/:id/image`.
- `formError` mengubah error saat membaca form: body terlalu besar → 413 `too_large`, field tidak ada → 400 `no_file`, bukan multipart → 400 `bad_request`. Kalimatnya diterjemahkan `ErrorHandler` sesuai bahasa client.
- `defer ... RemoveAll()` menghapus file sementara yang dibuat Go saat membaca form.

Lihat [Upload, File & Static](#gin--file-static).

**Di slide:** dibuat di langkah 37 (satu file), `many` di langkah 38, pemeriksaan sederhana di langkah 39, versi lengkap dengan `UploadService` dan khusus admin di langkah 40, `limitBody` menjadi fungsi bersama di langkah 42 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package handler

import (
	"errors"
	"mime/multipart"
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
	"toko/internal/service"
)

// UploadHandler: hanya urusan HTTP. Pemeriksaan dan penyimpanan ada di UploadService.
type UploadHandler struct {
	svc *service.UploadService
}

func NewUploadHandler(svc *service.UploadService) *UploadHandler {
	return &UploadHandler{svc: svc}
}

// Register: upload hanya untuk admin (harus login dulu)
func (h *UploadHandler) Register(r gin.IRouter, auth, admin gin.HandlerFunc) {
	r.POST("/images", auth, admin, h.single)
	r.POST("/images/many", auth, admin, h.many)
}

// single: satu file dari field "image"
func (h *UploadHandler) single(c *gin.Context) {
	limitBody(c, h.svc.MaxBody())
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // hapus file sementara, kalau ada
	names, err := h.svc.Save([]*multipart.FileHeader{file})
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"url": "/uploads/" + names[0]})
}

// many: sampai max_files file dari field "images"
func (h *UploadHandler) many(c *gin.Context) {
	limitBody(c, h.svc.MaxBody())
	form, err := c.MultipartForm()
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer form.RemoveAll()
	names, err := h.svc.Save(form.File["images"])
	if err != nil {
		c.Error(err)
		return
	}
	urls := make([]string, len(names))
	for i, name := range names {
		urls[i] = "/uploads/" + name
	}
	c.JSON(http.StatusCreated, gin.H{"urls": urls})
}

// limitBody: body yang lebih besar dari max berhenti dibaca, tidak ditampung dulu.
// Dipakai juga oleh ProductHandler untuk gambar produk.
func limitBody(c *gin.Context, max int64) {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, max)
}

// formError: error saat membaca form menjadi AppError dengan status yang tepat
func formError(err error) error {
	var tooBig *http.MaxBytesError
	switch {
	case errors.As(err, &tooBig): // body melewati batas MaxBytesReader
		return apperror.New(http.StatusRequestEntityTooLarge, "too_large", "request body is too large", err)
	case errors.Is(err, http.ErrMissingFile): // tidak ada field image
		return apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", err)
	default: // bukan multipart/form-data, atau rusak
		return apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err)
	}
}
```
