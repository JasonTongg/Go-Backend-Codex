**What it is for:** the image upload routes. The handler only reads the multipart form; checking and saving live in `UploadService` (`service/upload.go`).

| Route | Form field | On success |
|---|---|---|
| `POST /images` | `image` (one file) | 201 `{"url":"/uploads/<random name>.png"}` |
| `POST /images/many` | `images` (up to `upload.max_files`, which is 5) | 201 `{"urls":[...]}` |

- Both are admin only: `auth` (`RequireLogin`) then `admin` (`RequireAdmin`). No token → 401, a customer → 403.
- `limitBody` wraps the body in `http.MaxBytesReader`: a body larger than `MaxBody()` stops being read, it is not buffered first. `ProductHandler` uses the same function for `POST /products/:id/image`.
- `formError` turns errors from reading the form into answers: body too large → 413 `too_large`, field missing → 400 `no_file`, not multipart → 400 `bad_request`. `ErrorHandler` translates the sentence into the client's language.
- `defer ... RemoveAll()` deletes the temporary files Go creates while reading the form.

See [Uploads, Files & Static](#gin--file-static).

**In the slides:** created in step 37 (one file), `many` in step 38, simple checks in step 39, the complete version with `UploadService` and admin only in step 40, `limitBody` became a shared function in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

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

// Register: uploads are for admins only (log in first)
func (h *UploadHandler) Register(r gin.IRouter, auth, admin gin.HandlerFunc) {
	r.POST("/images", auth, admin, h.single)
	r.POST("/images/many", auth, admin, h.many)
}

// single: one file from the "image" field
func (h *UploadHandler) single(c *gin.Context) {
	limitBody(c, h.svc.MaxBody())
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

// limitBody: a body larger than max stops being read, it is not buffered first.
// Also used by ProductHandler for product images.
func limitBody(c *gin.Context, max int64) {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, max)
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
