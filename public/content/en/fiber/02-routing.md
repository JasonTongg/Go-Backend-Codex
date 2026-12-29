**Routing** is the set of rules that answers: "which handler runs a request with this method to this path?". One route = method + path + handler (plus middleware if any). Every result in this chapter was measured with `app.Test` on Fiber v2.52.9.

## HTTP methods

**What it is for:** building a REST API. The method shows the intent of the request: read data (`GET`), create (`POST`), replace (`PUT`), change part of it (`PATCH`), delete (`DELETE`).

```go
app := fiber.New()

app.Get("/users", listUsers)
app.Post("/users", createUser)
app.Get("/users/:id", getUser)
app.Put("/users/:id", replaceUser)
app.Patch("/users/:id", updateUser)
app.Delete("/users/:id", deleteUser)
```

Other available methods: `app.Head`, `app.Options`, `app.Connect`, `app.Trace`, and two that are used for special cases:

| Fiber method | What it does |
| --- | --- |
| `app.All(path, h)` | register one handler for **all** standard methods |
| `app.Add(method, path, h)` | register a method taken from a string |

```go
app.All("/any", func(c *fiber.Ctx) error {
	return c.SendString(c.Method())
})
```

A custom method such as `PURGE` must first be declared in `fiber.Config` before `app.Add` can use it:

```go
app := fiber.New(fiber.Config{
	RequestMethods: append(fiber.DefaultMethods, "PURGE"),
})
app.Add("PURGE", "/cache", func(c *fiber.Ctx) error {
	return c.SendString("purged")
})
```

Measured results:

| Request | Status | Body |
| --- | --- | --- |
| `GET /any` | 200 | `GET` |
| `DELETE /any` | 200 | `DELETE` |
| `TRACE /any` | 200 | `TRACE` |
| `PURGE /cache` | 200 | `purged` |

A few things specific to Fiber:

- `app.Get` registers **`GET` and `HEAD` together**. A `HEAD /users` request is answered with `200` and an empty body without us writing anything. That is why the start banner counts two handlers for one `app.Get`.
- `app.All` registers the nine methods in `fiber.DefaultMethods`: `GET HEAD POST PUT DELETE CONNECT OPTIONS TRACE PATCH`.
- A method outside that list is rejected at registration. `app.Add("FOO", ...)` panics with `add: invalid http method FOO`. For a custom method like `PURGE`, add it through `fiber.Config.RequestMethods` first (as in the example above).

## Path parameters

**What it is for:** pointing at one record through the URL, for example `/users/42` or `/orders/9/items/3`.

Write `:name` in the path, then read it with `c.Params("name")`. The value is always a **string**.

```go
app.Get("/users/:id", func(c *fiber.Ctx) error {
	return c.SendString("id=" + c.Params("id"))
})

app.Get("/search/:a/:b", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("a") + "|" + c.Params("b"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /users/42` | 200 | `id=42` |
| `GET /search/x/y` | 200 | `x\|y` |
| `GET /users/` | 404 | `Cannot GET /users/` (the parameter must be filled) |
| `GET /users/a/b` | 404 | `Cannot GET /users/a/b` |
| `GET /users/a%2Fb` | 200 | `id=a%2Fb` |

One parameter matches only **one segment** (no `/`). An encoded slash (`%2F`) is not split and also **not decoded** by default; the value stays `a%2Fb`. If you want the path decoded, turn on `UnescapePath: true` in `fiber.Config`.

How to convert a string to a number and answer `400` when it is wrong is covered in the chapter [Reading the Request](#fiber--request).

Besides `/`, the characters `-` and `.` can also separate two parameters in one segment:

```go
app.Get("/flights/:from-:to", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("from") + " > " + c.Params("to"))
})

app.Get("/file/:name.:ext", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("name") + " + " + c.Params("ext"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /flights/CGK-DPS` | 200 | `CGK > DPS` |
| `GET /file/logo.png` | 200 | `logo + png` |

## Optional parameters, wildcard `*`, and plus `+`

**What it is for:** one route for several URL shapes (`/users` and `/users/42`), or catching the rest of a path of unknown length, for example `/files/images/2026/logo.png`.

```go
app.Get("/opt/:name?", func(c *fiber.Ctx) error {
	return c.SendString("name=[" + c.Params("name") + "]")
})

app.Get("/files/*", func(c *fiber.Ctx) error {
	return c.SendString("star=[" + c.Params("*") + "]")
})

app.Get("/plus/+", func(c *fiber.Ctx) error {
	return c.SendString("plus=[" + c.Params("+") + "]")
})

app.Get("/two/*/x/*", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("*1") + "," + c.Params("*2"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /opt` | 200 | `name=[]` |
| `GET /opt/ann` | 200 | `name=[ann]` |
| `GET /files/a/b.txt` | 200 | `star=[a/b.txt]` |
| `GET /files/` | 200 | `star=[]` |
| `GET /files` | 200 | `star=[]` |
| `GET /plus/a/b` | 200 | `plus=[a/b]` |
| `GET /plus/` | 404 | `Cannot GET /plus/` |
| `GET /two/a/x/b/c` | 200 | `a,b/c` |

The rules:

- `:name?` may be absent. When absent, `c.Params("name")` returns `""`. Give a default with the second argument: `c.Params("name", "anon")`.
- `*` captures **zero or more** characters, including `/`. The value has **no** leading `/` (`a/b.txt`, not `/a/b.txt`).
- `+` is like `*`, but needs **at least one** character. `/plus/` does not match.
- When there are several `*` or `+`, read them by number: `c.Params("*1")`, `c.Params("*2")`, `c.Params("+1")`.

## Parameter constraints

**What it is for:** rejecting parameters with the wrong shape right in the router, before they reach the handler. `/users/abc` for a route `:id<int>` becomes `404` immediately, so the handler does not need to check for a number.

Write the constraint inside `<...>` after the parameter name. Separate several constraints with `;`.

```go
h := func(c *fiber.Ctx) error {
	return c.SendString("ok " + c.Params("p"))
}

app.Get("/int/:p<int>", h)
app.Get("/rng/:p<int;min(1);max(10)>", h)
app.Get("/len/:p<minLen(3);maxLen(5)>", h)
app.Get("/re/:p<regex(^[a-z]{2}-[0-9]+$)>", h)
```

Measured results for various constraints:

| Constraint | Request | Status |
| --- | --- | --- |
| `<int>` | `/int/42` | 200 |
| `<int>` | `/int/-3` | 200 (a negative number is also an `int`) |
| `<int>` | `/int/abc` | 404 |
| `<int;min(1);max(10)>` | `/rng/5` | 200 |
| `<int;min(1);max(10)>` | `/rng/11` and `/rng/0` | 404 |
| `<minLen(3);maxLen(5)>` | `/len/abcd` | 200 |
| `<minLen(3);maxLen(5)>` | `/len/ab` and `/len/abcdef` | 404 |
| `<regex(^[a-z]{2}-[0-9]+$)>` | `/re/id-12` | 200 |
| `<regex(^[a-z]{2}-[0-9]+$)>` | `/re/ID-12` | 404 |
| `<alpha>` | `/alpha/abc` and `/alpha/a1` | 200 and 404 |
| `<bool>` | `/bool/true` and `/bool/yes` | 200 and 404 |
| `<float>` | `/float/1.5` and `/float/x` | 200 and 404 |
| `<guid>` | `/guid/123e4567-e89b-12d3-a456-426614174000` | 200 |
| `<datetime(2006-01-02)>` | `/date/2026-12-18` and `/date/18-12-2026` | 200 and 404 |
| `<range(5,10)>` | `/range/7` and `/range/11` | 200 and 404 |

Available constraints: `int`, `bool`, `float`, `alpha`, `guid`, `minLen(n)`, `maxLen(n)`, `len(n)`, `min(n)`, `max(n)`, `range(a,b)`, `datetime(layout)`, `regex(pattern)`.

An important note: a failed constraint produces **`404`**, not `400`. That fits an id that is simply not a number, but if you want a clear `400` message, skip the constraint and check in the handler yourself (see the chapter [Reading the Request](#fiber--request)).

## Route order: the first registered wins

**What it is for:** knowing why a static route sometimes "does not work". This is **different from a tree-based router** (which does not care about order): Fiber matches routes **in order, in the order they were registered**, and stops at the first match.

| Registration | `GET /users/new` | `GET /users/7` |
| --- | --- | --- |
| `/users/:id` first, then `/users/new` | `param new` | `param 7` |
| `/users/new` first, then `/users/:id` | `static new` | `param 7` |

In the first row the `/users/new` route **never runs**, because `/users/:id` already caught `new` as the id. The practical rule: **register the more specific (static) routes first, then the ones with parameters**.

```anim
{
  "title": "GET /users/new when /users/:id is registered first: the first match wins",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`GET /users/new`"},
    {"id": "r1", "label": "1. route", "sub": "`/users/:id`"},
    {"id": "r2", "label": "2. route", "sub": "`/users/new`"}
  ],
  "edges": [
    {"from": "req", "to": "r1"},
    {"from": "r1", "to": "r2", "label": "`c.Next()`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1"], "edges": ["req>r1"], "token": {"edge": "req>r1", "label": "request"}, "text": "Fiber matches routes in order, in the order they were registered: `/users/:id` is checked first."},
    {"nodes": ["r1"], "text": "`/users/:id` matches and catches `new` as the id, so the answer is `param new`."},
    {"nodes": ["r2"], "edges": ["r1>r2"], "text": "Fiber stops at the first match; the second route only runs if the first one calls `c.Next()`, so `/users/new` never runs."},
    {"nodes": ["r2"], "text": "If `/users/new` is registered first, the answer is `static new`: register static routes first, then the ones with parameters."}
  ]
}
```

Some other consequences of ordered matching:

- There is no panic on conflicts. Two routes on the same path may be registered: the first one wins. The second runs only if the first calls `c.Next()`.

  | Registration | `GET /a` |
  | --- | --- |
  | two `app.Get("/a", ...)` ("first" then "second") | `first` |
  | the first one does `return c.Next()` | `second` |

- Parameter names at the same position may differ between routes. `/u/:id` and `/u/:name/posts` are both registered: `GET /u/1` fills `id=1`, `GET /u/1/posts` fills `name=1`.
- A wrong route is only noticed when a request arrives, not at start. Get into the habit of writing tests for the important routes (chapter [Testing](#fiber--testing)).

## Route groups

**What it is for:** putting the same prefix (`/api/v1`) and the same middleware (for example authentication) in one place, instead of repeating them on every route.

```go
v1 := app.Group("/api/v1")
v1.Get("/ping", func(c *fiber.Ctx) error {
	return c.SendString("v1 ping")
})

admin := v1.Group("/admin")
admin.Get("/x", func(c *fiber.Ctx) error {
	return c.SendString("admin x")
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /api/v1/ping` | 200 | `v1 ping` |
| `GET /api/v1/admin/x` | 200 | `admin x` |

Groups can be nested. The prefix is joined from the outside in. Inside a handler, `c.Route().Path` returns the full path of the route (`/api/v1/ping`).

The alternative is `app.Route(prefix, fn)`, which writes all the routes of one prefix inside one function:

```go
app.Route("/orders", func(r fiber.Router) {
	r.Get("/", listOrders)
	r.Get("/:id", getOrder)
	r.Post("/", createOrder)
})
```

The result: both `GET /orders` and `GET /orders/` reach `listOrders`, `GET /orders/5` reaches `getOrder`, and `POST /orders` reaches `createOrder`.

A group with its own middleware, which runs before the routes inside the group:

```go
api := app.Group("/api", func(c *fiber.Ctx) error {
	c.Set("X-Api", "1")
	return c.Next()
})
api.Get("/ping", func(c *fiber.Ctx) error {
	return c.SendString("pong")
})
```

| Request | Status | `X-Api` header |
| --- | --- | --- |
| `GET /api/ping` | 200 | `1` |
| `GET /api/nope` | 404 | `1` |
| `GET /apix` | 404 | `1` |
| `GET /other` | 404 | (absent) |

Note two things: the group middleware also runs for paths under the prefix that **have no route** (`/api/nope`), and the prefix is matched as a **text prefix**, so `/apix` is caught too. The details of middleware order are in the chapter [Middleware](#fiber--middleware). For authentication and request limiting, see [JWT Middleware](#jwt--middleware) and [Rate Limit Middleware](#rate-limit--middleware).

## Mount: an app inside an app

**What it is for:** splitting a big application into several separate `*fiber.App` (for example a `users` module and a `billing` module), each of which can be tested on its own, then attaching them under one prefix.

```go
sub := fiber.New()
sub.Get("/hello", func(c *fiber.Ctx) error {
	return c.SendString("sub hello " + c.Path())
})

app := fiber.New()
app.Mount("/sub", sub)
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /sub/hello` | 200 | `sub hello /sub/hello` |
| `GET /hello` | 404 | `Cannot GET /hello` |

Inside a mounted app, `c.Path()` is still the full path. And **the sub-app's own `ErrorHandler` is used** for errors under its prefix: a sub-app with its own `ErrorHandler` answers `GET /s2/e` (a handler that does `return fmt.Errorf("x")`) with `SUB handler: x`, and `GET /s2/nope` with `SUB handler: Cannot GET /s2/nope`. The parent app uses its own `ErrorHandler` outside that prefix.

## 404 and 405

**What it is for:** making an API that always answers in the same format, including when the client uses the wrong address or the wrong method.

By default Fiber tells the two apart, and the answer is plain text:

| Request | Status | `Allow` header | Body |
| --- | --- | --- | --- |
| `GET /nope` | 404 | | `Cannot GET /nope` |
| `PUT /nope` | 404 | | `Cannot PUT /nope` |
| `PUT /users` (has `GET` and `POST`) | **405** | `GET, HEAD, POST` | `Method Not Allowed` |
| `POST /users/1` (has `PUT`, `DELETE`, `PATCH`) | **405** | `PUT, DELETE, PATCH` | `Method Not Allowed` |
| `OPTIONS /users` | 405 | `GET, HEAD, POST` | `Method Not Allowed` |

Unlike many other frameworks, `405` is **on by default** and the `Allow` header is filled automatically. These two answers are really **errors** (`*fiber.Error` with codes `404` and `405`) handed to the `ErrorHandler`. That means the best way to change their content is through the `ErrorHandler`:

```go
app := fiber.New(fiber.Config{
	ErrorHandler: func(c *fiber.Ctx, err error) error {
		code := fiber.StatusInternalServerError
		msg := "internal error"
		var fe *fiber.Error
		if errors.As(err, &fe) {
			code = fe.Code
			msg = fe.Message
		}
		return c.Status(code).JSON(fiber.Map{"error": msg})
	},
})
```

| Request | Status | `Allow` header | Body |
| --- | --- | --- | --- |
| `GET /nope` | 404 | | `{"error":"Cannot GET /nope"}` |
| `PUT /users` | 405 | `GET, HEAD, POST` | `{"error":"Method Not Allowed"}` |

The other way is a "catch-all" handler **at the very end**, after all the routes:

```go
app.Use(func(c *fiber.Ctx) error {
	return c.Status(fiber.StatusNotFound).JSON(fiber.Map{
		"error": "route not found",
	})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":"route not found"}` |
| `PUT /users` | **404** | `{"error":"route not found"}` |

Look at the second row: the catch-all handler also catches requests that should be `405`, so the `405` information and the `Allow` header are lost. If you want both to stay correct, use the `ErrorHandler`. The full `ErrorHandler` is covered in the chapter [Error Handling](#fiber--error-handling).

Global middleware attached with `app.Use(...)` **also runs for routes that do not exist**. In the middleware, `c.Next()` returns the error `Cannot GET /nope` (for 404) or `Method Not Allowed` (for 405), so a logger middleware can record it.

## Trailing slash and letter case

**What it is for:** avoiding confusing 404s caused by one extra `/` or a different letter case.

Two settings in `fiber.Config`:

| Field | Default | Effect |
| --- | --- | --- |
| `StrictRouting` | `false` | `/users` and `/users/` are treated as the **same**. When `true`, they differ |
| `CaseSensitive` | `false` | `/users` and `/USERS` are treated as the **same**. When `true`, they differ |

Registered routes: `/users` and `/docs/`. Measured results:

| Request | Default | `StrictRouting: true` | `CaseSensitive: true` |
| --- | --- | --- | --- |
| `GET /users` | 200 | 200 | 200 |
| `GET /users/` | 200 | **404** | 200 |
| `GET /USERS` | 200 | 200 | **404** |
| `GET /docs` | 200 | **404** | 200 |
| `GET /docs/` | 200 | 200 | 200 |
| `GET /users//` | 200 | 404 | 200 |
| `GET //users` | 404 | 404 | 404 |

In Fiber there is **no redirect** for a trailing slash: `/users/` is answered directly by the `/users` handler (status `200`, not `301`). If you want a strict API (one that tells `/users` and `/users/` apart), turn on `StrictRouting`. For a public API, the default is friendlier to clients.

## List all routes with GetRoutes

**What it is for:** building a route list automatically (for documentation, or for a test that makes sure the important routes are registered).

```go
for _, r := range app.GetRoutes(true) {
	fmt.Println(r.Method, r.Path)
}
```

The argument `true` filters out middleware (routes from `app.Use`) so only real routes appear. Example output for `app.Get("/users", ...)`, `app.Post("/users", ...)`, `app.Get("/users/:id", ...)`, `app.Delete("/users/:id", ...)`:

```text
GET /users
GET /users/:id
HEAD /users
HEAD /users/:id
POST /users
DELETE /users/:id
```

Every `fiber.Route` has `Method`, `Path`, `Name`, `Params` (the parameter names), and `Handlers`. Note the `HEAD` routes that `app.Get` creates automatically. Without the argument `true`, the list also contains the middleware routes (path `/`, for every method), so the result is noisier.

A route can be given a name and looked up again:

```go
app.Get("/users/:id", getUser).Name("user.get")

r := app.GetRoute("user.get")
fmt.Println(r.Path)
```

```text
/users/:id
```

Inside a handler, `c.Route().Path` and `c.Route().Name` give the pattern and name of the route that is running (`/users/:id` and `user.get` for `GET /users/3`). Useful for logs and metrics, because `/users/:id` is much tidier than thousands of paths `/users/1`, `/users/2`, and so on.
