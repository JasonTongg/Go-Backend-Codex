package handler

import (
	"errors"
	"fmt"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// fail: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func fail(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: error dari ShouldBind... diubah menjadi daftar field yang salah
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) { // bukan error validasi: JSON rusak, tipe salah, dll.
		fail(c, http.StatusBadRequest, "bad_request", "invalid request")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

// paramID membaca :id. Kalau bukan angka, response 400 sudah dikirim.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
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
	fail(c, http.StatusNotFound, "route_not_found", "route not found")
}

// NoMethod: alamatnya ada, tapi method-nya salah (misalnya PATCH /products)
func NoMethod(c *gin.Context) {
	fail(c, http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed")
}
