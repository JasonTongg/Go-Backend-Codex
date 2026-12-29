Every HTTP request and response has three parts: the first line (method and path, or the status), the **headers**, and the **body**. This chapter explains what headers are for: why a client sends headers to an API, why the API sends headers back, and how to use them in Gin. Every result in this chapter was measured with a real `httptest` server and `http.Client`, Gin v1.12.0.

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
Content-Type: application/json; charset=utf-8
Location: /products/12

{"id":12,"name":"Teh","price":15000}
```

Each header is `Name: value`, one per line.

## Why the client sends headers

**What it is for:** telling the server **who** is asking and **how** the request should be handled, without mixing that into the business data in the body.

| Header from the client | Meaning | What the server does |
| --- | --- | --- |
| `Authorization: Bearer eyJ...` | "this is my ID" | the JWT middleware checks the token and knows who the user is |
| `Content-Type: application/json` | "the body I am sending is JSON" | `c.ShouldBind` picks how to read the body from this header |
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

`Set-Cookie` is covered in [Response](#gin--response), CORS in [Middleware](#gin--middleware), and caching in [Caching: When & What to Cache](#caching--pengantar).

## Reading and writing headers in Gin

**What it is for:** the methods used in every example below.

| Need | Code |
| --- | --- |
| read one header from the client | `c.GetHeader("Authorization")` (`""` if missing) |
| read a header with several values | `c.Request.Header.Values("X-Foo")` |
| send a response header (overwrites) | `c.Header("Cache-Control", "no-store")` |
| add a value without overwriting | `c.Writer.Header().Add("Link", "...")` |
| remove a response header | `c.Header("X-Foo", "")` |

An endpoint that reads several headers at once:

```go
r.GET("/me", func(c *gin.Context) {
	auth := c.GetHeader("Authorization")
	if !strings.HasPrefix(auth, "Bearer ") {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "token wajib"})
		return
	}
	c.JSON(http.StatusOK, gin.H{
		"token":    strings.TrimPrefix(auth, "Bearer "),
		"accept":   c.GetHeader("Accept"),
		"language": c.GetHeader("accept-language"),
		"reqID":    c.GetHeader("X-Request-ID"),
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

`c.GetHeader("accept-language")` still finds `Accept-Language`, because header names are not case-sensitive. More on reading headers is in [Reading the Request](#gin--request), under Headers.

## Example: Content-Type, Location, and 201

**What it is for:** a "create" endpoint. `Content-Type` decides how the body is read, and `Location` tells the client where the new data lives.

```go
r.POST("/products", func(c *gin.Context) {
	var in struct {
		Name  string `json:"name" binding:"required"`
		Price int    `json:"price" binding:"required"`
	}
	if err := c.ShouldBind(&in); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "body tidak valid"})
		return
	}
	id := 12
	c.Header("Location", fmt.Sprintf("/products/%d", id))
	c.JSON(http.StatusCreated, gin.H{"id": id, "name": in.Name, "price": in.Price})
})
```

All three requests send **exactly the same** body, `{"name":"Teh","price":15000}`. Only the `Content-Type` header differs:

| Request `Content-Type` | Status | `Location` header | Body |
| --- | --- | --- | --- |
| `application/json` | `201` | `/products/12` | `{"id":12,"name":"Teh","price":15000}` |
| not sent | `400` | none | `{"error":"body tidak valid"}` |
| `text/plain` | `400` | none | `{"error":"body tidak valid"}` |

Without `Content-Type: application/json`, `c.ShouldBind` reads the body as a form, so `name` and `price` stay empty and `required` fails. If an endpoint only accepts JSON, `c.ShouldBindJSON` always reads JSON whatever the header says. Still ask clients to send the right `Content-Type`, because proxies, loggers, and API docs read it too.

## Example: ETag, If-None-Match, and 304

**What it is for:** saving data and time. If the data has not changed, the server does not resend the body. This suits product details, profiles, or lists that rarely change.

```go
r.GET("/products/1", func(c *gin.Context) {
	etag := `"v5"`
	c.Header("ETag", etag)
	c.Header("Cache-Control", "max-age=60")
	if c.GetHeader("If-None-Match") == etag {
		c.Status(http.StatusNotModified)
		return
	}
	c.JSON(http.StatusOK, gin.H{"id": 1, "name": "Kopi", "price": 20000})
})
```

**Result:**

| Request | Status | Response headers | Body |
| --- | --- | --- | --- |
| no `If-None-Match` (first time) | `200` | `ETag: "v5"`, `Cache-Control: max-age=60`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |
| `If-None-Match: "v5"` | `304` | `ETag: "v5"`, `Cache-Control: max-age=60` | empty |
| `If-None-Match: "v4"` (old version) | `200` | `ETag: "v5"`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |

The flow: the client keeps the body and the `ETag` from the first reply. The next request carries `If-None-Match`. If the server replies `304`, the client uses the body it already has. In a real project the `ETag` usually comes from an `updated_at` column or a hash of the data, not a fixed string.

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

r.GET("/search", func(c *gin.Context) {
	mu.Lock()
	used[c.ClientIP()]++
	n := used[c.ClientIP()]
	mu.Unlock()

	remaining := max(limit-n, 0)
	c.Header("X-RateLimit-Limit", fmt.Sprint(limit))
	c.Header("X-RateLimit-Remaining", fmt.Sprint(remaining))
	if n > limit {
		c.Header("Retry-After", "30")
		c.JSON(http.StatusTooManyRequests, gin.H{"error": "terlalu banyak request"})
		return
	}
	c.JSON(http.StatusOK, gin.H{"results": []string{"kopi"}})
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

### A header set after c.JSON is not sent

**What it is for:** explaining why a header "goes missing" when the code looks right.

```go
r.GET("/late", func(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"ok": true})
	c.Header("X-Late", "1") // terlambat
})

r.GET("/early", func(c *gin.Context) {
	c.Header("X-Early", "1") // benar: sebelum body
	c.JSON(http.StatusOK, gin.H{"ok": true})
})
```

**Result:**

| Request | Status | The header that was set |
| --- | --- | --- |
| `GET /late` | `200` | `X-Late` is **missing** from the response |
| `GET /early` | `200` | `X-Early: 1` is sent |

The comments in the code mean "too late" and "right: before the body". As soon as `c.JSON` (or `c.String`, `c.Status` plus a body, and so on) writes the body, the status and every header have already gone to the client. So set headers **first**, then write the body.

When testing with `httptest.NewRecorder`, `w.Header().Get("X-Late")` still returns `1`, even though a real client never gets it. Check `w.Result().Header`, which gives `""`, matching reality. See also [Response](#gin--response), under "Headers already written".

### Header names are not case-sensitive

`Authorization`, `authorization`, and `AUTHORIZATION` are the same header. `c.GetHeader("accept-language")` in the `/me` example still finds `Accept-Language`. Go stores header names in a canonical form: the `X-RateLimit-Limit` we set is read back by `http.Client` as `X-Ratelimit-Limit`. The content is the same, so never compare header names as plain strings.

### c.Header overwrites, Add appends

```go
r.GET("/multi", func(c *gin.Context) {
	c.Header("X-Tag", "a")
	c.Header("X-Tag", "b")
	c.Writer.Header().Add("Link", "</p/2>; rel=next")
	c.Writer.Header().Add("Link", "</p/0>; rel=prev")
	c.String(200, "ok")
})
```

**Result:** `X-Tag` only holds `b`, while `Link` is sent twice: `</p/2>; rel=next` and `</p/0>; rel=prev`.

### Custom headers and the X- prefix

Headers that are not part of the HTTP standard are usually given an `X-` prefix, such as `X-Request-ID` and `X-RateLimit-Remaining`. This is a habit, not a rule. Since RFC 6648, new standards no longer use `X-`, but older popular names are still used everywhere. For your own headers:

- Use a clear, consistent name, for example `X-Request-ID` in every service.
- Do not reuse a standard header name for a different meaning.
- Do not put secrets in response headers. Headers can end up in proxy logs and are visible in browser DevTools.

## Summary

| Direction | Purpose | Example | In Gin |
| --- | --- | --- | --- |
| client → server | identity | `Authorization` | `c.GetHeader("Authorization")` |
| client → server | body format | `Content-Type` | used automatically by `c.ShouldBind` |
| client → server | what the client wants | `Accept`, `Accept-Language`, `If-None-Match` | `c.GetHeader(...)` |
| client → server | tracking | `X-Request-ID` | `c.GetHeader("X-Request-ID")` |
| server → client | format and caching | `Content-Type`, `Cache-Control`, `ETag` | `c.Header(...)` before the body |
| server → client | outcome and next step | `Location` (201), `Retry-After` (429) | `c.Header(...)` before the body |
| server → client | browser permissions | `Set-Cookie`, `Access-Control-Allow-Origin` | `c.SetCookie`, CORS middleware |

The body holds the **data**. Headers hold **information about that data and how to handle it**. Both directions need that information, so the client and the server both send headers.
