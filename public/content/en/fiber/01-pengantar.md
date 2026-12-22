**Fiber** is a web framework for Go. Its job: receive HTTP requests, match the URL to a function (handler) that we write, and send a response. Its API is inspired by Express.js (Node.js), so anyone who has used Express will feel at home: `app.Get(...)`, `app.Use(...)`, `c.Next()`.

How it works under the hood:

- Fiber is built on **fasthttp**, not `net/http`. fasthttp is an HTTP server designed to minimise memory allocations. As a result Fiber is fast, but it is **not directly compatible** with `net/http` (`http.Handler`, `http.ResponseWriter`, `*http.Request`).
- Every handler receives one argument, **`*fiber.Ctx`**, and **returns an `error`**. Through the `Ctx` we read the request (`c.Params`, `c.Query`, `c.BodyParser`) and write the response (`c.JSON`, `c.SendString`, `c.Status`).
- The `Ctx` object is **reused** (pooled) for the next request. So values read from the `Ctx` are only valid while the handler runs. This is the biggest difference from `net/http`, and it is shown with a real experiment in the chapter [Reading the Request](#fiber--request).
- To use a `net/http` handler inside Fiber (or the other way round) there is the `adaptor` middleware in `github.com/gofiber/fiber/v2/middleware/adaptor`.

Versions used throughout this collection:

| Component | Version |
| --- | --- |
| Fiber (`github.com/gofiber/fiber/v2`) | v2.52.9 |
| Go | 1.20 or newer (the minimum for Fiber v2.52.9) |

All built-in middleware (`logger`, `recover`, `cors`, and so on) lives in the same module, under `github.com/gofiber/fiber/v2/middleware/...`, so no extra `go get` is needed.

## Setup

**What it is for:** creating a new API project with Fiber from scratch. All it needs is Go and one `go get` command.

```bash
mkdir learn-fiber && cd learn-fiber
go mod init learn-fiber
go get github.com/gofiber/fiber/v2@v2.52.9
```

`go get` writes Fiber into `go.mod`. After the code is written and imported, run `go mod tidy` so unused dependencies are cleaned up.

## The first server

**What it is for:** checking that the setup works, and seeing the smallest possible shape of a Fiber API. The `/ping` endpoint is also often used as a simple health check.

```go
package main

import (
	"log"

	"github.com/gofiber/fiber/v2"
)

func main() {
	app := fiber.New()

	app.Get("/ping", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"message": "pong"})
	})

	log.Fatal(app.Listen(":3000"))
}
```

Line by line:

| Code | Meaning |
| --- | --- |
| `fiber.New()` | creates the application (`*fiber.App`) with default settings |
| `app.Get("/ping", handler)` | if a `GET /ping` request arrives, run `handler` |
| `return c.JSON(fiber.Map{...})` | send a JSON response. `fiber.Map` is an alias of `map[string]interface{}` |
| `app.Listen(":3000")` | start listening on port 3000 and **wait** (blocking). It only returns on failure or when the server is shut down |

Note that the handler **returns an error**. `c.JSON(...)` itself returns an `error` (for example when the data cannot be encoded), so we just `return` its result.

Run it with `go run .`, then call it from another terminal:

```bash
curl -i localhost:3000/ping
```

```text
HTTP/1.1 200 OK
Date: Fri, 18 Dec 2026 03:01:14 GMT
Content-Type: application/json
Content-Length: 18

{"message":"pong"}
```

Two things differ from other frameworks: `Content-Type` is only `application/json` (no `charset=utf-8`), and there is no `Server` header unless we set it ourselves.

The server terminal shows a banner once at start (not a log per request):

```text
 ┌───────────────────────────────────────────────────┐ 
 │                   Fiber v2.52.9                   │ 
 │               http://127.0.0.1:3000               │ 
 │       (bound on host 0.0.0.0 and port 3000)       │ 
 │                                                   │ 
 │ Handlers ............. 2  Processes ........... 1 │ 
 │ Prefork ....... Disabled  PID ............. 55408 │ 
 └───────────────────────────────────────────────────┘ 
```

By default Fiber **does not log each request**. For that, add the `logger` middleware (see the chapter [Middleware](#fiber--middleware)).

## Panics and errors: two defaults to know

**What it is for:** knowing from the start the two default behaviours that surprise people most, so a production server does not die or leak internal messages.

Our first handler has no panic handling. Results measured with a `panic("oops")` handler on a real server:

| Situation | Result |
| --- | --- |
| a handler `panic`s without the `recover` middleware | **the whole process dies** (exit code 2). `curl` fails with `curl: (52) Empty reply from server` |
| handler `return errors.New("boom secret")` | status `500`, body `boom secret` (the raw error message goes to the client) |
| handler `return fiber.NewError(418, "teapot")` | status `418`, body `teapot` |

So for a real project we almost always add the `recover` middleware (chapter [Middleware](#fiber--middleware)) and write our own `ErrorHandler` so internal error messages do not leak (chapter [Error Handling](#fiber--error-handling)).

## fiber.New and fiber.Config

**What it is for:** configuring the application: name, body size limit, timeouts, JSON format, error handling, and so on. Everything is passed once to `fiber.New`.

```go
app := fiber.New(fiber.Config{
	AppName:      "Belajar API v1",
	BodyLimit:    1 * 1024 * 1024,
	ReadTimeout:  5 * time.Second,
	WriteTimeout: 5 * time.Second,
	IdleTimeout:  30 * time.Second,
})
```

The most commonly used fields, with default values measured from `app.Config()` in Fiber v2.52.9:

| Field | Default | What it is for |
| --- | --- | --- |
| `AppName` | `""` | application name, shown in the banner |
| `ServerHeader` | `""` | value of the `Server` header. Empty means the header is not sent |
| `BodyLimit` | `4194304` (4 MB) | maximum request body size. Larger is answered with `413` |
| `Concurrency` | `262144` | maximum number of concurrent connections |
| `ReadBufferSize` | `4096` | buffer for reading the request, including all headers |
| `WriteBufferSize` | `4096` | buffer for writing the response |
| `ReadTimeout` | `0` | time limit for reading the request. `0` means no limit |
| `WriteTimeout` | `0` | time limit for writing the response. `0` means no limit |
| `IdleTimeout` | `0` | time limit for an idle keep-alive connection. `0` means no limit |
| `Network` | `tcp4` | IPv4 only |
| `Prefork` | `false` | run several processes (chapter [Server](#fiber--server)) |
| `Immutable` | `false` | copy values from `Ctx` so they are safe to use after the handler returns |
| `StrictRouting` | `false` | `/users` and `/users/` are treated as the same |
| `CaseSensitive` | `false` | `/Users` and `/users` are treated as the same |
| `ProxyHeader` | `""` | header holding the client IP behind a proxy (chapter [Reading the Request](#fiber--request)) |
| `DisableStartupMessage` | `false` | turn off the start banner |
| `ErrorHandler` | `DefaultErrorHandler` | the error responder (chapter [Error Handling](#fiber--error-handling)) |
| `JSONEncoder` / `JSONDecoder` | `encoding/json` | swap the JSON library (chapter [Response](#fiber--response)) |

Some notes from the measurements:

- **No timeouts.** The defaults of `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` are all `0`, meaning no limit. A slow client can hold a connection forever. For production set all three (chapter [Server](#fiber--server)).
- **IPv4 only.** With the default `Network: "tcp4"`, `curl http://127.0.0.1:3000` works, but `curl -g "http://[::1]:3000"` is refused (`curl: (7)`). To listen on IPv4 and IPv6 together use `Network: fiber.NetworkTCP`.
- **Header too large.** A request header larger than `ReadBufferSize` (4096 bytes) is answered with `431 Request Header Fields Too Large`.
- **Body too large.** With `BodyLimit: 10`, a 13-byte request body is answered with `413 Request Entity Too Large` and the connection is closed.

With `AppName: "Belajar API v1"` and `ServerHeader: "belajar"` (next to the settings above), the banner and the response change:

```text
 ┌───────────────────────────────────────────────────┐ 
 │                  Belajar API v1                   │ 
 │                   Fiber v2.52.9                   │ 
 │               http://127.0.0.1:3000               │ 
 │       (bound on host 0.0.0.0 and port 3000)       │ 
 │                                                   │ 
 │ Handlers ............. 2  Processes ........... 1 │ 
 │ Prefork ....... Disabled  PID ............. 55695 │ 
 └───────────────────────────────────────────────────┘ 
```

The response now carries the header `Server: belajar`.

## The banner and the handler count

**What it is for:** reading the banner to confirm the configuration that is running is the one we meant, and turning it off where it is not wanted (tests, CLIs, containers with structured logs).

What the banner contains:

| Line | Meaning |
| --- | --- |
| the name (if `AppName` is set) and `Fiber v2.52.9` | application name and Fiber version |
| `http://127.0.0.1:3000` | the address that was opened |
| `Handlers` | number of registered handlers. `app.Get` counts **two** (`GET` and `HEAD`), so a single `app.Get("/ping", ...)` shows `2` |
| `Prefork` | `Disabled` or `Enabled` |
| `PID` | process id |

To turn the banner off:

```go
app := fiber.New(fiber.Config{DisableStartupMessage: true})
```

Once it is off, the server prints nothing at start. If we need to know the server is ready, log it ourselves (for example `log.Println("listening on :3000")`).

## Fiber and net/http: what is different

**What it is for:** avoiding `net/http` habits that do not apply in Fiber.

| Topic | `net/http` | Fiber |
| --- | --- | --- |
| Handler shape | `func(w http.ResponseWriter, r *http.Request)` | `func(c *fiber.Ctx) error` |
| Replying with an error | write to `w` then `return` | `return err`, handled by `ErrorHandler` |
| Values from the request | safe to use after the handler returns | **only valid during the handler** (see the chapter [Reading the Request](#fiber--request)) |
| Writing the response twice | bodies are joined, the first status wins | **the last one wins** (see the chapter [Response](#fiber--response)) |
| Panic in a handler | the server stays up per request (`net/http` catches it) | **the whole process dies** without `recover` |
| Testing | `httptest.NewRecorder` | `app.Test(req)` (chapter [Testing](#fiber--testing)) |
| Method does not match | depends on the router | `405` with an `Allow` header (chapter [Routing](#fiber--routing)) |

## Map of the collection

This collection takes us from the first server to an API that is ready for production. The order of the chapters:

| Chapter | Contents |
| --- | --- |
| [Introduction & Setup](#fiber--pengantar) | this chapter |
| [Routing](#fiber--routing) | methods, params, constraints, groups, 404/405 |
| [Reading the Request](#fiber--request) | params, query, headers, cookies, forms, body, client IP, the Ctx value trap |
| [Response](#fiber--response) | JSON, string, file, cookie, redirect, stream |
| [Headers: What They Are For](#fiber--header) | why client and server send each other headers, ETag, Location, Retry-After |
| [Middleware](#fiber--middleware) | `Next`, order, `Locals`, logger, recover, CORS |
| [Request Flow & Goroutines](#fiber--alur-request) | one request, one goroutine, the handler → usecase → repository flow, why `ctx` is passed along |
| [Context, Goroutines & Timeouts](#fiber--context) | `UserContext`, timeouts, safe goroutines |
| [Error Handling](#fiber--error-handling) | one `ErrorHandler` maps errors to status codes |
| [Uploads, Files & Static](#fiber--file-static) | uploads, static files, embed |
| [Server, Graceful Shutdown & Config](#fiber--server) | timeouts, clean shutdown, proxy, prefork, TLS |
| [Testing](#fiber--testing) | `app.Test`, table-driven tests |
| [Project Structure](#fiber--struktur-proyek) | handler, service, repository |
| [Full Template](#fiber--template) | a complete REST API you can run |
| [Cheat Sheet](#fiber--cheat-sheet) | a summary of all chapters |

Topics that already have their own collection are not repeated at length here:

- input validation with `go-playground/validator`: [Validation](#validation--pengantar)
- JWT authentication: [JWT Middleware](#jwt--middleware)
- request limiting: [Rate Limit Middleware](#rate-limit--middleware)
- caching: [Caching](#caching--pengantar)
