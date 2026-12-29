The built-in rules cover a lot, but sometimes they are still not enough. For example a username "only lowercase letters, digits, and underscores", an OTP code "exactly 6 digits", or "the check-out date must be after the check-in date". The validator inside Gin can be extended with your own rules, and all of them are registered through `binding.Validator.Engine()`.

Every result in this chapter was measured with Gin v1.12.0, validator v10.30.1 (the version installed together with Gin), and `github.com/shopspring/decimal` v1.3.1, through `httptest` and `router.ServeHTTP`. The helpers `BindError`, `FieldErrors`, and `customMessages` come from the [Error Handling](#gin-validation--error-handling) chapter.

| Way | Used for | Example in this chapter |
| --- | --- | --- |
| `RegisterAlias` | Giving a name to a combination of existing rules | `password` = `required,min=8,max=72` |
| `RegisterValidation` | A new rule for one field | `username`, `digits=6`, `eqignorecase=Email` |
| `RegisterStructValidation` | A rule that involves several fields at once | check-out after check-in, at most 30 nights |
| `RegisterCustomTypeFunc` | A special type that must be "unwrapped" before checking | `decimal.Decimal` for prices |

## Where to register: SetupValidator

**What it is for:** all your own rules live in one function, called once in `main`, so every handler uses the same rules and messages.

This is the full version of `SetupValidator` from the [Error Handling](#gin-validation--error-handling) chapter, plus every rule in this chapter:

```go
package main

import (
	"reflect"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
	"github.com/shopspring/decimal"
)

// SetupValidator is called once in main, before the router is created.
func SetupValidator() {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return // Gin's validator was replaced
	}
	v.RegisterTagNameFunc(fieldName)

	// 1. alias
	v.RegisterAlias("password", "required,min=8,max=72")
	customMessages["password"] = "{field} is required, 8-72 characters"

	// 2. new rules
	v.RegisterValidation("username", validUsername)
	customMessages["username"] = "{field} may only contain lowercase letters, digits and _ (3-20 characters)"

	v.RegisterValidation("digits", digits)
	customMessages["digits"] = "{field} must be exactly {param} digits"

	v.RegisterValidation("eqignorecase", eqIgnoreCase)
	customMessages["eqignorecase"] = "{field} must match {param}"

	// 3. struct-level rule
	v.RegisterStructValidation(bookingRule, BookingRequest{})
	customMessages["after_check_in"] = "{field} must be after check_in"
	customMessages["max_nights"] = "at most {param} nights"

	// 4. special types
	v.RegisterCustomTypeFunc(decimalValue, decimal.Decimal{})
}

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
	return ""
}
```

How it works:

- `binding.Validator.Engine()` returns the validator used by every `ShouldBind...`. Every `Register...` here changes that validator, so it takes effect in the `binding` tag right away.
- Every new rule gets a message in `customMessages`. Without one, `FieldErrors` answers `"<field> is invalid"`.
- Messages may use `{field}` and `{param}`: `digits=6` gives `code must be exactly 6 digits`.

### Reading `SetupValidator` block by block

Think of the validator as a **guard holding a rule book**. It already has many built-in rules (`required`, `email`, `min`, …). `SetupValidator` adds new pages to that book. Almost every block has two lines:

| Line | Meaning |
| --- | --- |
| `v.Register...(...)` | add a new page to the rule book |
| `customMessages["name"] = "..."` | the sentence the guard says when that rule is broken |

`{field}` and `{param}` in a message are filled in automatically by `FieldErrors`:

| Tag in the struct | `{field}` | `{param}` | Resulting message |
| --- | --- | --- | --- |
| `Code string` `json:"code" binding:"digits=6"` | `code` | `6` | `code must be exactly 6 digits` |

What each block does (the full explanation and test results are in the sections with the same names below):

| Block | Method | For | Example | Needs a message? |
| --- | --- | --- | --- | --- |
| 1 | `RegisterAlias` | a name for a combination of existing rules | `binding:"password"` = `required,min=8,max=72` | yes, one message for the alias |
| 2 | `RegisterValidation` | a new rule for **one field**, a function that answers `true` (valid) or `false` | `username`, `digits=6`, `eqignorecase=Email` | yes |
| 3 | `RegisterStructValidation` | a rule that involves **several fields** at once | `check_out` must be after `check_in`, at most 30 nights | yes, for every label in `ReportError` |
| 4 | `RegisterCustomTypeFunc` | a **special type** that must first be unwrapped into a plain value | `decimal.Decimal` unwrapped into a `float64` | no |

The three rules in block 2 show three different shapes:

| Rule | Checks | What is special | Example result |
| --- | --- | --- | --- |
| `username` | lowercase letters, digits, `_`, length 3-20 | the simplest shape | `username may only contain lowercase letters, digits and _ (3-20 characters)` |
| `digits` | exactly N digits | has a **parameter** (`6`), read with `fl.Param()` | `code must be exactly 6 digits` |
| `eqignorecase` | equal to another field, ignoring case | compares with **another field** (`Email`) | `confirm_email must match Email` |

Two things that often confuse people:

- **`after_check_in` and `max_nights` in block 3 are not registered rules.** They are just **labels** written by hand in `sl.ReportError(...)` inside `bookingRule`. The label picks the sentence from `customMessages`, and the `"30"` in `ReportError` fills `{param}`, giving `at most 30 nights`.
- **Block 4 has no `customMessages`** because it does not create a new rule. It still uses the built-in rules (`required`, `gt`, `lte`) with their built-in messages, for example `price must be greater than 0`. Without this block, `gt=0` on a `decimal.Decimal` panics (`Bad field type decimal.Decimal`).

### When to register: before the first request

**What it is for:** avoiding panics and rules that "sometimes work, sometimes don't" because they were registered too late.

Call `SetupValidator()` in `main`, **before** the router receives requests. The reasons:

- **An unregistered tag causes a panic.** A struct with `binding:"required,username"` validated before `username` is registered panics right away: `Undefined validation function 'username' on field 'Username'`. With `gin.Default()` (which has Recovery), the client gets `500` with an empty body (tested).
- **The validator caches per struct.** A struct's information (including field names from `RegisterTagNameFunc`) is stored the first time that struct is validated. Settings installed afterwards do not apply to structs already stored.
- **`Register...` is not safe to call while validation runs.** These functions change maps inside the validator without a lock. Calling them in a handler, while other requests are being validated, is a data race.

```anim
{
  "title": "SetupValidator is called in main, before the first request",
  "layout": "flow",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "setup", "label": "`SetupValidator()`", "sub": "`Register...`"},
    {"id": "router", "label": "router", "sub": "starts taking requests"},
    {"id": "bind", "label": "`ShouldBind...`", "sub": "validates the struct"}
  ],
  "edges": [
    {"from": "main", "to": "setup"},
    {"from": "setup", "to": "router"},
    {"from": "router", "to": "bind"}
  ],
  "steps": [
    {"nodes": ["main"], "edges": ["main>setup"], "text": "The program starts, and `main` calls `SetupValidator()` before the router takes requests."},
    {"nodes": ["setup"], "text": "`SetupValidator` adds new pages to the validator's rule book, through `RegisterAlias`, `RegisterValidation`, and the rest."},
    {"nodes": ["router"], "edges": ["setup>router"], "text": "Only after that does the router start taking requests."},
    {"nodes": ["bind"], "edges": ["router>bind"], "token": {"edge": "router>bind", "label": "request"}, "text": "A request comes in and `ShouldBind...` validates the struct; tags such as `username` are already registered."},
    {"nodes": ["bind"], "text": "A struct's information is stored the first time it is validated; settings installed afterwards do not apply to that struct."},
    {"nodes": ["bind"], "text": "If `username` is not registered yet when the struct is validated, it panics, and with `gin.Default()` the client gets `500`."}
  ]
}
```

## RegisterAlias: a name for a combination of rules

**What it is for:** the same password rule is used in the sign-up, change-password, and reset-password forms. When the rule changes (for example at least 10 characters), you change it in one place.

```text
v.RegisterAlias("password", "required,min=8,max=72")
```

After this, `binding:"password"` means the same as `binding:"required,min=8,max=72"`. See the `Password` field in `SignupRequest` (next section).

When an alias fails, its `FieldError` contains (tested):

| `password` in the body | `Tag()` | `ActualTag()` | `Param()` |
| --- | --- | --- | --- |
| `"abc"` | `password` | `min` | `8` |
| not sent | `password` | `required` | (empty) |

- `Tag()` holds the alias name. Because `message` in `FieldErrors` picks the message from `Tag()`, an alias needs its own message in `customMessages`. Here `"{field} is required, 8-72 characters"`, which fits every rule inside it.
- `ActualTag()` holds the actual rule that failed. Useful for logs.

## RegisterValidation: a new rule for one field

**What it is for:** formats that the built-in rules do not have, for example a username, voucher code, local phone number, or URL slug.

A custom rule is a function `func(fl validator.FieldLevel) bool`: return `true` when valid, `false` when not. Save it as `username.go`:

```go
package main

import (
	"net/http"
	"regexp"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// username: lowercase letters, digits and _, length 3-20
var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

type SignupRequest struct {
	Username     string `json:"username" binding:"required,username"`
	Email        string `json:"email" binding:"required,email"`
	ConfirmEmail string `json:"confirm_email" binding:"required,eqignorecase=Email"`
	Password     string `json:"password" binding:"password"`
}

func Signup(c *gin.Context) {
	var req SignupRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"username": req.Username})
}
```

The steps:

1. Write the function (`validUsername`).
2. Register it with a tag name: `v.RegisterValidation("username", validUsername)` (in `SetupValidator`).
3. Use that name in the `binding` tag, just like a built-in rule.

Test results (`POST /api/signup`):

| Body | Status | Response body |
| --- | --- | --- |
| `{"username":"budi_01","email":"budi@example.com","confirm_email":"Budi@Example.com","password":"rahasia123"}` | 201 | `{"username":"budi_01"}` |
| `{"username":"Budi!","email":"budi@example.com","confirm_email":"budi@mail.com","password":"abc"}` | 422 | `{"errors":{"confirm_email":"confirm_email must match Email","password":"password is required, 8-72 characters","username":"username may only contain lowercase letters, digits and _ (3-20 characters)"}}` |
| `{"username":"","email":"budi@example.com","confirm_email":"budi@example.com","password":""}` | 422 | `{"errors":{"password":"password is required, 8-72 characters","username":"username is required"}}` |

An empty username fails on `required`, not on `username`, because rules are checked from the left and stop at the first one that fails.

Rules when registering (tested):

- **An empty name** → `RegisterValidation` returns the error `function Key cannot be empty`.
- **A name containing `,` `|` `=`, or equal to a special tag** (`required`, `omitempty`, `dive`, `keys`, and so on) → **panic**: `Tag 'required' either contains restricted characters or is the same as a restricted tag needed for normal operation`. That is why you register at program start, so a bad name shows up immediately.
- Other built-in rules, for example `email`, may be overridden with your own function.

**Pitfall about empty values:**

- If the field is a pointer and its value is `nil` (not sent or `null`), the function is **not called** and the field fails right away. Add `omitempty` when the field is optional (tested: a `*string` with `binding:"omitempty,username"` and `nil` passes without calling the function).
- If the value is `""` or `0`, the function **is still called**. For an optional field, add `omitempty` so empty values are not checked.

### What `fl` gives you (FieldLevel methods)

| Method | Result |
| --- | --- |
| `Field()` | The value of the field being checked, as a `reflect.Value`. Pointers are unwrapped automatically |
| `Param()` | The tag parameter as a string: `digits=6` → `"6"` |
| `FieldName()` | The field name (the JSON name, because `RegisterTagNameFunc` is installed) |
| `StructFieldName()` | The Go field name |
| `GetTag()` | The name of the tag being run |
| `Parent()` | The struct that holds this field |
| `Top()` | The outermost struct being checked |
| `GetStructFieldOK2()` | The value of another field, whose name is written in `Param()` |

To get the value out of `fl.Field()`, call the method for its type: `.String()`, `.Int()`, `.Uint()`, `.Float()`, `.Bool()`, `.Len()`. `.Int()`, `.Float()`, and `.Bool()` **panic** when the type does not match, so check `fl.Field().Kind()` first if your rule can be used on several types.

## Rules with a parameter

**What it is for:** one rule for several sizes, for example a 6-digit OTP and a 4-digit PIN, without writing two functions.

The parameter comes from `fl.Param()`, which is always a string, so convert it to a number first. Save it as `digits.go`:

```go
package main

import (
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// digits=6 → exactly 6 digits
func digits(fl validator.FieldLevel) bool {
	n, err := strconv.Atoi(fl.Param())
	if err != nil {
		panic("digits: parameter must be a number") // a mistyped tag = a bug
	}
	s := fl.Field().String()
	if len(s) != n {
		return false
	}
	for _, r := range s {
		if r < '0' || r > '9' {
			return false
		}
	}
	return true
}

type VerifyOTPRequest struct {
	Code string `json:"code" binding:"required,digits=6"`
}

func VerifyOTP(c *gin.Context) {
	var req VerifyOTPRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"verified": true})
}
```

Why `panic` when the parameter is not a number? Because it means the tag is mistyped in the code (for example `digits=abc`). That is a programmer bug, not wrong user input. With Recovery, the client gets `500`.

Test results (`POST /api/otp/verify`):

| Body | Status | Response body |
| --- | --- | --- |
| `{"code":"12345"}` | 422 | `{"errors":{"code":"code must be exactly 6 digits"}}` |
| `{"code":"12a456"}` | 422 | `{"errors":{"code":"code must be exactly 6 digits"}}` |
| `{"code":"123456"}` | 200 | `{"verified":true}` |

The parameter is processed again **every time** validation runs. For `strconv.Atoi` this is fine, but avoid heavy work like `regexp.MustCompile` inside a rule function. Compile once in a package variable, like `usernameRe`.

## Rules that compare with another field

**What it is for:** email or password confirmation, which must equal another field but in a way the built-in rules do not offer (for example treating upper and lower case as the same).

The parameter holds the **Go field name** to compare with, and its value is read with `GetStructFieldOK2`. Save it as `eqignorecase.go`:

```go
package main

import (
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

// eqignorecase=Email → equal to the Email field, ignoring upper/lower case
func eqIgnoreCase(fl validator.FieldLevel) bool {
	other, kind, _, ok := fl.GetStructFieldOK2()
	if !ok || kind != reflect.String {
		return false // the field name in the parameter is mistyped, or not a string
	}
	return strings.EqualFold(fl.Field().String(), other.String())
}
```

It is used in `SignupRequest`: `binding:"required,eqignorecase=Email"`. As a result, `Budi@Example.com` counts as equal to `budi@example.com`, while `budi@mail.com` fails (see the table in the `username` section).

- `GetStructFieldOK2` returns `(value, kind, nullable, found)`. `found = false` means the field name in the parameter is mistyped, for example `eqignorecase=Emial`.
- The parameter is a Go name (`Email`), so `{param}` in the message is `Email` too: `confirm_email must match Email`. If you want the JSON name in the message, write the message directly without `{param}`.

## Rules with a context: no request context in Gin

**What it is for:** rules that need data from the request, for example the list of tenants the logged-in user may access.

The validator has `RegisterValidationCtx`, whose function receives a `context.Context`. But Gin calls `Struct(obj)`, not `StructCtx(ctx, obj)` (in the source: `binding/default_validator.go`). As a result, the `ctx` the rule receives is **always** `context.Background()`, not `c.Request.Context()`.

```go
package main

import (
	"context"
	"net/http"
	"slices"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

type tenantsKey struct{}

// DO NOT use with ShouldBind...: Gin calls Struct(), not StructCtx(),
// so ctx here is always context.Background().
func registerTenantRule(v *validator.Validate) {
	v.RegisterValidationCtx("allowedtenant", func(ctx context.Context, fl validator.FieldLevel) bool {
		tenants, _ := ctx.Value(tenantsKey{}).([]string)
		return slices.Contains(tenants, fl.Field().String())
	})
}

type CreateReportRequest struct {
	TenantID string `json:"tenant_id" binding:"required"`
}

// Better: check in the handler (or service) with c.Request.Context().
func CreateReport(c *gin.Context) {
	var req CreateReportRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	tenants, _ := c.Request.Context().Value(tenantsKey{}).([]string)
	if !slices.Contains(tenants, req.TenantID) {
		c.JSON(http.StatusForbidden, gin.H{"message": "tenant is not accessible"})
		return
	}
	c.Status(http.StatusCreated)
}
```

Tested: a request with tenant `t1` in its context and the body `{"tenant_id":"t1"}` still fails `allowedtenant` (`FieldErrors` result: `tenant_id is invalid`), because the rule never sees the context. `CreateReport`, which checks in the handler, answers `201` for `t1` and `403` `{"message":"tenant is not accessible"}` for `t2`.

**Do not query the database inside a validation rule.** A rule function is called per field and can only return `true`/`false`. When the database is down, the user sees "invalid input". Checks like "email already registered" or "tenant may be accessed" belong in the handler or service, after `ShouldBindJSON` passes, with `c.Request.Context()`.

## RegisterStructValidation: rules across several fields

**What it is for:** rules that cannot be written per field, for example a date range (check-out after check-in, at most 30 nights), "at least one of email or phone is filled", or a total discount that may not exceed the subtotal.

How: write one function that receives the whole struct, check whatever is needed, then report problems with `ReportError`. Save it as `booking.go`:

```go
package main

import (
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

type BookingRequest struct {
	RoomID   string    `json:"room_id" binding:"required"`
	CheckIn  time.Time `json:"check_in" binding:"required"`
	CheckOut time.Time `json:"check_out" binding:"required"`
}

func bookingRule(sl validator.StructLevel) {
	b := sl.Current().Interface().(BookingRequest)
	if b.CheckIn.IsZero() || b.CheckOut.IsZero() {
		return // already rejected by the required tag
	}
	if !b.CheckOut.After(b.CheckIn) {
		sl.ReportError(b.CheckOut, "check_out", "CheckOut", "after_check_in", "")
		return
	}
	if b.CheckOut.Sub(b.CheckIn) > 30*24*time.Hour {
		sl.ReportError(b.CheckOut, "check_out", "CheckOut", "max_nights", "30")
	}
}

func CreateBooking(c *gin.Context) {
	var req BookingRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	nights := int(req.CheckOut.Sub(req.CheckIn).Hours() / 24)
	c.JSON(http.StatusCreated, gin.H{"nights": nights})
}
```

It is registered in `SetupValidator` with `v.RegisterStructValidation(bookingRule, BookingRequest{})`, meaning "run `bookingRule` every time a `BookingRequest` is validated".

How it works:

1. `sl.Current().Interface().(BookingRequest)` takes the struct being checked.
2. This function runs **after** the tags on that struct's fields are checked. If `check_in` is not sent, the `required` tag has already reported it, so this function stops (`return`) to avoid a double error.
3. `ReportError` adds an error to the same `ValidationErrors` as errors from regular tags, so `FieldErrors` handles it without any change.

```text
sl.ReportError(field any, fieldName, structFieldName, tag, param string)
```

| Argument | Value in the example | Shows up in |
| --- | --- | --- |
| `field` | `b.CheckOut` | `fe.Value()` |
| `fieldName` | `"check_out"` (the JSON name) | `fe.Field()`, `fe.Namespace()`, so the key in `FieldErrors` |
| `structFieldName` | `"CheckOut"` | `fe.StructField()` |
| `tag` | `"after_check_in"` (free text, no need to register it) | `fe.Tag()`, used to pick the message |
| `param` | `"30"` | `fe.Param()`, so `{param}` in the message |

`fieldName` is used as is. `RegisterTagNameFunc` does not change it, so write the JSON name directly.

Test results (`POST /api/bookings`, all with `"room_id":"r1"`):

| `check_in` | `check_out` | Status | Response body |
| --- | --- | --- | --- |
| `2026-12-20T14:00:00+07:00` | `2026-12-22T14:00:00+07:00` | 201 | `{"nights":2}` |
| `2026-12-22T14:00:00+07:00` | `2026-12-20T14:00:00+07:00` | 422 | `{"errors":{"check_out":"check_out must be after check_in"}}` |
| `2026-12-01T14:00:00+07:00` | `2027-01-15T14:00:00+07:00` | 422 | `{"errors":{"check_out":"at most 30 nights"}}` |
| (not sent) | `2026-12-22T14:00:00+07:00` | 422 | `{"errors":{"check_in":"check_in is required"}}` |
| `2026-12-20` | `2026-12-22` | 400 | `{"message":"\"2026-12-20\" is not an RFC 3339 time (example 2026-12-20T14:00:00+07:00)"}` |

The last row is `400`, not `422`: `time.Time` only accepts the RFC 3339 format from JSON, so the JSON decoder already failed (`*time.ParseError`) before validation ran.

`required` on `time.Time` works even though `time.Time` is a struct, because the validator treats `time.Time` as a plain value, not a nested struct.

## RegisterCustomTypeFunc: special types

**What it is for:** types that are really structs but represent a single value, for example `decimal.Decimal` for money. A rule like `gt=0` needs to see the number, not the struct.

Without `RegisterCustomTypeFunc`, `decimal.Decimal` misbehaves in Gin's validator (tested):

| Tag on `Price decimal.Decimal` | Body | Result |
| --- | --- | --- |
| `required` | `{}` | **passes** (`required` on a struct is ignored in Gin, see the [Slices, Maps & Nested Structs](#gin-validation--nested) chapter) |
| `required,gt=0` | `{"price":"5"}` | **panic** `Bad field type decimal.Decimal` → `500` |

`RegisterCustomTypeFunc` provides a function that **unwraps** the type into a plain value. That plain value is what the tags check. Save it as `price.go`:

```go
package main

import (
	"net/http"
	"reflect"

	"github.com/gin-gonic/gin"
	"github.com/shopspring/decimal"
)

type CreateProductRequest struct {
	Name  string          `json:"name" binding:"required"`
	Price decimal.Decimal `json:"price" binding:"required,gt=0,lte=100000000"`
}

// decimalValue unwraps decimal.Decimal into a float64 for validation.
func decimalValue(v reflect.Value) any {
	d, ok := v.Interface().(decimal.Decimal)
	if !ok {
		return nil
	}
	f, _ := d.Float64()
	return f
}

func CreateProduct(c *gin.Context) {
	var req CreateProductRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"price": req.Price.StringFixed(2)})
}
```

It is registered in `SetupValidator` with `v.RegisterCustomTypeFunc(decimalValue, decimal.Decimal{})`. The same function may be registered for several types at once: `RegisterCustomTypeFunc(fn, A{}, B{})`.

Test results (`POST /api/products`, all with `"name":"Kopi"`):

| `price` | Status | Response body |
| --- | --- | --- |
| `"25000.50"` | 201 | `{"price":"25000.50"}` |
| `25000.5` (JSON number) | 201 | `{"price":"25000.50"}` |
| `"0"` | 422 | `{"errors":{"price":"price is required"}}` |
| `-5` | 422 | `{"errors":{"price":"price must be greater than 0"}}` |
| (not sent) | 422 | `{"errors":{"price":"price is required"}}` |
| `"100000000.01"` | 422 | `{"errors":{"price":"price must be at most 100000000"}}` |
| `"abc"` | 400 | `{"message":"invalid input"}` |

- `"0"` fails on `required`, not `gt`: once unwrapped, the value is `0.0`, and `0` counts as empty.
- `"abc"` fails while decoding JSON (`decimal` rejects that string), so it is `400` before validation.
- The conversion to `float64` is only for **validation**. `req.Price` stays a precise `decimal.Decimal` for calculations.

## Which one to use

| Need | Use |
| --- | --- |
| A combination of rules that is repeated often | `RegisterAlias` |
| A new format for one field (regex, checksum) | `RegisterValidation` |
| One rule for several sizes | `RegisterValidation` + `fl.Param()` |
| Comparing two fields | built-in `eqfield`, `gtfield`, ... or `RegisterValidation` + `GetStructFieldOK2` |
| A rule involving many fields | `RegisterStructValidation` |
| A special type (`decimal.Decimal`) | `RegisterCustomTypeFunc` |
| Needs request data or the database | check in the handler/service with `c.Request.Context()`, not in the validator |

**In short:** get Gin's validator with `binding.Validator.Engine().(*validator.Validate)`, register all your own rules in `SetupValidator` before the first request, give every rule a message in `customMessages`, and put checks that need the database or the context in the service.
