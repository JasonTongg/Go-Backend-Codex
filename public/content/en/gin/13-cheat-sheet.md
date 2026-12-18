A quick-lookup summary of Gin syntax. Each section shows several versions of the syntax for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, just hover over a card to peek at its explanation. Cards marked ★ with a colored border are the recommended version. Full explanations are in each chapter.

All code on this page was compiled with Go 1.26 and Gin v1.12.0, and the behaviour named under **Watch out** was tried with `httptest` or a real server.

```guide
{
  "q": "What code are you looking for?",
  "options": [
    {
      "label": "Getting started and routing",
      "hint": "gin.New · Group · NoRoute",
      "q": "About what?",
      "options": [
        {
          "label": "Creating the engine",
          "hint": "gin.Default · gin.New",
          "cards": [
            "Creating the engine and mode / gin.Default: Logger + Recovery",
            "Creating the engine and mode / gin.New: attach your own ★"
          ]
        },
        {
          "label": "Release or test mode",
          "hint": "SetMode · GIN_MODE",
          "cards": [
            "Creating the engine and mode / Release mode ★",
            "Creating the engine and mode / Test mode"
          ]
        },
        {
          "label": "Routes and parameters",
          "hint": ":id · *path · Any",
          "cards": [
            "Routing / Methods and path parameters ★",
            "Routing / Wildcard and Any"
          ]
        },
        {
          "label": "Route groups (/api/v1)",
          "hint": "r.Group",
          "cards": [
            "Routing / Route groups ★"
          ]
        },
        {
          "label": "404, 405, and trailing slash",
          "hint": "NoRoute · NoMethod · Redirect",
          "cards": [
            "Routing / 404 and 405 in JSON",
            "Routing / Trailing slash: redirect"
          ]
        },
        {
          "label": "Listing the routes",
          "hint": "r.Routes()",
          "cards": [
            "Routing / List routes: r.Routes()"
          ]
        }
      ]
    },
    {
      "label": "Reading the request",
      "hint": "Query · Param · ShouldBind",
      "q": "Where does the data come from?",
      "options": [
        {
          "label": "Path parameter as a number",
          "hint": "Param + strconv.Atoi",
          "cards": [
            "Reading the request / Path parameter + strconv ★"
          ]
        },
        {
          "label": "Query string",
          "hint": "Query · DefaultQuery · GetQuery",
          "cards": [
            "Reading the request / Query string ★",
            "Reading the request / Query array and map"
          ]
        },
        {
          "label": "Headers and cookies",
          "hint": "GetHeader · Cookie",
          "cards": [
            "Reading the request / Header and cookie"
          ]
        },
        {
          "label": "HTML form",
          "hint": "PostForm · DefaultPostForm",
          "cards": [
            "Reading the request / Form fields"
          ]
        },
        {
          "label": "Bind to a struct",
          "hint": "ShouldBindQuery · ShouldBindUri",
          "cards": [
            "Reading the request / Bind to a struct"
          ]
        },
        {
          "label": "Raw body",
          "hint": "GetRawData",
          "cards": [
            "Reading the request / Raw body"
          ]
        },
        {
          "label": "Client IP and proxies",
          "hint": "ClientIP · SetTrustedProxies",
          "cards": [
            "Reading the request / Client IP + trusted proxies ★"
          ]
        }
      ]
    },
    {
      "label": "Writing the response",
      "hint": "JSON · String · File · SSE",
      "q": "Which response?",
      "options": [
        {
          "label": "Plain JSON",
          "hint": "c.JSON · gin.H",
          "cards": [
            "Response / JSON: gin.H or struct ★"
          ]
        },
        {
          "label": "Special JSON",
          "hint": "PureJSON · AsciiJSON · SecureJSON",
          "cards": [
            "Response / PureJSON: no HTML escaping",
            "Response / Variants: Indented, Ascii, Secure"
          ]
        },
        {
          "label": "Text, CSV, bytes, 204",
          "hint": "String · Data · Status",
          "cards": [
            "Response / String, Data, Status"
          ]
        },
        {
          "label": "Headers and cookies",
          "hint": "Header · SetSameSite · SetCookie",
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
          "hint": "File · FileAttachment",
          "cards": [
            "Response / Files and downloads"
          ]
        },
        {
          "label": "Streaming or SSE",
          "hint": "Stream · SSEvent",
          "cards": [
            "Response / SSE and streaming"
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
      "label": "Middleware and errors",
      "hint": "Next · Abort · c.Error",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Write a middleware",
          "hint": "HandlerFunc · c.Next",
          "cards": [
            "Middleware / Writing middleware ★"
          ]
        },
        {
          "label": "Reject a request",
          "hint": "AbortWithStatusJSON",
          "cards": [
            "Middleware / Stopping the chain: Abort ★"
          ]
        },
        {
          "label": "Attach middleware",
          "hint": "Use · Group · route",
          "cards": [
            "Middleware / Attaching: global, group, route"
          ]
        },
        {
          "label": "Share data between middleware",
          "hint": "Set · Get · MustGet",
          "cards": [
            "Middleware / Sharing data: Set and Get"
          ]
        },
        {
          "label": "Request ID, CORS, recovery",
          "hint": "RequestID · CORS · CustomRecovery",
          "cards": [
            "Middleware / Request ID",
            "Middleware / CORS with preflight",
            "Middleware / Recovery with a JSON response"
          ]
        },
        {
          "label": "Record an error in a handler",
          "hint": "c.Error · c.Errors",
          "cards": [
            "Error handling / c.Error in a handler ★"
          ]
        },
        {
          "label": "Central error handler",
          "hint": "ErrorHandler · errors.As",
          "cards": [
            "Error handling / Central error handler ★"
          ]
        },
        {
          "label": "Map errors to statuses",
          "hint": "errors.Is · AppError",
          "cards": [
            "Error handling / AppError and errors.Is"
          ]
        }
      ]
    },
    {
      "label": "Context and goroutines",
      "hint": "Context · WithTimeout · Copy",
      "q": "What is the problem?",
      "options": [
        {
          "label": "Stop when the client leaves",
          "hint": "Request.Context().Done()",
          "cards": [
            "Context, goroutines, and timeouts / Request context ★"
          ]
        },
        {
          "label": "Per-request timeout",
          "hint": "WithTimeout · WithContext",
          "cards": [
            "Context, goroutines, and timeouts / Per-request timeout ★"
          ]
        },
        {
          "label": "Goroutine inside a handler",
          "hint": "c.Copy()",
          "cards": [
            "Context, goroutines, and timeouts / c.Copy() before a goroutine ★"
          ]
        },
        {
          "label": "Job after the response",
          "hint": "WithoutCancel",
          "cards": [
            "Context, goroutines, and timeouts / Background job after the response"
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
          "hint": "FormFile · SaveUploadedFile",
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
          "hint": "MaxBytesReader · MaxMultipartMemory",
          "cards": [
            "Uploads, files, and static / Size limits ★"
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
          "hint": "Static · StaticFile · StaticFS",
          "cards": [
            "Uploads, files, and static / Static: folders and files",
            "Uploads, files, and static / embed.FS: static inside the binary"
          ]
        }
      ]
    },
    {
      "label": "Server and deploy",
      "hint": "http.Server · Shutdown · TLS",
      "q": "What do you want to set up?",
      "options": [
        {
          "label": "Server with timeouts",
          "hint": "http.Server · ReadHeaderTimeout",
          "cards": [
            "Server and graceful shutdown / http.Server with timeouts ★"
          ]
        },
        {
          "label": "Stop the server cleanly",
          "hint": "NotifyContext · Shutdown",
          "cards": [
            "Server and graceful shutdown / Graceful shutdown ★"
          ]
        },
        {
          "label": "Health checks",
          "hint": "/healthz · /readyz",
          "cards": [
            "Server and graceful shutdown / Health and readiness"
          ]
        },
        {
          "label": "HTTPS and IP behind a CDN",
          "hint": "RunTLS · TrustedPlatform",
          "cards": [
            "Server and graceful shutdown / HTTPS and proxy platform"
          ]
        }
      ]
    },
    {
      "label": "Testing and structure",
      "hint": "httptest · NewRouter · handler struct",
      "q": "What do you want to test or organize?",
      "options": [
        {
          "label": "Test routes with httptest",
          "hint": "NewRecorder · ServeHTTP",
          "cards": [
            "Testing / httptest + ServeHTTP ★",
            "Testing / Table-driven test"
          ]
        },
        {
          "label": "Test a single handler",
          "hint": "CreateTestContext",
          "cards": [
            "Testing / gin.CreateTestContext"
          ]
        },
        {
          "label": "Test middleware and JSON",
          "hint": "Auth test · json.Unmarshal",
          "cards": [
            "Testing / Testing a middleware alone",
            "Testing / Asserting a JSON response"
          ]
        },
        {
          "label": "Handler with dependencies",
          "hint": "handler struct · interface",
          "cards": [
            "Project structure / Handler struct + dependencies ★"
          ]
        },
        {
          "label": "Router and main",
          "hint": "NewRouter(deps) · main",
          "cards": [
            "Project structure / NewRouter(deps) ★",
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

- card code is **inside a handler**: `c` is a `*gin.Context` and `r` is a `*gin.Engine`;
- a card that writes `func ...` or `type ...` is file-level code;
- `listUsers`, `createUser`, `me`, `stats`, and the like are your own `func(*gin.Context)` handlers; `Timer()`, `Auth()`, `Limit()` are your own middleware;
- the imports a card needs (`net/http`, `time`, `errors`, `log`, and so on) are not written in the cards.

## Creating the engine and mode

**What it is for:** choosing how to create the engine (`gin.Default` or `gin.New`) and the right mode for development, production, and tests.

**Input:** none.

<div class="versions">

#### gin.Default: Logger + Recovery

- `gin.Default()` creates the engine and attaches two middleware: `Logger()` (one log line per request) and `Recovery()` (a panic becomes a 500 response).
- `r.Run(":8080")` starts the server and returns only on failure, so it is wrapped in `log.Fatal`.
- `gin.H` is a `map[string]any` for short JSON.

**Use when:** learning, prototypes, and small APIs.

**Watch out:** The built-in Logger writes plain text to stdout, not JSON. For production with structured logs, use `gin.New()` and your own logger.

```go
func main() {
	r := gin.Default()
	// = gin.New() + Logger() + Recovery()
	r.GET("/ping", func(c *gin.Context) {
		c.JSON(200, gin.H{"msg": "pong"})
	})
	log.Fatal(r.Run(":8080"))
}
```

#### gin.New: attach your own ★

- `gin.New()` creates an **empty** engine with no middleware.
- `LoggerWithConfig` with `SkipPaths` skips the log for some paths, such as a health check called every second.
- `gin.Recovery()` is attached by hand; without it a panic in a handler is not turned into a 500.

**Use when:** production: you choose the logger, recovery, and their order yourself.

**Watch out:** forgetting `Recovery()` means Gin does not catch the panic: `net/http` only closes the connection and the client gets an empty reply (tried with `curl`: "Empty reply from server").

```go
r := gin.New()
r.Use(gin.LoggerWithConfig(gin.LoggerConfig{
	SkipPaths: []string{"/healthz"},
}))
r.Use(gin.Recovery())
```

#### Release mode ★

- There are three modes: `gin.DebugMode` (default), `gin.ReleaseMode`, and `gin.TestMode`.
- The mode is read from the `GIN_MODE` environment variable at start-up, and `gin.SetMode` overrides it.
- In `debug`, Gin prints every route when it is registered and other warnings; in `release` all of that is quiet.

**Use when:** production servers and containers.

**Watch out:** call `SetMode` **before** registering routes; routes registered in debug mode have already been printed.

```go
gin.SetMode(gin.ReleaseMode)
// or from outside: GIN_MODE=release ./app
r := gin.New()
fmt.Println(gin.Mode())        // release
fmt.Println(gin.IsDebugging()) // false
log.Fatal(r.Run(":8080"))
```

#### Test mode

- `gin.TestMode` turns off debug output, so `go test` output stays clean.
- `TestMain` runs once before all tests in the package.

**Use when:** `_test.go` files that build a router or call `gin.CreateTestContext`.

**Watch out:** without it, every test prints the debug route list to the output.

```go
func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	os.Exit(m.Run())
}
```

</div>

**Recommendation:** use `gin.New()` with the logger and recovery you choose for production, `GIN_MODE=release` on servers, and `gin.TestMode` in tests. Details in [Introduction & Setup](#gin--pengantar).

## Routing

**What it is for:** registering routes, grouping them, and controlling what happens when a route is missing.

**Input:** `r` is a `*gin.Engine`; `listUsers`, `createUser`, `echo`, and the like are your own `func(*gin.Context)` handlers.

<div class="versions">

#### Methods and path parameters ★

- One method per function: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS`.
- `:id` captures one path segment; `c.Param("id")` returns it as a string.
- A handler is a `func(*gin.Context)`, so it can be a named function or a method.

**Use when:** ordinary REST APIs.

**Watch out:** `:id` is always a string. Convert it with `strconv.Atoi` and reply 400 on failure (see the "Path parameter + strconv" card).

```go
r.GET("/users/:id", func(c *gin.Context) {
	c.String(200, "user %s", c.Param("id"))
})
r.POST("/users", createUser)
r.PUT("/users/:id", updateUser)
r.PATCH("/users/:id", patchUser)
r.DELETE("/users/:id", deleteUser)
```

#### Wildcard and Any

- `*path` captures the rest of the path, including its leading slash: `/files/a/b.txt` gives `/a/b.txt`.
- `Any` registers all standard methods at once.
- `Handle` is for methods outside the standard ones.

**Use when:** simple proxies, file servers, or one handler for many methods.

**Watch out:** a wildcard must be last in the path, and its value always starts with `/`.

```go
r.GET("/files/*path", func(c *gin.Context) {
	c.String(200, c.Param("path"))
})
r.Any("/echo", echo)
r.Handle("PURGE", "/cache", purge)
```

#### Route groups ★

- `Group(prefix, middleware...)` creates a sub-router with a shared path prefix.
- Groups nest: `/api`, then `/api/v1`, then `/api/v1/admin`.
- Middleware passed to `Group` only applies to routes in that group.
- The curly braces `{ }` are only a writing style and mean nothing to Gin.

**Use when:** API versions (`/api/v1`) and areas that need their own middleware (admin).

**Watch out:** middleware attached with `Use` **after** routes are registered does not apply to those routes.

```go
api := r.Group("/api")
v1 := api.Group("/v1")
{
	v1.GET("/users", listUsers)
	v1.POST("/users", createUser)
}
admin := v1.Group("/admin", AuthRequired())
admin.GET("/stats", stats)
```

#### 404 and 405 in JSON

- `NoRoute` handles paths that match no route.
- `HandleMethodNotAllowed = true` makes Gin reply **405** (not 404) when the path exists but the method is wrong, and it fills the `Allow` header.
- `NoMethod` is the handler for that 405.

**Use when:** APIs whose every response is JSON, even when the route is missing.

**Watch out:** without `HandleMethodNotAllowed = true`, `NoMethod` is never called and a wrong method gives 404.

```go
r.HandleMethodNotAllowed = true
r.NoRoute(func(c *gin.Context) {
	c.JSON(404, gin.H{"error": "not found"})
})
r.NoMethod(func(c *gin.Context) {
	c.JSON(405, gin.H{"error": "method"})
})
```

#### Trailing slash: redirect

- `RedirectTrailingSlash` (default `true`) redirects `/users/` to `/users` (or the reverse) when only the slash differs.
- Redirect codes: `301` for GET, `307` for other methods (the body is sent again).
- `RedirectFixedPath` (default `false`) also fixes letter case and double slashes.

**Use when:** understanding why a client got a redirect, or turning it off for a strict API.

**Watch out:** clients that do not follow redirects (or turn POST into GET) will fail; if needed, set `RedirectTrailingSlash = false` so `/users/` is a plain 404.

```go
r.RedirectTrailingSlash = true  // default
r.RedirectFixedPath = false     // default
r.GET("/users", listUsers)
// GET /users/ -> 301 Location: /users
// POST /users/ -> 307 Location: /users
```

#### List routes: r.Routes()

- `Routes()` returns a `[]gin.RouteInfo` with `Method`, `Path`, and `Handler` (the function name).
- The order follows registration and can be used in tests.

**Use when:** tests that make sure key routes are registered, or printing an API map.

**Watch out:** it only holds routes registered at the time of the call.

```go
for _, ri := range r.Routes() {
	fmt.Println(ri.Method, ri.Path)
}
// GET /users/:id
// POST /users
```

</div>

**Recommendation:** group routes with `Group("/api/v1")`, set `HandleMethodNotAllowed = true`, and reply 404/405 in JSON. Details in [Routing](#gin--routing).

## Reading the request

**What it is for:** taking data from the path, query, headers, cookies, forms, and body.

**Input:** `c` is the `*gin.Context` inside a handler.

<div class="versions">

#### Path parameter + strconv ★

- `c.Param` always returns a string.
- `strconv.Atoi` converts to `int`; `id < 1` rejects 0 and negative numbers.
- `return` after replying 400 is required so the handler does not continue.

**Use when:** reading, changing, or deleting one record by id.

**Watch out:** `Atoi("12abc")` fails, but `Atoi("+5")` succeeds as 5; if the id format is strict, use `ShouldBindUri` with a `binding` tag instead.

```go
id, err := strconv.Atoi(c.Param("id"))
if err != nil || id < 1 {
	c.JSON(400, gin.H{"error": "bad id"})
	return
}
c.JSON(200, gin.H{"id": id})
```

#### Query string ★

- `Query(k)` returns `""` when the key is missing.
- `DefaultQuery(k, def)` gives a default when the key is missing.
- `GetQuery(k)` returns `(value, found)`, so it can tell `?limit=` (present, empty) from not sent.

**Use when:** filters, search, and pagination (`?q=coffee&page=2`).

**Watch out:** the result is always a string; for numbers and validation, bind to a struct with `ShouldBindQuery` (see the "Bind to a struct" card).

```go
q := c.Query("q")                  // ""
page := c.DefaultQuery("page", "1")
lim, ok := c.GetQuery("limit")
c.JSON(200, gin.H{
	"q": q, "page": page,
	"limit": lim, "found": ok,
})
```

#### Query array and map

- `QueryArray` collects every value of a repeated key.
- `QueryMap` reads keys shaped like `name[key]=value` into a `map[string]string`.
- When nothing is sent: `QueryArray` returns a `nil` slice (`null` in JSON) and `QueryMap` an empty map. There is no error.

**Use when:** multiple filters (`?tag=a&tag=b`) and dynamic filters (`filter[role]=admin`).

**Watch out:** `?tag=a,b` (comma separated) is read as one value `"a,b"`; split it yourself with `strings.Split`.

```go
tags := c.QueryArray("tag")
// ?tag=a&tag=b -> [a b]
role := c.QueryMap("filter")
// ?filter[role]=admin -> map[role:admin]
c.JSON(200, gin.H{"tags": tags, "f": role})
```

#### Header and cookie

- `GetHeader` ignores the case of the header name and returns `""` when it is missing.
- `c.Cookie(name)` returns `(value, error)`; the error is `http.ErrNoCookie` when the cookie is missing.
- The cookie value is already unescaped.

**Use when:** reading a token, API key, or session id from the request.

**Watch out:** do not trust a client header such as `X-User-Id` for identity; it can be forged, use a verified token.

```go
ua := c.GetHeader("User-Agent")
tok := c.GetHeader("Authorization")
sid, err := c.Cookie("session")
if err != nil { // http.ErrNoCookie
	sid = ""
}
c.JSON(200, gin.H{
	"ua": ua, "sid": sid, "t": tok,
})
```

#### Form fields

- Reads `application/x-www-form-urlencoded` and `multipart/form-data` bodies.
- The three forms mirror the query ones: `PostForm`, `DefaultPostForm`, `GetPostForm`.

**Use when:** plain HTML forms and uploads that carry text fields.

**Watch out:** a JSON body is not read by `PostForm`; for JSON use `ShouldBindJSON`.

```go
name := c.PostForm("name")
role := c.DefaultPostForm("role", "user")
nick, ok := c.GetPostForm("nick")
c.JSON(200, gin.H{
	"name": name, "role": role,
	"nick": nick, "ok": ok,
})
```

#### Bind to a struct

- `ShouldBindQuery` reads the query into a struct through the `form` tag.
- Other sources: `ShouldBindJSON` (body), `ShouldBindUri` (`uri` tag), `ShouldBindHeader` (`header` tag).
- The `binding` tag runs validation.
- The `Should...` versions return the error and **do not** write a response; the `Bind...` versions reply 400 straight away.

**Use when:** input with many fields or rules. The full rules are in [Golang Gin Validation](#gin-validation--pengantar).

**Watch out:** a number field that is not sent is `0`, not "missing"; use a pointer (`*int`) when you must tell them apart.

```go
type ListQuery struct {
	Page int    `form:"page" binding:"omitempty,gte=1"`
	Q    string `form:"q"`
}

func list(c *gin.Context) {
	var q ListQuery
	err := c.ShouldBindQuery(&q)
	if err != nil {
		c.JSON(422, gin.H{
			"error": err.Error(),
		})
		return
	}
	c.JSON(200, q)
}
```

#### Raw body

- `GetRawData` reads the whole `c.Request.Body` into a `[]byte`.
- The result can be used to check a webhook signature or to parse yourself.

**Use when:** webhooks whose signature is computed from the original body.

**Watch out:** the body can be read **once**: after `GetRawData`, `ShouldBindJSON` gets EOF. Use `ShouldBindBodyWithJSON` when the body must be read twice.

```go
raw, err := c.GetRawData()
if err != nil {
	c.Status(400)
	return
}
c.String(200, "%d bytes", len(raw))
```

#### Client IP + trusted proxies ★

- `ClientIP()` uses `X-Forwarded-For` / `X-Real-Ip` **only if** the connection comes from a trusted proxy; otherwise it uses the real TCP address.
- `SetTrustedProxies(nil)` means no proxy is trusted.
- `SetTrustedProxies([]string{"10.0.0.0/8"})` trusts proxies in that range.

**Use when:** per-IP rate limits, audit logs, and geolocation that must be honest.

**Watch out:** Gin's default **trusts every proxy**: without this setting, any client can send `X-Forwarded-For: 1.2.3.4` and `ClientIP()` returns it (tried: yes).

```go
r := gin.New()
// no proxy in front:
_ = r.SetTrustedProxies(nil)
// behind a load balancer:
// ips := []string{"10.0.0.0/8"}
// r.SetTrustedProxies(ips)
r.GET("/ip", func(c *gin.Context) {
	c.String(200, c.ClientIP())
})
```

</div>

**Recommendation:** convert parameters with `strconv` and reply 400 when wrong, and bind multi-field input to a struct. Details in [Reading the Request](#gin--request) and [Golang Gin Validation](#gin-validation--pengantar).

## Response

**What it is for:** writing JSON, text, files, redirects, cookies, and streams to the client.

**Input:** `c` is the `*gin.Context` inside a handler.

<div class="versions">

#### JSON: gin.H or struct ★

- `c.JSON(status, obj)` turns `obj` into JSON, sets `Content-Type: application/json; charset=utf-8`, and writes the status.
- The `json:"-"` tag hides a field; `omitempty` drops an empty field.
- `gin.H` suits a throwaway shape, a struct suits a fixed response.

**Use when:** almost every API endpoint.

**Watch out:** the status and headers can be written once; calling `c.JSON` twice puts two JSON values back to back in the body, the status stays 200, and (in debug mode) a "Headers were already written" warning is logged (tried).

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	Pass  string `json:"-"`
}

func me(c *gin.Context) {
	u := User{ID: 1, Name: "Andi"}
	u.Pass = "x" // not in the JSON
	c.JSON(http.StatusOK, gin.H{"data": u})
}
```

#### PureJSON: no HTML escaping

- `c.JSON` turns `<`, `>`, and `&` into `\u003c`, `\u003e`, `\u0026`.
- `PureJSON` writes those characters as they are.

**Use when:** APIs that send HTML snippets or URLs containing `&`, and clients that compare raw text.

**Watch out:** both are valid JSON; the escaping only differs in appearance. Never put the result straight into `innerHTML` without sanitizing it.

```go
h := gin.H{"html": "<b>hi</b> & welcome"}
c.PureJSON(200, h)
// JSON: "\u003cb\u003ehi..."
// Pure: "<b>hi</b> & welcome"
```

#### Variants: Indented, Ascii, Secure

- `IndentedJSON` adds whitespace (4 spaces) so humans can read it.
- `AsciiJSON` turns every non-ASCII character into `\uXXXX`.
- `SecureJSON` adds the prefix `while(1);` to a JSON **array**.
- You call one of them instead of `c.JSON`, not after it.

**Use when:** `IndentedJSON` for debugging, `AsciiJSON` for old clients that accept only ASCII, `SecureJSON` for arrays in old browsers.

**Watch out:** `IndentedJSON` makes the body larger, so avoid it in production for big responses; `SecureJSON` leaves objects unchanged (arrays only).

```go
c.IndentedJSON(200, gin.H{"a": 1})
// {
//     "a": 1
// }
c.AsciiJSON(200, gin.H{"n": "café"})
// {"n":"caf\u00e9"}
c.SecureJSON(200, []string{"a"})
// while(1);["a"]
```

#### String, Data, Status

- `String(status, format, args...)` writes plain text (`text/plain`).
- `Data(status, contentType, []byte)` writes bytes with the type you choose.
- `Status(code)` sets only the status with no body.

**Use when:** simple text, CSV, images built in memory, and 204 after DELETE.

**Watch out:** `c.Status` only stores the code; if nothing writes a body afterwards, Gin writes the header when the handler ends. Do not call `c.Status(204)` and then write a body.

```go
c.String(200, "hello %s", "world")
csv := []byte("a,b\n1,2\n")
c.Data(200, "text/csv", csv)
c.Status(http.StatusNoContent) // no body
```

#### Headers and cookies

- `c.Header(k, v)` sets a response header.
- `SetSameSite` must be called **before** `SetCookie`.
- `SetCookie` arguments: name, value, max age (seconds), path, domain, `secure`, `httpOnly`.
- A negative `maxAge` deletes the cookie.

**Use when:** session cookies and cache headers.

**Watch out:** in the wrong order the cookie carries no `SameSite` attribute (tried). `secure=true` stops the browser from sending the cookie over plain HTTP, so local tests without HTTPS do not see it.

```go
c.Header("Cache-Control", "no-store")
c.SetSameSite(http.SameSiteLaxMode)
c.SetCookie(
	"session", "abc123", // name, value
	3600, "/", "", // seconds, path, domain
	true, true, // secure, httpOnly
)
```

#### Redirect

- `Redirect(code, url)` writes the status and the `Location` header.
- `302` (`StatusFound`) is temporary, `301` permanent, `303` turns POST into GET, `307`/`308` keep the method.

**Use when:** sending to a login page, a new URL, or after a form is saved.

**Watch out:** `301` is cached hard by browsers; do not use it if the target may change. If the target URL comes from a user, validate it first to avoid an open redirect.

```go
c.Redirect(http.StatusFound, "/login")
// 302, Location: /login
c.Redirect(
	http.StatusMovedPermanently, "/new")
// 301, Location: /new
```

#### Files and downloads

- `File(path)` sends a file with the `Content-Type` guessed from its extension.
- `FileAttachment(path, name)` adds `Content-Disposition: attachment` so the browser downloads it under that name.

**Use when:** PDF reports, CSV exports, and attachments.

**Watch out:** never put user input straight into `path`: `../` can read files outside the folder. Take the file name from the database, or clean it with `filepath.Base`.

```go
c.File("./reports/jan.pdf")
// shown in the browser
c.FileAttachment(
	"./reports/jan.pdf", "January.pdf")
// Content-Disposition: attachment;
//   filename="January.pdf"
```

#### SSE and streaming

- `Stream` calls the function again and again while it returns `true`, and flushes the buffer on each round.
- `c.SSEvent(name, data)` writes one Server-Sent Events entry (`event:` and `data:`) and sets `Content-Type: text/event-stream`.
- The `Done()` case ends the stream when the client closes the connection.

**Use when:** live notifications, job progress, and log streaming to the browser.

**Watch out:** the server needs a large enough `WriteTimeout` (or 0) for long connections, and keep the `Done()` case so goroutines do not leak. `c.Stream` needs a writer that supports `CloseNotify`: with `httptest.NewRecorder` it panics, so test SSE with `httptest.NewServer`.

```go
c.Stream(func(w io.Writer) bool {
	select {
	case m, ok := <-events:
		if !ok {
			return false
		}
		c.SSEvent("message", m)
		return true
	case <-c.Request.Context().Done():
		return false
	}
})
```

#### Uniform envelope ★

- Every success response is wrapped as `{"data": ...}`, every failure as `{"error": {"message": ...}}`.
- `Fail` uses `AbortWithStatusJSON`, so the middleware after it does not run.
- A client needs only one parser.

**Use when:** public APIs or large teams that want one response shape.

**Watch out:** after `Fail` the handler **keeps running to its end** unless you `return`. For a fuller error shape, see the central error card.

```go
func OK(c *gin.Context, code int, d any) {
	c.JSON(code, gin.H{"data": d})
}

func Fail(
	c *gin.Context, code int, msg string,
) {
	c.AbortWithStatusJSON(code, gin.H{
		"error": gin.H{"message": msg},
	})
}
```

</div>

**Recommendation:** `c.JSON` with a struct or `gin.H` inside one uniform envelope shape. Details in [Response](#gin--response).

## Middleware

**What it is for:** running the same code for many routes: authentication, logging, request IDs, CORS, and panic catching.

**Input:** `r` is a `*gin.Engine`; `Timer`, `Auth`, `Limit`, and `me` are your own middleware and handlers.

<div class="versions">

#### Writing middleware ★

- Middleware is a function that returns a `gin.HandlerFunc`; the outer part runs once at setup, the inner part on every request.
- Code **before** `c.Next()` runs before the handler, code **after** it runs once the handler is done.
- `c.Writer.Status()` only holds the final status after `Next()`.

**Use when:** timing, logging, request IDs, and anything that applies to many routes.

**Watch out:** `c.FullPath()` returns the pattern (`/users/:id`) and is empty for an unmatched route; use it for log labels instead of `URL.Path`.

```go
func Timer() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next() // run the rest
		log.Println(c.Request.Method,
			c.FullPath(), c.Writer.Status(),
			time.Since(start))
	}
}
```

#### Stopping the chain: Abort ★

- `AbortWithStatusJSON` writes the response and marks the chain as stopped: later handlers are not called.
- Other variants: `AbortWithStatus(code)` and `Abort()` (no response).
- `c.IsAborted()` tells whether the chain was stopped.

**Use when:** authentication, authorization, and other checks before the handler. Full JWT is in [JWT Middleware](#jwt--middleware).

**Watch out:** `Abort` does not stop the running function, only the chain after it. Without `return`, the code below still runs (tried: the line after Abort still ran).

```go
func Auth() gin.HandlerFunc {
	return func(c *gin.Context) {
		key := c.GetHeader("X-Key")
		if key != "secret" {
			c.AbortWithStatusJSON(401,
				gin.H{"error": "denied"})
			return
		}
		c.Next()
	}
}
```

#### Attaching: global, group, route

- `r.Use` attaches middleware to every route registered after it.
- Arguments after the path in `Group` or `GET` are middleware for that group or route.
- Run order: global, then group, then route, then handler; after the handler the order reverses for code after `Next()`.

**Use when:** separating a public area from one that needs login.

**Watch out:** a route registered **before** `r.Use` does not get that middleware.

```go
r.Use(Timer())                 // global
api := r.Group("/api", Auth()) // group
api.GET("/me", Limit(), me)    // route
// order: Timer -> Auth -> Limit -> me
```

#### Sharing data: Set and Get

- `Set(key, value)` stores a value for one request.
- `Get` returns `(any, found)`; `GetInt`, `GetString`, `GetBool`, and friends convert the type and return the zero value when missing.
- `MustGet` panics when the key is missing.

**Use when:** passing the user id from an auth middleware to a handler, or the request ID to a logger.

**Watch out:** values disappear when the request ends. Use a constant for the key (`const UserKey = "userID"`) so a typo is caught at compile time.

```go
// in a middleware
c.Set("userID", 42)
// in a handler
id := c.GetInt("userID")
// 0 if missing
v, ok := c.Get("userID")
// (any, bool)
m := c.MustGet("userID")
// panics if missing
c.JSON(200, gin.H{
	"id": id, "v": v, "ok": ok, "m": m,
})
```

#### Request ID

- Uses the client's ID when present, otherwise makes a random 16-character hex (`crypto/rand`).
- The ID is stored in the context for logs and sent back in a header.

**Use when:** matching a user complaint to a log line, and tracing a request across services.

**Watch out:** a client-sent ID is untrusted: limit its length (for example 64 characters) before it goes into logs.

```go
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" {
			b := make([]byte, 8)
			_, _ = rand.Read(b)
			id = hex.EncodeToString(b)
		}
		c.Set("request_id", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```

#### CORS with preflight

- Browsers send `OPTIONS` (preflight) before certain cross-origin requests.
- The `preflight` function answers with `204` and the permission headers, then stops the chain.
- Normal requests only get `Allow-Origin` and continue.

**Use when:** a frontend on another origin (`localhost:3000`) that calls the API.

**Watch out:** do not use `*` when you send cookies or `Authorization`; write a specific origin. Attach it as global middleware so a preflight to a route with no `OPTIONS` handler is answered too.

```go
func preflight(c *gin.Context) {
	h := c.Writer.Header()
	h.Set("Access-Control-Allow-Methods",
		"GET,POST,PUT,DELETE")
	h.Set("Access-Control-Allow-Headers",
		"Content-Type,Authorization")
	c.AbortWithStatus(204)
}

func CORS(origin string) gin.HandlerFunc {
	return func(c *gin.Context) {
		h := c.Writer.Header()
		h.Set("Access-Control-Allow-Origin",
			origin)
		if c.Request.Method == "OPTIONS" {
			preflight(c)
			return
		}
		c.Next()
	}
}
```

#### Recovery with a JSON response

- `CustomRecovery(handle)` catches the panic and calls `handle` with the panic value.
- The panic content goes to the log, not to the client.

**Use when:** JSON APIs that must not answer with plain text on a panic.

**Watch out:** `CustomRecovery` also prints the stack to `gin.DefaultErrorWriter`; use `CustomRecoveryWithWriter(io.Discard, ...)` if you log the stack yourself.

```go
r.Use(gin.CustomRecovery(
	func(c *gin.Context, v any) {
		log.Printf("panic: %v", v)
		c.AbortWithStatusJSON(500, gin.H{
			"error": "server error",
		})
	}))
```

</div>

**Recommendation:** one middleware per job, `return` after every `Abort...`, and constants for context keys. Details in [Middleware](#gin--middleware); authentication in [JWT Middleware](#jwt--middleware) and limiting in [Rate Limit](#rate-limit--middleware).

## Context, goroutines, and timeouts

**What it is for:** stopping work when the client leaves, giving each request a deadline, and using goroutines safely.

**Input:** `c` is a `*gin.Context`; `sendEmail(ctx, id)` is your own function that accepts a `context.Context`.

<div class="versions">

#### Request context ★

- `c.Request.Context()` is the standard `context.Context` of the request; it is cancelled when the client disconnects or the handler returns.
- Pass this context to the database, HTTP clients, and other work so everything stops when the client leaves.
- `*gin.Context` also satisfies `context.Context`, but `c.Request.Context()` is the one actually cancelled when the client leaves.

**Use when:** slow database queries, calls to other services, or waiting for a job result.

**Watch out:** cancelling a context does not stop code that does not look at it; functions must accept `ctx` and check it (or pass it to a library that does).

```go
select {
case <-time.After(2 * time.Second):
	c.JSON(200, gin.H{"ok": true})
case <-c.Request.Context().Done():
	// the client closed the connection
	return
}
```

#### Per-request timeout ★

- `WithTimeout` creates a child context that cancels itself after `d`.
- `defer cancel()` releases the timer when the request ends.
- `c.Request.WithContext(ctx)` replaces the request context; handlers and databases that use `c.Request.Context()` get the deadline too.

**Use when:** keeping slow requests from piling up and using all database connections.

**Watch out:** this middleware does **not** stop a handler that ignores the context, and it does not write a 504 itself. The handler must check `ctx.Err()` (or `errors.Is(err, context.DeadlineExceeded)`) and reply 504.

```go
func Timeout(
	d time.Duration,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(
			c.Request.Context(), d)
		defer cancel()
		req := c.Request.WithContext(ctx)
		c.Request = req
		c.Next()
	}
}
```

#### c.Copy() before a goroutine ★

- `c.Copy()` creates a copy of the `*gin.Context` that is safe to use after the handler returns.
- The copy is for **reading** only (path, headers, values already `Set`); do not write a response through `cp`.
- Without a copy, Gin reuses the `Context` object for other requests through a `sync.Pool`, so the goroutine reads another request's data.

**Use when:** logging or analytics running in a goroutine after the response is sent.

**Watch out:** besides `Copy`, a cleaner way is to read the values first (`id := c.Param("id")`) and pass those values to the goroutine.

```go
cp := c.Copy()
go func() {
	time.Sleep(time.Second)
	log.Println("done", cp.Request.URL.Path,
		cp.ClientIP())
}()
c.JSON(202, gin.H{"status": "queued"})
```

#### Background job after the response

- `context.WithoutCancel` (Go 1.21) makes a context that is **not** cancelled when the request ends but still carries its values.
- It is wrapped in `WithTimeout` so the job cannot run forever.
- `id` is read first, so the goroutine never touches the `*gin.Context`.

**Use when:** send an email, create a thumbnail, or call a webhook after replying 202.

**Watch out:** using `c.Request.Context()` directly in the goroutine cancels the job as soon as the response ends. Important jobs need a queue so they are not lost when the server restarts.

```go
id := c.Param("id")
base := c.Request.Context()
ctx := context.WithoutCancel(base)
go func() {
	ctx, cancel := context.WithTimeout(
		ctx, 30*time.Second)
	defer cancel()
	_ = sendEmail(ctx, id)
}()
c.Status(http.StatusAccepted)
```

</div>

**Recommendation:** pass `c.Request.Context()` to everything slow, and never use `*gin.Context` in a goroutine without `c.Copy()` (or read the values first). Details in [Context, Goroutines & Timeouts](#gin--context).

## Error handling

**What it is for:** replying to errors with one shape and status across the API, without leaking internal error content.

**Input:** `repo` is your own repository and `AppError` is your own error type (see the "AppError and errors.Is" card).

<div class="versions">

#### c.Error in a handler ★

- `c.Error(err)` appends the error to the request's `c.Errors` list and does **not** write a response.
- The handler just records it and returns; an error middleware decides the status and JSON shape.
- `c.Errors.Last()` returns the last error.

**Use when:** removing the repeated `if err != nil { c.JSON(500, ...) }` from every handler.

**Watch out:** without a middleware that reads `c.Errors`, the error is only recorded and the response stays empty (200 with no body). Make sure the error middleware is attached.

```go
id := c.Param("id")
u, err := repo.Find(id)
if err != nil {
	_ = c.Error(err) // only record it
	return           // then leave
}
c.JSON(200, u)
```

#### Central error handler ★

- Runs after the handler (`c.Next()`), then reads `c.Errors`.
- `c.Writer.Written()` prevents writing twice if the handler already replied.
- `errors.As` extracts an `*AppError` that carries the status; any other error becomes a 500 with a generic message, and the real content goes only to the log.

**Use when:** one place for the error shape, status codes, and logging across the API.

**Watch out:** attach it as the **first** (outermost) global middleware so it reads errors from every middleware inside. Never send a database `err.Error()` to the client.

```go
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		last := c.Errors.Last()
		if last == nil {
			return
		}
		if c.Writer.Written() {
			return
		}
		status, msg := 500, "server error"
		var ae *AppError
		if errors.As(last.Err, &ae) {
			status = ae.Status
			msg = ae.Message
		} else {
			log.Println(last.Err)
		}
		c.AbortWithStatusJSON(status, gin.H{
			"error": msg,
		})
	}
}
```

#### AppError and errors.Is

- `ErrNotFound` is a domain sentinel error; the data layer returns it (it may be wrapped with `fmt.Errorf("...: %w", err)`).
- `errors.Is` recognizes the sentinel even when wrapped.
- `errors.As` recognizes the `*AppError` type and reads its status.
- The order of `case` matters: the most specific first.

**Use when:** mapping domain errors to HTTP statuses without `if err == ...` everywhere.

**Watch out:** comparing with `==` fails as soon as an error is wrapped with `%w`; always use `errors.Is` / `errors.As`.

```go
var ErrNotFound = errors.New("not found")

type AppError struct {
	Status  int
	Message string
}

func (e *AppError) Error() string {
	return e.Message
}

func toStatus(err error) int {
	var ae *AppError
	switch {
	case errors.As(err, &ae):
		return ae.Status
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound
	}
	return http.StatusInternalServerError
}
```

</div>

**Recommendation:** handlers call `c.Error(err)` and `return`, and one middleware maps errors to JSON. Details in [Error Handling](#gin--error-handling); validation errors in [Golang Gin Validation](#gin-validation--error-handling).

## Uploads, files, and static

**What it is for:** receiving client files safely and serving static files.

**Input:** `c` is the `*gin.Context` and `r` is the `*gin.Engine`.

<div class="versions">

#### One file ★

- `FormFile("avatar")` takes the file from the form field `avatar` (`multipart/form-data`).
- `filepath.Base` strips the folder part of the client-sent name (`../../x.go` becomes `x.go`).
- `SaveUploadedFile` creates the destination folder if missing, then copies the content.

**Use when:** profile photos, documents, and attachments.

**Watch out:** `SaveUploadedFile` also changes the destination folder's permission to `0750` (default), even an existing folder. Client file names can collide; in production generate your own name (for example a UUID) and keep the original in the database.

```go
file, err := c.FormFile("avatar")
if err != nil {
	c.JSON(400, gin.H{"error": "no file"})
	return
}
name := filepath.Base(file.Filename)
dst := filepath.Join("uploads", name)
err = c.SaveUploadedFile(file, dst)
if err != nil {
	_ = c.Error(err)
	return
}
c.JSON(201, gin.H{
	"file": name, "size": file.Size,
})
```

#### Many files

- `MultipartForm()` reads the whole form.
- `form.File["files"]` is a `[]*multipart.FileHeader` for every file in the `files` field; `form.Value` holds the text fields.
- The client repeats the same field: `-F files=@a.txt -F files=@b.txt`.

**Use when:** photo galleries or more than one attachment.

**Watch out:** if `form.File["files"]` is empty, the loop does not run and there is no error; check `len(files) == 0` when at least one file is required. Do not ignore each `SaveUploadedFile` error in production.

```go
form, err := c.MultipartForm()
if err != nil {
	c.Status(400)
	return
}
files := form.File["files"]
for _, f := range files {
	name := filepath.Base(f.Filename)
	dst := filepath.Join("uploads", name)
	_ = c.SaveUploadedFile(f, dst)
}
c.JSON(200, gin.H{"count": len(files)})
```

#### Size limits ★

- `MaxMultipartMemory` (default 32 MiB) is only the memory limit for parsing the form; the rest goes to temporary files. It is **not** an upload size limit.
- `http.MaxBytesReader` limits total body bytes; going past it makes reading the body fail with `http: request body too large`.

**Use when:** rejecting huge uploads before they fill the disk.

**Watch out:** the `MaxBytesReader` error shows up when the form is read (`FormFile` returns it), so reply 413 there using `errors.As` with `*http.MaxBytesError`.

```go
func Limit(n int64) gin.HandlerFunc {
	return func(c *gin.Context) {
		w, b := c.Writer, c.Request.Body
		b = http.MaxBytesReader(w, b, n)
		c.Request.Body = b
		c.Next()
	}
}

// in main:
// r.MaxMultipartMemory = 8 << 20 // 8 MiB
// r.Use(Limit(10 << 20))         // 10 MiB
```

#### Checking the file type

- `file` is the `*multipart.FileHeader` from `c.FormFile`.
- `DetectContentType` inspects the **first 512 bytes** of the content, not the extension or the client `Content-Type`.
- `415 Unsupported Media Type` is the fitting status for a rejected type.

**Use when:** accepting only images or PDFs.

**Watch out:** it detects the type from the content but does not prove the file is safe; a file can be a valid image and carry other data. Store it outside any folder served as static.

```go
f, err := file.Open()
if err != nil {
	c.Status(500)
	return
}
defer f.Close()
buf := make([]byte, 512)
n, _ := f.Read(buf)
kind := http.DetectContentType(buf[:n])
ok := kind == "image/png" ||
	kind == "image/jpeg"
if !ok {
	c.JSON(415, gin.H{"error": "bad type"})
	return
}
```

#### Static: folders and files

- `Static(url, dir)` serves every file in the folder under the URL prefix.
- `StaticFile(url, file)` serves one file.
- Folders are served without a listing: `/assets/` gives 404, not a file list (and `/assets` without a slash is redirected 301).

**Use when:** CSS, JS, images, and public files for a simple frontend.

**Watch out:** `Static` serves **everything** in the folder, so never point it at a folder with secrets or at an unchecked upload folder.

```go
r.Static("/assets", "./public")
r.StaticFile("/favicon.ico",
	"./public/favicon.ico")
// GET /assets/app.css -> ./public/app.css
```

#### embed.FS: static inside the binary

- `//go:embed static` puts the `static` folder inside the binary at compile time.
- `fs.Sub` removes the `static/` prefix so `/assets/app.css` maps to `static/app.css`.
- `http.FS` turns an `fs.FS` into an `http.FileSystem` for `StaticFS`.

**Use when:** deploying a single binary without copying an asset folder.

**Watch out:** the `static` folder must exist and be non-empty at compile time, and changed files only show after a rebuild.

```go
//go:embed static
var staticFS embed.FS

func mount(r *gin.Engine) error {
	sub, err := fs.Sub(staticFS, "static")
	if err != nil {
		return err
	}
	r.StaticFS("/assets", http.FS(sub))
	return nil
}
```

</div>

**Recommendation:** take the name with `filepath.Base` (or generate your own), limit the size with `MaxBytesReader`, and check the type from the content. Details in [Uploads, Files & Static](#gin--file-static).

## Server and graceful shutdown

**What it is for:** running the server with time limits, stopping it cleanly, and preparing endpoints for the orchestrator.

**Input:** `r` is a `*gin.Engine` and `srv` is the `*http.Server` built in the first card.

<div class="versions">

#### http.Server with timeouts ★

- `Handler: r` makes the Gin engine the `net/http` handler.
- `ReadHeaderTimeout`: limit for reading headers (protects against clients that send headers very slowly).
- `ReadTimeout` and `WriteTimeout`: limits for reading the whole request and writing the response.
- `IdleTimeout`: how long an idle keep-alive connection is kept.

**Use when:** production servers. `r.Run(":8080")` is `http.ListenAndServe` with no timeouts at all.

**Watch out:** `WriteTimeout` cuts any response that takes longer, including SSE and big downloads. Set it higher or handle it per handler with `http.ResponseController`.

```go
srv := &http.Server{
	Addr:              ":8080",
	Handler:           r,
	ReadHeaderTimeout: 5 * time.Second,
	ReadTimeout:       10 * time.Second,
	WriteTimeout:      15 * time.Second,
	IdleTimeout:       60 * time.Second,
}
log.Fatal(srv.ListenAndServe())
```

#### Graceful shutdown ★

- `signal.NotifyContext` cancels `ctx` when `Ctrl+C` or `SIGTERM` arrives (Docker and Kubernetes use `SIGTERM`).
- `ListenAndServe` runs in a goroutine; `http.ErrServerClosed` is the normal result of `Shutdown`, not an error.
- `Shutdown` stops accepting new connections and waits for running requests, up to 10 seconds.

**Use when:** deploying without cutting running requests.

**Watch out:** `Shutdown` does not close hijacked connections (WebSocket) and does not wait for goroutines you started. Stop those through the same `ctx`.

```go
ctx, stop := signal.NotifyContext(
	context.Background(),
	os.Interrupt, syscall.SIGTERM)
defer stop()

go func() {
	err := srv.ListenAndServe()
	if !errors.Is(err,
		http.ErrServerClosed) {
		log.Fatal(err)
	}
}()

<-ctx.Done() // wait for Ctrl+C / SIGTERM
shut, cancel := context.WithTimeout(
	context.Background(), 10*time.Second)
defer cancel()
if err := srv.Shutdown(shut); err != nil {
	log.Println(err)
}
```

#### Health and readiness

- `/healthz` (liveness): only answers "the process is alive".
- `/readyz` (readiness): answers 200 only when ready for traffic, for example when the database is connected.
- `atomic.Bool` is safe to read and write from many goroutines.

**Use when:** Kubernetes, load balancers, and monitoring.

**Watch out:** do not call the database in `/healthz`; when the database is slow, the orchestrator kills a process that is actually healthy. Set `ready` to `false` when shutdown starts.

```go
var ready atomic.Bool

r.GET("/healthz", func(c *gin.Context) {
	c.JSON(200, gin.H{"status": "ok"})
})
r.GET("/readyz", func(c *gin.Context) {
	if !ready.Load() {
		c.JSON(503, gin.H{"status": "wait"})
		return
	}
	c.JSON(200, gin.H{"status": "ready"})
})
```

#### HTTPS and proxy platform

- `RunTLS(addr, certFile, keyFile)` serves HTTPS with PEM certificates.
- `srv.ListenAndServeTLS` does the same but through an `http.Server` (and its timeouts).
- `TrustedPlatform` tells `ClientIP()` to trust one platform-made header: `PlatformCloudflare` (`CF-Connecting-IP`), `PlatformGoogleAppEngine`, or `PlatformFlyIO`.

**Use when:** HTTPS directly on the server, or getting the real client IP behind a CDN.

**Watch out:** usually TLS is terminated at a load balancer or reverse proxy, and Gin runs plain HTTP behind it. `TrustedPlatform` is only safe if the server can truly be reached only through that platform.

```go
// behind Cloudflare:
r.TrustedPlatform = gin.PlatformCloudflare
// c.ClientIP() reads CF-Connecting-IP

// plain HTTPS:
log.Fatal(r.RunTLS(
	":8443", "cert.pem", "key.pem"))
// or through http.Server:
// srv.ListenAndServeTLS(cert, key)
```

</div>

**Recommendation:** an `http.Server` with timeouts, `signal.NotifyContext`, and `srv.Shutdown`. A full template is in [Full Template](#gin--template); details in [Server](#gin--server).

## Testing

**What it is for:** testing routes, handlers, and middleware without opening a port.

**Input:** `NewRouter()` returns a `*gin.Engine` with `HandleMethodNotAllowed = true`; `getUser` and `Auth` are your own handler and middleware.

<div class="versions">

#### httptest + ServeHTTP ★

- `httptest.NewRequest` creates a request without a network.
- `httptest.NewRecorder` collects the response (`Code`, `Body`, `Header()`).
- `r.ServeHTTP(w, req)` runs the request through the whole router and middleware without opening a port.

**Use when:** testing handlers and routes quickly and without a port.

**Watch out:** `NewRequest` panics on an invalid URL. For a body, add `req.Header.Set("Content-Type", "application/json")`, otherwise `ShouldBindJSON` fails.

```go
func TestPing(t *testing.T) {
	r := gin.New()
	r.GET("/ping", func(c *gin.Context) {
		c.JSON(200, gin.H{"msg": "pong"})
	})
	w := httptest.NewRecorder()
	req := httptest.NewRequest(
		"GET", "/ping", nil)
	r.ServeHTTP(w, req)

	if w.Code != 200 {
		t.Fatalf("status %d", w.Code)
	}
}
```

#### Table-driven test

- One table holds the name, the request, and the expected result.
- `t.Run` creates a sub-test per row, so a failure names the row.
- `NewRouter()` is the router-building function that `main` also uses.

**Use when:** many cases (success, 404, 400, 405) with the same code.

**Watch out:** a router reused across rows carries data (the store) from earlier rows; build a new router per row when tests change data.

```go
func TestStatus(t *testing.T) {
	r := NewRouter()
	tests := []struct {
		name, method, path string
		want               int
	}{
		{"ok", "GET", "/users/1", 200},
		{"404", "GET", "/users/99", 404},
		{"405", "PATCH", "/users/1", 405},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			w := httptest.NewRecorder()
			req := httptest.NewRequest(
				tc.method, tc.path, nil)
			r.ServeHTTP(w, req)
			if w.Code != tc.want {
				t.Errorf("got %d", w.Code)
			}
		})
	}
}
```

#### gin.CreateTestContext

- `CreateTestContext` creates a `*gin.Context` and an empty engine without a router.
- `c.Params` is filled by hand because no routing fills it.
- The handler is called directly as a plain function.

**Use when:** testing one handler without routing or middleware.

**Watch out:** middleware, `c.FullPath()`, and URI binding do not run here. For behaviour as the client sees it, use `ServeHTTP`.

```go
func TestGetUser(t *testing.T) {
	w := httptest.NewRecorder()
	c, _ := gin.CreateTestContext(w)
	c.Request = httptest.NewRequest(
		"GET", "/users/7", nil)
	c.Params = gin.Params{
		{Key: "id", Value: "7"},
	}

	getUser(c)

	if w.Code != 200 {
		t.Fatalf("status %d", w.Code)
	}
}
```

#### Testing a middleware alone

- A mini router holds only the middleware under test and one marker handler.
- The test makes sure a request without the key gets 401 and the handler (which writes "welcome") is **not** run. `Auth()` is the middleware from the "Stopping the chain: Abort" card.

**Use when:** testing auth, CORS, or rate limiting without building the whole app.

**Watch out:** test the success path too (correct header), so a middleware that always rejects does not pass.

```go
func TestAuth(t *testing.T) {
	r := gin.New()
	r.Use(Auth())
	r.GET("/", func(c *gin.Context) {
		c.String(200, "welcome")
	})

	w := httptest.NewRecorder()
	req := httptest.NewRequest(
		"GET", "/", nil)
	r.ServeHTTP(w, req)
	body := w.Body.String()
	if w.Code != 401 ||
		strings.Contains(body, "welcome") {
		t.Errorf("got %d", w.Code)
	}
}
```

#### Asserting a JSON response

- The struct holds only the fields being checked.
- `Unmarshal` from `w.Body.Bytes()` instead of comparing the whole JSON string.

**Use when:** tests that do not break on key order or extra fields.

**Watch out:** comparing a raw JSON string breaks when key order changes (Go maps are unordered; the encoder sorts keys, but structs follow field order).

```go
var got struct {
	Data struct {
		ID   int    `json:"id"`
		Name string `json:"name"`
	} `json:"data"`
}
raw := w.Body.Bytes()
err := json.Unmarshal(raw, &got)
if err != nil {
	t.Fatal(err)
}
if got.Data.Name != "Andi" {
	t.Errorf("name = %q", got.Data.Name)
}
```

</div>

**Recommendation:** build the router with `NewRouter(deps)` and test through `ServeHTTP` with a table of cases. Details in [Testing](#gin--testing).

## Project structure

**What it is for:** organizing handlers, dependencies, and the router so they are easy to test and replace.

**Input:** `Product` is your own struct and `NewMemStore()` is an in-memory store that satisfies `ProductStore`.

<div class="versions">

#### Handler struct + dependencies ★

- Dependencies (store, logger, config) are kept as struct fields, not global variables.
- The `ProductStore` interface is declared on the consumer side (the handler), small, and holds only the methods it uses.
- The `Get` method fits `func(*gin.Context)` so it can be attached to a route.

**Use when:** handlers that can be tested with a fake store and a swappable database.

**Watch out:** do not put `*gin.Context` inside a service or repository; those layers only need a `context.Context` and plain data.

```go
type ProductStore interface {
	Get(id int) (Product, error)
}

type ProductAPI struct {
	store ProductStore
}

func (h *ProductAPI) Get(c *gin.Context) {
	id, _ := strconv.Atoi(c.Param("id"))
	p, err := h.store.Get(id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

#### NewRouter(deps) ★

- One function creates the engine, attaches middleware, and registers routes.
- `Deps` gathers dependencies in one struct, so adding one does not change every caller.
- This function does **not** start a server.

**Use when:** `main` calls it with real dependencies, tests call it with fakes.

**Watch out:** do not call `r.Run` inside it: tests could not use it without opening a port.

```go
type Deps struct {
	Store ProductStore
}

func NewRouter(d Deps) *gin.Engine {
	r := gin.New()
	r.Use(gin.Recovery())
	h := &ProductAPI{store: d.Store}
	v1 := r.Group("/api/v1")
	v1.GET("/products/:id", h.Get)
	return r
}
```

#### Wiring in main

- `main` is the only place that knows the concrete implementation (`NewMemStore`).
- Dependencies are built from the outside in (store, then router, then server) and passed through constructors.

**Use when:** assembling the app readably without a dependency-injection framework.

**Watch out:** if `main` grows long, move it into a `run() error` function so `defer` runs before `os.Exit`.

```go
func main() {
	store := NewMemStore()
	router := NewRouter(Deps{Store: store})
	srv := &http.Server{
		Addr:              ":8080",
		Handler:           router,
		ReadHeaderTimeout: 5 * time.Second,
	}
	log.Fatal(srv.ListenAndServe())
}
```

</div>

**Recommendation:** a handler struct with dependencies through a constructor, `NewRouter(deps)`, and assembly in `main`. Details in [Project Structure](#gin--struktur-proyek); a full example in [Full Template](#gin--template).
