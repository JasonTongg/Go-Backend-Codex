package middleware

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"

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

		// 3. pilih jawaban dari error terakhir
		err := c.Errors.Last().Err
		if errors.Is(err, model.ErrNotFound) {
			writeError(c, http.StatusNotFound, "not_found", "product not found")
			return
		}

		// 4. error lain: detailnya hanya ke log, client menerima pesan umum
		logging.From(c.Request.Context()).Error("request failed", "error", err) // request_id ikut otomatis
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: bentuk yang sama dengan fail di handler {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}
