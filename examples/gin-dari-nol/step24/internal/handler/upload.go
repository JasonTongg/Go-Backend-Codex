package handler

import (
	"mime/multipart"
	"net/http"
	"path/filepath"
	"strconv"
	"strings"
	"time"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

const (
	maxFiles = 5       // paling banyak 5 file per request
	maxSize  = 2 << 20 // 2 MiB per file
)

// ekstensi yang boleh, dilihat dari nama file
var allowedExt = map[string]bool{".png": true, ".jpg": true, ".jpeg": true}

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
	if err := check(file); err != nil {
		c.Error(err)
		return
	}
	name := uniqueName(file)
	if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
		c.Error(err) // gagal menulis ke disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": name, "size": file.Size})
}

// many: banyak file sekaligus, semuanya dengan nama field "images"
func (h *UploadHandler) many(c *gin.Context) {
	form, err := c.MultipartForm() // seluruh form: field teks dan file
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err))
		return
	}
	files := form.File["images"] // []*multipart.FileHeader
	if len(files) == 0 {
		c.Error(apperror.New(http.StatusBadRequest, "no_file", "send at least one file in field images", nil))
		return
	}
	if len(files) > maxFiles {
		c.Error(apperror.New(http.StatusBadRequest, "too_many_files", "at most 5 files per request", nil))
		return
	}
	names := make([]string, 0, len(files))
	for _, file := range files {
		if err := check(file); err != nil {
			c.Error(err)
			return
		}
		name := uniqueName(file)
		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
			c.Error(err)
			return
		}
		names = append(names, name)
	}
	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
}

// check: pemeriksaan sederhana untuk satu file, dari ukuran dan nama
func check(file *multipart.FileHeader) error {
	if file.Size > maxSize {
		return apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", "each file must be at most 2 MiB", nil)
	}
	ext := strings.ToLower(filepath.Ext(file.Filename)) // "Foto.PNG" -> ".png"
	if !allowedExt[ext] {
		return apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "only .png and .jpg files are allowed", nil)
	}
	return nil
}

// uniqueName: nama baru dari waktu sekarang, supaya file tidak saling menimpa
func uniqueName(file *multipart.FileHeader) string {
	ext := strings.ToLower(filepath.Ext(file.Filename))
	return strconv.FormatInt(time.Now().UnixNano(), 10) + ext // contoh: 1798086134123456789.png
}
