This is the **simplest** version of the validation template:

- **one language** only, English, using the validator's built-in translated sentences;
- **built-in tags only**, such as `required`, `email`, `min`, and `max`, with no custom rules and no aliases;
- **not tied to HTTP**, so you can use it in handlers, services, CLIs, or anywhere else.

If you need messages in two languages, custom rules, aliases, or HTTP helpers, see the Full Template chapter.

All code in this chapter was run with validator v10.30.6. The output shown is the real output.

## Folder structure

```text
toko-api/
├── validation/
│   └── validation.go   ← validator setup (written only once)
├── go.mod
└── main.go             ← example structs + how to use it
```

## Setup

```bash
go get github.com/go-playground/validator/v10 github.com/go-playground/locales github.com/go-playground/universal-translator
```

`locales` and `universal-translator` are still needed even with one language. The validator's built-in translation package needs a *translator*, and that translator is built from these two packages.

## `validation/validation.go`

```go
package validation

import (
	"errors"
	"reflect"
	"strings"

	"github.com/go-playground/locales/en"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
)

// V is the validator used across the whole app.
var V *validator.Validate

var trans ut.Translator

func init() {
	// 1. create the validator only once
	V = validator.New(validator.WithRequiredStructEnabled())

	// 2. field names in error messages use the json tag
	V.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})

	// 3. built-in English error messages
	uni := ut.New(en.New(), en.New())
	trans, _ = uni.GetTranslator("en")
	en_translations.RegisterDefaultTranslations(V, trans)
}

// Errors turns a validation error into a field → message map.
// It returns nil if err is not a validation error.
func Errors(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace()
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // drop the struct name: RegisterRequest.email → email
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}
```

It has only two parts.

**1. `init()`** runs by itself once when the program starts:

- Create the validator only once. `WithRequiredStructEnabled()` makes `required` work properly on struct fields.
- Field names in error messages follow the `json` tag. So the message is `email is a required field`, not `Email is a required field`.
- Install the built-in English sentences. `ut.New(en.New(), en.New())` means "the fallback is English, and the supported language is English too". Then `RegisterDefaultTranslations` installs the sentences for every built-in tag.

**2. `Errors`** turns a validation error into a `field → message` map:

- The struct name at the front is dropped, so `RegisterRequest.address.city` becomes `address.city`.
- If `err` is not a validation error (or is `nil`), it returns `nil`.

Other packages only need two things: **`validation.V`** to validate, and **`validation.Errors`** to read the result.

## How to use it

The pattern is always the same:

```go
if err := validation.V.Struct(req); err != nil {
	errs := validation.Errors(err) // map[string]string: field → message
	// send errs to the user, for example as a 422 response
	return
}
// from here on, req is guaranteed to be valid
```

- `V.Struct(req)` checks every field according to its `validate` tag.
- It returns `nil` if everything is valid.
- If something is wrong, convert it with `validation.Errors(err)` so it is easy to send to the user.

## `main.go`: full example

This example shows the five most common uses: valid data, invalid data, a slice, a PATCH, and a single value.

```go
package main

import (
	"fmt"
	"maps"
	"slices"

	"toko-api/validation"
)

type Address struct {
	City    string `json:"city" validate:"required"`
	ZipCode string `json:"zip_code" validate:"required,numeric,len=5"`
}

type RegisterRequest struct {
	Username string  `json:"username" validate:"required,alphanum,min=3,max=20"`
	Email    string  `json:"email" validate:"required,email"`
	Password string  `json:"password" validate:"required,min=8,max=72"`
	Age      int     `json:"age" validate:"omitempty,gte=17,lte=100"`
	Address  Address `json:"address"`
}

type OrderItem struct {
	ProductID int `json:"product_id" validate:"required,gt=0"`
	Qty       int `json:"qty" validate:"required,gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []OrderItem `json:"items" validate:"required,min=1,dive"`
}

type UpdateProfileRequest struct {
	Bio     *string `json:"bio" validate:"omitnil,min=3,max=160"`
	Website *string `json:"website" validate:"omitnil,url"`
}

func main() {
	// 1. valid data: err is nil
	req := RegisterRequest{
		Username: "jason123",
		Email:    "jason@mail.com",
		Password: "rahasia123",
		Address:  Address{City: "Jakarta", ZipCode: "12345"},
	}
	err := validation.V.Struct(req)
	fmt.Println("1. valid register:", err)

	// 2. invalid data: turn the error into a field → message map
	req = RegisterRequest{
		Username: "jason_t!",
		Email:    "jason@",
		Password: "abc",
		Age:      12,
		Address:  Address{ZipCode: "12a"},
	}
	err = validation.V.Struct(req)
	fmt.Println("2. invalid register:")
	printErrors(err)

	// 3. slice: every item is checked because of dive
	order := CreateOrderRequest{Items: []OrderItem{
		{ProductID: 1, Qty: 2},
		{ProductID: 0, Qty: 500},
	}}
	fmt.Println("3. invalid order:")
	printErrors(validation.V.Struct(order))

	// 4. PATCH: nil fields are skipped, filled fields are still checked
	fmt.Println("4. empty patch:", validation.V.Struct(UpdateProfileRequest{}))
	bio := "hi"
	fmt.Println("   patch with a bio that is too short:")
	printErrors(validation.V.Struct(UpdateProfileRequest{Bio: &bio}))

	// 5. a single value (no struct): use V.Var
	email := "jason@"
	if err := validation.V.Var(email, "required,email"); err != nil {
		fmt.Println("5. invalid email:", email)
	}
}

// printErrors prints validation errors, sorted by field name.
func printErrors(err error) {
	errs := validation.Errors(err)
	for _, field := range slices.Sorted(maps.Keys(errs)) {
		fmt.Printf("   %s: %s\n", field, errs[field])
	}
}
```

Output:

```text
1. valid register: <nil>
2. invalid register:
   address.city: city is a required field
   address.zip_code: zip_code must be a valid numeric value
   age: age must be 17 or greater
   email: email must be a valid email address
   password: password must be at least 8 characters in length
   username: username can only contain alphanumeric characters
3. invalid order:
   items[1].product_id: product_id is a required field
   items[1].qty: qty must be 100 or less
4. empty patch: <nil>
   patch with a bio that is too short:
   bio: bio must be at least 3 characters in length
5. invalid email: jason@
```

What each example shows:

1. **Valid data.** `V.Struct` returns `nil`.
2. **Invalid data.** Every wrong field is reported at once, including fields inside the `Address` struct (`address.city`). Every sentence comes from the built-in translations, none were written by hand. `age` is checked because it is set to `12`. If it were not set, `age` would be skipped because of `omitempty`.
3. **Slice.** Because of `dive`, every item in `Items` is checked using the tags on `OrderItem`. `items[1]` is the second item, because counting starts at 0.
4. **PATCH.** Pointer fields with `omitnil` that are not set (`nil`) are skipped, so an empty struct passes. A field that is set is still checked.
5. **A single value.** For a value that is not in a struct, such as a query string `?email=...`, use `V.Var(value, "tags")`. Just check whether `err` is `nil`.

## Sending the errors as an API response

The map from `validation.Errors` can go straight into a JSON response. Here is the `json.Marshal` result for a login struct with a wrong email and an empty password:

```go
errs := validation.Errors(err)
b, _ := json.Marshal(map[string]any{"message": "validation failed", "errors": errs})
```

```json
{
  "errors": {
    "email": "email must be a valid email address",
    "password": "password is a required field"
  },
  "message": "validation failed"
}
```

The frontend just reads `errors.email` to show the message under the email field.

## Gotchas

- **Don't use `Errors` on the result of `V.Var`.** `V.Var` has no field name, so the result is odd. Test result: `map["":" must be a valid email address"]`, with an empty key and a message without a field name. For `V.Var`, just check `err != nil` and write your own message.
- **`alphanum` rejects `_`.** `jason_t` is treated as invalid. If usernames may contain `_`, built-in tags are not enough, so use a custom rule as in the Full Template chapter.
- **`required` on a number rejects `0`.** `product_id: 0` is reported as `product_id is a required field`. If `0` is a valid value, such as stock or a discount, don't use `required`.
- **Each field stops at its first failing rule.** `zip_code: "12a"` only gets the `numeric` error, not `len` as well.
- **Don't create a new validator for every validation.** The validator caches struct information, so use `validation.V`, created once in `init()`.
- **Format validation is not business validation.** Things like "email already registered" are checked in the service, because they need the database.
