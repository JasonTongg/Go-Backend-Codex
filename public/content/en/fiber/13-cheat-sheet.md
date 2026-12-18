A quick-lookup summary of Fiber syntax. Each section shows several versions of the syntax for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, just hover over a card to peek at its explanation. Cards marked ★ with a colored border are the recommended version. Full explanations are in each chapter.

All code on this page was compiled with Go 1.26 and Fiber v2.52.9, and the behaviour named under **Watch out** was tried with `app.Test` or a real server.

```guide
{
  "q": "What code are you looking for?",
  "options": [
    {
      "label": "Getting started and routing",
      "hint": "fiber.New · Group · Use",
      "q": "About what?",
      "options": [
        {
          "label": "Creating the app",
          "hint": "fiber.New · Listen",
          "cards": [
            "Creating the app and Config / fiber.New with Config ★",
            "Creating the app and Config / First server: Listen"
          ]
        },
        {
          "label": "Config that changes behaviour",
          "hint": "Immutable · BodyLimit",
          "cards": [
            "Creating the app and Config / Immutable: safe-to-keep values"
          ]
        },
        {
          "label": "Routes and parameters",
          "hint": ":id · :id? · * · <int>",
          "cards": [
            "Routing / Methods and path parameters ★",
            "Routing / Optional, wildcard, constraint"
          ]
        },
        {
          "label": "Route groups (/api/v1)",
          "hint": "Group · Route",
          "cards": [
            "Routing / Route groups ★"
          ]
        },
        {
          "label": "404 and 405",
          "hint": "ErrorHandler · app.Use",
          "cards": [
            "Routing / 404 and 405 through ErrorHandler ★",
            "Routing / 404 with a last app.Use"
          ]
        },
        {
          "label": "Trailing slash and letter case",
          "hint": "StrictRouting · CaseSensitive",
          "cards": [
            "Routing / StrictRouting and CaseSensitive"
          ]
        },
        {
          "label": "Listing the routes",
          "hint": "app.GetRoutes()",
          "cards": [
            "Routing / Listing routes: GetRoutes"
          ]
        }
      ]
    },
    {
      "label": "Reading the request",
      "hint": "Params · Query · BodyParser",
      "q": "Where does the data come from?",
      "options": [
        {
          "label": "Path parameter as a number",
          "hint": "ParamsInt",
          "cards": [
            "Reading the request / Path parameter + ParamsInt ★"
          ]
        },
        {
          "label": "Query string",
          "hint": "Query · QueryInt · Queries",
          "cards": [
            "Reading the request / Query string ★"
          ]
        },
        {
          "label": "Headers and cookies",
          "hint": "c.Get · c.Cookies",
          "cards": [
            "Reading the request / Headers and cookies"
          ]
        },
        {
          "label": "HTML form",
          "hint": "FormValue",
          "cards": [
            "Reading the request / Form fields"
          ]
        },
        {
          "label": "Bind to a struct",
          "hint": "QueryParser · BodyParser",
          "cards": [
            "Reading the request / Parsers into a struct"
          ]
        },
        {
          "label": "Raw body",
          "hint": "Body · BodyRaw",
          "cards": [
            "Reading the request / Raw body"
          ]
        },
        {
          "label": "Client IP and proxies",
          "hint": "IP · ProxyHeader · TrustedProxies",
          "cards": [
            "Reading the request / Client IP and proxies ★"
          ]
        },
        {
          "label": "Keeping request values",
          "hint": "utils.CopyString · Immutable",
          "cards": [
            "Reading the request / ctx values after the handler ends ★",
            "Creating the app and Config / Immutable: safe-to-keep values"
          ]
        }
      ]
    },
    {
      "label": "Writing the response",
      "hint": "JSON · SendString · SendFile · SSE",
      "q": "Which response?",
      "options": [
        {
          "label": "Plain JSON",
          "hint": "c.JSON · fiber.Map",
          "cards": [
            "Response / JSON: fiber.Map or struct ★"
          ]
        },
        {
          "label": "Text, bytes, 204",
          "hint": "SendString · Send · SendStatus",
          "cards": [
            "Response / String, Send, Status"
          ]
        },
        {
          "label": "Headers and cookies",
          "hint": "Set · Append · Cookie",
          "cards": [
            "Response / Headers and cookies"
          ]
        },
        {
          "label": "Redirect",
          "hint": "c.Redirect",
          "cards": [
            "Response / Redirect"
          ]
        },
        {
          "label": "Files and downloads",
          "hint": "SendFile · Download",
          "cards": [
            "Response / Files and downloads"
          ]
        },
        {
          "label": "Streaming or SSE",
          "hint": "SetBodyStreamWriter",
          "cards": [
            "Response / Streaming and SSE"
          ]
        },
        {
          "label": "Uniform response shape",
          "hint": "OK() · Fail() helper",
          "cards": [
            "Response / Uniform envelope ★"
          ]
        }
      ]
    },
    {
      "label": "Middleware",
      "hint": "Next · Locals · cors · timeout",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Write a middleware",
          "hint": "fiber.Handler · c.Next",
          "cards": [
            "Middleware / Writing middleware ★"
          ]
        },
        {
          "label": "Reject a request",
          "hint": "return fiber.ErrUnauthorized",
          "cards": [
            "Middleware / Stopping the chain"
          ]
        },
        {
          "label": "Attach middleware",
          "hint": "Use · Group · route",
          "cards": [
            "Middleware / Attaching: global, prefix, group, route"
          ]
        },
        {
          "label": "Share data between middleware",
          "hint": "c.Locals",
          "cards": [
            "Middleware / Sharing data: Locals"
          ]
        },
        {
          "label": "Request ID, logger, recover",
          "hint": "requestid · logger · recover",
          "cards": [
            "Middleware / Built-in middleware ★"
          ]
        },
        {
          "label": "CORS",
          "hint": "cors.Config",
          "cards": [
            "Middleware / CORS"
          ]
        },
        {
          "label": "Handler time limit",
          "hint": "timeout.NewWithContext",
          "cards": [
            "Middleware / Timeout: NewWithContext"
          ]
        }
      ]
    },
    {
      "label": "Context and goroutines",
      "hint": "UserContext · WithTimeout · CopyString",
      "q": "What is the problem?",
      "options": [
        {
          "label": "Passing the context down",
          "hint": "UserContext · SetUserContext",
          "cards": [
            "Context, goroutines, and timeouts / UserContext ★"
          ]
        },
        {
          "label": "Per-request timeout",
          "hint": "WithTimeout · DeadlineExceeded",
          "cards": [
            "Context, goroutines, and timeouts / Per-request timeout ★",
            "Middleware / Timeout: NewWithContext"
          ]
        },
        {
          "label": "Goroutine inside a handler",
          "hint": "CopyString · WaitGroup",
          "cards": [
            "Context, goroutines, and timeouts / Goroutines: copy the values first ★"
          ]
        },
        {
          "label": "Job after the response",
          "hint": "go func · Background",
          "cards": [
            "Context, goroutines, and timeouts / Background job after the response"
          ]
        }
      ]
    },
    {
      "label": "Error handling",
      "hint": "NewError · ErrorHandler · recover",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Return an error in a handler",
          "hint": "fiber.NewError · ErrNotFound",
          "cards": [
            "Error handling / fiber.NewError in a handler ★"
          ]
        },
        {
          "label": "Central error handler",
          "hint": "ErrorHandler · errors.As",
          "cards": [
            "Error handling / Central ErrorHandler ★",
            "Routing / 404 and 405 through ErrorHandler ★"
          ]
        },
        {
          "label": "Map errors to statuses",
          "hint": "errors.Is · AppError",
          "cards": [
            "Error handling / AppError and errors.Is"
          ]
        },
        {
          "label": "Catch panics",
          "hint": "recover.Config",
          "cards": [
            "Error handling / Panics: recover with a stack trace"
          ]
        }
      ]
    },
    {
      "label": "Uploads and static",
      "hint": "FormFile · Static · embed",
      "q": "What do you need?",
      "options": [
        {
          "label": "Upload one file",
          "hint": "FormFile · SaveFile",
          "cards": [
            "Uploads, files, and static / One file ★"
          ]
        },
        {
          "label": "Upload many files",
          "hint": "MultipartForm",
          "cards": [
            "Uploads, files, and static / Many files"
          ]
        },
        {
          "label": "Upload size limit",
          "hint": "BodyLimit · file.Size",
          "cards": [
            "Uploads, files, and static / Size limit ★"
          ]
        },
        {
          "label": "Check the file type",
          "hint": "DetectContentType",
          "cards": [
            "Uploads, files, and static / Checking the file type"
          ]
        },
        {
          "label": "Serve static files",
          "hint": "app.Static · filesystem",
          "cards": [
            "Uploads, files, and static / Static: app.Static",
            "Uploads, files, and static / embed.FS: static inside the binary"
          ]
        }
      ]
    },
    {
      "label": "Server and deploy",
      "hint": "Timeouts · Shutdown · healthcheck",
      "q": "What do you want to set up?",
      "options": [
        {
          "label": "Server with timeouts",
          "hint": "ReadTimeout · IdleTimeout",
          "cards": [
            "Server and graceful shutdown / Timeouts in fiber.Config ★"
          ]
        },
        {
          "label": "Stop the server cleanly",
          "hint": "NotifyContext · ShutdownWithTimeout",
          "cards": [
            "Server and graceful shutdown / Graceful shutdown ★"
          ]
        },
        {
          "label": "Health checks",
          "hint": "/livez · /readyz",
          "cards": [
            "Server and graceful shutdown / Health and readiness"
          ]
        },
        {
          "label": "HTTPS, Prefork, Hooks",
          "hint": "ListenTLS · Prefork · OnShutdown",
          "cards": [
            "Server and graceful shutdown / TLS, Prefork, and Hooks"
          ]
        },
        {
          "label": "IP behind a proxy",
          "hint": "ProxyHeader · TrustedProxies",
          "cards": [
            "Reading the request / Client IP and proxies ★"
          ]
        }
      ]
    },
    {
      "label": "Testing and structure",
      "hint": "app.Test · NewApp · handler struct",
      "q": "What do you want to test or organize?",
      "options": [
        {
          "label": "Test routes with app.Test",
          "hint": "app.Test(req, -1)",
          "cards": [
            "Testing / app.Test ★",
            "Testing / Table tests"
          ]
        },
        {
          "label": "Test middleware and JSON",
          "hint": "Auth test · json.Decoder",
          "cards": [
            "Testing / Testing your own middleware",
            "Testing / Checking the JSON response"
          ]
        },
        {
          "label": "Test the ErrorHandler",
          "hint": "500 tanpa bocor · app.Test",
          "cards": [
            "Testing / Testing the ErrorHandler"
          ]
        },
        {
          "label": "Handler with dependencies",
          "hint": "handler struct · interface",
          "cards": [
            "Project structure / Handler struct + dependency ★"
          ]
        },
        {
          "label": "NewApp and main",
          "hint": "NewApp(deps) · main",
          "cards": [
            "Project structure / NewApp(deps) ★",
            "Project structure / Wiring in main"
          ]
        }
      ]
    }
  ]
}
```

## What is used on this page

**What it is for:** knowing which names every card assumes already exist, so the code stays short.

Unless stated otherwise:

- card code is **inside a handler**: `c` is a `*fiber.Ctx` and `app` is a `*fiber.App`; a Fiber handler always returns an `error`;
- a card that writes `func ...` or `type ...` is file-level code;
- `listUsers`, `createUser`, `me`, `stats`, and the like are your own `func(*fiber.Ctx) error` handlers; `Timer()`, `Auth()`, `Limit()` are your own middleware (`fiber.Handler`);
- the imports a card needs (`net/http`, `time`, `errors`, `log`, `middleware/...` packages, and so on) are not written in the cards.

## Creating the app and Config

**What it is for:** creating the Fiber app and choosing the `fiber.Config` settings that change most often.

**Input:** `app` is the `*fiber.App` created with `fiber.New`.

<div class="versions">

#### fiber.New with Config ★

- `fiber.New(config)` creates the app; every setting lives in one `fiber.Config` struct.
- `AppName` shows in the banner and `BodyLimit` caps the request body size (default 4 MB, 2 MB here). Anything larger gets `413`.
- `DisableStartupMessage` turns off the banner box at startup, and `ErrorHandler` replaces the default error handling.

**Use when:** production: set `ErrorHandler`, the body limit, and timeouts from the start (see the Server cards).

**Watch out:** the default `ErrorHandler` sends `err.Error()` as plain text, internal errors included: a handler that does `return errors.New("db secret")` makes the client receive `500` with body `db secret` (tried). Install your own handler.

```go
app := fiber.New(fiber.Config{
	AppName:               "toko-api",
	BodyLimit:             2 * 1024 * 1024,
	DisableStartupMessage: true,
	ErrorHandler:          errorHandler,
})
log.Fatal(app.Listen(":8080"))
```

#### First server: Listen

- `fiber.New()` with no argument uses every default.
- A Fiber handler is `func(*fiber.Ctx) error`: you always `return` the result, nothing is written to a writer.
- `fiber.Map` is a `map[string]any` for short JSON.
- `app.Listen(":8080")` blocks and returns only on failure (for example the port is taken), so it is wrapped in `log.Fatal`.

**Use when:** learning, prototypes, and small APIs.

**Watch out:** `":8080"` listens on every interface; for local only use `"127.0.0.1:8080"`. Without `DisableStartupMessage` a banner is printed to stdout on every start.

```go
app := fiber.New()
app.Get("/ping", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"msg": "pong"})
})
log.Fatal(app.Listen(":8080"))
```

#### Immutable: safe-to-keep values

- Fiber reuses request buffers, so strings from `c.Params`, `c.Query`, `c.Get`, and the like are only valid **while the handler runs**.
- `Immutable: true` makes Fiber copy every such value, so it is safe to keep in a slice, map, or goroutine.
- `names` in the example is a variable outside the handler (`var names []string`).

**Use when:** apps that keep request values often and you want one safe switch.

**Watch out:** every value is copied (more allocations, slower). If only a few values are kept, copy just those with `utils.CopyString` (see the "ctx values after the handler ends" card). With neither, a stored `"cccccccc"` turns into `"dccccccc"` after the next request (tried).

```go
func keep(c *fiber.Ctx) error {
	n := c.Params("name")
	names = append(names, n)
	return c.SendStatus(204)
}

func newApp() *fiber.App {
	app := fiber.New(fiber.Config{
		Immutable: true,
	})
	app.Get("/keep/:name", keep)
	return app
}
```

</div>

**Recommendation:** always set the `ErrorHandler`, the body limit, and timeouts from the start. Details in [Introduction & Setup](#fiber--pengantar).

## Routing

**What it is for:** registering routes, grouping them, and controlling what happens when a route is missing.

**Input:** `app` is a `*fiber.App`; `listUsers`, `createUser`, `getUser`, and the like are your own `func(*fiber.Ctx) error` handlers.

<div class="versions">

#### Methods and path parameters ★

- One function per method: `Get`, `Post`, `Put`, `Patch`, `Delete`, `Head`, `Options`. `All` accepts every method.
- `:id` captures one path segment; read it with `c.Params("id")` in the handler.
- A handler may be followed by more handlers (per-route middleware): `app.Get(path, Auth(), getUser)`.

**Use when:** plain REST: one path, several methods.

**Watch out:** `app.Get` also registers `HEAD` for the same path (`app.GetRoutes()` shows both, tried), so `HEAD /users` is answered with no extra code.

```go
app.Get("/users", listUsers)
app.Post("/users", createUser)
app.Get("/users/:id", getUser)
app.Put("/users/:id", updateUser)
app.Delete("/users/:id", deleteUser)
app.All("/echo", echo)
```

#### Optional, wildcard, constraint

- `:name?` is optional: `/files` and `/files/a.txt` both match, and `c.Params("name")` is empty when absent.
- `*` captures the rest of the path (may be empty), `+` does too but needs at least one character. Read them with `c.Params("*")` and `c.Params("+")`.
- `<int>` is a constraint: `:id<int>` only matches numbers. There are also `<bool>`, `<float>`, `<alpha>`, `<guid>`, `<min(1)>`, `<range(1,100)>`.

**Use when:** flexible paths, or rejecting badly shaped parameters right in the router.

**Watch out:** a failed constraint means the **route does not match**, so the result is `404` (`/orders/abc` replies `Cannot GET /orders/abc`), not `400`. An empty `/docs/` is also `404` for `+` (tried).

```go
app.Get("/files/:name?", getFile)
app.Get("/assets/*", serve)
app.Get("/docs/+", docs)
app.Get("/orders/:id<int>", getOrder)
```

#### Route groups ★

- `app.Group(prefix, handlers...)` creates a group; groups can nest, and the path prefix accumulates.
- Handlers after the prefix (`Auth()`) become middleware for the whole group.
- `app.Route(prefix, fn)` is the same as `Group`, but the routes are written inside a function so they read as one block.

**Use when:** API versions (`/api/v1`), and routes that share the same middleware.

**Watch out:** middleware in `Group(...)` also runs for paths that **do not exist** under that prefix: `GET /api/zzz` is answered `401` by `Auth`, not `404` (tried).

```go
api := app.Group("/api")
v1 := api.Group("/v1", Auth())
v1.Get("/users", listUsers)
v1.Get("/users/:id", getUser)

app.Route("/admin", func(r fiber.Router) {
	r.Get("/stats", stats)
})
```

#### 404 and 405 through ErrorHandler ★

- An unknown route makes Fiber return `fiber.ErrNotFound`, and an existing path with the wrong method produces `fiber.ErrMethodNotAllowed` (with an `Allow` header). Both reach the `ErrorHandler`.
- `errors.As` into `*fiber.Error` reads its `Code` and `Message`.
- Install it with `fiber.Config{ErrorHandler: errorHandler}`.

**Use when:** 404 and 405 in JSON with the same shape as every other error.

**Watch out:** 405 only appears when **no** catch-all `app.Use(...)` matches. With a 404 handler as the last `app.Use`, `POST /x` to a `GET /x` route is answered `404`, not `405` (tried).

```go
func errorHandler(
	c *fiber.Ctx, err error) error {
	code := 500
	msg := "server error"
	var fe *fiber.Error
	if errors.As(err, &fe) {
		code, msg = fe.Code, fe.Message
	}
	return c.Status(code).JSON(fiber.Map{
		"error": msg,
	})
}
```

#### 404 with a last app.Use

- `app.Use` with no path matches every method and path, so it catches whatever the routes above did not match.
- Registration order decides: Fiber tries handlers in order, so this `Use` must be written **after** every route.
- The result is a JSON `404`, not the text `Cannot GET /...`.

**Use when:** the shortest way to get a JSON 404 without an `ErrorHandler`.

**Watch out:** because `Use` matches every method, `405` never appears again. If you need 405 with an `Allow` header, use the `ErrorHandler` card.

```go
app.Get("/users", listUsers)

// last, after every route
app.Use(func(c *fiber.Ctx) error {
	return c.Status(404).JSON(fiber.Map{
		"error": "route not found",
	})
})
```

#### StrictRouting and CaseSensitive

- Both default to `false`: `/foo`, `/Foo`, and `/Foo/` all match the route `/Foo`.
- `CaseSensitive: true` tells upper and lower case apart: only `/Foo` matches.
- `StrictRouting: true` tells the trailing slash apart: `/Foo/` does not match `/Foo`.

**Use when:** a public API whose URLs must have exactly one form.

**Watch out:** when on, `/foo` and `/Foo/` become `404` (tried), and that applies to **every** route. Check old links and clients before turning it on.

```go
app := fiber.New(fiber.Config{
	StrictRouting: true,
	CaseSensitive: true,
})
app.Get("/Foo", func(c *fiber.Ctx) error {
	return c.SendString("foo")
})
```

#### Listing routes: GetRoutes

- `app.GetRoutes(filterUseOption)` returns a `[]fiber.Route` with `Method`, `Path`, `Name`, and `Handlers`.
- Passing `true` drops the routes created by `app.Use` (middleware), leaving the real routes.
- Good for printing the route map at startup or in a test.

**Use when:** checking which routes are registered, or testing that an important route exists.

**Watch out:** every `Get` shows up twice because `HEAD` is registered too. A test app with 18 `Get` routes and one `Post` gave 37 entries, not 19 (tried).

```go
for _, r := range app.GetRoutes(true) {
	fmt.Println(r.Method, r.Path)
}
```

</div>

**Recommendation:** group routes with `Group("/api/v1")` and reply 404/405 in JSON through the `ErrorHandler`. Details in [Routing](#fiber--routing).

## Reading the request

**What it is for:** taking data from the path, query, headers, cookies, forms, and body.

**Input:** `c` is the `*fiber.Ctx` inside a handler.

<div class="versions">

#### Path parameter + ParamsInt ★

- `c.ParamsInt("id")` reads the parameter as an `int` and returns an error if it is not a number.
- `fiber.NewError(code, message)` creates a `*fiber.Error` that the `ErrorHandler` reads.
- `c.Params("name", "guest")` has a default when the parameter is empty.

**Use when:** every numeric path parameter: `/users/:id`.

**Watch out:** `ParamsInt("abc")` returns `0` and an error, but `"-3"` passes as `-3` with no error (tried). Always check `id < 1` yourself.

```go
id, err := c.ParamsInt("id")
if err != nil || id < 1 {
	return fiber.NewError(
		fiber.StatusBadRequest,
		"id must be a positive number")
}
name := c.Params("name", "guest")
fmt.Println(id, name)
```

#### Query string ★

- `c.Query(key, default?)` returns a string; empty if missing.
- `c.QueryInt(key, default?)` and `c.QueryBool(key, default?)` convert the type for you.
- `c.Queries()` returns the whole query as a `map[string]string`.

**Use when:** filters, search, and pagination.

**Watch out:** `QueryInt` never returns an error: `?page=abc` silently becomes the default (`1` here), and `?page=-5` passes as `-5` (tried). For input that must be valid, use `QueryParser` + a validator.

```go
q := c.Query("q")
page := c.QueryInt("page", 1)
active := c.QueryBool("active")
all := c.Queries()
// GET /users?q=ani&page=2&active=true
fmt.Println(q, page, active, all)
```

#### Headers and cookies

- `c.Get(name, default?)` reads a request header; header names are case-insensitive.
- `c.Cookies(name, default?)` reads one cookie.
- Both return an empty string (or the default) when missing, with no error.

**Use when:** the `Authorization` token, language, and session cookies.

**Watch out:** `c.Get` reads **request** headers; for response headers use `c.GetRespHeader`. The two are easy to mix up.

```go
token := c.Get("Authorization")
lang := c.Get("Accept-Language", "id")
sid := c.Cookies("sid")
theme := c.Cookies("theme", "light")
fmt.Println(token, lang, sid, theme)
```

#### Form fields

- `c.FormValue(key, default?)` reads a field from both `application/x-www-form-urlencoded` and `multipart/form-data` forms (and the query string too).
- The second argument is the default when the field is empty.
- For files in the same form use `c.FormFile` (see the Upload section).

**Use when:** plain HTML forms and forms with uploads.

**Watch out:** `FormValue` looks in the **query string first**, then the body: `POST /x?name=q` with body `name=body` yields `q` (tried). If it must come from the body only, use `c.BodyParser` with a `form` tag.

```go
name := c.FormValue("name")
role := c.FormValue("role", "member")
fmt.Println(name, role)
```

#### Parsers into a struct

- `QueryParser` fills a struct from the query (`query` tag), `ParamsParser` from the path (`params` tag), and `BodyParser` from the body.
- `BodyParser` picks its parser from the `Content-Type` header: JSON uses the `json` tag, forms use the `form` tag, XML uses the `xml` tag.
- Value rules (required, ranges, and so on) are added with a validator: see [Golang Fiber Validation](#validation--pengantar).

**Use when:** input with many fields, so you do not read them one by one.

**Watch out:** with no `Content-Type` header, `BodyParser` returns `422 Unprocessable Entity` and the struct stays empty (tried). With `curl -d` and no `-H`, the body is read as a form, the `json` tags are ignored, and every field is empty.

```go
type Filter struct {
	Page int    `query:"page"`
	Q    string `query:"q"`
}
type Input struct {
	Name string `json:"name"`
}

var f Filter
if err := c.QueryParser(&f); err != nil {
	return fiber.ErrBadRequest
}
var in Input
if err := c.BodyParser(&in); err != nil {
	return fiber.ErrBadRequest
}
```

#### Raw body

- `c.Body()` returns the whole body as `[]byte`, and decompresses it automatically when there is a `Content-Encoding`.
- `c.BodyRaw()` returns the bytes as they are, without decompressing.
- Good for checking webhook signatures computed from the exact body.

**Use when:** webhooks, free-form JSON, and binary data.

**Watch out:** the slice from `c.Body()` uses the request buffer and **must not leave the handler**: copy it with `bytes.Clone(raw)` if it has to be kept.

```go
raw := c.Body()
var in map[string]any
err := json.Unmarshal(raw, &in)
if err != nil {
	return fiber.ErrBadRequest
}
fmt.Println(len(c.BodyRaw()))
```

#### Client IP and proxies ★

- `c.IP()` returns the address connected directly to the server, or the `ProxyHeader` value if set.
- `EnableTrustedProxyCheck` + `TrustedProxies` make the proxy header trusted only when the connection comes from a listed address.
- `c.IPs()` returns the whole `X-Forwarded-For` content as a slice.

**Use when:** servers behind Nginx, a load balancer, or a CDN.

**Watch out:** `ProxyHeader` alone is **not safe**: anyone can send `X-Forwarded-For: 9.9.9.9` and `c.IP()` answers `9.9.9.9` (tried). With the proxy check on and a connection from another address, the result is the real connection address. `c.IPs()` always reads `X-Forwarded-For` even with an empty `ProxyHeader`, so do not use it for security decisions.

```go
cfg := fiber.Config{}
cfg.ProxyHeader = fiber.HeaderXForwardedFor
cfg.EnableTrustedProxyCheck = true
cfg.TrustedProxies = []string{"10.0.0.1"}
app := fiber.New(cfg)

app.Get("/ip", func(c *fiber.Ctx) error {
	return c.SendString(c.IP())
})
```

#### ctx values after the handler ends ★

- Fiber (fasthttp) reuses request memory. Strings from `c.Params`, `c.Query`, `c.Get`, `c.FormValue`, and `c.Body()` point into that buffer.
- `utils.CopyString(s)` (from `github.com/gofiber/fiber/v2/utils`) makes a copy that is safe to keep.
- For a `[]byte` use `bytes.Clone(b)`; or turn on `Immutable` in the Config.

**Use when:** keeping request values in a slice, map, or cache, or sending them to a goroutine.

**Watch out:** without a copy, the stored value **changes by itself**. Tried on a real server: after `/keep/alpha`, `/keep/bb`, `/keep/cccccccc`, `/keep/d`, the slice holds `["alpha" "bb" "dccccccc" "d"]` (`cccccccc` was overwritten by `d`), while the `CopyString` version stayed correct.

```go
var names []string

func handler(c *fiber.Ctx) error {
	n := utils.CopyString(c.Params("name"))
	names = append(names, n)
	return c.SendStatus(204)
}
```

</div>

**Recommendation:** convert parameters with `ParamsInt` and reply 400 when wrong, bind multi-field input to a struct, and **copy** request values you keep. Details in [Reading the Request](#fiber--request) and [Validation](#validation--pengantar).

## Response

**What it is for:** writing JSON, text, files, redirects, cookies, and streams to the client.

**Input:** `c` is the `*fiber.Ctx` inside a handler; `User` is your own struct.

<div class="versions">

#### JSON: fiber.Map or struct ★

- `c.JSON(v)` turns `v` into JSON, sets `Content-Type: application/json`, and returns an `error`, so you `return` it directly.
- `c.Status(201)` only sets the code and returns `*Ctx`, so it can be chained.
- Structs use the `json` tag; `fiber.Map` suits one-off JSON.

**Use when:** almost every API response.

**Watch out:** `<`, `>`, and `&` are escaped to `\u003c`, `\u003e`, `\u0026` (tried), and the `Content-Type` is `application/json` without `; charset=utf-8`. `c.Status(...)` alone sends nothing yet: it must be followed by `JSON`, `SendString`, or `SendStatus`.

```go
user := User{ID: 1, Name: "Andi"}
return c.Status(201).JSON(user)
// or: c.JSON(fiber.Map{"id": 1})
```

#### String, Send, Status

- `c.SendString` sends text (`text/plain; charset=utf-8`), `c.Send` sends a `[]byte`.
- `c.Type("csv")` sets `Content-Type` from an extension or type name.
- `c.SendStatus(204)` sends the code with no body; for other codes Fiber fills the body with the status text.

**Use when:** text, CSV, bytes, and empty responses.

**Watch out:** `c.SendStatus(404)` replies with the body `Not Found` as text (tried), not JSON. Use `c.Status(404).JSON(...)` if the client expects JSON. The code above only shows syntax; one handler should return one response.

```go
c.SendString("hello")
c.Send([]byte("data"))
c.Type("csv")
c.SendStatus(fiber.StatusNoContent)
```

#### Headers and cookies

- `c.Set` replaces a response header, `c.Append` adds a value without removing the old one.
- `c.Cookie(&fiber.Cookie{...})` writes `Set-Cookie`; `MaxAge` is in seconds, `SameSite` is a string: `"Lax"`, `"Strict"`, or `"None"`.
- `c.ClearCookie("theme")` removes the cookie by sending an expired one.

**Use when:** request IDs, pagination headers, and session cookies.

**Watch out:** the result is `sid=abc; max-age=3600; path=/; HttpOnly; SameSite=Lax` (tried). `Secure` is not filled in automatically: set `Secure: true` when using HTTPS. `SameSite: "None"` requires `Secure`.

```go
c.Set("X-Request-ID", "abc-123")
c.Append("Link", "</next>; rel=next")
c.Cookie(&fiber.Cookie{
	Name:     "sid",
	Value:    "abc",
	Path:     "/",
	MaxAge:   3600,
	HTTPOnly: true,
	SameSite: "Lax",
})
c.ClearCookie("theme")
```

#### Redirect

- `c.Redirect(location, status?)` sets the `Location` header and the redirect code.
- Without a second argument the code is `302 Found`; `301` for a permanent move, `303` so the browser repeats with `GET` after a `POST`.
- Always `return` it.

**Use when:** login, moved URLs, and after a form is submitted.

**Watch out:** do not redirect to a user-supplied URL without checking: that is an *open redirect*. Accept only paths that start with a single `/` or an allow-list of targets.

```go
return c.Redirect("/login")
// permanent:
// c.Redirect("/new", 301)
// after a POST:
// c.Redirect("/done", 303)
```

#### Files and downloads

- `c.SendFile(path)` sends the file content and guesses `Content-Type` from the extension.
- `c.Download(path, name?)` is the same but adds `Content-Disposition: attachment; filename="..."` so the browser saves the file.
- Both return an `error` (file missing).

**Use when:** PDF reports, CSV exports, and server-generated images.

**Watch out:** a missing file gives `404` with the message `sendfile: file ./nope.txt not found`: **the server path leaks** through the default `ErrorHandler` (tried). Use your own `ErrorHandler`, and never put user input straight into the path.

```go
// shown in the browser
c.SendFile("./public/logo.png")
// download under another name
c.Download("./files/2026-01.pdf",
	"report.pdf")
```

#### Streaming and SSE

- `c.Context().SetBodyStreamWriter(fn)` hands writing the body to `fn`, which writes to a `*bufio.Writer` bit by bit.
- `w.Flush()` sends the data to the client right away, and returns an error if the connection is already closed.
- SSE headers: `Content-Type: text/event-stream` and `Cache-Control: no-cache`; each message ends with a blank line.

**Use when:** live notifications, job progress, and streaming logs.

**Watch out:** `fn` runs **after** the handler `return`s, so `c` must not be used inside it (copy the values you need first). The server only learns the client left when `Flush` fails: tried with `curl --max-time 0.5`, the `connection closed` error appeared a few ticks later. Always `return` when `Flush` fails.

```go
func events(c *fiber.Ctx) error {
	c.Set("Content-Type",
		"text/event-stream")
	c.Set("Cache-Control", "no-cache")
	c.Context().SetBodyStreamWriter(stream)
	return nil
}

func stream(w *bufio.Writer) {
	for i := 1; i <= 3; i++ {
		fmt.Fprintf(w, "data: %d\n\n", i)
		if w.Flush() != nil {
			return // client left
		}
		time.Sleep(time.Second)
	}
}
```

#### Uniform envelope ★

- Every response uses one shape: success in `data`, failure in `error` with `code` and `message`.
- `omitempty` leaves empty fields out.
- `OK` and `Fail` are small helpers so handlers do not write `c.JSON(...)` with different shapes.

**Use when:** clients that need only one parser for every response.

**Watch out:** `omitempty` on `Data any` drops `data` when it is `nil`, but does **not** drop a `0`, `false`, or `""` wrapped in `any`. For an empty list send `[]T{}`, not `nil` (which becomes `null`).

```go
type Resp struct {
	Data  any  `json:"data,omitempty"`
	Error *Err `json:"error,omitempty"`
}
type Err struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

func OK(c *fiber.Ctx, v any) error {
	return c.JSON(Resp{Data: v})
}

func Fail(c *fiber.Ctx, st int,
	code, msg string) error {
	e := &Err{Code: code, Message: msg}
	return c.Status(st).JSON(Resp{Error: e})
}
```

</div>

**Recommendation:** `c.JSON` with a struct or `fiber.Map` inside one uniform envelope shape. Details in [Response](#fiber--response).

## Middleware

**What it is for:** running the same code for many routes: authentication, logging, request IDs, CORS, and panic catching.

**Input:** `app` is a `*fiber.App`; `Timer`, `Auth`, `Limit`, and `me` are your own middleware and handlers; `slowQuery(ctx)` is your own function that accepts a `context.Context`.

<div class="versions">

#### Writing middleware ★

- A middleware is an ordinary `fiber.Handler`; a factory `func Timer() fiber.Handler` makes configuration easy.
- `c.Next()` runs the next handler and returns its error. Code **after** `Next()` runs once the response is ready.
- Response headers can still be changed after `Next()`, because the response is only sent when the chain finishes.

**Use when:** timing, logging, and anything that needs "before and after" the handler.

**Watch out:** always `return err` from `c.Next()`. If the error is swallowed, the `ErrorHandler` never learns about the failure and the client gets `200`.

```go
func Timer() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()
		err := c.Next()
		c.Set("X-Took",
			time.Since(start).String())
		return err
	}
}
```

#### Stopping the chain

- Unlike other frameworks there is no `Abort`: the chain stops when the middleware **does not call** `c.Next()`.
- `return fiber.ErrUnauthorized` sends `401` through the `ErrorHandler`.
- Or write the response yourself: `return c.Status(401).JSON(...)`.

**Use when:** authentication, rate limits, and permission checks. For JWT see [JWT Middleware](#jwt--middleware).

**Watch out:** forgetting `return` before writing a response stops nothing: the code below keeps running and `c.Next()` may be called too. The safe pattern is a `return` in every branch.

```go
func Auth() fiber.Handler {
	return func(c *fiber.Ctx) error {
		if c.Get("X-Key") != "secret" {
			return fiber.ErrUnauthorized
		}
		return c.Next()
	}
}
```

#### Attaching: global, prefix, group, route

- `app.Use(mw)` attaches to every request; `app.Use("/api", mw)` only to paths starting with `/api`.
- `Group(prefix, mw...)` attaches to the whole group.
- Extra handlers in `Get(path, mw, handler)` apply to that route only.

**Use when:** choosing the reach of a middleware: the whole app, one prefix, one group, or one route.

**Watch out:** registration order is execution order, and `Use` only affects routes registered **after** it. An `app.Use(Timer())` below an `app.Get(...)` never runs `Timer` for that route.

```go
app.Use(Timer())
app.Use("/api", Auth())
api := app.Group("/api/v1", Limit())
api.Get("/me", Auth(), me)
```

#### Sharing data: Locals

- `c.Locals(key, value)` stores a value for this request; `c.Locals(key)` reads it.
- The value lives for one request and is gone afterwards.
- A key of your own type (`ctxKey`) avoids clashes with other middleware.

**Use when:** passing the authenticated user, a request ID, or already-loaded data to the handler.

**Watch out:** `c.Locals(key)` returns `any`: `c.Locals(key).(string)` without `, ok` panics when the value is missing. Plain `string` keys (like `"requestid"` from the built-in middleware) clash easily, so use your own type for your keys.

```go
type ctxKey string
const userKey ctxKey = "user"

// in a middleware
c.Locals(userKey, "andi")

// in a handler
user, ok := c.Locals(userKey).(string)
if !ok {
	return fiber.ErrUnauthorized
}
fmt.Println(user)
```

#### Built-in middleware ★

- The packages live in `github.com/gofiber/fiber/v2/middleware/...` and ship with the Fiber module, so no extra `go get`.
- `requestid` sets `X-Request-ID` (the client's ID is used if present); `logger` records every request; `recover` turns a panic into an error.
- `compress` compresses responses; `helmet` adds security headers.

**Use when:** the basics installed in almost every API.

**Watch out:** order matters: `requestid` at the top so logs carry the ID, `recover` inside `logger` so panics are still recorded. `recover` returns the panic as an ordinary error, so with the default `ErrorHandler` the panic text (`secret key`) is **sent to the client** as the `500` body (tried).

```go
app.Use(requestid.New())
app.Use(logger.New())
app.Use(recover.New())
app.Use(compress.New())
app.Use(helmet.New())
```

#### CORS

- `AllowOrigins` holds the allowed origins, comma separated (`"*"` for all).
- `AllowMethods` and `AllowHeaders` are sent in the preflight answer; `MaxAge` tells the browser how many seconds the answer may be cached.
- The middleware answers the `OPTIONS` preflight itself with `204`.

**Use when:** a frontend on another domain calling the API.

**Watch out:** `AllowCredentials: true` together with `AllowOrigins: "*"` makes `cors.New` **panic at startup** (`Insecure setup`, tried). Name the origins one by one. And a preflight is only recognized when the request carries `Origin` and `Access-Control-Request-Method`; a plain `OPTIONS` is answered `405`.

```go
app.Use(cors.New(cors.Config{
	AllowOrigins: "https://app.example.com",
	AllowMethods: "GET,POST,PUT,DELETE",
	AllowHeaders: "Content-Type,Accept",
	MaxAge:       600,
}))
```

#### Timeout: NewWithContext

- `timeout.NewWithContext(handler, d)` gives `c.UserContext()` a deadline of `d` and then runs the handler.
- If the handler returns `context.DeadlineExceeded`, the client receives `408 Request Timeout`.
- `slowQuery(ctx)` is your own slow work that accepts a `context.Context`.

**Use when:** bounding database queries or outside API calls that may hang.

**Watch out:** this middleware does **not stop** the handler: it only cancels the context. A handler that ignores the context keeps running to the end and the result is still `200` (tried: sleeping 300 ms with a 100 ms limit replied `200`). The old function, `timeout.New`, is marked deprecated because of a data race.

```go
h := timeout.NewWithContext(
	func(c *fiber.Ctx) error {
		return slowQuery(c.UserContext())
	}, 2*time.Second)
app.Get("/report", h)
```

</div>

**Recommendation:** one middleware per job, `return c.Next()` on the success path, and Locals keys of your own type. Details in [Middleware](#fiber--middleware); authentication in [JWT Middleware](#jwt--middleware) and limiting in [Rate Limit](#rate-limit--middleware).

## Context, goroutines, and timeouts

**What it is for:** giving each request a deadline, passing the context to lower layers, and using goroutines safely.

**Input:** `c` is a `*fiber.Ctx`; `sendEmail(ctx, id)` is your own function that accepts a `context.Context`.

<div class="versions">

#### UserContext ★

- `c.UserContext()` returns the request's `context.Context`; that is what you pass to the database and HTTP clients.
- `c.SetUserContext(ctx)` replaces it, for example with a context carrying a value or a deadline.
- Values in the UserContext are not visible through `c.Locals`, and vice versa.

**Use when:** passing the request deadline and values to the layers below the handler.

**Watch out:** the default UserContext is `context.Background()`: it is **not cancelled when the client leaves**. Tried with `curl --max-time 0.3`: the handler still finished after 1 second and `Err()` was `nil`. Do not pass `c.Context()` as a `context.Context`: its `Done()` only closes at server shutdown.

```go
ctx := c.UserContext()
if err := sendEmail(ctx, "42"); err != nil {
	return err
}
c.SetUserContext(context.WithValue(
	ctx, ctxKey("rid"), "abc"))
```

#### Per-request timeout ★

- `context.WithTimeout` creates a context that cancels itself after 2 seconds; `defer cancel()` releases its resources.
- Functions that accept `ctx` (database, HTTP client) stop and return `context.DeadlineExceeded`.
- `errors.Is` turns it into `408`, anything else goes to the `ErrorHandler`.

**Use when:** a different deadline for each endpoint without middleware.

**Watch out:** a deadline only works if the function below **reads** `ctx`. A function that ignores it does not stop, and Fiber has no way to force a handler to stop.

```go
ctx, cancel := context.WithTimeout(
	c.UserContext(), 2*time.Second)
defer cancel()

dl := context.DeadlineExceeded
err := sendEmail(ctx, "42")
if errors.Is(err, dl) {
	return fiber.ErrRequestTimeout
}
if err != nil {
	return err
}
return c.SendStatus(fiber.StatusAccepted)
```

#### Goroutines: copy the values first ★

- `*fiber.Ctx` comes from a pool and is reused for other requests after the handler `return`s. A goroutine must not touch `c`.
- First take everything you need into local variables (`utils.CopyString` for strings from the request), then pass those variables to the goroutine.
- `sync.WaitGroup` makes the handler wait for every goroutine before it `return`s.

**Use when:** calling several services at once inside one handler.

**Watch out:** if a goroutine is still running after the handler ends and reads `c.Params(...)`, the value already belongs to another request (see the "ctx values after the handler ends" card). With a `WaitGroup` the goroutines finish before `return`, but values must still be copied if used outside the handler.

```go
id := utils.CopyString(c.Params("id"))
rid, _ := c.Locals("requestid").(string)
ctx := c.UserContext()
tos := []string{"a@x.id", "b@x.id"}

var wg sync.WaitGroup
for _, to := range tos {
	wg.Add(1)
	go func() {
		defer wg.Done()
		_ = sendEmail(ctx, to+id+rid)
	}()
}
wg.Wait()
return c.SendStatus(fiber.StatusNoContent)
```

#### Background job after the response

- The handler replies `202 Accepted` immediately; the heavy work runs in a goroutine.
- The goroutine uses `context.Background()` with its own deadline, not the request context.
- The id is copied with `utils.CopyString` before the goroutine starts.

**Use when:** sending email, writing an audit log, and work the client does not need to wait for.

**Watch out:** a goroutine like this is not part of graceful shutdown: if the process stops, a running job is cut off. For important work use a queue or a worker that is awaited at shutdown.

```go
id := utils.CopyString(c.Params("id"))
go func() {
	ctx, cancel := context.WithTimeout(
		context.Background(), time.Minute)
	defer cancel()
	err := sendEmail(ctx, id)
	if err != nil {
		log.Println("email failed:", err)
	}
}()
return c.SendStatus(fiber.StatusAccepted)
```

</div>

**Recommendation:** pass `c.UserContext()` (with `WithTimeout`) to everything slow, and never use `c` in a goroutine: copy the values first. Details in [Context, Goroutines & Timeouts](#fiber--context).

## Error handling

**What it is for:** replying to errors with one shape and status across the API, without leaking internal error content.

**Input:** `repo` is your own repository and `errorHandler` is the function in the "Central ErrorHandler" card.

<div class="versions">

#### fiber.NewError in a handler ★

- A Fiber handler returns an `error`; `return err` is enough to report a failure.
- `fiber.NewError(code, message)` creates a `*fiber.Error` with an HTTP code, and ready-made values like `fiber.ErrNotFound` and `fiber.ErrBadRequest` exist.
- Every error ends up in the `ErrorHandler`, which decides the shape of the response.

**Use when:** every failure in a handler: bad input, missing data, or an error from a lower layer.

**Watch out:** the default `ErrorHandler` sends a `*fiber.Error` as plain text with its code (`418` with body `teapot`), and any other error as `500` with `err.Error()` in the body (tried). Fine for learning, not for production.

```go
user, err := repo.Find(id)
if errors.Is(err, ErrNotFound) {
	return fiber.NewError(
		404, "user not found")
}
if err != nil {
	return err
}
return c.JSON(user)
```

#### Central ErrorHandler ★

- One function of type `fiber.ErrorHandler` is installed in `fiber.Config`; Fiber calls it for **every** error from handlers and middleware.
- `errors.As` recognizes `*AppError` (your own domain error) and `*fiber.Error` (404, 405, 413 from Fiber itself).
- An unknown error only goes to the log; the client gets a generic message.

**Use when:** one error shape for the whole API, and internal errors do not leak.

**Watch out:** the `ErrorHandler` also handles errors from built-in middleware, including `recover`, `timeout`, and `BodyLimit` (413). If the function itself returns an error, Fiber just replies `500 Internal Server Error`, so make sure the last branch always writes a response. Details in [Error Handling](#fiber--error-handling).

```go
func errorHandler(
	c *fiber.Ctx, err error) error {
	code := 500
	msg := "server error"
	var ae *AppError
	var fe *fiber.Error
	switch {
	case errors.As(err, &ae):
		code, msg = ae.Status, ae.Message
	case errors.As(err, &fe):
		code, msg = fe.Code, fe.Message
	default:
		log.Println("internal:", err)
	}
	return c.Status(code).JSON(fiber.Map{
		"error": msg,
	})
}
```

#### AppError and errors.Is

- Lower layers return plain errors (`ErrNotFound`); nothing there knows about HTTP.
- `toAppError` in the HTTP layer maps errors to statuses: `errors.Is` for sentinel errors (also when wrapped with `fmt.Errorf("...: %w", err)`), `errors.As` for error types.
- A `nil` result means the error is unknown and must become `500`.

**Use when:** separating business logic from HTTP: the repository does not need to import `fiber`.

**Watch out:** use `errors.Is`/`errors.As`, not `err == ErrNotFound`: a direct comparison fails as soon as the error is wrapped with `%w`.

```go
var ErrNotFound = errors.New("not found")

type AppError struct {
	Status  int
	Message string
}

func (e *AppError) Error() string {
	return e.Message
}

func toAppError(err error) *AppError {
	var ae *AppError
	switch {
	case errors.As(err, &ae):
		return ae
	case errors.Is(err, ErrNotFound):
		return &AppError{404, "not found"}
	}
	return nil
}
```

#### Panics: recover with a stack trace

- `recover.New` catches panics in handlers and in the middleware below it, and returns them as an `error`.
- `EnableStackTrace` calls `StackTraceHandler`; there the stack is written to your own log (the default goes to stderr).
- After that the error flows to the `ErrorHandler` like any other.

**Use when:** one panic (nil map, index out of range) does not take the whole server down.

**Watch out:** `recover` only catches panics in the **request goroutine**. A panic in a goroutine you started yourself still kills the process; put a `defer recover()` inside that goroutine.

```go
func logPanic(c *fiber.Ctx, e any) {
	log.Printf("panic: %v\n%s", e,
		debug.Stack())
}

func mount(app *fiber.App) {
	app.Use(recover.New(recover.Config{
		EnableStackTrace:  true,
		StackTraceHandler: logPanic,
	}))
}
```

</div>

**Recommendation:** handlers `return err`, and one `ErrorHandler` in `fiber.Config` maps errors to JSON. Details in [Error Handling](#fiber--error-handling); validation errors in [Validation Error Handling](#validation--error-handling).

## Uploads, files, and static

**What it is for:** receiving client files safely and serving static files.

**Input:** `c` is the `*fiber.Ctx` and `app` is the `*fiber.App`.

<div class="versions">

#### One file ★

- `c.FormFile("file")` takes the file from the form field named `file`, returning a `*multipart.FileHeader` (name, size, headers).
- `c.SaveFile(file, path)` copies the file to disk.
- `filepath.Base` strips directories from the client-sent name.

**Use when:** profile photos, attachments, and CSV imports.

**Watch out:** do not trust `file.Filename`; it is safer to generate your own name (for example a UUID + an allowed extension) so files do not overwrite each other. A request that is not `multipart/form-data` makes `FormFile` return an error (`request Content-Type has bad boundary or is not multipart/form-data`, tried).

```go
file, err := c.FormFile("file")
if err != nil {
	return fiber.ErrBadRequest
}
name := filepath.Base(file.Filename)
dst := filepath.Join("uploads", name)
err = c.SaveFile(file, dst)
if err != nil {
	return err
}
return c.SendString(name)
```

#### Many files

- `c.MultipartForm()` reads the whole form: `form.File` holds files per field name, `form.Value` holds ordinary fields.
- Several files with the same field name land in one slice: `form.File["files"]`.
- `c.SaveFile` is called per file.

**Use when:** uploading a gallery or several attachments at once.

**Watch out:** limit the number of files (`len(form.File["files"])`) and the size per file yourself. `BodyLimit` only limits the **total** body.

```go
form, err := c.MultipartForm()
if err != nil {
	return fiber.ErrBadRequest
}
for _, f := range form.File["files"] {
	name := filepath.Base(f.Filename)
	dst := "uploads/" + name
	err = c.SaveFile(f, dst)
	if err != nil {
		return err
	}
}
return c.SendStatus(fiber.StatusNoContent)
```

#### Size limit ★

- `BodyLimit` in `fiber.Config` caps the request body size; the default is 4 MB. Fiber rejects a larger request with `413 Request Entity Too Large` before the handler is called.
- `file.Size` gives one file's size for a stricter limit.
- `fiber.ErrRequestEntityTooLarge` is a ready-made `413`.

**Use when:** preventing clients from sending huge bodies that use up memory.

**Watch out:** `BodyLimit` applies to **every** route, so the value must fit the biggest upload endpoint and other routes need their own limits. Tried: a 3000-byte body with `BodyLimit: 1024` got `413` and the connection was closed. In `app.Test` the result is the error `body size exceeds the given limit`, not a `413` response.

```go
const maxSize = 2 * 1024 * 1024

func newApp() *fiber.App {
	app := fiber.New(fiber.Config{
		BodyLimit: 5 * 1024 * 1024,
	})
	app.Post("/upload", upload)
	return app
}

func upload(c *fiber.Ctx) error {
	file, err := c.FormFile("file")
	if err != nil {
		return err
	}
	if file.Size <= maxSize {
		return c.SendStatus(204)
	}
	return fiber.ErrRequestEntityTooLarge
}
```

#### Checking the file type

- `file.Open()` opens the file content; the first 512 bytes are enough for `http.DetectContentType`.
- The type is guessed from the **content** (magic bytes), not from the name or header.
- `415 Unsupported Media Type` is the fitting code for a rejected type.

**Use when:** accepting only images, PDFs, or other allowed types.

**Watch out:** `file.Header.Get("Content-Type")` and the extension come from the client and are easy to fake (tried: the header that arrived was `application/octet-stream`). Always check the content. Even the type from `DetectContentType` is only a guess, not a guarantee the file is safe.

```go
file, err := c.FormFile("file")
if err != nil {
	return fiber.ErrBadRequest
}
f, err := file.Open()
if err != nil {
	return err
}
defer f.Close()

head := make([]byte, 512)
n, _ := f.Read(head)
kind := http.DetectContentType(head[:n])
ok := kind == "image/png" ||
	kind == "image/jpeg"
if !ok {
	return fiber.NewError(
		fiber.StatusUnsupportedMediaType,
		"only png or jpeg")
}
```

#### Static: app.Static

- `app.Static(prefix, root, config?)` serves the `root` folder under `prefix`.
- `Index` is the file for folder paths (default `index.html`), `MaxAge` fills `Cache-Control: public, max-age=...`, and `Compress` compresses files.
- `Browse: true` shows a folder listing.

**Use when:** CSS, JavaScript, images, and static sites.

**Watch out:** tried: `MaxAge: 3600` gives `Cache-Control: public, max-age=3600`; a folder without `index.html` answers `404`; with `Browse: true` the folder listing is open to anyone. Do not turn it on in production, and never point `root` at a folder that holds secrets.

```go
app.Static("/assets", "./public",
	fiber.Static{
		Index:    "index.html",
		MaxAge:   3600,
		Compress: true,
		Browse:   false,
	})
```

#### embed.FS: static inside the binary

- `//go:embed static` puts the `static` folder inside the binary at build time.
- `fs.Sub` removes the `static/` prefix so `/static/app.css` points to `app.css`.
- `filesystem.New` from `fiber/v2/middleware/filesystem` serves an `http.FileSystem`; `http.FS` turns an `fs.FS` into one.

**Use when:** a single binary with no companion folder when deploying.

**Watch out:** the `static` folder must exist at build time and not be empty, or `go build` fails. Tried: `/static/app.css` answered `200` with `Content-Type: text/css` and a missing file `404`.

```go
//go:embed static
var staticFS embed.FS

func mount(app *fiber.App) {
	sub, _ := fs.Sub(staticFS, "static")
	cfg := filesystem.Config{
		Root: http.FS(sub),
	}
	app.Use("/static", filesystem.New(cfg))
}
```

</div>

**Recommendation:** take the name with `filepath.Base` (or generate your own), set `BodyLimit`, and check the type from the content. Details in [Uploads, Files & Static](#fiber--file-static).

## Server and graceful shutdown

**What it is for:** running the server with time limits, stopping it cleanly, and preparing endpoints for the orchestrator.

**Input:** `app` is a `*fiber.App`; `db` is your own database connection with a `Ping() error` method.

<div class="versions">

#### Timeouts in fiber.Config ★

- `ReadTimeout` limits the time to read the whole request, `WriteTimeout` the time to write the response, and `IdleTimeout` how long an idle keep-alive connection is kept.
- The values are passed to fasthttp underneath Fiber.
- `BodyLimit` limits the body size.

**Use when:** protecting the server from slow clients or hanging connections.

**Watch out:** the default is **zero**, meaning no limit (`ReadTimeout`, `WriteTimeout`, and `IdleTimeout` are all `0s`, tried), so a slow client can hold a connection forever. Always set them in production.

```go
app := fiber.New(fiber.Config{
	ReadTimeout:  10 * time.Second,
	WriteTimeout: 15 * time.Second,
	IdleTimeout:  60 * time.Second,
	BodyLimit:    4 * 1024 * 1024,
})
log.Fatal(app.Listen(":8080"))
```

#### Graceful shutdown ★

- `signal.NotifyContext` cancels `ctx` on `Ctrl+C` or `SIGTERM` (the deploy signal from Docker and Kubernetes).
- `app.Listen` blocks, so it runs in a goroutine; `<-ctx.Done()` waits for the signal on the main goroutine.
- `app.ShutdownWithTimeout(d)` stops accepting new connections and waits for running requests, at most `d`.

**Use when:** deploying without cutting off requests that are running.

**Watch out:** after a shutdown, `app.Listen` returns `nil` (not an error), so the `if err != nil` in the goroutine does not run on a normal shutdown (tried). `ShutdownWithTimeout` does not close idle keep-alive connections, so set `ReadTimeout` too.

```go
ctx, stop := signal.NotifyContext(
	context.Background(),
	os.Interrupt, syscall.SIGTERM)
defer stop()

go func() {
	err := app.Listen(":8080")
	if err != nil {
		log.Println("server:", err)
		stop()
	}
}()

<-ctx.Done()
err := app.ShutdownWithTimeout(
	10 * time.Second)
if err != nil {
	log.Println("shutdown:", err)
}
```

#### Health and readiness

- `healthcheck.New()` installs two endpoints: `/livez` (the process is alive) and `/readyz` (ready to take traffic).
- `ReadinessProbe` takes a function that returns a `bool`; `false` becomes `503 Service Unavailable`.
- The paths can be changed with `LivenessEndpoint` and `ReadinessEndpoint`.

**Use when:** liveness and readiness probes in Kubernetes or a load balancer.

**Watch out:** the default paths are `/livez` and `/readyz`, **not** `/healthz` (`/healthz` answers `404`, tried). Match them to your probe configuration.

```go
func ready(c *fiber.Ctx) bool {
	return db.Ping() == nil
}

func mount(app *fiber.App) {
	app.Use(healthcheck.New(
		healthcheck.Config{
			ReadinessProbe: ready,
		}))
}
```

#### TLS, Prefork, and Hooks

- `ListenTLS(addr, certFile, keyFile)` runs HTTPS directly from Go.
- `Prefork: true` runs several child processes (usually one per CPU) sharing the same port.
- `app.Hooks().OnShutdown(fn)` runs `fn` at shutdown, a good place to close database connections.

**Use when:** HTTPS without a reverse proxy, using every CPU with one port, and tidying resources at shutdown.

**Watch out:** with `Prefork`, every process has its **own memory**: globals, caches, and in-memory stores are not shared (tried: six requests landed on different processes and almost all reported `hits=1`). In Docker, one process per container is usually simpler. `OnShutdown` fires on `ShutdownWithTimeout` (tried).

```go
app := fiber.New(fiber.Config{
	Prefork: true,
})
app.Hooks().OnShutdown(func() error {
	log.Println("bye")
	return nil
})
log.Fatal(app.ListenTLS(":443",
	"cert.pem", "key.pem"))
```

</div>

**Recommendation:** set `ReadTimeout`/`WriteTimeout`/`IdleTimeout`, `signal.NotifyContext`, and `app.ShutdownWithTimeout`. A full template is in [Full Template](#fiber--template); details in [Server](#fiber--server).

## Testing

**What it is for:** testing routes, handlers, and middleware without opening a port.

**Input:** `t` is the `*testing.T` and `app` is the `*fiber.App` from `NewApp(deps)`; `Auth` and `errorHandler` are your own.

<div class="versions">

#### app.Test ★

- `app.Test(req, msTimeout)` runs the request through the whole app (router, middleware, handler) without opening a port.
- `httptest.NewRequest` from the stdlib creates an `*http.Request`.
- `resp` is an ordinary `*http.Response`; read `resp.StatusCode`, headers, and `resp.Body`.

**Use when:** testing routes and middleware quickly in `go test`.

**Watch out:** the default `app.Test` timeout is **1 second**: a slower handler yields the error `test: timeout error 1000ms` (tried). Pass `-1` for no limit, or your own millisecond value.

```go
req := httptest.NewRequest(
	"GET", "/api/v1/users/1", nil)
resp, err := app.Test(req, -1)
if err != nil {
	t.Fatal(err)
}
if resp.StatusCode != fiber.StatusOK {
	t.Errorf("status %d", resp.StatusCode)
}
```

#### Table tests

- Each table row is one scenario: name, method, path, and the expected status.
- `t.Run(name, ...)` creates a separate sub-test, so one failure does not hide the others.
- The app is built once outside the loop (`NewApp(deps)`).

**Use when:** many cases (success, bad input, missing, wrong method) without copying code.

**Watch out:** tests that share one `app` also share its data (the in-memory store): build a fresh `NewApp` per test when a test changes data, and use exactly the same app as production.

```go
tests := []struct {
	name   string
	method string
	path   string
	status int
}{
	{"found", "GET", "/users/1", 200},
	{"missing", "GET", "/users/9", 404},
	{"patch", "PATCH", "/users/1", 405},
}
for _, tc := range tests {
	t.Run(tc.name, func(t *testing.T) {
		req := httptest.NewRequest(
			tc.method, tc.path, nil)
		resp, err := app.Test(req, -1)
		if err != nil {
			t.Fatal(err)
		}
		if resp.StatusCode != tc.status {
			t.Errorf("status %d, want %d",
				resp.StatusCode, tc.status)
		}
	})
}
```

#### Testing your own middleware

- Build a small app containing only the middleware under test and one probe route.
- One `*http.Request` may be reused after its header is changed.
- The first result proves the middleware rejects, the second proves it lets the request through.

**Use when:** testing a middleware apart from the real handlers.

**Watch out:** a request body can only be read once: for requests with a body, build a new `httptest.NewRequest` for each call. If the middleware stores data in `c.Locals`, the probe route can read it and return it as the body to check.

```go
app := fiber.New()
app.Use(Auth())
app.Get("/ping", func(c *fiber.Ctx) error {
	return c.SendString("pong")
})

req := httptest.NewRequest(
	"GET", "/ping", nil)
resp, _ := app.Test(req, -1)
fmt.Println(resp.StatusCode) // 401

req.Header.Set("X-Key", "secret")
resp, _ = app.Test(req, -1)
fmt.Println(resp.StatusCode) // 200
```

#### Checking the JSON response

- `resp.Body` is an `io.ReadCloser`; `json.NewDecoder(resp.Body).Decode(&got)` reads it directly.
- A small struct holding only the fields you check is more robust than comparing the whole JSON string.
- `defer resp.Body.Close()` follows the usual `net/http` habit.

**Use when:** making sure of the response content, not only the status.

**Watch out:** field order and spacing in JSON are not guaranteed, so do not compare raw strings. Read `resp.Body` only once; after reading it is exhausted.

```go
req := httptest.NewRequest(
	"GET", "/users/1", nil)
resp, err := app.Test(req, -1)
if err != nil {
	t.Fatal(err)
}
defer resp.Body.Close()

var got struct {
	Data struct {
		Name string `json:"name"`
	} `json:"data"`
}
dec := json.NewDecoder(resp.Body)
if err := dec.Decode(&got); err != nil {
	t.Fatal(err)
}
if got.Data.Name != "Andi" {
	t.Errorf("name %q", got.Data.Name)
}
```

#### Testing the ErrorHandler

- Install the same `ErrorHandler` as production into the test app.
- A route that returns a raw error makes sure the handler maps it to a generic `500`.
- The test checks two things: status `500` and that the real error text is **not** in the body.

**Use when:** making sure internal errors never leak to the client.

**Watch out:** without your own `ErrorHandler` the same test fails: the body holds `db secret` (tried). So this test also guards against the `ErrorHandler` being dropped from `fiber.Config`.

```go
app := fiber.New(fiber.Config{
	ErrorHandler: errorHandler,
})
app.Get("/x", func(c *fiber.Ctx) error {
	return errors.New("db secret")
})

req := httptest.NewRequest("GET", "/x", nil)
resp, _ := app.Test(req, -1)
b, _ := io.ReadAll(resp.Body)
s := string(b)
leak := strings.Contains(s, "secret")
if resp.StatusCode != 500 || leak {
	t.Errorf("leak: %d", resp.StatusCode)
}
```

</div>

**Recommendation:** build the app with `NewApp(deps)` and test through `app.Test(req, -1)` with a table of cases. Details in [Testing](#fiber--testing).

## Project structure

**What it is for:** organizing handlers, dependencies, and the app so they are easy to test and replace.

**Input:** `Product` is your own struct and `NewMemStore()` is an in-memory store that satisfies `ProductStore`.

<div class="versions">

#### Handler struct + dependency ★

- Handlers are methods of a struct that holds the dependency (`store`), so there are no global variables.
- `ProductStore` is the interface the handler needs; the implementation (memory or database) is given through the constructor.
- The handler only reads input, calls the store, and writes the response; errors are simply `return`ed.

**Use when:** handlers that are easy to test and a database that is easy to swap.

**Watch out:** define the interface on the **consumer** side (the handler), keep it small, and include only the methods used. A big interface made on the database side makes test fakes long.

```go
type ProductHandler struct {
	store ProductStore
}

func NewProductHandler(
	s ProductStore) *ProductHandler {
	return &ProductHandler{store: s}
}

func (h *ProductHandler) Get(
	c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return fiber.ErrBadRequest
	}
	p, err := h.store.Get(id)
	if err != nil {
		return err
	}
	return c.JSON(fiber.Map{"data": p})
}
```

#### NewApp(deps) ★

- `NewApp(deps)` builds a complete `*fiber.App` with Config, middleware, and every route, **without** starting a server.
- `Deps` gathers dependencies in one struct, so adding one does not change function signatures in many places.
- The same function is used by `main` and by the tests.

**Use when:** tests that use the exact production app, with a fake store.

**Watch out:** do not call `app.Listen` inside `NewApp`; if you do, tests will open a port. Keep `Listen` and shutdown in `main`.

```go
type Deps struct {
	Store ProductStore
}

func NewApp(d Deps) *fiber.App {
	app := fiber.New(fiber.Config{
		ErrorHandler: errorHandler,
	})
	h := NewProductHandler(d.Store)
	api := app.Group("/api/v1")
	api.Get("/products/:id", h.Get)
	return app
}
```

#### Wiring in main

- `main` is the only place that knows the concrete implementation: it creates the store, builds `Deps`, and calls `NewApp`.
- After that `main` only manages the server lifecycle: start, wait for a signal, shut down.
- Replacing memory with PostgreSQL changes only one line here.

**Use when:** assembling the app from its parts (constructor injection).

**Watch out:** do not call `os.Exit` or `log.Fatal` after a `defer` is registered: `defer stop()` will not run. See the full example in [Full Template](#fiber--template).

```go
func main() {
	store := NewMemStore()
	app := NewApp(Deps{Store: store})

	ctx, stop := signal.NotifyContext(
		context.Background(), os.Interrupt)
	defer stop()
	go func() { _ = app.Listen(":8080") }()

	<-ctx.Done()
	_ = app.ShutdownWithTimeout(
		10 * time.Second)
}
```

</div>

**Recommendation:** a handler struct with dependencies through a constructor, `NewApp(deps)`, and assembly in `main`. Details in [Project Structure](#fiber--struktur-proyek); a full example in [Full Template](#fiber--template).
