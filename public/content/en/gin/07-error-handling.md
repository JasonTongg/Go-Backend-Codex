A Gin handler does not return an `error`. Each handler has to write its own answer, so without rules the error code ends up scattered everywhere: one place does `c.JSON(500, gin.H{"error": err.Error()})`, another does `c.String(400, ...)`, and database messages can leak to the client. This chapter builds **one place** that turns every error into a uniform response.

All statuses and bodies in this chapter were measured with Gin v1.12.0 through `httptest`.

> **Before you start:** the examples in this chapter mention GORM and Redis. You do not need to know either yet, because this chapter only looks at the errors they return. It is enough to know two things: `gorm.ErrRecordNotFound` is the error GORM returns when the data you look for does not exist, and Redis is a cache, so if Redis fails, the request can still go on to the database. GORM is covered in stage 3 ([GORM](#gorm--ringkasan)), Redis in stage 4 ([Redis](#redis--setup)).

The error response shape used throughout this collection:

```json
{"error": {"code": "not_found", "message": "data not found"}}
```

`code` is for the client program to read, `message` is for humans.

## `c.Error` and `c.Errors`

**What it is for:** recording an error in the handler and leaving the response to a middleware, without writing `c.JSON(...)` at every place that can fail.

`c.Error(err)` adds the error to the request's `c.Errors` list. It does **not** write a response and does **not** stop the handler. So a `return` is still needed:

```go
router.GET("/products/:id", func(c *gin.Context) {
	product, err := findProduct(c.Param("id"))
	if err != nil {
		c.Error(err) // just record it
		return       // required, c.Error does not stop the function
	}
	c.JSON(http.StatusOK, product)
})
```

`c.Errors` is a list a middleware can read after `c.Next()`. With two recorded errors (`pertama`, and `kedua` given type `ErrorTypePublic` and meta `{"field":"name"}`):

| Expression | Result |
| --- | --- |
| `len(c.Errors)` | `2` |
| `c.Errors.Last()` | the `kedua` error |
| `c.Errors.Errors()` | `[pertama kedua]` |
| `c.Errors.ByType(gin.ErrorTypePublic)` | only `kedua` |
| `c.Errors.String()` | `Error #01: pertama`, `Error #02: kedua`, and a line `Meta: map[field:name]` |
| `c.Errors.JSON()` (2 errors) | `[{"error":"pertama"},{"error":"kedua","field":"name"}]` |
| `c.Errors.JSON()` (1 error) | a single object: `{"error":"hanya satu"}` |

Other measured facts:

- The shape of `c.Errors.JSON()` changes between an object (1 error) and an array (more than 1), so do not use it directly as the API response contract.
- `c.Error(nil)` **panics** with the message `err is nil`.
- `c.Error` returns a `*gin.Error` that wraps the original error and supports `errors.Is` and `errors.As`, so `errors.Is(c.Error(fmt.Errorf("w: %w", ErrNotFound)), ErrNotFound)` is `true`.
- Error types: `ErrorTypePrivate` (default), `ErrorTypePublic`, `ErrorTypeBind` (set by `c.Bind...` when it fails), and `ErrorTypeRender`. The type can be changed with `.SetType(...)`, and extra data is attached with `.SetMeta(...)`.
- `c.AbortWithError(418, err)` equals `AbortWithStatus(418)` plus `c.Error(err)`: the status is sent, the body is empty, and the error is recorded in `c.Errors`. Contrary to what one might expect, it does not write the error message to the client.

### Using `c.Errors`: log them all, answer once

**What it is for:** one request can hit more than one error. For example, Redis is down (a small error, the request still goes on to the database), and then the product is not in the database (a big error). Every error should be logged, but the client only needs one answer.

The handler records each error with `c.Error`. A small error does not stop the handler, while a big one is followed by `return`:

```go
router.GET("/products/:id", func(c *gin.Context) {
	id := c.Param("id")
	if err := readCache(id); err != nil {
		c.Error(err) // small error: the cache failed, carry on to the database
	}
	product, err := findProduct(id)
	if err != nil {
		c.Error(err) // big error: stop
		return
	}
	c.JSON(http.StatusOK, product)
})
```

The middleware reads `c.Errors` **after** `c.Next()`, that is, after the handler has finished:

```go
func ErrorMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. log EVERY error
		for _, e := range c.Errors {
			log.Printf("error di %s: %v", c.FullPath(), e.Err)
		}

		// 3. if the handler already wrote a response, or there is no error, we are done
		if c.Writer.Written() || len(c.Errors) == 0 {
			return
		}

		// 4. answer the client based on the LAST error
		last := c.Errors.Last()
		if errors.Is(last, ErrNotFound) {
			c.JSON(http.StatusNotFound, gin.H{"error": last.Error()})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
	}
}

router.Use(ErrorMiddleware())
```

Test data: Redis fails for products `2` and `3`, and product `3` is not in the database. (The program's messages are in Indonesian: `produk tidak ditemukan` means "product not found".)

| Request | Contents of `c.Errors` | Log | Response |
| --- | --- | --- | --- |
| `GET /products/1` | empty | none | `200 {"id":"1","name":"Kopi"}` |
| `GET /products/2` | `redis: connection refused` | 1 line | `200 {"id":"2","name":"Kopi"}` |
| `GET /products/3` | `redis: connection refused`, `produk tidak ditemukan` | 2 lines | `404 {"error":"produk tidak ditemukan"}` |

```anim
{
  "title": "GET /products/3: two errors recorded, the client gets one answer",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "Error Middleware"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "`GET /products/3`"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"id": "redis", "from": "h", "to": "h", "label": "c.Error: redis failed, go on"},
    {"id": "nf", "from": "h", "to": "h", "label": "c.Error: not found, return"},
    {"from": "h", "to": "mw", "label": "back", "dashed": true},
    {"id": "log", "from": "mw", "to": "mw", "label": "log 2 errors"},
    {"id": "last", "from": "mw", "to": "mw", "label": "`c.Errors.Last()`"},
    {"from": "mw", "to": "client", "label": "`404`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "The `GET /products/3` request enters `ErrorMiddleware`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Step 1: the middleware calls `c.Next()`, so the handler runs first."},
    {"nodes": ["h"], "edges": ["redis"], "text": "Redis fails: the handler records `redis: connection refused` with `c.Error`, then carries on to the database."},
    {"nodes": ["h"], "edges": ["nf"], "text": "Product 3 does not exist: the handler records `produk tidak ditemukan` with `c.Error`, then `return`s."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "2 errors"}, "text": "The handler finishes without writing a response; control returns to the middleware after `c.Next()`."},
    {"nodes": ["mw"], "edges": ["log"], "text": "Step 2: the middleware logs both errors through `range c.Errors`."},
    {"nodes": ["mw"], "edges": ["last"], "text": "Step 3 does not stop, because no response was written and there are errors; step 4 uses the last error, `c.Errors.Last()`."},
    {"nodes": ["client"], "edges": ["mw>client"], "token": {"edge": "mw>client", "label": "404"}, "text": "`errors.Is(last, ErrNotFound)` matches, so the client gets only one answer: `404 {\"error\":\"produk tidak ditemukan\"}`."}
  ]
}
```

Three things to notice in that table:

- **Product `2` still gets 200.** The cache error is logged, but the handler already wrote its own response, so step 3 stops the middleware before it writes anything.
- **Product `3` has two errors.** Both are logged through `range c.Errors`, but the client gets only one answer from `c.Errors.Last()`, the error that made the handler stop.
- **`errors.Is` works directly on a `*gin.Error`**, because `*gin.Error` wraps the original error.

### Choosing errors for the client with `ByType`

**What it is for:** separating messages that are safe to show the client from technical messages that belong only in the log, such as messages from the database.

Mark errors the client may see with `.SetType(gin.ErrorTypePublic)`. Errors without a mark have the type `ErrorTypePrivate`:

```go
router.Use(func(c *gin.Context) {
	c.Next()
	if len(c.Errors) == 0 {
		return
	}
	for _, e := range c.Errors.ByType(gin.ErrorTypePrivate) {
		log.Printf("private: %v", e.Err) // technical messages go to the log only
	}
	c.JSON(http.StatusBadRequest, gin.H{"errors": c.Errors.ByType(gin.ErrorTypePublic).Errors()})
})

router.POST("/register", func(c *gin.Context) {
	c.Error(errors.New("email sudah dipakai")).SetType(gin.ErrorTypePublic)    // "email already taken"
	c.Error(errors.New("username terlalu pendek")).SetType(gin.ErrorTypePublic) // "username too short"
	c.Error(errors.New(`pq: duplicate key value violates unique constraint "users_email_key"`)) // private
})
```

| What was measured | Result |
| --- | --- |
| Response | `400 {"errors":["email sudah dipakai","username terlalu pendek"]}` |
| Log | `private: pq: duplicate key value violates unique constraint "users_email_key"` |

The PostgreSQL message never reaches the client. In a real project, the cleaner pattern is your own error type (`AppError`) as in the next section, plus one central middleware that maps it to a status code.

## Domain errors and `AppError`

**What it is for:** services and repositories know nothing about HTTP. They return plain errors ("not found", "already exists"), and the HTTP layer decides whether that becomes `404` or `409`.

### The problem

A user requests `GET /products/99`, but product 99 does not exist:

```anim
{
  "title": "The problem: product 99 does not exist, who decides on 404?",
  "layout": "flow",
  "nodes": [
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "db"},
    {"from": "db", "to": "repo", "label": "no rows", "dashed": true},
    {"from": "repo", "to": "svc", "label": "error", "dashed": true},
    {"from": "svc", "to": "h", "label": "error", "dashed": true}
  ],
  "steps": [
    {"nodes": ["h"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "id 99"}, "text": "The user asks for `GET /products/99`; the handler calls the service."},
    {"nodes": ["svc"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "id 99"}, "text": "The service calls the repository."},
    {"nodes": ["repo"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "query"}, "text": "The repository asks the database."},
    {"nodes": ["db"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "empty"}, "text": "The database answers \"no rows\": product 99 does not exist."},
    {"nodes": ["repo"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "The repository must not write `c.JSON(404, ...)`, because its only job is the database; it just returns an error."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "err"}, "text": "The error reaches the HTTP layer, and that is where \"this means 404\" is decided, not \"the database is down\"."}
  ]
}
```

The repository knows the data is missing, but the repository **must not** write `c.JSON(404, ...)`. Its only job is the database. So the repository just **returns an error**, and the HTTP layer decides "this means 404".

The question is: how does the HTTP layer know the error means "not found" and not "the database is down"? There are two ways: **sentinel errors** and **`AppError`**.

### Way 1: sentinel errors, errors with a name

A sentinel is an error with a **fixed name**, created once with `errors.New`:

```go
var ErrNotFound = errors.New("not found")
```

The repository returns it, and the HTTP layer **recognizes** it with `errors.Is`:

```go
if errors.Is(err, ErrNotFound) {
	// answer 404
}
```

A sentinel is like **a label on a box**: the repository sticks on a "NOT FOUND" label, and the HTTP layer reads the label.

To add details, wrap it with `%w`. The message gets longer, but the label is still inside:

| How the error is made | `errors.Is(err, ErrNotFound)` |
| --- | --- |
| `return ErrNotFound` | `true` |
| `fmt.Errorf("find product %d: %w", id, ErrNotFound)` | `true`, the label is wrapped along |
| `fmt.Errorf("find product %d: %v", id, ErrNotFound)` | `false`, only the text is copied |
| `errors.New("not found")` (a new error with the same text) | `false`, it is a different object |

### Way 2: `AppError`, an error that carries its own status

A sentinel is only a label, so the HTTP layer still needs a list of "this label means that status". `AppError` is an error that **already carries its own answer**: status, code, and message.

```go
type AppError struct {
	Status  int    // HTTP status, for example 409
	Code    string // code for client programs, for example "email_taken"
	Message string // message for humans
	Err     error  // the original cause, for the log only
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code
}

func (e *AppError) Unwrap() error { return e.Err }
```

- `Error()` is required. Without it, Go does not treat `AppError` as an `error`, and it cannot be returned from a function that returns `error`.
- `Unwrap()` lets `errors.Is` and `errors.As` see the error inside `Err`.

The HTTP layer reads it with `errors.As`, which means: "is this error (or anything it wraps) a `*AppError`? If so, give me its contents."

```go
var appErr *AppError
if errors.As(err, &appErr) {
	// answer with appErr.Status, appErr.Code, appErr.Message
}
```

If a sentinel is a label, an `AppError` is **a full letter**: "status 409, code `email_taken`, message: email already registered".

### Which one to use?

| | Sentinel (`ErrNotFound`) | `AppError` |
| --- | --- | --- |
| Contents | only a label | status, code, and message |
| How to recognize | `errors.Is` | `errors.As` |
| Good for | common errors from the repository or service: not found, already exists | business rules with their own code and message, such as `email_taken` or `stock_empty` |
| Knows about HTTP? | no | yes, it carries a status |

If one error matches both (for example an `AppError` that wraps `ErrConflict`), `AppError` wins. The order is in the mapping table in the next section.

### Where they are defined and where they are used

In a project with handler, service, and repository layers, errors are **defined at the bottom**, **created** in the repository and service, and **read** in one middleware:

```text
internal/
├── model/
│   └── errors.go        ← 1. sentinel definitions (errors.New)
├── apperror/
│   └── apperror.go      ← 2. the AppError type
├── repository/
│   └── product.go       ← 3. creates ErrNotFound
├── service/
│   └── user.go          ← 4. passes errors on or creates an AppError
├── handler/
│   └── product.go       ← 5. just c.Error(err); return
└── middleware/
    └── error.go         ← 6. reads the error and writes JSON
```

**1. `internal/model/errors.go`**: the sentinel definitions. Every layer may import `model`, so they all use the exact same `ErrNotFound`.

```go
package model

import "errors"

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("conflict")
)
```

**2. `internal/apperror/apperror.go`**: the `AppError` definition (with `Error()` and `Unwrap()` as above), plus a helper so the service does not have to write a long struct. It is a separate package so the service and the middleware can both import it without depending on each other.

```go
package apperror

type AppError struct {
	Status  int
	Code    string
	Message string
	Err     error
}

// Error() and Unwrap() as above

func New(status int, code, message string) *AppError {
	return &AppError{Status: status, Code: code, Message: message}
}
```

**3. `internal/repository/product.go`**: replaces GORM's error with our own, so the layers above do not need to know about GORM.

```go
func (r *ProductRepository) FindByID(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return p, model.ErrNotFound // GORM's error replaced by ours
	}
	return p, err // other errors (such as a lost connection) are passed on as they are
}
```

**4. `internal/service/user.go`**: passes on errors from the repository, or creates an `AppError` for a business rule.

```go
func (s *UserService) Register(ctx context.Context, email string) error {
	exists, err := s.repo.EmailExists(ctx, email)
	if err != nil {
		return err // database error: just pass it on
	}
	if exists {
		return apperror.New(http.StatusConflict, "email_taken", "email sudah terdaftar")
	}
	// ... save the user
	return nil
}

func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, error) {
	return s.repo.FindByID(ctx, id) // model.ErrNotFound is passed on as it is
}
```

**5. `internal/handler/product.go`**: the handler does not need to know whether the error is a 404 or a 500.

```go
func (h *ProductHandler) Get(c *gin.Context) {
	id, _ := strconv.ParseInt(c.Param("id"), 10, 64)
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		c.Error(err) // just record it
		return
	}
	c.JSON(http.StatusOK, p)
}
```

**6. `internal/middleware/error.go`**: the one place that turns errors into responses. The short version:

```go
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
		err := c.Errors.Last().Err

		var appErr *apperror.AppError
		switch {
		case errors.As(err, &appErr): // AppError: already carries its own status
			c.JSON(appErr.Status, gin.H{"error": gin.H{"code": appErr.Code, "message": appErr.Message}})
		case errors.Is(err, model.ErrNotFound): // sentinel
			c.JSON(http.StatusNotFound, gin.H{"error": gin.H{"code": "not_found", "message": "data tidak ditemukan"}})
		default: // anything else: details go to the log only
			log.Println("internal error:", err)
			c.JSON(http.StatusInternalServerError, gin.H{"error": gin.H{"code": "internal", "message": "something went wrong"}})
		}
	}
}
```

The full version, with `ErrConflict`, timeouts, binding errors, and `slog` logging, is in the next section. The examples there are written in a single `package main` file to keep them short, so the names are `AppError` and `ErrNotFound`. In a layered project they become `apperror.AppError` and `model.ErrNotFound`.

Who imports whom:

| Package | Imports | Job regarding errors |
| --- | --- | --- |
| `model` | `errors` | **defines** sentinels |
| `apperror` | (nothing) | **defines** `AppError` |
| `repository` | `model` | **creates** `model.ErrNotFound` from GORM's error |
| `service` | `model`, `apperror` | **passes on** errors, or **creates** an `AppError` |
| `handler` | `service` | **records** with `c.Error(err)` |
| `middleware` | `model`, `apperror` | **reads** the error and writes JSON |

`model` and `apperror` import no other package of the project, so an *import cycle* cannot happen.

```anim
{
  "title": "The error path of GET /products/99: from GORM to ErrorHandler, then 404",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "db", "label": "GORM", "sub": "`First`"},
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "eh", "label": "ErrorHandler", "sub": "middleware"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "db", "to": "repo", "label": "`gorm.ErrRecordNotFound`"},
    {"from": "repo", "to": "svc", "label": "`model.ErrNotFound`"},
    {"from": "svc", "to": "h", "label": "`return err`"},
    {"from": "h", "to": "eh", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "client", "label": "404"}
  ],
  "steps": [
    {"nodes": ["db", "repo"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "err"}, "text": "Product 99 does not exist, so GORM's `First` returns `gorm.ErrRecordNotFound` to the repository."},
    {"nodes": ["repo"], "text": "The repository swaps the GORM error for our own error, `model.ErrNotFound`, so the layers above need not know GORM."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "The repository returns `model.ErrNotFound` to the service."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "err"}, "text": "The service passes that error on as it is to the handler."},
    {"nodes": ["h", "eh"], "edges": ["h>eh"], "token": {"edge": "h>eh", "label": "err"}, "text": "The handler does not need to know whether this is 404 or 500; it just does `c.Error(err)` and `return`."},
    {"nodes": ["eh"], "text": "`ErrorHandler` reads the last error in `c.Errors`, and `errors.Is(err, model.ErrNotFound)` matches."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "404"}, "text": "The client receives `404` with the body `{\"error\":{\"code\":\"not_found\",\"message\":\"data tidak ditemukan\"}}`."}
  ]
}
```

Test results with the layout above (a fake repository that mimics GORM's `First`: only product `1` exists, and the email `budi@mail.com` is already registered; the program's messages are in Indonesian, `data tidak ditemukan` means "data not found" and `email sudah terdaftar` means "email already registered"):

| Request | Error path | Status | Body |
| --- | --- | --- | --- |
| `GET /products/1` | no error | 200 | `{"id":1,"name":"Kopi"}` |
| `GET /products/99` | repository: `gorm.ErrRecordNotFound` → `model.ErrNotFound` → middleware `errors.Is` | 404 | `{"error":{"code":"not_found","message":"data tidak ditemukan"}}` |
| `POST /register` `email=budi@mail.com` | service: `apperror.New(409, ...)` → middleware `errors.As` | 409 | `{"error":{"code":"email_taken","message":"email sudah terdaftar"}}` |
| `POST /register` `email=ani@mail.com` | no error | 201 | `{"status":"ok"}` |
| `GET /products/1` while the database is down | repository: connection error passed on → middleware `default` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

In the last row, the original message `dial tcp 127.0.0.1:5432: connect: connection refused` appears only in the log and is never sent to the client.

## A central error middleware

**What it is for:** one function that decides the answer for every error. Changing the error response format takes one place only.

This middleware runs **after** the handler (`c.Next()` first), reads `c.Errors`, then writes the response:

```go
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gin-gonic/gin"
)

type errBody struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()

		if len(c.Errors) == 0 || c.Writer.Written() {
			return // no error, or the handler already answered itself
		}
		last := c.Errors.Last()
		status, body := toResponse(last)
		if status >= 500 {
			// the original error only goes to the log, never to the client
			log.Error("request failed",
				"method", c.Request.Method, "path", c.Request.URL.Path, "error", last.Err)
		}
		c.AbortWithStatusJSON(status, gin.H{"error": body})
	}
}

func toResponse(ge *gin.Error) (int, errBody) {
	err := ge.Err
	var appErr *AppError
	switch {
	case errors.As(err, &appErr):
		return appErr.Status, errBody{appErr.Code, appErr.Message}
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound, errBody{"not_found", "data not found"}
	case errors.Is(err, ErrConflict):
		return http.StatusConflict, errBody{"conflict", "data already exists"}
	case errors.Is(err, context.DeadlineExceeded):
		return http.StatusGatewayTimeout, errBody{"timeout", "the server took too long to answer"}
	case ge.IsType(gin.ErrorTypeBind):
		return http.StatusBadRequest, errBody{"invalid_request", "the request body is invalid"}
	default:
		return http.StatusInternalServerError, errBody{"internal", "internal server error"}
	}
}
```

(`AppError`, `ErrNotFound`, and `ErrConflict` are from the previous section.) The mapping rules, from top to bottom, **the first match wins**:

| Error | Status | `code` |
| --- | --- | --- |
| `*AppError` | that error's `Status` | that error's `Code` |
| wraps `ErrNotFound` | 404 | `not_found` |
| wraps `ErrConflict` | 409 | `conflict` |
| wraps `context.DeadlineExceeded` | 504 | `timeout` |
| of type `ErrorTypeBind` | 400 | `invalid_request` |
| anything else | 500 | `internal` |

The `default` branch is the safety net: an unknown error (for example a database driver message) always becomes a `500` with a generic message. We never write `err.Error()` to the response.

```anim
{
  "title": "toResponse: read from the top, the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "`c.Errors.Last()`", "sub": "the last error"},
    {"id": "app", "label": "`*AppError`?", "kind": "decision"},
    {"id": "appS", "label": "that error's `Status`", "sub": "that error's `Code`", "kind": "end"},
    {"id": "nf", "label": "wraps `ErrNotFound`?", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "cf", "label": "wraps `ErrConflict`?", "kind": "decision"},
    {"id": "s409", "label": "409", "sub": "`conflict`", "kind": "end"},
    {"id": "dl", "label": "wraps `DeadlineExceeded`?", "kind": "decision"},
    {"id": "s504", "label": "504", "sub": "`timeout`", "kind": "end"},
    {"id": "bind", "label": "of type `ErrorTypeBind`?", "kind": "decision"},
    {"id": "s400", "label": "400", "sub": "`invalid_request`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`", "kind": "end"}
  ],
  "edges": [
    {"from": "err", "to": "app"},
    {"from": "app", "to": "appS", "label": "yes", "beside": true},
    {"from": "app", "to": "nf", "label": "no"},
    {"from": "nf", "to": "s404", "label": "yes", "beside": true},
    {"from": "nf", "to": "cf", "label": "no"},
    {"from": "cf", "to": "s409", "label": "yes", "beside": true},
    {"from": "cf", "to": "dl", "label": "no"},
    {"from": "dl", "to": "s504", "label": "yes", "beside": true},
    {"from": "dl", "to": "bind", "label": "no"},
    {"from": "bind", "to": "s400", "label": "yes", "beside": true},
    {"from": "bind", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["err", "app"], "edges": ["err>app"], "token": {"edge": "err>app", "label": "err"}, "text": "`ErrorHandler` passes the last error in `c.Errors` to `toResponse`; the rules are read from top to bottom, and the first match wins."},
    {"nodes": ["app", "appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`*AppError`: the status and `code` come from that error itself. An `AppError` that wraps `ErrConflict` also stops here, so the `AppError` wins."},
    {"nodes": ["nf", "s404"], "edges": ["app>nf", "nf>s404"], "token": {"edge": "app>nf", "label": "err"}, "text": "Not an `AppError`, but it wraps `ErrNotFound`: `404` with code `not_found`."},
    {"nodes": ["cf", "s409"], "edges": ["nf>cf", "cf>s409"], "token": {"edge": "nf>cf", "label": "err"}, "text": "Wraps `ErrConflict`: `409` with code `conflict`."},
    {"nodes": ["dl", "s504"], "edges": ["cf>dl", "dl>s504"], "token": {"edge": "cf>dl", "label": "err"}, "text": "Wraps `context.DeadlineExceeded`: `504` with code `timeout`."},
    {"nodes": ["bind", "s400"], "edges": ["dl>bind", "bind>s400"], "token": {"edge": "dl>bind", "label": "err"}, "text": "Of type `ErrorTypeBind`: `400` with code `invalid_request`."},
    {"nodes": ["s500"], "edges": ["bind>s500"], "token": {"edge": "bind>s500", "label": "500"}, "text": "Nothing matched: the `default` branch is the safety net, an unknown error always becomes `500` with a generic message."}
  ]
}
```

`errors.As` and `errors.Is` can find the original error even when it has been wrapped in several layers (`fmt.Errorf("...: %w", err)`) and even after `c.Error` wraps it in a `*gin.Error`.

Installation and the handlers that use it:

```go
router := gin.New()
router.Use(ErrorHandler(log), gin.CustomRecovery(func(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered)) // becomes a 500 through ErrorHandler
	c.Abort()
}))

router.GET("/products/:id", func(c *gin.Context) {
	if err := find(c.Param("id")); err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"id": c.Param("id")})
})

router.POST("/products", func(c *gin.Context) {
	var req struct {
		Name string `json:"name"`
	}
	if err := c.ShouldBindJSON(&req); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	// ...
})
```

`ErrorHandler` is installed **before** Recovery, so Recovery sits inside it: on a panic, Recovery catches it and records an error, then `ErrorHandler` writes the response.

```anim
{
  "title": "A panic in the handler: Recovery catches it, ErrorHandler answers",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "rec", "label": "Recovery"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "eh"},
    {"from": "eh", "to": "rec", "label": "`c.Next()`"},
    {"from": "rec", "to": "h"},
    {"from": "h", "to": "rec", "label": "panic", "dashed": true},
    {"from": "rec", "to": "eh", "label": "`c.Error`", "dashed": true},
    {"from": "eh", "to": "client", "label": "500"}
  ],
  "steps": [
    {"nodes": ["eh"], "edges": ["client>eh"], "token": {"edge": "client>eh", "label": "request"}, "text": "`ErrorHandler` is installed first, so it is the outer layer: the request reaches it first."},
    {"nodes": ["rec"], "edges": ["eh>rec"], "token": {"edge": "eh>rec", "label": "request"}, "text": "`ErrorHandler` calls `c.Next()`; Recovery sits inside it."},
    {"nodes": ["h"], "edges": ["rec>h"], "token": {"edge": "rec>h", "label": "request"}, "text": "The handler runs, then panics on a nil map."},
    {"nodes": ["rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "Recovery catches the panic and records it as an error with `c.Error(fmt.Errorf(\"panic: %v\", recovered))`, then `c.Abort()`."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "Back in `ErrorHandler`, after `c.Next()`: the error is read and becomes a 500."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "500"}, "text": "The client receives `500 {\"error\":{\"code\":\"internal\",\"message\":\"internal server error\"}}`, and the log contains `panic: assignment to entry in nil map`."}
  ]
}
```

Results of the experiment (the `find` function returns an error depending on the id):

| Request | Recorded error | Status | Body |
| --- | --- | --- | --- |
| `GET /products/7` | (none) | 200 | `{"id":"7"}` |
| `GET /products/0` | wrapped `ErrNotFound` | 404 | `{"error":{"code":"not_found","message":"data not found"}}` |
| `GET /products/db` | `pq: password authentication failed...` | 500 | `{"error":{"code":"internal","message":"internal server error"}}` |
| `POST /products` `{"name":"dup"}` | wrapped `ErrConflict` | 409 | `{"error":{"code":"conflict","message":"data already exists"}}` |
| `POST /products` `{"name":"teapot"}` | `*AppError` 422 (wrapping `ErrConflict`) | 422 | `{"error":{"code":"teapot","message":"the name must not be teapot"}}` |
| `POST /products` `{bad` | JSON error, `ErrorTypeBind` | 400 | `{"error":{"code":"invalid_request","message":"the request body is invalid"}}` |
| `GET /timeout` | wrapped `DeadlineExceeded` | 504 | `{"error":{"code":"timeout","message":"the server took too long to answer"}}` |

The `GET /products/db` row shows the point of this chapter: the real database message (which contains a user name) only goes to the log:

```text
level=ERROR msg="request failed" method=GET path=/products/db error="pq: password authentication failed for user \"app\""
```

The client only receives `internal server error`. The `teapot` row shows `AppError` winning over the sentinel it wraps.

## Panics and errors

**What it is for:** telling **expected** failures (data missing, wrong input) apart from **bugs** (nil map, index out of range), because they are handled differently.

| | Error | Panic |
| --- | --- | --- |
| Example | product missing, email already used | `m["a"] = 1` on a nil map |
| Recorded with | `c.Error(err)` | not needed, `Recovery` catches it |
| Status | by error kind (4xx) | 500 |
| Reported to the client | a safe message we wrote | a generic message |
| In the log | only if 5xx | always, with the stack trace |

Do not use `panic` for normal flow. Recovery is a safety net for bugs, not a way to return errors. With the `Recovery` above, a handler that panics on a nil map produces `500 {"error":{"code":"internal","message":"internal server error"}}`, and the log contains `panic: assignment to entry in nil map`.

## 404 and 405 in JSON

**What it is for:** API clients expect JSON in every case, including when the address is wrong. A plain text `404 page not found` breaks their parsers.

Gin's default answers with plain text. Replace it with handlers that use the same error path:

```go
router.HandleMethodNotAllowed = true // without this, 405 never appears (it becomes 404)

router.NoRoute(func(c *gin.Context) {
	c.Error(&AppError{Status: 404, Code: "route_not_found", Message: "route does not exist"})
})
router.NoMethod(func(c *gin.Context) {
	c.Error(&AppError{Status: 405, Code: "method_not_allowed", Message: "method not allowed"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route does not exist"}}` |
| `DELETE /products` (only `POST` exists) | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}`, header `Allow: POST` |

Gin fills the `Allow` header automatically. `NoRoute` and `NoMethod` run the global middleware, including `ErrorHandler`, which is why `c.Error` is enough. The details of 404 vs 405 are in the [Routing chapter](#gin--routing).

## Input errors: 400 and 422

Mistakes in the client's input (the body is not JSON, a field is missing, an email is invalid) are a kind of error of their own and have their own chapter. In this chapter we only map any bind error to `400 invalid_request` (`ErrorTypeBind`). To tell `400` (broken body) from `422` (content breaks the rules) with a message per field, see [Validation: Error Handling](#gin-validation--error-handling). The two chapters can be combined: add one branch in `toResponse` that calls `errors.As` for `validator.ValidationErrors`.

## Rules of thumb

- Handler: `c.Error(err)` then `return`. Never write `err.Error()` to the client.
- Services and repositories: return plain errors, wrapped with `%w` and context.
- One global `ErrorHandler` that maps errors to statuses and writes the log for 5xx.
- The default is always `500` with a generic message.
- Recovery innermost, under `ErrorHandler`, and `NoRoute`/`NoMethod` use the same path.

Next: [Uploads, Files & Static](#gin--file-static).
