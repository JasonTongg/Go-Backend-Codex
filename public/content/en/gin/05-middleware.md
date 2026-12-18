**Middleware** is a function that runs **before and after** a handler. Almost everything that applies to many routes is done here: logging, giving every request an ID, setting up CORS, checking login, and catching panics. The handler is left with the business logic only.

All results in this chapter were measured with Gin v1.12.0 through `httptest` and `router.ServeHTTP`, so the statuses, headers, and bodies shown are the results of real requests to a router.

## The basic shape of a middleware

**What it is for:** putting code that is the same everywhere in one place, for example measuring how long every request takes, without copying it into dozens of handlers.

A middleware in Gin is a `gin.HandlerFunc`, which is a function `func(c *gin.Context)`. The most common shape is a function that **returns** a `gin.HandlerFunc`, so it can take settings:

```go
package main

import (
	"log"
	"time"

	"github.com/gin-gonic/gin"
)

func Timing() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()   // 1. runs BEFORE the handler
		c.Next()              // 2. hand over to the next handler
		log.Printf("%s finished in %v", c.Request.URL.Path, time.Since(start)) // 3. AFTER the handler
	}
}

func main() {
	router := gin.New()
	router.Use(Timing())
	router.GET("/ping", func(c *gin.Context) { c.String(200, "pong") })
	router.Run(":8080")
}
```

`c.Next()` runs the rest of the chain (the next middleware and the handler), then comes back to the line after it. So the code **before** `c.Next()` runs when the request comes in, and the code **after** it runs once the response has been built. If a middleware does not call `c.Next()`, Gin still moves on to the next handler once the middleware returns, so `c.Next()` is only required when we need the "after" code.

After `c.Next()` we can read the outcome: `c.Writer.Status()` (the status that was sent), `c.Writer.Size()` (number of body bytes), and `c.Errors` (see the [Error Handling chapter](#gin--error-handling)).

**Watch out: headers cannot be added after `c.Next()`.** Once the handler has written the body, the headers are already sent. Calling `c.Header(...)` afterwards has no effect:

| Handler | `X-Late` set after `c.Next()` |
| --- | --- |
| `c.String(200, "a")` | missing from the response |
| `c.Status(200)` | present (the header is only sent at the very end) |

So a header that depends on the handler's result cannot be set from a middleware. Set the headers you already know **before** `c.Next()`.

## Order: global, group, route

**What it is for:** attaching middleware as widely as needed. A logger for all routes, login for the `/api` group, and a body size limit for the one upload route only.

Middleware is attached at three levels:

```go
router := gin.New()
router.Use(global("global"))                                  // all routes
api := router.Group("/api", global("group"))                  // routes in this group
api.GET("/ping", global("route"), func(c *gin.Context) {     // one route
	c.String(200, "pong")
})
```

(Here `global` is a small middleware that records "in" before `c.Next()` and "out" after it.) The order recorded for `GET /api/ping`:

| Order | Event |
| --- | --- |
| 1 | global in |
| 2 | group in |
| 3 | route in |
| 4 | handler |
| 5 | route out |
| 6 | group out |
| 7 | global out |

It goes in from the outside to the inside and out from the inside to the outside, like the layers of an onion. A middleware attached first sits in the outermost layer.

Two things often cause confusion:

- **`router.Use` only applies to routes registered after it.** Routes registered before `Use` do not get that middleware. Experiment: route `/before` (registered before `Use`) carries no header from the middleware, route `/after` does. So call `Use` at the start, before the routes.
- **Global middleware also runs on 404 requests.** `GET /nope` still goes through the global middleware (recorded as "global in, global out") even though there is no handler. That is why a global logger records 404s too, and why `c.FullPath()` is empty there.

## Stopping the chain: Abort

**What it is for:** rejecting a request before it reaches the handler, for example no API key (401), a blocked IP (403), or a body that is too large (413).

| Function | What happens |
| --- | --- |
| `c.Abort()` | the next handlers do not run, no response written yet |
| `c.AbortWithStatus(403)` | `Abort` + write the status, no body |
| `c.AbortWithStatusJSON(401, obj)` | `Abort` + write the status and a JSON body |
| `c.IsAborted()` | `true` if the chain has been stopped |

An API key middleware as an example:

```go
func APIKey(key string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetHeader("X-API-Key") != key {
			c.AbortWithStatusJSON(401, gin.H{"error": "unauthorized"})
			return // required: Abort does not stop this function
		}
		c.Next()
	}
}
```

**`Abort` is not `return`.** `Abort` only prevents the **next** handlers. Lines after `Abort` in the same function still run. Experiment with a middleware that forgets `return` and then calls `c.Next()`:

| Request | Status | Body | Handler ran? |
| --- | --- | --- | --- |
| without `X-Key` | 401 | `{"error":"unauthorized"}` | no |
| with `X-Key: 1` | 200 | `ok` | yes |

Here `c.Next()` after `Abort` does not run the handler, because the chain is already marked as stopped (`c.IsAborted()` is `true`). But any other code after `Abort` still runs, so make it a habit to pair `Abort...` with `return`. The behavior of `AbortWithStatus(403)` itself: status `403` with an empty body.

## Passing data along: Set and Get

**What it is for:** passing the result of a middleware's work to the handler, for example the request ID, the logged-in user, or the tenant from a subdomain.

```go
c.Set("request_id", id) // in the middleware

// in the handler:
id := c.GetString("request_id") // string, "" if missing
v, ok := c.Get("request_id")    // any + ok, safe, no panic
must := c.MustGet("request_id") // panics if the key is missing
c.JSON(http.StatusOK, gin.H{"id": id, "v": v, "ok": ok, "must": must})
```

Results for a key that **does not exist**:

| Call | Result |
| --- | --- |
| `c.GetString("nope")` | `""` |
| `c.Get("nope")` | `nil, false` |
| `c.MustGet("nope")` | panic `key nope does not exist`, and an empty `500` response if only `gin.Recovery()` is installed |

Use `MustGet` only for data that the middleware on that route is certain to set (like `GetClaims` in the [JWT chapter](#jwt--middleware)). For optional data, use `Get`. Data in `c.Set` lives for one request and is then thrown away.

## Request ID

**What it is for:** finding one request among millions of log lines. A client reporting "that error just now" only needs to quote the ID from the response header, and we find its log right away.

Use the ID from the client if there is one (for example from a load balancer), otherwise create one:

```go
package main

import (
	"crypto/rand"
	"encoding/hex"

	"github.com/gin-gonic/gin"
)

func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" {
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b)
		}
		c.Set("request_id", id)  // for handlers and the logger
		c.Header("X-Request-ID", id) // for the client
		c.Next()
	}
}
```

| Request | `X-Request-ID` header in the response |
| --- | --- |
| no header | 16 random hex characters |
| `X-Request-ID: abc-123` | `abc-123` |

Accepting an ID from the client means its content is not trusted. If that ID ends up in the log, limit its length and characters here.

## A hand-written CORS

**What it is for:** letting a frontend on another domain (for example `https://app.example.com`) call this API from the browser. Without CORS headers, the browser blocks the response even though the server answered.

For a normal request, adding `Access-Control-Allow-Origin` is enough. For a "non-simple" request (method `PUT`/`DELETE`, an `Authorization` header, or a JSON body), the browser first sends a **preflight**: an `OPTIONS` request with an `Access-Control-Request-Method` header. The server must answer that preflight without running the handler.

```go
func CORS(origins ...string) gin.HandlerFunc {
	allowed := make(map[string]bool, len(origins))
	for _, o := range origins {
		allowed[o] = true
	}
	return func(c *gin.Context) {
		origin := c.GetHeader("Origin")
		if origin == "" || !allowed[origin] {
			c.Next() // not from a browser, or origin not allowed
			return
		}
		h := c.Writer.Header()
		h.Set("Access-Control-Allow-Origin", origin)
		h.Add("Vary", "Origin")

		isPreflight := c.Request.Method == http.MethodOptions &&
			c.GetHeader("Access-Control-Request-Method") != ""
		if isPreflight {
			h.Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE")
			h.Set("Access-Control-Allow-Headers", "Authorization, Content-Type")
			h.Set("Access-Control-Max-Age", "600")
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	}
}
```

(Add `"net/http"` to the imports.) The allowed origins are written out explicitly. Do not reflect any `Origin` back into `Allow-Origin` if the API uses cookies or credentials.

Results with `CORS("https://app.example.com")` on a router that only has `GET /items`:

| Request | Status | Response headers |
| --- | --- | --- |
| `GET /items`, `Origin: https://app.example.com` | 200 | `Access-Control-Allow-Origin: https://app.example.com`, `Vary: Origin` |
| `GET /items`, `Origin: https://evil.com` | 200 | no CORS headers (the browser will block it) |
| `OPTIONS /items` + `Access-Control-Request-Method: POST` | 204 | `Allow-Origin`, `Allow-Methods`, `Allow-Headers`, `Max-Age: 600` |

The preflight succeeds even though there is no `OPTIONS /items` route at all. The reason is that global middleware also runs for requests that have no route (see the order section above), and CORS answers it first. That is why CORS must be installed **globally** (`router.Use`), not on a group: a preflight carries no `Authorization`, so it has to be answered before the login middleware.

## Your own logger

**What it is for:** one log line per request in a format we choose (method, route, status, duration, request ID), ready to be read by machines or shipped to a logging system.

The built-in `gin.Logger()` writes colored text to the terminal. In production, structured logs with `log/slog` are more useful. This middleware reads the result of the request **after** `c.Next()`:

```go
package main

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"
)

func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(),
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"),
		)
	}
}
```

Output for three requests (with `RequestID` installed first):

```text
level=INFO msg=request method=GET path=/users/42 route=/users/:id status=200 latency=12.393798ms request_id=req-1
level=ERROR msg=request method=GET path=/bad route=/bad status=500 latency=181ns request_id=req-2
level=WARN msg=request method=GET path=/zzz route="" status=404 latency=60ns request_id=req-3
```

Log the `route` (`/users/:id`) and not only the `path` (`/users/42`): with `route` we can group logs or metrics per endpoint. Do not log the `Authorization` header, passwords, or raw bodies. The two middleware are installed in sequence: `router.Use(RequestID(), Logger(log))`. `RequestID` must come first so the ID exists when the logger reads it.

## Recovery: catching panics

**What it is for:** one panic in a handler (nil map, index out of range) must not kill the server or drop the connection without an answer. Recovery turns it into a `500` response.

`gin.Default()` already installs `gin.Recovery()`; with `gin.New()` we install it ourselves. The default answers `500` **without a body**. For a JSON body, use `gin.CustomRecovery`:

```go
router.Use(gin.CustomRecovery(func(c *gin.Context, recovered any) {
	c.AbortWithStatusJSON(500, gin.H{"error": "internal server error"})
}))
router.GET("/boom", func(c *gin.Context) { panic("db meledak") })
```

| Request | Status | Body | Log |
| --- | --- | --- | --- |
| `GET /boom` (default `gin.Recovery()`) | 500 | empty | `[Recovery] ... panic recovered: ...` + stack trace |
| `GET /boom` (the `CustomRecovery` above) | 500 | `{"error":"internal server error"}` | same |

Recovery still writes the panic and stack trace to the log (to `gin.DefaultErrorWriter`, which is stderr). The panic message only goes to the log and never to the client. Install Recovery **outermost** (first in `Use`) so panics in other middleware are caught too. How to map panics and other errors to a uniform response is covered in the [Error Handling chapter](#gin--error-handling).

## A suggested setup

```go
router := gin.New()
router.Use(
	gin.Recovery(),      // outermost: catches panics from everything inside
	RequestID(),         // ID ready before the log line is written
	Logger(log),
	CORS("https://app.example.com"),
)

api := router.Group("/api")
api.Use(AuthMiddleware())  // only for /api, see the JWT chapter
```

Middleware that already has its own chapter:

- Login with tokens: [JWT Middleware](#jwt--middleware).
- Limiting the number of requests per client: [Rate Limit Middleware](#rate-limit--middleware).
- Input validation is not done in middleware but in the handler with `binding` tags: [Validation](#gin-validation--pengantar).

Next: [Context, Goroutines & Timeouts](#gin--context) explains how to use `c` safely outside the handler.
