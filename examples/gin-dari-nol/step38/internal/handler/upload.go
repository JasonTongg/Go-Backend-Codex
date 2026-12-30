package handler

import (
	"net/http"
	"path/filepath"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// UploadHandler: menerima file gambar produk dan menyimpannya di folder dir.
type UploadHandler struct {
	dir string
}

func NewUploadHandler(dir string) *UploadHandler {
	return &UploadHandler{dir: dir}
}

func (h *UploadHandler) Register(r gin.IRouter) {
	r.POST("/images", h.single)
	r.POST("/images/many", h.many)
}

// single: satu file dari field "image"
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // nama field di form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	dst := filepath.Join(h.dir, file.Filename) // simpan dengan nama asli dari client
	if err := c.SaveUploadedFile(file, dst); err != nil {
		c.Error(err) // gagal menulis ke disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
}

// many: banyak file sekaligus, semuanya dengan nama field "images"
func (h *UploadHandler) many(c *gin.Context) {
	form, err := c.MultipartForm() // seluruh form: field teks dan file
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err))
		return
	}
	files := form.File["images"] // []*multipart.FileHeader
	names := make([]string, 0, len(files))
	for _, file := range files {
		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, file.Filename)); err != nil {
			c.Error(err)
			return
		}
		names = append(names, file.Filename)
	}
	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
}
