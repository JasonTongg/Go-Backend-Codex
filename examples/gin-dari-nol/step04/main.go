package main

import (
	"net/http"
	"strconv"
	"strings"
	"sync"

	"github.com/gin-gonic/gin"
)

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// data disimpan di memori: hilang setiap kali server dimatikan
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

// GET /products?q=ko : cari berdasarkan nama
func listProducts(c *gin.Context) {
	q := strings.ToLower(c.Query("q"))
	mu.RLock() // RLock: banyak pembaca boleh bersamaan
	defer mu.RUnlock()
	out := []Product{} // bukan nil, supaya JSON-nya [] dan bukan null
	for _, p := range products {
		if strings.Contains(strings.ToLower(p.Name), q) {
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
		c.JSON(http.StatusBadRequest, gin.H{"error": "id must be a number"})
		return 0, false
	}
	for i, p := range products {
		if p.ID == id {
			return i, true
		}
	}
	c.JSON(http.StatusNotFound, gin.H{"error": "product not found"})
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
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	mu.Lock() // Lock: hanya satu penulis, pembaca menunggu
	defer mu.Unlock()
	p.ID = nextID // ID ditentukan server, bukan client
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}

func updateProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	mu.Lock() // kunci setelah body dibaca: client lambat tidak menahan yang lain
	defer mu.Unlock()
	i, ok := findIndex(c)
	if !ok {
		return
	}
	p.ID = products[i].ID
	products[i] = p
	c.JSON(http.StatusOK, p)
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
