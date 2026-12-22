A Gin handler does not return an `error`. Each handler has to write its own answer, so without rules the error code ends up scattered everywhere: one place does `c.JSON(500, gin.H{"error": err.Error()})`, another does `c.String(400, ...)`, and database messages can leak to the client. This chapter builds **one place** that turns every error into a uniform response.

All statuses and bodies in this chapter were measured with Gin v1.12.0 through `httptest`.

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

**What it is for:** services and repositories do not know what HTTP is. They return plain errors ("not found", "already exists"), and the HTTP layer decides that these become `404` or `409`.

Two ways to express an error that can be recognized:

```go
package main

import "errors"

// 1. Sentinel errors: created in the service/repository, wrapped with %w.
var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("conflict")
)

// 2. AppError: an error that already knows its status and code.
type AppError struct {
	Status  int
	Code    string
	Message string
	Err     error // the original cause, for the log only
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code
}

func (e *AppError) Unwrap() error { return e.Err }
```

Sentinels are used in the lower layers with extra context: `fmt.Errorf("find product %s: %w", id, ErrNotFound)`. `AppError` is used for specific cases in the HTTP layer, for example a rule that only applies to one endpoint. When a custom status is needed, `AppError` wins over a sentinel (see the order in the mapping table below).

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
