This chapter shows how to plug the validator into a Fiber v2 application (`github.com/gofiber/fiber/v2`): a shared setup package, a handler with `BodyParser` and `validation.V.Struct`, telling a broken body apart from failed validation, a helper and a central `ErrorHandler`, the body size limit, the query string, path parameters, and cleaning up input.

**What it is for:** every endpoint that takes input from a client, for example sign-up, login, checkout, or a filtered product list. They all use the same pattern:

```text
read the JSON body → validate → failed? reply with the list of errors per field
                              → passed? continue to the service
```

```anim
{
  "title": "The pattern of every endpoint: validate, then reply with errors or continue",
  "layout": "graph",
  "nodes": [
    {"id": "body", "label": "read the JSON body"},
    {"id": "v", "label": "passes validation?", "kind": "decision"},
    {"id": "bad", "label": "list of errors per field", "kind": "end"},
    {"id": "svc", "label": "service"}
  ],
  "edges": [
    {"from": "body", "to": "v"},
    {"from": "v", "to": "bad", "label": "failed"},
    {"from": "v", "to": "svc", "label": "passed"}
  ],
  "steps": [
    {"nodes": ["body", "v"], "edges": ["body>v"], "token": {"edge": "body>v", "label": "JSON"}, "text": "The handler reads the JSON body, then validates it."},
    {"nodes": ["bad"], "edges": ["v>bad"], "token": {"edge": "v>bad", "label": "errors"}, "text": "Failed: reply with the list of errors per field."},
    {"nodes": ["svc"], "edges": ["v>svc"], "token": {"edge": "v>svc", "label": "OK"}, "text": "Passed: continue to the service."}
  ]
}
```

## Put the setup in one package

**What it is for:** an application with many handlers that must all use the same rules, field names, and error messages.

All the validator settings (JSON names, your own rules, aliases, translations) should live in **one place**. That way every handler uses the same validator, and the validator is created only once (see the Introduction & Setup chapter).

Save it as `validation/validation.go`. This code is complete and ready to use, including the `username` rule from the Aliases & Custom Validation chapter:

```go
package validation

import (
	"errors"
	"reflect"
	"regexp"
	"strings"

	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

var (
	V     *validator.Validate
	trans ut.Translator
)

// username rule: lowercase letters, digits, and _, 3-20 long (from the Aliases & Custom Validation chapter)
var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func ValidUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

// JSONTagName makes field names in errors follow the json tag.
func JSONTagName(f reflect.StructField) string {
	name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
	if name == "-" {
		return ""
	}
	return name
}

func init() {
	V = validator.New(validator.WithRequiredStructEnabled())

	V.RegisterTagNameFunc(JSONTagName)
	V.RegisterValidation("username", ValidUsername)
	V.RegisterAlias("password", "required,min=8,max=72")

	uni := ut.New(id.New(), id.New())
	trans, _ = uni.GetTranslator("id")
	id_translations.RegisterDefaultTranslations(V, trans)

	// your own rules have no translated sentence yet, so register one by hand
	V.RegisterTranslation("username", trans,
		func(ut ut.Translator) error {
			return ut.Add("username", "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)", true)
		},
		func(ut ut.Translator, fe validator.FieldError) string {
			msg, _ := ut.T("username", fe.Field())
			return msg
		},
	)

	// aliases need their own sentence too, see the explanation below
	V.RegisterTranslation("password", trans,
		func(ut ut.Translator) error {
			return ut.Add("password", "{0} wajib diisi, 8-72 karakter", true)
		},
		func(ut ut.Translator, fe validator.FieldError) string {
			msg, _ := ut.T("password", fe.Field())
			return msg
		},
	)
}

// Errors converts validation errors into a field → message map.
func Errors(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace()
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // drop the struct name
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}
```

What this package does:

- `ValidUsername` and `JSONTagName` are written as normal functions (not inside `init()`), and start with a capital letter so other packages can use them, for example unit tests.
- `init()` runs by itself once when the program starts. Inside it, the validator is created and all the settings are registered.
- `RegisterTranslation("username", ...)` is needed because the built-in translations only cover built-in tags. Without it, the `username` error comes out as the technical message `Key: '...' Error:Field validation for 'username' failed on the 'username' tag`.
- `RegisterTranslation("password", ...)` is needed for the alias. Without it, the `password` alias failing on `required` (empty password) also comes out as a technical message. The built-in sentence is only used automatically when the failing tag is a size tag such as `min` or `max` (see the Error Messages & Translation chapter).
- `V` is the validator every handler uses (`validation.V`).
- `Errors(err)` turns a validation error into a `field → message` map in Indonesian. The struct name at the front of the field path is dropped, so `CreateUserRequest.email` becomes `email`.

Example output of `validation.Errors` for invalid data:

```go
type CreateUserRequest struct {
	Username string `json:"username" validate:"required,username"`
	Email    string `json:"email"    validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

err := validation.V.Struct(CreateUserRequest{Username: "Jason!", Email: "jo@", Password: "abc"})
fmt.Println(validation.Errors(err))
```

```text
map[email:email harus berupa alamat email yang valid password:password wajib diisi, 8-72 karakter username:username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)]
```

## Fiber handler: `BodyParser` then `V.Struct`

**What it is for:** endpoints that take a JSON body, for example `POST /register` or `POST /users`.

Fiber v2 does not ship a validator. `c.BodyParser(&req)` only **reads** the body into a struct. You call the validation yourself with `validation.V.Struct`, so the tag stays `validate`.

```go
type CreateUserRequest struct {
	Name     string `json:"name" validate:"required,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

func CreateUser(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"message": "invalid body"})
	}

	if err := validation.V.Struct(req); err != nil {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{
			"message": "validation failed",
			"errors":  validation.Errors(err),
		})
	}

	// continue to the service
	return c.SendStatus(fiber.StatusCreated)
}
```

The steps in this handler:

1. **Read the body** into the `req` struct with `BodyParser`. Always pass a pointer (`&req`).
2. If the body can't be read, reply with **400**.
3. **Validate** with `validation.V.Struct`. If it fails, reply with **422** and the list of errors from `validation.Errors`.
4. If it passes, continue to the service.

```anim
{
  "title": "The steps in the CreateUser handler: BodyParser, then V.Struct",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "JSON body"},
    {"id": "bp", "label": "`BodyParser(&req)`", "sub": "read the body"},
    {"id": "vs", "label": "`validation.V.Struct`", "sub": "validate"},
    {"id": "svc", "label": "service"}
  ],
  "edges": [
    {"from": "req", "to": "bp"},
    {"from": "bp", "to": "vs"},
    {"from": "vs", "to": "svc"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>bp"], "token": {"edge": "req>bp", "label": "body"}, "text": "A request comes in with a JSON body, for example to `POST /users`."},
    {"nodes": ["bp"], "text": "`BodyParser` reads the body into the `req` struct; always pass a pointer (`&req`)."},
    {"nodes": ["bp"], "text": "If the body cannot be read (cut-off JSON, a wrong type, a wrong `Content-Type`), the reply is `400`."},
    {"nodes": ["vs"], "edges": ["bp>vs"], "token": {"edge": "bp>vs", "label": "req"}, "text": "`validation.V.Struct` validates; if it fails, the reply is `422` with the error list from `validation.Errors`."},
    {"nodes": ["svc"], "edges": ["vs>svc"], "token": {"edge": "vs>svc", "label": "req"}, "text": "If it passes, continue to the service."}
  ]
}
```

With `{"name":"","email":"jo@","password":"abc"}` the result is 422:

```json
{
  "errors": {
    "email": "email harus berupa alamat email yang valid",
    "name": "name wajib diisi",
    "password": "password wajib diisi, 8-72 karakter"
  },
  "message": "validation failed"
}
```

### What `BodyParser` does

`BodyParser` picks how to read the body from the `Content-Type` header:

- If `Content-Type` ends with `json` (for example `application/json` or `application/json; charset=utf-8`), the body is read with `json.Unmarshal` from `encoding/json`.
- Forms (`application/x-www-form-urlencoded`, `multipart/form-data`) and XML have their own readers.
- Anything else, including a request with no `Content-Type` header, makes `BodyParser` return `fiber.ErrUnprocessableEntity` (status 422, text `Unprocessable Entity`).

Test results for the `CreateUser` handler above (the correct body is `{"name":"Budi","email":"budi@example.com","password":"rahasia123"}`):

| Request | Status | Response | Error from `BodyParser` |
| --- | --- | --- | --- |
| correct body, `application/json` | 201 | `Created` | - |
| correct body, `application/json; charset=utf-8` | 201 | `Created` | - |
| correct body + `"role":"admin"` | 201 | `Created` | - (unknown field ignored) |
| `{"name":"Budi",` (cut-off JSON) | 400 | `{"message":"invalid body"}` | `unexpected end of JSON input` |
| empty body, `application/json` | 400 | `{"message":"invalid body"}` | `unexpected end of JSON input` |
| `{"name":123}` (wrong type) | 400 | `{"message":"invalid body"}` | `json: cannot unmarshal number into Go struct field CreateUserRequest.name of type string` |
| correct body, no `Content-Type` | 400 | `{"message":"invalid body"}` | `Unprocessable Entity` |
| correct body, `text/plain` | 400 | `{"message":"invalid body"}` | `Unprocessable Entity` |

Things to know:

- **A wrong type is a 400, not a 422.** `{"name":123}` fails inside `json.Unmarshal`, so it never reaches the validator.
- **Fiber does not reject unknown fields.** `"role":"admin"` is silently ignored. How to reject it is in the Unknown fields and body size limit section.
- **A wrong Content-Type also gets a 400 from us.** If you return the error from `BodyParser` as is, the client gets 422 `Unprocessable Entity`, the same code as failed validation. The client can't tell the two apart.

## A `BindJSON` helper and a central `ErrorHandler`

**What it is for:** applications with many endpoints, so the 400/422 block isn't rewritten in every handler and every error has the same JSON shape.

A Fiber handler returns an `error`. A returned error goes to the application's **ErrorHandler**. Fiber's default ErrorHandler only knows `*fiber.Error`. Any other error gets a 500 with `err.Error()` as plain text. For example, a handler that just does `return err`:

```go
func CreateUser(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := c.BodyParser(&req); err != nil {
		return err
	}
	return validation.V.Struct(req)
}
```

| Request | Status | Response |
| --- | --- | --- |
| no `Content-Type` | 422 | `Unprocessable Entity` |
| `{"name":"Budi",` (cut-off JSON) | 500 | `unexpected end of JSON input` |
| `{"name":"","email":"jo@","password":"abc"}` | 500 | `Key: 'CreateUserRequest.name' Error:Field validation for 'name' failed on the 'required' tag` (plus two more lines for `email` and `password`) |

The user's bad input turns into a 500, and the technical message is visible to the client. So we add two things to the `validation` package: a `BindJSON` helper for handlers, and our own `ErrorHandler` for the application. Save it as `validation/fiber.go`:

```go
package validation

import (
	"errors"

	"github.com/go-playground/validator/v10"
	"github.com/gofiber/fiber/v2"
)

// BindJSON reads the JSON body into out, then validates it with V.
// out must be a pointer to a struct.
func BindJSON(c *fiber.Ctx, out any) error {
	if err := c.BodyParser(out); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "invalid body")
	}
	return V.Struct(out)
}

// ErrorHandler turns errors from handlers into a JSON response.
func ErrorHandler(c *fiber.Ctx, err error) error {
	var verrs validator.ValidationErrors
	if errors.As(err, &verrs) {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{
			"message": "validation failed",
			"errors":  Errors(err),
		})
	}

	var fe *fiber.Error
	if errors.As(err, &fe) {
		return c.Status(fe.Code).JSON(fiber.Map{"message": fe.Message})
	}

	return c.Status(fiber.StatusInternalServerError).JSON(fiber.Map{"message": "internal server error"})
}
```

- `BindJSON` turns every `BodyParser` error into `fiber.NewError(400, ...)`. Validation errors from `V.Struct` are returned as they are.
- `ErrorHandler` checks the kind of error with `errors.As` (see the Error Handling chapter): `validator.ValidationErrors` becomes a 422 with the field list, `*fiber.Error` uses its own code and message, everything else is a 500.
- For a 500, the original error message (for example a database error) is not sent to the client.

```anim
{
  "title": "An error from the handler goes to ErrorHandler, which picks its status",
  "layout": "graph",
  "nodes": [
    {"id": "bj", "label": "`BindJSON`", "sub": "`BodyParser` + `V.Struct`"},
    {"id": "h", "label": "handler", "sub": "`return err`"},
    {"id": "ve", "label": "`ValidationErrors`?", "sub": "`errors.As`", "kind": "decision"},
    {"id": "s422", "label": "422", "sub": "list of fields", "kind": "end"},
    {"id": "fe", "label": "`*fiber.Error`?", "sub": "`errors.As`", "kind": "decision"},
    {"id": "feS", "label": "its own code and message", "sub": "for example 400", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "without the original message", "kind": "end"}
  ],
  "edges": [
    {"from": "bj", "to": "h", "label": "`err`"},
    {"from": "h", "to": "ve"},
    {"from": "ve", "to": "s422", "label": "yes", "beside": true},
    {"from": "ve", "to": "fe", "label": "no"},
    {"from": "fe", "to": "feS", "label": "yes", "beside": true},
    {"from": "fe", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["bj"], "text": "`BindJSON` reads the body; every `BodyParser` error becomes `fiber.NewError(400, ...)`."},
    {"nodes": ["bj"], "text": "A validation error from `V.Struct` is returned as it is."},
    {"nodes": ["h", "ve"], "edges": ["bj>h", "h>ve"], "token": {"edge": "h>ve", "label": "err"}, "text": "The handler just does `return err`; that error goes to the app's `ErrorHandler`."},
    {"nodes": ["ve", "s422"], "edges": ["ve>s422"], "token": {"edge": "ve>s422", "label": "422"}, "text": "`ErrorHandler` checks the kind with `errors.As`: `validator.ValidationErrors` becomes `422` with the list of fields."},
    {"nodes": ["fe", "feS"], "edges": ["ve>fe", "fe>feS"], "token": {"edge": "ve>fe", "label": "err"}, "text": "`*fiber.Error` uses its own code and message, for example `400` from `BindJSON`."},
    {"nodes": ["s500"], "edges": ["fe>s500"], "token": {"edge": "fe>s500", "label": "500"}, "text": "Everything else is `500`; the original error message (for example a database error) is not sent to the client."},
    {"nodes": ["s422", "feS", "s500"], "text": "The client gets JSON; 404 and 405 are JSON too, because Fiber also sends routing errors to `ErrorHandler`."}
  ]
}
```

Plug in `ErrorHandler` when creating the application:

```go
func main() {
	app := fiber.New(fiber.Config{
		ErrorHandler: validation.ErrorHandler,
	})
	app.Post("/users", CreateUser)
	log.Fatal(app.Listen(":8080"))
}
```

The handler is now short:

```go
func CreateUser(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := validation.BindJSON(c, &req); err != nil {
		return err
	}

	// continue to the service
	return c.SendStatus(fiber.StatusCreated)
}
```

Test results:

| Request | Status | Response |
| --- | --- | --- |
| `POST /users` `{"name":"","email":"jo@","password":"abc"}` | 422 | same as the 422 JSON above |
| `POST /users` `{"name":"Budi",` | 400 | `{"message":"invalid body"}` |
| `POST /users` with no `Content-Type` | 400 | `{"message":"invalid body"}` |
| `GET /nope` (no such route) | 404 | `{"message":"Cannot GET /nope"}` |
| `PUT /users` (wrong method) | 405 | `{"message":"Method Not Allowed"}` |
| a handler that does `return errors.New("db down")` | 500 | `{"message":"internal server error"}` |

404 and 405 come out as JSON too, because Fiber also sends its routing errors to `ErrorHandler`.

**Gotcha:** always pass a pointer, `validation.BindJSON(c, &req)`. If you forget the `&`, the result is **always** 400 `invalid body`, even when the JSON is correct (tested). A bug in our code then looks like the user's mistake.

## Unknown fields and body size limit

**What it is for:** rejecting clients that send fields they may not set themselves (for example `"role":"admin"`), and protecting the server from huge bodies.

**Unknown fields.** `BodyParser` reads JSON through the function in `fiber.Config{JSONDecoder}`, which defaults to `json.Unmarshal`. Replace it with a function that uses `DisallowUnknownFields`. Add this to `validation/fiber.go` (import `bytes` and `encoding/json`):

```go
// StrictJSON is like json.Unmarshal, but rejects fields that are not in the struct.
func StrictJSON(data []byte, v any) error {
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.DisallowUnknownFields()
	return dec.Decode(v)
}
```

**Body size limit.** Fiber already limits the body size through `fiber.Config{BodyLimit}`. If you leave it empty, the limit is `fiber.DefaultBodyLimit` = 4 MB (`4 * 1024 * 1024` = 4,194,304 bytes). A bigger body is rejected **before** the handler runs, with status 413.

Both are set in `fiber.New`:

```go
app := fiber.New(fiber.Config{
	ErrorHandler: validation.ErrorHandler,
	JSONDecoder:  validation.StrictJSON, // reject unknown fields
	BodyLimit:    1 << 20,               // at most 1 MB (1,048,576 bytes)
})
```

Test results with this config:

| Request | Status | Response |
| --- | --- | --- |
| correct body + `"role":"admin"` | 400 | `{"message":"invalid body"}` |
| correct body with no extra field | 201 | `Created` |
| empty body | 400 | `{"message":"invalid body"}` |
| body just under 1 MB | 201 | `Created` |
| body just over 1 MB | 413 | `{"message":"Request Entity Too Large"}` |

- `JSONDecoder` applies to every JSON `BodyParser` in that application, so you set it once.
- The 413 also goes through `ErrorHandler`, which is why it is JSON. With the default ErrorHandler, the body is the text `Request Entity Too Large`.
- When writing unit tests, `app.Test(req)` does not return a 413 response for a body that is too big. You get the error `body size exceeds the given limit` instead. The 413 results in the table were measured with a real server.

## Validating the query string and path parameters

**What it is for:** list pages with filters, sorting, and paging (`/products?page=2&sort=name`), or detail endpoints such as `/users/:id`.

Data from the URL is read into a struct with `c.QueryParser`, then validated with `validation.V.Struct`. Two tags work together:

- the `query` tag: sets **which URL parameter** is read into that field
- the `validate` tag: the **rules** for that field

```go
type ListQuery struct {
	Page    int    `query:"page" json:"page" validate:"omitempty,min=1"`
	PerPage int    `query:"per_page" json:"per_page" validate:"omitempty,min=1,max=100"`
	Sort    string `query:"sort" json:"sort" validate:"omitempty,oneof=name created_at -created_at"`
}

func ListProducts(c *fiber.Ctx) error {
	var q ListQuery
	if err := c.QueryParser(&q); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "invalid query")
	}
	if err := validation.V.Struct(q); err != nil {
		return err // ErrorHandler replies with 422
	}
	return c.JSON(q)
}
```

For example `/products?page=2&per_page=20&sort=-created_at`: `page` goes into `Page`, `per_page` into `PerPage`, and `sort` into `Sort`. Then each one is checked with the rules in `validate`.

The `json` tag is added too, so the field name in error messages matches the parameter name. `JSONTagName` reads the `json` tag, not `query`. Without a `json` tag, the error comes out as `{"PerPage":"PerPage harus 100 atau kurang"}`.

Test results (with the `ErrorHandler` from the previous section):

| URL | Status | Response |
| --- | --- | --- |
| `?page=2&per_page=20&sort=-created_at` | 200 | `{"page":2,"per_page":20,"sort":"-created_at"}` |
| no query | 200 | `{"page":0,"per_page":0,"sort":""}` |
| `?page=0&per_page=500&sort=price` | 422 | `per_page harus 100 atau kurang`, `sort harus berupa salah satu dari [name created_at -created_at]` |
| `?page=abc` | 400 | `invalid query` (`abc` can't be turned into a number; not a validation error) |

`page=0` passes because of `omitempty`: the number `0` counts as empty. The error from `QueryParser` for `page=abc` is `failed to decode: schema: error converting value for "page"`.

For just one path parameter (for example `id` in `/users/:id`), you don't need a struct. Read it with `c.Params`, then check it with `validation.V.Var`:

```go
func GetUser(c *fiber.Ctx) error {
	id := c.Params("id")
	if err := validation.V.Var(id, "required,uuid4"); err != nil {
		return fiber.NewError(fiber.StatusNotFound, "user not found")
	}

	// continue to the service
	return c.JSON(fiber.Map{"id": id})
}
```

If the ID is a number (for example `/orders/:id`), use `c.ParamsInt`. It turns the text into an `int` and returns an error if it isn't a number. `0` and negative numbers still pass, so check them yourself:

```go
func GetOrder(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return fiber.NewError(fiber.StatusNotFound, "order not found")
	}

	// continue to the service
	return c.JSON(fiber.Map{"id": id})
}
```

| URL | Status | Response |
| --- | --- | --- |
| `/users/0b8f6c1e-3b5a-4c2d-9e7f-1a2b3c4d5e6f` | 200 | `{"id":"0b8f6c1e-3b5a-4c2d-9e7f-1a2b3c4d5e6f"}` |
| `/users/123` | 404 | `{"message":"user not found"}` |
| `/orders/42` | 200 | `{"id":42}` |
| `/orders/abc` | 404 | `{"message":"order not found"}` (`ParamsInt` error: `failed to convert: strconv.Atoi: parsing "abc": invalid syntax`) |
| `/orders/0` | 404 | `{"message":"order not found"}` (`ParamsInt` returns `0` with no error) |

## Clean up input before validating

**What it is for:** an email typed with stray spaces or capital letters by accident, a name with extra spaces, a voucher code that must be uppercase.

The validator only **checks**, it does not change data. For example, `"  budi@example.com "` (with spaces at the front and back) fails the `email` rule because of the spaces. So clean it up before validating:

```go
req.Email = strings.ToLower(strings.TrimSpace(req.Email))
req.Name = strings.TrimSpace(req.Name)
```

In Fiber, reading the body (`BodyParser`) and validating (`V.Struct`) are two separate steps. So there is a gap to clean up the input in between. To avoid forgetting it in some handler, put the code above in a `Normalize()` method on the request struct, and have `BindJSON` call it. Add three lines to `validation/fiber.go`:

```go
func BindJSON(c *fiber.Ctx, out any) error {
	if err := c.BodyParser(out); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "invalid body")
	}
	if n, ok := out.(interface{ Normalize() }); ok {
		n.Normalize() // clean up the input first, then validate
	}
	return V.Struct(out)
}
```

```go
type CreateUserRequest struct {
	Name  string `json:"name" validate:"required,max=100"`
	Email string `json:"email" validate:"required,email"`
}

// Normalize uses a pointer receiver, so its changes are kept in req.
func (r *CreateUserRequest) Normalize() {
	r.Email = strings.ToLower(strings.TrimSpace(r.Email))
	r.Name = strings.TrimSpace(r.Name)
}
```

Test results with `{"name":"  Budi ","email":"  Budi@Example.com "}`:

| Way | Status | Result |
| --- | --- | --- |
| `BodyParser` then straight to `V.Struct` | 422 | `email harus berupa alamat email yang valid` |
| `validation.BindJSON` with `Normalize` | 201 | `req` holds `Name: "Budi"`, `Email: "budi@example.com"` |

- This works because `BindJSON` gets the same pointer (`&req`). So `Normalize` changes the handler's `req`.
- Structs without a `Normalize` method are validated as usual.

## Keep request structs separate from database models

**What it is for:** create and update endpoints for the same data, for example `POST /users` and `PATCH /users/:id`.

```go
type CreateUserRequest struct { /* json + validate tags */ }
type UpdateUserRequest struct { /* pointer fields, omitempty */ }
type User struct { /* gorm/db tags */ }
```

The reasons:

- **Create and update rules usually differ.** On create, many fields are required. On update, the user may send only some fields (which is why pointers and `omitempty` are used).
- **Tags don't get mixed.** Validation tags (`json`, `validate`) live on the request struct, database tags (`gorm`, `db`) live on the model. Each one is easier to read.

**In short:** create one validation package, read the body with `validation.BindJSON(c, &req)`, set `ErrorHandler` in `fiber.Config`, write the rules in the `validate` tag, clean up input with `Normalize()`, then reply with 400 for a broken body and 422 for failed validation.
