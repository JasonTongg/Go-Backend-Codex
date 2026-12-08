Tags are written per field, so each tag only sees one field (or compares it with one other field). Struct-level validation is for two cases where tags are not enough:

- **Rules that involve several fields at once.** For example, "the end date must be after the start date, and the gap must not be more than `MaxDays` days".
- **Structs you cannot add tags to**, because they come from another library.

At the end of the chapter there is also a way to handle "wrapper" types like `sql.NullString`.

## RegisterStructValidation: rules for one struct

How it works: write one function that receives the whole struct, check whatever you need, then report mistakes with `ReportError`.

```go
type DateRange struct {
	Start time.Time
	End   time.Time
	MaxDays int
}

func dateRangeRule(sl validator.StructLevel) {
	r := sl.Current().Interface().(DateRange)

	if !r.End.After(r.Start) {
		sl.ReportError(r.End, "End", "End", "after_start", "")
	}
	if r.MaxDays > 0 && r.End.Sub(r.Start) > time.Duration(r.MaxDays)*24*time.Hour {
		sl.ReportError(r.End, "End", "End", "max_days", strconv.Itoa(r.MaxDays))
	}
}

validate.RegisterStructValidation(dateRangeRule, DateRange{})
```

How the example above works:

1. `sl.Current().Interface().(DateRange)` gets the struct being checked, as a plain `DateRange`.
2. If `End` is not after `Start`, report an error with the code `after_start`.
3. If `MaxDays` is set and the range is longer than `MaxDays` days, report an error with the code `max_days`.
4. `RegisterStructValidation(dateRangeRule, DateRange{})` means "run `dateRangeRule` every time a `DateRange` struct is checked".

Things to know:

- **When the function runs:** **after** the tags on that struct's fields have been checked. It runs every time a `DateRange` struct is checked, including when `DateRange` is a field or a slice item in another struct.
- **One function for several types:** allowed, `RegisterStructValidation(fn, A{}, B{})`.
- **Reaching other structs:**
  - `sl.Current()`: the struct being checked
  - `sl.Top()`: the outermost struct
  - `sl.Parent()`: the struct that contains this one

### ReportError: reporting a mistake

```go
sl.ReportError(field interface{}, fieldName, structFieldName, tag, param string)
```

| Argument | What it holds | Shows up later in |
| --- | --- | --- |
| `field` | the value of the invalid field | `fe.Value()` |
| `fieldName` | the name for the frontend, such as the JSON name | `fe.Field()`, `fe.Namespace()` |
| `structFieldName` | the Go field name | `fe.StructField()` |
| `tag` | a rule code, anything you like (does not need to be registered) | `fe.Tag()` |
| `param` | an extra parameter, if any | `fe.Param()` |

Errors from `ReportError` go into the same `ValidationErrors` as errors from normal tags. So you handle them exactly the same way (see the Error Handling chapter).

## Example: at least one must be filled

A contact form where the user may fill in only the email, only the phone, or both. But both must not be empty.

```go
type ContactForm struct {
	Email string `json:"email" validate:"omitempty,email"`
	Phone string `json:"phone" validate:"omitempty,e164"`
}

validate.RegisterStructValidation(func(sl validator.StructLevel) {
	c := sl.Current().Interface().(ContactForm)
	if c.Email == "" && c.Phone == "" {
		sl.ReportError(c.Email, "email", "Email", "email_or_phone", "")
		sl.ReportError(c.Phone, "phone", "Phone", "email_or_phone", "")
	}
}, ContactForm{})
```

If both are empty, the error is reported on both fields. That way the frontend can show a red message under both the email and phone inputs.

For a simple case like this, the `required_without` tag also works (see the Built-in Tags chapter). Struct-level validation is clearer when the rule is complex or involves more than two fields.

## Giving rules to a struct from another package (rarely used)

Sometimes you need to check a struct from another package, whose code you cannot change to add tags. `RegisterStructValidationMapRules` gives it rules from the outside, written as a `field name → tag` map:

```go
validate.RegisterStructValidationMapRules(map[string]string{
	"Name":  "required,max=100",
	"Email": "required,email",
}, thirdparty.Customer{})
```

The result is the same as if the `Name` and `Email` fields in `thirdparty.Customer` had `validate:"..."` tags.

## Custom types: wrapper types

Some types are really structs that **wrap** a plain value. For example:

- `sql.NullString`: a string that can be NULL from the database. It holds `String` (the text) and `Valid` (`false` if NULL).
- `decimal.Decimal`: a precise decimal number, often used for money.

Because the type is a struct, a tag like `required,min=3` cannot be used on it directly. The validator does not know that what needs checking is the text inside.

`RegisterCustomTypeFunc` solves this. You give it a function that **unwraps** the value and returns a plain value. That plain value is then checked with the tags.

```go
validate.RegisterCustomTypeFunc(func(v reflect.Value) interface{} {
	if valuer, ok := v.Interface().(driver.Valuer); ok {
		val, err := valuer.Value()
		if err == nil {
			return val // string, int64, float64, ... or nil if NULL
		}
	}
	return nil
}, sql.NullString{}, sql.NullInt64{}, sql.NullFloat64{}, sql.NullTime{})

type Profile struct {
	Nickname sql.NullString `validate:"required,min=3"`
}
```

What this means: the `sql.Null*` types have a `Value()` method (from the `driver.Valuer` interface) that returns the plain value inside, or `nil` if it is NULL. The function above uses that method.

The result:

- `NullString{Valid: false}` (NULL) → becomes `nil` → fails `required`.
- `NullString{String: "ab", Valid: true}` → becomes `"ab"` → fails `min`, because it is shorter than 3 characters.

Another example for `decimal.Decimal` (the shopspring library), converted to a `float64` so it can be checked with `gt=0`:

```go
validate.RegisterCustomTypeFunc(func(v reflect.Value) interface{} {
	d := v.Interface().(decimal.Decimal)
	f, _ := d.Float64()
	return f
}, decimal.Decimal{})

type Product struct {
	Price decimal.Decimal `validate:"gt=0"`
}
```

## When to use which

| Need | Use |
| --- | --- |
| A combination of tags that is often repeated | `RegisterAlias` |
| A new rule for one field (format, regex) | `RegisterValidation` |
| Compare two fields | tag `eqfield`, `gtfield`, ... or `RegisterValidation` + `GetStructFieldOK2` |
| A rule involving many fields | `RegisterStructValidation` |
| A struct from another package | `RegisterStructValidationMapRules` |
| Wrapper types (`sql.Null*`, decimal, UUID) | `RegisterCustomTypeFunc` |
