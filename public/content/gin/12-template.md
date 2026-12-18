Bab ini berisi **template lengkap** REST API Gin yang memakai hampir semua yang dibahas di koleksi ini. Isinya satu project kecil "toko" dengan resource **products** yang bisa langsung dijalankan dan dites:

- router dengan grup `/api/v1`, endpoint health, dan handler untuk `404` serta `405` yang membalas JSON;
- middleware buatan sendiri: **request ID**, **logger** (`log/slog`), **recovery** dengan response JSON, dan **CORS** dengan preflight;
- **error handling terpusat**: handler hanya memanggil `c.Error(err)`, satu middleware yang memetakan error menjadi status code dan JSON;
- binding + validasi (`ShouldBindJSON`, `ShouldBindQuery`) dan **pagination** lewat query string;
- data disimpan di memori di balik **interface** `ProductStore`, jadi mudah diganti database dan mudah dites;
- `http.Server` dengan timeout dan **graceful shutdown**;
- tes tabel dengan `httptest`, plus contoh `curl` dari binary yang benar-benar dijalankan.

Semua kode sudah dijalankan dengan Go 1.26 dan Gin v1.12.0. Status code, header, dan JSON yang ditampilkan adalah hasil asli dari `curl` ke binary yang sedang jalan dan dari `go test`. Penjelasan tiap bagian ada di bab masing-masing, dan tautannya ada di setiap bagian di bawah.

## Struktur folder

**Kegunaan:** titik awal project API baru, atau contoh pembagian file untuk project yang masih menaruh semuanya di `main.go`.

```text
toko-api/
├── product.go        ← model + struct input/query
├── store.go          ← interface ProductStore + versi memori
├── errors.go         ← AppError, pemetaan error, ErrorHandler
├── middleware.go     ← RequestID, Logger, Recovery, CORS
├── handler.go        ← handler products
├── router.go         ← NewRouter(deps)
├── main.go           ← konfigurasi, server, graceful shutdown
├── router_test.go    ← tes tabel
└── go.mod
```

Semua file ada di package `main` supaya contoh ini pendek. Cara memisahkannya ke package `handler`, `service`, dan `repository` dibahas di bab [Struktur Proyek](#gin--struktur-proyek).

## Setup

**Kegunaan:** memasang Gin dengan versi yang sama seperti di bab ini.

```bash
go mod init toko-api
go get github.com/gin-gonic/gin@v1.12.0
go mod tidy
```

Gin sudah membawa validator v10. `errors.go` meng-import-nya langsung (untuk `validator.ValidationErrors`), jadi `go mod tidy` menjadikannya dependency langsung.

## `product.go`

**Kegunaan:** satu tempat untuk bentuk data. Struct `Product` adalah yang dikirim ke client, `ProductInput` adalah yang diterima dari client, dan `ListQuery` adalah parameter `?page=&per_page=&q=`.

```go
package main

import "time"

type Product struct {
	ID        int       `json:"id"`
	Name      string    `json:"name"`
	Price     int       `json:"price"`
	Stock     int       `json:"stock"`
	CreatedAt time.Time `json:"created_at"`
}

type ProductInput struct {
	Name  string `json:"name" binding:"required,min=3,max=50"`
	Price int    `json:"price" binding:"required,gt=0"`
	Stock int    `json:"stock" binding:"gte=0"`
}

type ListQuery struct {
	Page    int    `form:"page" binding:"omitempty,gte=1"`
	PerPage int    `form:"per_page" binding:"omitempty,gte=1,lte=100"`
	Q       string `form:"q"`
}

type Page struct {
	Page    int `json:"page"`
	PerPage int `json:"per_page"`
	Total   int `json:"total"`
}
```

Tag `binding` dipakai `ShouldBindJSON` dan `ShouldBindQuery`; tag `form` dipakai untuk query string. Aturan lengkapnya ada di [Golang Gin Validation](#gin-validation--tag-bawaan). Catatan: `required` pada `Price` berarti angka `0` ditolak (nilai nol dianggap kosong), jadi `gt=0` hanya menolak angka negatif.

## `store.go`

**Kegunaan:** handler tidak tahu data disimpan di mana. Mengganti `memStore` dengan PostgreSQL cukup menulis struct baru yang memenuhi `ProductStore`, dan tes bisa memakai versi memori tanpa database.

```go
package main

import (
	"sort"
	"strings"
	"sync"
	"time"
)

type ProductStore interface {
	List(q string, offset, limit int) ([]Product, int)
	Get(id int) (Product, error)
	Create(in ProductInput) (Product, error)
	Update(id int, in ProductInput) (Product, error)
	Delete(id int) error
}

type memStore struct {
	mu     sync.RWMutex
	nextID int
	items  map[int]Product
}

func NewMemStore() *memStore {
	return &memStore{nextID: 1, items: map[int]Product{}}
}

func (s *memStore) List(q string, offset, limit int) ([]Product, int) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	all := make([]Product, 0, len(s.items))
	for _, p := range s.items {
		if q == "" || strings.Contains(
			strings.ToLower(p.Name), strings.ToLower(q)) {
			all = append(all, p)
		}
	}
	sort.Slice(all, func(i, j int) bool { return all[i].ID < all[j].ID })
	total := len(all)
	if offset > total {
		offset = total
	}
	end := min(offset+limit, total)
	return all[offset:end], total
}

func (s *memStore) Get(id int) (Product, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	p, ok := s.items[id]
	if !ok {
		return Product{}, ErrNotFound
	}
	return p, nil
}

func (s *memStore) nameTaken(name string, except int) bool {
	for _, p := range s.items {
		if p.ID != except && strings.EqualFold(p.Name, name) {
			return true
		}
	}
	return false
}

func (s *memStore) Create(in ProductInput) (Product, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.nameTaken(in.Name, 0) {
		return Product{}, ErrDuplicate
	}
	p := Product{ID: s.nextID, Name: in.Name, Price: in.Price,
		Stock: in.Stock, CreatedAt: time.Now().UTC()}
	s.items[p.ID] = p
	s.nextID++
	return p, nil
}

func (s *memStore) Update(id int, in ProductInput) (Product, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	p, ok := s.items[id]
	if !ok {
		return Product{}, ErrNotFound
	}
	if s.nameTaken(in.Name, id) {
		return Product{}, ErrDuplicate
	}
	p.Name, p.Price, p.Stock = in.Name, in.Price, in.Stock
	s.items[id] = p
	return p, nil
}

func (s *memStore) Delete(id int) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, ok := s.items[id]; !ok {
		return ErrNotFound
	}
	delete(s.items, id)
	return nil
}
```

`sync.RWMutex` wajib karena setiap request berjalan di goroutine sendiri. `ErrNotFound` dan `ErrDuplicate` didefinisikan di `errors.go`; store hanya mengembalikannya, tidak tahu apa-apa soal HTTP. Lihat [Struktur Proyek](#gin--struktur-proyek).

## `errors.go`

**Kegunaan:** semua handler cukup menulis `c.Error(err)` lalu `return`. Status code dan bentuk JSON error ditentukan di satu tempat, jadi seluruh API selalu membalas dengan format yang sama dan error internal tidak bocor ke client.

```go
package main

import (
	"errors"
	"log/slog"
	"net/http"
	"reflect"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
)

var (
	ErrNotFound  = errors.New("not found")
	ErrDuplicate = errors.New("duplicate")
)

// AppError dibaca middleware ErrorHandler.
type AppError struct {
	Status  int
	Code    string
	Message string
	Fields  map[string]string
}

func (e *AppError) Error() string { return e.Code + ": " + e.Message }

func jsonName(f reflect.StructField) string {
	for _, k := range []string{"json", "form"} {
		n := strings.SplitN(f.Tag.Get(k), ",", 2)[0]
		if n != "" && n != "-" {
			return n
		}
	}
	return ""
}

func SetupValidator() {
	v := binding.Validator.Engine().(*validator.Validate)
	v.RegisterTagNameFunc(jsonName)
}

// bindErr mengubah error ShouldBind... menjadi *AppError.
func bindErr(err error) *AppError {
	var ve validator.ValidationErrors
	if errors.As(err, &ve) {
		fields := map[string]string{}
		for _, fe := range ve {
			fields[fe.Field()] = "gagal di '" + fe.Tag() + "'"
		}
		return &AppError{Status: http.StatusUnprocessableEntity,
			Code: "validation_failed", Message: "data tidak valid",
			Fields: fields}
	}
	return &AppError{Status: http.StatusBadRequest,
		Code: "bad_request", Message: "request tidak bisa dibaca"}
}

func toAppError(err error) *AppError {
	var ae *AppError
	switch {
	case errors.As(err, &ae):
		return ae
	case errors.Is(err, ErrNotFound):
		return &AppError{Status: 404, Code: "not_found",
			Message: "data tidak ditemukan"}
	case errors.Is(err, ErrDuplicate):
		return &AppError{Status: 409, Code: "duplicate",
			Message: "nama produk sudah dipakai"}
	}
	return nil
}

// ErrorHandler membalas error yang dicatat dengan c.Error.
func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
		err := c.Errors.Last().Err
		ae := toAppError(err)
		if ae == nil {
			log.Error("internal error", "err", err,
				"request_id", c.GetString(RequestIDKey))
			ae = &AppError{Status: 500, Code: "internal",
				Message: "terjadi kesalahan di server"}
		}
		body := gin.H{"code": ae.Code, "message": ae.Message,
			"request_id": c.GetString(RequestIDKey)}
		if ae.Fields != nil {
			body["fields"] = ae.Fields
		}
		c.AbortWithStatusJSON(ae.Status, gin.H{"error": body})
	}
}
```

- `AppError` adalah error yang sudah tahu status code dan kodenya (dipakai untuk input salah);
- `toAppError` memetakan `ErrNotFound` menjadi 404 dan `ErrDuplicate` menjadi 409 dengan `errors.Is`, dan membuka `*AppError` dengan `errors.As`;
- error yang tidak dikenal menjadi `500` dengan pesan umum; isi aslinya hanya masuk log, bersama request ID;
- `SetupValidator` membuat nama field di error mengikuti `json`/`form`, dipanggil sekali di `main` dan di `TestMain`.

Bahasan lengkap ada di bab [Error Handling](#gin--error-handling); untuk error validasi yang lebih rinci lihat [Golang Gin Validation: Error Handling](#gin-validation--error-handling).

## `middleware.go`

**Kegunaan:** hal yang berlaku untuk semua request ditulis sekali: memberi ID agar log dan response bisa dicocokkan, mencatat setiap request, mengubah panic menjadi 500 JSON, dan mengizinkan frontend di domain lain memanggil API.

```go
package main

import (
	"crypto/rand"
	"encoding/hex"
	"io"
	"log/slog"
	"net/http"
	"runtime/debug"
	"time"

	"github.com/gin-gonic/gin"
)

const RequestIDKey = "request_id"

func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 {
			b := make([]byte, 8)
			_, _ = rand.Read(b)
			id = hex.EncodeToString(b)
		}
		c.Set(RequestIDKey, id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}

func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()
		log.Info("request",
			"method", c.Request.Method,
			"path", c.FullPath(),
			"status", c.Writer.Status(),
			"ms", time.Since(start).Milliseconds(),
			"request_id", c.GetString(RequestIDKey))
	}
}

func Recovery(log *slog.Logger) gin.HandlerFunc {
	return gin.CustomRecoveryWithWriter(io.Discard, func(c *gin.Context, v any) {
		log.Error("panic", "value", v,
			"stack", string(debug.Stack()),
			"request_id", c.GetString(RequestIDKey))
		c.AbortWithStatusJSON(http.StatusInternalServerError, gin.H{
			"error": gin.H{"code": "internal",
				"message":    "terjadi kesalahan di server",
				"request_id": c.GetString(RequestIDKey)}})
	})
}

func CORS(origin string) gin.HandlerFunc {
	return func(c *gin.Context) {
		h := c.Writer.Header()
		h.Set("Access-Control-Allow-Origin", origin)
		h.Set("Vary", "Origin")
		if c.Request.Method == http.MethodOptions {
			h.Set("Access-Control-Allow-Methods",
				"GET,POST,PUT,DELETE,OPTIONS")
			h.Set("Access-Control-Allow-Headers",
				"Content-Type,X-Request-ID")
			h.Set("Access-Control-Max-Age", "600")
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	}
}
```

- `RequestID` memakai header `X-Request-ID` dari client kalau ada (maksimal 64 karakter), kalau tidak membuat sendiri, lalu menyimpannya di context dan di header response;
- `Logger` menulis satu baris JSON per request setelah handler selesai (`c.Next()`), memakai `c.FullPath()` supaya `/products/:id` tidak menjadi ribuan label berbeda;
- `Recovery` memakai `gin.CustomRecoveryWithWriter` supaya response-nya JSON, dan stack trace masuk ke log sendiri, bukan ke response;
- `CORS` menjawab preflight `OPTIONS` dengan `204` dan menghentikan rantai dengan `AbortWithStatus`.

Detail di bab [Middleware](#gin--middleware). Untuk autentikasi dan pembatasan request, pasang middleware dari bab [JWT](#jwt--middleware) dan [Rate Limit](#rate-limit--middleware) pada grup `v1`.

## `handler.go`

**Kegunaan:** handler hanya menerjemahkan HTTP menjadi pemanggilan store dan sebaliknya: baca input, panggil store, tulis response. Setiap kegagalan cukup `c.Error(...)` dan `return`.

```go
package main

import (
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
)

type ProductHandler struct {
	store ProductStore
}

func (h *ProductHandler) List(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		_ = c.Error(bindErr(err))
		return
	}
	if q.Page == 0 {
		q.Page = 1
	}
	if q.PerPage == 0 {
		q.PerPage = 10
	}
	items, total := h.store.List(q.Q, (q.Page-1)*q.PerPage, q.PerPage)
	c.JSON(http.StatusOK, gin.H{
		"data": items,
		"meta": Page{Page: q.Page, PerPage: q.PerPage, Total: total},
	})
}

func (h *ProductHandler) Get(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.store.Get(id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": p})
}

func (h *ProductHandler) Create(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(bindErr(err))
		return
	}
	p, err := h.store.Create(in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.Header("Location", "/api/v1/products/"+strconv.Itoa(p.ID))
	c.JSON(http.StatusCreated, gin.H{"data": p})
}

func (h *ProductHandler) Update(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(bindErr(err))
		return
	}
	p, err := h.store.Update(id, in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": p})
}

func (h *ProductHandler) Delete(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := h.store.Delete(id); err != nil {
		_ = c.Error(err)
		return
	}
	c.Status(http.StatusNoContent)
}

// paramID membaca :id. Kalau salah, error dicatat dan ok = false.
func paramID(c *gin.Context) (int, bool) {
	id, err := strconv.Atoi(c.Param("id"))
	if err != nil || id < 1 {
		_ = c.Error(&AppError{Status: http.StatusBadRequest,
			Code: "bad_id", Message: "id harus angka positif"})
		return 0, false
	}
	return id, true
}
```

- `ProductHandler` menyimpan dependency (`store`) sebagai field, jadi tidak ada variabel global;
- `List` memberi nilai default `page=1` dan `per_page=10` karena binding membiarkan field kosong bernilai `0`, lalu menghitung `offset` dan membalas `data` + `meta`;
- `Create` membalas `201` dengan header `Location`;
- `Delete` membalas `204` tanpa body memakai `c.Status`;
- `paramID` menolak `abc`, `0`, dan angka negatif dengan 400.

Bahasan membaca request ada di [Membaca Request](#gin--request) dan response di [Response](#gin--response).

## `router.go`

**Kegunaan:** semua route dan urutan middleware ada di satu fungsi `NewRouter(deps)` yang tidak menjalankan server. Fungsi yang sama dipakai oleh `main` dan oleh tes.

```go
package main

import (
	"log/slog"
	"net/http"

	"github.com/gin-gonic/gin"
)

type Deps struct {
	Store  ProductStore
	Log    *slog.Logger
	Origin string
}

func NewRouter(d Deps) *gin.Engine {
	r := gin.New()
	r.HandleMethodNotAllowed = true
	r.Use(RequestID(), Logger(d.Log), Recovery(d.Log),
		CORS(d.Origin), ErrorHandler(d.Log))

	r.GET("/healthz", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"status": "ok"})
	})

	h := &ProductHandler{store: d.Store}
	v1 := r.Group("/api/v1")
	{
		p := v1.Group("/products")
		p.GET("", h.List)
		p.POST("", h.Create)
		p.GET("/:id", h.Get)
		p.PUT("/:id", h.Update)
		p.DELETE("/:id", h.Delete)
	}

	r.NoRoute(func(c *gin.Context) {
		_ = c.Error(&AppError{Status: http.StatusNotFound,
			Code: "route_not_found", Message: "route tidak ada"})
	})
	r.NoMethod(func(c *gin.Context) {
		_ = c.Error(&AppError{Status: http.StatusMethodNotAllowed,
			Code: "method_not_allowed", Message: "method tidak diizinkan"})
	})
	return r
}
```

- `gin.New()` dipakai, bukan `gin.Default()`, supaya logger dan recovery yang dipasang adalah milik kita;
- `HandleMethodNotAllowed = true` membuat method yang salah mendapat `405` (bukan `404`), dan Gin mengisi header `Allow` sendiri;
- middleware global (`r.Use`) juga berjalan untuk `NoRoute` dan `NoMethod`, jadi 404 dan 405 ikut mendapat request ID, log, dan format error yang sama. Ini juga yang membuat preflight `OPTIONS` ke route yang tidak punya handler `OPTIONS` dijawab oleh `CORS`;
- `v1.Group("/products")` dengan path `""` membuat route `/api/v1/products` tanpa slash di akhir.

Lihat [Routing](#gin--routing).

## `main.go`

**Kegunaan:** menyalakan server dengan batas waktu yang masuk akal dan mematikannya dengan rapi saat menerima `Ctrl+C` atau `SIGTERM` (misalnya saat deploy), supaya request yang sedang berjalan sempat selesai.

```go
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func getenv(k, def string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return def
}

func main() {
	log := slog.New(slog.NewJSONHandler(os.Stdout, nil))
	SetupValidator()

	router := NewRouter(Deps{
		Store:  NewMemStore(),
		Log:    log,
		Origin: getenv("CORS_ORIGIN", "http://localhost:3000"),
	})

	srv := &http.Server{
		Addr:              getenv("ADDR", ":8080"),
		Handler:           router,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      15 * time.Second,
		IdleTimeout:       60 * time.Second,
	}

	ctx, stop := signal.NotifyContext(context.Background(),
		os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		log.Info("listening", "addr", srv.Addr)
		if err := srv.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
			log.Error("server", "err", err)
			stop()
		}
	}()

	<-ctx.Done()
	log.Info("shutting down")
	shutCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutCtx); err != nil {
		log.Error("shutdown", "err", err)
	}
	log.Info("bye")
}
```

- `getenv` membaca konfigurasi dari environment dengan nilai default;
- `http.Server` dengan `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, dan `IdleTimeout` melindungi dari client yang lambat;
- `signal.NotifyContext` membatalkan `ctx` saat sinyal datang, dan `srv.Shutdown` berhenti menerima koneksi baru lalu menunggu request yang berjalan, paling lama 10 detik;
- `http.ErrServerClosed` bukan error: itu hasil normal dari `Shutdown`.

Mode `release` diatur dengan environment `GIN_MODE=release`. Detail di bab [Server](#gin--server).

## `router_test.go`

**Kegunaan:** memastikan setiap alur (sukses dan gagal) tetap benar setiap kali kode diubah, tanpa menjalankan server.

```go
package main

import (
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"github.com/gin-gonic/gin"
)

func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	SetupValidator()
	m.Run()
}

func newTestRouter() *gin.Engine {
	return NewRouter(Deps{
		Store:  NewMemStore(),
		Log:    slog.New(slog.NewTextHandler(io.Discard, nil)),
		Origin: "http://localhost:3000",
	})
}

func do(r http.Handler, method, path, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	if body != "" {
		req.Header.Set("Content-Type", "application/json")
	}
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)
	return w
}

func TestProducts(t *testing.T) {
	r := newTestRouter()
	do(r, "POST", "/api/v1/products", `{"name":"Kopi","price":15000,"stock":3}`)

	tests := []struct {
		name   string
		method string
		path   string
		body   string
		status int
		code   string // error.code, kosong kalau sukses
	}{
		{"buat produk", "POST", "/api/v1/products",
			`{"name":"Teh","price":9000,"stock":10}`, 201, ""},
		{"nama kembar", "POST", "/api/v1/products",
			`{"name":"kopi","price":1000}`, 409, "duplicate"},
		{"validasi gagal", "POST", "/api/v1/products",
			`{"name":"ab","price":0}`, 422, "validation_failed"},
		{"JSON rusak", "POST", "/api/v1/products", `{`, 400, "bad_request"},
		{"ambil produk", "GET", "/api/v1/products/1", "", 200, ""},
		{"id bukan angka", "GET", "/api/v1/products/abc", "", 400, "bad_id"},
		{"id tidak ada", "GET", "/api/v1/products/99", "", 404, "not_found"},
		{"ubah produk", "PUT", "/api/v1/products/1",
			`{"name":"Kopi Gayo","price":18000,"stock":5}`, 200, ""},
		{"query salah", "GET", "/api/v1/products?per_page=500", "", 422,
			"validation_failed"},
		{"hapus produk", "DELETE", "/api/v1/products/2", "", 204, ""},
		{"hapus lagi", "DELETE", "/api/v1/products/2", "", 404, "not_found"},
		{"route tidak ada", "GET", "/nope", "", 404, "route_not_found"},
		{"method salah", "PATCH", "/api/v1/products/1", "", 405,
			"method_not_allowed"},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			w := do(r, tc.method, tc.path, tc.body)
			if w.Code != tc.status {
				t.Fatalf("status %d, mau %d: %s", w.Code, tc.status, w.Body)
			}
			if tc.code == "" {
				return
			}
			var res struct {
				Error struct{ Code string } `json:"error"`
			}
			if err := json.Unmarshal(w.Body.Bytes(), &res); err != nil {
				t.Fatal(err)
			}
			if res.Error.Code != tc.code {
				t.Errorf("code %q, mau %q", res.Error.Code, tc.code)
			}
		})
	}
}

func TestPagination(t *testing.T) {
	r := newTestRouter()
	for _, n := range []string{"Apel", "Anggur", "Jeruk", "Mangga", "Pisang"} {
		do(r, "POST", "/api/v1/products", `{"name":"`+n+`","price":1000}`)
	}
	w := do(r, "GET", "/api/v1/products?page=2&per_page=2", "")
	var res struct {
		Data []Product
		Meta Page
	}
	if err := json.Unmarshal(w.Body.Bytes(), &res); err != nil {
		t.Fatal(err)
	}
	if len(res.Data) != 2 || res.Data[0].Name != "Jeruk" ||
		res.Meta.Total != 5 {
		t.Errorf("hasil tak terduga: %+v", res)
	}
}

func TestRequestIDAndCORS(t *testing.T) {
	r := newTestRouter()
	req := httptest.NewRequest("OPTIONS", "/api/v1/products", nil)
	req.Header.Set("X-Request-ID", "abc-123")
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)
	if w.Code != 204 || w.Header().Get("X-Request-ID") != "abc-123" ||
		w.Header().Get("Access-Control-Allow-Methods") == "" {
		t.Errorf("preflight salah: %d %v", w.Code, w.Header())
	}
}

func TestPanicRecovered(t *testing.T) {
	r := newTestRouter()
	r.GET("/boom", func(c *gin.Context) { panic("oops") })
	w := do(r, "GET", "/boom", "")
	if w.Code != 500 || strings.Contains(w.Body.String(), "oops") {
		t.Errorf("panic: %d %s", w.Code, w.Body)
	}
}
```

- `TestMain` mengatur `gin.TestMode` dan `SetupValidator` sekali;
- `newTestRouter` memanggil `NewRouter` dengan store memori baru, jadi tiap tes mulai dari data kosong dan log dibuang;
- `do` membuat request dan memanggil `router.ServeHTTP` dengan `httptest.NewRecorder`;
- `TestProducts` adalah tes tabel: setiap baris adalah satu request dengan status dan kode error yang diharapkan.

Lihat bab [Testing](#gin--testing).

## Menjalankan tes

**Kegunaan:** mengecek semuanya tanpa server.

```bash
go test ./... -v
```

```text
--- PASS: TestProducts (0.00s)
    --- PASS: TestProducts/buat_produk (0.00s)
    --- PASS: TestProducts/nama_kembar (0.00s)
    --- PASS: TestProducts/validasi_gagal (0.00s)
    --- PASS: TestProducts/JSON_rusak (0.00s)
    --- PASS: TestProducts/ambil_produk (0.00s)
    --- PASS: TestProducts/id_bukan_angka (0.00s)
    --- PASS: TestProducts/id_tidak_ada (0.00s)
    --- PASS: TestProducts/ubah_produk (0.00s)
    --- PASS: TestProducts/query_salah (0.00s)
    --- PASS: TestProducts/hapus_produk (0.00s)
    --- PASS: TestProducts/hapus_lagi (0.00s)
    --- PASS: TestProducts/route_tidak_ada (0.00s)
    --- PASS: TestProducts/method_salah (0.00s)
--- PASS: TestPagination (0.00s)
--- PASS: TestRequestIDAndCORS (0.00s)
--- PASS: TestPanicRecovered (0.00s)
PASS
ok  	toko-api	0.013s
```

Semua tes lulus, termasuk 13 sub-tes di `TestProducts`.

## Menjalankan dan mencoba dengan curl

**Kegunaan:** melihat response asli, termasuk header dan format error.

Jalankan server di port lain dengan environment `ADDR` dan mode release:

```bash
go build -o toko .
ADDR=:8080 GIN_MODE=release ./toko
```

Contoh request dan hasilnya (header `Date`, `Content-Length`, `Vary`, dan `Access-Control-Allow-Origin` dihilangkan supaya singkat; `created_at` dipotong). Setiap request memakai `-H "X-Request-ID: req-N"` agar ID di response bisa diprediksi.

| No | Request | Status | Hasil |
| --- | --- | --- | --- |
| 1 | `POST /api/v1/products` `{"name":"Kopi Gayo","price":45000,"stock":20}` | 201 | produk dibuat, header `Location: /api/v1/products/1` |
| 2 | `POST` `{"name":"Teh Tarik","price":12000,"stock":8}` | 201 | produk id 2 |
| 3 | `POST` `{"name":"ab","price":0}` | 422 | `fields`: `name` gagal di `min`, `price` gagal di `required` |
| 4 | `POST` `{"name":"kopi gayo","price":1000}` | 409 | `duplicate` (nama sama, huruf besar-kecil diabaikan) |
| 5 | `GET /api/v1/products?page=1&per_page=1` | 200 | satu produk, `meta.total` = 2 |
| 6 | `GET /api/v1/products?per_page=500` | 422 | `per_page` gagal di `lte` |
| 7 | `GET /api/v1/products/abc` | 400 | `bad_id` |
| 8 | `GET /api/v1/products/99` | 404 | `not_found` |
| 9 | `PUT /api/v1/products/1` | 200 | produk berubah |
| 10 | `DELETE /api/v1/products/2` | 204 | tanpa body |
| 11 | `PATCH /api/v1/products/1` | 405 | `method_not_allowed`, header `Allow: GET, PUT, DELETE` |
| 12 | `GET /nope` | 404 | `route_not_found` (JSON, bukan teks) |
| 13 | `OPTIONS /api/v1/products` | 204 | header `Access-Control-Allow-*`, `Allow: GET, POST` |

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "X-Request-ID: req-1" \
  -H "Content-Type: application/json" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Location: /api/v1/products/1
X-Request-Id: req-1

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"..."}}
```

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "X-Request-ID: req-3" \
  -H "Content-Type: application/json" \
  -d '{"name":"ab","price":0}'
```

```text
HTTP/1.1 422 Unprocessable Entity
Content-Type: application/json; charset=utf-8
X-Request-Id: req-3

{"error":{"code":"validation_failed","fields":{"name":"gagal di 'min'","price":"gagal di 'required'"},"message":"data tidak valid","request_id":"req-3"}}
```

```bash
curl -i "localhost:8080/api/v1/products?page=1&per_page=1" \
  -H "X-Request-ID: req-5"
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Request-Id: req-5

{"data":[{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"..."}],"meta":{"page":1,"per_page":1,"total":2}}
```

```bash
curl -i -X PATCH localhost:8080/api/v1/products/1 \
  -H "X-Request-ID: req-11"
```

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, PUT, DELETE
Content-Type: application/json; charset=utf-8
X-Request-Id: req-11

{"error":{"code":"method_not_allowed","message":"method tidak diizinkan","request_id":"req-11"}}
```

```bash
curl -i -X OPTIONS localhost:8080/api/v1/products \
  -H "X-Request-ID: req-13"
```

```text
HTTP/1.1 204 No Content
Access-Control-Allow-Headers: Content-Type,X-Request-ID
Access-Control-Allow-Methods: GET,POST,PUT,DELETE,OPTIONS
Access-Control-Max-Age: 600
Allow: GET, POST
X-Request-Id: req-13
```

Log JSON dari server (satu baris per request, request ID sama dengan di response) dan saat dimatikan dengan `SIGTERM`:

```text
{"time":"2026-12-18T08:59:22.315988155+07:00","level":"INFO","msg":"listening","addr":":18413"}
{"time":"2026-12-18T08:59:23.319439799+07:00","level":"INFO","msg":"request","method":"POST","path":"/api/v1/products","status":201,"ms":0,"request_id":"req-1"}
{"time":"2026-12-18T08:59:23.326491442+07:00","level":"INFO","msg":"request","method":"POST","path":"/api/v1/products","status":201,"ms":0,"request_id":"req-2"}
{"time":"2026-12-18T08:59:23.333025683+07:00","level":"INFO","msg":"request","method":"POST","path":"/api/v1/products","status":422,"ms":0,"request_id":"req-3"}
{"time":"2026-12-18T08:59:23.380556587+07:00","level":"INFO","msg":"request","method":"DELETE","path":"/api/v1/products/:id","status":204,"ms":0,"request_id":"req-10"}
{"time":"2026-12-18T08:59:23.403239207+07:00","level":"INFO","msg":"shutting down"}
{"time":"2026-12-18T08:59:23.403351994+07:00","level":"INFO","msg":"bye"}
```

Server menerima `SIGTERM`, lalu menulis `shutting down` dan `bye` dan keluar dengan normal.

## Hal yang bisa dilihat dari output

- Setiap response, termasuk 404 dan 405, membawa `X-Request-Id`, dan `request_id` di body error sama dengan yang di header. Itu sebabnya log dan keluhan user bisa dicocokkan.
- Semua error punya bentuk sama: `{"error": {"code", "message", "request_id", "fields"?}}`. Client cukup satu parser.
- Error validasi memakai `422` dengan `fields`; JSON yang rusak memakai `400`. Pembagian ini dijelaskan di [Golang Gin Validation](#gin-validation--error-handling).
- Pesan `500` tidak pernah berisi isi error asli. Tes `TestPanicRecovered` memastikan teks panic (`oops`) tidak muncul di body.
- Di log, `path` berisi pola route (`/api/v1/products/:id`), bukan URL asli. Untuk 404, 405, dan preflight yang tidak cocok dengan route, `c.FullPath()` kosong (`""`).

## Langkah berikutnya

- ganti `memStore` dengan repository database yang memenuhi `ProductStore` (lihat [Struktur Proyek](#gin--struktur-proyek));
- pasang autentikasi pada grup `v1` dengan [JWT middleware](#jwt--middleware) dan batasi request dengan [rate limit](#rate-limit--middleware);
- tambahkan cache dengan [Caching](#caching--pengantar) untuk `List` dan `Get`;
- hafalkan syntax yang dipakai di [Cheat Sheet](#gin--cheat-sheet).
