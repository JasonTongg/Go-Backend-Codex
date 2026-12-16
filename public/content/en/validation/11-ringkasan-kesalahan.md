This page is a summary to open quickly while writing code: how to write tags, the available functions, the most used tags, and the most common mistakes. The full explanations are in the earlier chapters.

## How to write tags

| Write | Meaning |
| --- | --- |
| `validate:"a,b"` | a **and** b (both must pass) |
| `validate:"a\|b"` | a **or** b (one is enough) |
| `validate:"min=3"` | a tag with a parameter |
| `validate:"oneof=x y z"` | the parameter holds several values, separated by spaces |
| `validate:"required_if=Field val"` | the parameter holds a Go field name + its value |
| `validate:"omitempty,..."` | optional: if empty, skip the rest of the tags |
| `validate:"dive,..."` | the following tags apply to each item of a slice/map |
| `validate:"dive,keys,...,endkeys,..."` | tags for the map keys, then tags for the values |
| `validate:"-"` | don't check this field |
| `0x2C`, `0x7C` | how to write a comma and a pipe (`\|`) inside a parameter |

All the ways of writing above, in one struct:

```go
type RegisterRequest struct {
	Name     string            `validate:"required,min=3"`                   // a,b: both must pass; min=3 = a tag with a parameter
	Color    string            `validate:"hexcolor|rgb"`                     // a|b: one is enough
	Role     string            `validate:"oneof=admin user guest"`           // several values, separated by spaces
	Type     string            `validate:"oneof=personal company"`
	TaxID    string            `validate:"required_if=Type company"`         // required when Type is company
	Phone    string            `validate:"omitempty,e164"`                   // empty = the rest of the tags are skipped
	Tags     []string          `validate:"dive,max=20"`                      // each slice item is at most 20 characters
	Labels   map[string]string `validate:"dive,keys,alpha,endkeys,required"` // keys only letters, values required
	Internal string            `validate:"-"`                                // this field is not checked
	Note     string            `validate:"excludesall=0x2C0x7C"`             // no comma (0x2C) or | (0x7C) allowed
}
```

## Available functions

| Need | Code |
| --- | --- |
| Create a validator (only once) | `validator.New(validator.WithRequiredStructEnabled())` |
| Check one value | `Var(v, "tag")`, `VarCtx(ctx, v, "tag")` |
| Compare two values | `VarWithValue(a, b, "eqfield")` |
| Check a struct | `Struct(s)`, `StructCtx(ctx, s)` |
| Check some fields | `StructPartial(s, "A", "B.C")`, `StructExcept(s, "A")` |
| Check a map | `ValidateMap(data, rules)` |
| Change the tag name (for example for Gin) | `SetTagName("binding")` |
| JSON names in errors | `RegisterTagNameFunc(fn)` |
| Alias (a combination of tags) | `RegisterAlias("name", "tags")` |
| Your own rule | `RegisterValidation("tag", fn)`, `RegisterValidationCtx` |
| Rules involving many fields | `RegisterStructValidation(fn, T{})` |
| Tags for a struct from another package | `RegisterStructValidationMapRules(rules, T{})` |
| Wrapper types (`sql.Null*`, etc.) | `RegisterCustomTypeFunc(fn, sql.NullString{})` |
| Message translations | `id_translations.RegisterDefaultTranslations(v, trans)`, `RegisterTranslation` |
| Reading errors | `errors.As(err, &verrs)`; `fe.Field()`, `fe.Tag()`, `fe.Param()`, `fe.Namespace()`, `fe.Translate(trans)` |

## Most used tags

| Need | Tag |
| --- | --- |
| Must be filled | `required` |
| May be empty | `omitempty` |
| Text length | `min=3,max=100`, `len=16` |
| Number range | `gte=0,lte=100`, `gt=0` |
| A choice from a list | `oneof=a b c` |
| Email, URL, phone | `email`, `url`, `http_url`, `e164` |
| IDs | `uuid4`, `ulid`, `number` |
| A date written as text | `datetime=2006-01-02` |
| Confirmation (must match) | `eqfield=Password` |
| Date range | `gtfield=StartDate` |
| Conditionally required | `required_if=Type company`, `required_without=Phone` |
| Slice items | `required,min=1,dive,...` |
| No duplicates | `unique`, `unique=Email` |

## Common mistakes

| Mistake | What happens | How to fix it |
| --- | --- | --- |
| `validator.New()` inside a handler | The validator's memory of structs (cache) is thrown away on every request, so it is slow | Create one global validator when the program starts |
| Space after a comma: `"required, email"` | Panic: undefined validation function `' email'` | No space: `"required,email"` |
| `required` on an `int`/`bool` that may be `0`/`false` | `0` and `false` get rejected too | Use `*int`/`*bool`, or remove `required` |
| Forgetting `dive` on `[]Struct` | The structs inside the slice are not checked at all | `validate:"dive"` |
| `omitempty` not placed first | Earlier tags still run even when the value is empty | Put `omitempty` first |
| `eqfield=password` (using the JSON name) | The field is not found, so it always fails | Use the Go name: `eqfield=Password` |
| `required` on a struct field without the option | Ignored, an empty struct still passes | Set `WithRequiredStructEnabled()` |
| `RegisterTagNameFunc` called after the first validation | Names in errors stay as Go names | Register all settings during setup |
| `err.(validator.ValidationErrors)` | Panics if the error turns out to be `InvalidValidationError` | `errors.As(err, &verrs)` |
| Showing `err.Error()` to the user | The user sees a technical message: `Key: 'User.Email' Error:Field validation...` | Use translations or `switch fe.Tag()` |
| Looking for a `regexp` tag | This tag does not exist, so it panics as undefined | Write a custom validation that uses `regexp` |
| Database query in a custom validation | Slow, and a technical error (for example the database is down) looks like bad input | Check in the service |
| Input not trimmed (spaces not removed) | `" a@b.co "` fails `email` | `strings.TrimSpace` before validation |
| `url` for `example.com` | Fails, because a scheme (`https://`) is required | Add a scheme, or use `hostname`/`fqdn` |
| `e164` for `0812...` | Fails, because it must be in the `+62...` format | Convert the number format first |

Code that already avoids the mistakes above:

```go
// one global validator, created once when the program starts
var validate = validator.New(validator.WithRequiredStructEnabled())

var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func init() {
	// register all settings before the first validation
	validate.RegisterTagNameFunc(func(f reflect.StructField) string {
		return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
	})
	// there is no regexp tag: write a custom validation
	validate.RegisterValidation("username", func(fl validator.FieldLevel) bool {
		return usernameRe.MatchString(fl.Field().String())
	})
}

type OrderRequest struct {
	Email        string  `json:"email" validate:"required,email"`        // no space after the comma
	ConfirmEmail string  `json:"confirm_email" validate:"eqfield=Email"` // the Go name (Email), not the JSON name
	Qty          *int    `json:"qty" validate:"required"`                // *int: 0 is still allowed, only nil is rejected
	IsGift       *bool   `json:"is_gift" validate:"required"`            // *bool: false is still allowed, only nil is rejected
	Phone        string  `json:"phone" validate:"omitempty,e164"`        // omitempty first; the number must be +62..., not 08...
	ReturnURL    string  `json:"return_url" validate:"omitempty,url"`    // url needs a scheme: https://example.com
	Address      Address `json:"address" validate:"required"`            // required on a struct needs WithRequiredStructEnabled()
	Items        []Item  `json:"items" validate:"required,dive"`         // dive so that every Item is checked too
}

req.Email = strings.TrimSpace(req.Email) // remove leading and trailing spaces before validation

err := validate.Struct(req)
var verrs validator.ValidationErrors
if errors.As(err, &verrs) { // safe, unlike err.(validator.ValidationErrors)
	log.Println(err.Error()) // technical message: for logs only
	for _, fe := range verrs {
		fmt.Println(fe.Field(), fe.Translate(trans)) // the message shown to the user
	}
}
```

## Testing validation rules

A tidy way is a **table-driven test**: all test cases are written in one table (a slice), then run one by one in a loop. It contains:

- one **valid** case
- then one case for **each rule** being broken, with the field and tag expected to fail

```go
func TestCreateUserRequest(t *testing.T) {
	valid := CreateUserRequest{Name: "Budi", Email: "budi@example.com", Password: "rahasia123"}

	tests := []struct {
		name    string
		modify  func(r *CreateUserRequest)
		field   string // "" = must be valid
		tag     string
	}{
		{"valid", func(r *CreateUserRequest) {}, "", ""},
		{"empty name", func(r *CreateUserRequest) { r.Name = "" }, "name", "required"},
		{"bad email", func(r *CreateUserRequest) { r.Email = "budi" }, "email", "email"},
		{"short password", func(r *CreateUserRequest) { r.Password = "abc" }, "password", "password"},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			req := valid
			tt.modify(&req)
			err := validation.V.Struct(req)

			if tt.field == "" {
				if err != nil {
					t.Fatalf("must be valid, got: %v", err)
				}
				return
			}

			var verrs validator.ValidationErrors
			if !errors.As(err, &verrs) || len(verrs) != 1 {
				t.Fatalf("must be 1 error, got: %v", err)
			}
			if verrs[0].Field() != tt.field || verrs[0].Tag() != tt.tag {
				t.Errorf("got %s/%s, want %s/%s", verrs[0].Field(), verrs[0].Tag(), tt.field, tt.tag)
			}
		})
	}
}
```

The key trick: **start from a valid struct, then change only one field in each case.** That way each case produces only one error. The test also cannot pass for the wrong reason, for example by failing on a different field that is not being tested.

A card version, with several ways to write each rule and a recommendation of which to use, is in the [Cheat Sheet](#validation--cheat-sheet).
