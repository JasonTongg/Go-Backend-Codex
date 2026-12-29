The response is what we send back to the client: status code, headers, and body. In Fiber it is all written through `*fiber.Ctx`, and the handler returns the `error` produced by that write. Every result in this chapter was measured with `app.Test`, except the streaming section, which was measured with a real server and `curl`.

## c.JSON and its relatives

**What it is for:** an API almost always answers with JSON. Fiber has a few helpers for other formats that are sometimes needed: JSONP for old clients, XML for old integrations.

| Method | Content-Type | Notes |
| --- | --- | --- |
| `c.JSON(v)` | `application/json` | plain JSON. No `charset` |
| `c.JSON(v, "application/vnd.api+json")` | as given in the second argument | replaces the Content-Type |
| `c.JSONP(v, "cb")` | `text/javascript; charset=utf-8` | wraps the JSON in a callback function. Adds `X-Content-Type-Options: nosniff` |
| `c.XML(v)` | `application/xml` | encodes to XML |

```go
app.Get("/json", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"a": 1, "html": "<b>&</b>"})
})

app.Get("/jsonp", func(c *fiber.Ctx) error {
	return c.JSONP(fiber.Map{"a": 1}, "cb")
})

app.Get("/ctype", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"a": 1}, "application/vnd.api+json")
})
```

| Request | Content-Type | Body |
| --- | --- | --- |
| `GET /json` | `application/json` | `{"a":1,"html":"<b>&</b>"}` |
| `GET /jsonp` | `text/javascript; charset=utf-8` | `cb({"a":1});` |
| `GET /ctype` | `application/vnd.api+json` | `{"a":1}` |

`c.JSON` escapes `<`, `>`, `&` as `<`, `>`, `&`, because it uses the built-in `encoding/json`. The content is the same once parsed. If the raw appearance matters, swap the encoder (the section "Configuring the JSON encoder" below).

`c.JSONP(v)` without a callback name uses `callback` (`callback({"a":1});`). JSONP is an old technique for cross-domain calls from before CORS existed. A new API should use CORS (see the chapter [Middleware](#fiber--middleware)).

Writing a response can fail, which is why every send method returns an `error`. `c.JSON` returns an `error` when the data cannot be encoded, for example because it contains a `chan`. Example: `c.JSON(fiber.Map{"c": make(chan int)})` returns the error `json: unsupported type: chan int`, and since we `return` that error, the default `ErrorHandler` answers `500` with the body `json: unsupported type: chan int`. In production such a message must be hidden by our own `ErrorHandler` (chapter [Error Handling](#fiber--error-handling)).

## fiber.Map or a struct

**What it is for:** choosing the shape of the data for the response. `fiber.Map` is quick for examples and small responses. A struct is safer for responses with a fixed shape.

`fiber.Map` is just a `map[string]interface{}`. A struct gives us control through the `json` tag:

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	Pass  string `json:"-"`
}

app.Get("/user", func(c *fiber.Ctx) error {
	return c.JSON(User{ID: 1, Name: "Ann", Pass: "secret"})
})
```

Body:

```json
{"id":1,"name":"Ann"}
```

| Tag | Effect |
| --- | --- |
| `json:"name"` | the field name in the JSON |
| `json:"email,omitempty"` | the field is dropped when its value is empty (an empty `Email` does not appear) |
| `json:"-"` | the field never goes into the JSON (`Pass` does not leak) |

Practical differences:

- The key order in a `fiber.Map` is sorted alphabetically by `encoding/json`. In a struct, the order follows the field order.
- A struct is checked by the compiler (a typo in a field name is caught), a `fiber.Map` is not.
- A struct with `json:"-"` guarantees a secret field (a password hash) is not sent along.

One trap: empty slices. A `nil` slice becomes `null`, while an empty slice becomes `[]`:

```go
app.Get("/nil-slice", func(c *fiber.Ctx) error {
	var u []User
	return c.JSON(fiber.Map{"items": u, "empty": []User{}})
})
```

```json
{"empty":[],"items":null}
```

A JavaScript client that expects an array may fail on `null`. Initialise with `[]User{}` or `make([]User, 0)` for lists that may be empty.

## Text, raw data, and status

**What it is for:** replying with something other than JSON: plain text, CSV, HTML, or just a status code without a body (for example `204` after a delete).

```go
app.Get("/string", func(c *fiber.Ctx) error {
	return c.SendString("halo")
})

app.Get("/csv", func(c *fiber.Ctx) error {
	c.Type("csv")
	return c.Send([]byte("id,name\n1,Ann\n"))
})

app.Get("/accepted", func(c *fiber.Ctx) error {
	return c.SendStatus(fiber.StatusAccepted)
})

app.Delete("/items/:id", func(c *fiber.Ctx) error {
	return c.SendStatus(fiber.StatusNoContent)
})
```

| Request | Status | `Content-Type` | Body |
| --- | --- | --- | --- |
| `GET /string` | 200 | `text/plain; charset=utf-8` | `halo` |
| `GET /csv` | 200 | `text/csv; charset=utf-8` | `id,name` and `1,Ann` |
| `GET /accepted` | 202 | `text/plain; charset=utf-8` | `Accepted` |
| `DELETE /items/1` | 204 | (none) | empty |

- `c.SendString(s)` sends text. For `Sprintf`-style formatting, call `fmt.Sprintf` yourself, or `fmt.Fprintf(c, ...)` because `*fiber.Ctx` is an `io.Writer`.
- `c.Send([]byte)` sends raw bytes. Without `c.Type(...)`, the Content-Type is `text/plain; charset=utf-8`. `c.Type("csv")` sets `text/csv; charset=utf-8`, and `c.Type("html")` sets `text/html`.
- `c.SendStatus(code)` sets the status **and fills the body with the status text** (`Accepted`, `Not Found`), except for statuses that must not have a body (`204`, `304`). A `c.SendStatus(404)` gives the body `Not Found`.
- `c.Status(code)` only sets the status, **with no body**. A handler `c.Status(404); return nil` gives status `404` with an empty body.

Statuses that must not have a body (`204`, `304`, `1xx`) are sent without one automatically. A `c.Status(204).JSON(fiber.Map{"a": 1})` sends status `204` with an empty body, but the header `Content-Type: application/json` is still written.

Fiber writes a response with **chaining**: `c.Status(201).JSON(...)` sets the status and then sends JSON in one line. The result of `c.Status(fiber.StatusCreated).JSON(fiber.Map{"ok": true})`: status `201`, body `{"ok":true}`.

## Headers

**What it is for:** setting the cache, marking the API version, sending a request ID, or security headers.

```go
app.Get("/hdr", func(c *fiber.Ctx) error {
	c.Set("X-Request-Id", "abc")
	c.Set("Cache-Control", "no-store")
	c.Append("Link", "<a>; rel=next")
	c.Append("Link", "<b>; rel=prev")
	return c.SendString("ok")
})
```

Response headers (other than `Date` and `Content-Length`):

```text
Cache-Control: no-store
Content-Type: text/plain; charset=utf-8
Link: <a>; rel=next, <b>; rel=prev
X-Request-Id: abc
```

| Method | Effect |
| --- | --- |
| `c.Set(key, value)` | sets a header, **overwriting** the previous value |
| `c.Append(key, value)` | **adds** a value to an existing header, separated by a comma (`Link` above) |
| `c.Response().Header.Del(key)` | removes a header |

Unlike `net/http`, **order is not critical**. A header may be set before or after writing the body, because the response is only sent after the handler finishes (see the section "Writing the response twice" below).

## Cookies

**What it is for:** storing a session ID or a preference in the browser.

```go
app.Get("/ck", func(c *fiber.Ctx) error {
	c.Cookie(&fiber.Cookie{
		Name:     "session",
		Value:    "abc123",
		Path:     "/",
		MaxAge:   3600,
		HTTPOnly: true,
		Secure:   true,
		SameSite: "Lax",
	})
	return c.SendString("ok")
})
```

The header produced:

```text
Set-Cookie: session=abc123; max-age=3600; path=/; HttpOnly; secure; SameSite=Lax
```

Some measured defaults:

| Cookie | `Set-Cookie` header |
| --- | --- |
| `fiber.Cookie{Name: "pref", Value: "dark"}` | `pref=dark; path=/; SameSite=Lax` |
| `fiber.Cookie{Name: "x", Value: "1", Secure: true, SameSite: "None"}` | `x=1; path=/; secure; SameSite=None` |

So even without filling anything in, Fiber adds `path=/` and `SameSite=Lax`. `HTTPOnly` and `Secure` are **not** on unless set. For a session cookie, set `HTTPOnly: true` (JavaScript cannot read it) and `Secure: true` (HTTPS only). `SameSite: "None"` only makes sense together with `Secure: true`.

**Deleting a cookie** has a trap:

```go
c.ClearCookie("session")
```

```text
Set-Cookie: session=; expires=Tue, 10 Nov 2009 23:00:00 GMT
```

`ClearCookie` deletes **without a `path`**. The browser only deletes a cookie with the same path, so a cookie we set with `Path: "/"` may **not be deleted**. A more reliable way: send the cookie again with the same `Path` and an `Expires` in the past.

```go
c.Cookie(&fiber.Cookie{
	Name:     "session",
	Value:    "",
	Path:     "/",
	Expires:  time.Now().Add(-time.Hour),
	HTTPOnly: true,
})
```

```text
Set-Cookie: session=; expires=Fri, 18 Dec 2026 01:59:14 GMT; path=/; HttpOnly; SameSite=Lax
```

Note: `MaxAge: -1` does **not** produce a `max-age` attribute in Fiber (measured: `session=; path=/; SameSite=Lax`, with no deletion). Use `Expires` as above. Reading cookies is covered in the chapter [Reading the Request](#fiber--request).

## Redirects

**What it is for:** sending the client to another address, for example after a successful login, or when an old URL is replaced.

```go
app.Get("/old", func(c *fiber.Ctx) error {
	return c.Redirect("/new")
})

app.Get("/old301", func(c *fiber.Ctx) error {
	return c.Redirect("/new", fiber.StatusMovedPermanently)
})

app.Post("/post-redirect", func(c *fiber.Ctx) error {
	return c.Redirect("/new", fiber.StatusSeeOther)
})
```

| Request | Status | `Location` header |
| --- | --- | --- |
| `GET /old` | 302 | `/new` |
| `GET /old301` | 301 | `/new` |
| `POST /post-redirect` | 303 | `/new` |

Without a code, `c.Redirect` uses `302`. Choose the code that matches the intent:

| Code | Meaning | Client method when following |
| --- | --- | --- |
| `301` | moved permanently | `GET` (for `POST`, browsers usually change it to `GET`) |
| `302` | moved temporarily | usually `GET` |
| `303` | see another address | always `GET`. Fits after a form `POST` |
| `307` | temporary, method kept | same as the original |
| `308` | permanent, method kept | same as the original |

Unlike some other frameworks, **Fiber does not check the code**. `c.Redirect("/new", 200)` neither panics nor returns an error: the result is status `200` with a `Location: /new` header and an empty body, which means nothing to a client. Be careful with codes that come from variables. Also do not pass an address from user input straight into `Redirect`, because that opens an open-redirect hole. Check that the address is in an allowed list.

## Files and downloads

**What it is for:** sending a file that already exists on disk: a PDF report, an image, or an export file.

```go
app.Get("/file", func(c *fiber.Ctx) error {
	return c.SendFile("./note.txt")
})

app.Get("/dl", func(c *fiber.Ctx) error {
	return c.Download("./note.txt", "catatan.txt")
})

app.Get("/att", func(c *fiber.Ctx) error {
	c.Attachment("laporan.pdf")
	return c.SendString("PDFDATA")
})
```

| Request | Important headers |
| --- | --- |
| `GET /file` | `Content-Type: text/plain; charset=utf-8`, `Accept-Ranges: bytes`, `Last-Modified` |
| `GET /dl` | the same, plus `Content-Disposition: attachment; filename="catatan.txt"` |
| `GET /att` | `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="laporan.pdf"` |

- `c.SendFile(path)` displays the file (the browser opens it according to its type).
- `c.Download(path, downloadName)` forces the browser to download it under the name `downloadName`.
- `c.Attachment(name)` only sets the `Content-Disposition` header and a `Content-Type` taken from that name's extension; we send the content ourselves.
- The Content-Type is guessed from the extension, and `Range` requests are supported.
- A relative path is resolved from the **working directory of the process** (where `go run` or the binary was started), not from the location of the `.go` file.
- A missing file returns an error. With the default `ErrorHandler`, the answer is `404` with the body `sendfile: file ./nope.txt not found`. Note: **the file path leaks to the client**. If the path comes from user input or is internal, catch the error and reply with your own message.

**Beware of path traversal:** never give user input straight to `c.SendFile`, for example `c.SendFile(c.Query("name"))`. The user could ask for `../../etc/passwd`. The safe way to serve files is covered in the chapter [Uploads, Files & Static](#fiber--file-static).

## Streaming and Server-Sent Events

**What it is for:** sending data bit by bit: a flowing log, job progress, or one-way real-time notifications to the browser (Server-Sent Events, SSE).

In Fiber, streaming is done with fasthttp's `SetBodyStreamWriter`, through `c.Context()`. The function we give receives a `*bufio.Writer`, and `Flush` sends the chunk right then:

The code below needs the packages `bufio`, `fmt`, `time`, and `github.com/valyala/fasthttp` (already installed as a Fiber dependency; run `go mod tidy` to record it in `go.mod`).

```go
app.Get("/stream", func(c *fiber.Ctx) error {
	c.Set("Content-Type", "text/plain")
	c.Context().SetBodyStreamWriter(fasthttp.StreamWriter(func(w *bufio.Writer) {
		for i := 1; i <= 3; i++ {
			fmt.Fprintf(w, "chunk %d\n", i)
			if err := w.Flush(); err != nil {
				return
			}
			time.Sleep(100 * time.Millisecond)
		}
	}))
	return nil
})
```

Result of `curl -i`: status `200`, the header `Transfer-Encoding: chunked` (there is no `Content-Length` because the length is not known yet), and three lines `chunk 1`, `chunk 2`, `chunk 3` arriving about 100 ms apart (measured by timestamping each received line).

For SSE, the format is simple text. We set the headers ourselves and write `event:` and `data:` blocks ending in a blank line:

```go
app.Get("/sse", func(c *fiber.Ctx) error {
	c.Set("Content-Type", "text/event-stream")
	c.Set("Cache-Control", "no-cache")
	c.Set("Connection", "keep-alive")
	c.Context().SetBodyStreamWriter(fasthttp.StreamWriter(func(w *bufio.Writer) {
		for n := 1; n <= 3; n++ {
			fmt.Fprintf(w, "event: tick\ndata: {\"n\":%d}\n\n", n)
			if err := w.Flush(); err != nil {
				return
			}
			time.Sleep(100 * time.Millisecond)
		}
	}))
	return nil
})
```

Result of `curl -i`:

```text
HTTP/1.1 200 OK
Date: Fri, 18 Dec 2026 02:59:24 GMT
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
Transfer-Encoding: chunked

event: tick
data: {"n":1}

event: tick
data: {"n":2}

event: tick
data: {"n":3}
```

The browser reads it with `new EventSource("/sse")`.

Important notes:

- The stream function runs **after the handler does `return nil`**, when fasthttp writes the response. So **do not use `c` inside the stream function**. In an experiment, a stream function that called `c.Query("name")` after a `time.Sleep` made the **whole process die** with `panic: runtime error: invalid memory address or nil pointer dereference` (`curl: (52)`), because the `Ctx` had already been released to the pool. Read everything you need from `c` outside the function first (and copy request strings with `utils.CopyString`, see the chapter [Reading the Request](#fiber--request)), then use local variables inside it. The version that copied `name` first answered `name=alice` as it should.
- A client that leaves is **detected through the error from `Flush`**. In an experiment with a 50-chunk stream cut by `curl` after 0.55 seconds, `Flush` started returning `connection closed` at chunk 9 (not exactly at chunk 6, because of TCP buffering). Always check the `Flush` error and `return` so the stream does not hang around.
- To make sure the chunks really arrive gradually (not all at once at the end), test a streaming endpoint with a real server and `curl -N`.

## A consistent response (envelope)

**What it is for:** every endpoint answers with the same shape, so a client (web, mobile) only needs to write one way of reading responses and errors.

One simple shape: success holds `data` (and `meta` for lists), failure holds `error` with a stable `code` for machines and a `message` for humans.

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

func OK(c *fiber.Ctx, status int, data any) error {
	return c.Status(status).JSON(Envelope{Data: data})
}

func OKList(c *fiber.Ctx, data any, meta Meta) error {
	return c.Status(http.StatusOK).JSON(Envelope{Data: data, Meta: &meta})
}

func Fail(c *fiber.Ctx, status int, code, msg string) error {
	return c.Status(status).JSON(Envelope{
		Error: &ErrorBody{Code: code, Message: msg},
	})
}
```

Used in handlers:

```go
app.Get("/products", func(c *fiber.Ctx) error {
	return OKList(c, []Product{{1, "Kopi"}, {2, "Teh"}}, Meta{Page: 1, Total: 2})
})

app.Get("/products/:id", func(c *fiber.Ctx) error {
	if c.Params("id") != "1" {
		return Fail(c, http.StatusNotFound, "not_found", "product not found")
	}
	return OK(c, http.StatusOK, Product{1, "Kopi"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /products` | 200 | `{"data":[{"id":1,"name":"Kopi"},{"id":2,"name":"Teh"}],"meta":{"page":1,"total":2}}` |
| `GET /products/1` | 200 | `{"data":{"id":1,"name":"Kopi"}}` |
| `GET /products/9` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

(`Product` is a struct with fields `ID` and `Name` and the tags `json:"id"`, `json:"name"`. In the example, `any` is an alias of `interface{}`.)

Design notes:

- `omitempty` makes `error` absent from a success response, and `data` absent from a failure response.
- The HTTP status is still used properly (`404`, `400`, ...). Do not answer `200` with `"success": false`, because caches, monitoring, and HTTP clients all rely on the status code.
- The helpers **return an `error`**, so a handler just does `return Fail(...)`. There is no `Abort` as in other frameworks: in Fiber, stopping a handler means `return`.
- The same `error` shape is used by the chapter [Error Handling](#fiber--error-handling) to translate domain errors.

## Configuring the JSON encoder

**What it is for:** changing the behaviour of `c.JSON` for the whole application: not escaping HTML, indented JSON during development, or using a faster JSON library.

`fiber.Config` has `JSONEncoder` and `JSONDecoder` (`c.BodyParser` uses `JSONDecoder`). The defaults are `json.Marshal` and `json.Unmarshal` from `encoding/json`.

```go
app := fiber.New(fiber.Config{
	JSONEncoder: func(v interface{}) ([]byte, error) {
		var buf bytes.Buffer
		e := json.NewEncoder(&buf)
		e.SetEscapeHTML(false)
		if err := e.Encode(v); err != nil {
			return nil, err
		}
		return bytes.TrimRight(buf.Bytes(), "\n"), nil
	},
})
```

| Request | Body |
| --- | --- |
| `c.JSON(fiber.Map{"html": "<b>&</b>"})` with the default encoder | `{"html":"<b>&</b>"}` |
| the same, with the encoder above | `{"html":"<b>&</b>"}` |

Another example: `JSONEncoder: func(v interface{}) ([]byte, error) { return json.MarshalIndent(v, "", "  ") }` produces JSON indented with two spaces:

```json
{
  "a": 1,
  "b": [
    1,
    2
  ]
}
```

Indented JSON uses more bytes, so use it for debugging only. `json.Encoder.Encode` adds a trailing newline, which is why the first example trims it with `bytes.TrimRight`. Other libraries (for example `goccy/go-json` or `sonic`) are plugged in the same way, but are not covered here.

## Writing the response twice

**What it is for:** understanding why the result looks "different from `net/http` habits" when two pieces of code both reply. This is a big difference from `net/http`: in Fiber the response is **not yet sent** until the handler finishes.

Fiber assembles the status, headers, and body in memory and only sends them after the handler `return`s. So the second write **replaces** the first, and a status or header set later still applies:

```go
app.Get("/twice", func(c *fiber.Ctx) error {
	c.SendString("first")
	c.Set("X-Late", "1")
	return c.Status(500).JSON(fiber.Map{"error": "too late"})
})
```

Measured results:

| What happens | Result |
| --- | --- |
| status | `500` (the last one set wins) |
| header `X-Late` | **sent** |
| body | only `{"error":"too late"}`. `first` is **gone** |

```anim
{
  "title": "Writing the response twice in Fiber: built in memory, the last write wins",
  "layout": "sequence",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`/twice`"},
    {"id": "mem", "label": "response", "sub": "in memory"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "mem", "label": "`c.SendString(\"first\")`"},
    {"id": "hdr", "from": "h", "to": "mem", "label": "`c.Set(\"X-Late\", \"1\")`"},
    {"id": "json", "from": "h", "to": "mem", "label": "`c.Status(500).JSON(...)`"},
    {"from": "mem", "to": "client", "label": "500 + X-Late + JSON"}
  ],
  "steps": [
    {"nodes": ["mem"], "edges": ["h>mem"], "token": {"edge": "h>mem", "label": "first"}, "text": "`c.SendString(\"first\")` sends nothing yet; the body `first` is only assembled in memory."},
    {"nodes": ["mem"], "edges": ["hdr"], "token": {"edge": "hdr", "label": "X-Late"}, "text": "`c.Set(\"X-Late\", \"1\")` is added to the headers in memory."},
    {"nodes": ["mem"], "edges": ["json"], "token": {"edge": "json", "label": "JSON"}, "text": "`c.Status(500).JSON(...)` replaces the body `first` and sets the status to `500`."},
    {"nodes": ["client"], "edges": ["mem>client"], "token": {"edge": "mem>client", "label": "500"}, "text": "Only after the handler `return`s does Fiber send it all: status `500`, the `X-Late` header, and the body `{\"error\":\"too late\"}`; `first` is gone."}
  ]
}
```

In `net/http`, by contrast, status `200` and the body `first` would already have been sent, and the two bodies would be joined. In Fiber, "the last one wins".

Three practical consequences:

- `c.SendString`, `c.Send`, `c.JSON`, and their relatives **replace** the body. To **add** to the body (not replace it), use `c.Write(...)`, `c.WriteString(...)`, or `fmt.Fprintf(c, ...)`. The result of `c.Write([]byte("a")); c.WriteString("b"); fmt.Fprintf(c, "c%d", 1)` is the body `abc1`.
- A handler that already wrote a body and then does `return err` still ends as an error response. A handler that writes `partial` and then does `return errors.New("boom")` is answered `500` with the body `boom` (the `partial` body is overwritten by the `ErrorHandler`), while a header set earlier (`X-Before: 1`) is still sent.
- Because of this, a **"double write" bug** rarely corrupts the response the way it does in `net/http`. Still, write `return` right after replying, so no unnecessary code after it runs. The practical rule is the same: **one request, one reply, then `return`**.

Streaming (the section above) is the exception: once `SetBodyStreamWriter` is used, the body is written gradually by the stream function, not all at once.
