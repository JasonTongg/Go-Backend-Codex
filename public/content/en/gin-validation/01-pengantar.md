**Validation** means checking user data **before** using it. For example: the name must not be empty, the email must look like an email, the age must be at least 17. If the data is wrong, the request is rejected right at the start, so the code after it (saving to the database, sending an email, and so on) does not have to worry about strange data.

Gin already ships with its own validator. Inside the package `github.com/gin-gonic/gin/binding`, the library `github.com/go-playground/validator/v10` is already wired in. So in Gin you only need two things:

1. Write the rules in the **`binding`** tag next to each struct field.
2. Call **`c.ShouldBindJSON(&req)`**. This method reads the JSON body **and** validates it in one go.

Versions used throughout this collection:

| Component | Version |
| --- | --- |
| Gin (`github.com/gin-gonic/gin`) | v1.12.0 |
| validator (`github.com/go-playground/validator/v10`) | v10.30.1, installed together with Gin |
| Go | 1.25 or newer (the minimum for Gin v1.12.0) |

## Setup

**What it is for:** starting a new API project with Gin, or adding validation to an existing Gin project. There is no separate validation library to install.

```bash
mkdir belajar-gin-validation && cd belajar-gin-validation
go mod init belajar-gin-validation
go get github.com/gin-gonic/gin@v1.12.0
```

The validator is downloaded as a dependency of Gin. Check its version:

```bash
go list -m github.com/go-playground/validator/v10
```

```text
github.com/go-playground/validator/v10 v10.30.1
```

You only need to import the validator package yourself when your code uses its types, for example `validator.ValidationErrors` to read errors. After adding the import, run `go mod tidy` so `go.mod` stays tidy.

## Structs used

**What it is for:** the same examples are used in every chapter, so you do not have to learn a new struct each time you move to another chapter.

```go
// account sign-up: used in almost every chapter
type RegisterRequest struct {
	Name     string `json:"name"     binding:"required,min=3,max=100"`
	Email    string `json:"email"    binding:"required,email"`
	Age      int    `json:"age"      binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

// address: used in the Slices, Maps & Nested Structs chapter
type Address struct {
	City    string `json:"city"     binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

// an order with several items
type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty"        binding:"gte=1,lte=100"`
}
```

Every field has two tags:

- **`json:"..."`**: the field name in the JSON body sent by the client.
- **`binding:"..."`**: the validation rules, separated by commas. **All** rules must pass.

Meaning of the rules in `RegisterRequest`:

| Field | Rules | Meaning |
| --- | --- | --- |
| `Name` | `required,min=3,max=100` | required, 3 to 100 characters |
| `Email` | `required,email` | required, must be an email |
| `Age` | `gte=17,lte=120` | a number from 17 to 120 (`gte` = greater than or equal, `lte` = less than or equal) |
| `Password` | `required,min=8` | required, at least 8 characters |

`dive` in `CreateOrderRequest` means "also check every item inside the slice". A field whose type is another struct (such as `Address`) is checked automatically without any tag, but the contents of slices and maps are only checked when there is `dive`. It is explained in the [Slices, Maps & Nested Structs chapter](#gin-validation--nested).

## The first handler

**What it is for:** endpoints that receive a JSON body from the client, such as `POST /register`, `POST /login`, or `POST /orders`.

Create `main.go`:

```go
package main

import (
	"log"
	"net/http"

	"github.com/gin-gonic/gin"
)

type RegisterRequest struct {
	Name     string `json:"name"     binding:"required,min=3,max=100"`
	Email    string `json:"email"    binding:"required,email"`
	Age      int    `json:"age"      binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

func register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	// the data is valid: save it to the database, etc.
	c.JSON(http.StatusCreated, gin.H{"name": req.Name, "email": req.Email})
}

func main() {
	router := gin.Default()
	router.POST("/register", register)
	log.Fatal(router.Run(":8080"))
}
```

Run it with `go run .`, then send valid data from another terminal:

```bash
curl -X POST localhost:8080/register \
  -d '{"name":"Jason","email":"jason@mail.com","age":25,"password":"rahasia123"}'
```

```text
{"email":"jason@mail.com","name":"Jason"}
```

Status `201`. Now send data that is wrong on purpose:

```bash
curl -X POST localhost:8080/register \
  -d '{"name":"Jo","email":"jo@","age":15,"password":"123"}'
```

```text
{"error":"Key: 'RegisterRequest.Name' Error:Field validation for 'Name' failed on the 'min' tag\nKey: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag\nKey: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag\nKey: 'RegisterRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag"}
```

Status `400`. All four fields fail, and all four are reported at once.

Things to know about this handler:

- **There is no separate validation step.** `ShouldBindJSON` reads the JSON into `req`, then immediately runs the rules in the `binding` tags. If `err == nil`, the data has passed every rule.
- **`ShouldBindJSON` ignores the `Content-Type` header.** The `curl` examples above do not send `Content-Type: application/json`, and the body is still read as JSON.
- **After replying with an error, the handler must `return`.** Gin does not stop on its own. Without `return`, the code below keeps running and replies twice.

## What a failure returns

**What it is for:** deciding the API response for bad input, so the frontend knows which field to fix and can tell "the data is wrong" apart from "the request is broken".

`ShouldBindJSON` **does not reply by itself**. It only returns an `error`, and our handler decides the status and the body. The handler above sends `err.Error()` as is. The results for different bodies (measured with the handler above):

| Body sent | Status | Content of `error` |
| --- | --- | --- |
| `{"name":"Jason","email":"jason@mail.com","password":"rahasia123"}` | 400 | `Key: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag` |
| `{"name":"Jason"` | 400 | `unexpected EOF` |
| (empty) | 400 | `EOF` |
| `{"name":"Jason","age":"25"}` | 400 | `json: cannot unmarshal string into Go struct field RegisterRequest.age of type int` |

From this table:

- **The first row is a trap.** `Age` is not sent, so its value is `0`, and `0` fails `gte=17`. A field without `required` is still checked unless it uses `omitempty`. This is explained in the [Built-in Rules chapter](#gin-validation--tag-bawaan).
- **Rows 2 to 4 are not validation errors.** The body is broken, empty, or has the wrong type, so the JSON cannot be read and validation **never runs**. In the last row `email` and `password` are missing too, but only the type of `age` is reported.
- **The default message is technical.** The field name is the Go name (`Name`, not `name`), and the sentence is not suitable to show to users.

### The response shape in this collection

Every chapter uses the same response shape:

| Situation | Status | Body |
| --- | --- | --- |
| validation failed | 422 | `{"errors": {"<json field>": "<message>"}}` |
| broken or empty body | 400 | `{"message": "..."}` |
| body too large | 413 | covered in the Error Handling chapter |

To tell them apart, check whether the error is a `validator.ValidationErrors` with `errors.As`:

```go
package main

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// fieldTags: failed field → rule name.
// A temporary version; the full version with messages
// and JSON names is in the Error Handling chapter.
func fieldTags(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil // not a validation error
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		out[fe.Field()] = fe.Tag()
	}
	return out
}

func register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	c.JSON(http.StatusCreated, gin.H{"name": req.Name})
}
```

The results:

| Body sent | Status | Response |
| --- | --- | --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | 422 | `{"errors":{"Age":"gte","Email":"email","Name":"min","Password":"min"}}` |
| `{"name":"Jason"` | 400 | `{"message":"unexpected EOF"}` |
| (empty) | 400 | `{"message":"EOF"}` |

Each item in `validator.ValidationErrors` stands for one failed field. From each item you can read `fe.Field()` (the field name), `fe.Tag()` (the rule that failed), and `fe.Param()` (the rule's parameter, for example `3` from `min=3`).

The field name here is still the Go name (`Name`) and the value is still a rule name, not a sentence. The `FieldErrors` helper in the [Error Handling chapter](#gin-validation--error-handling) turns it into `{"name": "..."}` with a message users can read, and the [Error Messages & Translation chapter](#gin-validation--terjemahan) produces the messages in Indonesian or English.

## Behind the scenes: Gin's own validator

**What it is for:** understanding where the `binding` rules run. You need this when adding your own rules, changing the field names in errors, or installing translations, because all of them are registered on the same validator.

Gin keeps its validator in the variable `binding.Validator`. The default one is created in Gin's file `binding/default_validator.go`, **only once**, the first time it is used:

```go
// Gin v1.12.0 code (binding/default_validator.go)
func (v *defaultValidator) lazyinit() {
	v.once.Do(func() {
		v.validate = validator.New()
		v.validate.SetTagName("binding")
	})
}
```

Those two lines have direct consequences:

| Gin code | Consequence |
| --- | --- |
| `SetTagName("binding")` | rules are read from the `binding` tag. The `validate` tag is **ignored** |
| `validator.New()` without options | `required` on a struct-typed field **has no effect** (the `WithRequiredStructEnabled` option is not set) |
| `once.Do` | one validator serves every request. Extra settings only need to be registered once in `main` |

An example of an ignored `validate` tag:

```go
type WrongTag struct {
	Name string `json:"name" validate:"required"`
}
```

The body `{}` passes `ShouldBindJSON` for this struct without an error (`err` is `nil`), even though `Name` is empty. When you copy a struct from an example outside Gin, change `validate:` to `binding:` first.

An example of `required` on a struct having no effect:

```go
type Profile struct {
	Name    string  `json:"name"    binding:"required"`
	Address Address `json:"address" binding:"required"`
}
```

The body `{"name":"Jason"}` (without `address`) fails, but not on `Address`:

```text
Key: 'Profile.Address.City' Error:Field validation for 'City' failed on the 'required' tag
Key: 'Profile.Address.ZipCode' Error:Field validation for 'ZipCode' failed on the 'required' tag
```

`required` on `Address` is skipped, and the errors come from the rules inside `Address`. How to deal with this is in the [Slices, Maps & Nested Structs chapter](#gin-validation--nested).

Gin's validator can be reached through `binding.Validator.Engine()`. It returns `any`, so convert it to `*validator.Validate` first:

```go
if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
	// register extra settings on v here
	_ = v
}
```

This pattern is used in the following chapters: JSON field names in errors ([Error Handling](#gin-validation--error-handling)), your own rules ([Custom Rules](#gin-validation--custom)), and translations ([Error Messages & Translation](#gin-validation--terjemahan)). To replace Gin's validator completely, see the [Replacing Gin's Validator chapter](#gin-validation--validator-sendiri).

## `gin.New` vs `gin.Default`, and release mode

**What it is for:** preparing the router for production: logs that are not too noisy, and a server that does not drop the connection when a panic happens (for example because of a typo in a `binding` tag).

| | `gin.Default()` | `gin.New()` |
| --- | --- | --- |
| Middleware installed | `Logger` and `Recovery` | none |
| Logs every request | yes | no |
| A handler panics | replies 500, stack trace printed to the log | the connection is dropped, the client gets no response (`curl: (52) Empty reply from server`) |

Panics matter for validation: a mistyped rule (for example `binding:"required, email"` with a space) makes the validator **panic** on the first request instead of returning an error. This is explained in the [binding Tag & Data Sources chapter](#gin-validation--binding-sumber). So if you use `gin.New()`, add `Recovery` yourself:

```go
router := gin.New()
router.Use(gin.Logger(), gin.Recovery())
```

### Debug and release mode

By default Gin runs in **debug** mode. When the program starts, Gin prints warnings and the route list:

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] POST   /register                 --> main.register (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

For production, switch to **release** mode in one of these ways:

```bash
GIN_MODE=release go run .
```

```go
gin.SetMode(gin.ReleaseMode) // call before gin.New() / gin.Default()
```

In release mode all `[GIN-debug]` lines disappear. The proxy warning also disappears if you call `router.SetTrustedProxies(nil)` (meaning: no proxy is trusted).

Validation behaves exactly the same in both modes. There is only one difference: the warning `[WARNING] Headers were already written` (shown when a response status is overwritten, covered in the next chapter) is only printed in debug mode.

## Map of the collection

**What it is for:** finding the right chapter for the problem at hand.

| Chapter | Content |
| --- | --- |
| [Introduction & Setup](#gin-validation--pengantar) | this chapter: the first handler, the default response, Gin's validator |
| [The binding Tag & Data Sources](#gin-validation--binding-sumber) | how to write the `binding` tag; reading from JSON, query, path, header, form; `Bind` vs `ShouldBind` |
| [Built-in Rules](#gin-validation--tag-bawaan) | ready-made rules: `required`, `min`, `oneof`, `email`, `eqfield`, `required_if`, and more |
| [Slices, Maps & Nested Structs](#gin-validation--nested) | `dive`, map keys, structs inside structs |
| [Error Handling](#gin-validation--error-handling) | the `FieldErrors` helper, JSON field names, 400 vs 422, unknown fields, body size limits |
| [Custom Rules](#gin-validation--custom) | new rules, aliases, struct-level validation |
| [Error Messages & Translation](#gin-validation--terjemahan) | messages in Indonesian and English |
| [Optional, Pointers & PATCH](#gin-validation--opsional-patch) | optional fields, pointers, PATCH endpoints |
| [Replacing Gin's Validator](#gin-validation--validator-sendiri) | plugging your own validator into Gin |
| [Full Template](#gin-validation--template) | a complete API project that uses everything |
| [Cheat Sheet](#gin-validation--cheat-sheet) | a syntax summary as cards |

## Summary

| Remember | Details |
| --- | --- |
| Rule tag | `binding:"..."`, not `validate:"..."` |
| Read + validate | `c.ShouldBindJSON(&req)`, one step |
| Passed | `err == nil` |
| Validation failed | `err` holds `validator.ValidationErrors`, reply 422 |
| Broken or empty body | another error (`EOF`, `unexpected EOF`, ...), reply 400 |
| Gin's validator | `binding.Validator.Engine().(*validator.Validate)`, created with `validator.New()` + `SetTagName("binding")` |

**What is checked here, and what is not:**

- **Checked by the validator:** the shape of the data, such as required fields, text length, email format, positive numbers.
- **Not checked by the validator:** anything that needs the database, such as "this email is already registered" or "there is enough stock". That is checked in the service, after validation passes.
- **You still need database rules** such as `UNIQUE`. If two people sign up with the same email in the same second, both can pass the checks in code. Only a `UNIQUE` constraint in the database is guaranteed to reject one of them.
