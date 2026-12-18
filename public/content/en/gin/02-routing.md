**Routing** is the set of rules that answers: "a request with this method to this path is handled by which handler?". One route = method + path + handler (plus middleware, if any).

## HTTP methods

**What it is for:** building a REST API. The method shows the intent of the request: read data (`GET`), create (`POST`), replace (`PUT`), change part of it (`PATCH`), delete (`DELETE`).

```go
r := gin.New()

r.GET("/users", listUsers)
r.POST("/users", createUser)
r.GET("/users/:id", getUser)
r.PUT("/users/:id", replaceUser)
r.PATCH("/users/:id", updateUser)
r.DELETE("/users/:id", deleteUser)
```

Other available methods: `r.HEAD`, `r.OPTIONS`, and two that are used for special cases:

| Gin method | What it does |
| --- | --- |
| `r.Any(path, h)` | registers one handler for **all** standard methods (`GET`, `POST`, `PUT`, `PATCH`, `HEAD`, `OPTIONS`, `DELETE`, `CONNECT`, `TRACE`) |
| `r.Handle(method, path, h)` | registers a method given as a string, including non-standard methods |

```go
r.Any("/any", func(c *gin.Context) {
	c.String(200, c.Request.Method)
})

r.Handle("PURGE", "/cache", func(c *gin.Context) {
	c.String(200, "purged")
})
```

Measured results:

| Request | Status | Body |
| --- | --- | --- |
| `GET /any` | 200 | `GET` |
| `DELETE /any` | 200 | `DELETE` |
| `PURGE /cache` | 200 | `purged` |

`r.Handle` rejects a method that is not a valid uppercase one: `r.Handle("get", ...)` panics with `http method get is not valid`.

## Path parameters

**What it is for:** pointing at one piece of data through the URL, such as `/users/42` or `/orders/9/items/3`.

Write `:name` in the path, then read it with `c.Param("name")`. The value is always a **string**.

```go
r.GET("/users/:id", func(c *gin.Context) {
	c.String(200, "id="+c.Param("id"))
})

r.GET("/search/:a/:b", func(c *gin.Context) {
	c.String(200, c.Param("a")+"|"+c.Param("b"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /users/42` | 200 | `id=42` |
| `GET /search/x/y` | 200 | `x\|y` |
| `GET /users/` | 301 | redirect to `/users` (see the trailing slash section) |

A parameter matches only **one segment** (no `/`). `/users/a/b` does not match `/users/:id`. A path containing `%2F` (an encoded slash) does not match by default either, and the result is `404`.

How to turn the string into a number and reply `400` when it is wrong is covered in the [Reading the Request](#gin--request) chapter.

## Wildcard `*path`

**What it is for:** capturing the rest of a path whose length is not known, for example `/files/images/2026/logo.png`, or forwarding every request to another application.

```go
r.GET("/files/*path", func(c *gin.Context) {
	c.String(200, "path="+c.Param("path"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /files/a/b.txt` | 200 | `path=/a/b.txt` |
| `GET /files/` | 200 | `path=/` |
| `GET /files` | 301 | redirect to `/files/` |

Note: the wildcard value **starts with `/`**, so it is `/a/b.txt`, not `a/b.txt`. A wildcard must be at the end of the path.

## Route conflict rules (Gin v1.12.0)

**What it is for:** knowing why the program panics right at startup with a message like `conflicts with existing...`. Route conflicts are detected **when the route is registered**, not when a request arrives, so this mistake shows up as soon as the server starts.

Every result in this table was measured directly on Gin v1.12.0:

| Registration | Result |
| --- | --- |
| `/users/new` + `/users/:id` | allowed. The static path wins for `/users/new` |
| `/users/:id` then `/users/new` | allowed, registration order does not matter |
| `/users/:id` + `/users/:name` | panic: the parameter name must be the same at the same position |
| `/users/:id/posts` + `/users/me/likes` | allowed |
| `/f/:id` + `/f/*rest` | panic: a parameter and a catch-all cannot be at the same position |
| `/assets/logo` + `/assets/*f` | panic: a static path cannot sit next to a catch-all |
| `/f/*rest/x` | panic: a catch-all is only allowed at the end of the path |
| `/f/:` | panic: a parameter name must not be empty |
| the same route registered twice | panic: `handlers are already registered for path '/a'` |

An example of a real panic message:

```text
':name' in new path '/users/:name' conflicts with existing wildcard ':id' in existing prefix '/users/:id'
```

Results for `/users/new` + `/users/:id`:

| Request | Status | Body |
| --- | --- | --- |
| `GET /users/new` | 200 | the `new` handler |
| `GET /users/7` | 200 | the `:id` handler, `id=7` |
| `GET /users/new2` | 200 | the `:id` handler, `id=new2` |

So the practical rule is: **a static path is always preferred** over a parameter, and the parameter name at the same position must be consistent across all routes.

## Route groups

**What it is for:** putting a shared prefix (`/api/v1`) and shared middleware (for example authentication) in one place, instead of repeating them on every route.

```go
v1 := r.Group("/api/v1")
{
	v1.GET("/ping", func(c *gin.Context) { c.String(200, "v1 ping") })

	admin := v1.Group("/admin")
	admin.GET("/x", func(c *gin.Context) { c.String(200, "v1 admin x") })
}
```

The curly braces `{ }` are only a writing style so the contents of the group are easy to see. They mean nothing to the compiler.

| Request | Status | Body |
| --- | --- | --- |
| `GET /api/v1/ping` | 200 | `v1 ping` |
| `GET /api/v1/admin/x` | 200 | `v1 admin x` |

Groups can be nested. Prefixes are joined from the outside in, and `g.BasePath()` returns the full prefix (`/a/b` for `r.Group("/a").Group("/b")`).

A group also inherits middleware from the group above it. A group with its own middleware is written like this:

```go
api := r.Group("/api", gin.Logger())
api.Use(gin.Recovery())
```

The details of middleware order are covered in the [Middleware](#gin--middleware) chapter. For authentication and request limiting, see [JWT Middleware](#jwt--middleware) and [Rate Limit Middleware](#rate-limit--middleware).

## 404 and 405

**What it is for:** making an API that always answers in the same format, including when a client uses the wrong address or the wrong method.

By default, a route that does not exist gets a plain text answer:

| Request | Status | Content-Type | Body |
| --- | --- | --- | --- |
| `GET /nope` | 404 | `text/plain` | `404 page not found` |
| `PUT /users` (only GET and POST exist) | **404** | `text/plain` | `404 page not found` |

Look at the second row: **by default Gin answers `404`, not `405`**, even though the path exists with another method. We have to turn on `HandleMethodNotAllowed` to get `405`:

```go
r.HandleMethodNotAllowed = true
```

The result once it is turned on:

| Request | Status | `Allow` header | Body |
| --- | --- | --- | --- |
| `PUT /users` | 405 | `GET, POST` | `405 method not allowed` |
| `POST /users/42` | 405 | `GET, PUT, PATCH, DELETE` | `405 method not allowed` |
| `GET /nope` | 404 | | `404 page not found` |

The `Allow` header is filled automatically with the methods that really exist for that path.

To change what the answer contains, use `NoRoute` and `NoMethod`:

```go
r.NoRoute(func(c *gin.Context) {
	c.JSON(404, gin.H{"error": "route not found"})
})

r.NoMethod(func(c *gin.Context) {
	c.JSON(405, gin.H{"error": "method not allowed"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":"route not found"}` |
| `PUT /users` | 405 | `{"error":"method not allowed"}` |

Important note: `NoMethod` is only used when `HandleMethodNotAllowed = true`. Without it, `PUT /users` falls through to `NoRoute`.

A consistent error format for the whole API is covered in the [Error Handling](#gin--error-handling) chapter.

## Trailing slash and path fixing

**What it is for:** avoiding a confusing 404 caused by a single `/` character, and knowing when this redirect behavior gets in the way (for example for clients that do not follow redirects).

Two settings on `*gin.Engine`:

| Field | Default | Effect |
| --- | --- | --- |
| `RedirectTrailingSlash` | `true` | `/users/` is redirected to `/users` (or the other way around), if one of them exists |
| `RedirectFixedPath` | `false` | Gin tries to fix the path (upper/lower case, double slashes) and then redirects |

With the defaults, the route `/users` is registered and `/users/` is not:

| Request | Status | `Location` header |
| --- | --- | --- |
| `GET /users/` | 301 | `/users` |
| `GET /users/42/` | 301 | `/users/42` |
| `POST /users/` | 307 | `/users` |

The rule: `GET` uses `301`, other methods use `307` so the method and body stay the same when the client follows the redirect.

If `RedirectTrailingSlash = false`, `GET /users/` becomes `404` right away (or our `NoRoute` handler).

With `RedirectFixedPath = true`:

| Request | Status | `Location` header |
| --- | --- | --- |
| `GET /USERS` | 301 | `/users` |
| `GET /users//42` | 301 | `/users/42` |
| `GET /api/v1/PING` | 301 | `/api/v1/ping` |

Without that setting, `GET /USERS` and `GET /users//42` are both `404`. Gin routes are **case sensitive**.

## Listing all routes with r.Routes()

**What it is for:** producing a route list automatically (for documentation, or for a test that makes sure important routes are registered).

```go
for _, ri := range r.Routes() {
	fmt.Println(ri.Method, ri.Path, ri.Handler)
}
```

Example output (shortened):

```text
GET /api/v1/ping main.main.func12
GET /users main.main.func1
GET /users/:id main.main.func3
POST /users main.main.func2
PUT /users/:id main.main.func4
DELETE /users/:id main.main.func6
```

Each `gin.RouteInfo` has `Method`, `Path`, `Handler` (the function name), and `HandlerFunc`. A route registered with `r.Any` appears once per method.

## Route order and 404 vs 405 answers

**What it is for:** not getting confused when debugging "why is my route not working".

- The order of **registration** does not change which route matches. The router uses a tree, not an ordered list. Only the shape of the path decides (static before parameter).
- The order of **middleware** matters a lot, but that belongs to the [Middleware](#gin--middleware) chapter, not routing.
- One path can have many methods. If the path exists but the method does not, the answer is `404` (default) or `405` (when `HandleMethodNotAllowed = true`).
- Global middleware attached with `r.Use(...)` **also runs for a 404**, because Gin runs the middleware chain before `NoRoute`. This is why the request log still records the `404`.
