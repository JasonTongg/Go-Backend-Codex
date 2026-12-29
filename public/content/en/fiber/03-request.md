All data from the client comes in through `*fiber.Ctx`. This chapter covers each data source: path, query string, headers, cookies, forms, the body, and the client IP, and then one trap specific to Fiber that you must understand: **values from the `Ctx` are only valid inside the handler**. Every result below was measured with `app.Test`, except the IP section and the `Ctx` value trap, which were measured with a real server and `curl`.

| Source | Example request | How to read it |
| --- | --- | --- |
| path | `/users/42` | `c.Params("id")`, `c.ParamsInt("id")` |
| query string | `/q?page=2` | `c.Query("page")`, `c.QueryInt("page")` |
| header | `Authorization: Bearer x` | `c.Get("Authorization")` |
| cookie | `Cookie: session=abc` | `c.Cookies("session")` |
| form | `name=Ann` (body) | `c.FormValue("name")` |
| body | `{"a":1}` | `c.BodyParser(&in)`, `c.Body()` |
| client address | TCP connection | `c.IP()` |

## Path: c.Params and c.Route

**What it is for:** getting an id or slug from the URL, and knowing the route pattern that is running (useful for logs and metrics, because `/users/:id` is much tidier than thousands of paths `/users/1`, `/users/2`, ...).

```go
app.Get("/users/:id", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"param": c.Params("id"),
		"route": c.Route().Path,
		"path":  c.Path(),
		"orig":  c.OriginalURL(),
	})
})
```

A `GET /users/42?x=1` request produces:

```json
{"orig":"/users/42?x=1","param":"42","path":"/users/42","route":"/users/:id"}
```

| Method | Result for `GET /users/42?x=1` |
| --- | --- |
| `c.Params("id")` | `42` (string) |
| `c.Route().Path` | `/users/:id` (the route pattern, not the real path) |
| `c.Path()` | `/users/42` (the real path, **without** the query string) |
| `c.OriginalURL()` | `/users/42?x=1` (including the query string) |

All parameters at once are in `c.AllParams()` (`map[string]string`).

## Converting a param to a number

**What it is for:** `c.Params` is always a string, while ids are usually numbers. Input from the client must not be trusted, so the conversion must be checked, and a wrong value answered with `400`.

`c.ParamsInt` converts to `int` and returns an `error` on failure:

```go
app.Get("/conv/:id", func(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return c.Status(400).JSON(fiber.Map{
			"error": "id must be a positive number",
		})
	}
	return c.JSON(fiber.Map{"id": id})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /conv/12` | 200 | `{"id":12}` |
| `GET /conv/-3` | 400 | `{"error":"id must be a positive number"}` |
| `GET /conv/0` | 400 | `{"error":"id must be a positive number"}` |
| `GET /conv/abc` | 400 | `{"error":"id must be a positive number"}` |

For `abc`, the real `err` reads `failed to convert: strconv.Atoi: parsing "abc": invalid syntax`. That is an internal Go message, so do not send it raw to the client.

Note three things:

- In Fiber we **`return`** the result of `c.Status(400).JSON(...)`. If you forget the `return`, the handler keeps running.
- `c.ParamsInt("id")` only converts to `int`. The business rule (must be positive) is still checked by us.
- If it is enough to reject non-numbers with `404`, the `:id<int>` constraint on the route is shorter (see the chapter [Routing](#fiber--routing)).

## Query string

**What it is for:** filters, search, pagination, and sorting, for example `/products?q=kopi&page=2&sort=price`.

| Method | What it does |
| --- | --- |
| `c.Query("k")` | the value of `k`, or `""` if absent |
| `c.Query("k", "d")` | the value of `k`, or `"d"` if it is **absent or empty** |
| `c.QueryInt("k", 1)` | the value of `k` as an `int`, or the default if it is **absent or cannot be converted** |
| `c.QueryBool("k")` | `true` if the value is `true`, otherwise `false` |
| `c.QueryFloat("k", 0.5)` | the value of `k` as a `float64` with a default |
| `c.Queries()` | all queries as a `map[string]string` |

```go
app.Get("/q", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"q":       c.Query("q"),
		"def":     c.Query("page", "1"),
		"pageInt": c.QueryInt("page", 1),
		"debug":   c.QueryBool("debug"),
		"p":       c.QueryFloat("p", 0.5),
		"tag":     c.Query("tag"),
		"queries": c.Queries(),
	})
})
```

Input and results:

| Request | `q` | `def` | `pageInt` | `debug` | `p` | `tag` |
| --- | --- | --- | --- | --- | --- | --- |
| `/q?q=go&tag=a&tag=b&debug=true&p=2.5` | `go` | `1` | `1` | `true` | `2.5` | `a` |
| `/q?page=abc&debug=maybe` | `""` | `abc` | `1` | `false` | `0.5` | `""` |
| `/q?page=` | `""` | `1` | `1` | `false` | `0.5` | `""` |
| `/q` | `""` | `1` | `1` | `false` | `0.5` | `""` |

The `queries` value for the first request: `{"debug":"true","p":"2.5","q":"go","tag":"b"}`.

Some things that often cause confusion:

- `c.Query("page", "1")` uses the default for an **empty** value too (`?page=` gives `1`). This differs from frameworks that only use the default when the key is absent.
- `c.QueryInt("page", 1)` quietly uses the default when the value is not a number (`?page=abc` gives `1`), with no error. If you want to reject bad input with `400`, use `strconv.Atoi(c.Query("page"))` or `QueryParser` further below.
- For a key that appears several times (`tag=a&tag=b`), `c.Query("tag")` takes the **first** value (`a`), while `c.Queries()` keeps the **last** value (`b`). To get all the values, use `QueryParser` into a `[]string` field.

Reading the query into a struct with the `query` tag:

```go
type Filter struct {
	Page int      `query:"page"`
	Q    string   `query:"q"`
	Tags []string `query:"tag"`
}

app.Get("/qp", func(c *fiber.Ctx) error {
	var f Filter
	if err := c.QueryParser(&f); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "invalid query"})
	}
	return c.JSON(f)
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /qp?page=2&q=go&tag=a&tag=b` | 200 | `{"Page":2,"Q":"go","Tags":["a","b"]}` |
| `GET /qp?tag=a,b` | 200 | `{"Page":0,"Q":"","Tags":["a,b"]}` |
| `GET /qp?page=abc` | 400 | `{"error":"invalid query"}` |
| `GET /qp` | 200 | `{"Page":0,"Q":"","Tags":null}` |

- Comma-separated values are **not** split by default (`a,b` stays one element). Turn on `EnableSplittingOnParsers: true` in `fiber.Config` if you want them split.
- Fields that were not sent keep their zero value (`0`, `""`, `nil`). A `nil` slice shows up as `null` in JSON.
- `QueryParser` rejects values that cannot be converted (`page=abc`). The real message: `failed to decode: schema: error converting value for "page"`.

## Headers

**What it is for:** reading a token (`Authorization`), the content type, a request ID from the load balancer, or the API version from the client.

```go
app.Get("/h", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"ua":      c.Get("User-Agent"),
		"auth":    c.Get("authorization"),
		"missing": c.Get("X-Nope"),
		"def":     c.Get("X-Nope", "fallback"),
		"ct":      c.Get("Content-Type"),
		"isJSON":  c.Is("json"),
	})
})
```

A request with the headers `User-Agent: curl/8`, `Authorization: Bearer abc`, `Content-Type: application/json; charset=utf-8`:

```json
{"auth":"Bearer abc","ct":"application/json; charset=utf-8","def":"fallback","isJSON":true,"missing":"","ua":"curl/8"}
```

- Header names are **case-insensitive**. `c.Get("authorization")` still finds `Authorization`.
- A missing header gives an empty string (or the default value in the second argument), with no error.
- `c.Get("Content-Type")` returns the **full** value, including `; charset=utf-8`. To check only the kind, use `c.Is("json")`, which ignores the `charset` parameter.
- `c.GetReqHeaders()` returns all headers as a `map[string][]string`.

## Cookies

**What it is for:** reading a session ID or a preference stored by the browser. (Writing cookies is covered in the chapter [Response](#fiber--response).)

```go
app.Get("/ck", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"v": c.Cookies("session"),
		"d": c.Cookies("x", "dflt"),
	})
})
```

| Request | Body |
| --- | --- |
| no cookie | `{"d":"dflt","v":""}` |
| `Cookie: session=abc123` | `{"d":"dflt","v":"abc123"}` |

`c.Cookies` only returns a string, with no error. A missing cookie and an empty cookie are **both `""`**. If the difference matters, give a default that can never be a real value, or inspect `c.Get("Cookie")`.

## Forms

**What it is for:** receiving data from an HTML form or from an `application/x-www-form-urlencoded` request (login forms, search, old webhooks).

```go
app.Post("/form", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"name": c.FormValue("name"),
		"role": c.FormValue("role", "user"),
		"q":    c.Query("q"),
	})
})
```

A `POST /form?q=x` request with `Content-Type: application/x-www-form-urlencoded` and the body `name=Ann&lang=go&lang=sql`:

```json
{"name":"Ann","q":"x","role":"user"}
```

`c.Query` reads only the **URL**. `c.FormValue` looks in the **query string first**, then the body: `POST /form?name=Query` with the body `name=Body` gives `"Query"` (tried on Fiber v2.52.9). If the value must come from the body only, use `BodyParser` with a `form` tag (next section). The second argument of `c.FormValue` is the default value.

Note: `c.FormValue` does **not** read a JSON body. A `POST` with `Content-Type: application/json` and the body `{"name":"x"}` gives `c.FormValue("name") == ""` (unless the URL has `?name=`, which is still read). For JSON use `BodyParser` (next section). File uploads (`multipart/form-data`) are in the chapter [Uploads, Files & Static](#fiber--file-static).

## Body: BodyParser into a struct

**What it is for:** receiving the main data of an API, which is the JSON the client sends when creating or changing data.

`c.BodyParser` picks how to read from the `Content-Type` header: JSON into the `json` tag, form and multipart into the `form` tag, XML into the `xml` tag.

```go
type CreateUser struct {
	Name string `json:"name" form:"name"`
	Age  int    `json:"age" form:"age"`
}

app.Post("/c", func(c *fiber.Ctx) error {
	var in CreateUser
	if err := c.BodyParser(&in); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "invalid body"})
	}
	return c.Status(201).JSON(in)
})
```

| Body | `Content-Type` | Status | Result |
| --- | --- | --- | --- |
| `{"name":"x","age":3}` | `application/json` | 201 | `{"name":"x","age":3}` |
| `name=Ann&age=5` | `application/x-www-form-urlencoded` | 201 | `{"name":"Ann","age":5}` |
| `{"name":` (broken JSON) | `application/json` | 400 | `{"error":"invalid body"}` |
| `{"name":"x","age":"old"}` | `application/json` | 400 | `{"error":"invalid body"}` |
| `{"name":"x"}` | (none) | 400 | `{"error":"invalid body"}` |
| `{"name":"x"}` | `text/plain` | 400 | `{"error":"invalid body"}` |
| `{}` | `application/json` | **201** | `{"name":"","age":0}` |
| `{"name":"x","extra":1}` | `application/json` | 201 | `{"name":"x","age":0}` |

Things to note:

- Without a known `Content-Type`, `BodyParser` returns `fiber.ErrUnprocessableEntity` (`Unprocessable Entity`). The client must send the `Content-Type` correctly.
- The real error messages vary: `unexpected end of JSON input`, `json: cannot unmarshal string into Go struct field CreateUser.age of type int`. Those are internal messages, so answer with your own message as in the example.
- `BodyParser` **does not check rules**. A `{}` body passes and produces an empty struct, and unknown fields are ignored. For "name is required", "age at least 0", and so on, run a validator after `BodyParser`: see [Validation: Introduction](#validation--pengantar), [Validation: Error Handling](#validation--error-handling), and [Validation: Integration](#validation--integrasi).

Path parameters can be read into a struct with `ParamsParser` (the `params` tag):

```go
app.Get("/n/:id", func(c *fiber.Ctx) error {
	var u struct {
		ID int `params:"id"`
	}
	if err := c.ParamsParser(&u); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "invalid id"})
	}
	return c.JSON(u)
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /n/7` | 200 | `{"ID":7}` |
| `GET /n/x` | 400 | `{"error":"invalid id"}` |

All three (`BodyParser`, `QueryParser`, `ParamsParser`) follow the same pattern: fill the struct, return an `error` if a type does not fit. When used together with a validator, the usual pattern is "parse, then validate".

## The raw body with c.Body

**What it is for:** verifying a webhook signature (an HMAC is computed from the original bytes), or processing a body that is not JSON/form.

```go
app.Post("/raw", func(c *fiber.Ctx) error {
	b1 := c.Body()
	b2 := c.Body()
	return c.JSON(fiber.Map{
		"body":  string(b1),
		"again": string(b2),
		"raw":   string(c.BodyRaw()),
	})
})
```

The body `{"a":1}` produces:

```json
{"again":"{\"a\":1}","body":"{\"a\":1}","raw":"{\"a\":1}"}
```

Unlike `net/http`, the request body in Fiber is **already fully read into memory**, so `c.Body()` can be called many times and always returns the same content. There is no "body already consumed" problem like with `r.Body`, and `BodyParser` after `c.Body()` still works.

| Method | Difference |
| --- | --- |
| `c.Body()` | the body content, automatically **decompressed** when a `Content-Encoding` header is present (for example `gzip`) |
| `c.BodyRaw()` | the body content **as is**, without decompression |

Because the whole body is in memory, **the body size is limited by `BodyLimit`** (default 4 MB). A larger body is rejected before the handler runs: `413 Request Entity Too Large` (see the chapter [Introduction](#fiber--pengantar)). Raise `BodyLimit` only for applications that really accept big bodies (for example uploads in the chapter [Uploads, Files & Static](#fiber--file-static)).

## Client address: c.IP and c.IPs

**What it is for:** rate limiting per IP, audit logs, and blocking certain addresses.

```go
app.Get("/ip", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"ip": c.IP(), "ips": c.IPs()})
})
```

- `c.IP()` is the address of the direct TCP connection, **unless** `ProxyHeader` is set.
- `c.IPs()` reads the `X-Forwarded-For` header and returns its list of addresses. `c.IPs()` **always trusts the header**, with no proxy check.

Using `curl` from `127.0.0.1` against servers with different configurations. The header sent is `X-Forwarded-For: 9.9.9.9, 1.2.3.4` (assume `9.9.9.9` was forged by the client and `1.2.3.4` was added by the proxy):

| `fiber.Config` configuration | `c.IP()` | `c.IPs()` |
| --- | --- | --- |
| default | `127.0.0.1` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader: "X-Forwarded-For"` | `9.9.9.9, 1.2.3.4` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader` + `EnableIPValidation: true` | `9.9.9.9` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader` + `EnableTrustedProxyCheck: true`, `TrustedProxies: ["10.0.0.0/8"]` | `127.0.0.1` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader` + `EnableTrustedProxyCheck: true`, `TrustedProxies: ["127.0.0.1"]` | `9.9.9.9, 1.2.3.4` | `["9.9.9.9","1.2.3.4"]` |

What the measurements tell us:

- **The default is safe for `c.IP()`**: without `ProxyHeader`, the `X-Forwarded-For` header is ignored and `c.IP()` is always the real connection address (`127.0.0.1`).
- **`c.IPs()` is not safe** for security decisions. Its content comes straight from a header that anyone can forge.
- With `ProxyHeader` set, `c.IP()` returns the **whole content of the header**, not a single address. A value such as `9.9.9.9, 1.2.3.4` cannot be used as a rate-limit key. And when the header is not sent, the result is `""` (empty).
- With `EnableIPValidation: true`, `c.IP()` takes the **first** valid address in the header. That is the leftmost one, which is the easiest for a client to forge. The address added by our own proxy is on the **right**.
- `EnableTrustedProxyCheck` + `TrustedProxies` decide **from which connection** the header may be trusted. A connection from `127.0.0.1` is not in `10.0.0.0/8`, so the header is ignored and `c.IP()` falls back to the connection address. If the connection comes from a listed proxy, the header is used.
- `EnableTrustedProxyCheck` defaults to `false`, meaning that as soon as `ProxyHeader` is set, **every connection is treated as a proxy**. Anyone can forge the IP through the header.

A practical rule: if the server is behind one proxy that we control, set `ProxyHeader`, turn on `EnableTrustedProxyCheck`, put our proxy's address in `TrustedProxies`, and make sure the proxy **overwrites** (not appends to) the header coming from the client. If the server faces the internet directly, do not set `ProxyHeader` at all. The full proxy configuration is in the chapter [Server, Graceful Shutdown & Config](#fiber--server).

## The Fiber trap: Ctx values are only valid inside the handler

**What it is for:** avoiding the most Fiber-specific bug, one that does not exist in `net/http`: data we saved from the request suddenly **changes by itself** or turns out wrong.

Fiber (through fasthttp) reuses memory for each request to be fast. Many values returned by `Ctx` are not copies but **pointers into the request buffer**: the results of `c.Params`, `c.Query`, `c.Get`, `c.FormValue`, `c.Cookies`, and `c.Body`. Once the handler finishes, that buffer is used by the next request. If we keep the value somewhere else (a global variable, a map, a cache, a channel, a goroutine), its content gets overwritten too.

A real experiment: a handler saves `name` from the query into a global slice, without copying.

```go
var (
	mu    sync.Mutex
	saved []string
)

func save(v string) {
	mu.Lock()
	saved = append(saved, v)
	mu.Unlock()
}

app.Get("/bad", func(c *fiber.Ctx) error {
	save(c.Query("name")) // no copy
	return c.SendStatus(204)
})
```

Three requests in a row on one connection, then read the content of `saved`:

```bash
curl -s "localhost:3000/bad?name=alice" \
         "localhost:3000/bad?name=bob" \
         "localhost:3000/bad?name=carol" -o /dev/null -o /dev/null -o /dev/null
```

| What we expect | What is stored |
| --- | --- |
| `["alice","bob","carol"]` | `["carol","car","carol"]` |

The content is **corrupted**: all three strings point to the same buffer, which was last filled with `carol`. There is no error and no panic; the result is silently wrong. The result is the same on every run.

```anim
{
  "title": "Why a value from c.Query changes by itself: three requests, one buffer",
  "layout": "sequence",
  "nodes": [
    {"id": "req", "label": "request", "sub": "3 in a row"},
    {"id": "buf", "label": "request buffer", "sub": "fasthttp"},
    {"id": "saved", "label": "`saved`", "sub": "global slice"}
  ],
  "edges": [
    {"from": "req", "to": "buf", "label": "`?name=alice`"},
    {"id": "s1", "from": "buf", "to": "saved", "label": "no copy"},
    {"id": "r2", "from": "req", "to": "buf", "label": "`?name=bob`"},
    {"id": "s2", "from": "buf", "to": "saved", "label": "no copy"},
    {"id": "r3", "from": "req", "to": "buf", "label": "`?name=carol`"},
    {"id": "s3", "from": "buf", "to": "saved", "label": "no copy"},
    {"from": "saved", "to": "saved", "label": "`[\"carol\",\"car\",\"carol\"]`"}
  ],
  "steps": [
    {"nodes": ["req", "buf"], "edges": ["req>buf"], "token": {"edge": "req>buf", "label": "alice"}, "text": "The first request `?name=alice` arrives; its contents sit in fasthttp's request buffer."},
    {"nodes": ["saved"], "edges": ["s1"], "token": {"edge": "s1", "label": "name"}, "text": "`save(c.Query(\"name\"))` saves a string that points into that buffer, not a copy."},
    {"nodes": ["buf"], "edges": ["r2", "s2"], "token": {"edge": "r2", "label": "bob"}, "text": "The handler finishes, the buffer is used by the next request `?name=bob`, and the second string points into the same buffer."},
    {"nodes": ["buf"], "edges": ["r3", "s3"], "token": {"edge": "r3", "label": "carol"}, "text": "The third request `?name=carol` fills the same buffer again."},
    {"nodes": ["saved"], "edges": ["saved>saved"], "text": "`saved` becomes `[\"carol\",\"car\",\"carol\"]`: all three point into the buffer last filled with `carol`, with no error and no panic."},
    {"nodes": ["saved"], "text": "With `utils.CopyString(c.Query(\"name\"))` or `Immutable: true`, the result is `[\"alice\",\"bob\",\"carol\"]`."}
  ]
}
```

The same was measured with other data sources. Each time, three requests `alice`, `bob`, `carol` were sent in a row and the value was saved without copying:

| Value that is saved | Result |
| --- | --- |
| `c.Query("name")` | `["carol","car","carol"]` (corrupted) |
| `c.Body()` (saved as `[]byte`) | `["carol","car","carol"]` (corrupted) |
| `c.FormValue("name")` | `["carol","car","carol"]` (corrupted) |
| `c.Get("X-User")` (header) | `["carol","car","carol"]` (corrupted) |
| `c.Cookies("s")` | `["alice","car","carol"]` (corrupted) |
| `c.Params("name")` | corrupted too, and the content can even be a fragment of another request (`["vedol","ved","vedol"]`) |
| struct field from `QueryParser` | `["carol","car","carol"]` (corrupted) |
| struct field from `BodyParser` with a **form** | `["carol","car","carol"]` (corrupted) |
| struct field from `BodyParser` with **JSON** | `["alice","bob","carol"]` (safe, JSON is decoded into new strings) |

There are two ways to fix it.

**Way 1: copy the value** before saving it. Use `utils.CopyString` (string) or `utils.CopyBytes` (`[]byte`) from the package `github.com/gofiber/fiber/v2/utils`:

```go
app.Get("/good", func(c *fiber.Ctx) error {
	save(utils.CopyString(c.Query("name")))
	return c.SendStatus(204)
})
```

The result for the same three requests: `["alice","bob","carol"]`. The standard Go ways also work: `strings.Clone(c.Query("name"))` or `string([]byte(c.Query("name")))` (both were measured to give `["alice","bob","carol"]`).

**Way 2: `Immutable: true`** in `fiber.Config`, so Fiber copies all values automatically:

```go
app := fiber.New(fiber.Config{Immutable: true})
```

With `Immutable: true`, the same `/bad` handler gives `["alice","bob","carol"]`. The price: extra memory allocation on **every** read, so part of Fiber's speed advantage is lost.

When a copy is needed:

| Situation | Copy needed? |
| --- | --- |
| used directly in the handler (read, converted with `strconv`, passed to a function that finishes before the handler does) | no |
| stored in a global variable, map, or cache | **yes** |
| passed to a goroutine that runs after the handler finishes | **yes** |
| sent through a channel to a worker | **yes** |
| struct field from `QueryParser` or a form `BodyParser`, then saved | **yes**. The strings in that struct still point into the request buffer |
| struct from a JSON `BodyParser`, then saved | no, JSON is decoded into new strings |
| `c.Locals(...)` | a value we put there ourselves is safe, but if it came from `c.Query` without a copy, it is still corrupted |

The easiest rule to remember: **anything that comes from `c` and lives longer than the handler must be copied.** The chapter [Context, Goroutines & Timeouts](#fiber--context) covers the goroutine version, including why `c` itself must not be used after the handler finishes.

## Summary

| To read | Use |
| --- | --- |
| id in the URL | `c.ParamsInt("id")` (check `err`) or `c.Params("id")` + `400` if wrong |
| filter/pagination | `c.Query`, `c.QueryInt`, or `QueryParser` into a struct |
| token/header | `c.Get("Authorization")` |
| cookie | `c.Cookies("name")` |
| form | `c.FormValue("name")` |
| JSON | `c.BodyParser(&in)`, answer `400` yourself, then validate |
| original body bytes | `c.Body()` (may be read many times) or `c.BodyRaw()` |
| client IP | `c.IP()`, with `ProxyHeader` and `EnableTrustedProxyCheck` set to match the proxy |
| keeping a value from `c` | `utils.CopyString` / `utils.CopyBytes`, or `Immutable: true` |
