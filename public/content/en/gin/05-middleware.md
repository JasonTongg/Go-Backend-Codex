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

### Pitfall: a header set after `c.Next()`

Because there is code "after the handler", it is tempting to send the measured time to the client as a header:

```go
start := time.Now()
c.Next()
c.Header("X-Response-Time", time.Since(start).String()) // never reaches the client
```

This compiles and raises no error, but the header is **not sent**. The reason is the order of an HTTP response: the status and headers always go out first, then the body. Once the body has started, the headers can no longer change.

Gin has a single rule: **the status and headers are sent when the body is first written. If nothing has written a body by the time the chain ends, Gin sends them at the end.**

| What the handler calls | Writes a body? | When the status and headers are sent |
| --- | --- | --- |
| `c.String(...)`, `c.JSON(...)` | yes | right then, just before the body |
| `c.Status(...)`, `c.Header(...)` | no | not yet, only recorded |
| (the middleware and handler chain ends) | | if not sent yet, sent now |

So the outcome depends on the handler, not on `c.Next()`:

**The handler uses `c.String(200, "a")`:**

1. The middleware calls `c.Next()`.
2. The handler writes the body. Gin sends the status and headers **at that moment**, then the body.
3. Back in the middleware, `c.Header("X-Late", "1")` is called. The headers already went out in step 2, so `X-Late` is **missing** from the response.

```anim
{
  "title": "The handler uses c.String: the X-Late header is too late",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler", "sub": "`c.String(200, \"a\")`"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "client", "label": "status + headers + body"},
    {"from": "h", "to": "mw", "label": "back", "dashed": true},
    {"from": "mw", "to": "mw", "label": "`c.Header(\"X-Late\", \"1\")`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "The middleware calls `c.Next()`."},
    {"nodes": ["h"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "body"}, "text": "The handler writes the body; Gin sends the status and headers at that moment, then the body."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "back"}, "text": "The handler is done, and control returns to the line after `c.Next()` in the middleware."},
    {"nodes": ["mw"], "edges": ["mw>mw"], "text": "`c.Header(\"X-Late\", \"1\")` is called, but the headers already went out in step 2, so `X-Late` is missing from the response."}
  ]
}
```

**The handler only uses `c.Status(200)`:**

1. The middleware calls `c.Next()`.
2. The handler only records the status. Nothing is sent yet.
3. Back in the middleware, `c.Header("X-Late", "1")` is still recorded in time.
4. The chain ends. Gin sends the status and headers now, so `X-Late` is **present** in the response.

```anim
{
  "title": "The handler only uses c.Status: the X-Late header is still in time",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler", "sub": "`c.Status(200)`"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "h", "label": "status recorded"},
    {"from": "h", "to": "mw", "label": "back", "dashed": true},
    {"from": "mw", "to": "mw", "label": "`c.Header(\"X-Late\", \"1\")`"},
    {"from": "mw", "to": "client", "label": "end of chain: status + headers"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "The middleware calls `c.Next()`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "The handler only records the status; nothing is sent yet."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "back"}, "text": "The handler is done, and control returns to the line after `c.Next()` in the middleware."},
    {"nodes": ["mw"], "edges": ["mw>mw"], "text": "`c.Header(\"X-Late\", \"1\")` is still recorded in time."},
    {"nodes": ["client"], "edges": ["mw>client"], "token": {"edge": "mw>client", "label": "header"}, "text": "The chain ends; Gin sends the status and headers now, so `X-Late` is present in the response."}
  ]
}
```

| Handler | `X-Late` set after `c.Next()` |
| --- | --- |
| `c.String(200, "a")` | missing from the response |
| `c.Status(200)` | present |

Almost every handler writes a body (`c.JSON`, `c.String`), so in practice treat it as **headers cannot be added after `c.Next()`**. Set the headers you already know **before** `c.Next()` (for example `X-Request-Id` in the [Request ID](#gin--middleware) section). Values only known once the handler is done, such as the processing time, status, or body size, belong in the log, like the `Timing` example above.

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

```anim
{
  "title": "Middleware order for GET /api/ping: in from the outside to the inside, out from the inside to the outside",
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
    {"nodes": ["g"], "edges": ["req>g"], "token": {"edge": "req>g", "label": "request"}, "text": "1. global in: the middleware attached first sits in the outermost layer, so it runs first."},
    {"nodes": ["gr"], "edges": ["g>gr"], "token": {"edge": "g>gr", "label": "in"}, "text": "2. group in: `global` calls `c.Next()`, then the group middleware runs."},
    {"nodes": ["r"], "edges": ["gr>r"], "token": {"edge": "gr>r", "label": "in"}, "text": "3. route in."},
    {"nodes": ["h"], "edges": ["r>h"], "token": {"edge": "r>h", "label": "in"}, "text": "4. the handler runs."},
    {"nodes": ["r"], "edges": ["h>r"], "token": {"edge": "h>r", "label": "out"}, "text": "5. route out: the code after `c.Next()` in the route middleware runs."},
    {"nodes": ["gr"], "edges": ["r>gr"], "token": {"edge": "r>gr", "label": "out"}, "text": "6. group out."},
    {"nodes": ["g"], "edges": ["gr>g"], "token": {"edge": "gr>g", "label": "out"}, "text": "7. global out, last of all."}
  ]
}
```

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

```anim
{
  "title": "API key middleware: reject with 401, or pass on to the handler",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "request"},
    {"id": "key", "label": "`X-API-Key` matches?", "kind": "decision"},
    {"id": "r401", "label": "401", "sub": "`{\"error\":\"unauthorized\"}`", "kind": "end"},
    {"id": "next", "label": "`c.Next()`"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "req", "to": "key"},
    {"from": "key", "to": "r401", "label": "no", "beside": true},
    {"from": "key", "to": "next", "label": "yes"},
    {"from": "next", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req", "key"], "edges": ["req>key"], "token": {"edge": "req>key", "label": "request"}, "text": "The `APIKey` middleware reads the `X-API-Key` header and compares it with the right key."},
    {"nodes": ["r401"], "edges": ["key>r401"], "token": {"edge": "key>r401", "label": "401"}, "text": "No match: `c.AbortWithStatusJSON(401, ...)` writes `401` and stops the chain, so the handler doesn't run."},
    {"nodes": ["key", "r401"], "edges": ["key>r401"], "text": "`return` right after it is still required: `Abort` only prevents the next handlers, the lines after it in the same function still run."},
    {"nodes": ["next"], "edges": ["key>next"], "token": {"edge": "key>next", "label": "request"}, "text": "A match: the middleware calls `c.Next()`."},
    {"nodes": ["h"], "edges": ["next>h"], "token": {"edge": "next>h", "label": "request"}, "text": "The next handler runs and answers the request."}
  ]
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

## CORS with gin-contrib/cors

**What it is for:** letting a frontend on another domain call this API from the browser. For example, a React frontend on `http://localhost:3000` or `https://app.example.com` calling a Gin API on `https://api.example.com`. Without CORS headers, the browser blocks the response even though the server answered.

### How CORS works, briefly

The browser only lets JavaScript read responses from the **same origin**. An origin is the protocol, domain, and port together. So `http://localhost:3000` and `http://localhost:8080` are different origins because the ports differ.

When a frontend calls another origin, the browser adds an `Origin` header (for example `Origin: https://app.example.com`). The server must answer with the permission header `Access-Control-Allow-Origin`. If that permission is missing, the browser hides the response from JavaScript.

For requests that are "not simple" (`PUT`/`PATCH`/`DELETE`, an `Authorization` header, or a JSON body), the browser first sends a **preflight**: an `OPTIONS` request that asks for permission. The real request is only sent if the preflight is allowed.

| Step | What the browser sends | Server reply |
| --- | --- | --- |
| 1. Preflight | `OPTIONS /api/items`<br>`Origin: https://app.example.com`<br>`Access-Control-Request-Method: POST`<br>`Access-Control-Request-Headers: authorization, content-type` | `204` + `Access-Control-Allow-Origin`, `Allow-Methods`, `Allow-Headers` |
| 2. Real request | `POST /api/items` + token + JSON body | `201` + `Access-Control-Allow-Origin` |

```anim
{
  "title": "CORS preflight: the browser asks for permission first, then sends the real request",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser", "sub": "`app.example.com`"},
    {"id": "srv", "label": "server", "sub": "API"}
  ],
  "edges": [
    {"from": "br", "to": "srv", "label": "`OPTIONS /api/items`"},
    {"from": "srv", "to": "br", "label": "204 + CORS permission"},
    {"id": "real", "from": "br", "to": "srv", "label": "`POST /api/items`"},
    {"id": "created", "from": "srv", "to": "br", "label": "201 + Allow-Origin"}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["br>srv"], "token": {"edge": "br>srv", "label": "preflight"}, "text": "The request is \"not simple\" (a token and a JSON body), so the browser first sends an `OPTIONS` preflight with `Origin` and `Access-Control-Request-Method: POST`."},
    {"nodes": ["srv"], "edges": ["srv>br"], "token": {"edge": "srv>br", "label": "204"}, "text": "The server replies `204` with `Access-Control-Allow-Origin`, `Allow-Methods`, and `Allow-Headers`."},
    {"nodes": ["br"], "edges": ["real"], "token": {"edge": "real", "label": "POST"}, "text": "The preflight is allowed, so only now does the browser send the real request: `POST /api/items` with the token and JSON body."},
    {"nodes": ["srv"], "edges": ["created"], "token": {"edge": "created", "label": "201"}, "text": "The server replies `201` with `Access-Control-Allow-Origin`; without that permission, the browser hides the response from JavaScript."}
  ]
}
```

CORS only applies in the browser. curl, Postman, mobile apps, and other servers do not know about CORS. That is why CORS is **not** API security: for that, still use login (JWT) and rate limiting.

### Install the library

There is no need to write a CORS middleware yourself. Use `github.com/gin-contrib/cors`, the official library from the gin-contrib organization:

```bash
go get github.com/gin-contrib/cors
```

The example below was tested with gin-contrib/cors **v1.7.9** and Gin v1.12.0. Versions v1.7.10 and later require Go 1.26.10 or newer. If your Go is older, use `go get github.com/gin-contrib/cors@v1.7.9`.

```go
import (
	"time"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

router := gin.New()
router.Use(cors.New(cors.Config{
	AllowOrigins:     []string{"https://app.example.com", "http://localhost:3000"},
	AllowMethods:     []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
	AllowHeaders:     []string{"Authorization", "Content-Type"},
	ExposeHeaders:    []string{"X-Request-ID"},
	AllowCredentials: true,
	MaxAge:           10 * time.Minute,
}))

api := router.Group("/api", AuthMiddleware()) // login goes AFTER CORS
api.GET("/items", listItems)
api.POST("/items", createItem)
```

What each field means and the header it produces:

| Field | Value in the example | Response header | What it tells the browser |
| --- | --- | --- | --- |
| `AllowOrigins` | `https://app.example.com`, `http://localhost:3000` | `Access-Control-Allow-Origin` | which websites may read the response |
| `AllowMethods` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `Access-Control-Allow-Methods` | which methods may be used (answered in the preflight) |
| `AllowHeaders` | `Authorization`, `Content-Type` | `Access-Control-Allow-Headers` | which headers the frontend may send, such as a token |
| `ExposeHeaders` | `X-Request-ID` | `Access-Control-Expose-Headers` | which response headers JavaScript may **read**. Without it, JavaScript can only read basic headers such as `Content-Type` |
| `AllowCredentials` | `true` | `Access-Control-Allow-Credentials: true` | cookies or login may be sent along |
| `MaxAge` | `10 * time.Minute` | `Access-Control-Max-Age: 600` | the preflight result is kept for 600 seconds, so the browser does not ask again on every request |

The library also adds `Vary: Origin` automatically. That header tells caches (a CDN or proxy) that the response differs by `Origin`, so a response for one origin is not served to another.

### CORS does not require a token

In the example above, every request to `/api/items` passes **two different guards**, in order:

```anim
{
  "title": "Two guards in order before the handler: CORS, then AuthMiddleware",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`/api/items`"},
    {"id": "cors", "label": "1. CORS", "sub": "checks Origin"},
    {"id": "auth", "label": "2. AuthMiddleware", "sub": "checks the token"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "req", "to": "cors"},
    {"from": "cors", "to": "auth"},
    {"from": "auth", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>cors"], "token": {"edge": "req>cors", "label": "request"}, "text": "A request to `/api/items` comes in and meets the first guard, CORS."},
    {"nodes": ["cors"], "text": "CORS checks the `Origin` header: is the calling website on the list? If not, the answer is 403."},
    {"nodes": ["cors"], "edges": ["cors>auth"], "token": {"edge": "cors>auth", "label": "request"}, "text": "Past CORS, the request moves on to the second guard, `AuthMiddleware()` on the `/api` group."},
    {"nodes": ["auth"], "text": "`AuthMiddleware()` checks the `Authorization` header: is there a token? If not, the answer is 401."},
    {"nodes": ["h"], "edges": ["auth>h"], "token": {"edge": "auth>h", "label": "request"}, "text": "Past both guards, the request reaches the handler."}
  ]
}
```

| Guard | Installed with | What it checks | If it fails |
| --- | --- | --- | --- |
| 1. CORS | `router.Use(cors.New(...))` | the `Origin` header: is the calling website on the list | 403 |
| 2. Login | `router.Group("/api", AuthMiddleware())` | the `Authorization` header: is there a token | 401 |

CORS only looks at "which website this request comes from". It never checks a token. What requires a token is `AuthMiddleware()` on the `/api` group.

The field `AllowHeaders: []string{"Authorization", ...}` is often mistaken for "a token is required". It does not mean that. It is only a **permission** from the server to the browser: the frontend **may** include an `Authorization` header. Without that permission, the browser forbids the frontend from sending a token to our API.

| | `AllowHeaders: Authorization` (CORS) | `AuthMiddleware()` |
| --- | --- | --- |
| Nature | permission | requirement |
| Meaning | the frontend **may** send a token | the request **must** carry a token |
| If it is missing | the browser forbids the frontend from sending a token | every request gets through without a token |

If your API has no login, install CORS without a login group. Requests from allowed origins get 200 right away, with no token. `Authorization` in `AllowHeaders` and `AllowCredentials` can be removed too, because there is no token or cookie to send:

```go
router.Use(cors.New(cors.Config{
	AllowOrigins: []string{"https://app.example.com"},
	AllowMethods: []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
	AllowHeaders: []string{"Content-Type"},
}))
router.GET("/api/items", listItems) // no login
```

### Test results

The example router above uses `AuthMiddleware`, so most requests below are **given a token on purpose** so they get past guard 2. That way what you see is the effect of CORS alone. The last column shows which guard decided the result.

| Request | Status | CORS headers in the response | Decided by |
| --- | --- | --- | --- |
| `GET /api/items`, `Origin: https://app.example.com`, with token | 200 | `Allow-Origin: https://app.example.com`, `Allow-Credentials: true`, `Expose-Headers: X-Request-Id`, `Vary: Origin` | CORS passes, login passes, handler runs |
| `GET /api/items`, `Origin: https://evil.com`, with token | 403 | none, empty body | **CORS** rejects, login never runs |
| `GET /api/items` without `Origin` (curl, Postman), with token | 200 | none (not needed) | CORS is skipped because it is not a browser, login passes |
| `OPTIONS /api/items`, `Origin: https://app.example.com`, `Access-Control-Request-Method: POST` | 204 | `Allow-Origin`, `Allow-Methods: GET,POST,PUT,PATCH,DELETE`, `Allow-Headers: Authorization,Content-Type`, `Allow-Credentials: true`, `Max-Age: 600` | **CORS** answers right away, login does not run |
| `OPTIONS /api/items`, `Origin: https://evil.com`, `Access-Control-Request-Method: POST` | 403 | none | **CORS** rejects |
| `GET /api/items`, `Origin: https://app.example.com`, **without** token | 401 | `Allow-Origin` is still there | CORS passes, **login** rejects |

What to notice in that table:

- **An origin that is not on the list gets 403 right away**, and the handler does not run. Requests from curl or Postman carry no `Origin`, so they work as usual.
- **The preflight gets 204 even though we never wrote an `OPTIONS /api/items` route.** Global middleware also runs for requests that have no route (see the order section above), and CORS answers first.
- **The 401 response still carries the CORS header.** So the frontend's JavaScript can read the 401 error and, for example, send the user to the login page. Without the header, the frontend only sees "CORS error" and cannot tell why.

### It must be global, before login

Results for an `OPTIONS /api/items` preflight from an allowed origin, with `cors.New` in different places:

| Where `cors.New(...)` is | Preflight status |
| --- | --- |
| `router.Use(...)` (global), before the login group | 204 |
| inside the `/api` group (`router.Group("/api", cors.New(...))`) | 404 |

If CORS is on a group, the preflight ends in 404. The reason is that group middleware only runs when a route matches, and there is no `OPTIONS /api/items` route. On top of that, a preflight carries no `Authorization` header. If the login middleware runs first, the preflight is rejected with 401. So install CORS with `router.Use` and put it before the login middleware.

### Common mistakes

1. **`cors.Default()` is only for learning.** It allows **every** origin (`Access-Control-Allow-Origin: *`). In production, list the origins one by one.
2. **`AllowAllOrigins: true` (or `AllowOrigins: []string{"*"}`) together with `AllowCredentials: true` is not rejected by the library**, but the browser rejects it. The test produced `Allow-Origin: *` together with `Allow-Credentials: true`, and the browser refuses the response to a request that carries cookies or login when `Allow-Origin` is `*`. If you need credentials, name the origins.
3. **`cors.New(cors.Config{})` with no origin at all panics** when the server starts, with the message `conflict settings: all origins disabled`. Fill in at least `AllowOrigins`.
4. **Take the origin list from config**, for example through [Viper](#viper--pengantar), so development (`http://localhost:3000`) and production (`https://app.example.com`) can differ without changing code:

```go
router.Use(cors.New(cors.Config{
	AllowOrigins: cfg.CORS.Origins, // from config.yaml or an environment variable
	AllowMethods: []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
	AllowHeaders: []string{"Authorization", "Content-Type"},
}))
```

If the origin rules are more complex, for example every subdomain `*.example.com` or a list stored in a database, use the `AllowOriginFunc` field. It holds a `func(origin string) bool` that decides which origins are allowed.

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
	cors.New(cors.Config{ // CORS before login, see the CORS section above
		AllowOrigins: []string{"https://app.example.com"},
		AllowMethods: []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
		AllowHeaders: []string{"Authorization", "Content-Type"},
	}),
)

api := router.Group("/api")
api.Use(AuthMiddleware())  // only for /api, see the JWT chapter
```

Middleware that already has its own chapter:

- Login with tokens: [JWT Middleware](#jwt--middleware).
- Limiting the number of requests per client: [Rate Limit Middleware](#rate-limit--middleware).
- Input validation is not done in middleware but in the handler with `binding` tags: [Validation](#gin-validation--pengantar).

Next: [Request Flow & Goroutines](#gin--alur-request) explains how one request travels through middleware, handler, usecase, and repository.
