A Fiber handler **returns an `error`**. That is a big advantage over frameworks where every handler has to write its own answer: a handler only needs `return err`, and one central function (`ErrorHandler`) decides the answer. But Fiber's default writes the **error message as is** to the client, so without your own `ErrorHandler`, database messages can leak. This chapter builds **one place** that turns every error into a uniform response.

All statuses and bodies in this chapter were measured with Fiber v2.52.9 through `app.Test(...)`.

The shape of the error response used throughout this collection:

```json
{"error": {"code": "not_found", "message": "data not found"}}
```

`code` is for client programs to read, `message` is for humans.

## The default `ErrorHandler`

**What it is for:** knowing exactly what the client sees when we have configured nothing, so we know what to replace.

A handler returns an error, and Fiber calls the `ErrorHandler` at the end of the chain. The default (`fiber.DefaultErrorHandler`) takes the status from a `*fiber.Error` (if there is one), uses `500` for any other error, then writes `err.Error()` as plain text. Experiment results without our own `ErrorHandler`:

| The handler returns | Status | Body (`text/plain`) |
| --- | --- | --- |
| `errors.New("pq: password authentication failed for user \"app\"")` | 500 | `pq: password authentication failed for user "app"` |
| `fiber.NewError(409, "already exists")` | 409 | `already exists` |
| `fiber.NewError(418)` (no message) | 418 | `I'm a teapot` |
| `fiber.ErrNotFound` | 404 | `Not Found` |
| `fmt.Errorf("layer: %w", fiber.ErrBadRequest)` | 400 | `layer: Bad Request` |
| `c.BodyParser` on the body `{bad` | 500 | `invalid character 'b' looking for beginning of object key string` |
| `c.BodyParser` on the body `{"name":5}` | 500 | `json: cannot unmarshal number into Go struct field .name of type string` |
| `c.BodyParser` on an empty body | 422 | `Unprocessable Entity` |
| `GET /zzz` (no route) | 404 | `Cannot GET /zzz` |
| `DELETE /fe` (only `GET` exists) | 405 | `Method Not Allowed`, header `Allow: GET, HEAD` |

Three things to note from that table:

- **Internal messages leak to the client.** The first row shows a database driver message (including the user name) sent as is.
- **Broken JSON from the client produces `500`**, not `400`, because `*json.SyntaxError` is not a `*fiber.Error`. That is the client's fault, so we must map it to `400` ourselves.
- **Wrapped errors are still recognised.** `fmt.Errorf("...: %w", fiber.ErrBadRequest)` still produces `400`, because Fiber uses `errors.As`. But the message carries the wrapping text along.

A handler that has already written part of a response and then returns an error is also safe: the experiment `c.Status(200).SendString("partial")` followed by `return errors.New("failed")` produces `500` with the body `failed`. The body that was written earlier is replaced.

## `*fiber.Error`

**What it is for:** stopping a handler with a given HTTP status without writing `c.Status(...).JSON(...)` at every failure point.

`fiber.NewError(code, message...)` creates a `*fiber.Error` holding a `Code` and a `Message`. Fiber also provides ready-made variables for all the common statuses: `fiber.ErrBadRequest`, `fiber.ErrUnauthorized`, `fiber.ErrForbidden`, `fiber.ErrNotFound`, `fiber.ErrRequestTimeout`, and so on (their message is the standard text for that status). Without a message, `NewError` uses the standard text (`418` becomes `I'm a teapot`).

```go
app.Get("/products/:id", func(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "id must be a number")
	}
	return c.JSON(fiber.Map{"id": id})
})
```

The handler then **returns** the error and does not write the response itself. There is no `c.Error()` like in other frameworks, and no separate `return` is needed afterwards: `return fiber.NewError(...)` already ends the function.

## Domain errors and `AppError`

**What it is for:** services and repositories do not know what HTTP is. They return plain errors ("not found", "already exists"), and the HTTP layer decides that these become `404` or `409`.

Two ways to express an error that can be recognised:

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
	Err     error // the original cause, for logs only
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code
}

func (e *AppError) Unwrap() error { return e.Err }
```

A sentinel is used in the lower layers with extra context: `fmt.Errorf("find product %s: %w", id, ErrNotFound)`. `AppError` is used for cases specific to the HTTP layer, for example a rule that only applies to a certain endpoint. If you need a specific status, `AppError` wins over a sentinel (see the order in the mapping table below).

## A central `ErrorHandler`

**What it is for:** one function that decides the answer for every error. Changing the format of error responses takes a change in only one place.

The `ErrorHandler` is attached through `fiber.Config`, so it **applies to the whole application**: handlers, middleware, and the 404/405 errors created by Fiber itself. Here `NewErrorHandler` returns a `fiber.ErrorHandler` (a function `func(c *fiber.Ctx, err error) error`) so that it can accept a logger:

```go
package main

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gofiber/fiber/v2"
)

type errBody struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

func NewErrorHandler(log *slog.Logger) fiber.ErrorHandler {
	return func(c *fiber.Ctx, err error) error {
		status, body := toResponse(err)
		if status >= 500 {
			// the original error only goes to the log, never to the client
			log.Error("request failed",
				"method", c.Method(), "path", c.Path(), "error", err)
		}
		return c.Status(status).JSON(fiber.Map{"error": body})
	}
}

func toResponse(err error) (int, errBody) {
	var appErr *AppError
	var fe *fiber.Error
	var syntaxErr *json.SyntaxError
	var typeErr *json.UnmarshalTypeError
	switch {
	case errors.As(err, &appErr):
		return appErr.Status, errBody{appErr.Code, appErr.Message}
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound, errBody{"not_found", "data not found"}
	case errors.Is(err, ErrConflict):
		return http.StatusConflict, errBody{"conflict", "data already exists"}
	case errors.Is(err, context.DeadlineExceeded):
		return http.StatusGatewayTimeout, errBody{"timeout", "the server took too long to answer"}
	case errors.As(err, &syntaxErr), errors.As(err, &typeErr):
		return http.StatusBadRequest, errBody{"invalid_request", "invalid request body"}
	case errors.As(err, &fe) && fe.Code < 500:
		return fe.Code, errBody{codeOf(fe.Code), fe.Message}
	default:
		return http.StatusInternalServerError, errBody{"internal", "internal server error"}
	}
}

func codeOf(status int) string {
	switch status {
	case http.StatusBadRequest:
		return "bad_request"
	case http.StatusNotFound:
		return "not_found"
	case http.StatusMethodNotAllowed:
		return "method_not_allowed"
	case http.StatusRequestEntityTooLarge:
		return "payload_too_large"
	case http.StatusUnprocessableEntity:
		return "unprocessable_entity"
	default:
		return "client_error"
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
| `*json.SyntaxError` or `*json.UnmarshalTypeError` (broken JSON body) | 400 | `invalid_request` |
| `*fiber.Error` with a code below 500 | that error's code | per `codeOf` |
| anything else | 500 | `internal` |

The `default` branch is the safety net: an unknown error (for example a database driver message) always becomes `500` with a generic message. We never write `err.Error()` into the response. A `*fiber.Error` with a `5xx` code also falls into `default`, so its message does not leak. If you want to delegate unknown errors to Fiber's default, call `return fiber.DefaultErrorHandler(c, err)` in that branch, but that returns the original message.

```anim
{
  "title": "toResponse: read from the top, the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "`err`", "sub": "from a handler, a middleware, or Fiber"},
    {"id": "app", "label": "`*AppError`?", "kind": "decision"},
    {"id": "appS", "label": "that error's `Status`", "sub": "that error's `Code`", "kind": "end"},
    {"id": "nf", "label": "wraps `ErrNotFound`?", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "cf", "label": "wraps `ErrConflict`?", "kind": "decision"},
    {"id": "s409", "label": "409", "sub": "`conflict`", "kind": "end"},
    {"id": "dl", "label": "wraps `DeadlineExceeded`?", "kind": "decision"},
    {"id": "s504", "label": "504", "sub": "`timeout`", "kind": "end"},
    {"id": "js", "label": "broken JSON body?", "sub": "`SyntaxError` or `UnmarshalTypeError`", "kind": "decision"},
    {"id": "s400", "label": "400", "sub": "`invalid_request`", "kind": "end"},
    {"id": "fe", "label": "`*fiber.Error` below 500?", "kind": "decision"},
    {"id": "feS", "label": "that error's code", "sub": "code from `codeOf`", "kind": "end"},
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
    {"from": "dl", "to": "js", "label": "no"},
    {"from": "js", "to": "s400", "label": "yes", "beside": true},
    {"from": "js", "to": "fe", "label": "no"},
    {"from": "fe", "to": "feS", "label": "yes", "beside": true},
    {"from": "fe", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["err", "app"], "edges": ["err>app"], "token": {"edge": "err>app", "label": "err"}, "text": "`ErrorHandler` passes the error to `toResponse`; the rules are read from top to bottom, and the first match wins."},
    {"nodes": ["app", "appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`*AppError`: the status and `code` come from that error itself."},
    {"nodes": ["nf", "s404"], "edges": ["app>nf", "nf>s404"], "token": {"edge": "app>nf", "label": "err"}, "text": "Wraps `ErrNotFound`: `404` with code `not_found`."},
    {"nodes": ["cf", "s409"], "edges": ["nf>cf", "cf>s409"], "token": {"edge": "nf>cf", "label": "err"}, "text": "Wraps `ErrConflict`: `409` with code `conflict`."},
    {"nodes": ["dl", "s504"], "edges": ["cf>dl", "dl>s504"], "token": {"edge": "cf>dl", "label": "err"}, "text": "Wraps `context.DeadlineExceeded`: `504` with code `timeout`."},
    {"nodes": ["js", "s400"], "edges": ["dl>js", "js>s400"], "token": {"edge": "dl>js", "label": "err"}, "text": "`*json.SyntaxError` or `*json.UnmarshalTypeError` (a broken JSON body): `400` with code `invalid_request`."},
    {"nodes": ["fe", "feS"], "edges": ["js>fe", "fe>feS"], "token": {"edge": "js>fe", "label": "err"}, "text": "A `*fiber.Error` with a code below 500 (for example Fiber's own 404 and 405): that error's code, with the code from `codeOf`."},
    {"nodes": ["s500"], "edges": ["fe>s500"], "token": {"edge": "fe>s500", "label": "500"}, "text": "Anything else, including a `*fiber.Error` with a `5xx` code: the `default` branch answers `500` with a generic message, so the original message does not leak."}
  ]
}
```

`errors.As` and `errors.Is` can find the original error even when it has been wrapped in many layers (`fmt.Errorf("...: %w", err)`).

Wiring and the routes that use it:

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"log"
	"log/slog"
	"os"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

func find(id string) error {
	switch id {
	case "0":
		return fmt.Errorf("find product %s: %w", id, ErrNotFound)
	case "db":
		return fmt.Errorf("query: %w", errors.New(`pq: password authentication failed for user "app"`))
	case "slow":
		return fmt.Errorf("query: %w", context.DeadlineExceeded)
	}
	return nil
}

func newApp(logger *slog.Logger) *fiber.App {
	app := fiber.New(fiber.Config{ErrorHandler: NewErrorHandler(logger)})
	app.Use(recover.New())

	app.Get("/products/:id", func(c *fiber.Ctx) error {
		if err := find(c.Params("id")); err != nil {
			return err
		}
		return c.JSON(fiber.Map{"id": c.Params("id")})
	})

	app.Post("/products", func(c *fiber.Ctx) error {
		var req struct {
			Name string `json:"name"`
		}
		if err := c.BodyParser(&req); err != nil {
			return err
		}
		switch req.Name {
		case "dup":
			return fmt.Errorf("create %q: %w", req.Name, ErrConflict)
		case "teapot":
			return &AppError{Status: 422, Code: "teapot", Message: "name must not be teapot", Err: ErrConflict}
		}
		return c.Status(fiber.StatusCreated).JSON(req)
	})

	app.Get("/boom", func(c *fiber.Ctx) error {
		var m map[string]int
		m["a"] = 1 // panic: assignment to entry in nil map
		return nil
	})
	return app
}

func main() {
	logger := slog.New(slog.NewTextHandler(os.Stdout, nil))
	log.Fatal(newApp(logger).Listen(":8080"))
}
```

Experiment results (`find` returns an error depending on the id):

| Request | Error returned by the handler | Status | Body |
| --- | --- | --- | --- |
| `GET /products/7` | (none) | 200 | `{"id":"7"}` |
| `GET /products/0` | wrapped `ErrNotFound` | 404 | `{"error":{"code":"not_found","message":"data not found"}}` |
| `GET /products/db` | `pq: password authentication failed...` | 500 | `{"error":{"code":"internal","message":"internal server error"}}` |
| `GET /products/slow` | wrapped `DeadlineExceeded` | 504 | `{"error":{"code":"timeout","message":"the server took too long to answer"}}` |
| `POST /products` `{"name":"dup"}` | wrapped `ErrConflict` | 409 | `{"error":{"code":"conflict","message":"data already exists"}}` |
| `POST /products` `{"name":"teapot"}` | `*AppError` 422 (wrapping `ErrConflict`) | 422 | `{"error":{"code":"teapot","message":"name must not be teapot"}}` |
| `POST /products` `{bad` | `*json.SyntaxError` | 400 | `{"error":{"code":"invalid_request","message":"invalid request body"}}` |
| `POST /products` `{"name":5}` | `*json.UnmarshalTypeError` | 400 | `{"error":{"code":"invalid_request","message":"invalid request body"}}` |
| `POST /products` (empty body) | `*fiber.Error` 422 | 422 | `{"error":{"code":"unprocessable_entity","message":"Unprocessable Entity"}}` |
| `GET /boom` | panic (nil map) | 500 | `{"error":{"code":"internal","message":"internal server error"}}` |

The row `GET /products/db` shows the point of this chapter: the original database message (which contains a user name) only goes to the log:

```text
level=ERROR msg="request failed" method=GET path=/products/db error="query: pq: password authentication failed for user \"app\""
```

The client only receives `internal server error`. The `teapot` row shows `AppError` winning over the sentinel it wraps.

If the `ErrorHandler` itself returns an error, Fiber gives up and answers `500` with the body `Internal Server Error` (experiment: an `ErrorHandler` that always does `return errors.New("handler broken")`). So an `ErrorHandler` should always write a response and never fail.

## Panics and errors

**What it is for:** telling **expected** failures (data missing, wrong input) apart from **bugs** (nil map, index out of range), because they are handled differently.

Panics are caught by the `recover` middleware (attached in `newApp` above). It turns the panic into a plain error, and then the path is the same as for any other error: it reaches the `ErrorHandler`, matches nothing, and so becomes a generic `500`.

```anim
{
  "title": "A panic: recover turns it into an error, then ErrorHandler answers 500",
  "layout": "flow",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`/boom`"},
    {"id": "rec", "label": "recover", "sub": "middleware"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "rec", "label": "panic"},
    {"from": "rec", "to": "eh", "label": "error"},
    {"from": "eh", "to": "client", "label": "500"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "The handler panics: `assignment to entry in nil map`."},
    {"nodes": ["rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "The `recover` middleware catches the panic and turns it into a plain error."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "From there the path is the same as for any other error: it reaches the `ErrorHandler`."},
    {"nodes": ["eh"], "text": "The error matches nothing, so it becomes a generic `500`, and the original message only goes to the log."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "500"}, "text": "The client receives `500 {\"error\":{\"code\":\"internal\",\"message\":\"internal server error\"}}`."}
  ]
}
```

| | Error | Panic |
| --- | --- | --- |
| Example | product not found, email already used | `m["a"] = 1` on a nil map |
| How it is reported | `return err` | not needed, `recover` catches it |
| Status | by error kind (4xx) | 500 |
| Reported to the client | a safe message we wrote | a generic message |
| Goes into the log | only if 5xx | through the `ErrorHandler` log (5xx), a stack trace only if enabled |

Without our own `ErrorHandler`, the panic `assignment to entry in nil map` is sent to the client as is (`500` with the body `assignment to entry in nil map`). With the `ErrorHandler` above, that message only appears in the log:

```text
level=ERROR msg="request failed" method=GET path=/boom error="assignment to entry in nil map"
```

`recover.New(recover.Config{EnableStackTrace: true})` prints `panic: ...` and the full stack trace to stderr. Without it the log only holds the message, with no line of code showing where the panic happened, so enable it in production. Do not use `panic` for normal flow: `recover` is a safety net for bugs, not a way of returning errors. A panic in a goroutine we create ourselves is **not** caught, see the [Context, Goroutines & Timeouts chapter](#fiber--context).

## 404 and 405 in JSON

**What it is for:** API clients expect JSON in every case, including a wrong address. A plain-text `Cannot GET /zzz` breaks their parsers.

The good news: because the `ErrorHandler` applies to the whole application, the 404 and 405 created by Fiber **already become JSON automatically**. Experiment with the application above:

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":{"code":"not_found","message":"Cannot GET /nope"}}` |
| `DELETE /products/7` (only `GET` exists) | 405 | `{"error":{"code":"method_not_allowed","message":"Method Not Allowed"}}`, header `Allow: GET, HEAD` |

The `Allow` header is filled in by Fiber automatically. If you want your own 404 message, attach one middleware at the **very end**, after all the routes (registration order decides, see the [Middleware chapter](#fiber--middleware)):

```go
app.Use(func(c *fiber.Ctx) error {
	return &AppError{Status: 404, Code: "route_not_found", Message: "route does not exist"}
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route does not exist"}}` |
| `DELETE /products/7` | **404** | `{"error":{"code":"route_not_found","message":"route does not exist"}}`, with no `Allow` header |

There is a price: `app.Use` without a path matches **every** method, so this last handler also catches requests that should have been `405`. If 405 and the `Allow` header matter, do not attach this catch-all, and let the `ErrorHandler` answer Fiber's built-in 404 and 405. The details of 404 and 405 are in the [Routing chapter](#fiber--routing).

## Input errors: 400 and 422

Input mistakes from the client (a body that is not JSON, a missing field, an invalid email) are an error kind of their own and have their own chapter. In this chapter we only map broken JSON to `400 invalid_request`. To tell `400` (broken body) apart from `422` (contents break the rules) with a message per field, see [Validation: Error Handling](#validation--error-handling). The two chapters can be combined: add one branch in `toResponse` that calls `errors.As` for `validator.ValidationErrors`.

## Practical rules

- Handler: `return err` (or `return fiber.NewError(...)`). Never write `err.Error()` to the client.
- Services and repositories: return plain errors, wrapped with `%w` and context.
- One `ErrorHandler` in `fiber.Config` that maps errors to statuses and writes a log for 5xx.
- The default is always `500` with a generic message.
- `recover.New()` in the app, with `EnableStackTrace: true` in production.
- A middleware that calls `c.Next()` must return its result (`return c.Next()`), otherwise the error disappears along the way ([Middleware chapter](#fiber--middleware)).

Next: [Uploads, Files & Static](#fiber--file-static).
