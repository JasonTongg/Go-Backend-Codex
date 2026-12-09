When validation fails, the validator does not stop at the first field. The error holds **all** the failed fields at once. For each field, you can find out the field name, the rule (tag) that failed, and its parameter. This chapter explains how to read that error, and then turn it into a clean API response for the frontend.

## Two kinds of errors

The error from `validate.Struct` can come from two very different things:

| Type | When it appears | Meaning |
| --- | --- | --- |
| `validator.ValidationErrors` | Some fields failed a rule | Wrong user input → reply with status 400/422 |
| `*validator.InvalidValidationError` | `Struct(nil)`, `Struct(5)`, or the argument is not a struct | A bug in our code → reply with status 500 |

The first is the user's mistake. The second is the programmer's mistake. That is why you need to tell them apart:

```go
err := validate.Struct(req)
if err != nil {
	var invalid *validator.InvalidValidationError
	if errors.As(err, &invalid) {
		return err // a bug in our own code, not the user's fault
	}

	var verrs validator.ValidationErrors
	if errors.As(err, &verrs) {
		for _, fe := range verrs {
			fmt.Println(fe.Field(), fe.Tag(), fe.Param())
		}
	}
}
```

What this means:

- **`InvalidValidationError` = a bug in our own code.** This error appears when our code calls `validate.Struct` the wrong way, by passing something that is not a struct. A user cannot trigger it with any input. Example causes:

```go
validate.Struct(nil)            // forgot to pass the data

var req *RegisterRequest        // a pointer that was never filled (nil)
validate.Struct(req)

ids := []int{1, 2}
validate.Struct(ids)            // a slice, not a struct. Use validate.Var for this
```

  That is why the error is returned straight away (`return err`), so it later gets a `500` reply and is logged, instead of being sent to the user as "wrong input".
- `ValidationErrors` is really a `[]FieldError`, a list (slice). Each item stands for one failed field.
- `errors.As(err, &x)` means "if this error is the same kind as `x`, fill `x` with it and return `true`".

**Why use `errors.As` and not `err.(validator.ValidationErrors)`?** The second way (called a *type assertion*) forces the error to be treated as `ValidationErrors`. If the error turns out to be an `InvalidValidationError`, the program **panics** (crashes). `errors.As` just returns `false`, so it is safe.

## What you can get from each error (FieldError methods)

Each item in the error list has several methods for getting its information. The example below uses this field, filled with `"abc"`, with `RegisterTagNameFunc` already set up so field names follow JSON (see the next section):

```go
type RegisterRequest struct {
	Password string `json:"password" validate:"required,min=8"`
}
```

| Method | Result | Notes |
| --- | --- | --- |
| `Tag()` | `min` | The rule that failed. If an alias is used, this is the alias name |
| `ActualTag()` | `min` | The real rule that failed. Only differs from `Tag()` when an alias is used |
| `Param()` | `8` | The rule's parameter, always a `string` |
| `Field()` | `password` | The field name. Uses the JSON name if `RegisterTagNameFunc` is set up |
| `StructField()` | `Password` | The Go field name, always |
| `Namespace()` | `RegisterRequest.password` | The full path to the field, using names from `RegisterTagNameFunc` |
| `StructNamespace()` | `RegisterRequest.Password` | The full path to the field, using Go names |
| `Value()` | `"abc"` | The value that failed, as an `interface{}` (can be any type) |
| `Kind()` | `string` | The basic kind of the data type (`reflect.Kind`), such as string, int, slice |
| `Type()` | `string` | The full data type (`reflect.Type`) |
| `Error()` | `Key: 'RegisterRequest.password' Error:Field validation for 'password' failed on the 'min' tag` | The default message. Good for logs, **not** for showing to users |
| `Translate(trans)` | `password must be at least 8 characters in length` | A message from the translator (see the Error Messages & Translation chapter) |

The ones used most: `Field()` (which field), `Tag()` (which rule), and `Param()` (the number).

### An example using every method

The program below deliberately triggers 3 errors at once, then prints what each method returns. They were chosen so the differences between methods are visible:

- `Password`: a plain error
- `Phone`: uses the **alias** `phone_id` (an alias is a short name for a group of rules, see the Aliases & Custom Validation chapter)
- `Items[1].Qty`: a field inside a **slice**, so its path is long

```go
package main

import (
	"errors"
	"fmt"
	"reflect"
	"strings"

	"github.com/go-playground/locales/en"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
)

type Item struct {
	Qty int `json:"qty" validate:"gte=1"`
}

type RegisterRequest struct {
	Password string `json:"password" validate:"required,min=8"`
	Phone    string `json:"phone"    validate:"phone_id"`
	Items    []Item `json:"items"    validate:"dive"`
}

func main() {
	validate := validator.New(validator.WithRequiredStructEnabled())
	validate.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})
	// alias: phone_id = Indonesian mobile number starting with 08, 10-13 digits
	validate.RegisterAlias("phone_id", "startswith=08,numeric,min=10,max=13")

	// English translator (explained in the Error Messages & Translation chapter)
	enLocale := en.New()
	uni := ut.New(enLocale, enLocale)
	trans, _ := uni.GetTranslator("en")
	en_translations.RegisterDefaultTranslations(validate, trans)

	req := RegisterRequest{
		Password: "abc",                      // shorter than 8 characters
		Phone:    "0812",                     // fewer than 10 digits
		Items:    []Item{{Qty: 2}, {Qty: 0}}, // the second item has qty 0
	}

	err := validate.Struct(req)
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return
	}
	for _, fe := range verrs {
		fmt.Println("----")
		fmt.Printf("Tag()             = %s\n", fe.Tag())
		fmt.Printf("ActualTag()       = %s\n", fe.ActualTag())
		fmt.Printf("Param()           = %q\n", fe.Param())
		fmt.Printf("Field()           = %s\n", fe.Field())
		fmt.Printf("StructField()     = %s\n", fe.StructField())
		fmt.Printf("Namespace()       = %s\n", fe.Namespace())
		fmt.Printf("StructNamespace() = %s\n", fe.StructNamespace())
		fmt.Printf("Value()           = %#v\n", fe.Value())
		fmt.Printf("Kind()            = %s\n", fe.Kind())
		fmt.Printf("Type()            = %s\n", fe.Type())
		fmt.Printf("Error()           = %s\n", fe.Error())
		fmt.Printf("Translate(trans)  = %s\n", fe.Translate(trans))
	}
}
```

Output:

```text
----
Tag()             = min
ActualTag()       = min
Param()           = "8"
Field()           = password
StructField()     = Password
Namespace()       = RegisterRequest.password
StructNamespace() = RegisterRequest.Password
Value()           = "abc"
Kind()            = string
Type()            = string
Error()           = Key: 'RegisterRequest.password' Error:Field validation for 'password' failed on the 'min' tag
Translate(trans)  = password must be at least 8 characters in length
----
Tag()             = phone_id
ActualTag()       = min
Param()           = "10"
Field()           = phone
StructField()     = Phone
Namespace()       = RegisterRequest.phone
StructNamespace() = RegisterRequest.Phone
Value()           = "0812"
Kind()            = string
Type()            = string
Error()           = Key: 'RegisterRequest.phone' Error:Field validation for 'phone' failed on the 'phone_id' tag
Translate(trans)  = phone must be at least 10 characters in length
----
Tag()             = gte
ActualTag()       = gte
Param()           = "1"
Field()           = qty
StructField()     = Qty
Namespace()       = RegisterRequest.items[1].qty
StructNamespace() = RegisterRequest.Items[1].Qty
Value()           = 0
Kind()            = int
Type()            = int
Error()           = Key: 'RegisterRequest.items[1].qty' Error:Field validation for 'qty' failed on the 'gte' tag
Translate(trans)  = qty must be 1 or greater
```

What this output shows:

- **`Tag()` vs `ActualTag()`** (second error): `Tag()` holds the alias name we wrote (`phone_id`). `ActualTag()` holds the real rule inside the alias that actually failed (`min`). `Param()` follows that real rule (`10`). For plain tags, both are the same.
- **`Field()` vs `Namespace()`** (third error): `Field()` is just `qty`, so you can't tell which item. `Namespace()` holds the full path `items[1].qty`, so it is clearly the second item (indexes start at 0).
- **The `Struct...` versions** always use Go names (`Password`, `Items[1].Qty`), even when `RegisterTagNameFunc` is set up.
- **`Value()`** holds the value the user sent, with its original type: `"abc"` (string) and `0` (int).
- **`Error()`** also uses names from `RegisterTagNameFunc` (`password`), and for an alias it names the alias (`phone_id`).

### What each one is used for

In practice these methods serve two purposes: **messages for the user** and **logs for developers**.

| Method | Used for | Example use |
| --- | --- | --- |
| `Namespace()` | the field name in the API response | `"items[1].qty"` so the frontend knows which input to mark red |
| `Translate(trans)` | a ready-made message for the user | `"qty must be 1 or greater"` |
| `Tag()` + `Param()` | building your own message with a `switch` | `case "min": "at least " + fe.Param()` (see the section below) |
| `Kind()` | picking the right sentence for `min`/`max` | string: "at least 8 characters", int: "at least 17" |
| `StructNamespace()` | logs for developers | Go names are easier to search for in the code |
| `StructField()` | recognising a specific field in Go code | hiding the `Password` value in logs |
| `Value()` | logging the wrong value | helps find out what input the user sent |
| `ActualTag()` | knowing the real rule behind an alias | log: `phone_id` failed because of `min` |
| `Error()` | a quick unformatted log line | `log.Println(fe.Error())` |
| `Type()` | rarely used | telling special types like `time.Time` apart |

An example using several methods at once: one part for the reply to the user, one for the log.

```go
for _, fe := range verrs {
	// 1. for the user: the JSON field name + an easy-to-read message
	resp = append(resp, FieldErr{
		Field:   fieldPath(fe),       // from Namespace(): "items[1].qty"
		Message: fe.Translate(trans), // "qty must be 1 or greater"
	})

	// 2. for developers: the Go name + the real rule + the value
	value := fe.Value()
	if fe.StructField() == "Password" {
		value = "***" // never write a password to the logs
	}
	log.Printf("validation failed: field=%s tag=%s actual=%s param=%s value=%v",
		fe.StructNamespace(), fe.Tag(), fe.ActualTag(), fe.Param(), value)
}
```

**Gotcha:** `Value()` holds whatever the user sent, including passwords, card numbers, or tokens. Hide them before writing to the logs, as in the example above.

## Field names in errors that match JSON

By default, `Field()` holds the Go field name (`Password`). But the frontend knows the JSON name (`password`). If the server replies with `Password`, the frontend cannot match it to the input in the form.

The fix: register this function **once** during setup (a line-by-line explanation is in the Introduction & Setup chapter):

```go
validate.RegisterTagNameFunc(func(f reflect.StructField) string {
	name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
	if name == "-" {
		return ""
	}
	return name
})
```

Things to remember:

- **Call it before the first validation.** The validator stores (caches) information about every struct it has checked. Structs that are already stored do not change if this function is set up later.
- **If the function returns `""`**, the Go name is used. Or, if you use the `WithTagNameFuncBlankOmit()` option, that field is left out of the full path (`Namespace()`).
- **Tag parameters still use the Go name.** For example, `eqfield=Password` is still written `Password`, not `password`.

## Building the API response

A common reply shape: one `field → message` map, or a list (array) of objects holding the field and its message. The example below uses the array shape:

```go
type FieldErr struct {
	Field   string `json:"field"`
	Message string `json:"message"`
}

func toFieldErrors(err error) []FieldErr {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make([]FieldErr, 0, len(verrs))
	for _, fe := range verrs {
		out = append(out, FieldErr{Field: fieldPath(fe), Message: message(fe)})
	}
	return out
}

// "RegisterRequest.items[0].qty" → "items[0].qty"
func fieldPath(fe validator.FieldError) string {
	ns := fe.Namespace()
	if i := strings.IndexByte(ns, '.'); i >= 0 {
		return ns[i+1:]
	}
	return ns
}
```

How it works:

- `toFieldErrors` turns a validation error into a list of `FieldErr`. If the error is not a validation error, the result is `nil`.
- `fieldPath` removes the struct name at the front. `RegisterRequest.items[0].qty` becomes `items[0].qty`, because the frontend does not need to know our Go struct name.
- `message` builds a sentence for the user (an example is in the next section).

The JSON sent to the frontend:

```json
{
  "message": "validation failed",
  "errors": [
    { "field": "email", "message": "email must be a valid email address" },
    { "field": "items[0].qty", "message": "qty must be 1 or greater" }
  ]
}
```

**Why use `Namespace()` and not `Field()`?** For nested data (a struct inside a struct, or a slice), `Field()` only holds `qty`. The frontend cannot tell which item's `qty` it is. `Namespace()` holds the full path, `items[0].qty`, so it is clear the first item is wrong.

## Writing your own messages with a switch

If you don't use a translator (the Error Messages & Translation chapter), you can build the message yourself from `Tag()` and `Param()`:

```go
func message(fe validator.FieldError) string {
	switch fe.Tag() {
	case "required":
		return fe.Field() + " is required"
	case "email":
		return fe.Field() + " must be a valid email"
	case "min":
		if fe.Kind() == reflect.String {
			return fmt.Sprintf("%s must be at least %s characters", fe.Field(), fe.Param())
		}
		return fmt.Sprintf("%s must be at least %s", fe.Field(), fe.Param())
	case "max":
		return fmt.Sprintf("%s must be at most %s", fe.Field(), fe.Param())
	case "oneof":
		return fmt.Sprintf("%s must be one of: %s", fe.Field(), fe.Param())
	case "eqfield":
		return fe.Field() + " does not match " + fe.Param()
	default:
		return fe.Field() + " is invalid"
	}
}
```

Why does `min` check `Kind()` first? Because `min` means different things depending on the type:

- string: the number of characters ("at least 8 characters")
- number: its value ("at least 17")
- slice: how many items it holds

## Which HTTP status to use

| Case | Status |
| --- | --- |
| The body is not valid JSON, or could not be read (decoded) | `400 Bad Request` |
| The JSON is valid, but validation failed | `422 Unprocessable Entity` (or `400`, as long as it is consistent across the whole API) |
| `InvalidValidationError` | `500`, and logged because it is a bug |

An example in a handler, one status for each row of the table above:

```go
var req RegisterRequest
if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
	http.Error(w, "body is not valid JSON", http.StatusBadRequest) // 400
	return
}

err := validate.Struct(req)
var invalid *validator.InvalidValidationError
switch {
case errors.As(err, &invalid):
	log.Printf("bug: validate.Struct called wrongly: %v", err) // write to log
	http.Error(w, "internal server error", http.StatusInternalServerError) // 500
	return
case err != nil:
	// wrong user input: send the list of invalid fields
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusUnprocessableEntity) // 422
	json.NewEncoder(w).Encode(map[string]any{
		"message": "validation failed",
		"errors":  toFieldErrors(err),
	})
	return
}
```

**In short:** keep errors caused by bugs (500) separate from errors caused by user input (400/422). For user input, send the list of invalid fields with their messages, and use `Namespace()` so the frontend knows exactly which field is wrong.
