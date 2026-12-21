package main

import (
	"errors"
	"net/http"
	"strconv"
	"strings"
	"sync"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// ProductInput: hanya field yang boleh dikirim client, lengkap dengan aturannya
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

var (
	mu       sync.RWMutex // menjaga products dan nextID
	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
	nextID   = int64(3)
)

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

func listProducts(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	needle := strings.ToLower(q.Q)
	mu.RLock() // RLock: banyak pembaca boleh bersamaan
	defer mu.RUnlock()
	out := []Product{} // bukan nil, supaya JSON-nya [] dan bukan null
	for _, p := range products {
		if len(out) == q.Limit {
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
	}
	c.JSON(http.StatusOK, out)
}

// findIndex membaca :id lalu mencari posisinya di slice.
// Kalau gagal, response error sudah dikirim dan ok bernilai false.
// Pemanggil wajib sudah memegang mu.
func findIndex(c *gin.Context) (int, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
		return 0, false
	}
	for i, p := range products {
		if p.ID == id {
			return i, true
		}
	}
	fail(c, http.StatusNotFound, "not_found", "product not found")
	return 0, false
}

func getProduct(c *gin.Context) {
	mu.RLock()
	defer mu.RUnlock()
	i, ok := findIndex(c)
	if !ok {
		return
	}
	c.JSON(http.StatusOK, products[i])
}

func createProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // Lock: hanya satu penulis, pembaca menunggu
	defer mu.Unlock()
	p := Product{ID: nextID, Name: strings.TrimSpace(in.Name), Price: in.Price}
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}

func updateProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // kunci setelah body dibaca: client lambat tidak menahan yang lain
	defer mu.Unlock()
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products[i].Name = strings.TrimSpace(in.Name)
	products[i].Price = in.Price
	c.JSON(http.StatusOK, products[i])
}

func deleteProduct(c *gin.Context) {
	mu.Lock()
	defer mu.Unlock()
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products = append(products[:i], products[i+1:]...)
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
