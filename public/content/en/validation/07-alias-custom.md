There are many built-in tags, but sometimes they are still not enough. For example, a username rule "only lowercase letters, digits, and underscores", or an OTP code "exactly 6 digits". There are three ways to add your own rules:

| Way | Used for | Covered in |
| --- | --- | --- |
| **Alias** | Giving a name to a combination of existing tags | this chapter |
| **Custom validation** | Creating a new rule for one field | this chapter |
| **Struct-level validation** | Rules that involve several fields at once | the Struct-Level Validation & Custom Types chapter |

## Alias: giving a name to a combination of tags

If the same combination of tags is written over and over in many structs, just give it a name. For example, the password rule `required,min=8,max=72` is used in the sign-up, change password, and reset password forms. Instead of writing it three times, create a `password` alias:

```go
validate.RegisterAlias("password", "required,min=8,max=72")
validate.RegisterAlias("varchar", "required,max=255")
validate.RegisterAlias("color", "hexcolor|rgb|rgba")

type User struct {
	Name     string `validate:"varchar"`
	Password string `validate:"password"`
}
```

Now `validate:"password"` means the same as `validate:"required,min=8,max=72"`. If the password rule changes, you only change it in one place.

When an alias fails, the error holds:

- `fe.Tag()`: the alias name, which is `password`
- `fe.ActualTag()`: the original tag inside the alias that failed, for example `min`
- `fe.Param()`: that original tag's parameter, for example `8`

**Gotcha:** if you translate error messages, every alias needs its own translated sentence. Without it, an empty `password` alias (failing on `required`) comes out as a technical message. The explanation is in the Error Messages & Translation chapter.

## Custom validation: creating a new rule

A custom validation is a rule you write yourself, as a Go function. The function always has the shape `func(fl validator.FieldLevel) bool`:

- `fl` holds information about the field being checked, including its value.
- Return `true` if it is valid, `false` if not.

Example `username` rule: only lowercase letters, digits, and `_`, 3 to 20 characters long.

```go
var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

validate.RegisterValidation("username", validUsername)

type SignUp struct {
	Username string `validate:"required,username"`
}
```

The steps:

1. Write the function (`validUsername`).
2. Register it with a tag name (`RegisterValidation("username", ...)`).
3. Use that name in the struct tag, just like a built-in tag.

Rules when registering:

- **Register during setup**, before the first validation. If the tag name is empty, `RegisterValidation` returns an `error`. But if the name contains `,` `|` `=` or matches one of the validator's special tags (`required`, `omitempty`, `dive`, `keys`, and the like), `RegisterValidation` **panics** instead of returning an error. That is why you register at program start, so a bad name shows up immediately.
- **A tag name must not contain `,`, `|`, or `=`.** It also must not match a special tag (`required`, `omitempty`, `dive`, `keys`, ...). Other built-in tags, such as `email`, can be overridden with your own function.

**Gotcha about empty values:**

- If the value is `nil` (a pointer, slice, or map that is `nil`), the function is **not called** and the field is treated as failed right away. The fix is to add `omitempty`, or register with a third argument `true` so the function is still called: `RegisterValidation("x", fn, true)`.
- If the value is `""` or `0`, the function **is still called**. So if the field is optional, add `omitempty` so empty values are not checked.

### What is inside `fl` (FieldLevel methods)

| Method | Result |
| --- | --- |
| `Field()` | The value of the field being checked, as a `reflect.Value`. If the field is a pointer, it is already opened for you (you get the value it points to) |
| `Param()` | The tag parameter as a `string`: `mytag=6` → `"6"` |
| `FieldName()` | The field name (the JSON name if `RegisterTagNameFunc` is set up) |
| `StructFieldName()` | The Go field name |
| `GetTag()` | The name of the tag being run |
| `Parent()` | The struct that contains this field |
| `Top()` | The outermost struct being checked |
| `GetStructFieldOK2()` | The value of another field, whose name is written in `Param()` |
| `GetStructFieldOKAdvanced2(val, ns)` | (rarely used) The value of another field by the field path `ns`, starting from `val` |

An example rule `notsame` that uses the methods in this table:

```go
// tag: notsame=Username → the value must not equal the Username field
func notSame(fl validator.FieldLevel) bool {
	// info about the field being checked, handy for debug logs
	log.Printf("field=%s go=%s tag=%s param=%s",
		fl.FieldName(), fl.StructFieldName(), fl.GetTag(), fl.Param())

	// type of the struct holding this field, and the outermost struct
	log.Printf("parent=%s top=%s", fl.Parent().Type(), fl.Top().Type())

	// get another field in the same struct, its name comes from Param()
	other, kind, _, ok := fl.GetStructFieldOK2()
	if !ok {
		// not found: search again starting from the outermost struct
		other, kind, _, ok = fl.GetStructFieldOKAdvanced2(fl.Top(), fl.Param())
	}
	if !ok || kind != reflect.String {
		return false // the other field was not found or is not a string
	}
	return fl.Field().String() != other.String()
}

validate.RegisterValidation("notsame", notSame)

type ChangePassword struct {
	Username    string `validate:"required,username"`
	NewPassword string `validate:"required,min=8,notsame=Username"` // the new password must not equal the username
}
```

### Reading the value from a `reflect.Value`

A `reflect.Value` is a "wrapper" that can hold a value of any type. To get the real value, call the method that matches its type:

```go
fl.Field().String()        // string
fl.Field().Int()           // int, int8 ... int64
fl.Field().Uint()          // uint ...
fl.Field().Float()         // float32, float64
fl.Field().Bool()          // bool
fl.Field().Len()           // length of string, slice, map
fl.Field().Interface()     // interface{}, then type assertion: .(time.Time)
fl.Field().Kind()          // reflect.String, reflect.Int, ...
```

**Be careful:**

- `.Int()`, `.Float()`, and `.Bool()` **panic** if the type does not match. For example, calling `.Int()` on a string field.
- `.String()` does not panic, but if the field is not a string, the result is odd text like `<int Value>`.
- If your tag can be used on several types, check `Kind()` first before reading the value.

## Custom validation with a parameter

Your own rules can take a parameter too, like `min=3`. For example, `digits=6` means "must be exactly 6 digits". The parameter is read with `fl.Param()`, which is always a string, so it has to be converted to a number first:

```go
// tag: digits=6 → exactly 6 digits
func digits(fl validator.FieldLevel) bool {
	n, err := strconv.Atoi(fl.Param())
	if err != nil {
		panic("digits: parameter must be a number") // a mistyped tag is a bug, not user input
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

validate.RegisterValidation("digits", digits)

type VerifyOTP struct {
	Code string `validate:"required,digits=6"`
	PIN  string `validate:"required,digits=4"`
}
```

Why `panic` if the parameter is not a number? Because that means the tag is mistyped in the code (for example `digits=abc`). That is a programmer bug, not wrong user input.

Performance note (advanced): the parameter is processed again **every time** validation runs. For `strconv.Atoi` this is no problem. But if the processing is heavy (for example, a parameter that is a regex and has to be compiled), store the result in a `sync.Map` (a map that is safe to use from many goroutines at once), or create a separate tag for each pattern.

## Custom validation that compares with another field

For example: the email confirmation must equal the email, but upper and lower case count as the same (`Budi@Mail.com` = `budi@mail.com`). The parameter holds the other field's name, and that field's value is read with `GetStructFieldOK2`:

```go
// tag: eqignorecase=Email
func eqIgnoreCase(fl validator.FieldLevel) bool {
	other, _, _, ok := fl.GetStructFieldOK2()
	if !ok {
		return false
	}
	return strings.EqualFold(fl.Field().String(), other.String())
}

validate.RegisterValidation("eqignorecase", eqIgnoreCase)

type ChangeEmail struct {
	Email        string `validate:"required,email"`
	ConfirmEmail string `validate:"required,eqignorecase=Email"`
}
```

`GetStructFieldOK2` returns four values: `(value, kind, nullable, found)`. What matters here is `value` (the other field's value) and `found`. If `found = false`, the field name in the parameter is mistyped (for example `eqignorecase=Emial`).

## With context (advanced, fine to skip for now)

Sometimes a rule needs data from the request, for example the list of tenants (organisations/customers) the logged-in user is allowed to access. Data like that is carried in a `context.Context`. Register the rule with `RegisterValidationCtx`, then validate with `StructCtx`:

```go
validate.RegisterValidationCtx("allowedtenant", func(ctx context.Context, fl validator.FieldLevel) bool {
	tenants, _ := ctx.Value(tenantsKey).([]string)
	return slices.Contains(tenants, fl.Field().String())
})

err := validate.StructCtx(r.Context(), req)
```

**Don't query the database inside a validator.** The reasons:

- The validator is called for every field, so there could be many queries.
- A validator function can only return `true` or `false`, it cannot return a technical error. If the database is down, the user sees an "invalid input" message instead.

Checks such as "email already registered" belong in the service, after validation passes.

**In short:** a combination of tags you repeat often uses an alias. A new rule for one field uses custom validation. Rules that need the database go in the service.
