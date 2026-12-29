When `c.ShouldBindJSON` fails, there are two very different possibilities: **the body is broken** (not JSON, cut off, wrong type, too large), or **the body was read but its content breaks the rules** in the `binding` tag. This chapter explains how to tell them apart, turn validation errors into a clean `field → message` map, and answer with the right status.

Every status and JSON body in this chapter was measured with Gin v1.12.0 and validator v10.30.1 (the version installed together with Gin).

The response shapes used throughout this collection:

| Case | Status | Body |
| --- | --- | --- |
| Validation failed | `422` | `{"errors": {"<json field>": "<message>"}}` |
| Broken or empty body | `400` | `{"message": "..."}` |
| Body too large | `413` | `{"message": "..."}` |
| Bug in our code | `500` | `{"message": "internal server error"}` |

## Structs used

```go
type RegisterRequest struct {
	Name     string `json:"name" binding:"required,min=3,max=100"`
	Email    string `json:"email" binding:"required,email"`
	Age      int    `json:"age" binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

type ListUsersQuery struct {
	Page    int    `form:"page" binding:"omitempty,min=1"`
	PerPage int    `form:"per_page" binding:"omitempty,min=1,max=100"`
	Sort    string `form:"sort" binding:"omitempty,oneof=name created_at"`
}
```

`ListUsersQuery` is read from the query string with `c.ShouldBindQuery`, so its name tag is `form`, not `json` (see the [binding Tag & Data Sources](#gin-validation--binding-sumber) chapter).

## Gin's default error

**What it is for:** knowing exactly what the client receives when the error from `ShouldBindJSON` is sent back untouched, so it is clear why it needs cleaning up.

The simplest handler answers with `err.Error()` as is:

```go
func RegisterRaw(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	c.Status(http.StatusCreated)
}
```

With the body `{"name":"Jo","email":"jo@","age":15,"password":"123"}`, the response is `400`:

```json
{"error":"Key: 'RegisterRequest.Name' Error:Field validation for 'Name' failed on the 'min' tag\nKey: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag\nKey: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag\nKey: 'RegisterRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag"}
```

The problems:

- **Field names are Go names** (`Name`, `Email`), while the frontend knows the JSON names (`name`, `email`).
- **The messages are technical**, not sentences for a user.
- **All errors are joined into one string**, so the frontend cannot put a red message under the right input.
- **The status is always 400**, for broken JSON and failed validation alike.

The validator does not stop at the first field. Every failing field is reported at once, but each field only reports the **first rule** that failed (`Name` fails `min`, so `max` is not checked anymore).

## What a validation error contains: ValidationErrors and FieldError

**What it is for:** reading per-field information (name, rule, parameter, value) to build your own messages, write logs, or pick a status.

When validation is what failed, the error from `ShouldBindJSON` has the type `validator.ValidationErrors`, which is a list (slice) of `validator.FieldError`. One item per failing field. Get it with `errors.As`:

```go
func LogValidation(err error) {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return // not a validation error: broken JSON, empty body, etc.
	}
	for _, fe := range verrs {
		log.Printf("field=%s tag=%s param=%s", fe.StructNamespace(), fe.Tag(), fe.Param())
	}
}
```

`errors.As(err, &x)` means "if this error is of the same kind as `x`, fill `x` and return `true`". Do not use `err.(validator.ValidationErrors)` without checking `ok`: if the error turns out to be broken JSON, the program **panics**.

The result of each method for `CreateOrderRequest` with the body `{"items":[{"product_id":"p1","qty":2},{"product_id":"p2","qty":0}]}` (the second item fails `gte=1`). The right column is after `RegisterTagNameFunc` is installed (next section):

| Method | Without `RegisterTagNameFunc` | With `RegisterTagNameFunc` |
| --- | --- | --- |
| `Field()` | `Qty` | `qty` |
| `StructField()` | `Qty` | `Qty` |
| `Namespace()` | `CreateOrderRequest.Items[1].Qty` | `CreateOrderRequest.items[1].qty` |
| `StructNamespace()` | `CreateOrderRequest.Items[1].Qty` | `CreateOrderRequest.Items[1].Qty` |
| `Tag()` | `gte` | `gte` |
| `Param()` | `"1"` (always a string) | `"1"` |
| `Value()` | `0` | `0` |
| `Kind()` | `int` | `int` |
| `Error()` | `Key: 'CreateOrderRequest.Items[1].Qty' Error:Field validation for 'Qty' failed on the 'gte' tag` | `Key: 'CreateOrderRequest.items[1].qty' Error:Field validation for 'qty' failed on the 'gte' tag` |

The most used ones:

- `Namespace()` for the field name in the response. `Field()` is just `qty`, it does not say which item. `Namespace()` holds the full path, `items[1].qty`.
- `Tag()` and `Param()` to build the message: `gte` + `1` → "qty must be at least 1".
- `StructNamespace()` for logs, because Go names are easier to find in the code.

**Pitfall:** `Value()` holds whatever the user sent, passwords included. Hide it before writing it to a log.

## Field names that follow JSON

**What it is for:** the frontend matches errors to form inputs through the JSON names (`email`, `items[1].qty`). The Go names (`Email`, `Items[1].Qty`) mean nothing to the frontend.

Gin's validator is available through `binding.Validator.Engine()`. It returns `any`, so convert it to `*validator.Validate` first, then register `RegisterTagNameFunc`:

```go
package main

import (
	"reflect"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
)

// SetupValidator is called once in main, before the router is created.
func SetupValidator() {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return // Gin's validator was replaced (see the Replacing Gin's Validator chapter)
	}
	v.RegisterTagNameFunc(fieldName)
}

// fieldName picks the name the client knows:
// the json tag first, then form (query), uri, header.
func fieldName(f reflect.StructField) string {
	for _, key := range []string{"json", "form", "uri", "header"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return "" // no tag: use the Go name
}
```

How it works:

- `binding.Validator` is the validator used by every `ShouldBind...`. `Engine()` returns the `*validator.Validate` inside it (the validator v10 that Gin created with the `binding` tag).
- `ok` is `false` when `binding.Validator` has been replaced by another validator whose `Engine()` is not a `*validator.Validate`.
- `fieldName` is called once per field. Its result is used in `Field()` and `Namespace()`. Because the `json` tag is checked first and then `form`, a body struct (`json:"per_page"`) and a query struct (`form:"per_page"`) both give `per_page`.
- `json:"-"` or no tag at all: the function returns `""`, and the validator uses the Go name.
- Rule parameters stay Go names. For example `eqfield=Password` is still written `Password`.

**Call it before the first request.** The validator stores (caches) the information of every struct the first time that struct is validated. If `RegisterTagNameFunc` is called after a struct has been validated, that struct **keeps** the Go names (tested: `Field()` stays `Qty`). The cache is per struct type: if `Item` was validated on its own (for example through a bulk endpoint that accepts `[]Item`) before `RegisterTagNameFunc` was installed, later `CreateOrderRequest` errors come out mixed, `items[1].Qty` (also tested). That is why `SetupValidator()` is called in `main`, before the router is created.

## FieldErrors: from ValidationErrors to a field → message map

**What it is for:** one function used by every handler to build the `422` body, so the error shape is the same across the whole API.

Save it as `errors.go`:

```go
package main

import (
	"errors"
	"fmt"
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

// FieldErrors turns a validation error into a field → message map.
// It returns nil when err is not a validation error.
func FieldErrors(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		out[fieldPath(fe)] = message(fe)
	}
	return out
}

// "CreateOrderRequest.items[1].qty" → "items[1].qty"
func fieldPath(fe validator.FieldError) string {
	ns := fe.Namespace()
	if i := strings.IndexByte(ns, '.'); i >= 0 {
		return ns[i+1:]
	}
	return ns
}

func message(fe validator.FieldError) string {
	f, p := fe.Field(), fe.Param()
	switch fe.Tag() {
	case "required":
		return f + " is required"
	case "email":
		return f + " must be a valid email"
	case "min", "max", "len":
		return sizeMessage(fe)
	case "gte":
		return fmt.Sprintf("%s must be at least %s", f, p)
	case "lte":
		return fmt.Sprintf("%s must be at most %s", f, p)
	case "gt":
		return fmt.Sprintf("%s must be greater than %s", f, p)
	case "lt":
		return fmt.Sprintf("%s must be less than %s", f, p)
	case "oneof":
		return fmt.Sprintf("%s must be one of: %s", f, p)
	case "unique":
		return f + " must not contain duplicates"
	default:
		if msg, ok := customMessages[fe.Tag()]; ok {
			return strings.NewReplacer("{field}", f, "{param}", p).Replace(msg)
		}
		return f + " is invalid"
	}
}

// customMessages: messages for your own rules (Custom Rules chapter).
// {field} is replaced by the field name, {param} by the rule parameter.
var customMessages = map[string]string{}

// the meaning of min/max/len depends on the field type
func sizeMessage(fe validator.FieldError) string {
	word := map[string]string{"min": "at least", "max": "at most", "len": "exactly"}[fe.Tag()]
	switch fe.Kind() {
	case reflect.String:
		return fmt.Sprintf("%s must be %s %s characters", fe.Field(), word, fe.Param())
	case reflect.Slice, reflect.Array, reflect.Map:
		return fmt.Sprintf("%s must contain %s %s item(s)", fe.Field(), word, fe.Param())
	default:
		return fmt.Sprintf("%s must be %s %s", fe.Field(), word, fe.Param())
	}
}
```

How it works:

- `FieldErrors` returns `nil` when `err` is not a validation error. A handler can use that as a check: `nil` = not a rule failure, so the body itself is broken.
- `fieldPath` drops the struct name at the front of the path: `CreateOrderRequest.items[1].qty` becomes `items[1].qty`. The frontend does not need to know our Go struct names.
- `message` builds a sentence from `Tag()` and `Param()`. For `min`, `max`, and `len`, the meaning depends on the type (`Kind()`): string → number of characters, slice/map → number of items, number → the value.
- `customMessages` starts empty. Your own rules (the [Custom Rules](#gin-validation--custom) chapter) add their messages here. Unknown rules fall back to `"<field> is invalid"`.

Messages in several languages (Accept-Language) are covered in the [Error Messages & Translation](#gin-validation--terjemahan) chapter. The `FieldErrors(err) map[string]string` shape stays the same.

Example results for invalid data:

| Body | `FieldErrors` result |
| --- | --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | `age`: `age must be at least 17`, `email`: `email must be a valid email`, `name`: `name must be at least 3 characters`, `password`: `password must be at least 8 characters` |
| `{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}` | `items[1].product_id`: `product_id is required`, `items[1].qty`: `qty must be at least 1` |
| `{"items":[]}` | `items`: `items must contain at least 1 item(s)` |
| `{}` (to `CreateOrderRequest`) | `items`: `items is required` |

**Note:** when the body is a bare JSON array (`[{...}]`) bound to a slice, the error is `binding.SliceValidationError`, not `ValidationErrors`, so `FieldErrors` returns `nil`. Wrap the array in an object (`{"items": [...]}`), see the [Slices, Maps & Nested Structs](#gin-validation--nested) chapter.

## 400 or 422: telling error kinds apart

**What it is for:** frontends and mobile apps need to know whether the form content is wrong (show a message per field) or the request itself is broken (a client bug, show a general message).

Errors other than validation come from the JSON decoder (`encoding/json`, which Gin uses by default) or from converting a query string to a number. Each has its own type:

| Cause | Example input | Error type | Status |
| --- | --- | --- | --- |
| Fails a `binding` rule | `{"name":"Jo"}` | `validator.ValidationErrors` | 422 |
| Empty body | (no body) | `io.EOF` | 400 |
| Cut-off JSON | `{"name":"Budi"` | `io.ErrUnexpectedEOF` | 400 |
| Broken JSON | `{"name":}` | `*json.SyntaxError` | 400 |
| Wrong type | `{"age":"dua puluh"}` | `*json.UnmarshalTypeError` | 400 |
| Unknown field | `{"role":"admin"}` | plain error, text `json: unknown field "role"` | 400 |
| Wrong time format | `{"check_in":"2026-12-20"}` into `time.Time` | `*time.ParseError` | 400 |
| Query is not a number | `?page=abc` | `*strconv.NumError` | 400 |
| Body too large | over the `MaxBytesReader` limit | `*http.MaxBytesError` | 413 |
| Forgot `&` in `ShouldBindJSON(req)` | (anything) | `*json.InvalidUnmarshalError` | 500 |

Save it as `bind.go`:

```go
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
)

// BindError answers an error from ShouldBind... with the right status.
func BindError(c *gin.Context, err error) {
	if errs := FieldErrors(err); errs != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs}) // 422
		return
	}
	status, msg := inputError(err)
	if status == http.StatusInternalServerError {
		_ = c.Error(err) // a bug in our code: log it, do not show it to the client
	}
	c.JSON(status, gin.H{"message": msg})
}

func inputError(err error) (int, string) {
	var (
		tooBig    *http.MaxBytesError
		syntaxErr *json.SyntaxError
		typeErr   *json.UnmarshalTypeError
		numErr    *strconv.NumError
		timeErr   *time.ParseError
		badTarget *json.InvalidUnmarshalError
	)
	switch {
	case errors.As(err, &tooBig):
		return http.StatusRequestEntityTooLarge, fmt.Sprintf("body must be at most %d bytes", tooBig.Limit)
	case errors.Is(err, io.EOF):
		return http.StatusBadRequest, "body is empty"
	case errors.Is(err, io.ErrUnexpectedEOF):
		return http.StatusBadRequest, "JSON is incomplete"
	case errors.As(err, &syntaxErr):
		return http.StatusBadRequest, fmt.Sprintf("malformed JSON at byte %d", syntaxErr.Offset)
	case errors.As(err, &typeErr):
		return http.StatusBadRequest, fmt.Sprintf("%s must be of type %s", typeErr.Field, typeErr.Type)
	case strings.HasPrefix(err.Error(), "json: unknown field "):
		return http.StatusBadRequest, "unknown field: " + strings.TrimPrefix(err.Error(), "json: unknown field ")
	case errors.As(err, &timeErr):
		return http.StatusBadRequest, fmt.Sprintf("%q is not an RFC 3339 time (example 2026-12-20T14:00:00+07:00)", timeErr.Value)
	case errors.As(err, &numErr):
		return http.StatusBadRequest, fmt.Sprintf("%q is not a number", numErr.Num)
	case errors.As(err, &badTarget):
		return http.StatusInternalServerError, "internal server error"
	default:
		return http.StatusBadRequest, "invalid input"
	}
}
```

How it works:

- `BindError` tries `FieldErrors` first. If the result is not `nil`, validation failed → `422` with the error map.
- Otherwise, `inputError` picks the status and message by error type, with `errors.As` (for pointer types) and `errors.Is` (for fixed values like `io.EOF`).
- `*http.MaxBytesError` is checked first, because a body that is too large also makes the decoder stop halfway.
- Unknown fields have no special type, so they are recognised by the text prefix `json: unknown field `.
- `*json.InvalidUnmarshalError` appears when we forget the `&` (`c.ShouldBindJSON(req)`). That is a bug in our code, not the client's fault, so it gets `500`. `c.Error(err)` stores the error in the context, and the Logger middleware from `gin.Default()` prints it: `Error #01: json: Unmarshal(non-pointer main.RegisterRequest)`.
- `typeErr.Field` holds the JSON path without index numbers. For `{"items":[{"product_id":"p1","qty":"2"}]}` it is `items.qty`.

```anim
{
  "title": "The order of checks in BindError",
  "layout": "graph",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`ShouldBindJSON` fails"},
    {"id": "fe", "label": "`FieldErrors` not `nil`?", "sub": "validation failure", "kind": "decision"},
    {"id": "s422", "label": "422", "sub": "error map per field", "kind": "end"},
    {"id": "big", "label": "`*http.MaxBytesError`?", "sub": "body too big", "kind": "decision"},
    {"id": "s413", "label": "413", "kind": "end"},
    {"id": "known", "label": "a known input error?", "sub": "empty, broken JSON, wrong type, …", "kind": "decision"},
    {"id": "s400", "label": "400", "sub": "message per error", "kind": "end"},
    {"id": "bug", "label": "forgot the `&`?", "sub": "`InvalidUnmarshalError`", "kind": "decision"},
    {"id": "s500", "label": "500", "sub": "`c.Error(err)` records it", "kind": "end"},
    {"id": "def", "label": "400", "sub": "`invalid input`", "kind": "end"}
  ],
  "edges": [
    {"from": "h", "to": "fe", "label": "`err`"},
    {"from": "fe", "to": "s422", "label": "yes", "beside": true},
    {"from": "fe", "to": "big", "label": "no"},
    {"from": "big", "to": "s413", "label": "yes", "beside": true},
    {"from": "big", "to": "known", "label": "no"},
    {"from": "known", "to": "s400", "label": "yes", "beside": true},
    {"from": "known", "to": "bug", "label": "no"},
    {"from": "bug", "to": "s500", "label": "yes", "beside": true},
    {"from": "bug", "to": "def", "label": "no"}
  ],
  "steps": [
    {"nodes": ["h", "fe"], "edges": ["h>fe"], "token": {"edge": "h>fe", "label": "err"}, "text": "`ShouldBindJSON` fails, so the handler calls `BindError(c, err)` and then returns."},
    {"nodes": ["fe", "s422"], "edges": ["fe>s422"], "token": {"edge": "fe>s422", "label": "422"}, "text": "`BindError` tries `FieldErrors` first; if the result is not `nil`, it is a validation failure → `422` with the error map."},
    {"nodes": ["big", "s413"], "edges": ["fe>big", "big>s413"], "token": {"edge": "fe>big", "label": "err"}, "text": "Otherwise, `inputError` picks the status from the error type. `*http.MaxBytesError` is checked first (`413`), because a body that is too big also stops the decoder halfway."},
    {"nodes": ["known", "s400"], "edges": ["big>known", "known>s400"], "token": {"edge": "big>known", "label": "err"}, "text": "An empty body, cut-off or broken JSON, a wrong type, an unknown field, a wrong time format, or a query that is not a number gets `400`."},
    {"nodes": ["bug", "s500"], "edges": ["known>bug", "bug>s500"], "token": {"edge": "known>bug", "label": "err"}, "text": "`*json.InvalidUnmarshalError` (a forgotten `&`) is a bug in our code: `c.Error(err)` records it, and the reply is `500`."},
    {"nodes": ["def"], "edges": ["bug>def"], "token": {"edge": "bug>def", "label": "400"}, "text": "Nothing matched: the `default` branch replies `400` with the message `invalid input`."},
    {"nodes": ["s413", "s400", "s500", "def"], "text": "Apart from `422`, the client gets that status with a `{\"message\": \"...\"}` body."}
  ]
}
```

The handlers become short:

```go
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

func Register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	// continue to the service, using c.Request.Context()
	c.JSON(http.StatusCreated, gin.H{"name": req.Name})
}

func CreateOrder(c *gin.Context) {
	var req CreateOrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(req.Items)})
}

func ListUsers(c *gin.Context) {
	var q ListUsersQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"page": q.Page, "per_page": q.PerPage, "sort": q.Sort})
}
```

## Unknown fields

**What it is for:** rejecting fields that should not be sent, for example `"role":"admin"` in a sign-up form, or a field-name typo in the client (`"emial"`) that would otherwise be silently ignored.

By default Gin does **not** reject unknown fields. The body `{"name":"Budi","email":"budi@example.com","age":20,"password":"rahasia123","role":"admin"}` sent to `RegisterRaw` gets `201`, and `role` is simply dropped.

To reject them, turn this on once in `main`:

```go
func StrictJSON() {
	binding.EnableDecoderDisallowUnknownFields = true
}
```

After that the same body gets `400` `{"message":"unknown field: \"role\""}` (through `BindError`).

Things to know:

- **It is global**, for every `ShouldBindJSON`, `BindJSON`, and `ShouldBindBodyWithJSON` in the whole application. It cannot be set per route.
- **Only for structs.** When the bind target is `map[string]any`, every key is still accepted (tested: `role` is still in the map).
- **Only for JSON.** The query string is not affected: `/api/users?page=1&foo=bar` still gets `200`, `foo` is ignored.
- **Set it before the router runs.** It is a plain variable, not safe to change while requests are being handled.

## Body size limit (413)

**What it is for:** stopping clients from sending a giant body (on purpose or not) that eats server memory, for example an array of 1 million items to `POST /orders`.

Gin does not limit the size of a JSON body. A 5 MB body to `ShouldBindJSON` without a limiter is read completely (tested). You set the limit yourself with `http.MaxBytesReader` from the standard library, through a middleware:

```go
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

// MaxBodyBytes limits the body size for every route below it.
func MaxBodyBytes(limit int64) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, limit)
		c.Next()
	}
}
```

How it works:

- `http.MaxBytesReader` wraps the body. Once more than `limit` bytes have been read, the next read fails with `*http.MaxBytesError`.
- That error reaches the handler through `ShouldBindJSON`, and `BindError` answers `413` `{"message":"body must be at most 1048576 bytes"}`.
- A body just under the limit passes as usual (tested with a 1,048,549-byte body and a 1 MB limit → `201`).
- The middleware is attached to a group, so it can differ per group. For example 1 MB for the JSON API and more for upload routes.

**If you use `BindJSON`** (without "Should"): since Gin v1.12.0, `BindJSON` itself answers `413` for `*http.MaxBytesError` (in the source: `MustBindWith`), and `400` for other errors. But the status is locked immediately and the body is empty, so `ShouldBindJSON` + `BindError` is still more flexible.

## Putting it all together

**What it is for:** the complete setup order in `main`, to copy into your own project.

```go
package main

import (
	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
)

func newRouter() *gin.Engine {
	SetupValidator()
	binding.EnableDecoderDisallowUnknownFields = true // reject unknown fields

	router := gin.Default()
	api := router.Group("/api", MaxBodyBytes(1<<20)) // body at most 1 MB
	api.POST("/register", Register)
	api.POST("/orders", CreateOrder)
	api.GET("/users", ListUsers)
	return router
}

func main() {
	newRouter().Run(":8080")
}
```

The order matters: `SetupValidator()` and `EnableDecoderDisallowUnknownFields` run **before** the router receives requests.

Test results for every case (through `httptest` and `router.ServeHTTP`):

| Request | Status | Body |
| --- | --- | --- |
| `POST /api/register` `{"name":"Budi","email":"budi@example.com","age":20,"password":"rahasia123"}` | 201 | `{"name":"Budi"}` |
| `POST /api/register` `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | 422 | `{"errors":{"age":"age must be at least 17","email":"email must be a valid email","name":"name must be at least 3 characters","password":"password must be at least 8 characters"}}` |
| `POST /api/register` (empty body) | 400 | `{"message":"body is empty"}` |
| `POST /api/register` `{"name":"Budi"` | 400 | `{"message":"JSON is incomplete"}` |
| `POST /api/register` `{"name":}` | 400 | `{"message":"malformed JSON at byte 9"}` |
| `POST /api/register` `{"name":"Budi","age":"dua puluh"}` | 400 | `{"message":"age must be of type int"}` |
| `POST /api/register` valid data + `"role":"admin"` | 400 | `{"message":"unknown field: \"role\""}` |
| `POST /api/register` body over 1 MB | 413 | `{"message":"body must be at most 1048576 bytes"}` |
| `POST /api/orders` `{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}` | 422 | `{"errors":{"items[1].product_id":"product_id is required","items[1].qty":"qty must be at least 1"}}` |
| `POST /api/orders` `{"items":[]}` | 422 | `{"errors":{"items":"items must contain at least 1 item(s)"}}` |
| `POST /api/orders` `{"items":[{"product_id":"p1","qty":"2"}]}` | 400 | `{"message":"items.qty must be of type int"}` |
| `GET /api/users?page=2&per_page=20&sort=name` | 200 | `{"page":2,"per_page":20,"sort":"name"}` |
| `GET /api/users?page=0&per_page=500&sort=price` | 422 | `{"errors":{"per_page":"per_page must be at most 100","sort":"sort must be one of: name created_at"}}` |
| `GET /api/users?page=abc` | 400 | `{"message":"\"abc\" is not a number"}` |

What you can see:

- `page=0` passes because of `omitempty`: the number `0` counts as empty, so `min=1` is not checked.
- The field name in the query (`per_page`) comes from the `form` tag, because `fieldName` tries `form` after `json`.
- A wrong type (`"qty":"2"`) is `400`, not `422`. The JSON decoder stops before validation gets to run, so other validation errors in the same body are not known yet.

**In short:** install `RegisterTagNameFunc` through `binding.Validator.Engine()` before the first request, use `FieldErrors` to build `422 {"errors": {...}}`, and let `BindError` pick `400`, `413`, or `500` for errors other than validation.
