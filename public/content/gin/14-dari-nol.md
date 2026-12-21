Di slide ini kita membangun **satu API toko** (data produk) dari nol, lalu memperbaikinya sedikit demi sedikit sampai siap dipakai sungguhan. Setiap langkah hanya menambah **satu hal baru**, jadi kamu selalu tahu kenapa sebuah baris kode ada.

Setiap langkah punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Perubahan:** kode baru, atau `diff` (baris `+` ditambah, baris `-` dihapus).
3. **Jalankan dan coba:** perintah curl dan response aslinya.
4. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan dan semua response adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/gin-dari-nol/step01` sampai `step12` di repo docs ini.

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

## Peta perjalanan

| Langkah | Yang ditambah | Kenapa |
| --- | --- | --- |
| 1 | `net/http` murni, satu endpoint | titik nol: Go saja sudah bisa jadi server |
| 2 | Gin | routing dan JSON jadi lebih ringkas |
| 3 | CRUD produk di memori | API yang benar-benar berguna |
| 4 | `sync.RWMutex` | data tidak rusak saat banyak request bersamaan |
| 5 | Binding + validasi | input salah ditolak dengan pesan jelas |
| 6 | handler / service / repository | kode rapi, mudah diganti dan dites |
| 7 | PostgreSQL + GORM | data tidak hilang saat server mati |
| 8 | Viper | alamat database dan port tidak lagi ditulis di kode |
| 9 | Redis cache | GET produk lebih cepat, database lebih ringan |
| 10 | Rate limit | satu client tidak bisa membanjiri API |
| 11 | Google Wire | rakitan di `main.go` dibuat otomatis |
| 12 | `http.Server` + graceful shutdown | server aman di production |

Yang kamu butuhkan: Go 1.22 ke atas dan curl. PostgreSQL dan Redis baru dipakai mulai langkah 7 dan 9.

## Langkah 1: API paling sederhana

**Kegunaan:** melihat bahwa Go tanpa library apa pun sudah bisa menjadi web server. Ini titik nol yang akan kita perbaiki terus.

Buat folder project, lalu file `main.go`:

```bash
mkdir toko && cd toko
go mod init toko
```

```go
package main

import (
	"encoding/json"
	"log"
	"net/http"
)

func main() {
	// "GET /ping": method dan path sekaligus (Go 1.22 ke atas)
	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
	})

	log.Println("listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
```

`http.HandleFunc` mendaftarkan fungsi untuk satu route. Fungsi itu menerima `w` (tempat menulis response) dan `r` (request dari client).

## Langkah 1: jalankan dan coba

```bash
go run .
curl -i localhost:8080/ping
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /ping` | 200 | `{"message":"pong"}` |
| `POST /ping` | 405 | `Method Not Allowed` |

Untuk satu endpoint, ini sudah cukup. Tapi kita harus menulis header `Content-Type` sendiri, memanggil `json.NewEncoder` sendiri, dan nanti membaca path parameter, validasi, serta middleware juga sendiri. Semakin banyak endpoint, semakin banyak kode berulang.

**Sekarang API kita bisa** menjawab `GET /ping` dengan JSON.

## Langkah 2: pindah ke Gin

**Masalah:** di langkah 1, setiap handler menulis header dan meng-encode JSON sendiri.

Gin mengurus itu dengan satu baris `c.JSON(...)`. Pasang dulu:

```bash
go get github.com/gin-gonic/gin
```

```diff
 package main
 
 import (
-	"encoding/json"
-	"log"
 	"net/http"
+
+	"github.com/gin-gonic/gin"
 )
 
 func main() {
-	// "GET /ping": method dan path sekaligus (Go 1.22 ke atas)
-	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
-		w.Header().Set("Content-Type", "application/json")
-		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
+	r := gin.Default() // sudah termasuk middleware Logger dan Recovery
+
+	r.GET("/ping", func(c *gin.Context) {
+		c.JSON(http.StatusOK, gin.H{"message": "pong"})
 	})
 
-	log.Println("listening on :8080")
-	log.Fatal(http.ListenAndServe(":8080", nil))
+	r.Run(":8080")
 }
```

- `gin.Default()` membuat router yang sudah memasang **Logger** (mencatat setiap request) dan **Recovery** (panic tidak mematikan server).
- `gin.H` hanyalah `map[string]any`, singkatan untuk membuat JSON.
- `r.Run(":8080")` menjalankan server.

## Langkah 2: jalankan dan coba

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /ping` | 200 | `{"message":"pong"}` |
| `POST /ping` | 404 | `404 page not found` |

Perhatikan bedanya dengan langkah 1. Secara bawaan, Gin menjawab **404** untuk method yang salah, bukan 405. Penjelasan lengkap dan cara mengubahnya ada di [Golang Gin: Routing](#gin--routing).

Di terminal, Logger dari `gin.Default()` mencatat setiap request:

```text
[GIN] 2026/12/21 - 09:05:19 | 200 |  167.6µs |             ::1 | GET      "/ping"
[GIN] 2026/12/21 - 09:05:19 | 404 |    483ns |             ::1 | POST     "/ping"
```

**Sekarang API kita bisa** melakukan hal yang sama dengan kode lebih pendek, plus log dan perlindungan dari panic.

## Langkah 3: CRUD produk di memori (1/4)

**Masalah:** `/ping` tidak berguna untuk toko. Kita butuh daftar produk yang bisa dibaca, ditambah, diubah, dan dihapus (CRUD).

Untuk sekarang data disimpan di **slice** di memori. Database menyusul di langkah 7.

```go
package main

import (
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
)

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// data disimpan di memori: hilang setiap kali server dimatikan
var (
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
```

Tag `json:"id"` menentukan nama key di JSON. Setiap route ditulis dengan method-nya sendiri: `GET`, `POST`, `PUT`, `DELETE`. Bagian `:id` adalah **path parameter**, misalnya `/products/2`.

## Langkah 3: CRUD produk di memori (2/4)

Daftar produk dan fungsi bantu untuk mencari satu produk:

```go
// GET /products?q=ko : cari berdasarkan nama
func listProducts(c *gin.Context) {
	q := strings.ToLower(c.Query("q"))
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
```

- `c.Query("q")` membaca query string `?q=...`. Kalau tidak ada, hasilnya string kosong, dan semua produk cocok.
- `c.Param("id")` membaca path parameter. Nilainya selalu string, jadi diubah ke angka dengan `strconv.ParseInt`.

## Langkah 3: CRUD produk di memori (3/4)

```go
func getProduct(c *gin.Context) {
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
	p.ID = nextID // ID ditentukan server, bukan client
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}
```

- `c.ShouldBindJSON(&p)` membaca body JSON ke struct `p`.
- Produk baru dibalas dengan status **201 Created**, bukan 200. Status yang tepat membantu client tahu apa yang terjadi.

## Langkah 3: CRUD produk di memori (4/4)

```go
func updateProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	i, ok := findIndex(c)
	if !ok {
		return
	}
	p.ID = products[i].ID
	products[i] = p
	c.JSON(http.StatusOK, p)
}

func deleteProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products = append(products[:i], products[i+1:]...)
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
```

`c.Status(http.StatusNoContent)` mengirim **204** tanpa body: "berhasil, tidak ada yang perlu dikirim balik".

## Langkah 3: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products?q=ko` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products/99` | 404 | `{"error":"product not found"}` |
| `GET /products/abc` | 400 | `{"error":"id must be a number"}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":21000}` | 200 | `{"id":3,"name":"Susu Coklat","price":21000}` |
| `DELETE /products/2` | 204 | (kosong) |
| `DELETE /products/2` | 404 | `{"error":"product not found"}` |
| `POST /products` `{"name":"","price":-5}` | 201 | `{"id":4,"name":"","price":-5}` |

Contoh curl untuk POST:

```bash
curl -i -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Sekarang API kita bisa** CRUD produk. Tapi lihat baris terakhir: produk tanpa nama dengan harga −5 tetap diterima. Itu diperbaiki di langkah 5. Ada masalah lain yang lebih tersembunyi, dibahas di slide berikutnya.

## Langkah 4: masalah data race

**Masalah:** Gin menjalankan setiap request di **goroutine** sendiri, jadi banyak request bisa jalan **bersamaan**. Di langkah 3, semuanya membaca dan menulis `products` dan `nextID` yang sama tanpa pengaman.

Kita buktikan dengan race detector bawaan Go. Jalankan server dengan `-race`, lalu kirim 50 POST sekaligus dari terminal lain:

```bash
go run -race .

for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
curl -s localhost:8080/products | jq length
```

Seharusnya ada 2 + 50 = **52** produk. Hasil di mesin kami (angkanya bisa berbeda setiap kali dicoba):

| Versi | `jq length` | Peringatan `WARNING: DATA RACE` di log |
| --- | --- | --- |
| Langkah 3 (tanpa pengaman) | 44 | 7 |
| Langkah 4 (dengan mutex) | 52 | 0 |

Di langkah 3, **8 produk hilang** tanpa satu pun error. Dua request membaca `nextID` yang sama, lalu saling menimpa saat `append`.

## Langkah 4: pasang sync.RWMutex

`sync.RWMutex` adalah kunci: hanya satu goroutine yang boleh **menulis** dalam satu waktu, tetapi banyak goroutine boleh **membaca** bersamaan.

```diff
 	"strings"
+	"sync"
 
@@ ... @@
 var (
+	mu       sync.RWMutex // menjaga products dan nextID
 	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
@@ ... @@
 	q := strings.ToLower(c.Query("q"))
+	mu.RLock() // RLock: banyak pembaca boleh bersamaan
+	defer mu.RUnlock()
 	out := []Product{} // bukan nil, supaya JSON-nya [] dan bukan null
@@ ... @@
 // Kalau gagal, response error sudah dikirim dan ok bernilai false.
+// Pemanggil wajib sudah memegang mu.
 func findIndex(c *gin.Context) (int, bool) {
@@ ... @@
 func getProduct(c *gin.Context) {
+	mu.RLock()
+	defer mu.RUnlock()
 	i, ok := findIndex(c)
@@ ... @@
 	}
+	mu.Lock() // Lock: hanya satu penulis, pembaca menunggu
+	defer mu.Unlock()
 	p.ID = nextID // ID ditentukan server, bukan client
@@ ... @@
 	}
+	mu.Lock() // kunci setelah body dibaca: client lambat tidak menahan yang lain
+	defer mu.Unlock()
 	i, ok := findIndex(c)
@@ ... @@
 func deleteProduct(c *gin.Context) {
+	mu.Lock()
+	defer mu.Unlock()
 	i, ok := findIndex(c)
```

- `RLock`/`RUnlock` untuk handler yang hanya membaca (`list`, `get`).
- `Lock`/`Unlock` untuk handler yang mengubah data (`create`, `update`, `delete`).
- `defer` memastikan kunci dibuka walaupun fungsi berhenti di tengah (misalnya `return` setelah 404).

**Sekarang API kita bisa** melayani banyak request bersamaan tanpa kehilangan data.

## Langkah 5: validasi input (1/3)

**Masalah:** di langkah 3, `{"name":"","price":-5}` tetap disimpan. Selain itu, error dikirim sebagai string biasa, jadi client sulit membedakan jenis error.

Solusinya ada dua:

1. Struct **khusus input** dengan tag `binding`. Gin memeriksanya otomatis saat `ShouldBindJSON` atau `ShouldBindQuery`.
2. Satu **bentuk error** untuk semua response: `{"error": {"code", "message"}}`.

```go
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
```

- `binding:"required,min=2,max=100"`: nama wajib ada, panjangnya 2 sampai 100 karakter.
- `binding:"required,gt=0"`: harga wajib ada dan harus lebih besar dari 0.
- `form:"limit,default=10"`: `?limit=` dibaca dari query string, dan bernilai 10 kalau tidak dikirim.

Client tidak bisa lagi mengirim `id`, karena field itu tidak ada di `ProductInput`.

## Langkah 5: validasi input (2/3)

Dua fungsi bantu untuk mengirim error:

```go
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
```

`validator.ValidationErrors` berisi satu `FieldError` per aturan yang gagal. Dari situ kita ambil nama field dan aturannya, lalu kirim ke client sebagai `fields`.

## Langkah 5: validasi input (3/3)

Handler `create` dan `update` sekarang membaca `ProductInput`, lalu menyusun `Product` sendiri:

```go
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
```

`strings.TrimSpace` membuang spasi di awal dan akhir nama. `listProducts` memakai `ShouldBindQuery(&q)` dengan cara yang sama, dan `findIndex` memakai `fail(...)` untuk 400 dan 404.

## Langkah 5: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST` `{"name":"S","price":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}}` |
| `POST` `{"price":"mahal"}` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `POST` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `GET /products?limit=1` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

Perhatikan `price: 0` gagal di aturan `required`, bukan `gt=0`. Untuk angka, `required` menolak nilai nol. Daftar aturan lengkap ada di [Golang Gin Validation](#gin-validation--pengantar).

**Sekarang API kita bisa** menolak input yang salah dan selalu membalas error dengan bentuk yang sama.

## Langkah 6: memecah main.go

**Masalah:** `main.go` sekarang 162 baris dan mencampur semuanya: route, aturan bisnis, dan penyimpanan data. Kalau nanti data pindah ke PostgreSQL, hampir semua fungsi harus ditulis ulang.

Kita pecah menjadi **tiga lapisan**, masing-masing dengan satu tugas:

| Lapisan | Tugas | Tidak boleh tahu soal |
| --- | --- | --- |
| `handler` | baca request, kirim response | database |
| `service` | aturan bisnis (misalnya merapikan nama) | HTTP dan Gin |
| `repository` | simpan dan ambil data | HTTP dan aturan bisnis |

```text
toko/
├── cmd/api/main.go            merakit semuanya lalu menjalankan server
└── internal/
    ├── model/product.go       struct yang dipakai semua lapisan
    ├── repository/
    │   ├── product.go         interface ProductRepository
    │   └── memory.go          penyimpanan di memori (isi langkah 5)
    ├── service/product.go
    └── handler/
        ├── product.go         route dan handler
        └── response.go        fail, failBind, failErr, paramID
```

Folder `internal/` hanya bisa di-import dari dalam module `toko` sendiri.

## Langkah 6: model

Semua struct pindah ke satu package, ditambah satu error bersama:

```go
package model

import "errors"

// Product: data produk yang disimpan dan dikirim ke client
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

// ErrNotFound dipakai semua lapisan untuk "produk tidak ada"
var ErrNotFound = errors.New("product not found")
```

`ErrNotFound` adalah cara repository memberi tahu "produk tidak ada" tanpa tahu soal HTTP. Handler yang nanti mengubahnya menjadi 404.

## Langkah 6: repository sebagai interface

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: cara menyimpan produk. Service hanya mengenal interface ini,
// jadi tempat penyimpanannya (memori, PostgreSQL) bisa diganti tanpa mengubah service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
}
```

Inilah kunci seluruh langkah 6. **Service hanya mengenal interface ini.** Di langkah 7, kita cukup membuat implementasi baru untuk PostgreSQL, tanpa mengubah service atau handler.

Setiap method menerima `ctx context.Context`. Isinya `c.Request.Context()` dari handler, supaya query bisa dibatalkan kalau client sudah pergi. Penjelasan lengkapnya ada di [Golang Gin: Context & Goroutine](#gin--context).

## Langkah 6: repository memori (1/3)

Isi slice dan mutex dari langkah 5 pindah ke sini. Bedanya, sekarang keduanya menjadi field struct, bukan variabel global:

```go
package repository

import (
	"context"
	"strings"
	"sync"

	"toko/internal/model"
)

// memoryRepo: isi main.go langkah 5 (slice + mutex), sekarang di balik interface
type memoryRepo struct {
	mu       sync.RWMutex
	products []model.Product
	nextID   int64
}

func NewMemory() ProductRepository {
	return &memoryRepo{
		products: []model.Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}},
		nextID:   3,
	}
}

```

`NewMemory` mengembalikan tipe interface `ProductRepository`, jadi pemakainya tidak perlu tahu struct `memoryRepo`.

## Langkah 6: repository memori (2/3)

```go
func (r *memoryRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	needle := strings.ToLower(q)
	out := []model.Product{}
	for _, p := range r.products {
		if len(out) == limit {
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
	}
	return out, nil
}

// index mencari posisi produk; -1 kalau tidak ada. Pemanggil memegang r.mu.
func (r *memoryRepo) index(id int64) int {
	for i, p := range r.products {
		if p.ID == id {
			return i
		}
	}
	return -1
}

func (r *memoryRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	i := r.index(id)
	if i < 0 {
		return model.Product{}, model.ErrNotFound
	}
	return r.products[i], nil
}
```

## Langkah 6: repository memori (3/3)

```go
func (r *memoryRepo) Create(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = r.nextID
	r.nextID++
	r.products = append(r.products, *p)
	return nil
}

func (r *memoryRepo) Update(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(p.ID)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products[i] = *p
	return nil
}

func (r *memoryRepo) Delete(ctx context.Context, id int64) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(id)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products = append(r.products[:i], r.products[i+1:]...)
	return nil
}
```

Repository mengembalikan **error**, bukan mengirim response. Ia tidak tahu soal Gin sama sekali.

## Langkah 6: service (1/2)

```go
package service

import (
	"context"
	"strings"

	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: aturan bisnis produk. Tidak tahu apa-apa soal HTTP atau Gin.
type ProductService struct {
	repo repository.ProductRepository
}

func NewProductService(repo repository.ProductRepository) *ProductService {
	return &ProductService{repo: repo}
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.Limit)
}

func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, error) {
	return s.repo.Get(ctx, id)
}
```

Service menerima repository lewat parameter `NewProductService`, bukan membuatnya sendiri. Pola ini disebut **dependency injection**, dan nanti dipakai Wire di langkah 11.

## Langkah 6: service (2/2)

```go
func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	return s.repo.Delete(ctx, id)
}
```

Sekarang service masih tipis, karena hanya merapikan nama lalu meneruskan ke repository. Itu tidak apa-apa. Di langkah 9, logika cache Redis akan masuk ke sini.

## Langkah 6: handler (1/4)

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// ProductHandler: hanya urusan HTTP (baca request, kirim response).
// Pekerjaan sebenarnya diserahkan ke service.
type ProductHandler struct {
	svc *service.ProductService
}

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

// Register memasang semua route produk di router
func (h *ProductHandler) Register(r gin.IRouter) {
	g := r.Group("/products")
	g.GET("", h.list)
	g.GET("/:id", h.get)
	g.POST("", h.create)
	g.PUT("/:id", h.update)
	g.DELETE("/:id", h.delete)
}
```

`r.Group("/products")` membuat awalan bersama, jadi route di dalamnya cukup ditulis `""` dan `"/:id"`.

## Langkah 6: handler (2/4)

```go
func (h *ProductHandler) list(c *gin.Context) {
	var q model.ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	out, err := h.svc.List(c.Request.Context(), q)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, out)
}

func (h *ProductHandler) get(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

Pola setiap handler sama: baca input, panggil service, lalu ubah hasilnya menjadi response.

## Langkah 6: handler (3/4)

```go
func (h *ProductHandler) create(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}

func (h *ProductHandler) update(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

## Langkah 6: handler (4/4)

```go
func (h *ProductHandler) delete(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
		return
	}
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
```

## Langkah 6: response.go

```go
// failErr: error dari service diubah menjadi status HTTP
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // detailnya hanya masuk log, tidak dikirim ke client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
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
```

`fail` dan `failBind` sama persis dengan langkah 5. Fungsi baru `failErr` adalah satu-satunya tempat yang mengubah error menjadi status HTTP: `ErrNotFound` menjadi 404, error lain menjadi 500. Detail error 500 hanya dicatat di log lewat `c.Error`, karena bisa berisi informasi internal.

## Langkah 6: main.go dan hasilnya

```go
package main

import (
	"github.com/gin-gonic/gin"

	"toko/internal/handler"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	// rakit dari bawah ke atas: repository -> service -> handler
	repo := repository.NewMemory()
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(":8080")
}
```

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

Response-nya sama persis dengan langkah 5. Memang begitu tujuannya: kita merapikan struktur **tanpa mengubah perilaku**.

**Sekarang API kita bisa** diganti tempat penyimpanannya tanpa menyentuh handler dan service.

## Langkah 7: PostgreSQL + GORM

**Masalah:** data di memori hilang setiap kali server di-restart, dan tidak bisa dipakai bersama oleh lebih dari satu server.

Siapkan database `toko` dengan user `toko` (jalankan sebagai superuser PostgreSQL, misalnya `postgres`):

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Lalu pasang GORM dan driver PostgreSQL-nya:

```bash
go get gorm.io/gorm gorm.io/driver/postgres
```

Di `model`, `Product` mendapat tag `gorm` supaya GORM tahu bentuk kolomnya:

```diff
 import "errors"
 
-// Product: data produk yang disimpan dan dikirim ke client
+// Product: data produk yang disimpan dan dikirim ke client.
+// Tag gorm dipakai AutoMigrate untuk membuat kolom tabel products.
 type Product struct {
-	ID    int64  `json:"id"`
-	Name  string `json:"name"`
-	Price int64  `json:"price"`
+	ID    int64  `json:"id" gorm:"primaryKey"`
+	Name  string `json:"name" gorm:"size:100;not null"`
+	Price int64  `json:"price" gorm:"not null"`
 }
 
```

## Langkah 7: repository GORM (1/3)

File baru `internal/repository/gorm.go`, implementasi kedua dari interface yang sama:

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: ProductRepository yang menyimpan ke PostgreSQL lewat GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: query ikut batal kalau request-nya batal
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}
```

`Where("name ILIKE ?", ...)`: tanda `?` diisi GORM dengan aman, jadi tidak ada SQL injection. `ILIKE` adalah `LIKE` yang tidak membedakan huruf besar/kecil di PostgreSQL.

## Langkah 7: repository GORM (2/3)

```go
func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // error GORM diterjemahkan ke error kita
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM mengisi p.ID dari database
}
```

`First(&p, id)` mengembalikan `gorm.ErrRecordNotFound` kalau tidak ada. Error itu kita terjemahkan menjadi `model.ErrNotFound`, supaya handler tetap bisa membalas 404.

## Langkah 7: repository GORM (3/3)

```go
func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // tidak ada baris dengan id itu
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

`RowsAffected == 0` berarti tidak ada baris dengan id itu, jadi kita kembalikan `ErrNotFound`.

## Langkah 7: main.go dan yang tidak berubah

```diff
 
 import (
+	"log"
+	"os"
+
 	"github.com/gin-gonic/gin"
+	"gorm.io/driver/postgres"
+	"gorm.io/gorm"
 
 	"toko/internal/handler"
+	"toko/internal/model"
 	"toko/internal/repository"
 	"toko/internal/service"
@@ ... @@
 
 func main() {
-	// rakit dari bawah ke atas: repository -> service -> handler
-	repo := repository.NewMemory()
+	// alamat database dari env DATABASE_URL; kalau kosong, pakai default lokal
+	dsn := os.Getenv("DATABASE_URL")
+	if dsn == "" {
+		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+	}
+	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
+	if err != nil {
+		log.Fatalf("open database: %v", err)
+	}
+	// buat tabel products dari struct Product (cukup untuk belajar)
+	if err := db.AutoMigrate(&model.Product{}); err != nil {
+		log.Fatalf("migrate: %v", err)
+	}
+
+	repo := repository.NewGorm(db) // satu-satunya rakitan yang berganti
 	svc := service.NewProductService(repo)
 	h := handler.NewProductHandler(svc)
```

Bandingkan seluruh folder langkah 6 dan 7 dengan `diff -rq`:

```text
Files step06/cmd/api/main.go and step07/cmd/api/main.go differ
Files step06/go.mod and step07/go.mod differ
Files step06/go.sum and step07/go.sum differ
Files step06/internal/model/product.go and step07/internal/model/product.go differ
Only in step07/internal/repository: gorm.go
```

`handler` dan `service` **tidak berubah satu baris pun**. Inilah hasil dari interface di langkah 6.

## Langkah 7: jalankan dan coba

```bash
go run ./cmd/api
```

Kalau database kamu tidak di `localhost:5432`, isi env `DATABASE_URL` dengan alamatnya. Tabelnya kosong di awal:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[]` |
| `POST /products` `{"name":"Kopi","price":20000}` | 201 | `{"id":1,"name":"Kopi","price":20000}` |
| `POST /products` `{"name":"Teh","price":15000}` | 201 | `{"id":2,"name":"Teh","price":15000}` |
| `GET /products?q=KO` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |

Matikan server dengan Ctrl+C, jalankan lagi, lalu baca ulang:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

Tabel yang dibuat `AutoMigrate`, dilihat dengan `\d products` di psql:

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

**Sekarang API kita bisa** menyimpan data secara permanen di PostgreSQL.

## Langkah 8: konfigurasi dengan Viper

**Masalah:** alamat database dan port masih ditulis di kode. Untuk mengganti port saja kita harus mengubah kode lalu build ulang. Setiap lingkungan (laptop, staging, production) juga butuh nilai yang berbeda.

Solusinya: semua pengaturan dipindah ke `config.yaml`, dan setiap nilai bisa ditimpa env tanpa mengubah file.

```bash
go get github.com/spf13/viper
```

`config.yaml` di folder utama project:

```yaml
server:
  addr: ":8080"
  mode: debug # debug atau release
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
```

## Langkah 8: package config (1/2)

```go
package config

import (
	"fmt"
	"strings"

	"github.com/spf13/viper"
)

// Config: semua pengaturan aplikasi di satu struct.
// Tag mapstructure = nama key di config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}

type DatabaseConfig struct {
	DSN string `mapstructure:"dsn"`
}
```

Bentuk struct mengikuti bentuk `config.yaml`: `server.addr` menjadi `cfg.Server.Addr`.

## Langkah 8: package config (2/2)

```go
// Load membaca file config, lalu env APP_... menimpa nilai yang sama.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // semua env diawali APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	return &cfg, nil
}
```

`SetEnvKeyReplacer` mengubah titik menjadi garis bawah, jadi key `database.dsn` bisa ditimpa env `APP_DATABASE_DSN`.

## Langkah 8: main.go

```diff
 	"log"
-	"os"
 
@@ ... @@
 
+	"toko/internal/config"
 	"toko/internal/handler"
@@ ... @@
 func main() {
-	// alamat database dari env DATABASE_URL; kalau kosong, pakai default lokal
-	dsn := os.Getenv("DATABASE_URL")
-	if dsn == "" {
-		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+	cfg, err := config.Load("config.yaml")
+	if err != nil {
+		log.Fatalf("config: %v", err)
 	}
-	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
+	gin.SetMode(cfg.Server.Mode)
+
+	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
 	if err != nil {
@@ ... @@
 
-	repo := repository.NewGorm(db) // satu-satunya rakitan yang berganti
+	repo := repository.NewGorm(db)
 	svc := service.NewProductService(repo)
@@ ... @@
 	h.Register(r)
-	r.Run(":8080")
+	r.Run(cfg.Server.Addr)
 }
```

`os.Getenv` dan DSN bawaan di kode hilang. Semua nilai datang dari `cfg`.

## Langkah 8: jalankan dan coba

```bash
go run ./cmd/api                        # memakai nilai di config.yaml
APP_SERVER_ADDR=:9090 go run ./cmd/api  # port ditimpa env, tanpa mengubah file
```

| Percobaan | Hasil |
| --- | --- |
| Jalan biasa, `GET /products` | 200 `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `APP_SERVER_ADDR=:9090`, `GET :9090/products` | 200, dan log Gin: `Listening and serving HTTP on :9090` |
| Dijalankan dari folder tanpa `config.yaml` | berhenti dengan `config: read config: open config.yaml: no such file or directory` |

Error di baris terakhir itu disengaja. Lebih baik server menolak jalan dengan pesan jelas daripada jalan dengan pengaturan yang salah.

**Sekarang API kita bisa** diatur lewat file atau env tanpa mengubah kode.

## Langkah 9: cache Redis

**Masalah:** setiap `GET /products/:id` selalu bertanya ke database. Padahal produk jarang berubah, sementara yang membacanya bisa sangat banyak.

Kita pakai pola **cache-aside**:

1. Cek Redis dengan key `product:<id>`.
2. Kalau ada (**HIT**), langsung kirim, tanpa ke database.
3. Kalau tidak ada (**MISS**), ambil dari database, simpan ke Redis dengan TTL 60 detik, lalu kirim.
4. Saat produk diubah atau dihapus, hapus key-nya supaya tidak ada data basi.

```bash
go get github.com/redis/go-redis/v9
```

Tambahan config:

```diff
 database:
   dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+redis:
+  addr: "localhost:6379"
+cache:
+  ttl: 60s # berapa lama satu produk disimpan di Redis
```

Penjelasan lengkap pola cache ada di [Konsep Caching](#caching--pengantar).

## Langkah 9: config dan service (1/3)

`config.go` mendapat dua struct baru:

```diff
 	"fmt"
 	"strings"
+	"time"
 
 	"github.com/spf13/viper"
@@ ... @@
 	Server   ServerConfig   `mapstructure:"server"`
 	Database DatabaseConfig `mapstructure:"database"`
+	Redis    RedisConfig    `mapstructure:"redis"`
+	Cache    CacheConfig    `mapstructure:"cache"`
 }
 
@@ ... @@
 type DatabaseConfig struct {
 	DSN string `mapstructure:"dsn"`
+}
+
+type RedisConfig struct {
+	Addr string `mapstructure:"addr"`
+}
+
+type CacheConfig struct {
+	TTL time.Duration `mapstructure:"ttl"` // "60s" otomatis menjadi 60 * time.Second
 }
 
```

Service sekarang memegang client Redis:

```go
// ProductService: aturan bisnis produk. Tidak tahu apa-apa soal HTTP atau Gin.
type ProductService struct {
	repo  repository.ProductRepository
	cache *redis.Client
	cfg   config.CacheConfig
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg}
}

func cacheKey(id int64) string {
	return fmt.Sprintf("product:%d", id)
}
```

## Langkah 9: service (2/3)

```go
// Get memakai pola cache-aside: cek Redis dulu, kalau tidak ada baru ke database.
// hit bernilai true kalau data datang dari Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
		log.Printf("cache get %s: %v", key, err) // Redis bermasalah: tetap layani dari database
	}

	p, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, false, err
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.cfg.TTL).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return p, false, nil
}
```

- `redis.Nil` bukan error sungguhan, artinya "key belum ada".
- Kalau Redis mati atau lambat, kita hanya mencatat log lalu tetap mengambil dari database. **Cache tidak boleh membuat API ikut mati.**
- `Get` sekarang mengembalikan `hit` juga, supaya handler bisa memberi tahu client.

## Langkah 9: service (3/3)

```go
// forget menghapus cache supaya GET berikutnya membaca data terbaru
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		log.Printf("cache del %d: %v", id, err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.forget(ctx, id)
	return nil
}
```

Setelah update atau delete berhasil di database, key cache dihapus. GET berikutnya akan MISS lalu membaca data terbaru.

## Langkah 9: handler dan main.go

Handler `get` menambahkan header `X-Cache`:

```diff
 		return
 	}
-	p, err := h.svc.Get(c.Request.Context(), id)
+	p, hit, err := h.svc.Get(c.Request.Context(), id)
 	if err != nil {
 		failErr(c, err)
 		return
 	}
+	status := "MISS"
+	if hit {
+		status = "HIT"
+	}
+	c.Header("X-Cache", status) // memudahkan melihat data datang dari mana
 	c.JSON(http.StatusOK, p)
 }
```

Di `main.go`, client Redis dibuat lalu diteruskan ke service:

```diff
 
 import (
+	"context"
 	"log"
 
 	"github.com/gin-gonic/gin"
+	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
 	"gorm.io/gorm"
@@ ... @@
 	}
 
+	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
+	if err := rdb.Ping(context.Background()).Err(); err != nil {
+		log.Fatalf("redis: %v", err)
+	}
+
 	repo := repository.NewGorm(db)
-	svc := service.NewProductService(repo)
+	svc := service.NewProductService(repo, rdb, cfg.Cache)
 	h := handler.NewProductHandler(svc)
 
```

## Langkah 9: jalankan dan coba

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| `PUT /products/1` `{"name":"Kopi Susu","price":25000}` | 200 | | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi Susu","price":25000}` |

Isi Redis setelah GET pertama, dilihat dengan `redis-cli`:

| Perintah | Hasil |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000}` |
| `TTL product:1` | `60` |
| `EXISTS product:1` (setelah PUT) | `0` |

Lalu Redis kami matikan. `GET /products/2` tetap membalas **200** dengan `X-Cache: MISS`, dan log mencatat:

```text
cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

**Sekarang API kita bisa** melayani GET produk dari Redis, dan tetap jalan walaupun Redis mati.

## Langkah 10: rate limit

**Masalah:** satu client (atau bot) bisa mengirim ribuan request per detik dan membuat API lambat untuk semua orang.

Kita batasi jumlah request **per IP per menit** dengan `redis_rate`. Hitungannya disimpan di Redis, jadi tetap benar walaupun nanti ada beberapa server.

```bash
go get github.com/go-redis/redis_rate/v10
```

```go
// RateLimit membatasi jumlah request per IP. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun server dijalankan lebih dari satu.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key = IP client; redis_rate sendiri menambah awalan "rate:" di Redis
		res, err := limiter.Allow(c.Request.Context(), c.ClientIP(), limit)
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis bermasalah: request tetap dilayani
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik client harus menunggu
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests",
			}})
			return
		}
		c.Next()
	}
}
```

Middleware adalah fungsi yang berjalan **sebelum** handler. `c.Next()` meneruskan ke handler, sedangkan `c.AbortWithStatusJSON` menghentikan request di sini. Lihat juga [Golang Gin: Middleware](#gin--middleware).

## Langkah 10: memasang middleware

`config.yaml` mendapat `rate.per_minute: 60`, dan `config.go` mendapat `RateConfig`. Di `main.go`:

```diff
 
 	"github.com/gin-gonic/gin"
+	"github.com/go-redis/redis_rate/v10"
 	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
@@ ... @@
 	"toko/internal/config"
 	"toko/internal/handler"
+	"toko/internal/middleware"
 	"toko/internal/model"
 	"toko/internal/repository"
@@ ... @@
 
 	r := gin.Default()
+	r.SetTrustedProxies(nil) // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
+	r.Use(middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate))
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

`SetTrustedProxies(nil)` penting. Secara bawaan Gin percaya header `X-Forwarded-For` dari siapa pun, jadi client bisa memalsukan IP-nya dan lolos dari limit.

## Langkah 10: jalankan dan coba

Agar cepat terlihat, limit diturunkan menjadi 3 per menit lewat env:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

| Request ke- | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- |
| 1 | 200 | 2 | |
| 2 | 200 | 1 | |
| 3 | 200 | 0 | |
| 4 | 429 | 0 | 20 |

Response ke-4: `{"error":{"code":"rate_limited","message":"too many requests"}}`.

Request kelima dengan header palsu `X-Forwarded-For: 1.2.3.4` tetap mendapat **429**, karena IP-nya tidak bisa dipalsukan. Arti header `Retry-After` dibahas di [Golang Gin: Header](#gin--header), dan cara kerja limit di [Konsep Rate Limit](#rate-limit--pengantar).

**Sekarang API kita bisa** menolak client yang terlalu banyak mengirim request, dengan aturan yang sama di semua server.

## Langkah 11: Google Wire

**Masalah:** `main.go` sekarang berisi semua rakitan: config, database, Redis, limiter, repository, service, handler, dan router. Setiap ada komponen baru, kita harus menulis urutannya sendiri dan menutup koneksinya sendiri.

**Wire** membaca daftar "bahan" (fungsi pembuat, disebut **provider**), lalu menulis kode rakitannya untuk kita. Hasilnya kode Go biasa, tanpa refleksi saat program berjalan.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

Langkah pertama: setiap komponen punya fungsi pembuat sendiri. Pembuat database dan Redis pindah ke `internal/platform/platform.go`:

```go
// NewDB membuka PostgreSQL. Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	// buat tabel products dari struct Product (cukup untuk belajar)
	if err := db.AutoMigrate(&model.Product{}); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}
```

Fungsi yang mengembalikan `func()` kedua disebut **cleanup**. Wire memanggil semua cleanup dengan urutan terbalik saat aplikasi berhenti.

## Langkah 11: router

Penyusunan Gin pindah ke `internal/server/router.go`:

```go
package server

import (
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/middleware"
)

// NewRouter menyusun Gin: mode, middleware, lalu semua route
func NewRouter(srv config.ServerConfig, rate config.RateConfig, limiter *redis_rate.Limiter, h *handler.ProductHandler) *gin.Engine {
	gin.SetMode(srv.Mode)
	r := gin.Default()
	r.SetTrustedProxies(nil) // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	r.Use(middleware.RateLimit(limiter, rate))
	h.Register(r)
	return r
}
```

Isinya sama dengan bagian akhir `main.go` langkah 10. Bedanya, sekarang semua yang dibutuhkan datang lewat parameter.

## Langkah 11: wire.go

Lalu `internal/di/wire.go`, daftar bahannya:

```go
//go:build wireinject

package di

import (
	"github.com/gin-gonic/gin"
	"github.com/google/wire"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
)

// InitializeRouter hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Rate"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		repository.NewGorm,
		service.NewProductService,
		handler.NewProductHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
```

Baris `//go:build wireinject` membuat file ini **tidak ikut** build biasa. File ini hanya dibaca oleh perintah `wire`.

## Langkah 11: hasil wire

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

```go
// InitializeRouter hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	serverConfig := cfg.Server
	rateConfig := cfg.Rate
	redisConfig := cfg.Redis
	client, cleanup, err := platform.NewRedis(redisConfig)
	if err != nil {
		return nil, nil, err
	}
	limiter := platform.NewLimiter(client)
	databaseConfig := cfg.Database
	db, cleanup2, err := platform.NewDB(databaseConfig)
	if err != nil {
		cleanup()
		return nil, nil, err
	}
	productRepository := repository.NewGorm(db)
	cacheConfig := cfg.Cache
	productService := service.NewProductService(productRepository, client, cacheConfig)
	productHandler := handler.NewProductHandler(productService)
	engine := server.NewRouter(serverConfig, rateConfig, limiter, productHandler)
	return engine, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

Wire menyusun urutannya sendiri dari tipe parameter dan hasil setiap provider. Kalau ada bahan yang kurang, `wire` gagal sebelum program dijalankan. Misalnya, kalau `platform.NewRedis` lupa didaftarkan:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:44:6)
```

## Langkah 11: main.go yang baru

```go
package main

import (
	"log"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	r, cleanup, err := di.InitializeRouter(cfg) // dibuat oleh Wire
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // tutup Redis lalu database

	r.Run(cfg.Server.Addr)
}
```

Dari 51 baris menjadi 22 baris. Perilaku API tidak berubah:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Setiap kali menambah provider baru, cukup daftarkan di `wire.go` lalu jalankan `wire ./internal/di` lagi. Penjelasan lengkap ada di [Golang Wire](#wire--pengantar).

**Sekarang API kita bisa** bertambah komponen tanpa membuat `main.go` semakin panjang.

## Langkah 12: server yang aman di production

**Masalah:** `r.Run()` memakai `http.Server` tanpa batas waktu. Client yang sengaja mengirim header sangat lambat bisa menahan koneksi selamanya. Selain itu, saat server dimatikan (deploy baru, Ctrl+C), request yang sedang berjalan langsung terputus.

Pertama, `http.Server` dengan batas waktu di `internal/server/http.go`:

```go
// NewHTTPServer: http.Server dengan batas waktu, supaya client yang lambat
// atau nakal tidak bisa menahan koneksi selamanya.
func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              srv.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // batas membaca header request
		ReadTimeout:       10 * time.Second, // batas membaca seluruh request
		WriteTimeout:      15 * time.Second, // batas menulis response
		IdleTimeout:       60 * time.Second, // koneksi keep-alive yang menganggur
	}
}
```

Provider ini ditambahkan ke `wire.go`, dan `InitializeRouter` diganti `InitializeServer` yang mengembalikan `*http.Server`:

```diff
 
 import (
-	"github.com/gin-gonic/gin"
+	"net/http"
+
 	"github.com/google/wire"
 
@@ ... @@
 )
 
-// InitializeRouter hanya daftar bahan. Perintah `wire` membaca file ini
+// InitializeServer hanya daftar bahan. Perintah `wire` membaca file ini
 // lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
-func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
+func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
 	wire.Build(
 		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
@@ ... @@
 		handler.NewProductHandler,
 		server.NewRouter,
+		server.NewHTTPServer,
 	)
 	return nil, nil, nil
```

## Langkah 12: graceful shutdown

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	srv, cleanup, err := di.InitializeServer(cfg) // dibuat oleh Wire
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // tutup Redis lalu database

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		log.Printf("listening on %s", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	log.Println("shutting down...")

	// berhenti menerima request baru, tunggu yang sedang berjalan (maks. 10 detik)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		log.Printf("shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

Urutannya:

1. Server berjalan di goroutine, sehingga `main` bisa menunggu sinyal.
2. Ctrl+C atau `kill` (SIGTERM) membatalkan `ctx`.
3. `srv.Shutdown` menutup port untuk request baru, lalu menunggu request yang sedang berjalan selesai (maksimal 10 detik).
4. `defer cleanup()` menutup Redis dan database.

## Langkah 12: jalankan dan coba

Kami kirim satu POST yang sengaja diunggah lambat (body 3 KB dengan `curl --limit-rate 1000`), lalu mengirim SIGTERM 1 detik kemudian:

| Waktu | Kejadian |
| --- | --- |
| 09:18:13 | POST mulai diunggah |
| 09:18:14 | SIGTERM dikirim, log: `shutting down...` |
| 09:18:14 | request baru ditolak (curl tidak bisa tersambung) |
| 09:18:16 | POST yang sedang berjalan tetap selesai: **201** `{"id":3,"name":"Roti","price":12000}` |
| 09:18:17 | log: `server stopped`, program keluar |

Request yang sedang diproses saat server dimatikan tetap selesai dengan benar. Tanpa graceful shutdown, POST itu akan terputus di tengah jalan. Penjelasan lengkap ada di [Golang Gin: Server](#gin--server).

**Sekarang API kita bisa** dimatikan dan di-deploy ulang tanpa memutus request yang sedang berjalan.

## Penutup: struktur akhir

```text
toko/
├── config.yaml
├── cmd/api/main.go             baca config, minta Wire merakit, jalankan, shutdown
└── internal/
    ├── config/config.go        Viper: config.yaml + env APP_...
    ├── model/product.go        Product, ProductInput, ListQuery, ErrNotFound
    ├── repository/
    │   ├── product.go          interface ProductRepository
    │   ├── gorm.go             PostgreSQL lewat GORM
    │   └── memory.go           versi memori (berguna untuk test)
    ├── service/product.go      aturan bisnis + cache Redis
    ├── handler/                route, handler, bentuk error
    ├── middleware/ratelimit.go redis_rate per IP
    ├── platform/platform.go    membuka database dan Redis
    ├── server/                 router Gin dan http.Server
    └── di/                     wire.go + wire_gen.go
```

## Penutup: dari langkah 1 ke langkah 12

| Hal | Langkah 1 | Langkah 12 |
| --- | --- | --- |
| Routing dan JSON | `net/http`, encode sendiri | Gin, `c.JSON` |
| Data | tidak ada | PostgreSQL lewat GORM, aman dari race |
| Input salah | tidak dicek | validasi `binding` + error per field |
| Struktur | satu file | handler / service / repository |
| Pengaturan | ditulis di kode | `config.yaml` + env |
| Kecepatan baca | | cache Redis, tetap jalan kalau Redis mati |
| Perlindungan | | rate limit per IP, timeout server |
| Rakitan | | Wire |
| Mematikan server | request terputus | graceful shutdown |

## Penutup: langkah berikutnya

Yang belum dibahas di slide ini, dan di mana mempelajarinya:

- **Login dan JWT** untuk melindungi endpoint tulis: [Konsep JWT](#jwt--pengantar).
- **Testing** handler dengan `httptest`: [Golang Gin: Testing](#gin--testing). Repository memori dari langkah 6 cocok dipakai di test.
- **Migration** sungguhan sebagai pengganti `AutoMigrate`, serta query GORM yang lebih lengkap: [Golang GORM](#gorm--ringkasan).
- Pengaturan lain dengan Viper: [Golang Viper](#viper--pengantar).

Ingin melihat versi yang lebih lengkap, dengan user, JWT, dan bcrypt? Buka [Contoh Project: Project API Toko (Gin)](#gin-project--readme-md). Strukturnya sama dengan hasil akhir slide ini.
