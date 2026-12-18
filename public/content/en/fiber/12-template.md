This chapter is a **full template** of a REST API in Fiber that uses almost everything covered in this collection. It is one small "shop" project with a **products** resource that you can run and test right away:

- an `/api/v1` group, a health endpoint, and `404` and `405` that reply in JSON;
- middleware: **request ID**, **access log** (JSON), **recover** with a JSON response, and **CORS** with preflight, all from `fiber/v2/middleware`;
- **central error handling**: handlers just `return err`, and one `ErrorHandler` in `fiber.Config` maps errors to a status code and JSON;
- `BodyParser` / `QueryParser` + `go-playground/validator` and **pagination** through the query string;
- data kept in memory behind a `ProductStore` **interface**, so it is easy to swap for a database and easy to test;
- timeouts in `fiber.Config` and **graceful shutdown** with `app.ShutdownWithTimeout`;
- table tests with `app.Test`, plus `curl` examples from a binary that was actually run.

All code was run with Go 1.26 and Fiber v2.52.9. The status codes, headers, and JSON shown are real results from `curl` against a running binary and from `go test`. Each part is explained in its own chapter, and every section below links to it.

## Folder structure

**What it is for:** a starting point for a new API project, or an example of how to split files for a project that still keeps everything in `main.go`.

```text
toko-api/
├── product.go        ← model + input/query structs
├── store.go          ← interface ProductStore + in-memory version
├── errors.go         ← AppError, error mapping, ErrorHandler
├── middleware.go     ← RequestID, AccessLog, Recover, CORS
├── handler.go        ← products handlers
├── router.go         ← NewApp(deps)
├── main.go           ← config, server, graceful shutdown
├── router_test.go    ← table tests
└── go.mod
```

All files are in package `main` to keep this example short. Splitting them into `handler`, `service`, and `repository` packages is covered in the [Project Structure](#fiber--struktur-proyek) chapter.

## Setup

**What it is for:** installing Fiber and the validator at the same versions as this chapter.

```bash
go mod init toko-api
go get github.com/gofiber/fiber/v2@v2.52.9
go get github.com/go-playground/validator/v10
go mod tidy
```

Fiber does not ship a validator, so `go-playground/validator` is installed separately. How to use it is covered in [Golang Fiber Validation](#validation--pengantar). The middleware (`requestid`, `logger`, `recover`, `cors`) lives inside the Fiber module, so no extra `go get` is needed.

## `product.go`

**What it is for:** one place for the data shapes. `Product` is what goes to the client, `ProductInput` is what comes from the client, and `ListQuery` holds the `?page=&per_page=&q=` parameters.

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

Fiber reads the `json` tag for JSON bodies and the `query` tag for the query string; the `validate` tag is read by the validator. The full rules are in [Built-in Tags](#validation--tag-bawaan). Note: `required` on `Price` means `0` is rejected (a zero value counts as empty), so `gt=0` only rejects negative numbers.

## `store.go`

**What it is for:** handlers do not know where data is stored. Replacing `memStore` with PostgreSQL only needs a new struct that satisfies `ProductStore`, and tests can use the in-memory version without a database.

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

`sync.RWMutex` is required because fasthttp runs handlers on many goroutines at once. `ErrNotFound` and `ErrDuplicate` are defined in `errors.go`; the store only returns them and knows nothing about HTTP. See [Project Structure](#fiber--struktur-proyek).

## `errors.go`

**What it is for:** every handler just does `return err`. The status code and the JSON error shape are decided in one place, so the whole API always replies in the same format and internal errors never leak to the client.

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

// AppError is read by the ErrorHandler.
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

// check validates a struct and returns an *AppError (or nil).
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
		fields[fe.Field()] = "failed on '" + fe.Tag() + "'"
	}
	return &AppError{Status: http.StatusUnprocessableEntity,
		Code: "validation_failed", Message: "invalid data",
		Fields: fields}
}

// badBody is used when BodyParser or QueryParser fails.
func badBody() error {
	return &AppError{Status: http.StatusBadRequest,
		Code: "bad_request", Message: "request could not be read"}
}

func toAppError(err error) *AppError {
	var ae *AppError
	var fe *fiber.Error
	switch {
	case errors.As(err, &ae):
		return ae
	case errors.Is(err, ErrNotFound):
		return &AppError{Status: 404, Code: "not_found",
			Message: "resource not found"}
	case errors.Is(err, ErrDuplicate):
		return &AppError{Status: 409, Code: "duplicate",
			Message: "product name already taken"}
	case errors.As(err, &fe):
		switch fe.Code {
		case fiber.StatusNotFound:
			return &AppError{Status: 404, Code: "route_not_found",
				Message: "route not found"}
		case fiber.StatusMethodNotAllowed:
			return &AppError{Status: 405, Code: "method_not_allowed",
				Message: "method not allowed"}
		case fiber.StatusRequestEntityTooLarge:
			return &AppError{Status: 413, Code: "too_large",
				Message: "body too large"}
		}
	}
	return nil
}

// NewErrorHandler is set in fiber.Config.ErrorHandler.
func NewErrorHandler(log *slog.Logger) fiber.ErrorHandler {
	return func(c *fiber.Ctx, err error) error {
		rid := RequestIDOf(c)
		ae := toAppError(err)
		if ae == nil {
			log.Error("internal error", "err", err, "request_id", rid)
			ae = &AppError{Status: 500, Code: "internal",
				Message: "something went wrong on the server"}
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

- `AppError` is an error that already knows its status code and code (used for bad input);
- `check` runs the validator and turns `validator.ValidationErrors` into a `422` `*AppError` with a `fields` list; `RegisterTagNameFunc` makes field names follow the `json`/`query` tags;
- `toAppError` maps `ErrNotFound` to 404 and `ErrDuplicate` to 409 with `errors.Is`, unwraps `*AppError` with `errors.As`, and recognizes the `*fiber.Error` that Fiber itself creates (route not found, wrong method, body too large);
- an unknown error becomes `500` with a generic message; the real content only goes to the log, together with the request ID;
- `NewErrorHandler` returns a function of type `fiber.ErrorHandler`. Fiber calls it for **every** error returned by a handler or middleware, including 404 and 405.

Full coverage is in the [Error Handling](#fiber--error-handling) chapter; for more detailed validation errors see [Validation Error Handling](#validation--error-handling).

## `middleware.go`

**What it is for:** things that apply to every request are written once: giving an ID so logs and responses can be matched, recording every request, turning a panic into an ordinary error, and letting a frontend on another domain call the API.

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

// RequestIDOf reads the ID stored by the requestid middleware.
func RequestIDOf(c *fiber.Ctx) string {
	id, _ := c.Locals("requestid").(string)
	return id
}

// AccessLog writes one JSON line per request.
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

- `requestid.New()` uses the client's `X-Request-ID` header if present, otherwise creates a UUID, then stores it in the response header and in `c.Locals("requestid")`. v2.52.9 has no `requestid.FromContext` yet, so `RequestIDOf` reads Locals itself. The length of a client-supplied ID is not limited;
- `logger.New` with its own `Format` writes one JSON line per request after the handler finishes. `${route}` is the route pattern, so `/products/:id` does not turn into thousands of different labels. This logger calls the `ErrorHandler` itself, so the `status` in the log is already the final status;
- `recover.New` with `EnableStackTrace` and `StackTraceHandler` writes the stack to our own log. After that the panic is returned as an ordinary error and falls into the `ErrorHandler`, so the client gets a `500` JSON with the same shape as every other error;
- `cors.New` answers a preflight (`OPTIONS` with an `Access-Control-Request-Method` header) with `204`.

Details in the [Middleware](#fiber--middleware) chapter. For authentication and request limiting, attach the middleware from the [JWT](#jwt--middleware) and [Rate Limit](#rate-limit--middleware) chapters to the `v1` group.

## `handler.go`

**What it is for:** handlers only translate HTTP into store calls and back: read input, call the store, write the response. Every failure is just `return err`.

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

// paramID reads :id and returns an *AppError if it is wrong.
func paramID(c *fiber.Ctx) (int, error) {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return 0, &AppError{Status: fiber.StatusBadRequest,
			Code: "bad_id", Message: "id must be a positive number"}
	}
	return id, nil
}
```

- `ProductHandler` keeps its dependency (`store`) as a field, so there are no global variables;
- `List` sets the defaults `page=1` and `per_page=10` because the parser leaves empty fields at `0`, then computes the `offset` and replies with `data` + `meta`;
- `Create` replies `201` with a `Location` header;
- `Delete` replies `204` with no body using `c.SendStatus`;
- `paramID` uses `c.ParamsInt` and rejects `abc`, `0`, and negative numbers with 400;
- `BodyParser` picks its parser from the `Content-Type` header. With `application/json` the `json` tag is used; if the client forgets that header (for example `curl -d` without `-H`), the body is read as a form, no field matches, and the result is `422` because `name` and `price` are empty. That is why the `curl` examples below always send `Content-Type: application/json`.

Reading requests is in [Reading the Request](#fiber--request) and responses in [Response](#fiber--response).

## `router.go`

**What it is for:** all routes and the middleware order live in one `NewApp(deps)` function that does not start a server. The same function is used by `main` and by the tests.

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

- `DisableStartupMessage` turns off the Fiber banner so stdout contains only JSON logs;
- `ErrorHandler` in `fiber.Config` is the only place where an error becomes a response;
- `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` protect against slow clients; their values are covered in the [Server](#fiber--server) chapter;
- global middleware (`app.Use`) also runs for routes that do not exist, so 404 and 405 get the same request ID, log, and error format. A preflight `OPTIONS` to a route with no `OPTIONS` handler is answered by `cors`;
- `v1.Group("/products")` with the path `"/"` creates the route `/api/v1/products`. Fiber does not distinguish a trailing slash (while `StrictRouting` is off), but `${route}` in the log uses the original pattern: `/api/v1/products/`.

See [Routing](#fiber--routing).

## `main.go`

**What it is for:** starting the server and stopping it cleanly on `Ctrl+C` or `SIGTERM` (for example during a deploy), so in-flight requests have time to finish.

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

- `getenv` reads configuration from the environment with a default value;
- `signal.NotifyContext` cancels `ctx` when a signal arrives;
- `app.Listen` blocks, so it runs in a goroutine. If it fails (for example the port is taken), `stop()` wakes `main`;
- `app.ShutdownWithTimeout` stops accepting new connections and then waits for running requests, at most 10 seconds. After `Shutdown`, `app.Listen` returns `nil`, not an error.

Details in the [Server](#fiber--server) chapter.

## `router_test.go`

**What it is for:** making sure every flow (success and failure) stays correct each time the code changes, without opening a port.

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
		{"id not a number", "GET", "/api/v1/products/abc", "", 400, "bad_id"},
		{"id missing", "GET", "/api/v1/products/99", "", 404, "not_found"},
		{"update product", "PUT", "/api/v1/products/1",
			`{"name":"Kopi Gayo","price":18000,"stock":5}`, 200, ""},
		{"bad query", "GET", "/api/v1/products?per_page=500", "", 422,
			"validation_failed"},
		{"delete product", "DELETE", "/api/v1/products/2", "", 204, ""},
		{"delete again", "DELETE", "/api/v1/products/2", "", 404, "not_found"},
		{"unknown route", "GET", "/nope", "", 404, "route_not_found"},
		{"wrong method", "PATCH", "/api/v1/products/1", "", 405,
			"method_not_allowed"},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			resp := do(t, app, tc.method, tc.path, tc.body)
			if resp.StatusCode != tc.status {
				b, _ := io.ReadAll(resp.Body)
				t.Fatalf("status %d, want %d: %s", resp.StatusCode, tc.status, b)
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
				t.Errorf("code %q, want %q", res.Error.Code, tc.code)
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
		t.Errorf("unexpected result: %+v", res)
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
		t.Errorf("wrong preflight: %d %v", resp.StatusCode, resp.Header)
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

- `newTestApp` calls `NewApp` with a fresh in-memory store, so each test starts with empty data and the log is discarded;
- `do` builds a request with `httptest.NewRequest` and runs it through `app.Test(req, -1)`; `-1` means no timeout (the default is 1 second);
- `TestProducts` is a table test: each row is one request with the expected status and error code;
- `TestRequestIDAndCORS` sends a full preflight (`Origin` and `Access-Control-Request-Method`), because a plain `OPTIONS` does not count as a preflight;
- `TestPanicRecovered` registers a route that panics and checks that the panic text does not leak into the body.

See the [Testing](#fiber--testing) chapter.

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
    --- PASS: TestProducts/id_not_a_number (0.00s)
    --- PASS: TestProducts/id_missing (0.00s)
    --- PASS: TestProducts/update_product (0.00s)
    --- PASS: TestProducts/bad_query (0.00s)
    --- PASS: TestProducts/delete_product (0.00s)
    --- PASS: TestProducts/delete_again (0.00s)
    --- PASS: TestProducts/unknown_route (0.00s)
    --- PASS: TestProducts/wrong_method (0.00s)
--- PASS: TestPagination (0.00s)
--- PASS: TestRequestIDAndCORS (0.00s)
--- PASS: TestPanicRecovered (0.00s)
PASS
ok  	toko-api	0.006s
```

All tests pass, including the 13 sub-tests in `TestProducts`, and also with `go test -race`.

## Running it and trying it with curl

**What it is for:** seeing real responses, including headers and the error format.

Start the server on another port with the `ADDR` environment variable:

```bash
go build -o toko .
ADDR=:8080 ./toko
```

Example requests and their results (the `Date`, `Content-Length`, `Vary`, `Access-Control-Allow-Origin`, and `Connection` headers are left out for brevity; `created_at` is shortened). Each request uses `-H "X-Request-ID: req-N"` so the ID in the response is predictable.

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
| 11 | `PATCH /api/v1/products/1` | 405 | `method_not_allowed`, header `Allow: GET, HEAD, PUT, DELETE` |
| 12 | `GET /nope` | 404 | `route_not_found` (JSON, not the text `Cannot GET /nope`) |
| 13 | `OPTIONS /api/v1/products` with `Origin` and `Access-Control-Request-Method` | 204 | `Access-Control-Allow-*` headers |
| 14 | plain `OPTIONS /api/v1/products` | 405 | `Allow: GET, HEAD, POST` (not a preflight) |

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

{"error":{"code":"validation_failed","fields":{"name":"failed on 'min'","price":"failed on 'required'"},"message":"invalid data","request_id":"req-3"}}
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

{"error":{"code":"method_not_allowed","message":"method not allowed","request_id":"req-11"}}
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

The server's JSON log (one line per request, the request ID matches the response) and when it is stopped with `SIGTERM`. Lines without `level` come from the logger middleware, lines with `level` from `slog`:

```text
{"time":"2026-12-18T09:58:54.232623944+07:00","level":"INFO","msg":"listening","addr":":18615"}
{"time":"2026-12-18T09:58:55+07:00","method":"POST","path":"/api/v1/products/","status":201,"latency":"     187.15µs","request_id":"req-1"}
{"time":"2026-12-18T09:58:55+07:00","method":"POST","path":"/api/v1/products/","status":201,"latency":"      90.27µs","request_id":"req-2"}
{"time":"2026-12-18T09:58:55+07:00","method":"POST","path":"/api/v1/products/","status":422,"latency":"     55.566µs","request_id":"req-3"}
{"time":"2026-12-18T09:58:55+07:00","method":"DELETE","path":"/api/v1/products/:id","status":204,"latency":"      8.356µs","request_id":"req-10"}
{"time":"2026-12-18T09:58:55.315494964+07:00","level":"INFO","msg":"shutting down"}
{"time":"2026-12-18T09:58:55.315577484+07:00","level":"INFO","msg":"bye"}
```

The server receives `SIGTERM`, writes `shutting down` and `bye`, and exits normally.

## What you can see in the output

- Every response, including 404 and 405, carries `X-Request-Id`, and the `request_id` in the error body equals the one in the header. That is why logs and user complaints can be matched.
- All errors have the same shape: `{"error": {"code", "message", "request_id", "fields"?}}`. A client needs only one parser.
- Validation errors use `422` with `fields`; broken JSON uses `400`. This split is explained in [Validation Error Handling](#validation--error-handling).
- A `500` message never contains the real error. The `TestPanicRecovered` test makes sure the panic text (`oops`) does not appear in the body.
- The `Content-Type` from `c.JSON` is `application/json` without `; charset=utf-8`.
- In the log, `path` holds the route pattern (`/api/v1/products/:id`), not the real URL. For 404, 405, and preflights that match no route, the value is `/` (the `app.Use` route that caught them).

## Next steps

- replace `memStore` with a database repository that satisfies `ProductStore` (see [Project Structure](#fiber--struktur-proyek));
- add authentication to the `v1` group with [JWT middleware](#jwt--middleware) and limit requests with [rate limit](#rate-limit--middleware);
- add a cache with [Caching](#caching--pengantar) for `List` and `Get`;
- memorize the syntax used in the [Cheat Sheet](#fiber--cheat-sheet).
