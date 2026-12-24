package handler

import (
	"fmt"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// paramID membaca :id. Kalau bukan angka, error sudah dicatat dengan c.Error.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))
		return 0, false
	}
	return id, true
}

// Panic dipanggil gin.CustomRecovery saat ada panic. Panic dicatat sebagai
// error biasa, lalu middleware ErrorHandler yang menjawab 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // hentikan sisa rantai
}

// NoRoute: alamat yang tidak punya route sama sekali
func NoRoute(c *gin.Context) {
	c.Error(apperror.New(http.StatusNotFound, "route_not_found", "route not found", nil))
}

// NoMethod: alamatnya ada, tapi method-nya salah (misalnya PATCH /products)
func NoMethod(c *gin.Context) {
	c.Error(apperror.New(http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed", nil))
}
