package main

import (
	"errors"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"toko/internal/model"
	"toko/internal/repository"
	"toko/internal/service"
)

// svc: aturan bisnis produk. Repository diberikan dari luar lewat parameter.
var svc = service.NewProductService(repository.NewMemory())

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}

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

// failErr: error dari service diubah menjadi status HTTP
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // detailnya hanya masuk log, tidak dikirim ke client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

func listProducts(c *gin.Context) {
	var q model.ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	out, err := svc.List(c.Request.Context(), q)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, out)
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

func getProduct(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func createProduct(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p, err := svc.Create(c.Request.Context(), in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}

func updateProduct(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := svc.Update(c.Request.Context(), id, in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func deleteProduct(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := svc.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
		return
	}
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
