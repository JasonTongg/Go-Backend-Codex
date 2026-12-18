Bab ini berisi **template lengkap** REST API Fiber yang memakai hampir semua yang dibahas di koleksi ini. Isinya satu project kecil "toko" dengan resource **products** yang bisa langsung dijalankan dan dites:

- grup `/api/v1`, endpoint health, dan `404` serta `405` yang membalas JSON;
- middleware: **request ID**, **access log** (JSON), **recover** dengan response JSON, dan **CORS** dengan preflight, semuanya bawaan `fiber/v2/middleware`;
- **error handling terpusat**: handler hanya `return err`, satu `ErrorHandler` di `fiber.Config` yang memetakan error menjadi status code dan JSON;
- `BodyParser` / `QueryParser` + `go-playground/validator` dan **pagination** lewat query string;
- data disimpan di memori di balik **interface** `ProductStore`, jadi mudah diganti database dan mudah dites;
- timeout di `fiber.Config` dan **graceful shutdown** dengan `app.ShutdownWithTimeout`;
- tes tabel dengan `app.Test`, plus contoh `curl` dari binary yang benar-benar dijalankan.

Semua kode sudah dijalankan dengan Go 1.26 dan Fiber v2.52.9. Status code, header, dan JSON yang ditampilkan adalah hasil asli dari `curl` ke binary yang sedang jalan dan dari `go test`. Penjelasan tiap bagian ada di bab masing-masing, dan tautannya ada di setiap bagian di bawah.

## Struktur folder

**Kegunaan:** titik awal project API baru, atau contoh pembagian file untuk project yang masih menaruh semuanya di `main.go`.

```text
toko-api/
├── product.go        ← model + struct input/query
├── store.go          ← interface ProductStore + versi memori
├── errors.go         ← AppError, pemetaan error, ErrorHandler
├── middleware.go     ← RequestID, AccessLog, Recover, CORS
├── handler.go        ← handler products
├── router.go         ← NewApp(deps)
├── main.go           ← konfigurasi, server, graceful shutdown
├── router_test.go    ← tes tabel
└── go.mod
```

Semua file ada di package `main` supaya contoh ini pendek. Cara memisahkannya ke package `handler`, `service`, dan `repository` dibahas di bab [Struktur Proyek](#fiber--struktur-proyek).

## Setup

**Kegunaan:** memasang Fiber dan validator dengan versi yang sama seperti di bab ini.

```bash
go mod init toko-api
go get github.com/gofiber/fiber/v2@v2.52.9
go get github.com/go-playground/validator/v10
go mod tidy
```

Fiber tidak membawa validator, jadi `go-playground/validator` dipasang sendiri. Cara pakainya dibahas di [Golang Fiber Validation](#validation--pengantar). Middleware (`requestid`, `logger`, `recover`, `cors`) sudah ada di dalam modul Fiber, tidak perlu `go get` lagi.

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
	Name  string `json:"name" validate:"required,min=3,max=50"`
	Price int    `json:"price" validate:"required,gt=0"`
	Stock int    `json:"stock" validate:"gte=0"`
}

type ListQuery struct {
	Page    int    `query:"page" validate:"omitempty,gte=1"`
	PerPage int    `query:"per_page" validate:"omitempty,gte=1,lte=100"`
	Q       string `query:"q"`
}

type Page struct {
	Page    int `json:"page"`
	PerPage int `json:"per_page"`
	Total   int `json:"total"`
}
```

Fiber membaca tag `json` untuk body JSON dan tag `query` untuk query string; tag `validate` dibaca validator. Aturan lengkapnya ada di [Tag Bawaan](#validation--tag-bawaan). Catatan: `required` pada `Price` berarti angka `0` ditolak (nilai nol dianggap kosong), jadi `gt=0` hanya menolak angka negatif.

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

`sync.RWMutex` wajib karena fasthttp menjalankan handler di banyak goroutine sekaligus. `ErrNotFound` dan `ErrDuplicate` didefinisikan di `errors.go`; store hanya mengembalikannya, tidak tahu apa-apa soal HTTP. Lihat [Struktur Proyek](#fiber--struktur-proyek).

## `errors.go`

**Kegunaan:** semua handler cukup `return err`. Status code dan bentuk JSON error ditentukan di satu tempat, jadi seluruh API selalu membalas dengan format yang sama dan error internal tidak bocor ke client.

```go
package main

import (
	"errors"
	"log/slog"
	"net/http"
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
	"github.com/gofiber/fiber/v2"
)

var (
	ErrNotFound  = errors.New("not found")
	ErrDuplicate = errors.New("duplicate")
)

// AppError dibaca ErrorHandler.
type AppError struct {
	Status  int
	Code    string
	Message string
	Fields  map[string]string
}

func (e *AppError) Error() string { return e.Code + ": " + e.Message }

var validate = newValidator()

func newValidator() *validator.Validate {
	v := validator.New(validator.WithRequiredStructEnabled())
	v.RegisterTagNameFunc(func(f reflect.StructField) string {
		for _, k := range []string{"json", "query"} {
			n := strings.SplitN(f.Tag.Get(k), ",", 2)[0]
			if n != "" && n != "-" {
				return n
			}
		}
		return ""
	})
	return v
}

// check memvalidasi struct dan mengembalikan *AppError (atau nil).
func check(v any) error {
	err := validate.Struct(v)
	if err == nil {
		return nil
	}
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) {
		return err
	}
	fields := map[string]string{}
	for _, fe := range ve {
		fields[fe.Field()] = "gagal di '" + fe.Tag() + "'"
	}
	return &AppError{Status: http.StatusUnprocessableEntity,
		Code: "validation_failed", Message: "data tidak valid",
		Fields: fields}
}

// badBody dipakai kalau BodyParser atau QueryParser gagal.
func badBody() error {
	return &AppError{Status: http.StatusBadRequest,
		Code: "bad_request", Message: "request tidak bisa dibaca"}
}

func toAppError(err error) *AppError {
	var ae *AppError
	var fe *fiber.Error
	switch {
	case errors.As(err, &ae):
		return ae
	case errors.Is(err, ErrNotFound):
		return &AppError{Status: 404, Code: "not_found",
			Message: "data tidak ditemukan"}
	case errors.Is(err, ErrDuplicate):
		return &AppError{Status: 409, Code: "duplicate",
			Message: "nama produk sudah dipakai"}
	case errors.As(err, &fe):
		switch fe.Code {
		case fiber.StatusNotFound:
			return &AppError{Status: 404, Code: "route_not_found",
				Message: "route tidak ada"}
		case fiber.StatusMethodNotAllowed:
			return &AppError{Status: 405, Code: "method_not_allowed",
				Message: "method tidak diizinkan"}
		case fiber.StatusRequestEntityTooLarge:
			return &AppError{Status: 413, Code: "too_large",
				Message: "body terlalu besar"}
		}
	}
	return nil
}

// NewErrorHandler dipasang di fiber.Config.ErrorHandler.
func NewErrorHandler(log *slog.Logger) fiber.ErrorHandler {
	return func(c *fiber.Ctx, err error) error {
		rid := RequestIDOf(c)
		ae := toAppError(err)
		if ae == nil {
			log.Error("internal error", "err", err, "request_id", rid)
			ae = &AppError{Status: 500, Code: "internal",
				Message: "terjadi kesalahan di server"}
		}
		body := fiber.Map{"code": ae.Code, "message": ae.Message,
			"request_id": rid}
		if ae.Fields != nil {
			body["fields"] = ae.Fields
		}
		return c.Status(ae.Status).JSON(fiber.Map{"error": body})
	}
}
```

- `AppError` adalah error yang sudah tahu status code dan kodenya (dipakai untuk input salah);
- `check` menjalankan validator dan mengubah `validator.ValidationErrors` menjadi `*AppError` `422` dengan daftar `fields`; `RegisterTagNameFunc` membuat nama field mengikuti tag `json`/`query`;
- `toAppError` memetakan `ErrNotFound` menjadi 404 dan `ErrDuplicate` menjadi 409 dengan `errors.Is`, membuka `*AppError` dengan `errors.As`, dan mengenali `*fiber.Error` yang dibuat Fiber sendiri (route tidak ada, method salah, body terlalu besar);
- error yang tidak dikenal menjadi `500` dengan pesan umum; isi aslinya hanya masuk log, bersama request ID;
- `NewErrorHandler` mengembalikan fungsi bertipe `fiber.ErrorHandler`. Fiber memanggilnya untuk **semua** error yang dikembalikan handler atau middleware, termasuk 404 dan 405.

Bahasan lengkap ada di bab [Error Handling](#fiber--error-handling); untuk error validasi yang lebih rinci lihat [Error Handling Validation](#validation--error-handling).

## `middleware.go`

**Kegunaan:** hal yang berlaku untuk semua request ditulis sekali: memberi ID agar log dan response bisa dicocokkan, mencatat setiap request, mengubah panic menjadi error biasa, dan mengizinkan frontend di domain lain memanggil API.

```go
package main

import (
	"io"
	"log/slog"
	"runtime/debug"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/cors"
	"github.com/gofiber/fiber/v2/middleware/logger"
	"github.com/gofiber/fiber/v2/middleware/recover"
	"github.com/gofiber/fiber/v2/middleware/requestid"
)

func RequestID() fiber.Handler { return requestid.New() }

// RequestIDOf membaca ID yang disimpan middleware requestid.
func RequestIDOf(c *fiber.Ctx) string {
	id, _ := c.Locals("requestid").(string)
	return id
}

// AccessLog menulis satu baris JSON per request.
func AccessLog(out io.Writer) fiber.Handler {
	return logger.New(logger.Config{
		Output: out,
		Format: `{"time":"${time}","method":"${method}",` +
			`"path":"${route}","status":${status},` +
			`"latency":"${latency}",` +
			`"request_id":"${locals:requestid}"}` + "\n",
		TimeFormat: "2006-01-02T15:04:05Z07:00",
	})
}

func Recover(log *slog.Logger) fiber.Handler {
	return recover.New(recover.Config{
		EnableStackTrace: true,
		StackTraceHandler: func(c *fiber.Ctx, v any) {
			log.Error("panic", "value", v,
				"stack", string(debug.Stack()),
				"request_id", RequestIDOf(c))
		},
	})
}

func CORS(origin string) fiber.Handler {
	return cors.New(cors.Config{
		AllowOrigins: origin,
		AllowMethods: "GET,POST,PUT,DELETE,OPTIONS",
		AllowHeaders: "Content-Type,X-Request-ID",
		MaxAge:       600,
	})
}
```

- `requestid.New()` memakai header `X-Request-ID` dari client kalau ada, kalau tidak membuat UUID, lalu menyimpannya di header response dan di `c.Locals("requestid")`. Di v2.52.9 belum ada `requestid.FromContext`, jadi `RequestIDOf` membaca Locals sendiri. Panjang ID dari client tidak dibatasi;
- `logger.New` dengan `Format` sendiri menulis satu baris JSON per request setelah handler selesai. `${route}` adalah pola route, jadi `/products/:id` tidak menjadi ribuan label berbeda. Logger ini memanggil `ErrorHandler` sendiri, jadi `status` di log sudah status akhir;
- `recover.New` dengan `EnableStackTrace` dan `StackTraceHandler` menulis stack ke log kita. Setelah itu panic dikembalikan sebagai error biasa dan jatuh ke `ErrorHandler`, jadi client menerima `500` JSON yang sama bentuknya dengan error lain;
- `cors.New` menjawab preflight (`OPTIONS` dengan header `Access-Control-Request-Method`) dengan `204`.

Detail di bab [Middleware](#fiber--middleware). Untuk autentikasi dan pembatasan request, pasang middleware dari bab [JWT](#jwt--middleware) dan [Rate Limit](#rate-limit--middleware) pada grup `v1`.

## `handler.go`

**Kegunaan:** handler hanya menerjemahkan HTTP menjadi pemanggilan store dan sebaliknya: baca input, panggil store, tulis response. Setiap kegagalan cukup `return err`.

```go
package main

import (
	"strconv"

	"github.com/gofiber/fiber/v2"
)

type ProductHandler struct {
	store ProductStore
}

func (h *ProductHandler) List(c *fiber.Ctx) error {
	var q ListQuery
	if err := c.QueryParser(&q); err != nil {
		return badBody()
	}
	if err := check(&q); err != nil {
		return err
	}
	if q.Page == 0 {
		q.Page = 1
	}
	if q.PerPage == 0 {
		q.PerPage = 10
	}
	items, total := h.store.List(q.Q, (q.Page-1)*q.PerPage, q.PerPage)
	return c.JSON(fiber.Map{
		"data": items,
		"meta": Page{Page: q.Page, PerPage: q.PerPage, Total: total},
	})
}

func (h *ProductHandler) Get(c *fiber.Ctx) error {
	id, err := paramID(c)
	if err != nil {
		return err
	}
	p, err := h.store.Get(id)
	if err != nil {
		return err
	}
	return c.JSON(fiber.Map{"data": p})
}

func (h *ProductHandler) Create(c *fiber.Ctx) error {
	var in ProductInput
	if err := c.BodyParser(&in); err != nil {
		return badBody()
	}
	if err := check(&in); err != nil {
		return err
	}
	p, err := h.store.Create(in)
	if err != nil {
		return err
	}
	c.Set("Location", "/api/v1/products/"+strconv.Itoa(p.ID))
	return c.Status(fiber.StatusCreated).JSON(fiber.Map{"data": p})
}

func (h *ProductHandler) Update(c *fiber.Ctx) error {
	id, err := paramID(c)
	if err != nil {
		return err
	}
	var in ProductInput
	if err := c.BodyParser(&in); err != nil {
		return badBody()
	}
	if err := check(&in); err != nil {
		return err
	}
	p, err := h.store.Update(id, in)
	if err != nil {
		return err
	}
	return c.JSON(fiber.Map{"data": p})
}

func (h *ProductHandler) Delete(c *fiber.Ctx) error {
	id, err := paramID(c)
	if err != nil {
		return err
	}
	if err := h.store.Delete(id); err != nil {
		return err
	}
	return c.SendStatus(fiber.StatusNoContent)
}

// paramID membaca :id dan mengembalikan *AppError kalau salah.
func paramID(c *fiber.Ctx) (int, error) {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return 0, &AppError{Status: fiber.StatusBadRequest,
			Code: "bad_id", Message: "id harus angka positif"}
	}
	return id, nil
}
```

- `ProductHandler` menyimpan dependency (`store`) sebagai field, jadi tidak ada variabel global;
- `List` memberi nilai default `page=1` dan `per_page=10` karena parser membiarkan field kosong bernilai `0`, lalu menghitung `offset` dan membalas `data` + `meta`;
- `Create` membalas `201` dengan header `Location`;
- `Delete` membalas `204` tanpa body memakai `c.SendStatus`;
- `paramID` memakai `c.ParamsInt` dan menolak `abc`, `0`, dan angka negatif dengan 400;
- `BodyParser` memilih parser dari header `Content-Type`. Dengan `application/json` tag `json` yang dipakai; kalau client lupa header itu (misalnya `curl -d` tanpa `-H`), body dibaca sebagai form, tidak ada field yang cocok, dan hasilnya `422` karena `name` dan `price` kosong. Itu sebabnya contoh `curl` di bawah selalu memakai `Content-Type: application/json`.

Bahasan membaca request ada di [Membaca Request](#fiber--request) dan response di [Response](#fiber--response).

## `router.go`

**Kegunaan:** semua route dan urutan middleware ada di satu fungsi `NewApp(deps)` yang tidak menjalankan server. Fungsi yang sama dipakai oleh `main` dan oleh tes.

```go
package main

import (
	"io"
	"log/slog"
	"time"

	"github.com/gofiber/fiber/v2"
)

type Deps struct {
	Store     ProductStore
	Log       *slog.Logger
	AccessLog io.Writer
	Origin    string
}

func NewApp(d Deps) *fiber.App {
	app := fiber.New(fiber.Config{
		AppName:               "toko-api",
		DisableStartupMessage: true,
		ErrorHandler:          NewErrorHandler(d.Log),
		ReadTimeout:           10 * time.Second,
		WriteTimeout:          15 * time.Second,
		IdleTimeout:           60 * time.Second,
	})
	app.Use(RequestID(), AccessLog(d.AccessLog),
		Recover(d.Log), CORS(d.Origin))

	app.Get("/healthz", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"status": "ok"})
	})

	h := &ProductHandler{store: d.Store}
	v1 := app.Group("/api/v1")
	p := v1.Group("/products")
	p.Get("/", h.List)
	p.Post("/", h.Create)
	p.Get("/:id", h.Get)
	p.Put("/:id", h.Update)
	p.Delete("/:id", h.Delete)
	return app
}
```

- `DisableStartupMessage` mematikan banner Fiber supaya stdout hanya berisi log JSON;
- `ErrorHandler` di `fiber.Config` adalah satu-satunya tempat error menjadi response;
- `ReadTimeout`, `WriteTimeout`, dan `IdleTimeout` melindungi dari client yang lambat; nilainya dibahas di bab [Server](#fiber--server);
- middleware global (`app.Use`) juga berjalan untuk route yang tidak ada, jadi 404 dan 405 ikut mendapat request ID, log, dan format error yang sama. Preflight `OPTIONS` ke route yang tidak punya handler `OPTIONS` dijawab oleh `cors`;
- `v1.Group("/products")` dengan path `"/"` membuat route `/api/v1/products`. Fiber tidak membedakan slash di akhir (selama `StrictRouting` mati), tetapi `${route}` di log memakai pola aslinya: `/api/v1/products/`.

Lihat [Routing](#fiber--routing).

## `main.go`

**Kegunaan:** menyalakan server dan mematikannya dengan rapi saat menerima `Ctrl+C` atau `SIGTERM` (misalnya saat deploy), supaya request yang sedang berjalan sempat selesai.

```go
package main

import (
	"context"
	"log/slog"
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

	app := NewApp(Deps{
		Store:     NewMemStore(),
		Log:       log,
		AccessLog: os.Stdout,
		Origin:    getenv("CORS_ORIGIN", "http://localhost:3000"),
	})

	ctx, stop := signal.NotifyContext(context.Background(),
		os.Interrupt, syscall.SIGTERM)
	defer stop()

	addr := getenv("ADDR", ":8080")
	go func() {
		log.Info("listening", "addr", addr)
		if err := app.Listen(addr); err != nil {
			log.Error("server", "err", err)
			stop()
		}
	}()

	<-ctx.Done()
	log.Info("shutting down")
	if err := app.ShutdownWithTimeout(10 * time.Second); err != nil {
		log.Error("shutdown", "err", err)
	}
	log.Info("bye")
}
```

- `getenv` membaca konfigurasi dari environment dengan nilai default;
- `signal.NotifyContext` membatalkan `ctx` saat sinyal datang;
- `app.Listen` memblokir, jadi dijalankan di goroutine. Kalau gagal (misalnya port terpakai), `stop()` membangunkan `main`;
- `app.ShutdownWithTimeout` berhenti menerima koneksi baru lalu menunggu request yang berjalan, paling lama 10 detik. Setelah `Shutdown`, `app.Listen` kembali dengan `nil`, bukan error.

Detail di bab [Server](#fiber--server).

## `router_test.go`

**Kegunaan:** memastikan setiap alur (sukses dan gagal) tetap benar setiap kali kode diubah, tanpa membuka port.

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

	"github.com/gofiber/fiber/v2"
)

func newTestApp() *fiber.App {
	return NewApp(Deps{
		Store:     NewMemStore(),
		Log:       slog.New(slog.NewTextHandler(io.Discard, nil)),
		AccessLog: io.Discard,
		Origin:    "http://localhost:3000",
	})
}

func do(t *testing.T, app *fiber.App, method, path, body string) *http.Response {
	t.Helper()
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	if body != "" {
		req.Header.Set("Content-Type", "application/json")
	}
	resp, err := app.Test(req, -1)
	if err != nil {
		t.Fatal(err)
	}
	return resp
}

func TestProducts(t *testing.T) {
	app := newTestApp()
	do(t, app, "POST", "/api/v1/products",
		`{"name":"Kopi","price":15000,"stock":3}`)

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
			resp := do(t, app, tc.method, tc.path, tc.body)
			if resp.StatusCode != tc.status {
				b, _ := io.ReadAll(resp.Body)
				t.Fatalf("status %d, mau %d: %s", resp.StatusCode, tc.status, b)
			}
			if tc.code == "" {
				return
			}
			var res struct {
				Error struct{ Code string } `json:"error"`
			}
			if err := json.NewDecoder(resp.Body).Decode(&res); err != nil {
				t.Fatal(err)
			}
			if res.Error.Code != tc.code {
				t.Errorf("code %q, mau %q", res.Error.Code, tc.code)
			}
		})
	}
}

func TestPagination(t *testing.T) {
	app := newTestApp()
	for _, n := range []string{"Apel", "Anggur", "Jeruk", "Mangga", "Pisang"} {
		do(t, app, "POST", "/api/v1/products",
			`{"name":"`+n+`","price":1000}`)
	}
	resp := do(t, app, "GET", "/api/v1/products?page=2&per_page=2", "")
	var res struct {
		Data []Product
		Meta Page
	}
	if err := json.NewDecoder(resp.Body).Decode(&res); err != nil {
		t.Fatal(err)
	}
	if len(res.Data) != 2 || res.Data[0].Name != "Jeruk" ||
		res.Meta.Total != 5 {
		t.Errorf("hasil tak terduga: %+v", res)
	}
}

func TestRequestIDAndCORS(t *testing.T) {
	app := newTestApp()
	req := httptest.NewRequest("OPTIONS", "/api/v1/products", nil)
	req.Header.Set("X-Request-ID", "abc-123")
	req.Header.Set("Origin", "http://localhost:3000")
	req.Header.Set("Access-Control-Request-Method", "POST")
	resp, err := app.Test(req, -1)
	if err != nil {
		t.Fatal(err)
	}
	if resp.StatusCode != 204 ||
		resp.Header.Get("X-Request-ID") != "abc-123" ||
		resp.Header.Get("Access-Control-Allow-Methods") == "" {
		t.Errorf("preflight salah: %d %v", resp.StatusCode, resp.Header)
	}
}

func TestPanicRecovered(t *testing.T) {
	app := newTestApp()
	app.Get("/boom", func(c *fiber.Ctx) error { panic("oops") })
	resp := do(t, app, "GET", "/boom", "")
	b, _ := io.ReadAll(resp.Body)
	if resp.StatusCode != 500 || strings.Contains(string(b), "oops") {
		t.Errorf("panic: %d %s", resp.StatusCode, b)
	}
}
```

- `newTestApp` memanggil `NewApp` dengan store memori baru, jadi tiap tes mulai dari data kosong dan log dibuang;
- `do` membuat request dengan `httptest.NewRequest` dan menjalankannya lewat `app.Test(req, -1)`; `-1` berarti tanpa batas waktu (bawaannya 1 detik);
- `TestProducts` adalah tes tabel: setiap baris adalah satu request dengan status dan kode error yang diharapkan;
- `TestRequestIDAndCORS` mengirim preflight lengkap (`Origin` dan `Access-Control-Request-Method`), karena `OPTIONS` biasa tidak dianggap preflight;
- `TestPanicRecovered` memasang route yang panic dan memastikan teks panic tidak bocor ke body.

Lihat bab [Testing](#fiber--testing).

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
ok  	toko-api	0.005s
```

Semua tes lulus, termasuk 13 sub-tes di `TestProducts`, juga dengan `go test -race`.

## Menjalankan dan mencoba dengan curl

**Kegunaan:** melihat response asli, termasuk header dan format error.

Jalankan server di port lain dengan environment `ADDR`:

```bash
go build -o toko .
ADDR=:8080 ./toko
```

Contoh request dan hasilnya (header `Date`, `Content-Length`, `Vary`, `Access-Control-Allow-Origin`, dan `Connection` dihilangkan supaya singkat; `created_at` dipotong). Setiap request memakai `-H "X-Request-ID: req-N"` agar ID di response bisa diprediksi.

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
| 11 | `PATCH /api/v1/products/1` | 405 | `method_not_allowed`, header `Allow: GET, HEAD, PUT, DELETE` |
| 12 | `GET /nope` | 404 | `route_not_found` (JSON, bukan teks `Cannot GET /nope`) |
| 13 | `OPTIONS /api/v1/products` dengan `Origin` dan `Access-Control-Request-Method` | 204 | header `Access-Control-Allow-*` |
| 14 | `OPTIONS /api/v1/products` biasa | 405 | `Allow: GET, HEAD, POST` (bukan preflight) |

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "X-Request-ID: req-1" \
  -H "Content-Type: application/json" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json
X-Request-Id: req-1
Location: /api/v1/products/1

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
Content-Type: application/json
X-Request-Id: req-3

{"error":{"code":"validation_failed","fields":{"name":"gagal di 'min'","price":"gagal di 'required'"},"message":"data tidak valid","request_id":"req-3"}}
```

```bash
curl -i "localhost:8080/api/v1/products?page=1&per_page=1" \
  -H "X-Request-ID: req-5"
```

```text
HTTP/1.1 200 OK
Content-Type: application/json
X-Request-Id: req-5

{"data":[{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"..."}],"meta":{"page":1,"per_page":1,"total":2}}
```

```bash
curl -i -X PATCH localhost:8080/api/v1/products/1 \
  -H "X-Request-ID: req-11"
```

```text
HTTP/1.1 405 Method Not Allowed
Content-Type: application/json
X-Request-Id: req-11
Allow: GET, HEAD, PUT, DELETE

{"error":{"code":"method_not_allowed","message":"method tidak diizinkan","request_id":"req-11"}}
```

```bash
curl -i -X OPTIONS localhost:8080/api/v1/products \
  -H "X-Request-ID: req-13" \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST"
```

```text
HTTP/1.1 204 No Content
X-Request-Id: req-13
Access-Control-Allow-Methods: GET,POST,PUT,DELETE,OPTIONS
Access-Control-Allow-Headers: Content-Type,X-Request-ID
Access-Control-Max-Age: 600
```

Log JSON dari server (satu baris per request, request ID sama dengan di response) dan saat dimatikan dengan `SIGTERM`. Baris tanpa `level` berasal dari middleware logger, baris dengan `level` dari `slog`:

```text
{"time":"2026-12-18T09:57:36.239337777+07:00","level":"INFO","msg":"listening","addr":":18613"}
{"time":"2026-12-18T09:57:37+07:00","method":"POST","path":"/api/v1/products/","status":201,"latency":"    143.033µs","request_id":"req-1"}
{"time":"2026-12-18T09:57:37+07:00","method":"POST","path":"/api/v1/products/","status":201,"latency":"     47.552µs","request_id":"req-2"}
{"time":"2026-12-18T09:57:37+07:00","method":"POST","path":"/api/v1/products/","status":422,"latency":"     98.133µs","request_id":"req-3"}
{"time":"2026-12-18T09:57:37+07:00","method":"DELETE","path":"/api/v1/products/:id","status":204,"latency":"     16.928µs","request_id":"req-10"}
{"time":"2026-12-18T09:57:37.354287753+07:00","level":"INFO","msg":"shutting down"}
{"time":"2026-12-18T09:57:37.354364635+07:00","level":"INFO","msg":"bye"}
```

Server menerima `SIGTERM`, lalu menulis `shutting down` dan `bye` dan keluar dengan normal.

## Hal yang bisa dilihat dari output

- Setiap response, termasuk 404 dan 405, membawa `X-Request-Id`, dan `request_id` di body error sama dengan yang di header. Itu sebabnya log dan keluhan user bisa dicocokkan.
- Semua error punya bentuk sama: `{"error": {"code", "message", "request_id", "fields"?}}`. Client cukup satu parser.
- Error validasi memakai `422` dengan `fields`; JSON yang rusak memakai `400`. Pembagian ini dijelaskan di [Error Handling Validation](#validation--error-handling).
- Pesan `500` tidak pernah berisi isi error asli. Tes `TestPanicRecovered` memastikan teks panic (`oops`) tidak muncul di body.
- `Content-Type` dari `c.JSON` adalah `application/json` tanpa `; charset=utf-8`.
- Di log, `path` berisi pola route (`/api/v1/products/:id`), bukan URL asli. Untuk 404, 405, dan preflight yang tidak cocok dengan route, nilainya `/` (route `app.Use` yang menangkapnya).

## Langkah berikutnya

- ganti `memStore` dengan repository database yang memenuhi `ProductStore` (lihat [Struktur Proyek](#fiber--struktur-proyek));
- pasang autentikasi pada grup `v1` dengan [JWT middleware](#jwt--middleware) dan batasi request dengan [rate limit](#rate-limit--middleware);
- tambahkan cache dengan [Caching](#caching--pengantar) untuk `List` dan `Get`;
- hafalkan syntax yang dipakai di [Cheat Sheet](#fiber--cheat-sheet).
