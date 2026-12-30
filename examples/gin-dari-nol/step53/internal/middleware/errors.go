package middleware

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler cukup memanggil c.Error(err) lalu return.
func ErrorHandler(uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau handler sudah menulis response sendiri
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. bahasa client dari Accept-Language, dipakai untuk SEMUA pesan
		trans := validation.Translator(uni, c.GetHeader("Accept-Language"))
		c.Header("Content-Language", trans.Locale())     // "en" atau "id"
		c.Writer.Header().Add("Vary", "Accept-Language") // isi jawaban berbeda per bahasa

		// 4. pilih jawaban dari error terakhir; yang cocok pertama menang
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, trans, appErr.Status, appErr.Code, appErr.Message, appErr.Params...)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code":    "validation_failed",
				"message": validation.Message(trans, "input is not valid"),
				"fields":  fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, dll.
			writeError(c, trans, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, trans, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // batas waktu Timeout habis
			writeError(c, trans, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 5. error lain: detailnya hanya ke log, client menerima pesan umum
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id ikut otomatis
			writeError(c, trans, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}.
// message ditulis dalam bahasa Inggris, lalu diterjemahkan ke bahasa client.
func writeError(c *gin.Context, trans ut.Translator, status int, code, message string, params ...string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": validation.Message(trans, message, params...)}})
}

// fieldError: satu kesalahan untuk satu field.
type fieldError struct {
	Field   string `json:"field"`           // path lengkap, misalnya "items[1].qty"
	Rule    string `json:"rule"`            // aturan yang gagal, misalnya "min" (sama di semua bahasa)
	Param   string `json:"param,omitempty"` // nilai aturannya, misalnya "8"
	Message string `json:"message"`         // kalimat untuk manusia, ikut bahasa client
}

// fieldErrors: [{"field":"password","rule":"min","param":"8","message":"..."}, ...]
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) []fieldError {
	fields := make([]fieldError, 0, len(ve))
	for _, fe := range ve {
		fields = append(fields, fieldError{
			Field:   fieldPath(fe),
			Rule:    fe.Tag(),
			Param:   fe.Param(),
			Message: fe.Translate(trans),
		})
	}
	return fields
}

// fieldPath: "orderInput.items[1].qty" -> "items[1].qty" (buang nama struct di depan).
func fieldPath(fe validator.FieldError) string {
	_, path, ok := strings.Cut(fe.Namespace(), ".")
	if !ok {
		return fe.Field()
	}
	return path
}
