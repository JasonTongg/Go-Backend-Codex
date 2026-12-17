This chapter shows how to plug the validator into a real application, both with Go's built-in `net/http` and with the Gin, Echo, and Fiber frameworks.

The pattern is the same in every framework:

```text
read the JSON body → validate → failed? reply with the list of errors per field
                              → passed? continue to the service
```

## Put the setup in one package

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

- `ValidUsername` and `JSONTagName` are written as normal functions (not inside `init()`), and start with a capital letter so other packages can use them. For example, Gin below.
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

## net/http (built into Go)

```go
type CreateUserRequest struct {
	Name     string `json:"name" validate:"required,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

func (h *Handler) CreateUser(w http.ResponseWriter, r *http.Request) {
	var req CreateUserRequest

	dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<20))
	dec.DisallowUnknownFields()
	if err := dec.Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"message": "invalid body"})
		return
	}

	if err := validation.V.StructCtx(r.Context(), req); err != nil {
		writeJSON(w, http.StatusUnprocessableEntity, map[string]any{
			"message": "validation failed",
			"errors":  validation.Errors(err),
		})
		return
	}

	// continue to the service
}
```

The steps in this handler:

1. **Read the JSON body** into the `req` struct. Two extra safeguards:
   - `http.MaxBytesReader(w, r.Body, 1<<20)` limits the body to at most 1 MB (`1<<20` = 1,048,576 bytes), so the server is not flooded by a huge body.
   - `dec.DisallowUnknownFields()` rejects JSON that contains fields not in the struct.
2. If the JSON is broken, reply with **400**.
3. **Validate** with `StructCtx`. If it fails, reply with **422** and the list of errors from `validation.Errors`.
4. If it passes, continue to the service.

To avoid rewriting steps 1 and 3 in every handler, you can wrap them in a generic helper. `[T any]` means this function works for any request struct:

```go
func DecodeAndValidate[T any](r *http.Request) (T, error) {
	var v T
	if err := json.NewDecoder(r.Body).Decode(&v); err != nil {
		return v, err
	}
	return v, validation.V.StructCtx(r.Context(), v)
}
```

## Gin

Gin already uses validator v10 inside. There are two differences from the previous section:

- The tag name is **`binding`**, not `validate`.
- `c.ShouldBindJSON(&req)` reads the JSON body **and** validates it right away. There is no separate `validate.Struct` step.

```go
type LoginRequest struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8"`
}

func Login(c *gin.Context) {
	var req LoginRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "invalid body"})
			return
		}
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": validation.Errors(err)})
		return
	}

	// continue to the service
}
```

Things to know:

- **Use `ShouldBind...`, not `Bind...`.** `ShouldBindJSON` returns an error and you decide the reply. `BindJSON` (without "Should") calls `c.AbortWithError(400, err)` right away, so the 400 status is locked in. If you call `c.JSON(422, ...)` after that, the status stays 400 and Gin prints `[WARNING] Headers were already written. Wanted to override status code 400 with 422`.
- **The error from `ShouldBindJSON` can be one of two things:** an error because the JSON is broken (for example `unexpected EOF`, or `EOF` for an empty body), **or** `validator.ValidationErrors` because validation failed. `errors.As` tells them apart: reply 400 to the first and 422 to the second (see the Error Handling chapter).
- **Gin does not reject unknown fields.** `{"email":"jo@mail.com","password":"rahasia123","role":"admin"}` still passes. To reject them like `DisallowUnknownFields` in `net/http`, set `binding.EnableDecoderDisallowUnknownFields = true` once in `main`. The setting applies to every `ShouldBindJSON`.
- **Gin does not limit the body size.** If you need it, set `c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, 1<<20)` before `ShouldBindJSON`. A body that is too large becomes a normal JSON error (400).

### Gin's validator is not `validation.V`

Gin creates its **own** validator (`validator.New()` then `SetTagName("binding")`). That validator knows nothing about the settings in the `validation` package: no JSON names, no `username` rule, no `password` alias, no translations.

For example, the `Login` handler above with `{"email":"jo@","password":"abc"}` replies 422 like this:

```json
{
  "errors": {
    "Email": "Key: 'LoginRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag",
    "Password": "Key: 'LoginRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag"
  }
}
```

The field name is `Email` (not `email`) and the message is technical. `validation.Errors` does translate, but the translated sentences are only registered on `validation.V`, while this error was made by Gin's validator.

There are three ways to use your own setup in Gin:

| Way | Tag on the struct | Your own rules & aliases | Translated messages |
| --- | --- | --- | --- |
| 1. Register on Gin's validator | `binding` | must be registered again | no (technical messages) |
| 2. Change the tag name of Gin's validator | `validate` | must be registered again | no (technical messages) |
| 3. Plug `validation.V` into Gin | `validate` | all included | yes |

**Way 1: register on Gin's validator.** Get the validator through `binding.Validator.Engine()`, then register as usual:

```go
if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
	v.RegisterValidation("username", validation.ValidUsername)
	v.RegisterTagNameFunc(validation.JSONTagName)
}
```

After this, the field name in errors becomes `email` and the `binding:"username"` tag works. But the message is still technical, for example `Key: 'SignupRequest.email' Error:Field validation for 'email' failed on the 'email' tag`. For translated messages you would also have to repeat every `RegisterTranslation` for this validator.

**Way 2: change the tag name.** `v.SetTagName("validate")` on the same validator makes Gin read the `validate` tag. Careful: the rules and aliases from `validation.V` are still missing here. The `CreateUserRequest` struct (which uses `validate:"password"`) **panics** on the first request: `Undefined validation function 'password' on field 'Password'`. With `gin.Default()`, the Recovery middleware turns it into a 500.

**Set it up once at program start.** Ways 1 and 2 must run in `main` before the first request. The validator caches each struct. Once a struct has been validated, `RegisterTagNameFunc` and `SetTagName` called afterwards do not apply to that struct (tested: the field name stays `Email`).

### Way 3 (recommended): use `validation.V` in Gin

Gin calls the validator through the `binding.Validator` variable, whose type is the `binding.StructValidator` interface with two methods: `ValidateStruct(any) error` and `Engine() any`. You just need a small struct that passes those calls on to `validation.V`. Save it as `validation/gin.go`:

```go
package validation

import "reflect"

// GinValidator makes Gin's ShouldBind... use V:
// the validate tag, your own rules, aliases, and translations from this package.
type GinValidator struct{}

func (GinValidator) ValidateStruct(obj any) error {
	if reflect.Indirect(reflect.ValueOf(obj)).Kind() != reflect.Struct {
		return nil // map or array: not validated
	}
	return V.Struct(obj)
}

func (GinValidator) Engine() any { return V }
```

- Gin calls `ValidateStruct` after reading the JSON. It only does `V.Struct(obj)`, so the result is exactly the same as calling `validation.V.Struct` yourself.
- The rule from Gin's interface: if what is bound is not a struct (for example `map[string]any`), validation is skipped and the result is `nil`. That's why there is a `reflect` check at the start.
- `Engine()` returns `V`. Other code that calls `binding.Validator.Engine()` (way 1) now registers on `V` too.

Then plug it in, in `main`, **before** creating the routes:

```go
func main() {
	binding.Validator = validation.GinValidator{}     // ShouldBind... uses validation.V
	binding.EnableDecoderDisallowUnknownFields = true // reject unknown fields

	router := gin.Default()
	router.POST("/users", CreateUser)
	router.Run(":8080")
}
```

Now request structs use the `validate` tag, the same as with `net/http`:

```go
type CreateUserRequest struct {
	Name     string `json:"name" validate:"required,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

func CreateUser(c *gin.Context) {
	var req CreateUserRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "invalid body"})
			return
		}
		c.JSON(http.StatusUnprocessableEntity, gin.H{
			"message": "validation failed",
			"errors":  validation.Errors(err),
		})
		return
	}

	// continue to the service
	c.Status(http.StatusCreated)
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

The field names follow the `json` tag, the `password` rule is known, and the messages are in Indonesian.

**Gotcha:** once `binding.Validator` is replaced, `binding:"..."` tags are **ignored**. The `LoginRequest` struct at the start of this section would let `{"email":"jo@","password":"abc"}` through with no error. So change every `binding` tag to `validate`.

## Echo

Echo does not ship its own validator. You plug one in through the `echo.Validator` interface, which just means creating a struct with a `Validate` method:

```go
type EchoValidator struct{ v *validator.Validate }

func (ev *EchoValidator) Validate(i interface{}) error {
	return ev.v.Struct(i)
}

e := echo.New()
e.Validator = &EchoValidator{v: validation.V}

func Create(c echo.Context) error {
	var req CreateUserRequest
	if err := c.Bind(&req); err != nil {
		return echo.NewHTTPError(http.StatusBadRequest, "invalid body")
	}
	if err := c.Validate(&req); err != nil {
		return c.JSON(http.StatusUnprocessableEntity, map[string]any{"errors": validation.Errors(err)})
	}
	return c.NoContent(http.StatusCreated)
}
```

Once it is set on `e.Validator`, you can call `c.Validate(&req)` in any handler.

## Fiber

Same as `net/http`: read the body first (`BodyParser`), then call the validator yourself.

```go
func Create(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"message": "invalid body"})
	}
	if err := validation.V.Struct(req); err != nil {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{"errors": validation.Errors(err)})
	}
	return c.SendStatus(fiber.StatusCreated)
}
```

## Validating the query string and path parameters

Data from the URL (for example `/products?page=2&sort=name`) can also be read into a struct with `c.ShouldBindQuery`. Two tags work together:

- the `form` tag: sets **which URL parameter** is read into that field
- the `validate` tag (because `GinValidator` is plugged in; without it the tag is `binding`): the **rules** for that field

```go
type ListQuery struct {
	Page    int    `form:"page" json:"page" validate:"omitempty,min=1"`
	PerPage int    `form:"per_page" json:"per_page" validate:"omitempty,min=1,max=100"`
	Sort    string `form:"sort" json:"sort" validate:"omitempty,oneof=name created_at -created_at"`
}

func ListProducts(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "invalid query"})
			return
		}
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": validation.Errors(err)})
		return
	}
	c.JSON(http.StatusOK, q)
}
```

For example `/products?page=2&per_page=20&sort=-created_at`: `page` goes into `Page`, `per_page` into `PerPage`, and `sort` into `Sort`. Then each one is checked with the rules in `validate`.

The `json` tag is added too, so the field name in error messages matches the parameter name. `JSONTagName` reads the `json` tag, not `form`. Without a `json` tag, the error comes out as `PerPage`.

Test results:

| URL | Status | Response |
| --- | --- | --- |
| `?page=2&per_page=20&sort=-created_at` | 200 | `{"page":2,"per_page":20,"sort":"-created_at"}` |
| `?page=0&per_page=500&sort=price` | 422 | `per_page harus 100 atau kurang`, `sort harus berupa salah satu dari [name created_at -created_at]` |
| `?page=abc` | 400 | `invalid query` (`abc` can't be turned into a number; not a validation error) |

`page=0` passes because of `omitempty`: the number `0` counts as empty.

For just one path parameter (for example `id` in `/users/:id`), you don't need a struct. Read it with `c.Param`, then check it with `validation.V.Var`:

```go
func GetUser(c *gin.Context) {
	id := c.Param("id")
	if err := validation.V.Var(id, "required,uuid4"); err != nil {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}

	// continue to the service
}
```

## Clean up input before validating

The validator only **checks**, it does not change data. For example, `"  budi@example.com "` (with spaces at the front and back) fails the `email` rule because of the spaces. So clean it up before validating:

```go
req.Email = strings.ToLower(strings.TrimSpace(req.Email))
req.Name = strings.TrimSpace(req.Name)
```

Gin has a problem here: `ShouldBindJSON` reads **and** validates in one go, so there is no gap to clean up the input in between. With the plain `GinValidator`, `{"email":"  budi@example.com "}` fails right away with `email harus berupa alamat email yang valid`.

The fix: put the code above in a `Normalize()` method on the request struct, and have `GinValidator` call it before validating. Add three lines to `validation/gin.go`:

```go
func (GinValidator) ValidateStruct(obj any) error {
	if reflect.Indirect(reflect.ValueOf(obj)).Kind() != reflect.Struct {
		return nil // map or array: not validated
	}
	if n, ok := obj.(interface{ Normalize() }); ok {
		n.Normalize() // clean up the input first, then validate
	}
	return V.Struct(obj)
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

Now `{"name":"  Budi ","email":"  Budi@Example.com "}` passes validation, and `req` holds `Name: "Budi"`, `Email: "budi@example.com"`.

- This works because Gin passes the same pointer (`&req`) to `ValidateStruct`. So `Normalize` changes the handler's `req`.
- Structs without a `Normalize` method are validated as usual.

## Keep request structs separate from database models

```go
type CreateUserRequest struct { /* json + validate tags */ }
type UpdateUserRequest struct { /* pointer fields, omitempty */ }
type User struct { /* gorm/db tags */ }
```

The reasons:

- **Create and update rules usually differ.** On create, many fields are required. On update, the user may send only some fields (which is why pointers and `omitempty` are used).
- **Tags don't get mixed.** Validation tags (`json`, `validate`) live on the request struct, database tags (`gorm`, `db`) live on the model. Each one is easier to read.

**In short:** create one validation package, plug it into Gin with `binding.Validator = validation.GinValidator{}`, write the rules in the `validate` tag, clean up input with `Normalize()`, then reply with 400 for broken JSON and 422 for failed validation.
