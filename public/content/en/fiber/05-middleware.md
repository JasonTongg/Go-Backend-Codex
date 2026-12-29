A **middleware** is a function that runs **before and after** a handler. Almost everything that applies to many routes is done here: logging, giving every request an ID, setting up CORS, checking the login, and catching panics. The handler is left with only the business logic.

All results in this chapter were measured with Fiber v2.52.9 through `app.Test(...)`, so the statuses, headers, and bodies shown are the results of real requests to the application.

## The basic shape of a middleware

**What it is for:** putting code that is the same everywhere in one place, for example measuring how long every request takes, without copying it into dozens of handlers.

A middleware in Fiber is a `fiber.Handler`, that is a function `func(c *fiber.Ctx) error`. Its shape is **exactly the same as a normal handler**. Only the contents differ: a middleware calls `c.Next()`. The most common form is a function that **returns** a `fiber.Handler`, so that it can take settings:

```go
package main

import (
	"log"
	"time"

	"github.com/gofiber/fiber/v2"
)

func Timing() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()  // 1. runs BEFORE the handler
		err := c.Next()      // 2. hand over to the next handler
		log.Printf("%s finished in %v", c.Path(), time.Since(start)) // 3. AFTER the handler
		return err           // 4. pass the error upward
	}
}

func main() {
	app := fiber.New()
	app.Use(Timing())
	app.Get("/ping", func(c *fiber.Ctx) error { return c.SendString("pong") })
	log.Fatal(app.Listen(":8080"))
}
```

`c.Next()` runs the rest of the chain (the next middleware and the handler), then returns to the line after it. So the code **before** `c.Next()` runs when the request comes in, and the code **after** it runs once the response has been built. `c.Next()` **returns an error**: if a handler further in returns an error, it shows up here. A middleware must pass it on with `return err` (see "Swallowing errors" below).

**Unlike other frameworks, headers can still be added after `c.Next()`.** Fiber only writes the response to the connection after the whole chain has finished, so `c.Set(...)` after `c.Next()` still reaches the client. Experiment: a middleware sets `X-Late` after `c.Next()`.

| Handler | `X-Late` in the response |
| --- | --- |
| `c.SendString("a")` | present |
| `c.SendStatus(200)` | present |

Because of this, the `Timing` middleware above can set a duration header whose value is only known once the handler has finished:

```go
func Timing() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()
		err := c.Next()
		c.Set("X-Response-Time", time.Since(start).String())
		return err
	}
}
```

## Order: global, group, route

**What it is for:** attaching middleware as widely as needed. A logger for all routes, login for the `/api` group, and a body size limit for the one upload route only.

Middleware is attached at three levels:

```go
app := fiber.New()
app.Use(mw("global"))                                  // every route registered after
api := app.Group("/api", mw("group"))                  // routes in this group
api.Get("/ping", mw("route"), func(c *fiber.Ctx) error { // a single route
	return c.SendString("pong")
})
```

(Here `mw` is a small middleware that records "enter" before `c.Next()` and "exit" after it.) The order recorded for `GET /api/ping`:

| Order | Event |
| --- | --- |
| 1 | global enter |
| 2 | group enter |
| 3 | route enter |
| 4 | handler |
| 5 | route exit |
| 6 | group exit |
| 7 | global exit |

Entering goes from the outside in, exiting from the inside out, like the layers of an onion. A middleware attached earlier sits in the outermost layer.

```anim
{
  "title": "Middleware order for GET /api/ping: enter from the outside in, exit from the inside out",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`GET /api/ping`"},
    {"id": "g", "label": "global"},
    {"id": "gr", "label": "group"},
    {"id": "r", "label": "route"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "req", "to": "g"},
    {"from": "g", "to": "gr"},
    {"from": "gr", "to": "r"},
    {"from": "r", "to": "h"},
    {"from": "h", "to": "r", "dashed": true},
    {"from": "r", "to": "gr", "dashed": true},
    {"from": "gr", "to": "g", "dashed": true}
  ],
  "steps": [
    {"nodes": ["g"], "edges": ["req>g"], "token": {"edge": "req>g", "label": "request"}, "text": "1. global enter: the middleware attached earlier sits in the outermost layer, so it runs first."},
    {"nodes": ["gr"], "edges": ["g>gr"], "token": {"edge": "g>gr", "label": "enter"}, "text": "2. group enter: `global` calls `c.Next()`, then the group middleware runs."},
    {"nodes": ["r"], "edges": ["gr>r"], "token": {"edge": "gr>r", "label": "enter"}, "text": "3. route enter."},
    {"nodes": ["h"], "edges": ["r>h"], "token": {"edge": "r>h", "label": "enter"}, "text": "4. the handler runs."},
    {"nodes": ["r"], "edges": ["h>r"], "token": {"edge": "h>r", "label": "exit"}, "text": "5. route exit: the code after `c.Next()` in the route middleware runs."},
    {"nodes": ["gr"], "edges": ["r>gr"], "token": {"edge": "r>gr", "label": "exit"}, "text": "6. group exit."},
    {"nodes": ["g"], "edges": ["gr>g"], "token": {"edge": "gr>g", "label": "exit"}, "text": "7. global exit, last of all."}
  ]
}
```

Three things that often cause confusion:

- **Registration order decides everything.** Fiber runs handlers in the order `app.Use` and `app.Get(...)` were written. Experiment: the route `/before` was registered before `app.Use(mw("global"))`, and that middleware did not run for `/before` (the log stayed empty). So put `app.Use` at the start, before the routes.
- **Global middleware also runs on a 404 request.** `GET /nope` still passes through the global middleware (recorded "global enter, global exit"), because no handler answers and Fiber only creates the 404 error at the end of the chain. That is why a global logger also logs 404s. There, `c.Route().Path` is `/`.
- **The prefix in `app.Use("/admin", ...)` is matched by text prefix, not by segment.** Experiment with `app.Use("/admin", ...)` that sets `X-Admin: 1`:

| Request | `X-Admin` |
| --- | --- |
| `GET /admin/x` | `1` |
| `GET /administrator` | `1` (caught too, even though it is not under `/admin/`) |
| `GET /public` | absent |

If that middleware guards security, attach it with `app.Group("/admin", ...)` so its scope is clear, and make sure no other route starts with the same text.

## Stopping the chain

**What it is for:** rejecting a request before it reaches the handler, for example no API key (401), a blocked IP (403), or a body that is too large (413).

Fiber has no `Abort`. The chain stops when a middleware **does not call `c.Next()`**, and usually writes the response itself at the same time:

```go
func APIKey(key string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		got := c.Get("X-API-Key")
		if subtle.ConstantTimeCompare([]byte(got), []byte(key)) != 1 {
			return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{"error": "unauthorized"})
		}
		return c.Next()
	}
}
```

(Import: `crypto/subtle`. `ConstantTimeCompare` compares without leaking through processing time.) Attached to a group: `app.Group("/admin", APIKey("secret"))`. Experiment results:

| Request | Status | Body |
| --- | --- | --- |
| `GET /admin/stats` without the header | 401 | `{"error":"unauthorized"}` |
| `GET /admin/stats` with `X-API-Key: secret` | 200 | `{"users":3}` |

Three measured behaviours:

- **A middleware that does `return nil` without `c.Next()` and without writing anything** produces `200` with an empty body, and the handler does not run. Safe but confusing, so always write a response or return an error when rejecting.
- **The `return` is mandatory.** Experiment: a middleware that forgot `return` after writing the rejection, then still calls `c.Next()`:

```go
if c.Get("X-Key") == "" {
	c.Status(401).SendString("reject") // forgot return
}
return c.Next()
```

| Request | Status | Body | Handler ran? |
| --- | --- | --- | --- |
| without `X-Key` | 401 | `ok` (not `reject`) | yes |

The `401` status stays, but the handler runs too and overwrites the body. The safe pattern: `return c.Status(401)...` or `return fiber.ErrUnauthorized`.

- **Swallowing errors.** A middleware that calls `c.Next()` but does not pass on its result removes the error from the chain. Experiment with `app.Use(func(c *fiber.Ctx) error { c.Next(); return nil })`:

| Request | Should be | Result |
| --- | --- | --- |
| a route returning `fiber.NewError(409, "conflict")` | 409 | 200, empty body |
| `GET /zzz` (no route) | 404 | 200, empty body |

```anim
{
  "title": "Swallowing the error: a middleware that does not pass on the result of c.Next()",
  "layout": "flow",
  "nodes": [
    {"id": "h", "label": "route"},
    {"id": "mw", "label": "middleware", "sub": "`c.Next(); return nil`"},
    {"id": "fiber", "label": "Fiber", "sub": "end of chain"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "mw", "label": "409"},
    {"from": "mw", "to": "fiber", "label": "`nil`"},
    {"from": "fiber", "to": "client", "label": "200"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "The route returns `fiber.NewError(409, \"bentrok\")`."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err 409"}, "text": "That error shows up as the result of `c.Next()` in the middleware."},
    {"nodes": ["fiber"], "edges": ["mw>fiber"], "token": {"edge": "mw>fiber", "label": "nil"}, "text": "The middleware does not pass it on and does `return nil`, so the error disappears from the chain."},
    {"nodes": ["client"], "edges": ["fiber>client"], "token": {"edge": "fiber>client", "label": "200"}, "text": "The client receives `200` with an empty body, when it should have been `409`."},
    {"nodes": ["mw"], "text": "The fix: always write `return c.Next()` or `err := c.Next(); ...; return err`."}
  ]
}
```

Always write `return c.Next()` or `err := c.Next(); ...; return err`.

## Passing data along: `c.Locals`

**What it is for:** passing the result of a middleware's work to the handler, for example the request ID, the logged-in user, or the tenant from a subdomain.

```go
// in the middleware
c.Locals("user", "jason")

// in the handler
u, ok := c.Locals("user").(string) // ok is false if missing or not a string
```

`c.Locals(key)` returns `any` (`nil` when empty), so the result must be asserted to the expected type. Results of an experiment with `c.Locals("user", "jason")` and `c.Locals("n", 5)`:

| Call | Result |
| --- | --- |
| `c.Locals("user").(string)` | `"jason"`, `ok = true` |
| `c.Locals("n").(string)` (it holds an `int`) | `""`, `ok = false` |
| `c.Locals("nope") == nil` | `true` |

There is no version that panics like `MustGet`, but an assertion without `, ok` (`c.Locals("n").(string)`) will **panic** if the type is wrong, so get into the habit of the `, ok` form. Data in `c.Locals` lives for one request, then is discarded. Use your own key type (for example `type ctxKey string`) if you worry about clashing with other packages. For data that must be visible to functions that only accept a `context.Context`, see the [Context chapter](#fiber--context).

## Built-in middleware

**What it is for:** the standard jobs almost every API needs are already available in `github.com/gofiber/fiber/v2/middleware/...`, so there is no need to write them again.

| Package | Purpose |
| --- | --- |
| `logger` | one log line per request |
| `recover` | turns a panic into an error |
| `requestid` | a unique ID on every request |
| `cors` | CORS headers and preflight answers |
| `compress` | gzip, deflate, brotli |
| `etag` | the `ETag` header and `304` answers |
| `helmet` | security headers |
| `timeout` | a time limit for a handler (see the note below) |
| `limiter` | a limit on the number of requests, see [Rate Limit Middleware](#rate-limit--middleware) |

All are used with `app.Use(package.New())`, and `New` accepts a `Config` to change the settings. Every `Config` has a field `Next func(c *fiber.Ctx) bool`: if it returns `true`, that middleware is skipped for the request.

### `requestid`

**What it is for:** finding one request among millions of log lines. A client reporting "that error just now" only needs to quote the ID from the response header, and we find its log right away.

```go
app.Use(requestid.New())
```

| Request | `X-Request-Id` header in the response |
| --- | --- |
| without the header | a random UUID, for example `886449ee-8dfc-4165-9a95-c381a05ff44e` |
| `X-Request-ID: abc-123` | `abc-123` |

The ID is also stored in `c.Locals("requestid")`, so handlers and the logger can read it. An ID from the client is used as is, without any check. If that ID ends up in the log, limit its length and characters yourself (for example through `Generator` or an extra middleware).

### `logger`

**What it is for:** one log line per request in a format we choose (status, duration, method, route, request ID), ready to be read by machines or shipped to a logging system.

The default format (measured): `${time} | ${status} | ${latency} | ${ip} | ${method} | ${path} | ${error}`, written to `os.Stdout`. An example line: `09:56:57 | 200 |         437ns | 0.0.0.0 | GET | /x | -`. The format can be changed with `${...}` tags:

```go
app.Use(logger.New(logger.Config{
	Format: "${status} ${method} path=${path} route=${route} rid=${locals:requestid} err=${error}\n",
	Output: os.Stdout,
	Next:   func(c *fiber.Ctx) bool { return c.Path() == "/health" }, // do not log health checks
}))
```

(Import: `os`.) Results for four requests, with `requestid` attached first:

```text
200 GET path=/users/42 route=/users/:id rid=13532e93-4167-454f-968a-16e73ae73078 err=-
401 GET path=/admin/stats route=/admin rid=14532e93-4167-454f-968a-16e73ae73078 err=-
200 GET path=/admin/stats route=/admin/stats rid=15532e93-4167-454f-968a-16e73ae73078 err=-
404 GET path=/zzz route=/ rid=16532e93-4167-454f-968a-16e73ae73078 err=Cannot GET /zzz
```

`GET /health` does not appear because it was skipped through `Next`. Log `route`, not only `path`: with `route` (`/users/:id`) we can group logs per endpoint. Do not log the `Authorization` header, passwords, or raw bodies. Other commonly used tags: `${ip}`, `${latency}`, `${bytesSent}`, `${reqHeader:User-Agent}`.

### `recover`

**What it is for:** one panic in a handler (nil map, index out of range) must not kill the server or drop the connection without an answer. `recover` turns it into a plain error, which is then handled like any other error.

```go
app.Use(recover.New())
app.Get("/boom", func(c *fiber.Ctx) error { panic("db exploded") })
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` | 500 | `db exploded` |

**Watch out: the panic message goes to the client.** `recover` turns the panic into an error of a plain type, and Fiber's default `ErrorHandler` writes the error message into the body. The result is that the panic message (which can contain a table name, a path, or a piece of SQL) is sent to the client. The fix is your own `ErrorHandler` that always answers with a generic message for unknown errors. That is covered in the [Error Handling chapter](#fiber--error-handling).

`recover.New(recover.Config{EnableStackTrace: true})` prints the panic and the stack trace to stderr. Without it the panic is caught but leaves no trace in the log.

**Order relative to the logger.** Experiment with a handler that panics, using a logger with the format `${status} ${path} err=${error}`:

| Setup | Log line for `GET /boom` |
| --- | --- |
| `Use(logger, recover)` (logger outside) | `500 /boom err=db exploded` |
| `Use(recover, logger)` (recover outside) | no line at all |

If `recover` is outside, the panic goes through the logger before it can be recorded, so the most important requests are exactly the ones missing from the log. Put `logger` outside `recover`.

### `cors`

**What it is for:** letting a frontend on another domain (for example `https://app.example.com`) call this API from the browser. Without CORS headers, the browser blocks the response even though the server answered.

For a normal request, the `Access-Control-Allow-Origin` header is enough. For a "non-simple" request (method `PUT`/`DELETE`, an `Authorization` header, or a JSON body), the browser first sends a **preflight**: an `OPTIONS` request with an `Access-Control-Request-Method` header. The `cors` middleware answers that preflight itself without running the handler.

```go
app.Use(cors.New(cors.Config{
	AllowOrigins: "https://app.example.com",
	AllowMethods: "GET,POST,PUT,PATCH,DELETE",
	AllowHeaders: "Authorization,Content-Type",
	MaxAge:       600,
}))
```

Experiment results in an application that only has `GET /items`:

| Request | Status | Response headers |
| --- | --- | --- |
| `GET /items`, `Origin: https://app.example.com` | 200 | `Access-Control-Allow-Origin: https://app.example.com`, `Vary: Origin` |
| `GET /items`, `Origin: https://evil.com` | 200 | no `Allow-Origin` (the browser does the blocking) |
| `OPTIONS /items` from an allowed origin + `Access-Control-Request-Method: POST` | 204 | `Allow-Origin`, `Allow-Methods`, `Allow-Headers`, `Max-Age: 600` |
| `OPTIONS /items` from `https://evil.com` | 204 | `Allow-Methods`, `Allow-Headers`, `Max-Age`, but **no** `Allow-Origin` |

The preflight succeeds even though there is no `OPTIONS /items` route, because the global middleware answers it first. That is why `cors` is attached **globally** (`app.Use`), not on a group: a preflight carries no `Authorization`, so it must be answered before the login middleware.

Without a `Config`, `cors.New()` uses `AllowOrigins: "*"` and `AllowMethods: GET,POST,HEAD,PUT,DELETE,PATCH` (measured: the response contains `Access-Control-Allow-Origin: *`). That suits a public API without cookies. The combination of `AllowCredentials: true` with `AllowOrigins: "*"` is rejected by Fiber at start-up with the panic `[CORS] Insecure setup, 'AllowCredentials' is set to true, and 'AllowOrigins' is set to a wildcard.` Write the list of origins explicitly if the API uses cookies or credentials.

### `compress`

**What it is for:** saving bandwidth on large JSON responses. Browsers and HTTP clients generally already send `Accept-Encoding: gzip`.

```go
app.Use(compress.New())
```

Experiment with a 5500-byte text response:

| Request | Response headers | Body size |
| --- | --- | --- |
| with `Accept-Encoding: gzip` | `Content-Encoding: gzip`, `Vary: Accept-Encoding` | 61 bytes |
| without `Accept-Encoding` | no `Content-Encoding` | 5500 bytes |

A small body (experiment: `"hi"`, 2 bytes) is not compressed. Attach `compress` before the routes so that every response below it is included.

### `etag`

**What it is for:** a client that asks again for data that has not changed only receives a `304` without a body, which saves bandwidth.

```go
app.Use(etag.New())
```

For the body `data tetap`, the first response carries `Etag: "10-1272253502"`. A later request with `If-None-Match: "10-1272253502"` is answered with `304` and an empty body. The handler still runs on the server (the ETag is computed from the finished body), so what is saved is bandwidth, not server work.

### `helmet`

**What it is for:** attaching the standard security headers with a single line.

```go
app.Use(helmet.New())
```

Headers added (measured, defaults):

| Header | Value |
| --- | --- |
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `SAMEORIGIN` |
| `Referrer-Policy` | `no-referrer` |
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Resource-Policy` | `same-origin` |
| `Cross-Origin-Embedder-Policy` | `require-corp` |
| `X-Xss-Protection` | `0` |

`Origin-Agent-Cluster`, `X-Dns-Prefetch-Control`, `X-Download-Options`, and `X-Permitted-Cross-Domain-Policies` are added too. For a pure API, `Cross-Origin-Resource-Policy: same-origin` can stop other sites from loading the response in the browser. Adjust it through `helmet.Config` if this API really is called across sites.

### `timeout`: be careful

`timeout.New(handler, d)` wraps **one handler** (it is not attached with `Use`) and runs it in a separate goroutine. Experiment: the handler sleeps 300 ms, the limit is 50 ms.

| What was measured | Result |
| --- | --- |
| Status and body | `408 Request Timeout` |
| Time until the client gets the answer | about 50 ms |
| Log on first use | `[Warn] [TIMEOUT] timeout contains data race issues, not ready for production!` |
| After the handler finishes at 300 ms | `[Error] [TIMEOUT] recover error runtime error: invalid memory address or nil pointer dereference` |

```anim
{
  "title": "timeout.New: the client already got 408, the handler keeps running and then panics",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "tm", "label": "`timeout.New`", "sub": "50 ms limit"},
    {"id": "h", "label": "handler", "sub": "separate goroutine"}
  ],
  "edges": [
    {"from": "client", "to": "tm", "label": "request"},
    {"from": "tm", "to": "h", "label": "run handler"},
    {"from": "tm", "to": "client", "label": "408"},
    {"from": "h", "to": "h", "label": "still sleeping"},
    {"id": "touch", "from": "h", "to": "h", "label": "300 ms: touch `c`"}
  ],
  "steps": [
    {"nodes": ["tm"], "edges": ["client>tm"], "token": {"edge": "client>tm", "label": "request"}, "text": "The request reaches a handler wrapped in `timeout.New(handler, 50ms)`."},
    {"nodes": ["h"], "edges": ["tm>h"], "token": {"edge": "tm>h", "label": "c"}, "text": "`timeout.New` runs the handler in a separate goroutine; the handler sleeps 300 ms."},
    {"nodes": ["client"], "edges": ["tm>client"], "token": {"edge": "tm>client", "label": "408"}, "text": "About 50 ms: the client receives `408 Request Timeout`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "The handler keeps running in the background after the `408` response was sent."},
    {"nodes": ["h"], "edges": ["touch"], "text": "When it finishes at 300 ms, the handler touches `c`, which was already returned to the pool, and panics: `invalid memory address or nil pointer dereference`."}
  ]
}
```

The handler keeps running in the background after the `408` response has been sent, and when it touches `c` (which has already been returned to the pool) it panics. Fiber itself writes in the log that this middleware is "not ready for production". Do not use `timeout.New` in production. The safe way, through `context`, is covered in the [Context, Goroutines & Timeouts chapter](#fiber--context).

### `limiter`

Limits the number of requests per client (defaults according to the source code: 5 requests per minute per `c.IP()`, then `429`). The full discussion is in [Rate Limit Middleware](#rate-limit--middleware).

## Your own middleware

Two examples are already above: `Timing` and `APIKey`. The pattern is always the same: a function that returns a `fiber.Handler`, does something before `c.Next()` and (if needed) after it. Used together:

```go
package main

import (
	"crypto/subtle"
	"log"
	"os"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/logger"
	"github.com/gofiber/fiber/v2/middleware/recover"
	"github.com/gofiber/fiber/v2/middleware/requestid"
)

func Timing() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()
		err := c.Next()
		c.Set("X-Response-Time", time.Since(start).String())
		return err
	}
}

func APIKey(key string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		got := c.Get("X-API-Key")
		if subtle.ConstantTimeCompare([]byte(got), []byte(key)) != 1 {
			return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{"error": "unauthorized"})
		}
		return c.Next()
	}
}

func main() {
	app := fiber.New()
	app.Use(requestid.New(), Timing(), logger.New(logger.Config{
		Format: "${status} ${method} ${path} route=${route} rid=${locals:requestid}\n",
		Output: os.Stdout,
		Next:   func(c *fiber.Ctx) bool { return c.Path() == "/health" },
	}), recover.New())

	app.Get("/health", func(c *fiber.Ctx) error { return c.SendString("ok") })
	app.Get("/users/:id", func(c *fiber.Ctx) error { return c.SendString("user") })

	admin := app.Group("/admin", APIKey("secret"))
	admin.Get("/stats", func(c *fiber.Ctx) error { return c.JSON(fiber.Map{"users": 3}) })

	log.Fatal(app.Listen(":8080"))
}
```

Experiment results:

| Request | Status | Body | `X-Response-Time` |
| --- | --- | --- | --- |
| `GET /users/42` | 200 | `user` | present (microseconds) |
| `GET /admin/stats` without a key | 401 | `{"error":"unauthorized"}` | present |
| `GET /admin/stats` with `X-API-Key: secret` | 200 | `{"users":3}` | present |
| `GET /zzz` | 404 | `Cannot GET /zzz` | present |

`X-Response-Time` is on every answer, including 401 and 404, because `Timing` sits in the outer layer and wraps everything.

## A suggested setup

```go
app := fiber.New(fiber.Config{ErrorHandler: errorHandler})
app.Use(
	requestid.New(),                 // the ID is ready before the log is written
	logger.New(),                    // outside recover: panics are still logged
	recover.New(),                   // catch panics from everything inside
	cors.New(cors.Config{AllowOrigins: "https://app.example.com"}),
)

api := app.Group("/api")
api.Use(AuthMiddleware())            // only for /api, see the JWT chapter
```

Middleware that already has its own chapter:

- Login with tokens: [JWT Middleware](#jwt--middleware).
- Limiting the number of requests per client: [Rate Limit Middleware](#rate-limit--middleware).
- Input validation is not done in a middleware, but in the handler using `go-playground/validator`: [Validation](#validation--pengantar).

Next: [Request Flow & Goroutines](#fiber--alur-request) explains how one request travels through middleware, handler, usecase, and repository.
