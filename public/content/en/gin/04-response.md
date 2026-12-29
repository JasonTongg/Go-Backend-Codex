The response is what we send back to the client: the status code, headers, and body. In Gin everything is written through `*gin.Context`. Every result in this chapter was measured with `httptest`, except the streaming section, which was measured with a real server and `curl`.

## c.JSON and its relatives

**What it is for:** an API almost always answers with JSON. Gin has several variants for different needs: JSON for machines, JSON that is easy for people to read while debugging, JSON without HTML escaping, and so on.

| Method | Difference | Content-Type |
| --- | --- | --- |
| `c.JSON` | plain JSON, the characters `<`, `>`, `&` are escaped | `application/json; charset=utf-8` |
| `c.IndentedJSON` | JSON indented with 4 spaces | `application/json; charset=utf-8` |
| `c.PureJSON` | no HTML escaping | `application/json; charset=utf-8` |
| `c.SecureJSON` | adds the prefix `while(1);` to a JSON **array** | `application/json; charset=utf-8` |
| `c.AsciiJSON` | every non-ASCII character becomes `\uXXXX` | `application/json` (no charset) |
| `c.JSONP` | wraps the JSON in a callback function if `?callback=` is present | `application/javascript; charset=utf-8` |

```go
r.GET("/json", func(c *gin.Context) {
	c.JSON(200, gin.H{"a": 1, "html": "<b>&</b>"})
})

r.GET("/pure", func(c *gin.Context) {
	c.PureJSON(200, gin.H{"html": "<b>&</b>"})
})
```

| Request | Body |
| --- | --- |
| `GET /json` | `{"a":1,"html":"<b>&</b>"}` |
| `GET /pure` | `{"html":"<b>&</b>"}` (ends with one newline) |

`c.JSON` escapes `<`, `>`, `&` into `<`, `>`, `&`. The content is the same after parsing, only the raw look differs. Use `PureJSON` when that raw look matters (for example a field that holds HTML or a URL containing `&`).

```go
r.GET("/indent", func(c *gin.Context) {
	c.IndentedJSON(200, gin.H{"a": 1, "b": []int{1, 2}})
})
```

```json
{
    "a": 1,
    "b": [
        1,
        2
    ]
}
```

`IndentedJSON` uses more bytes, so use it for debugging only, not in production.

```go
r.GET("/secure", func(c *gin.Context) {
	c.SecureJSON(200, []string{"a", "b"})
})

r.GET("/secure-map", func(c *gin.Context) {
	c.SecureJSON(200, gin.H{"a": 1})
})
```

| Request | Body |
| --- | --- |
| `GET /secure` | `while(1);["a","b"]` |
| `GET /secure-map` | `{"a":1}` (an object gets no prefix) |

`SecureJSON` is an old protection against data theft through `<script>` in old browsers. The prefix can be changed with `r.SecureJsonPrefix("...")`. For a modern API used through `fetch`, `c.JSON` is enough.

```go
r.GET("/ascii", func(c *gin.Context) {
	c.AsciiJSON(200, gin.H{"lang": "Go 语言", "e": "é"})
})

r.GET("/jsonp", func(c *gin.Context) {
	c.JSONP(200, gin.H{"a": 1})
})
```

| Request | Body |
| --- | --- |
| `GET /ascii` | `{"e":"é","lang":"Go 语言"}` |
| `GET /jsonp?callback=cb` | `cb({"a":1});` |
| `GET /jsonp` (no callback) | `{"a":1}` (plain JSON) |

`JSONP` is an old technique for cross-domain requests from before CORS existed. A new API should use CORS (see the [Middleware](#gin--middleware) chapter), not JSONP.

## gin.H or a struct

**What it is for:** choosing the shape of the data for a response. `gin.H` is quick for examples and small responses. A struct is safer for a response with a fixed shape.

`gin.H` is just `map[string]any`. A struct gives us control through the `json` tag:

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	Pass  string `json:"-"`
}

r.GET("/user", func(c *gin.Context) {
	c.JSON(200, User{ID: 1, Name: "Ann", Pass: "secret"})
})
```

Body:

```json
{"id":1,"name":"Ann"}
```

| Tag | Effect |
| --- | --- |
| `json:"name"` | the field name in the JSON |
| `json:"email,omitempty"` | the field is left out when its value is empty (an empty `Email` does not appear) |
| `json:"-"` | the field never goes into the JSON (`Pass` does not leak) |

Practical differences:

- The keys of `gin.H` are sorted alphabetically by `encoding/json`. In a struct, the order follows the field order.
- A struct is checked by the compiler (a typo in a field name is caught), `gin.H` is not.
- A struct with `json:"-"` guarantees that a secret field (a password hash) is not sent along.

One trap: empty slices. A `nil` slice becomes `null`, while an empty slice becomes `[]`:

```go
r.GET("/nil-slice", func(c *gin.Context) {
	var u []User
	c.JSON(200, gin.H{"items": u, "empty": []User{}})
})
```

```json
{"empty":[],"items":null}
```

A JavaScript client that expects an array may fail on `null`. Initialize with `[]User{}` or `make([]User, 0)` for lists that may be empty.

## Text, raw data, and status

**What it is for:** replying with something other than JSON: simple text, CSV, an image, or just a status code with no body (for example `204` after a delete).

```go
r.GET("/string", func(c *gin.Context) {
	c.String(200, "halo %s, umur %d", "Ann", 20)
})

r.GET("/data", func(c *gin.Context) {
	c.Data(200, "text/csv", []byte("id,name\n1,Ann\n"))
})

r.DELETE("/items/:id", func(c *gin.Context) {
	c.Status(http.StatusNoContent)
})
```

| Request | Status | Important header | Body |
| --- | --- | --- | --- |
| `GET /string` | 200 | `Content-Type: text/plain; charset=utf-8` | `halo Ann, umur 20` |
| `GET /data` | 200 | `Content-Type: text/csv`, `Content-Length: 14` | `id,name` + a `1,Ann` line |
| `DELETE /items/1` | 204 | (no `Content-Type`) | empty |

- `c.String` uses a format like `fmt.Sprintf`.
- `c.Data` accepts any content type and fills in `Content-Length` itself.
- `c.Status(code)` only sets the status, with no body.

Statuses that must not have a body (`204`, `304`, and `1xx`) have it dropped automatically. A call `c.JSON(204, gin.H{"a": 1})` sends status `204` with an empty body, although the `Content-Type` header is still written.

## Headers

**What it is for:** controlling the cache, marking the API version, sending a request ID, or security headers.

```go
r.GET("/hdr", func(c *gin.Context) {
	c.Header("X-Request-Id", "abc")
	c.Header("Cache-Control", "no-store")
	c.String(200, "ok")
})
```

The response carries `X-Request-Id: abc` and `Cache-Control: no-store`.

**Order matters:** headers must be set **before** the body is written (before `c.JSON`, `c.String`, and the like). After that, headers can no longer be changed. The "Headers already written" section below shows the consequence.

`c.Header(key, "")` removes a header that was already set. To add a value without overwriting, use `c.Writer.Header().Add(key, value)`.

## Cookies

**What it is for:** storing a session ID or a preference in the browser.

```go
r.GET("/ck", func(c *gin.Context) {
	c.SetSameSite(http.SameSiteLaxMode)
	c.SetCookie("session", "abc123", 3600, "/", "", true, true)
	c.String(200, "ok")
})
```

The `SetCookie` arguments in order: `name`, `value`, `maxAge` (seconds), `path`, `domain`, `secure`, `httpOnly`.

The header produced:

```text
Set-Cookie: session=abc123; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=Lax
```

**`SetSameSite` must be called before `SetCookie`.** If the order is reversed, the `SameSite` attribute is missing:

```text
Set-Cookie: session=abc123; Path=/; Max-Age=3600; HttpOnly; Secure
```

The reason: `SetSameSite` stores a value in the context, and `SetCookie` reads it at that moment. Setting it afterwards has no effect on a cookie that was already written.

A cookie is deleted with a negative `maxAge`:

```go
c.SetCookie("session", "", -1, "/", "", true, true)
```

```text
Set-Cookie: session=; Path=/; Max-Age=0; HttpOnly; Secure
```

For a session cookie, use `httpOnly=true` (JavaScript cannot read it) and `secure=true` (HTTPS only). Reading cookies is covered in the [Reading the Request](#gin--request) chapter.

## Redirect

**What it is for:** sending the client to another address, for example after a successful login, or when an old URL is replaced.

```go
r.GET("/old", func(c *gin.Context) {
	c.Redirect(http.StatusFound, "/new")
})

r.POST("/post-redirect", func(c *gin.Context) {
	c.Redirect(http.StatusSeeOther, "/new")
})
```

| Request | Status | `Location` header |
| --- | --- | --- |
| `GET /old` | 302 | `/new` |
| `POST /post-redirect` | 303 | `/new` |

Choose the code according to the intent:

| Code | Meaning | Client method when following |
| --- | --- | --- |
| `301` | moved permanently | `GET` (for `POST`, browsers usually change it to `GET`) |
| `302` | moved temporarily | usually `GET` |
| `303` | see another address | always `GET`. Good after a form `POST` |
| `307` | temporary, method kept | same as the original |
| `308` | permanent, method kept | same as the original |

`c.Redirect` **panics** if the code is not 3xx (and not 201): `c.Redirect(200, ...)` gives `Cannot redirect with status code 200`. Do not pass an address from user input straight to `Redirect`, because that opens an open-redirect hole. Check that the address is in an allowed list.

## Files and downloads

**What it is for:** sending a file that already exists on disk: a PDF report, an image, or an export file.

```go
r.GET("/file", func(c *gin.Context) {
	c.File("./note.txt")
})

r.GET("/dl", func(c *gin.Context) {
	c.FileAttachment("./note.txt", "catatan.txt")
})
```

| Request | Important headers |
| --- | --- |
| `GET /file` | `Content-Type: text/plain; charset=utf-8`, `Content-Length: 11`, `Accept-Ranges: bytes`, `Last-Modified` |
| `GET /dl` | the same, plus `Content-Disposition: attachment; filename="catatan.txt"` |

- `c.File(path)` displays the file (the browser opens it according to its type).
- `c.FileAttachment(path, downloadName)` forces the browser to download it with the name `downloadName`.
- The Content-Type is guessed from the extension, and `Range` requests are supported automatically.
- A file that does not exist gives a `404` with the body `404 page not found`.

**Beware of path traversal:** never give user input directly to `c.File`, for example `c.File(c.Query("name"))`. A user can ask for `../../etc/passwd`. A safe way to serve files is covered in the [Uploads, Files & Static](#gin--file-static) chapter.

## Streaming and Server-Sent Events

**What it is for:** sending data a little at a time: flowing logs, job progress, or one-way real-time notifications to the browser (Server-Sent Events, SSE).

Plain text streaming uses `Flush` so each piece is sent immediately:

```go
r.GET("/stream", func(c *gin.Context) {
	c.Header("Content-Type", "text/plain")
	for i := 1; i <= 3; i++ {
		fmt.Fprintf(c.Writer, "chunk %d\n", i)
		c.Writer.Flush()
		time.Sleep(100 * time.Millisecond)
	}
})
```

The `curl -i` result: status `200`, the header `Transfer-Encoding: chunked` (there is no `Content-Length` because the length is not known yet), and three lines `chunk 1`, `chunk 2`, `chunk 3` that arrive one after another.

For SSE, use `c.Stream` and `c.SSEvent`:

```go
r.GET("/sse", func(c *gin.Context) {
	n := 0
	c.Stream(func(w io.Writer) bool {
		n++
		c.SSEvent("tick", gin.H{"n": n})
		time.Sleep(100 * time.Millisecond)
		return n < 3
	})
})
```

The function in `c.Stream` is called repeatedly. Returning `true` means "call again", `false` means done. The `curl -i` result:

```text
HTTP/1.1 200 OK
Cache-Control: no-cache
Content-Type: text/event-stream;charset=utf-8
Transfer-Encoding: chunked

event:tick
data:{"n":1}

event:tick
data:{"n":2}

event:tick
data:{"n":3}
```

`c.SSEvent` sets the SSE headers (`Content-Type`, `Cache-Control`) itself. Each event is an `event:` and `data:` block ended by a blank line. The browser reads it with `new EventSource("/sse")`.

Two notes:

- A streaming handler runs for as long as the connection lives. If the client leaves, we must stop: watch `c.Request.Context().Done()` (covered in the [Context, Goroutines & Timeouts](#gin--context) chapter).
- `httptest.NewRecorder()` does not work for `c.Stream`: the handler panics with `*httptest.ResponseRecorder is not http.CloseNotifier`. Test a streaming endpoint with a real server (`httptest.NewServer`) or `curl`.

## A consistent response (envelope)

**What it is for:** every endpoint answers with the same shape, so a client (web, mobile) only needs to write one way of reading responses and errors.

A simple shape: success holds `data` (and `meta` for lists), failure holds `error` with a stable `code` for machines and a `message` for people.

```go
type Envelope struct {
	Data  any        `json:"data,omitempty"`
	Error *ErrorBody `json:"error,omitempty"`
	Meta  *Meta      `json:"meta,omitempty"`
}

type ErrorBody struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

type Meta struct {
	Page  int `json:"page"`
	Total int `json:"total"`
}

func OK(c *gin.Context, status int, data any) {
	c.JSON(status, Envelope{Data: data})
}

func OKList(c *gin.Context, data any, meta Meta) {
	c.JSON(http.StatusOK, Envelope{Data: data, Meta: &meta})
}

func Fail(c *gin.Context, status int, code, msg string) {
	c.AbortWithStatusJSON(status, Envelope{
		Error: &ErrorBody{Code: code, Message: msg},
	})
}
```

Used in handlers:

```go
r.GET("/products", func(c *gin.Context) {
	OKList(c, []Product{{1, "Kopi"}, {2, "Teh"}}, Meta{Page: 1, Total: 2})
})

r.GET("/products/:id", func(c *gin.Context) {
	if c.Param("id") != "1" {
		Fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	OK(c, http.StatusOK, Product{1, "Kopi"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /products` | 200 | `{"data":[{"id":1,"name":"Kopi"},{"id":2,"name":"Teh"}],"meta":{"page":1,"total":2}}` |
| `GET /products/1` | 200 | `{"data":{"id":1,"name":"Kopi"}}` |
| `GET /products/9` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

(`Product` is a struct with the fields `ID` and `Name` and the tags `json:"id"`, `json:"name"`.)

Design notes:

- `omitempty` keeps `error` out of a success response, and `data` out of a failure response.
- The HTTP status is still used properly (`404`, `400`, ...). Do not reply `200` with `"success": false`, because caches, monitoring, and HTTP clients all rely on the status code.
- `Fail` uses `AbortWithStatusJSON` so the middleware and handlers after it do not run. Still write `return` after calling it.
- The same `error` shape is used by the [Error Handling](#gin--error-handling) chapter to translate domain errors.

## Headers already written

**What it is for:** understanding why the status or a header "does not change" even though the code looks right. This is a common source of bugs when two pieces of code both reply.

As soon as the body starts being written, the status and headers have already been sent and cannot be taken back:

```go
r.GET("/late", func(c *gin.Context) {
	c.String(200, "first")
	c.Header("X-Late", "1")
	c.JSON(500, gin.H{"error": "too late"})
})
```

The result from a real server:

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Content-Length: 25

first{"error":"too late"}
```

```anim
{
  "title": "Headers already written: the status and headers leave with the first body",
  "layout": "sequence",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`/late`"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "client", "label": "200 + headers + first"},
    {"from": "h", "to": "h", "label": "`c.Header(\"X-Late\", \"1\")`"},
    {"id": "json", "from": "h", "to": "client", "label": "error JSON"}
  ],
  "steps": [
    {"nodes": ["h"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "first"}, "text": "`c.String(200, \"first\")` starts writing the body, so the `200` status and the headers go out right away with `first`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "`c.Header(\"X-Late\", \"1\")` is too late: the headers are already sent and cannot be taken back, so `X-Late` is not sent."},
    {"nodes": ["h"], "edges": ["json"], "token": {"edge": "json", "label": "JSON"}, "text": "`c.JSON(500, ...)` cannot change a status that is already sent; the error JSON is only added to the body."},
    {"nodes": ["client"], "text": "The client receives status `200` with the combined body `first{\"error\":\"too late\"}`."}
  ]
}
```

| Expected | What happened |
| --- | --- |
| status `500` | still `200`, because it was already sent |
| header `X-Late` | not sent |
| a body with only the error JSON | a **combined** body: `first` + the error JSON |

In debug mode, Gin prints a warning: `[GIN-debug] [WARNING] Headers were already written. Wanted to override status code 200 with 500`.

To check, there are three methods on `c.Writer`:

| Method | Meaning |
| --- | --- |
| `c.Writer.Written()` | `true` if the body has started being written |
| `c.Writer.Status()` | the status that will be or has been sent |
| `c.Writer.Size()` | the number of body bytes already written (`-1` if none yet) |

The practical rule: **one request, one reply**. After calling `c.JSON`, `c.String`, `c.Redirect`, or `Fail(...)`, `return` right away.
