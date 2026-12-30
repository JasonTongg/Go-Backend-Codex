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
