All data from the client comes in through `*gin.Context`. This chapter covers each data source: path, query string, headers, cookies, forms, the raw body, and the client IP. Every result below was measured with `httptest`.

| Source | Example request | How to read it |
| --- | --- | --- |
| path | `/users/42` | `c.Param("id")` |
| query string | `/q?page=2` | `c.Query("page")` |
| header | `Authorization: Bearer x` | `c.GetHeader("Authorization")` |
| cookie | `Cookie: session=abc` | `c.Cookie("session")` |
| form | `name=Ann` (body) | `c.PostForm("name")` |
| raw body | `{"a":1}` | `c.GetRawData()` |
| client address | TCP connection | `c.ClientIP()` |

## Path: c.Param and c.FullPath

**What it is for:** getting an id or slug from the URL, and knowing the route pattern that is running (useful for logs and metrics, because `/users/:id` is much tidier than thousands of paths `/users/1`, `/users/2`, ...).

```go
r.GET("/users/:id", func(c *gin.Context) {
	fmt.Println(c.FullPath(), c.Param("id"), c.Params)
	c.Status(200)
})
```

A `GET /users/42` request prints:

```text
/users/:id 42 [{id 42}]
```

| Method | Result for `GET /users/42` |
| --- | --- |
| `c.Param("id")` | `42` (a string) |
| `c.FullPath()` | `/users/:id` (the route pattern, not the real path) |
| `c.Params` | a `gin.Params` slice holding key/value pairs |

If no route is found (404), `c.FullPath()` returns an empty string.

## Turning a param into a number

**What it is for:** `c.Param` is always a string, while an id is usually a number. Client input must not be trusted, so the conversion has to be checked, and a wrong value gets a `400` reply.

```go
r.GET("/conv/:id", func(c *gin.Context) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		c.JSON(400, gin.H{"error": "id must be a positive number"})
		return
	}
	c.JSON(200, gin.H{"id": id})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /conv/12` | 200 | `{"id":12}` |
| `GET /conv/-3` | 400 | `{"error":"id must be a positive number"}` |
| `GET /conv/abc` | 400 | `{"error":"id must be a positive number"}` |

Do not forget the `return` after replying with an error. Without `return`, the handler keeps running.

## Query string

**What it is for:** filtering, searching, pagination, and sorting, for example `/products?q=kopi&page=2&sort=price`.

| Method | What it does |
| --- | --- |
| `c.Query("k")` | the value of `k`, or `""` if it is missing |
| `c.DefaultQuery("k", "d")` | the value of `k`, or `"d"` if it is **missing** |
| `c.GetQuery("k")` | `(value, present)`, so "empty" and "not sent" can be told apart |
| `c.QueryArray("k")` | all values of `k=a&k=b` as a `[]string` |
| `c.QueryMap("k")` | `k[a]=1&k[b]=2` as a `map[string]string` |

```go
r.GET("/q", func(c *gin.Context) {
	page := c.DefaultQuery("page", "1")
	q := c.Query("q")
	sort, ok := c.GetQuery("sort")
	tags := c.QueryArray("tag")
	filter := c.QueryMap("filter")

	c.JSON(200, gin.H{
		"page": page, "q": q,
		"sort": sort, "sort_ok": ok,
		"tags": tags, "filter": filter,
	})
})
```

Input and results:

| Request | `page` | `q` | `sort` / `sort_ok` | `tags` | `filter` |
| --- | --- | --- | --- | --- | --- |
| `/q?q=go&tag=a&tag=b&filter[status]=open&filter[owner]=ann` | `1` | `go` | `""` / `false` | `["a","b"]` | `{"owner":"ann","status":"open"}` |
| `/q?page=&sort=` | `""` | `""` | `""` / `true` | `null` | `{}` |
| `/q` | `1` | `""` | `""` / `false` | `null` | `{}` |

Two things that often cause confusion:

- `DefaultQuery` only uses the default value when the key is **missing**. For `?page=` (the key is present, its value is empty), the result is `""`, not `"1"`. If you want the default for an empty value too, check it yourself: `if page == "" { page = "1" }`.
- `QueryArray` returns `nil` when there are no values, which shows as `null` in JSON, not `[]`.

## Headers

**What it is for:** reading a token (`Authorization`), the content type, a request ID from a load balancer, or an API version from the client.

```go
r.GET("/h", func(c *gin.Context) {
	c.JSON(200, gin.H{
		"ua":      c.GetHeader("User-Agent"),
		"auth":    c.GetHeader("authorization"),
		"missing": c.GetHeader("X-Nope"),
		"ct":      c.ContentType(),
	})
})
```

A request with the headers `User-Agent: curl/8`, `Authorization: Bearer abc`, `Content-Type: application/json; charset=utf-8`:

```json
{"auth":"Bearer abc","ct":"application/json","missing":"","ua":"curl/8"}
```

- Header names are **case-insensitive**. `c.GetHeader("authorization")` still finds `Authorization`.
- A header that does not exist gives an empty string, with no error.
- `c.ContentType()` returns the content type **without** the `charset` parameter, so `application/json`.

To read a header that has several values, use `c.Request.Header.Values("X-Foo")`.

## Cookies

**What it is for:** reading a session ID or a preference stored by the browser. (Writing cookies is covered in the [Response](#gin--response) chapter.)

```go
r.GET("/ck", func(c *gin.Context) {
	v, err := c.Cookie("session")
	c.JSON(200, gin.H{"v": v, "err": fmt.Sprint(err)})
})
```

| Request | `v` | `err` |
| --- | --- | --- |
| no cookie | `""` | `http: named cookie not present` |
| `Cookie: session=abc123` | `abc123` | `<nil>` |

Always check `err`, so a missing cookie is not treated as a valid empty string. The error is `http.ErrNoCookie`.

## Forms

**What it is for:** receiving data from an HTML form or an `application/x-www-form-urlencoded` request (a login form, a search, an old webhook).

| Method | What it does |
| --- | --- |
| `c.PostForm("k")` | the value of `k` from the form body, `""` if missing |
| `c.DefaultPostForm("k", "d")` | the same, with a default value |
| `c.GetPostForm("k")` | `(value, present)` |
| `c.PostFormArray("k")` | all values of `k` |
| `c.PostFormMap("k")` | `k[a]=1` as a map |

```go
r.POST("/form", func(c *gin.Context) {
	c.JSON(200, gin.H{
		"name":  c.PostForm("name"),
		"role":  c.DefaultPostForm("role", "user"),
		"langs": c.PostFormArray("lang"),
		"meta":  c.PostFormMap("meta"),
		"q":     c.Query("q"),
	})
})
```

The request `POST /form?q=x` with `Content-Type: application/x-www-form-urlencoded` and the body `name=Ann&lang=go&lang=sql&meta%5Ba%5D=1`:

```json
{"langs":["go","sql"],"meta":{"a":"1"},"name":"Ann","q":"x","role":"user"}
```

`c.PostForm` reads the **body**, `c.Query` reads the **URL**. They are separate, so `q` is still read from the query string.

Note: `c.PostForm` does **not** read a JSON body. A `POST` request with `Content-Type: application/json` and the body `{"name":"x"}` gives `c.PostForm("name") == ""`. For JSON use binding (the next section) or `GetRawData`. File uploads are in the [Uploads, Files & Static](#gin--file-static) chapter.

## JSON body and binding to a struct

**What it is for:** receiving the main data of an API, which is the JSON the client sends when creating or changing data.

```go
type CreateUser struct {
	Name string `json:"name" binding:"required"`
}

r.POST("/c", func(c *gin.Context) {
	var in CreateUser
	if err := c.ShouldBindJSON(&in); err != nil {
		c.JSON(400, gin.H{"error": "invalid body"})
		return
	}
	c.JSON(201, in)
})
```

| Body | Status | Result |
| --- | --- | --- |
| `{"name":"x"}` | 201 | `{"name":"x"}` |
| `{"name":` (broken JSON) | 400 | `{"error":"invalid body"}` |
| `{}` (no `name`) | 400 | `{"error":"invalid body"}` |

Use the **`ShouldBind...`** family (`ShouldBindJSON`, `ShouldBindQuery`, `ShouldBindUri`, `ShouldBind`). These methods **return the error** and we decide the reply. The `Bind...` family (without `Should`) writes a `400` status by itself, which makes it hard to use our own error format.

Binding the query string and path parameters uses the `form` and `uri` tags:

```go
type Filter struct {
	Page int    `form:"page"`
	Q    string `form:"q"`
}

r.GET("/bind", func(c *gin.Context) {
	var f Filter
	if err := c.ShouldBindQuery(&f); err != nil {
		c.JSON(400, gin.H{"error": "invalid query"})
		return
	}
	c.JSON(200, f)
})

r.GET("/n/:id", func(c *gin.Context) {
	var u struct {
		ID int `uri:"id" binding:"required"`
	}
	if err := c.ShouldBindUri(&u); err != nil {
		c.JSON(400, gin.H{"error": "invalid id"})
		return
	}
	c.JSON(200, u)
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /bind?page=2&q=go` | 200 | `{"Page":2,"Q":"go"}` |
| `GET /bind?page=abc` | 400 | `{"error":"invalid query"}` |
| `GET /n/7` | 200 | `{"ID":7}` |
| `GET /n/x` | 400 | `{"error":"invalid id"}` |

In the last example, the real `err.Error()` reads `strconv.ParseInt: parsing "x": invalid syntax`. That is an internal Go message, so do not send it raw to the client. How to build tidy per-field validation errors is in [Golang Gin Validation: Error Handling](#gin-validation--error-handling). The full list of `binding` tags is in [Golang Gin Validation: Introduction](#gin-validation--pengantar), and the different data sources (query, uri, header, form) in [Golang Gin Validation: Binding & Sources](#gin-validation--binding-sumber).

## Raw body with GetRawData

**What it is for:** verifying a webhook signature (an HMAC computed over the original bytes), or handling a body that is not JSON or a form.

```go
r.POST("/raw", func(c *gin.Context) {
	b, err := c.GetRawData()
	b2, _ := c.GetRawData()
	c.JSON(200, gin.H{"body": string(b), "err": fmt.Sprint(err), "second": len(b2)})
})
```

The body `{"a":1}` gives:

```json
{"body":"{\"a\":1}","err":"<nil>","second":0}
```

The request body is a **stream that can only be read once**. The second read returns nothing (`second` is `0`). Measured consequences:

| Sequence | Result |
| --- | --- |
| `GetRawData()` then `ShouldBindJSON(&in)` | an `EOF` error, because the body is already used up |
| `ShouldBindBodyWith(&in, binding.JSON)` twice | both `nil`, because Gin keeps the body in the context |

So if the body must be read more than once (for example check a signature and then bind), use `c.ShouldBindBodyWith(&in, binding.JSON)` (package `github.com/gin-gonic/gin/binding`). Also limit the body size with `http.MaxBytesReader` for endpoints that accept large bodies.

## Client address: c.ClientIP

**What it is for:** per-IP rate limiting, audit logs, and blocking certain addresses.

```go
r.GET("/ip", func(c *gin.Context) {
	c.JSON(200, gin.H{"ip": c.ClientIP(), "remote": c.RemoteIP()})
})
```

`c.RemoteIP()` is the address of the direct TCP connection. `c.ClientIP()` is the estimated address of the real client: Gin looks at the `X-Forwarded-For` and `X-Real-IP` headers **if** the direct connection comes from a trusted proxy.

The catch: **by default Gin trusts all proxies** (`0.0.0.0/0` and `::/0`). That means anyone can fake their IP through a header.

A request from `203.0.113.5` with the header `X-Forwarded-For: 1.2.3.4`, with no configuration:

| `RemoteIP()` | `ClientIP()` |
| --- | --- |
| `203.0.113.5` | `1.2.3.4` (fake, trusted as is) |

The fix: tell Gin which proxies we really use, with `SetTrustedProxies`:

```go
r.SetTrustedProxies([]string{"10.0.0.0/8"})
```

Results with `10.0.0.0/8` as the trusted proxy:

| Connection address | `X-Forwarded-For` | `ClientIP()` | Reason |
| --- | --- | --- | --- |
| `203.0.113.5` | `1.2.3.4` | `203.0.113.5` | the connection is not from a trusted proxy, the header is ignored |
| `10.0.0.1` | `1.2.3.4, 10.0.0.2` | `1.2.3.4` | trusted proxies are skipped from the right, the rest is used |
| `10.0.0.1` | `9.9.9.9, 1.2.3.4` | `1.2.3.4` | take the rightmost address that is **not** trusted, not the leftmost |

If the server faces the internet directly with no proxy, turn trust off completely:

```go
r.SetTrustedProxies(nil)
```

| Connection address | `X-Forwarded-For` | `ClientIP()` |
| --- | --- | --- |
| `10.0.0.1` | `1.2.3.4` | `10.0.0.1` |

`SetTrustedProxies` returns an `error` if an address or CIDR is invalid, so check the result in production code. The full proxy configuration is covered in the [Server, Graceful Shutdown & Config](#gin--server) chapter.

## Summary

| To read | Use |
| --- | --- |
| an id in the URL | `c.Param("id")` + `strconv` + `400` if wrong |
| filter/pagination | `c.Query`, `c.DefaultQuery`, or `ShouldBindQuery` |
| token/header | `c.GetHeader("Authorization")` |
| cookie | `c.Cookie("name")`, check `err` |
| form | `c.PostForm("name")` |
| JSON | `c.ShouldBindJSON(&in)`, reply `400` yourself |
| the original body bytes | `c.GetRawData()` (read once) or `ShouldBindBodyWith` |
| client IP | `c.ClientIP()` after `SetTrustedProxies` is set |
