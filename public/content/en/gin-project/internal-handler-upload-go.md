**What it is for:** the image upload routes. The handler only reads the multipart form; checking and storing live in `UploadService` (`service/upload.go`).

| Route | Form field | Real response |
|---|---|---|
| `POST /images` | `image` (one file) | 201 `{"url":"/uploads/f98bb118e294a195.png"}` |
| `POST /images/many` | `images` (up to 5 files) | 201 `{"urls":["/uploads/65d7ac2895b314f5.png","/uploads/bfbef12cc6ab4f3f.png"]}` |

- `limitBody` wraps the body in `http.MaxBytesReader`: a body larger than `MaxBody()` stops being read instead of being taken in first.
- `formError` turns errors from reading the form into answers: body too large → 413 `too_large`, field missing → 400 `no_file`, not multipart → 400 `bad_request`.
- `defer ... RemoveAll()` deletes the temporary files Go creates while reading the form.
- Both require login.

**In the slides:** created in step 22 (one file), `many` in step 23, checks in step 24, the complete version with `UploadService` in step 25 ([Online Shop API: From Zero](#dari-nol--slides)).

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

// UploadHandler: HTTP only. Checking and saving live in UploadService.
type UploadHandler struct {
	svc *service.UploadService
}

func NewUploadHandler(svc *service.UploadService) *UploadHandler {
	return &UploadHandler{svc: svc}
}

// Register: uploads only for logged-in users
func (h *UploadHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	r.POST("/images", auth, h.single)
	r.POST("/images/many", auth, h.many)
}

// single: one file from the "image" field
func (h *UploadHandler) single(c *gin.Context) {
	h.limitBody(c)
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // delete temporary files, if any
	names, err := h.svc.Save([]*multipart.FileHeader{file})
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"url": "/uploads/" + names[0]})
}

// many: up to max_files files from the "images" field
func (h *UploadHandler) many(c *gin.Context) {
	h.limitBody(c)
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

// limitBody: a body over the limit stops being read, instead of being taken in first
func (h *UploadHandler) limitBody(c *gin.Context) {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())
}

// formError: turns an error from reading the form into an AppError with the right status
func formError(err error) error {
	var tooBig *http.MaxBytesError
	switch {
	case errors.As(err, &tooBig): // the body went over the MaxBytesReader limit
		return apperror.New(http.StatusRequestEntityTooLarge, "too_large", "request body is too large", err)
	case errors.Is(err, http.ErrMissingFile): // there is no image field
		return apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", err)
	default: // not multipart/form-data, or broken
		return apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err)
	}
}
```
