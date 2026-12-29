**Gin** is a web framework for Go. Its job: receive HTTP requests, match the URL to a function (handler) that we write, and send back a response. Compared to plain `net/http`, Gin gives us fast routing, route groups, middleware, helpers to read the request and write JSON, and data binding + validation.

How it works under the hood:

- Gin's router is built on **httprouter** (a radix tree), so finding a route does not depend on how many routes exist.
- Every handler receives one argument: **`*gin.Context`**. Through this context we read the request (`c.Param`, `c.Query`, `c.ShouldBindJSON`) and write the response (`c.JSON`, `c.String`, `c.Status`).
- Gin still uses `net/http` underneath. `*gin.Engine` is an ordinary `http.Handler`, so it can be plugged into an `http.Server`, tested with `httptest`, or wrapped in standard middleware.

Versions used throughout this collection:

| Component | Version |
| --- | --- |
| Gin (`github.com/gin-gonic/gin`) | v1.12.0 |
| Go | 1.25 or newer (the minimum for Gin v1.12.0) |

## Setup

**What it is for:** creating a new API project with Gin from scratch. All you need is Go and one `go get` command.

```bash
mkdir belajar-gin && cd belajar-gin
go mod init belajar-gin
go get github.com/gin-gonic/gin@v1.12.0
```

`go get` writes Gin into `go.mod`. After the code is written and imported, run `go mod tidy` so unused dependencies are cleaned up.

## The first server

**What it is for:** checking that the setup works, and seeing the smallest possible shape of a Gin API. An endpoint like `/ping` is also often used as a simple health check.

```go
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

func main() {
	r := gin.Default()

	r.GET("/ping", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"message": "pong"})
	})

	r.Run(":8080")
}
```

Line by line:

| Code | Meaning |
| --- | --- |
| `gin.Default()` | creates a router (`*gin.Engine`) with the Logger and Recovery middleware already attached |
| `r.GET("/ping", handler)` | when a `GET /ping` request arrives, run `handler` |
| `c.JSON(200, gin.H{...})` | send a JSON response. `gin.H` is an alias for `map[string]any` |
| `r.Run(":8080")` | start listening on port 8080 and **wait** (blocking) |

Start it with `go run .`, then call it from another terminal:

```bash
curl -i localhost:8080/ping
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 18

{"message":"pong"}
```

In the server terminal, one log line appears per request (this is the Logger middleware at work):

```text
[GIN] 2026/12/18 - 08:57:20 | 200 |     247.032µs |             ::1 | GET      "/ping"
```

The columns are, in order: time, status, duration, client IP, method, path. A request to a path that does not exist (`/nope`) is logged too, with status `404`.

## gin.Default vs gin.New

**What it is for:** choosing the right starting router. `Default` is good for learning and small projects. `New` is for when we want to set up logging and recovery ourselves, for example with a JSON logger.

| | `gin.Default()` | `gin.New()` |
| --- | --- | --- |
| Logger (logs every request) | attached | none |
| Recovery (catches panics) | attached | none |
| Contents | `New()` + `Use(Logger(), Recovery())` | an empty router |

In Gin v1.12.0, `gin.Default()` is exactly this:

```go
engine := gin.New()
engine.Use(gin.Logger(), gin.Recovery())
```

So these two ways are the same:

```go
r := gin.Default()
```

```go
r := gin.New()
r.Use(gin.Logger(), gin.Recovery())
```

The thing to understand is **Recovery**. If a handler panics and there is no Recovery, the panic goes straight through Gin. With plain `net/http`, that request's goroutine stops and the connection is closed without a proper response. With Recovery, the panic is caught, the stack trace is printed to the log, and the client receives `500 Internal Server Error`.

Measured with a handler that does `panic("oops")`:

| Router | Result |
| --- | --- |
| `gin.New()` without Recovery | the panic escapes `ServeHTTP` (in a test: `recovered by test: oops`) |
| `gin.New()` + `gin.Recovery()` | status `500`, the server stays alive |

For a real project we almost always want Recovery. The Logger can be replaced with one we write ourselves (see the [Middleware](#gin--middleware) chapter).

## Modes: debug, release, test

**What it is for:** controlling how chatty Gin is. On our own machine we want route logs and warnings. In production we want clean output and a little more speed.

Gin has three modes:

| Mode | Constant | Used for |
| --- | --- | --- |
| `debug` | `gin.DebugMode` | development (the default) |
| `release` | `gin.ReleaseMode` | production |
| `test` | `gin.TestMode` | running tests |

The mode is chosen in two ways:

```bash
GIN_MODE=release go run .
```

```go
gin.SetMode(gin.ReleaseMode)
```

The rules:

- When the program starts, Gin reads the environment variable `GIN_MODE`. If it is empty, the mode is `debug`. If the program is running as a test (`go test`), the mode is automatically `test`.
- `gin.SetMode(...)` changes the mode right away and **wins** over `GIN_MODE`. Call it before creating the router.
- An invalid mode value (for example `"prod"`) makes `SetMode` panic with the message `gin mode unknown: prod (available mode: debug release test)`.
- `gin.Mode()` returns the current mode, and `gin.IsDebugging()` is `true` only in `debug` mode.

What changes in `release` mode: the `[GIN-debug]` messages (route list, warnings) disappear. The per-request log from `gin.Logger()` **stays**, because it is middleware, not a debug message.

Practical tip: in production, set `GIN_MODE=release` through the environment (Dockerfile, systemd, Kubernetes) instead of hard-coding it, so the same code can run in every environment.

## The route list in debug mode

**What it is for:** quickly checking that the routes we registered are correct, without sending requests one by one.

In `debug` mode, Gin prints every route as it is registered. For example, for this code:

```go
r := gin.New()
r.GET("/ping", func(c *gin.Context) { c.String(200, "pong") })

api := r.Group("/api/v1")
api.GET("/users", listUsers)
api.POST("/users", createUser)
api.GET("/users/:id", func(c *gin.Context) {})
```

Output when the program starts:

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /ping                     --> main.main.func1 (1 handlers)
[GIN-debug] GET    /api/v1/users             --> main.listUsers (1 handlers)
[GIN-debug] POST   /api/v1/users             --> main.createUser (1 handlers)
[GIN-debug] GET    /api/v1/users/:id         --> main.main.func2 (1 handlers)
```

How to read each line: the method, the full path (the group prefix is already included), the handler function name, and the number of handlers in that chain. The number in `(1 handlers)` grows when there is middleware. With `gin.Default()` it becomes `(3 handlers)`: Logger, Recovery, and our handler.

The format of this line can be changed through `gin.DebugPrintRouteFunc`:

```go
gin.DebugPrintRouteFunc = func(httpMethod, absolutePath, handlerName string, nuHandlers int) {
	log.Printf("route: %-6s %-16s %s", httpMethod, absolutePath, handlerName)
}
```

This function is only called in `debug` mode.

## Map of the collection

This collection takes us from the first server to a production-ready API. The order of the chapters:

| Chapter | Contents |
| --- | --- |
| [Introduction & Setup](#gin--pengantar) | this chapter |
| [Routing](#gin--routing) | methods, path params, groups, 404/405 |
| [Reading the Request](#gin--request) | params, query, headers, cookies, forms, body, client IP |
| [Response](#gin--response) | JSON, string, files, cookies, redirects, streaming |
| [Headers: What They Are For](#gin--header) | why client and server send each other headers, ETag, Location, Retry-After |
| [Middleware](#gin--middleware) | Next/Abort, order, passing data between handlers, CORS, logger |
| [Request Flow & Goroutines](#gin--alur-request) | one request, one goroutine, the handler → usecase → repository flow, why `ctx` is passed along |
| [Context, Goroutines & Timeouts](#gin--context) | the request context, timeouts, `c.Copy()` |
| [Error Handling](#gin--error-handling) | one place that maps errors to status codes |
| [Uploads, Files & Static](#gin--file-static) | uploads, static files, embed |
| [Server, Graceful Shutdown & Config](#gin--server) | `http.Server`, clean shutdown, proxies, HTTPS |
| [Testing](#gin--testing) | `httptest`, table-driven tests |
| [Project Structure](#gin--struktur-proyek) | handler, service, repository |
| [Full Template](#gin--template) | a complete REST API you can run |
| [Cheat Sheet](#gin--cheat-sheet) | a summary of every chapter |
| [From Zero to a Proper API](#gin--dari-nol) | 33-step slides (best after stage 5): from the simplest API to PostgreSQL, Redis, Viper, middleware, central error handling, CORS, JWT, timeouts, file uploads, Wire, testing, and validation messages in English and Indonesian |

Topics that already have their own collection are not repeated at length here:

- input validation and the `binding` tag: [Golang Gin Validation](#gin-validation--pengantar)
- JWT authentication: [JWT Middleware](#jwt--middleware)
- request limiting: [Rate Limit Middleware](#rate-limit--middleware)
- caching: [Caching](#caching--pengantar)
