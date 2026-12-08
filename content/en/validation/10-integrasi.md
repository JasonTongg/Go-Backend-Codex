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

Gin already uses validator v10 inside. The difference is that the tag name is **`binding`**, not `validate`.

```go
type LoginRequest struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8"`
}

func Login(c *gin.Context) {
	var req LoginRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": validation.Errors(err)})
		return
	}
}
```

Things to know:

- **Use `ShouldBind...`, not `Bind...`.** `ShouldBindJSON` returns an error and you decide the reply. `BindJSON` (without "Should") replies with 400 on its own and is hard to customize.
- **The error from `ShouldBindJSON` can be one of two things:** an error because the JSON is broken, **or** `ValidationErrors` because validation failed. `errors.As` can tell them apart (see the Error Handling chapter).
- **Registering your own rules on Gin's validator:** get the validator through `binding.Validator.Engine()`, then register as usual:

```go
if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
	v.RegisterValidation("username", validation.ValidUsername)
	v.RegisterTagNameFunc(validation.JSONTagName)
}
```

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

Data from the URL (for example `/products?page=2&sort=name`) can also be read into a struct. Two tags work together:

- the `form` tag (Gin) or `query` tag (Echo): sets **which URL parameter** is read into that field
- the `validate` or `binding` tag: the **rules** for that field

```go
type ListQuery struct {
	Page    int    `form:"page" binding:"omitempty,min=1"`
	PerPage int    `form:"per_page" binding:"omitempty,min=1,max=100"`
	Sort    string `form:"sort" binding:"omitempty,oneof=name created_at -created_at"`
}
```

For example `/products?page=2&per_page=20&sort=-created_at`: `page` goes into `Page`, `per_page` into `PerPage`, and `sort` into `Sort`. Then each one is checked with the rules in `binding`.

For just one path parameter (for example `id` in `/users/{id}`), you don't need a struct. `validate.Var(id, "required,uuid4")` is enough.

## Clean up input before validating

The validator only **checks**, it does not change data. For example, `"  budi@example.com "` (with spaces at the front and back) fails the `email` rule because of the spaces. So clean it up before validating:

```go
req.Email = strings.ToLower(strings.TrimSpace(req.Email))
req.Name = strings.TrimSpace(req.Name)
```

This code can go in a `Normalize()` method on the request struct, called before `validate.Struct`.

## Keep request structs separate from database models

```go
type CreateUserRequest struct { /* json + validate tags */ }
type UpdateUserRequest struct { /* pointer fields, omitempty */ }
type User struct { /* gorm/db tags */ }
```

The reasons:

- **Create and update rules usually differ.** On create, many fields are required. On update, the user may send only some fields (which is why pointers and `omitempty` are used).
- **Tags don't get mixed.** Validation tags (`json`, `validate`) live on the request struct, database tags (`gorm`, `db`) live on the model. Each one is easier to read.

**In short:** create one validation package, use it in every handler, clean up input first, then reply with 400 for broken JSON and 422 for failed validation.
