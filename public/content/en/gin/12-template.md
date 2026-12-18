This chapter is a **complete template** of a Gin REST API that uses almost everything covered in this collection. It is one small "shop" project with a **products** resource, ready to run and test:

- a router with a `/api/v1` group, a health endpoint, and `404` and `405` handlers that reply in JSON;
- hand-written middleware: **request ID**, **logger** (`log/slog`), **recovery** with a JSON response, and **CORS** with preflight;
- **central error handling**: handlers only call `c.Error(err)`, and one middleware maps errors to status codes and JSON;
- binding + validation (`ShouldBindJSON`, `ShouldBindQuery`) and **pagination** through the query string;
- data kept in memory behind a `ProductStore` **interface**, so it is easy to swap for a database and easy to test;
- an `http.Server` with timeouts and **graceful shutdown**;
- table-driven tests with `httptest`, plus `curl` examples against a binary that was really run.

All code was run with Go 1.26 and Gin v1.12.0. The status codes, headers, and JSON shown are real results from `curl` against the running binary and from `go test`. Each part is explained in its own chapter, linked from the sections below.

## Folder structure

**What it is for:** a starting point for a new API project, or an example of how to split files for a project that still keeps everything in `main.go`.

```text
toko-api/
├── product.go        ← model + input/query structs
├── store.go          ← ProductStore interface + in-memory version
├── errors.go         ← AppError, error mapping, ErrorHandler
├── middleware.go     ← RequestID, Logger, Recovery, CORS
├── handler.go        ← products handlers
├── router.go         ← NewRouter(deps)
├── main.go           ← config, server, graceful shutdown
├── router_test.go    ← table-driven tests
└── go.mod
```

All files are in package `main` to keep the example short. Splitting them into `handler`, `service`, and `repository` packages is covered in [Project Structure](#gin--struktur-proyek).

## Setup

**What it is for:** installing Gin at the same version used in this chapter.

```bash
go mod init toko-api
go get github.com/gin-gonic/gin@v1.12.0
go mod tidy
```

Gin already ships validator v10. `errors.go` imports it directly (for `validator.ValidationErrors`), so `go mod tidy` makes it a direct dependency.

## `product.go`

**What it is for:** one place for the shape of the data. `Product` is what is sent to the client, `ProductInput` is what is received from the client, and `ListQuery` is the `?page=&per_page=&q=` parameters.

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

The `binding` tag is used by `ShouldBindJSON` and `ShouldBindQuery`; the `form` tag is used for the query string. The full rules are in [Golang Gin Validation](#gin-validation--tag-bawaan). Note: `required` on `Price` means `0` is rejected (a zero value counts as empty), so `gt=0` only rejects negative numbers.

## `store.go`

**What it is for:** handlers do not know where the data lives. Replacing `memStore` with PostgreSQL only needs a new struct that satisfies `ProductStore`, and tests can use the in-memory version without a database.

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

`sync.RWMutex` is required because every request runs in its own goroutine. `ErrNotFound` and `ErrDuplicate` are defined in `errors.go`; the store only returns them and knows nothing about HTTP. See [Project Structure](#gin--struktur-proyek).

## `errors.go`

**What it is for:** every handler just writes `c.Error(err)` and `return`. The status code and the JSON error shape are decided in one place, so the whole API always replies in the same format and internal errors never leak to the client.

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

// AppError is read by the ErrorHandler middleware.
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

// bindErr turns a ShouldBind... error into an *AppError.
func bindErr(err error) *AppError {
	var ve validator.ValidationErrors
	if errors.As(err, &ve) {
		fields := map[string]string{}
		for _, fe := range ve {
			fields[fe.Field()] = "failed on '" + fe.Tag() + "'"
		}
		return &AppError{Status: http.StatusUnprocessableEntity,
			Code: "validation_failed", Message: "invalid data",
			Fields: fields}
	}
	return &AppError{Status: http.StatusBadRequest,
		Code: "bad_request", Message: "request could not be read"}
}

func toAppError(err error) *AppError {
	var ae *AppError
	switch {
	case errors.As(err, &ae):
		return ae
	case errors.Is(err, ErrNotFound):
		return &AppError{Status: 404, Code: "not_found",
			Message: "resource not found"}
	case errors.Is(err, ErrDuplicate):
		return &AppError{Status: 409, Code: "duplicate",
			Message: "product name already taken"}
	}
	return nil
}

// ErrorHandler replies to errors recorded with c.Error.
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
				Message: "something went wrong on the server"}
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

- `AppError` is an error that already knows its status code and code (used for bad input);
- `toAppError` maps `ErrNotFound` to 404 and `ErrDuplicate` to 409 with `errors.Is`, and unwraps `*AppError` with `errors.As`;
- an unknown error becomes `500` with a generic message; the real content only goes to the log, together with the request ID;
- `SetupValidator` makes field names in errors follow `json`/`form`; it is called once in `main` and in `TestMain`.

Full discussion in [Error Handling](#gin--error-handling); for more detailed validation errors see [Golang Gin Validation: Error Handling](#gin-validation--error-handling).

## `middleware.go`

**What it is for:** things that apply to every request are written once: giving an ID so logs and responses can be matched, logging every request, turning panics into a JSON 500, and letting a frontend on another origin call the API.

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
				"message":    "something went wrong on the server",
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

- `RequestID` uses the client's `X-Request-ID` header if present (at most 64 characters), otherwise makes its own, then stores it in the context and in the response header;
- `Logger` writes one JSON line per request after the handler finishes (`c.Next()`), using `c.FullPath()` so `/products/:id` does not become thousands of different labels;
- `Recovery` uses `gin.CustomRecoveryWithWriter` so the response is JSON, and the stack trace goes to our own log, not to the response;
- `CORS` answers the `OPTIONS` preflight with `204` and stops the chain with `AbortWithStatus`.

Details in [Middleware](#gin--middleware). For authentication and request limiting, attach the middleware from the [JWT](#jwt--middleware) and [Rate Limit](#rate-limit--middleware) chapters to the `v1` group.

## `handler.go`

**What it is for:** a handler only translates HTTP into store calls and back: read input, call the store, write the response. Every failure is just `c.Error(...)` and `return`.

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

// paramID reads :id. If it is wrong, the error is recorded and ok = false.
func paramID(c *gin.Context) (int, bool) {
	id, err := strconv.Atoi(c.Param("id"))
	if err != nil || id < 1 {
		_ = c.Error(&AppError{Status: http.StatusBadRequest,
			Code: "bad_id", Message: "id must be a positive number"})
		return 0, false
	}
	return id, true
}
```

- `ProductHandler` keeps its dependency (`store`) as a field, so there are no global variables;
- `List` sets the defaults `page=1` and `per_page=10` because binding leaves a missing field at `0`, then computes the `offset` and replies with `data` + `meta`;
- `Create` replies `201` with a `Location` header;
- `Delete` replies `204` with no body using `c.Status`;
- `paramID` rejects `abc`, `0`, and negative numbers with 400.

Reading requests is covered in [Reading the Request](#gin--request) and responses in [Response](#gin--response).

## `router.go`

**What it is for:** all routes and the middleware order live in one function, `NewRouter(deps)`, which does not start a server. The same function is used by `main` and by the tests.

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
			Code: "route_not_found", Message: "route not found"})
	})
	r.NoMethod(func(c *gin.Context) {
		_ = c.Error(&AppError{Status: http.StatusMethodNotAllowed,
			Code: "method_not_allowed", Message: "method not allowed"})
	})
	return r
}
```

- `gin.New()` is used, not `gin.Default()`, so the logger and recovery are our own;
- `HandleMethodNotAllowed = true` makes a wrong method return `405` (not `404`), and Gin fills the `Allow` header itself;
- global middleware (`r.Use`) also runs for `NoRoute` and `NoMethod`, so 404 and 405 get the same request ID, log, and error format. This is also why a preflight `OPTIONS` to a route with no `OPTIONS` handler is answered by `CORS`;
- `v1.Group("/products")` with the path `""` creates the route `/api/v1/products` without a trailing slash.

See [Routing](#gin--routing).

## `main.go`

**What it is for:** starting the server with sensible time limits and stopping it cleanly on `Ctrl+C` or `SIGTERM` (for example during a deploy), so running requests get to finish.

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

- `getenv` reads configuration from the environment with a default;
- an `http.Server` with `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` protects against slow clients;
- `signal.NotifyContext` cancels `ctx` when the signal arrives, and `srv.Shutdown` stops accepting new connections and waits for running requests, for at most 10 seconds;
- `http.ErrServerClosed` is not an error: it is the normal result of `Shutdown`.

Release mode is set with the environment variable `GIN_MODE=release`. Details in [Server](#gin--server).

## `router_test.go`

**What it is for:** making sure every flow (success and failure) stays correct whenever the code changes, without starting a server.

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
		code   string // error.code, empty on success
	}{
		{"create product", "POST", "/api/v1/products",
			`{"name":"Teh","price":9000,"stock":10}`, 201, ""},
		{"duplicate name", "POST", "/api/v1/products",
			`{"name":"kopi","price":1000}`, 409, "duplicate"},
		{"validation fails", "POST", "/api/v1/products",
			`{"name":"ab","price":0}`, 422, "validation_failed"},
		{"broken JSON", "POST", "/api/v1/products", `{`, 400, "bad_request"},
		{"get product", "GET", "/api/v1/products/1", "", 200, ""},
		{"id is not a number", "GET", "/api/v1/products/abc", "", 400, "bad_id"},
		{"id does not exist", "GET", "/api/v1/products/99", "", 404, "not_found"},
		{"update product", "PUT", "/api/v1/products/1",
			`{"name":"Kopi Gayo","price":18000,"stock":5}`, 200, ""},
		{"bad query", "GET", "/api/v1/products?per_page=500", "", 422,
			"validation_failed"},
		{"delete product", "DELETE", "/api/v1/products/2", "", 204, ""},
		{"delete again", "DELETE", "/api/v1/products/2", "", 404, "not_found"},
		{"route not found", "GET", "/nope", "", 404, "route_not_found"},
		{"wrong method", "PATCH", "/api/v1/products/1", "", 405,
			"method_not_allowed"},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			w := do(r, tc.method, tc.path, tc.body)
			if w.Code != tc.status {
				t.Fatalf("status %d, want %d: %s", w.Code, tc.status, w.Body)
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
				t.Errorf("code %q, want %q", res.Error.Code, tc.code)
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
		t.Errorf("unexpected result: %+v", res)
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
		t.Errorf("wrong preflight: %d %v", w.Code, w.Header())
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

- `TestMain` sets `gin.TestMode` and `SetupValidator` once;
- `newTestRouter` calls `NewRouter` with a fresh in-memory store, so each test starts with empty data, and logs are discarded;
- `do` builds a request and calls `router.ServeHTTP` with `httptest.NewRecorder`;
- `TestProducts` is a table-driven test: each row is one request with the expected status and error code.

See [Testing](#gin--testing).

## Running the tests

**What it is for:** checking everything without a server.

```bash
go test ./... -v
```

```text
--- PASS: TestProducts (0.00s)
    --- PASS: TestProducts/create_product (0.00s)
    --- PASS: TestProducts/duplicate_name (0.00s)
    --- PASS: TestProducts/validation_fails (0.00s)
    --- PASS: TestProducts/broken_JSON (0.00s)
    --- PASS: TestProducts/get_product (0.00s)
    --- PASS: TestProducts/id_is_not_a_number (0.00s)
    --- PASS: TestProducts/id_does_not_exist (0.00s)
    --- PASS: TestProducts/update_product (0.00s)
    --- PASS: TestProducts/bad_query (0.00s)
    --- PASS: TestProducts/delete_product (0.00s)
    --- PASS: TestProducts/delete_again (0.00s)
    --- PASS: TestProducts/route_not_found (0.00s)
    --- PASS: TestProducts/wrong_method (0.00s)
--- PASS: TestPagination (0.00s)
--- PASS: TestRequestIDAndCORS (0.00s)
--- PASS: TestPanicRecovered (0.00s)
PASS
ok  	toko-api	0.009s
```

All tests pass, including the 13 sub-tests of `TestProducts`.

## Running it and trying it with curl

**What it is for:** seeing the real responses, including headers and the error format.

Start the server on another port with the `ADDR` environment variable and release mode:

```bash
go build -o toko .
ADDR=:8080 GIN_MODE=release ./toko
```

Requests and results (the `Date`, `Content-Length`, `Vary`, and `Access-Control-Allow-Origin` headers are left out for brevity; `created_at` is cut). Each request uses `-H "X-Request-ID: req-N"` so the IDs in the responses are predictable.

| No | Request | Status | Result |
| --- | --- | --- | --- |
| 1 | `POST /api/v1/products` `{"name":"Kopi Gayo","price":45000,"stock":20}` | 201 | product created, header `Location: /api/v1/products/1` |
| 2 | `POST` `{"name":"Teh Tarik","price":12000,"stock":8}` | 201 | product id 2 |
| 3 | `POST` `{"name":"ab","price":0}` | 422 | `fields`: `name` failed on `min`, `price` failed on `required` |
| 4 | `POST` `{"name":"kopi gayo","price":1000}` | 409 | `duplicate` (same name, case ignored) |
| 5 | `GET /api/v1/products?page=1&per_page=1` | 200 | one product, `meta.total` = 2 |
| 6 | `GET /api/v1/products?per_page=500` | 422 | `per_page` failed on `lte` |
| 7 | `GET /api/v1/products/abc` | 400 | `bad_id` |
| 8 | `GET /api/v1/products/99` | 404 | `not_found` |
| 9 | `PUT /api/v1/products/1` | 200 | product changed |
| 10 | `DELETE /api/v1/products/2` | 204 | no body |
| 11 | `PATCH /api/v1/products/1` | 405 | `method_not_allowed`, header `Allow: GET, PUT, DELETE` |
| 12 | `GET /nope` | 404 | `route_not_found` (JSON, not text) |
| 13 | `OPTIONS /api/v1/products` | 204 | `Access-Control-Allow-*` headers, `Allow: GET, POST` |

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

{"error":{"code":"validation_failed","fields":{"name":"failed on 'min'","price":"failed on 'required'"},"message":"invalid data","request_id":"req-3"}}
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

{"error":{"code":"method_not_allowed","message":"method not allowed","request_id":"req-11"}}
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

JSON log from the server (one line per request, the request ID matches the response) and on shutdown with `SIGTERM`:

```text
{"time":"2026-12-18T08:59:24.229151898+07:00","level":"INFO","msg":"listening","addr":":18414"}
{"time":"2026-12-18T08:59:25.233119132+07:00","level":"INFO","msg":"request","method":"POST","path":"/api/v1/products","status":201,"ms":0,"request_id":"req-1"}
{"time":"2026-12-18T08:59:25.239230583+07:00","level":"INFO","msg":"request","method":"POST","path":"/api/v1/products","status":201,"ms":0,"request_id":"req-2"}
{"time":"2026-12-18T08:59:25.245672209+07:00","level":"INFO","msg":"request","method":"POST","path":"/api/v1/products","status":422,"ms":0,"request_id":"req-3"}
{"time":"2026-12-18T08:59:25.285936136+07:00","level":"INFO","msg":"request","method":"DELETE","path":"/api/v1/products/:id","status":204,"ms":0,"request_id":"req-10"}
{"time":"2026-12-18T08:59:25.303281588+07:00","level":"INFO","msg":"shutting down"}
{"time":"2026-12-18T08:59:25.303378221+07:00","level":"INFO","msg":"bye"}
```

The server receives `SIGTERM`, writes `shutting down` and `bye`, and exits normally.

## What the output shows

- Every response, including 404 and 405, carries `X-Request-Id`, and `request_id` in the error body equals the header. That is how logs and a user's complaint can be matched.
- All errors have the same shape: `{"error": {"code", "message", "request_id", "fields"?}}`. A client needs only one parser.
- Validation errors use `422` with `fields`; broken JSON uses `400`. This split is explained in [Golang Gin Validation](#gin-validation--error-handling).
- A `500` message never contains the real error. The `TestPanicRecovered` test makes sure the panic text (`oops`) does not appear in the body.
- In the log, `path` holds the route pattern (`/api/v1/products/:id`), not the real URL. For 404, 405, and preflights that match no route, `c.FullPath()` is empty (`""`).

## Next steps

- replace `memStore` with a database repository that satisfies `ProductStore` (see [Project Structure](#gin--struktur-proyek));
- add authentication to the `v1` group with the [JWT middleware](#jwt--middleware) and limit requests with [rate limit](#rate-limit--middleware);
- add a cache with [Caching](#caching--pengantar) for `List` and `Get`;
- memorise the syntax used in the [Cheat Sheet](#gin--cheat-sheet).
