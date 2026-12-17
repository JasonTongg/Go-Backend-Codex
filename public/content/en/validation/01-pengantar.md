**Validation** means checking user data **before** using it. For example: the name must not be empty, the email must look like an email, the age must be at least 17. If the data is wrong, it is rejected right away, so the code after it (saving to the database, etc.) does not have to worry about strange data.

In Go, the most popular library for this is `github.com/go-playground/validator/v10`. Fiber v2 does not ship a validator, so this library is installed separately and called from your handlers (an example is at the end of this chapter).

## Setup

Create a new project and install the library:

```bash
mkdir belajar-validation && cd belajar-validation
go mod init belajar-validation
go get github.com/go-playground/validator/v10
```

Create `main.go`:

```go
package main

import (
	"fmt"

	"github.com/go-playground/validator/v10"
)

type RegisterRequest struct {
	Name     string `validate:"required,min=3,max=100"`
	Email    string `validate:"required,email"`
	Age      int    `validate:"gte=17,lte=120"`
	Password string `validate:"required,min=8"`
}

// created once, reused across the whole application
var validate = validator.New(validator.WithRequiredStructEnabled())

func main() {
	req := RegisterRequest{Name: "Jo", Email: "jo@", Age: 15, Password: "123"}

	err := validate.Struct(req)
	if err != nil {
		for _, e := range err.(validator.ValidationErrors) {
			fmt.Printf("%s failed on rule '%s' (param: %s)\n", e.Field(), e.Tag(), e.Param())
		}
		return
	}

	fmt.Println("data is valid")
}
```

Run it:

```bash
go run .
```

```text
Name failed on rule 'min' (param: 3)
Email failed on rule 'email' (param: )
Age failed on rule 'gte' (param: 17)
Password failed on rule 'min' (param: 8)
```

Every field fails because the data is wrong on purpose. Try replacing `req` with correct data:

```go
req := RegisterRequest{Name: "Jason", Email: "jason@mail.com", Age: 25, Password: "rahasia123"}
```

The output becomes `data is valid`.

So using it takes just 3 steps:

1. **Write the rules** next to the struct fields (the `validate:"..."` part).
2. **Create a validator** once (`validator.New`).
3. **Check the data** with `validate.Struct(data)`.

The sections below explain each step.

## Step 1: writing rules with the `validate` tag

The text between backticks next to a field is called a **tag**. Validation rules go in the `validate` tag, separated by commas. **All** rules must pass.

```go
Name string `validate:"required,min=3,max=100"`
//                     ^^^^^^^^ ^^^^^ ^^^^^^^
//                     required min 3 max 100 characters
```

What the rules in the setup mean:

| Field | Rules | Meaning |
| --- | --- | --- |
| `Name` | `required,min=3,max=100` | must be filled, 3 to 100 characters |
| `Email` | `required,email` | must be filled, must look like an email |
| `Age` | `gte=17,lte=120` | a number from 17 to 120 (`gte` = greater than or equal, `lte` = less than or equal) |
| `Password` | `required,min=8` | must be filled, at least 8 characters |

What `min` and `max` mean depends on the data type:

- for **text** (string): the number of characters
- for **numbers**: the number's value
- for **slices/maps**: how many items they hold

**Gotcha:** `Age` has no `required`, but when it is not filled its value is automatically `0`, and `0` still fails `gte=17`. If age really may be left empty, add `omitempty` in front: `omitempty,gte=17,lte=120`. It means "if empty, skip it".

How to write tags in detail is in the Tag Syntax chapter, and the list of all rules is in the Built-in Tags chapter.

## Step 2: creating the validator with `validator.New`

```go
var validate = validator.New(validator.WithRequiredStructEnabled())
```

The key rule: **create it once, then keep using it.**

The reason is that the validator "remembers" the rules of every struct it has checked, so later checks are faster. If you create a new validator on every request, that memory is thrown away each time and everything is processed from scratch.

One validator is also safe to use from many requests at once, so you never need more than one.

```go
// WRONG: a new validator on every request
func wrongHandler(c *fiber.Ctx) error {
	v := validator.New()
	return v.Struct(req)
}

// RIGHT: reuse the same variable
func rightHandler(c *fiber.Ctx) error {
	return validate.Struct(req)
}
```

What goes inside `validator.New(...)` are **options**, extra settings. Two are worth knowing.

### Option `WithRequiredStructEnabled()`: always set it

This option makes `required` also work on fields that hold another struct. Without it, `required` on such a field is **silently ignored**. In the next version (v11) it will be on automatically, so just set it now.

```go
type Address struct {
	City string `validate:"required"`
}
type User struct {
	Name    string  `validate:"required"`
	Address Address `validate:"required"`
}

u := User{Name: "Jason"} // Address not filled

validator.New().Struct(u)
// Key: 'User.Address.City' Error:Field validation for 'City' failed on the 'required' tag

validator.New(validator.WithRequiredStructEnabled()).Struct(u)
// Key: 'User.Address' Error:Field validation for 'Address' failed on the 'required' tag
```

- **Without the option:** `required` on `Address` is ignored. The error only comes from `City` inside it.
- **With the option:** `Address` is treated as empty and fails `required`, just as we wrote.

### Option `WithPrivateFieldValidation()`: rarely used

In Go, fields that start with a **lowercase** letter (like `pin`) are "private", and the validator skips them. This option makes lowercase fields get checked too.

```go
type Account struct {
	Username string `validate:"required"`
	pin      string `validate:"len=6,numeric"`
}

a := Account{Username: "jason", pin: "12ab"}

validator.New().Struct(a)
// <nil>  ← pin is not checked

validator.New(validator.WithPrivateFieldValidation()).Struct(a)
// Key: 'Account.pin' Error:Field validation for 'pin' failed on the 'len' tag
```

APIs usually do not need it, because JSON data cannot go into lowercase fields anyway.

## Step 3: checking data with `validate.Struct`

```go
err := validate.Struct(req)
```

How to read the result:

- **`err == nil`**: every rule passed, the data is safe to use.
- **`err != nil`**: something failed. It holds a list of mistakes, one item for each failed rule. From each item you can get:
  - `e.Field()`: the name of the wrong field, e.g. `Name`
  - `e.Tag()`: the rule that failed, e.g. `min`
  - `e.Param()`: the number in that rule, e.g. `3` from `min=3`

The `err.(validator.ValidationErrors)` part in the setup means "treat this error as a list of validation mistakes", so it can be looped over with `for`.

Small notes:

- `validate.Struct(req)` and `validate.Struct(&req)` (with `&`) give the same result.
- `Struct` is only for structs. If you pass something else, like `validate.Struct(42)`, the program **crashes (panics)** at the `err.(validator.ValidationErrors)` line. That is a mistake in our code, not bad user input. A safer way to read errors is in the Error Handling chapter.

## Error field names that match JSON: `RegisterTagNameFunc` (optional)

You **only need this when building an API** that sends the names of invalid fields to a frontend. If you are not there yet, skip it. It does not affect whether validation works.

### Every field has two names

```go
Email string `json:"email" validate:"required,email"`
//^^^         ^^^^^^^^^^^^
//Go name     JSON name
```

- **`Email`**: the name in Go code. It must start with a capital letter.
- **`email`**: the name in the JSON data the frontend sends, set with the `json:"email"` tag.

When validation fails, the validator uses the **Go name** (`Email`).

### Why that is a problem: a login form example

A website has this form:

```html
<input name="email">      ← the user types "jo@"
<input name="password">   ← the user leaves it empty
```

The frontend sends `{"email": "jo@", "password": ""}` to the server. Validation fails, the server replies with the list of invalid fields, and the frontend looks up the input with that name to show a red message under it.

| | Server reply | Result in the frontend |
| --- | --- | --- |
| without `RegisterTagNameFunc` | `{"errors":[{"field":"Email"},{"field":"Password"}]}` | looks for an input named `Email` (capital E), but the form has `email`. **Not found**, so no error message appears |
| with `RegisterTagNameFunc` | `{"errors":[{"field":"email"},{"field":"password"}]}` | the `email` input is found and the message appears in the right place |

`RegisterTagNameFunc` is how you tell the validator: **"don't use the Go name, use the name in the `json` tag"**.

### Template (copy-paste as is)

This is a standard template, identical to the official example from the validator library. No need to memorise or change it. Put it **once**, right after creating the validator:

```go
package main

import (
	"fmt"
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

type LoginRequest struct {
	Email    string `json:"email"    validate:"required,email"`
	Password string `json:"password" validate:"required"`
}

var validate = validator.New(validator.WithRequiredStructEnabled())

// template: copy-paste as is
func init() {
	validate.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})
}

func main() {
	req := LoginRequest{Email: "jo@", Password: ""}

	err := validate.Struct(req)
	for _, e := range err.(validator.ValidationErrors) {
		fmt.Println(e.Field(), "failed on", e.Tag())
	}
}
```

| | Output |
| --- | --- |
| without the `init()` above | `Email failed on email`<br>`Password failed on required` |
| with the `init()` above | `email failed on email`<br>`password failed on required` |

`init()` is a special Go function that **runs by itself** once before `main()`. You don't (and can't) call it manually. So the template is always in place before the first validation.

### What the template does (if you are curious)

The validator runs the inner function **once for every field**. For the `Email` field:

1. `f.Tag.Get("json")` reads the text inside `json:"..."`, which is `"email"`.
2. `strings.SplitN(..., ",", 2)[0]` keeps the part before the comma. If the tag is `json:"email,omitempty"`, the result is still `"email"`.
3. `if name == "-"`: the tag `json:"-"` means this field is not in JSON, so it has no JSON name. In that case, just use the Go name.
4. `return name`: this is the name that will appear in `e.Field()`.

### The only thing you might change

If the data comes from an HTML form and fields use the `form:"email"` tag, change `"json"` in `f.Tag.Get("json")` to `"form"`. Leave everything else as is.

### Notes

- The original Go name is still available through `e.StructField()` (it returns `Email`).
- The template must be set up **before** the first validation. If it comes later, structs that were already checked keep the old names. That is why it goes in `init()` or right after `validator.New`.
- There is a `WithTagNameFuncBlankOmit()` option that controls how `json:"-"` fields show up in the error path (e.g. `Order.Customer.name` becomes `Order.name`). Rarely needed, safe to ignore.

## `Var`: checking a single value

Not all user data arrives as JSON. Sometimes it comes in the **URL**, and usually it is just one value:

| Request | Values it carries |
| --- | --- |
| `GET /users/42` | `id` = `"42"` |
| `GET /products?page=2&search=mouse` | `page` = `"2"`, `search` = `"mouse"` |

In a Fiber handler, those values are read one at a time:

```go
id := c.Params("id")        // from the route /users/:id
search := c.Query("search") // from ?search=...
```

To check **one value** like this, you don't need a struct. Use `validate.Var(value, "rules")`. The rules are exactly the same as the ones you write in a tag:

```go
// app.Get("/users/:id", getUser)
func getUser(c *fiber.Ctx) error {
	id := c.Params("id")
	if err := validate.Var(id, "required,numeric"); err != nil {
		return c.Status(fiber.StatusBadRequest).SendString("id must be a number")
	}
	return c.JSON(fiber.Map{"id": id})
}
```

Result:

- `GET /users/42`: passes, status 200, `{"id":"42"}`
- `GET /users/abc`: rejected, status 400, `id must be a number`

Compare that with using `Struct`. You would have to create a struct just for one value:

```go
// clumsy: a struct for a single value
type GetUserParam struct {
	ID string `validate:"required,numeric"`
}
validate.Struct(GetUserParam{ID: c.Params("id")})

// simple: check the value directly
validate.Var(c.Params("id"), "required,numeric")
```

`Var` works on any variable, not just values from the URL:

```go
email := "jason@"
if err := validate.Var(email, "required,email"); err != nil {
	fmt.Println("invalid email")
}
```

Errors from `Var` do not mention a field name (there is no struct), so write the error message yourself as in the examples above.

**In short:**

- data with **many fields** (JSON body): use a struct + `validate.Struct`
- data with **one value** (from the URL or a plain variable): use `validate.Var`

## `VarWithValue`: comparing two values

Like `Var`, but for **comparing two values**. For example: the password confirmation must equal the password, or the end date must be after the start date.

The order is: `VarWithValue(value to check, value to compare with, "rule")`.

```go
pw, confirm := "rahasia123", "rahasia12"
if err := validate.VarWithValue(confirm, pw, "eqfield"); err != nil {
	fmt.Println("password confirmation does not match")
}

from := time.Date(2026, 2, 1, 0, 0, 0, 0, time.UTC)
to := time.Date(2026, 1, 31, 0, 0, 0, 0, time.UTC)
if err := validate.VarWithValue(to, from, "gtfield"); err != nil { // to must be > from
	fmt.Println("end date must be after start date")
}

// nefield: the new password must differ from the old one
oldPw, newPw := "rahasia123", "rahasia123"
if err := validate.VarWithValue(newPw, oldPw, "nefield"); err != nil {
	fmt.Println("new password must differ from the old one")
}

// gtefield, ltefield, ltfield: promo price vs normal price
price, promo := 100000, 100000
validate.VarWithValue(price, promo, "gtefield") // <nil>: 100000 >= 100000
validate.VarWithValue(promo, price, "ltefield") // <nil>: 100000 <= 100000
validate.VarWithValue(promo, price, "ltfield")  // fails: must be < 100000
```

| Rule | Meaning |
| --- | --- |
| `eqfield` | must be **equal** to the other value |
| `nefield` | must be **different** from the other value |
| `gtfield` / `gtefield` | must be **greater than** (or equal to) the other value |
| `ltfield` / `ltefield` | must be **less than** (or equal to) the other value |

If both values are in the same struct, you don't need `VarWithValue`. Just use a tag: `` ConfirmPassword string `validate:"eqfield=Password"` ``.

## The `...Ctx` versions (advanced, fine to skip for now)

Every function has another version: `StructCtx`, `VarCtx`, and `VarWithValueCtx`. They work the same way, except they can **pass along extra data** (through a `context`) to rules you write yourself.

Example: a `not_banned` rule that rejects certain usernames, with the banned list passed through the context:

```go
type ctxKey string

validate.RegisterValidationCtx("not_banned", func(ctx context.Context, fl validator.FieldLevel) bool {
	banned, _ := ctx.Value(ctxKey("banned")).([]string)
	for _, b := range banned {
		if fl.Field().String() == b {
			return false
		}
	}
	return true
})

ctx := context.WithValue(context.Background(), ctxKey("banned"), []string{"admin", "root"})

validate.VarCtx(ctx, "root", "required,not_banned")   // fails on 'not_banned'
validate.VarCtx(ctx, "jason", "required,not_banned")  // <nil>
validate.Var("root", "required,not_banned")           // <nil>, without ctx the list is empty
```

The last line shows the difference: without `Ctx`, the banned list is not passed along, so `root` passes.

In a Fiber handler, just change `validate.Struct(req)` to `validate.StructCtx(c.UserContext(), req)`. `c.UserContext()` is the request's context in Fiber v2. If no middleware has set it through `c.SetUserContext`, it is `context.Background()`. How to write your own rules is in the Aliases & Custom Validation chapter.

## Summary

| Function | Used for | Example |
| --- | --- | --- |
| `Struct` | checking every field in a struct | `validate.Struct(req)` |
| `Var` | checking a single value | `validate.Var(id, "required,numeric")` |
| `VarWithValue` | comparing two values | `validate.VarWithValue(confirm, pw, "eqfield")` |
| `StructCtx` / `VarCtx` / `VarWithValueCtx` | same as above, plus passing data through a context | `validate.StructCtx(c.UserContext(), req)` |

Examples of the items in the table above:

```go
ctx := c.UserContext() // the request's context in Fiber

// each function returns an error; nil means it passed
validate.Struct(req)                                  // every field in a struct
validate.Var(id, "required,numeric")                  // a single value
validate.VarWithValue(confirm, pw, "eqfield")         // two values
validate.StructCtx(ctx, req)                          // Struct + context
validate.VarCtx(ctx, id, "required,numeric")          // Var + context
validate.VarWithValueCtx(ctx, confirm, pw, "eqfield") // VarWithValue + context
```

## Example in a Fiber handler

In an API the order is always: **read the JSON → validate → only if it passes, process it**.

```go
type RegisterRequest struct {
	Name     string `json:"name"     validate:"required,min=3,max=100"`
	Email    string `json:"email"    validate:"required,email"`
	Age      int    `json:"age"      validate:"gte=17,lte=120"`
	Password string `json:"password" validate:"required,min=8"`
}

func register(c *fiber.Ctx) error {
	var req RegisterRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).SendString("body is not valid JSON")
	}

	if err := validate.Struct(req); err != nil {
		return c.Status(fiber.StatusUnprocessableEntity).SendString(err.Error())
	}

	// the data is valid: save to the database, etc.
	return c.Status(fiber.StatusCreated).SendString("registered\n")
}

func main() {
	app := fiber.New()
	app.Post("/register", register)
	log.Fatal(app.Listen(":8080"))
}
```

- `c.BodyParser(&req)` only **reads** the body into the struct. Fiber v2 does not validate anything, so we call `validate.Struct(req)` ourselves.
- A Fiber handler returns an `error`. The response is sent with `c.Status(...).SendString(...)`, and its result is `return`ed.

Try sending wrong data:

```bash
curl -X POST localhost:8080/register -H 'Content-Type: application/json' -d '{"name":"Jo","email":"jo@","age":15,"password":"123"}'
```

```text
Key: 'RegisterRequest.Name' Error:Field validation for 'Name' failed on the 'min' tag
Key: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag
Key: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag
Key: 'RegisterRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag
```

Status `422`. Don't forget the `Content-Type: application/json` header. `BodyParser` picks how to read the body from that header:

| `Content-Type` | Result for the body above |
| --- | --- |
| `application/json` | 422, errors as above |
| not sent | 400, `body is not valid JSON` |
| `application/x-www-form-urlencoded` (the `curl -d` default) | 422, but `name`, `email`, and `password` fail on `required` (`age` on `gte`), because the body is read as a form and every field is empty |

This default message is fine for learning. For a real API, the message should be tidied into JSON (covered in the Error Handling and Error Messages & Translation chapters).

**What is checked here, and what is not:**

- **Checked by the validator:** the shape of the data, e.g. required, text length, email format, positive number.
- **Not checked by the validator:** anything that needs the database, e.g. "email already registered" or "enough stock". That is checked in the service, after validation passes.
- **You still need database rules** such as `UNIQUE`. If two people sign up with the same email in the same second, both can pass the check in code. Only `UNIQUE` in the database is sure to reject one of them.
