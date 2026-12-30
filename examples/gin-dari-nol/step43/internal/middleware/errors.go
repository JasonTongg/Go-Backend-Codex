package middleware

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
	"toko/internal/model"
)

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler cukup memanggil c.Error(err) lalu return.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau handler sudah menulis response sendiri
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir; yang cocok pertama menang
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, dll.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // batas waktu Timeout habis
			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 4. error lain: detailnya hanya ke log, client menerima pesan umum
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id ikut otomatis
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"name": "required", "price": "gt=0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	return fields
}
