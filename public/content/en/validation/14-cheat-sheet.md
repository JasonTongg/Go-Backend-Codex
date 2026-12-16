A quick-lookup summary of validator syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every result on this page was produced by running `github.com/go-playground/validator/v10` v10.30.6.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Setting up and calling the validator",
      "hint": "validator.New · Struct · Var",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Create a validator",
          "hint": "validator.New · WithRequiredStructEnabled",
          "q": "Which setup do you need?",
          "options": [
            {
              "label": "The standard setup for a new app",
              "hint": "WithRequiredStructEnabled",
              "cards": [
                "Creating the validator / With WithRequiredStructEnabled ★"
              ]
            },
            {
              "label": "Error field names follow the JSON names",
              "hint": "RegisterTagNameFunc",
              "cards": [
                "Creating the validator / Field names follow JSON ★"
              ]
            },
            {
              "label": "Also check lowercase fields",
              "hint": "WithPrivateFieldValidation",
              "cards": [
                "Creating the validator / Also check lowercase fields"
              ]
            },
            {
              "label": "Keep old code with no options",
              "hint": "validator.New()",
              "cards": [
                "Creating the validator / Without options"
              ]
            }
          ]
        },
        {
          "label": "Validate some data",
          "hint": "Struct · Var · VarWithValue · ValidateMap",
          "q": "What does the data look like?",
          "options": [
            {
              "label": "A JSON body with many fields (a struct)",
              "hint": "validate.Struct",
              "cards": [
                "Calling the validator / Struct ★"
              ]
            },
            {
              "label": "A single value, such as a path parameter or query string",
              "hint": "validate.Var",
              "cards": [
                "Calling the validator / Var ★"
              ]
            },
            {
              "label": "Two separate values compared with each other",
              "hint": "VarWithValue",
              "cards": [
                "Calling the validator / VarWithValue"
              ]
            },
            {
              "label": "Dynamic data in a map, no struct",
              "hint": "ValidateMap",
              "cards": [
                "Calling the validator / A map without a struct"
              ]
            },
            {
              "label": "The rule needs data from the request or a database",
              "hint": "StructCtx",
              "cards": [
                "Calling the validator / With a context"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Checking only some of the fields",
      "hint": "StructPartial · StructExcept · StructFiltered",
      "q": "Which fields do you want to check?",
      "options": [
        {
          "label": "All the fields",
          "hint": "validate.Struct",
          "cards": [
            "Checking only some fields / All fields ★"
          ]
        },
        {
          "label": "Only the fields I name",
          "hint": "StructPartial",
          "cards": [
            "Checking only some fields / Only these fields"
          ]
        },
        {
          "label": "Everything except a few fields",
          "hint": "StructExcept",
          "cards": [
            "Checking only some fields / Everything except these fields"
          ]
        },
        {
          "label": "Picked by a function depending on a condition",
          "hint": "StructFiltered",
          "cards": [
            "Checking only some fields / Decided by a function"
          ]
        }
      ]
    },
    {
      "label": "Deciding what is required or optional",
      "hint": "required · omitempty · required_if",
      "q": "What is the case?",
      "options": [
        {
          "label": "The field must be filled in",
          "hint": "required",
          "cards": [
            "Required or optional / Required: required ★"
          ]
        },
        {
          "label": "Optional, but valid if filled in",
          "hint": "omitempty",
          "cards": [
            "Required or optional / May be empty: omitempty ★"
          ]
        },
        {
          "label": "PATCH: not sent means leave it alone",
          "hint": "*string + omitnil",
          "cards": [
            "Required or optional / Pointers for PATCH: omitnil"
          ]
        },
        {
          "label": "Empty in any form counts as not filled in",
          "hint": "omitzero",
          "cards": [
            "Required or optional / Empty in any form: omitzero"
          ]
        },
        {
          "label": "A value of 0 or false must stay valid",
          "hint": "*int + required",
          "cards": [
            "Required or optional / 0 and false allowed: pointer + required"
          ]
        },
        {
          "label": "Required only in certain conditions",
          "hint": "required_if · required_with · excluded_unless",
          "q": "What is the condition?",
          "options": [
            {
              "label": "Required when another field has a given value",
              "hint": "required_if",
              "cards": [
                "Conditionally required / Required when a value matches: required_if ★"
              ]
            },
            {
              "label": "Required unless another field has a given value",
              "hint": "required_unless",
              "cards": [
                "Conditionally required / Required unless a value matches: required_unless"
              ]
            },
            {
              "label": "Required when another field is filled in",
              "hint": "required_with",
              "cards": [
                "Conditionally required / Required when another field is filled in: required_with"
              ]
            },
            {
              "label": "At least one of several fields must be filled in",
              "hint": "required_without",
              "cards": [
                "Conditionally required / At least one: required_without ★"
              ]
            },
            {
              "label": "The field must be empty unless a condition holds",
              "hint": "excluded_unless",
              "cards": [
                "Conditionally required / Must be empty: excluded_unless"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Limiting what a field can hold",
      "hint": "min · max · gte · oneof · email",
      "q": "What do you want to limit?",
      "options": [
        {
          "label": "Length or count",
          "hint": "min · max · len",
          "q": "Which one?",
          "options": [
            {
              "label": "Text length with a minimum and maximum",
              "hint": "min=3,max=100",
              "cards": [
                "Length and value limits / Text length: min/max ★"
              ]
            },
            {
              "label": "Text length must be exactly this long",
              "hint": "len=5",
              "cards": [
                "Length and value limits / Exact length: len"
              ]
            },
            {
              "label": "Number of items in a slice",
              "hint": "min=1,max=50",
              "cards": [
                "Length and value limits / Number of slice elements"
              ]
            }
          ]
        },
        {
          "label": "Number limits, such as age or price",
          "hint": "gte · lte",
          "cards": [
            "Length and value limits / Number limits: gte/lte ★"
          ]
        },
        {
          "label": "Only one of a fixed list of choices",
          "hint": "oneof=a b c",
          "cards": [
            "Length and value limits / Fixed choices: oneof ★"
          ]
        },
        {
          "label": "A specific format",
          "hint": "email · http_url · uuid4 · datetime · e164",
          "q": "Which format?",
          "options": [
            {
              "label": "An email address",
              "hint": "email",
              "cards": [
                "Formats / Email ★"
              ]
            },
            {
              "label": "A website address (URL)",
              "hint": "http_url",
              "cards": [
                "Formats / URL"
              ]
            },
            {
              "label": "A UUID",
              "hint": "uuid4",
              "cards": [
                "Formats / UUID"
              ]
            },
            {
              "label": "A number that is still text",
              "hint": "number · numeric",
              "cards": [
                "Formats / Numbers in text: number vs numeric"
              ]
            },
            {
              "label": "A date written as text",
              "hint": "datetime=2006-01-02",
              "cards": [
                "Formats / Dates: datetime"
              ]
            },
            {
              "label": "An international phone number",
              "hint": "e164",
              "cards": [
                "Formats / Phone numbers: e164"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Comparing with another field",
      "hint": "eqfield · gtfield · nefield · eqcsfield",
      "q": "How should they compare?",
      "options": [
        {
          "label": "Must be equal, such as a password confirmation",
          "hint": "eqfield",
          "cards": [
            "Comparing with another field / Must match: eqfield ★"
          ]
        },
        {
          "label": "Must be greater, such as an end date",
          "hint": "gtfield",
          "cards": [
            "Comparing with another field / Greater than: gtfield ★"
          ]
        },
        {
          "label": "Must be different, such as a new password",
          "hint": "nefield",
          "cards": [
            "Comparing with another field / Must differ: nefield"
          ]
        },
        {
          "label": "The other field is in a different struct",
          "hint": "eqcsfield",
          "cards": [
            "Comparing with another field / A field in another struct: eqcsfield"
          ]
        }
      ]
    },
    {
      "label": "Nested data, lists, and maps",
      "hint": "dive · keys · endkeys",
      "q": "What shape is the data?",
      "options": [
        {
          "label": "A struct inside a struct",
          "hint": "validate.Struct",
          "cards": [
            "Nested structs, slices, and maps / A struct inside a struct ★"
          ]
        },
        {
          "label": "A pointer to a struct that may be absent",
          "hint": "*Address · required",
          "cards": [
            "Nested structs, slices, and maps / A pointer to a struct"
          ]
        },
        {
          "label": "A list of structs, such as order items",
          "hint": "dive",
          "cards": [
            "Nested structs, slices, and maps / A slice of structs: dive ★"
          ]
        },
        {
          "label": "A list of structs whose items are not being checked",
          "hint": "tanpa dive",
          "cards": [
            "Nested structs, slices, and maps / A slice of structs without dive"
          ]
        },
        {
          "label": "A list of strings, such as tags",
          "hint": "unique · dive",
          "cards": [
            "Nested structs, slices, and maps / A slice of strings"
          ]
        },
        {
          "label": "A map: check only the values",
          "hint": "dive · gt=0",
          "cards": [
            "Nested structs, slices, and maps / Maps: check each value"
          ]
        },
        {
          "label": "A map: check both keys and values",
          "hint": "dive · keys · endkeys",
          "cards": [
            "Nested structs, slices, and maps / Maps: check keys and values"
          ]
        }
      ]
    },
    {
      "label": "Reading and showing errors",
      "hint": "errors.As · ValidationErrors · Translate",
      "q": "What do you want to do with the error?",
      "options": [
        {
          "label": "Get the list of failed fields",
          "hint": "errors.As · ValidationErrors",
          "cards": [
            "Reading errors / errors.As into ValidationErrors ★"
          ]
        },
        {
          "label": "A short way for examples or tests",
          "hint": "err.(validator.ValidationErrors)",
          "cards": [
            "Reading errors / A direct type assertion"
          ]
        },
        {
          "label": "Tell program bugs from bad user input",
          "hint": "InvalidValidationError",
          "cards": [
            "Reading errors / Telling bugs from bad input ★"
          ]
        },
        {
          "label": "Show the full path for nested data",
          "hint": "fe.Namespace",
          "cards": [
            "Reading errors / The full path for nested data"
          ]
        },
        {
          "label": "Produce ready-to-show messages for users",
          "hint": "fe.Translate",
          "cards": [
            "Reading errors / Ready-to-show messages: Translate"
          ]
        }
      ]
    },
    {
      "label": "Writing your own rules",
      "hint": "RegisterValidation · RegisterAlias",
      "q": "What kind of rule is it?",
      "options": [
        {
          "label": "Give a short name to a combination of tags",
          "hint": "RegisterAlias",
          "cards": [
            "Your own rules / Alias: a name for a tag combination"
          ]
        },
        {
          "label": "A new tag for one field",
          "hint": "RegisterValidation",
          "cards": [
            "Your own rules / A new tag: RegisterValidation ★"
          ]
        },
        {
          "label": "A new tag that takes a parameter",
          "hint": "RegisterValidation + fl.Param",
          "cards": [
            "Your own rules / A new tag with a parameter"
          ]
        },
        {
          "label": "A rule that involves several fields at once",
          "hint": "RegisterStructValidation",
          "cards": [
            "Your own rules / A rule for the whole struct ★"
          ]
        },
        {
          "label": "A rule that needs request or database data",
          "hint": "RegisterValidationCtx",
          "cards": [
            "Your own rules / Rules that need request data"
          ]
        },
        {
          "label": "A wrapper-type field such as sql.NullString",
          "hint": "RegisterCustomTypeFunc",
          "cards": [
            "Your own rules / Wrapper types: RegisterCustomTypeFunc"
          ]
        }
      ]
    }
  ]
}
```

## Structs and variables used

```go
// created once, reused across the whole application
var validate = validator.New(validator.WithRequiredStructEnabled())

type RegisterRequest struct {
	Name     string `json:"name" validate:"required,min=3,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Age      int    `json:"age" validate:"gte=17,lte=120"`
	Password string `json:"password" validate:"required,min=8"`
}

type Address struct {
	City    string `validate:"required"`
	ZipCode string `validate:"required,len=5"`
}

type User struct {
	Name     string `validate:"required,min=3"`
	Email    string `validate:"required,email"`
	Password string `validate:"required,min=8"`
	Pickup   bool   // true = collected in store, no address needed
	Address  Address
}

type Item struct {
	ProductID string `json:"product_id" validate:"required"`
	Qty       int    `json:"qty" validate:"gte=1"`
}
```

Unless a card says otherwise, `RegisterTagNameFunc` is not installed, so error field names use the Go names (`Name`, not `name`). Cards that use a small struct declare it right in the card, so its tags are visible.

## Creating the validator

**What it is for:** setting up the validator once when the application starts, then sharing it across every handler.

**Input:** none.

<div class="versions">

#### With WithRequiredStructEnabled ★

`validator.New(...)` creates the validator. The arguments are options (extra settings).

- `WithRequiredStructEnabled()` makes `required` also apply to fields that hold another struct (such as `Address Address \`validate:"required"\``).
- The next major version (v11) makes this the default, so turn it on now.

**Use it when:** always. This is the standard way to create the validator.

**Watch out:** create it **only once**, in a global variable or during setup. The validator caches the rules of every struct it has already checked. Creating a new one per request throws that cache away and everything is parsed from scratch again.

```go
var validate = validator.New(
	validator.WithRequiredStructEnabled(),
)
// Address empty, the field is tagged
// required:
// User.Address fails on 'required'
```

#### Without options

`validator.New()` with no options. Every tag still works, except `required` on a field that holds a struct.

- `required` on a struct field is **silently ignored**. Errors only come from the fields inside it.

**Use it when:** better not. This version only belongs in old code.

**Watch out:** the error points at the wrong field (`City`), when what we meant is that the whole `Address` is missing.

```go
var validate = validator.New()
// Address empty, the field is tagged
// required:
// User.Address.City fails on 'required'
// (required on Address is ignored)
// User.Address.ZipCode fails on 'required'
```

#### Also check lowercase fields

Fields that start with a lowercase letter (such as `pin`) are skipped by default. `WithPrivateFieldValidation()` checks them too.

**Use it when:** validating internal structs that keep data in lowercase fields.

**Watch out:** for APIs you usually do not need it, because JSON cannot fill lowercase fields either.

```go
var validate = validator.New(
	validator.WithRequiredStructEnabled(),
	validator.WithPrivateFieldValidation(),
)
// pin string `validate:"len=6,numeric"` set
// to "12ab":
// without the option
//   → <nil> (pin is skipped)
// with the option
//   → Account.pin fails on 'len'
```

#### Field names follow JSON ★

`RegisterTagNameFunc` tells the validator which name to use in errors. This function takes the name from the `json` tag.

- `strings.SplitN(..., ",", 2)[0]` drops parts like `,omitempty`.
- `json:"-"` returns `""`, so that field keeps its Go name.

**Use it when:** building an API. The frontend knows `email`, not `Email`, so the message can be attached to the right input.

**Watch out:** register it **before** the first validation. A struct that was already checked keeps its old names. Tag parameters such as `eqfield=Password` still use Go names.

```go
validate.RegisterTagNameFunc(func(
	f reflect.StructField,
) string {
	name := strings.SplitN(
		f.Tag.Get("json"),
		",",
		2,
	)[0]
	if name == "-" {
		return ""
	}
	return name
})
// before: RegisterRequest.Email fails on
// 'email'
// after: RegisterRequest.email fails on
// 'email'
```

</div>

**Recommendation:** one global validator with `WithRequiredStructEnabled()`, plus `RegisterTagNameFunc` when building an API. Details in [Introduction & Setup](#validation--pengantar).

## Calling the validator

**What it is for:** checking a request body, a path parameter, a query string, or two values that must match.

**Input:** `req` = `RegisterRequest`, `id` = string from the URL, `confirm`, `pw` = strings, `ctx` = the request context, `data`, `rules` = `map[string]any`.

<div class="versions">

#### Struct ★

Checks every field of the struct against its `validate` tag.

- You can pass the struct (`req`) or a pointer (`&req`); the result is the same.
- All failing fields are collected at once. One field gives at most one error (tags stop at the first failure).

**Use it when:** a JSON body with many fields.

**Watch out:** if you pass something that is not a struct (`nil`, a number, a nil pointer), the error is `*validator.InvalidValidationError`, not a list of fields. That is a bug in the code, not bad input.

```go
err := validate.Struct(req)
// req = {Name: "Jo", Email: "jo@", Age: 15,
// Password: "123"}
// RegisterRequest.Name fails on 'min'
// RegisterRequest.Email fails on 'email'
// RegisterRequest.Age fails on 'gte'
// RegisterRequest.Password fails on 'min'
```

#### Var ★

Checks **a single value** with rules written exactly as in a tag.

**Use it when:** a path parameter (`/users/{id}`), a query string (`?page=2`), or a plain variable. No need to create a struct for one value.

**Watch out:** an error from `Var` has no field name (`Key: ''`), so write the user message yourself, for example `"id must be a number"`.

```go
err := validate.Var(id, "required,numeric")
// id = "42"  → <nil>
// id = "abc"
//   → Key: '' Error:Field validation for ''
//   failed on the 'numeric' tag
```

#### VarWithValue

Compares two values that are not struct fields. The order is: the value being checked, the value to compare with, the rule.

- The tags to use are the field comparison tags: `eqfield`, `nefield`, `gtfield`, `gtefield`, `ltfield`, `ltefield`.

**Use it when:** a password confirmation or a date range that arrives as separate variables.

**Watch out:** if both values live in the same struct, just write it in the tag: `eqfield=Password`.

```go
err := validate.VarWithValue(
	confirm,
	pw,
	"eqfield",
)
// confirm = "rahasia12", pw = "rahasia123"
//   → fails on 'eqfield'
// confirm = pw → <nil>
```

#### With a context

The `StructCtx` version (also `VarCtx`, `VarWithValueCtx`) passes a `context` to your own rules registered with `RegisterValidationCtx`.

**Use it when:** your rule needs data from the request, such as a list of banned usernames, the tenant, or a database connection.

**Watch out:** built-in tags never use the context. Without the `Ctx` version, rules that read the context receive an empty context.

```go
err := validate.StructCtx(ctx, req)
```

#### A map without a struct

`ValidateMap` checks a `map[string]any` against rules that are also written as a map.

- The result is **not** an `error` but a map: key = the failing field, value = its error.

**Use it when:** dynamic data whose fields are not fixed, so no struct can be written for it.

**Watch out:** rarely needed. For an API body, a struct is clearer and safer.

```go
errs := validate.ValidateMap(data, rules)
// data = {"email": "x", "age": 15}
// rules = {"email": "required,email",
// "age": "gte=17"}
// len(errs) = 2: errs["email"] fails on
// 'email', errs["age"] fails on 'gte'
```

</div>

**Recommendation:** `Struct` for a JSON body, `Var` for a single value from the URL. Details in [Validating Variables & Structs](#validation--var-struct).

## Checking only some fields

**What it is for:** multi-step forms (wizards), edit pages that do not require every field, or fields that are only required in certain situations.

**Input:** `u` = `User{Name: "Jason", Email: "jason@mail.com", Password: "", Pickup: true}` (password and address empty).

<div class="versions">

#### All fields ★

`Struct` checks every field, including the contents of `Address`.

**Use it when:** most cases. If an endpoint needs different rules, a separate request struct is usually cleaner than checking part of one.

```go
err := validate.Struct(u)
// User.Password fails on 'required'
// User.Address.City fails on 'required'
// User.Address.ZipCode fails on 'required'
```

#### Only these fields

`StructPartial` checks only the fields you name. Fields of a nested struct are written with a dot: `"Address.City"`.

**Use it when:** a multi-step form. Step 1 is only name and email; the address comes in a later step.

**Watch out:** a wrong name (a typo, the JSON name `"name"`, or just `"Address"` without a field) is **not an error**. That field is silently not checked, so the result looks like a pass.

```go
err := validate.StructPartial(
	u,
	"Name",
	"Email",
)
// <nil>
err = validate.StructPartial(
	u,
	"Address.City",
	"Address.ZipCode",
)
// User.Address.City fails on 'required'
// User.Address.ZipCode fails on 'required'
```

#### Everything except these fields

`StructExcept` is the opposite of `StructPartial`: everything is checked except the fields you name.

**Use it when:** the profile edit page reuses the sign-up struct, but the password is not required.

**Watch out:** the same naming trap as `StructPartial`. A wrong name is not an error, so the field you wanted to skip is checked after all.

```go
err := validate.StructExcept(u, "Password")
// User.Address.City fails on 'required'
// User.Address.ZipCode fails on 'required'
```

#### Decided by a function

`StructFiltered` calls your function for every field with its path (such as `"User.Address.City"`).

- `return true` = **skip** that field, `false` = check it.
- The path **starts with the struct name** (`User.`), unlike `StructPartial`/`StructExcept`.

**Use it when:** the rule depends on a condition or a pattern, such as "skip every address field when the order is collected in store".

```go
err := validate.StructFiltered(u, func(
	ns []byte,
) bool {
	field := string(ns)
	if field == "User.Password" {
		return true
	}
	return u.Pickup && strings.HasPrefix(
		field,
		"User.Address",
	)
})
// <nil>
```

</div>

**Recommendation:** use `Struct` with a separate request struct per endpoint. Keep `StructPartial`/`StructExcept` for multi-step forms, and always test them with deliberately bad data. Details in [Validating Variables & Structs](#validation--var-struct).

## Required or optional

**What it is for:** deciding which fields must be filled in and which may stay empty, including for PATCH endpoints.

**Input:** `nick` = string, `tags` = `[]string`. The two pointer cards read `body` (`[]byte`), the JSON body of the request, and change `user` / `product`, the existing data already loaded from the database.

**Why a pointer?** `json.Unmarshal` fills a field that is missing from the JSON with its zero value. With a plain `string`, "not sent" and "sent empty" both become `""`, so you can't tell them apart. With `*string`, a field that was not sent stays `nil`:

| JSON body | `Bio string` | `Bio *string` |
|---|---|---|
| `{}` | `""` | `nil` |
| `{"bio": ""}` | `""` | pointer to `""` |
| `{"bio": "Loves coffee"}` | `"Loves coffee"` | pointer to `"Loves coffee"` |

The same goes for `int` (`0`) and `bool` (`false`). The cards leave out the `json` tag to keep lines short. `encoding/json` matches key names without caring about upper or lower case, so `bio` goes into `Bio` and `isActive` into `IsActive`.

<div class="versions">

#### Required: required ★

`required` fails when the value is the zero value: `""`, `0`, `false`, or `nil`.

- Put it **first**. If `required` fails, the tags after it are not checked.

**Use it when:** fields that must be filled in, such as name, email, password.

**Watch out:** on an `int` it rejects `0` and on a `bool` it rejects `false`, even though those values are sometimes valid (stock 0, an inactive product). For slices and pointers only `nil` is rejected: an empty slice `[]` still passes.

```go
type Req struct {
	Nickname string `validate:"required,min=3"`
}
err := validate.Struct(Req{Nickname: nick})
// nick = ""
//   → Req.Nickname fails on 'required'
// nick = "ab" → Req.Nickname fails on 'min'
// nick = "jason" → <nil>
```

#### May be empty: omitempty ★

`omitempty` means "if it is empty, skip every rule after this". If it is filled in, the rules are still checked.

**Use it when:** an optional field that must be correct when given, such as a nickname or a second phone number.

**Watch out:** on pointers and slices, `omitempty` only looks at `nil`. An empty slice `[]` and a pointer to `""` are still checked.

```go
type Req struct {
	Nickname string `validate:"omitempty,min=3"`
}
err := validate.Struct(Req{Nickname: nick})
// nick = ""      → <nil> (skipped)
// nick = "ab" → Req.Nickname fails on 'min'
// nick = "jason" → <nil>
```

#### Pointers for PATCH: omitnil

`omitnil` only skips `nil`. A pointer to `""` is still checked.

- A field that is **not sent** (`{}`) stays `nil` → skipped. Meaning: leave the bio unchanged.
- A field sent as `""` becomes a pointer to `""` → still checked, so `min=3` rejects it.
- After it passes, change the data **only when the pointer is not `nil`**, and read the value with `*req.Bio`.

**Use it when:** a PATCH endpoint, where "not sent" means leave it unchanged, but "sent empty" must be rejected.

**Watch out:** on a plain `string` (not a pointer), `omitnil` does nothing: `""` is checked as if the tag were not there.

```go
type UpdateProfile struct {
	Bio *string `validate:"omitnil,min=3"`
}
var req UpdateProfile
err := json.Unmarshal(body, &req)
// (check err), then:
err = validate.Struct(req)
// {}       → <nil> (Bio is nil, skipped)
// {"bio": ""}
//   → UpdateProfile.Bio fails on 'min'
// {"bio": "Loves coffee"} → <nil>

// after it passes: change only what was sent
if req.Bio != nil {
	user.Bio = *req.Bio
}
```

#### Empty in any form: omitzero

`omitzero` skips every kind of empty value, including an empty slice `[]`, which `omitempty` still checks.

**Use it when:** the frontend sometimes sends `[]` and sometimes leaves the field out, and both mean "not filled in".

```go
type Filter struct {
	Tags []string `validate:"omitzero,min=1"`
}
err := validate.Struct(Filter{Tags: tags})
// tags = []string{}
//   → <nil> (with omitempty: fails on
//   'min')
// tags = nil        → <nil>
```

#### 0 and false allowed: pointer + required

With a pointer, "not sent" (`nil`) can be told apart from "sent as 0/false". On a plain `int` or `bool`, `required` rejects `0` and `false`, so a stock of 0 could not be saved.

- Field missing from the JSON → `nil` → fails `required`.
- Sent as `0` or `false` → a pointer to `0`/`false` → passes `required`.
- After it passes, the pointer is never `nil`, so `*req.Stock` is safe to read.

**Use it when:** stock that may be 0, an active flag that may be `false`, a discount price of 0.

**Watch out:** don't read `*req.Stock` before validating. If the field was not sent, the pointer is `nil` and the program panics with `invalid memory address or nil pointer dereference`.

```go
type UpdateProduct struct {
	Stock    *int  `validate:"required,gte=0"`
	IsActive *bool `validate:"required"`
}
var req UpdateProduct
err := json.Unmarshal(body, &req)
// (check err), then:
err = validate.Struct(req)
// {"stock": 0, "isActive": false}
//   → <nil> (0 and false are valid)
// {"stock": 5}
//   → UpdateProduct.IsActive fails on
//   'required'
// {"stock": -1, "isActive": true}
//   → UpdateProduct.Stock fails on 'gte'

// after it passes: the pointers are not nil
product.Stock = *req.Stock
product.IsActive = *req.IsActive
```

</div>

**Recommendation:** `required` for required fields, `omitempty` for optional ones. You only need `omitnil` and pointers for PATCH or for valid 0/false values. Details in [Tag Syntax](#validation--syntax-tag).

## Length and value limits

**What it is for:** the length of names and passwords, an age limit, the number of items in a cart, a status that only allows certain values.

**Input:** `name`, `code`, `status` = strings, `age` = int, `items` = `[]string`.

<div class="versions">

#### Text length: min/max ★

On a `string`, `min` and `max` count **characters** (letters), not bytes. `"héllo"` counts as 5.

**Use it when:** names, usernames, passwords, titles.

**Watch out:** `min`/`max` mean different things per type: on numbers they mean the value, on slices they mean the number of elements.

```go
err := validate.Var(
	name,
	"required,min=3,max=100",
)
// name = "Jo"    → fails on 'min'
// name = "Jason" → <nil>
```

#### Exact length: len

`len=5` means the length must be **exactly** 5 characters (or exactly 5 elements for a slice).

**Use it when:** postal codes, OTP codes, national ID numbers, country codes.

**Watch out:** `len` only counts length. `"abcde"` passes `len=5` as a postal code. Add `numeric` if it must be digits.

```go
err := validate.Var(code, "len=5,numeric")
// code = "1234"  → fails on 'len'
// code = "40115" → <nil>
```

#### Number limits: gte/lte ★

On numbers, `gte=17` means the value is ≥ 17 and `lte=120` means ≤ 120. `gt`/`lt` are the versions without "or equal" (`gt=0` = must be more than 0).

**Use it when:** age, quantity, price, page number.

**Watch out:** on a `string`, `gte`/`lte` compare the **text length**, even when it holds a number. `"100"` passes `lte=5` because its length is 3. Convert it to an `int` before checking.

```go
err := validate.Var(age, "gte=17,lte=120")
// age = 15 → fails on 'gte'
// age = 25 → <nil>
```

#### Number of slice elements

On a slice, `min=1` means at least 1 element and `max=50` means at most 50 elements.

**Use it when:** a cart with at least 1 product, at most 10 tags.

**Watch out:** `required` on a slice only rejects `nil`, so `[]` passes. For "at least one element", use `min=1`.

```go
err := validate.Var(
	items,
	"required,min=1,max=50",
)
// items = []string{} → fails on 'min'
```

#### Fixed choices: oneof ★

`oneof` means the value must be one of the list. The choices are separated by **spaces**.

- Works on strings and numbers: `oneof=1 2 3`.

**Use it when:** a status, role, payment method, sort order.

**Watch out:** it is case-sensitive (`"PAID"` fails). Use `oneofci` if case may differ. `""` fails too, so put `omitempty` in front if the field is optional.

```go
err := validate.Var(
	status,
	"oneof=pending paid cancelled",
)
// status = "refunded" → fails on 'oneof'
// status = "PAID"     → fails on 'oneof'
// status = "paid"     → <nil>
```

</div>

**Recommendation:** `min`/`max` for text, `gte`/`lte` for numbers, `oneof` for fixed choices. The full list is in [Built-in Tags](#validation--tag-bawaan).

## Formats

**What it is for:** making sure a text value is an email, URL, UUID, number, date, or phone number before saving it.

**Input:** `email`, `link`, `id`, `amount`, `date`, `phone` = strings.

<div class="versions">

#### Email ★

`email` checks the shape of an email address.

**Use it when:** sign-up, login, contact forms.

**Watch out:** `""` fails `email`, so an optional field needs `omitempty,email`. The validator does not trim spaces: clean the value first with `strings.TrimSpace`.

```go
err := validate.Var(email, "required,email")
// email = "jo@"         → fails on 'email'
// email = "jo@mail.com" → <nil>
```

#### URL

- `url`: a scheme is required (`https://`, `ftp://`, and so on). Plain `example.com` fails.
- `http_url`: only `http://` or `https://`.

**Use it when:** website links, callback URLs, image URLs.

**Watch out:** `url` accepts `ftp://`. If the link will be opened in a browser or called by the server, use `http_url`.

```go
err := validate.Var(
	link,
	"required,http_url",
)
// link = "example.com"
//   → fails on 'http_url'
// link = "ftp://x.com"
//   → fails on 'http_url' (with 'url':
//   passes)
// link = "https://x.com"   → <nil>
```

#### UUID

- `uuid`: a UUID of any version.
- `uuid4` / `uuid7`: only a specific version.

**Use it when:** an id from the URL or body, if the application uses UUIDs.

**Watch out:** if the application moves from UUID v4 to v7, `uuid4` rejects the new ids. Use `uuid` if the version can vary.

```go
err := validate.Var(id, "required,uuid4")
// id =
// "01890a5d-ac96-774b-bcce-b302099a8057"
// (v7)
//   → fails on 'uuid4'
//   with 'uuid' → <nil>
```

#### Numbers in text: number vs numeric

- `number`: digits `0-9` only. `"-1"` and `"1.5"` fail.
- `numeric`: allows a minus sign and decimals. `"-1.5"` passes, but `"1e3"` fails.

**Use it when:** an id or number from the URL/query that is still a string.

**Watch out:** both only check the shape. A limit (`gte=1`) on a string still compares length, so convert to a number first if you need a limit.

```go
err := validate.Var(amount, "number")
// amount = "-1"
//   → fails on 'number' (with 'numeric':
//   passes)
// amount = "150"  → <nil>
```

#### Dates: datetime

`datetime=2006-01-02` checks the text against a `time.Parse` layout. Dates that do not exist (`2026-02-30`) are rejected too.

**Use it when:** a date from a query string or form that is still text.

**Watch out:** the layout uses Go's reference date (`2006-01-02`), not `YYYY-MM-DD`. The validator only checks it, so you still need `time.Parse` to get the value.

```go
err := validate.Var(
	date,
	"datetime=2006-01-02",
)
// date = "31-01-2026" → fails on 'datetime'
// date = "2026-02-30" → fails on 'datetime'
// date = "2026-01-31" → <nil>
```

#### Phone numbers: e164

`e164` is the international format: `+` and a country code are required.

- Can be combined with OR: `email|e164` means an email or a phone number.

**Use it when:** a mobile number for OTP or WhatsApp.

**Watch out:** `08123456789` fails. Convert it to `+628123456789` before validating.

```go
err := validate.Var(phone, "required,e164")
// phone = "08123456789"   → fails on 'e164'
// phone = "+628123456789" → <nil>
```

</div>

**Recommendation:** clean the input first (trim, convert the phone format), then validate with a format tag. More formats in [Built-in Tags](#validation--tag-bawaan).

## Comparing with another field

**What it is for:** password confirmation, a checkout date after the check-in date, a new password that must differ from the old one.

**Input:** `pw`, `confirm`, `oldPw`, `newPw` = strings, `checkIn`, `checkOut` = `time.Time`, `userID`, `payerID` = int.

<div class="versions">

#### Must match: eqfield ★

`eqfield=Password` means this field must equal the `Password` field of the same struct.

**Use it when:** password or email confirmation.

**Watch out:** the parameter is the **Go name** (`Password`), not the JSON name, even with `RegisterTagNameFunc` installed. The translated message ends up mixed: `confirm_password harus sama dengan Password`.

```go
type ChangePassword struct {
	Password string `validate:"required,min=8"`
	Confirm  string `validate:"eqfield=Password"`
}
err := validate.Struct(ChangePassword{
	Password: pw,
	Confirm:  confirm,
})
// pw = "rahasia123", confirm = "rahasia12"
//   → ChangePassword.Confirm fails on
//   'eqfield'
```

#### Greater than: gtfield ★

`gtfield=CheckIn` means it must be **greater** than the `CheckIn` field. For `time.Time`, greater = later.

- Variants: `gtefield` (≥), `ltfield` (<), `ltefield` (≤). A price range example: `MinPrice int \`validate:"ltefield=MaxPrice"\``.

**Use it when:** an end date after the start date, a promo price below the normal price.

**Watch out:** the same date fails `gtfield`. Use `gtefield` if the same day is allowed.

```go
type Booking struct {
	CheckIn  time.Time `validate:"required"`
	CheckOut time.Time `validate:"required,gtfield=CheckIn"`
}
err := validate.Struct(Booking{
	CheckIn:  checkIn,
	CheckOut: checkOut,
})
// checkOut equal to checkIn
//   → Booking.CheckOut fails on 'gtfield'
```

#### Must differ: nefield

`nefield=Old` means it must not equal the `Old` field.

**Use it when:** a new password must differ from the old one, a destination account must differ from the source account.

```go
type NewPassword struct {
	Old string `validate:"required"`
	New string `validate:"required,nefield=Old"`
}
err := validate.Struct(NewPassword{
	Old: oldPw,
	New: newPw,
})
// oldPw = newPw
//   → NewPassword.New fails on 'nefield'
```

#### A field in another struct: eqcsfield

The `cs` (*cross struct*) versions compare with a field in another struct, written as a path: `eqcsfield=Invoice.UserID`.

- There are also `necsfield`, `gtcsfield`, `ltcsfield`, and so on.

**Use it when:** nested data, such as the buyer having to be the payer on the invoice inside the order.

```go
type Invoice struct {
	UserID int
}
type Order struct {
	UserID  int `validate:"eqcsfield=Invoice.UserID"`
	Invoice Invoice
}
err := validate.Struct(Order{
	UserID:  userID,
	Invoice: Invoice{UserID: payerID},
})
// userID = 1, payerID = 2
//   → Order.UserID fails on 'eqcsfield'
```

</div>

**Recommendation:** the `...field` tags for two fields in the same struct, `VarWithValue` when the values are separate variables. Details in [Built-in Tags](#validation--tag-bawaan).

## Conditionally required

**What it is for:** a card number that is only required when paying by card, an address that is required when shipping, at least one contact filled in.

**Input:** `method`, `card`, `bank`, `phone`, `email`, `street`, `city`, `memberID`, `kind` = strings, `points` = int.

<div class="versions">

#### Required when a value matches: required_if ★

`required_if=Method card` means it is required when the `Method` field equals `card`.

- Several pairs are allowed: `required_if=Country ID Type company` (both must match).
- `omitempty` after it means the format (`credit_card`) is only checked when filled in.

**Use it when:** fields that depend on the user's choice, such as payment method or account type.

```go
type Payment struct {
	Method     string `validate:"required,oneof=card transfer cash"`
	CardNumber string `validate:"required_if=Method card,omitempty,credit_card"`
	BankCode   string `validate:"required_if=Method transfer"`
}
err := validate.Struct(Payment{
	Method:     method,
	CardNumber: card,
	BankCode:   bank,
})
// method = "card", card = ""
//   → Payment.CardNumber fails on
//   'required_if'
// method = "card", card = "1234"
//   → Payment.CardNumber fails on
//   'credit_card'
// method = "cash"                → <nil>
```

#### Required unless a value matches: required_unless

`required_unless=Type guest` means it is required, **unless** `Type` equals `guest`.

**Use it when:** every kind must fill it in except one, such as a member ID that is required except for guests.

**Watch out:** if `Type` is empty, this field is required too (empty is not `guest`).

```go
type Checkout struct {
	Type     string
	MemberID string `validate:"required_unless=Type guest"`
}
err := validate.Struct(Checkout{
	Type:     kind,
	MemberID: memberID,
})
// kind = "member", memberID = ""
//   → Checkout.MemberID fails on
//   'required_unless'
// kind = "guest",  memberID = "" → <nil>
```

#### Required when another field is filled in: required_with

`required_with=City` means it is required when `City` is filled in. When `City` is empty, this field may be empty.

- `required_with_all=Lat Lng`: required when **all** the named fields are filled in.

**Use it when:** data that comes in pairs, such as street and city.

```go
type Shipping struct {
	Street string `validate:"required_with=City"`
	City   string
}
err := validate.Struct(Shipping{
	Street: street,
	City:   city,
})
// city = "Bandung", street = ""
//   → Shipping.Street fails on
//   'required_with'
// both empty                    → <nil>
```

#### At least one: required_without ★

`required_without=Email` means it is required when `Email` is empty. Put it on both fields and the result is "at least one must be filled in".

- `required_without_all=Phone Email`: required when **all** the named fields are empty.

**Use it when:** a contact form that accepts email only, phone only, or both.

**Watch out:** when both are empty, the error appears on **both** fields. That is usually good for the frontend (both inputs are marked red).

```go
type Contact struct {
	Phone string `validate:"required_without=Email,omitempty,e164"`
	Email string `validate:"required_without=Phone,omitempty,email"`
}
err := validate.Struct(Contact{
	Phone: phone,
	Email: email,
})
// both empty
//   → Contact.Phone and Contact.Email fail
//   on 'required_without'
// email = "a@mail.com" → <nil>
```

#### Must be empty: excluded_unless

The `excluded_*` family is the opposite of `required_*`: the field **must be empty** in certain situations.

- `excluded_unless=Type member`: must be empty unless `Type` = `member`.
- There are also `excluded_if`, `excluded_with` (must be empty when another field is filled in), and `excluded_without`.

**Use it when:** blocking data that makes no sense, such as a guest sending member points, or a manual discount together with a coupon.

```go
type Reward struct {
	Type   string `validate:"required,oneof=guest member"`
	Points int    `validate:"excluded_unless=Type member"`
}
err := validate.Struct(Reward{
	Type:   kind,
	Points: points,
})
// kind = "guest", points = 10
//   → Reward.Points fails on
//   'excluded_unless'
// kind = "member", points = 10 → <nil>
```

</div>

**Recommendation:** `required_if` for fields that depend on a choice, `required_without` on both fields for "at least one". If the condition gets complicated, move it to struct-level validation (the Your own rules section). Details in [Built-in Tags](#validation--tag-bawaan).

## Nested structs, slices, and maps

**What it is for:** an address inside user data, the list of items in an order, labels or limits stored as a map.

**Input:** `items` = `[]Item`, `tags` = `[]string`, `limits` = `map[string]int`, `labels` = `map[string]string`, `billing` = `*Address`.

<div class="versions">

#### A struct inside a struct ★

A field that holds a struct is checked **automatically**, with no tag at all. Errors use the full path: `User.Address.City`.

**Use it when:** nested data such as an address, a profile, or configuration.

**Watch out:** the tag `validate:"-"` on a struct field turns off checking for everything inside it.

```go
err := validate.Struct(u)
// u.Address empty:
// User.Address.City fails on 'required'
// User.Address.ZipCode fails on 'required'
```

#### A pointer to a struct

For a pointer field:

- no tag: `nil` is skipped; when set, its contents are checked.
- `required`: must not be `nil`, then its contents are checked.

**Use it when:** a part that may be left out (an office address), or one that must be sent but is an object (a billing address).

```go
type Customer struct {
	Office  *Address // nil is fine
	Billing *Address `validate:"required"`
}
err := validate.Struct(Customer{
	Billing: billing,
})
// billing = nil
//   → Customer.Billing fails on 'required'
// billing = &Address{}
//   → Customer.Billing.City fails on
//   'required' (and ZipCode)
```

#### A slice of structs: dive ★

`dive` means "from here on, check each element one by one". For a slice of structs, each element is checked with the tags of the `Item` struct.

- Tags **before** `dive` apply to the slice itself (`required,min=1`); tags **after** apply to each element.
- For `[]*Item`, use `dive,required` so `nil` elements are rejected.

**Use it when:** order items, a list of recipients, import rows.

**Watch out:** errors use a zero-based index: `Order.Items[1].ProductID` is the **second** item.

```go
type Order struct {
	Items []Item `validate:"required,min=1,dive"`
}
err := validate.Struct(Order{Items: items})
// items = [{ProductID: "p1", Qty: 0}, {}]
// Order.Items[0].Qty fails on 'gte'
// Order.Items[1].ProductID fails on
// 'required'
// Order.Items[1].Qty fails on 'gte'
```

#### A slice of structs without dive

Without `dive`, the structs inside a slice are **not checked at all**. Only the tags for the slice itself run.

**Use it when:** never on purpose. This card exists to show the trap.

**Watch out:** this differs from a plain struct field (checked automatically). Slices and maps **always** need `dive` for their contents to be checked.

```go
type Order struct {
	Items []Item `validate:"required,min=1"`
}
err := validate.Struct(Order{Items: items})
// items = [{}] (ProductID empty, Qty 0)
//   → <nil> ← the contents are not checked
```

#### A slice of strings

For a `[]string`, the tags after `dive` apply to each string.

- `unique` (before `dive`) rejects duplicate elements. For a slice of structs: `unique=Email`.

**Use it when:** article tags, a list of invite emails, a list of SKUs.

```go
type Article struct {
	Tags []string `validate:"omitempty,unique,dive,required,max=5"`
}
err := validate.Struct(Article{Tags: tags})
// tags = ["go", "", "toolongtag"]
//   → Article.Tags[1] fails on 'required'
//   Article.Tags[2] fails on 'max'
// tags = ["go", "go"]
//   → Article.Tags fails on 'unique'
```

#### Maps: check each value

For a map, the tags after `dive` apply to each **value**. Errors use the key: `Plan.Limits[pro]`.

**Use it when:** configuration stored as a map, such as limits per plan or prices per region.

**Watch out:** `required` on a map only rejects `nil`, so `{}` passes. Add `min=1` before `dive` if it needs at least one entry. Without `dive`, `gt=0` means "the map has more than 0 entries", not the values inside it.

```go
type Plan struct {
	Limits map[string]int `validate:"required,dive,gt=0"`
}
err := validate.Struct(Plan{Limits: limits})
// limits = {"free": 100, "pro": 0}
//   → Plan.Limits[pro] fails on 'gt'
// limits = nil
//   → Plan.Limits fails on 'required'
// limits = {}                      → <nil>
```

#### Maps: check keys and values

`keys ... endkeys` wraps the rules for the **keys**. The tags after `endkeys` apply to the values.

- `keys` must come **right** after `dive`.

**Use it when:** the keys also come from the user, such as server labels or product attributes.

**Watch out:** `keys` without `dive` right before it makes the program **panic**: `'keys' tag must be immediately preceded by the 'dive' tag`.

```go
type Server struct {
	Labels map[string]string `validate:"dive,keys,alpha,min=2,max=10,endkeys,required"`
}
err := validate.Struct(Server{
	Labels: labels,
})
// labels = {"e": "prod"}
//   → Server.Labels[e] fails on 'min' (key)
// labels = {"env": ""}
//   → Server.Labels[env] fails on
//   'required' (value)
```

</div>

**Recommendation:** a struct inside a struct is checked automatically. Slices and maps always need `dive`; add `min=1` if they must not be empty. Details in [Slices, Maps & Nested Structs](#validation--koleksi-nested).

## Reading errors

**What it is for:** turning the validation result into an API response (status 422 with the list of bad fields), and telling bad input apart from a bug in the code.

**Input:** `err` = the result of `validate.Struct(...)`, `trans` = an Indonesian translator.

<div class="versions">

#### errors.As into ValidationErrors ★

`errors.As` checks whether `err` holds `validator.ValidationErrors` (the list of failing fields). If so, `verrs` is filled in and you can loop over it.

- `fe.Field()`: the field name. `fe.Tag()`: the rule that failed. `fe.Param()`: its parameter (a string), such as `"8"` from `min=8`.

**Use it when:** every handler. This is the safest way to read validation errors.

**Watch out:** if `errors.As` returns `false`, the error is not a validation error (see the InvalidValidationError card).

```go
var verrs validator.ValidationErrors
if errors.As(err, &verrs) {
	for _, fe := range verrs {
		fmt.Println(
			fe.Field(),
			fe.Tag(),
			fe.Param(),
		)
	}
}
// Name min 3
// Email email
// Age gte 17
// Password min 8
```

#### A direct type assertion

`err.(validator.ValidationErrors)` forces the error to be treated as `ValidationErrors`.

**Use it when:** only in short examples or tests, where the argument is certainly a struct.

**Watch out:** if the error is `*validator.InvalidValidationError` (for example from `validate.Struct(nil)`), the program **panics**: `interface conversion: error is *validator.InvalidValidationError, not validator.ValidationErrors`.

```go
for _, fe := range
	err.(validator.ValidationErrors) {
	fmt.Println(fe.Field(), fe.Tag())
}
```

#### Telling bugs from bad input ★

`*validator.InvalidValidationError` appears when `validate.Struct` is given something that is not a struct: `nil`, a number, or a `nil` pointer. Its message looks like `validator: (nil)`.

- This is a programmer mistake, not the user's. Reply `500` and log it.
- `ValidationErrors` is bad user input. Reply `400`/`422`.

**Use it when:** production handlers that need the right HTTP status.

```go
var invalid *validator.InvalidValidationError
if errors.As(err, &invalid) {
	log.Println(
		"bug: validate.Struct dipanggil dengan",
		invalid,
	)
}
// validate.Struct(nil)
//   → bug: validate.Struct dipanggil dengan
//   validator: (nil)
```

#### The full path for nested data

- `fe.Field()` is only the last name: `qty`.
- `fe.Namespace()` is the full path: `Order.items[1].qty`. Drop the struct name at the front (up to the first dot) so the frontend receives `items[1].qty`.
- `fe.StructNamespace()` is the path with Go names: `Order.Items[1].Qty`.

**Use it when:** the body holds slices or nested structs. With `Field()` alone, the frontend cannot tell which item's `qty` is wrong.

```go
for _, fe := range verrs {
	ns := fe.Namespace()
	path := ns[strings.IndexByte(
		ns,
		'.',
	)+1:]
	fmt.Println(path, fe.Tag())
}
// with RegisterTagNameFunc:
// items[0].qty gte
// items[1].product_id required
// items[1].qty gte
```

#### Ready-to-show messages: Translate

The translations package turns each error into a sentence. `trans` is created with `universal-translator` and registered with `id_translations.RegisterDefaultTranslations`.

- `fe.Translate(trans)`: one message.
- `verrs.Translate(trans)`: a map keyed by field path (`RegisterRequest.email`) with the message as value.

**Use it when:** user-facing messages in one or more languages, without writing a `switch` for every tag.

**Watch out:** your own tags and the tag codes from `ReportError` have no translation, so the output is an English technical message. Register a sentence for them with `RegisterTranslation`.

```go
for _, fe := range verrs {
	fmt.Println(fe.Translate(trans))
}
// with RegisterTagNameFunc:
// panjang minimal name adalah 3 karakter
// email harus berupa alamat email yang
// valid
// age harus 17 atau lebih besar
// panjang minimal password adalah 8
// karakter
```

</div>

**Recommendation:** `errors.As` for both kinds of error, `Namespace()` for the field path, and `Translate` (or a `switch fe.Tag()` when there are few messages) for the sentence shown to the user. Details in [Error Handling](#validation--error-handling) and [Error Messages & Translation](#validation--terjemahan).

## Your own rules

**What it is for:** rules that no built-in tag covers: a username format, an OTP code, "at least one contact", rules that need data from the request, or wrapper types such as `sql.NullString`.

**Input:** `ctx` = a context holding the list of banned usernames, `name` = string.

<div class="versions">

#### Alias: a name for a tag combination

`RegisterAlias` gives a name to a tag combination you repeat often. `validate:"password"` is the same as `validate:"required,min=8,max=72"`.

- `fe.Tag()` holds the alias name (`password`), `fe.ActualTag()` holds the real tag that failed (`min`).

**Use it when:** the same rule is used in many structs (password, name, phone number). When the rule changes, you change it in one place.

**Watch out:** `Translate` tries the translation of the real tag, but that does not always work. For this alias, `min` is translated, while `required` comes out as an English technical message. Register a translation for the alias itself so the messages are consistent.

```go
validate.RegisterAlias(
	"password",
	"required,min=8,max=72",
)

type SignUp struct {
	Password string `validate:"password"`
}
err := validate.Struct(SignUp{
	Password: name,
})
// name = "123"
//   → Tag() = "password", ActualTag() =
//   "min", Param() = "8"
```

#### A new tag: RegisterValidation ★

The function `func(fl validator.FieldLevel) bool` is called for every field with that tag. `fl.Field()` holds the value. `true` = valid.

**Use it when:** a special format for one field, such as a username checked with a regex.

**Watch out:** the function is **still called** for `""` (so add `omitempty` for optional fields). For a `nil` pointer, the field fails straight away. A tag name that contains `,` `|` `=` or matches a special tag (`required`, `dive`, ...) causes a **panic**, not an error.

```go
var usernameRe = regexp.MustCompile(
	`^[a-z0-9_]{3,20}$`,
)

validate.RegisterValidation(
	"username",
	func(fl validator.FieldLevel) bool {
		return usernameRe.MatchString(
			fl.Field().String(),
		)
	},
)
// tag: validate:"required,username"
// "Jason!"
//   → fails on 'username', "jason_01" →
//   <nil>
```

#### A new tag with a parameter

The parameter after `=` is read with `fl.Param()`, always as a string. Convert it to a number with `strconv.Atoi` first.

**Use it when:** the same rule with different numbers, such as `digits=6` for an OTP and `digits=4` for a PIN.

**Watch out:** a mistyped parameter (`digits=abc`) is a bug in the code. A `panic` here makes that bug show up during tests.

```go
validate.RegisterValidation(
	"digits",
	func(fl validator.FieldLevel) bool {
		n, err := strconv.Atoi(fl.Param())
		if err != nil {
			panic(
				"digits: parameter harus angka",
			)
		}
		s := fl.Field().String()
		return len(s) == n && strings.Trim(
			s,
			"0123456789",
		) == ""
	},
)
// tag: validate:"required,digits=6"
// "12345"
//   → fails on 'digits' (Param() = "6"),
//   "123456" → <nil>
```

#### A rule for the whole struct ★

`RegisterStructValidation` runs a function for the whole struct. Problems are reported with `sl.ReportError(value, nameForFrontend, goName, tagCode, param)`.

- The function runs **after** the field tags are checked, and it still runs when some tags failed.
- `tagCode` is free text (such as `email_or_phone`) and does not need to be registered.

**Use it when:** a rule involving several fields at once, such as "at least one" with complex logic, or a date range with a day limit.

```go
type ContactForm struct {
	Email string `json:"email" validate:"omitempty,email"`
	Phone string `json:"phone" validate:"omitempty,e164"`
}

validate.RegisterStructValidation(func(
	sl validator.StructLevel,
) {
	c := sl.Current().
		Interface().(ContactForm)
	if c.Email == "" && c.Phone == "" {
		sl.ReportError(
			c.Email,
			"email",
			"Email",
			"email_or_phone",
			"",
		)
		sl.ReportError(
			c.Phone,
			"phone",
			"Phone",
			"email_or_phone",
			"",
		)
	}
}, ContactForm{})
// both empty
//   → ContactForm.email and
//   ContactForm.phone fail on
//   'email_or_phone'
```

#### Rules that need request data

`RegisterValidationCtx` works like `RegisterValidation`, but the function also receives a `context`. The context is passed in through `StructCtx`/`VarCtx`.

**Use it when:** a rule needs data from outside the struct, such as a list of banned usernames, the active tenant, or a database connection.

**Watch out:** when called with plain `Struct`/`Var` (no `Ctx`), the context is empty. The example below then lets `root` through.

```go
type ctxKey string

validate.RegisterValidationCtx(
	"not_banned",
	func(
		ctx context.Context,
		fl validator.FieldLevel,
	) bool {
		banned, _ := ctx.Value(
			ctxKey("banned"),
		).([]string)
		return !slices.Contains(
			banned,
			fl.Field().String(),
		)
	},
)
err := validate.VarCtx(
	ctx,
	name,
	"required,not_banned",
)
// ctx holds ["admin", "root"], name =
// "root"
//   → fails on 'not_banned'
// validate.Var(name, "required,not_banned")
//   → <nil> (no ctx)
```

#### Wrapper types: RegisterCustomTypeFunc

Types such as `sql.NullString` are structs that wrap a value. `RegisterCustomTypeFunc` unwraps them and returns a plain value, which the tags then check.

- `sql.Null*` types have a `Value()` method that returns the content, or `nil` when NULL.

**Use it when:** fields of type `sql.NullString`, `sql.NullInt64`, decimal, or other wrapper types.

**Watch out:** without this function, a tag such as `min=3` on an `sql.NullString` makes the program **panic**: `Bad field type sql.NullString`.

```go
validate.RegisterCustomTypeFunc(func(
	v reflect.Value,
) any {
	if valuer, ok :=
		v.Interface().(driver.Valuer); ok {
		if val, err :=
			valuer.Value(); err == nil {
			return val
		}
	}
	return nil
}, sql.NullString{})
// Nickname sql.NullString
// `validate:"required,min=3"`
// NULL
//   → fails on 'required', "ab" → fails on
//   'min'
```

</div>

**Recommendation:** aliases for repeated tag combinations, `RegisterValidation` for a one-field format, `RegisterStructValidation` for rules across fields. Register all of them during setup, before the first validation. Details in [Aliases & Custom Validation](#validation--alias-custom) and [Struct-Level Validation & Custom Types](#validation--struct-level).
