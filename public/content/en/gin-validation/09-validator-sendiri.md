By default, `ShouldBind...` in Gin uses Gin's own validator with the `binding` tag. This chapter shows how to **replace** that validator with your own `*validator.Validate`: one object shared by handlers and services, with the `validate` tag. It also covers the `SetTagName` shortcut, its traps, and when the replacement is not needed at all.

Versions used: Gin v1.12.0 with validator v10.30.1. Every fact about the built-in validator below comes from Gin's source (`binding/binding.go` and `binding/default_validator.go`) and was checked with real requests.

The response shapes are the same as in the other chapters: **422** `{"errors": {...}}` through `FieldErrors` from the [Error Handling](#gin-validation--error-handling) chapter, **400** `{"message": "..."}` for a broken body. In the result tables, a 422 error is written as the field name and the rule that failed, for example `email` (`email`).

## Gin's built-in validator from the inside

**What it is for:** understanding what is actually being replaced, so you know which behaviour changes with it (tag name, validator options, how slices are validated).

Gin calls the validator through one global variable in the `binding` package:

```go
// from binding/binding.go (Gin v1.12.0)
var Validator StructValidator = &defaultValidator{}

func validate(obj any) error {
	if Validator == nil {
		return nil
	}
	return Validator.ValidateStruct(obj)
}
```

Every `ShouldBindJSON`, `ShouldBindQuery`, `ShouldBindUri` and friends calls `validate(obj)` after the data is read into the struct. What `defaultValidator` does (from `binding/default_validator.go`):

| Item | Built-in behaviour |
| --- | --- |
| When the validator object is created | on first use (`sync.Once`), in `ValidateStruct` or `Engine()` |
| How it is created | `validator.New()` then `SetTagName("binding")` |
| Validator options | **none**. `WithRequiredStructEnabled` is not set |
| What is validated | structs and pointers to structs |
| Slices/arrays | every element is validated, errors are collected into `binding.SliceValidationError` |
| Maps, strings, numbers | skipped, the result is `nil` |
| `Engine()` | returns the `*validator.Validate` inside |

Two consequences you notice right away:

```go
type BindingTags struct {
	Email string `json:"email" binding:"required,email"`
}

type ValidateTags struct {
	Email string `json:"email" validate:"required,email"`
}
```

**Data:** the body `{"email":"jo@"}` sent to both structs through `ShouldBindJSON`.

**Result:**

| Struct | Status | Failed field |
| --- | --- | --- |
| `BindingTags` | 422 | `email` (`email`) |
| `ValidateTags` | 200 | none. The `validate` tag is not read at all |

And with `binding.Validator = nil`, validation is off entirely: `BindingTags` with `{"email":"jo@"}` also passes with 200.

## The `binding.StructValidator` interface

**What it is for:** the requirements you must meet to plug your own validator into Gin.

```go
// from binding/binding.go (Gin v1.12.0)
type StructValidator interface {
	ValidateStruct(any) error
	Engine() any
}
```

The comments in Gin's source describe the contract:

| Method | Rule |
| --- | --- |
| `ValidateStruct(obj)` | must never panic. Struct or pointer to struct: validated. Slice/array: every element validated. Any other type: skipped, returns `nil` |
| `Engine()` | returns the validator engine behind it. Other code uses it to register rules, for example `binding.Validator.Engine().(*validator.Validate)` |

So any validator can be plugged in, as long as it is wrapped in a small struct with these two methods.

## An adapter over your own validator

**What it is for:** apps that validate data **not only** in HTTP handlers: services called from a queue worker, a scheduled job, a CLI command or a Kafka consumer. All of them use the same rules, custom rules and field names, from one validator object.

### Structs used

After the replacement, the tag is `validate`:

```go
type RegisterRequest struct {
	Name     string `json:"name" validate:"required,min=3,max=50"`
	Email    string `json:"email" validate:"required,email"`
	Age      int    `json:"age" validate:"required,gte=17,lte=120"`
	Password string `json:"password" validate:"required,min=8"`
}

// RegisterInput is used by the service. It can come from HTTP,
// a queue worker, or a CLI command.
type RegisterInput struct {
	Name  string `json:"name" validate:"required,min=3,max=50"`
	Email string `json:"email" validate:"required,email"`
	Age   int    `json:"age" validate:"required,gte=17,lte=120"`
}
```

### The `validation` package

Project layout:

```text
toko-api/
├── go.mod            module toko-api
├── main.go
└── validation/
    ├── validation.go
    └── gin.go
```

`validation/validation.go` holds the one validator of the app:

```go
package validation

import (
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

// V is the one validator of the app:
// used by handlers (through Gin) and services.
var V = newValidator()

func newValidator() *validator.Validate {
	v := validator.New(validator.WithRequiredStructEnabled())
	v.RegisterTagNameFunc(jsonName) // field name in errors = JSON name
	return v
}

func jsonName(f reflect.StructField) string {
	for _, key := range []string{"json", "form", "uri", "header"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return ""
}
```

- The default tag name of `validator.New()` is `validate`, so no `SetTagName` is needed.
- `WithRequiredStructEnabled()` can be set because we call `validator.New` ourselves. Gin's built-in validator does not use it (see the table below).
- Custom rules (`RegisterValidation`), aliases and translations are registered on `V` here too, before the first request.

`validation/gin.go` holds the adapter:

```go
package validation

import (
	"reflect"

	"github.com/gin-gonic/gin/binding"
)

// GinValidator makes ShouldBind... use V (validate tag).
// Install once: binding.Validator = validation.GinValidator{}
type GinValidator struct{}

// make sure GinValidator satisfies Gin's interface
var _ binding.StructValidator = GinValidator{}

func (g GinValidator) ValidateStruct(obj any) error {
	rv := reflect.Indirect(reflect.ValueOf(obj))
	switch rv.Kind() {
	case reflect.Struct:
		return V.Struct(obj)
	case reflect.Slice, reflect.Array:
		// same as Gin: every element is checked
		var errs binding.SliceValidationError
		for i := range rv.Len() {
			if err := g.ValidateStruct(rv.Index(i).Interface()); err != nil {
				errs = append(errs, err)
			}
		}
		if len(errs) > 0 {
			return errs
		}
	}
	return nil // map, string, number: not validated
}

func (GinValidator) Engine() any { return V }
```

- `reflect.Indirect` opens pointers, so `&req` and `req` both reach `case reflect.Struct`. A `nil` pointer becomes an empty value and falls through to `return nil`, so there is no panic.
- The slice part copies Gin, so the behaviour of `ShouldBindJSON(&[]Item{})` does not change.
- `Engine()` returns `V`. Code that calls `binding.Validator.Engine()` after the replacement registers on `V` automatically.

### Install it in `main`, then use it in handlers and services

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"

	"toko-api/validation"
)

type UserService struct{}

var ErrEmailTaken = errors.New("email already registered")

func (s *UserService) Register(ctx context.Context, in RegisterInput) error {
	// the same validator as the handler
	if err := validation.V.StructCtx(ctx, in); err != nil {
		return err
	}
	if in.Email == "budi@mail.com" {
		return ErrEmailTaken
	}
	return nil // save to the database
}

func registerHandler(svc *UserService) gin.HandlerFunc {
	return func(c *gin.Context) {
		var req RegisterRequest
		if err := c.ShouldBindJSON(&req); err != nil {
			if errs := FieldErrors(err); errs != nil {
				c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
				return
			}
			c.JSON(http.StatusBadRequest, gin.H{"message": "invalid JSON body"})
			return
		}

		in := RegisterInput{Name: req.Name, Email: req.Email, Age: req.Age}
		err := svc.Register(c.Request.Context(), in)
		switch {
		case errors.Is(err, ErrEmailTaken):
			c.JSON(http.StatusConflict, gin.H{"message": err.Error()})
		case FieldErrors(err) != nil:
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": FieldErrors(err)})
		case err != nil:
			c.JSON(http.StatusInternalServerError, gin.H{"message": "internal server error"})
		default:
			c.JSON(http.StatusCreated, gin.H{"message": "registered"})
		}
	}
}

func newRouter() *gin.Engine {
	router := gin.New()
	router.POST("/register", registerHandler(&UserService{}))
	return router
}

func main() {
	binding.Validator = validation.GinValidator{} // before the router is built

	log.Fatal(newRouter().Run(":8080"))
}
```

`FieldErrors` from the [Error Handling](#gin-validation--error-handling) chapter needs no change. It only reads `validator.ValidationErrors`, and that error type is exactly the same whether Gin's validator or `V` created it.

**Data:**

| Body to `POST /register` |
| --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"abc"}` |
| `{"name":"Budi","email":"budi@mail.com","age":25,"password":"rahasia123"}` |
| `{"name":"Sari","email":"sari@mail.com","age":22,"password":"rahasia123"}` |
| `{"name":` |

**Result** (real binary + curl):

| Body | Status | Response / failed field |
| --- | --- | --- |
| Jo, `jo@`, 15, `abc` | 422 | `name` (`min`), `email` (`email`), `age` (`gte`), `password` (`min`) |
| Budi, `budi@mail.com` | 409 | `{"message":"email already registered"}` |
| Sari, `sari@mail.com` | 201 | `{"message":"registered"}` |
| `{"name":` | 400 | `{"message":"invalid JSON body"}` |

### Calling the service without HTTP

A queue worker calls the same service, without Gin:

```go
err := svc.Register(ctx, RegisterInput{Name: "Jo", Email: "x"})
if errs := FieldErrors(err); errs != nil {
	log.Printf("queue message rejected: %v", errs)
}
```

**Result:** `errs` contains `name` (`min`), `email` (`email`), `age` (`required`). The keys are JSON names, the same as in the HTTP response, because both use `V` with the same `RegisterTagNameFunc`.

### What changes after the replacement

| Item | Gin's built-in validator | `GinValidator` over `V` |
| --- | --- | --- |
| Tag that is read | `binding` | `validate` |
| `BindingTags` with `{"email":"jo@"}` | 422 `email` (`email`) | **200, passes** (the `binding` tag is ignored) |
| `ValidateTags` with `{"email":"jo@"}` | 200, passes | 422 `email` (`email`) |
| `binding.Validator.Engine()` | Gin's validator | `V` |
| `required` on a struct field (`Address Address`) with `{}` | ignored, the fields inside are still checked: `address.city` (`required`), `address.zip_code` (`required`) | `address` (`required`) |
| Usable by services without Gin | through `Engine()`, `binding` tag | yes, `validation.V` directly |

The structs for the `required`-on-a-struct row (in the built-in column the tag is `binding` with the same content):

```go
type Address struct {
	City    string `json:"city" validate:"required"`
	ZipCode string `json:"zip_code" validate:"required,numeric,len=5"`
}

type WithAddress struct {
	Address Address `json:"address" validate:"required"`
}
```

That row comes from `V` using `WithRequiredStructEnabled()`. The details of `required` on nested structs are in the [Slices, Maps & Nested Structs](#gin-validation--nested) chapter.

Setup that registers through `binding.Validator.Engine()`, namely `SetupValidator` (the [Error Handling](#gin-validation--error-handling) and [Custom Rules](#gin-validation--custom) chapters) and `SetupTranslator` (the [Error Messages & Translation](#gin-validation--terjemahan) chapter), keeps working **as long as it is called after** `binding.Validator` is replaced. Because `Engine()` now returns `V`, all rules, aliases and translations go into `V`. Tested: `RegisterDefaultTranslations` through `Engine()` after the replacement gives `email harus berupa alamat email yang valid` for `ValidateTags`. The order in `main` becomes:

```go
binding.Validator = validation.GinValidator{} // 1. replace first
SetupValidator()                              // 2. custom rules → V
if err := SetupTranslator(); err != nil {     // 3. translations → V
	log.Fatal(err)
}
```

Remember: the struct tag is now `validate`, so `binding:"required,username"` from the Custom Rules chapter is written `validate:"required,username"`.

### Traps

**1. Forgetting to change `binding` tags.** After the replacement, old structs that still use `binding:"..."` let all data through without errors (table above). There is no warning. Search the project for `binding:"` and change it to `validate:"`.

**2. Rules registered on the old validator are lost.** If some code registers rules through `binding.Validator.Engine()` **before** the replacement, those rules go into Gin's validator, not `V`:

```go
gv := binding.Validator.Engine().(*validator.Validate)
// validUsername: from the Custom Rules chapter
gv.RegisterValidation("username", validUsername) // goes into Gin's validator

binding.Validator = validation.GinValidator{} // from now on V is used
```

A struct with `validate:"required,username"` then panics on the first request:

```text
panic: Undefined validation function 'username' on field 'Username'
```

With `gin.New()` and no Recovery, this panic kills the request. With `gin.Default()` (which has the Recovery middleware), the client gets a **500** with no body. Register every rule directly on `validation.V`, or replace `binding.Validator` first thing in `main`.

**3. Order of `RegisterTagNameFunc`.** The same goes for field names. If `RegisterTagNameFunc` was only ever called on Gin's validator (before the replacement) and `V` does not call it itself, errors go back to Go names: `ValidateTags` with `{"email":"jo@"}` gives the key `Email`, not `email`. That is why `newValidator()` above calls `RegisterTagNameFunc` itself.

**4. A top-level array body.** `ShouldBindJSON(&items)` with `items []Item` (`Item{ProductID string; Qty int}` with the tags `validate:"required"` and `validate:"gte=1,lte=100"`) produces a `binding.SliceValidationError`, with both the built-in validator and the adapter above. That type is not `validator.ValidationErrors`, so `FieldErrors` returns `nil` and the handler answers 400, although the problem is validation:

| Body | Status | `err.Error()` |
| --- | --- | --- |
| `[{"product_id":"P-1","qty":0},{"qty":2}]` | 400 | `[0]: Key: 'Item.qty' Error:Field validation for 'qty' failed on the 'gte' tag`<br>`[1]: Key: 'Item.product_id' Error:Field validation for 'product_id' failed on the 'required' tag` |

Wrap the array in a struct, for example `CreateOrderRequest{Items []Item}` with `validate:"required,min=1,max=50,dive"`. The result is a normal `ValidationErrors` with keys like `items[0].qty` (see the [Slices, Maps & Nested Structs](#gin-validation--nested) chapter).

## `SetTagName`: the shortcut and its traps

**What it is for:** projects that want to write `validate` tags (for example because the structs are shared with non-Gin code) but don't want to write an adapter.

Gin's validator can be told to read another tag:

```go
v := binding.Validator.Engine().(*validator.Validate)
v.SetTagName("validate")
```

Called in `main` before the first request, this works: `ValidateTags` with `{"email":"jo@"}` gives 422 `email` (`email`). But there are some traps:

**1. Called too late = no effect on structs already validated.** The validator caches the rules of each struct. Test result, in order within one process:

| Step | Request | Result |
| --- | --- | --- |
| 1 | `ValidateTags` with `{"email":"jo@"}` (tag still `binding`) | 200, passes |
| 2 | `v.SetTagName("validate")` | |
| 3 | `ValidateTags` again, same body | **200, still passes** (cached from step 1) |
| 4 | a new struct `ValidateTags2` (same contents) | 422 `email` (`email`) |
| 5 | `BindingTags` with `{"email":"jo@"}` | 200, passes (the `binding` tag is now ignored) |

**2. One validator reads only one tag name.** Some structs cannot use `binding` while others use `validate`. The ones that don't match pass unchecked (step 5).

**3. The options are still Gin's.** `SetTagName` cannot add `WithRequiredStructEnabled`, because options can only be set at `validator.New(...)`, and that object is created by Gin.

**4. Don't call it while the server is serving requests.** The validator's documentation says setup functions like this are not safe to call concurrently with validation.

`SetTagName` also works the other way: `V.SetTagName("binding")` on your own validator (in `newValidator`, before it is used), so old structs with `binding` tags keep working after installing the adapter. Tested: `BindingTags` with `{"email":"jo@"}` is back to 422 `email` (`email`), and `ValidateTags` passes. The consequence: structs in services must also use the `binding` tag.

## Another option: sharing Gin's validator with services

**What it is for:** you want one validator for handlers and services, but don't want to replace anything in Gin.

Gin's validator can be taken and used directly by services:

```go
var V = binding.Validator.Engine().(*validator.Validate)
```

Service structs then use the `binding` tag:

```go
type In struct {
	Email string `json:"email" binding:"required,email"`
}
```

Tested: `V.Struct(In{Email: "x"})` gives `email` (`email`) through `FieldErrors`, with the JSON name from the `RegisterTagNameFunc` installed on Gin's validator. The downsides: a `binding` tag in the service package feels "leaked" from Gin, and the `WithRequiredStructEnabled` option still cannot be set.

## When to replace, and when not

**What it is for:** choosing the simplest approach for the project at hand.

| Approach | Tag | Own options | Used by services | Effort |
| --- | --- | --- | --- | --- |
| A. Gin's built-in validator (default) | `binding` | no | through `Engine()` | none |
| B. Share Gin's validator with services | `binding` | no | yes | 1 line |
| C. `SetTagName("validate")` on Gin's validator | `validate` | no | through `Engine()` | 1 line, cache trap |
| D. `GinValidator` over your own `V` | `validate` | yes | yes, directly | 2 small files |

| Situation | Choice |
| --- | --- |
| Validation only in handlers, built-in rules are enough | A |
| Need custom rules and translations, still only in handlers | A, register through `Engine()` (the [Custom Rules](#gin-validation--custom) and [Error Messages & Translation](#gin-validation--terjemahan) chapters) |
| Services validate too (worker, CLI, consumer) | D, or B if the `binding` tag doesn't bother you |
| Need `WithRequiredStructEnabled` or another validator option | D |
| Request structs are shared with other packages that already use the `validate` tag | D |
| A large project with hundreds of `binding` tags | A or B. Changing every tag risks missing a struct that then silently goes unvalidated |

**In short:** if validation only happens in handlers, keep Gin's built-in validator and the `binding` tag. If services also need validation or you need your own options, create `validation.V`, wrap it in `GinValidator`, install `binding.Validator = validation.GinValidator{}` first thing in `main`, register every rule directly on `V`, and change every `binding` tag to `validate`.
