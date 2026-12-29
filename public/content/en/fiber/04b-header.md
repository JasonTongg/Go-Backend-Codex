Every HTTP request and response has three parts: the first line (method and path, or the status), the **headers**, and the **body**. This chapter explains what headers are for: why a client sends headers to an API, why the API sends headers back, and how to use them in Fiber. Every result in this chapter was measured with `app.Test`, Fiber v2.52.9.

## What a header is

**What it is for:** keeping the **data** apart from **information about that data**. The server and the client read the information first, then decide how to handle the data.

Think of sending a parcel:

| Part of the parcel | In HTTP | Example |
| --- | --- | --- |
| the goods inside the box | **body** | `{"name":"Teh","price":15000}` |
| the label on the outside | **headers** | who sent it, that it holds JSON, how long it may be kept |

A full request looks like this. Headers sit between the first line and the blank line; the body comes after the blank line:

```text
POST /products HTTP/1.1
Host: api.toko.test
Authorization: Bearer abc123
Content-Type: application/json

{"name":"Teh","price":15000}
```

The response has the same shape:

```text
HTTP/1.1 201 Created
Content-Type: application/json
Location: /products/12

{"id":12,"name":"Teh","price":15000}
```

Each header is `Name: value`, one per line.

## Why the client sends headers

**What it is for:** telling the server **who** is asking and **how** the request should be handled, without mixing that into the business data in the body.

| Header from the client | Meaning | What the server does |
| --- | --- | --- |
| `Authorization: Bearer eyJ...` | "this is my ID" | the JWT middleware checks the token and knows who the user is |
| `Content-Type: application/json` | "the body I am sending is JSON" | `c.BodyParser` picks how to read the body from this header |
| `Accept: application/json` | "I want the reply as JSON" | the server picks the reply format |
| `Accept-Language: id` | "I use Indonesian" | error messages can be sent in Indonesian |
| `X-Request-ID: req-7` | "this is my tracking number" | it goes into the logs, so one request is easy to find when something fails |
| `If-None-Match: "v5"` | "I already have version v5" | if the data has not changed, the server just replies `304` with no body |

### Why the token is not put in the body

- **`GET` and `DELETE` usually have no body.** The token still has to travel with those requests, so it belongs in a header.
- **One place for every endpoint.** The login middleware reads `Authorization` before the handler runs, without knowing the body shape of each endpoint.
- **The body stays business data only.** A `CreateProduct` struct does not need a `Token` field.
- **Every tool already agrees on it.** Browsers, Postman, `curl`, proxies, and HTTP libraries all understand the `Authorization` header.

How to create and check the token is in [JWT: Middleware](#jwt--middleware).

## Why the server sends headers back

**What it is for:** raw data is not enough for the client. It also needs to know the format, whether it may keep the reply, where new data lives, and when it may try again.

| Header from the server | Meaning | What the client does |
| --- | --- | --- |
| `Content-Type: application/json` | "this reply is JSON" | the app knows how to read it |
| `Cache-Control: max-age=60` | "you may keep this for 60 seconds" | the client does not ask again for 60 seconds |
| `ETag: "v5"` | "this is version v5" | next time the client sends `If-None-Match: "v5"` |
| `Set-Cookie: session=...` | "store this cookie" | the browser stores it and sends it back on later requests |
| `Location: /products/12` | "the new data lives here" | the client learns the id and address of what was just created (usually with status `201`) |
| `Retry-After: 30` | "try again in 30 seconds" | the client waits after a `429` |
| `X-RateLimit-Remaining: 0` | "your quota is used up" | the client slows down before it gets blocked |
| `Access-Control-Allow-Origin` | "this website may call my API" | the browser lets a frontend on another domain read the reply |

`Set-Cookie` is covered in [Response](#fiber--response), CORS in [Middleware](#fiber--middleware), and caching in [Caching: When & What to Cache](#caching--pengantar).

## Reading and writing headers in Fiber

**What it is for:** the methods used in every example below.

| Need | Code |
| --- | --- |
| read one header from the client | `c.Get("Authorization")` (`""` if missing) |
| read every header from the client | `c.GetReqHeaders()` (`map[string][]string`) |
| send a response header (overwrites) | `c.Set("Cache-Control", "no-store")` |
| add a value without overwriting | `c.Append("Link", "...")` |
| read a response header already set | `c.GetRespHeader("X-Tag")` |
| remove a response header | `c.Response().Header.Del("X-Foo")` |

An endpoint that reads several headers at once:

```go
app.Get("/me", func(c *fiber.Ctx) error {
	auth := c.Get("Authorization")
	if !strings.HasPrefix(auth, "Bearer ") {
		return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{"error": "token wajib"})
	}
	return c.JSON(fiber.Map{
		"token":    strings.TrimPrefix(auth, "Bearer "),
		"accept":   c.Get("Accept"),
		"language": c.Get("accept-language"),
		"reqID":    c.Get("X-Request-ID"),
	})
})
```

**Request headers** for `GET /me`:

| Header | Value |
| --- | --- |
| `Authorization` | `Bearer abc123` |
| `Accept` | `application/json` |
| `Accept-Language` | `id` |
| `X-Request-ID` | `req-7` |

**Result:**

| Request | Status | Body |
| --- | --- | --- |
| with all the headers above | `200` | `{"accept":"application/json","language":"id","reqID":"req-7","token":"abc123"}` |
| with no headers | `401` | `{"error":"token wajib"}` |

`c.Get("accept-language")` still finds `Accept-Language`, because header names are not case-sensitive. More on reading headers is in [Reading the Request](#fiber--request), under Headers.

## Example: Content-Type, Location, and 201

**What it is for:** a "create" endpoint. `Content-Type` decides how the body is read, and `Location` tells the client where the new data lives.

```go
app.Post("/products", func(c *fiber.Ctx) error {
	var in struct {
		Name  string `json:"name"`
		Price int    `json:"price"`
	}
	if err := c.BodyParser(&in); err != nil || in.Name == "" {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "body tidak valid"})
	}
	id := 12
	c.Set("Location", fmt.Sprintf("/products/%d", id))
	return c.Status(fiber.StatusCreated).JSON(fiber.Map{"id": id, "name": in.Name, "price": in.Price})
})
```

All three requests send **exactly the same** body, `{"name":"Teh","price":15000}`. Only the `Content-Type` header differs:

| Request `Content-Type` | Status | `Location` header | Body |
| --- | --- | --- | --- |
| `application/json` | `201` | `/products/12` | `{"id":12,"name":"Teh","price":15000}` |
| not sent | `400` | none | `{"error":"body tidak valid"}` |
| `text/plain` | `400` | none | `{"error":"body tidak valid"}` |

Without a `Content-Type` it knows, `c.BodyParser` cannot tell how to read the body and returns an `Unprocessable Entity` error. So the client **must** send `Content-Type: application/json` with a JSON body.

## Example: ETag, If-None-Match, and 304

**What it is for:** saving data and time. If the data has not changed, the server does not resend the body. This suits product details, profiles, or lists that rarely change.

```go
app.Get("/products/1", func(c *fiber.Ctx) error {
	etag := `"v5"`
	c.Set("ETag", etag)
	c.Set("Cache-Control", "max-age=60")
	if c.Get("If-None-Match") == etag {
		return c.SendStatus(fiber.StatusNotModified)
	}
	return c.JSON(fiber.Map{"id": 1, "name": "Kopi", "price": 20000})
})
```

**Result:**

| Request | Status | Response headers | Body |
| --- | --- | --- | --- |
| no `If-None-Match` (first time) | `200` | `ETag: "v5"`, `Cache-Control: max-age=60`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |
| `If-None-Match: "v5"` | `304` | `ETag: "v5"`, `Cache-Control: max-age=60` | empty |
| `If-None-Match: "v4"` (old version) | `200` | `ETag: "v5"`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |

The flow: the client keeps the body and the `ETag` from the first reply. The next request carries `If-None-Match`. If the server replies `304`, the client uses the body it already has. In a real project the `ETag` usually comes from an `updated_at` column or a hash of the data, not a fixed string. Fiber also has an `etag` middleware that computes it from the body automatically.

```anim
{
  "title": "ETag and If-None-Match: the first reply is 200, the next request only needs 304",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "server", "label": "server", "sub": "`/products/1`"}
  ],
  "edges": [
    {"from": "client", "to": "server", "label": "first GET"},
    {"from": "server", "to": "client", "label": "200 + ETag \"v5\" + body"},
    {"from": "client", "to": "client", "label": "keep body + ETag"},
    {"id": "again", "from": "client", "to": "server", "label": "`If-None-Match: \"v5\"`"},
    {"from": "server", "to": "server", "label": "`If-None-Match == etag`"},
    {"id": "nm", "from": "server", "to": "client", "label": "304, no body"},
    {"id": "use", "from": "client", "to": "client", "label": "use the kept body"}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>server"], "token": {"edge": "client>server", "label": "request"}, "text": "The first time, the client asks for `/products/1` without `If-None-Match`."},
    {"nodes": ["server"], "edges": ["server>client"], "token": {"edge": "server>client", "label": "200"}, "text": "The server replies `200` with `ETag: \"v5\"`, `Cache-Control: max-age=60`, and the product body."},
    {"nodes": ["client"], "edges": ["client>client"], "text": "The client keeps the body and the `ETag` from the first reply."},
    {"nodes": ["client"], "edges": ["again"], "token": {"edge": "again", "label": "request"}, "text": "The next request carries `If-None-Match: \"v5\"`, meaning \"I already have version v5\"."},
    {"nodes": ["server"], "edges": ["server>server"], "text": "The server compares `If-None-Match` with its `ETag`; they match, so the data has not changed."},
    {"nodes": ["server"], "edges": ["nm"], "token": {"edge": "nm", "label": "304"}, "text": "The server only replies `304` with no body."},
    {"nodes": ["client"], "edges": ["use"], "text": "The client uses the body it already has, so the body does not have to be sent again."}
  ]
}
```

## Example: rate limit, 429, and Retry-After

**What it is for:** telling the client **how much quota is left** and **when it may try again**, so a well-behaved client can wait on its own instead of guessing.

```go
const limit = 2
var mu sync.Mutex
used := map[string]int{}

app.Get("/search", func(c *fiber.Ctx) error {
	mu.Lock()
	used[c.IP()]++
	n := used[c.IP()]
	mu.Unlock()

	remaining := max(limit-n, 0)
	c.Set("X-RateLimit-Limit", fmt.Sprint(limit))
	c.Set("X-RateLimit-Remaining", fmt.Sprint(remaining))
	if n > limit {
		c.Set("Retry-After", "30")
		return c.Status(fiber.StatusTooManyRequests).JSON(fiber.Map{"error": "terlalu banyak request"})
	}
	return c.JSON(fiber.Map{"results": []string{"kopi"}})
})
```

**Result** of three requests in a row from the same IP:

| Request # | Status | `X-RateLimit-Limit` | `X-RateLimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- | --- |
| 1 | `200` | `2` | `1` | none |
| 2 | `200` | `2` | `0` | none |
| 3 | `429` | `2` | `0` | `30` |

The counter in this map only exists to show the headers. A proper rate limit (with Redis and a time window) is in [Rate Limiting: HTTP Middleware & 429 Responses](#rate-limit--middleware).

## Pitfalls

### Order of headers and body

**What it is for:** understanding why, in Fiber, a header set "too late" is still sent, and why setting headers first is still better.

```go
app.Get("/late", func(c *fiber.Ctx) error {
	err := c.JSON(fiber.Map{"ok": true})
	c.Set("X-Late", "1")
	return err
})
```

**Result:** status `200`, body `{"ok":true}`, and `X-Late: 1` **is still sent**.

Fiber builds the status, headers, and body in memory and only sends them after the handler `return`s. In `net/http` the result differs: a header set after the body is written is lost. Still make a habit of setting headers **before** writing the body. The code reads more clearly, and its meaning does not change if it is later moved to `net/http` or used with streaming. See also [Response](#fiber--response), under "Writing the response twice".

### Header names are not case-sensitive

`Authorization`, `authorization`, and `AUTHORIZATION` are the same header. `c.Get("accept-language")` in the `/me` example still finds `Accept-Language`. Go stores header names in a canonical form: the `X-RateLimit-Limit` we set is read back by `app.Test` as `X-Ratelimit-Limit`. The content is the same, so never compare header names as plain strings.

### c.Set overwrites, c.Append appends

```go
app.Get("/resp", func(c *fiber.Ctx) error {
	c.Set("X-Tag", "a")
	c.Set("X-Tag", "b")
	c.Append("Link", "</p/2>; rel=next")
	c.Append("Link", "</p/0>; rel=prev")
	return c.SendString("tag=" + c.GetRespHeader("X-Tag"))
})
```

**Result:** `X-Tag` only holds `b` (body `tag=b`), while `Link` is merged into one header with a comma: `</p/2>; rel=next, </p/0>; rel=prev`.

### c.Get values are only valid inside the handler

A value from `c.Get` points into the request buffer that Fiber reuses. If a header value must outlive the handler (in a goroutine, a cache, or a global map), copy it first with `utils.CopyString(c.Get("X-Request-ID"))`. The explanation and the experiment are in [Reading the Request](#fiber--request), under "The Fiber trap".

### Custom headers and the X- prefix

Headers that are not part of the HTTP standard are usually given an `X-` prefix, such as `X-Request-ID` and `X-RateLimit-Remaining`. This is a habit, not a rule. Since RFC 6648, new standards no longer use `X-`, but older popular names are still used everywhere. For your own headers:

- Use a clear, consistent name, for example `X-Request-ID` in every service.
- Do not reuse a standard header name for a different meaning.
- Do not put secrets in response headers. Headers can end up in proxy logs and are visible in browser DevTools.

## Summary

| Direction | Purpose | Example | In Fiber |
| --- | --- | --- | --- |
| client → server | identity | `Authorization` | `c.Get("Authorization")` |
| client → server | body format | `Content-Type` | used automatically by `c.BodyParser` |
| client → server | what the client wants | `Accept`, `Accept-Language`, `If-None-Match` | `c.Get(...)` |
| client → server | tracking | `X-Request-ID` | `c.Get("X-Request-ID")` |
| server → client | format and caching | `Content-Type`, `Cache-Control`, `ETag` | `c.Set(...)` |
| server → client | outcome and next step | `Location` (201), `Retry-After` (429) | `c.Set(...)` |
| server → client | browser permissions | `Set-Cookie`, `Access-Control-Allow-Origin` | `c.Cookie`, the `cors` middleware |

The body holds the **data**. Headers hold **information about that data and how to handle it**. Both directions need that information, so the client and the server both send headers.
