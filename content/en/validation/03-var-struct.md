There are two main ways to call the validator:

- `Var`: to check **one value**.
- `Struct`: to check **every field in a struct**.

Both return an `error`. If the data is valid, the error is `nil`.

## Var: checking one value

`Var` takes the value to check and its rules, written the same way as in a tag:

```go
err := validate.Var("budi@example.com", "required,email")
err  = validate.Var(25, "gte=17,lte=60")
err  = validate.Var([]string{"go", "redis"}, "min=1,dive,required")
```

This is useful for values that are not inside a struct, for example:

- a **path parameter**: part of the URL path, like `42` in `/users/42`
- a **query string**: the part after `?` in a URL, like `page=2` in `/products?page=2`
- a value from an **environment variable** (a setting the program reads from the system when it starts)

Example of checking an id from the URL:

```go
id := r.PathValue("id")
if err := validate.Var(id, "required,uuid4"); err != nil {
	http.Error(w, "invalid id", http.StatusBadRequest)
	return
}
```

Errors from `Var` have no field name (the message says `Key: ''`), because there is no struct. So write the message for the user yourself, like `"invalid id"` above.

## VarWithValue: comparing two values without a struct

Some tags compare one value with another, for example `eqfield` (must be equal) or `gtfield` (must be greater). They are usually used in a struct. If both values are plain variables (not inside a struct), use `VarWithValue`:

```go
err := validate.VarWithValue(password, confirmPassword, "eqfield")
err  = validate.VarWithValue(endDate, startDate, "gtfield")
```

The order of the arguments:

1. the value to check
2. the value to compare with
3. the rule

So the second line means: `endDate` must be greater (later) than `startDate`.

## Struct: checking a whole struct

```go
type CreateOrder struct {
	CustomerID string  `validate:"required,uuid4"`
	Note       string  `validate:"omitempty,max=200"`
	Total      float64 `validate:"gt=0"`
	internal   string  // unexported: skipped
	Debug      bool    // no tag: skipped
}

err := validate.Struct(order)  // can be a struct or a pointer to a struct
```

Which fields are checked and which are skipped:

- **Fields without a `validate` tag are not checked.** For example `Debug` above. The exception is a field that holds another struct, which is still checked (see the Slices, Maps & Nested Structs chapter).
- **Lowercase fields are skipped.** In Go, a field that starts with a lowercase letter (like `internal`) is *unexported*, meaning it can only be used inside its own package. The validator skips it, unless you use the `WithPrivateFieldValidation()` option.
- **`Struct(nil)` or `Struct(5)` gives a different kind of error.** It is not `ValidationErrors` (the list of invalid fields), but `*validator.InvalidValidationError`. This means there is a bug in our own code (calling the function wrongly), not wrong user input.

## Checking only some fields

`validate.Struct` always checks **every** field. Sometimes that does not fit, because in some situations part of the fields are not filled in yet or do not need checking. For that there are three functions:

| Function | Meaning | Good for |
| --- | --- | --- |
| `StructPartial(s, "A", "B")` | check **only** the listed fields | a short list of fields to check |
| `StructExcept(s, "A", "B")` | check **everything except** the listed fields | a short list of fields to skip |
| `StructFiltered(s, fn)` | **you decide** with a function, field by field | the rule is a pattern or depends on a condition |

All examples below use this struct:

```go
type Address struct {
	City    string `validate:"required"`
	ZipCode string `validate:"required,len=5"`
}

type User struct {
	Name     string  `validate:"required,min=3"`
	Email    string  `validate:"required,email"`
	Password string  `validate:"required,min=8"`
	Pickup   bool    // true = picked up at the store, no address needed
	Address  Address
}

var validate = validator.New(validator.WithRequiredStructEnabled())

u := User{Name: "Jason", Email: "jason@mail.com", Password: "", Pickup: true}
```

Checking it with plain `validate.Struct(u)` gives:

```text
User.Password failed on 'required'
User.Address.City failed on 'required'
User.Address.ZipCode failed on 'required'
```

### `StructPartial`: check only certain fields

**Example case:** a sign-up form has 2 steps. Step 1 asks for name and email, step 2 asks for the address. When the user clicks "Next" on step 1, only name and email need checking. Password and address are simply not filled in yet.

```go
// step 1: only Name and Email
err := validate.StructPartial(u, "Name", "Email")
// passes

// step 2: only the address
err = validate.StructPartial(u, "Address.City", "Address.ZipCode")
// User.Address.City failed on 'required'
// User.Address.ZipCode failed on 'required'
```

Fields inside another struct are written with a dot: `"Address.City"`.

### `StructExcept`: check everything except certain fields

**Example case:** the "edit profile" page uses the same `User` struct as sign-up. The difference is that when editing a profile the user does not have to fill in the password (it is changed on another page). So everything is checked except `Password`.

```go
err := validate.StructExcept(u, "Password")
// User.Address.City failed on 'required'
// User.Address.ZipCode failed on 'required'

err = validate.StructExcept(u, "Password", "Address.City", "Address.ZipCode")
// passes
```

`StructPartial` and `StructExcept` are opposites: one lists the fields to **check**, the other lists the fields to **skip**. Pick whichever list is shorter.

### `StructFiltered`: decide with a function

**Example case:** the address is only required when the item is shipped. If the user picks "pick up at the store" (`Pickup: true`), every address field is skipped. The rule depends on a condition, so it cannot be written as a fixed list.

The validator calls your function **once for every field**, passing the field's path, such as `"User.Name"` or `"User.Address.City"`. Your function answers:

- `true` = **skip** this field
- `false` = **check** this field

```go
err := validate.StructFiltered(u, func(ns []byte) bool {
	field := string(ns) // e.g. "User.Name", "User.Address.City"
	if field == "User.Password" {
		return true // true = skip
	}
	if u.Pickup && strings.HasPrefix(field, "User.Address") {
		return true
	}
	return false // false = check
})
// passes
```

For the `User` struct above, the function is called with these paths:

```text
User.Name
User.Email
User.Password
User.Address
User.Address.City
User.Address.ZipCode
```

Note: in `StructFiltered` the path **starts with the struct name** (`User.`). In `StructPartial` and `StructExcept` it does not.

**In short:**

- short list of fields to check: `StructPartial`
- short list of fields to skip: `StructExcept`
- the rule is a pattern ("everything under `Address`") or depends on a condition: `StructFiltered`

### Gotcha: a wrong field name = nothing gets checked

None of these three functions **return an error** for a wrong field name. Unknown fields are silently ignored, so validation looks like it passed when nothing was checked. All examples below use an empty `User{}`, so they should fail, but they pass:

| Written | Result | Why | Correct |
| --- | --- | --- | --- |
| `StructPartial(User{}, "name")` | passes | that is the JSON name. Always use the **Go name**, even if you set up `RegisterTagNameFunc` | `"Name"` |
| `StructPartial(User{}, "Nmae")` | passes | typo, no error | `"Name"` |
| `StructPartial(User{}, "Address")` | passes | naming only the struct does **not** check what is inside it | `"Address.City", "Address.ZipCode"` |
| `StructPartial(User{}, "User.Name")` | passes | in `StructPartial`/`StructExcept` don't start with the struct name | `"Name"` |

So after writing a `StructPartial` or `StructExcept`, try it once with deliberately wrong data to make sure the fields really get checked.

### PATCH pattern (advanced)

A PATCH endpoint (updating part of the data) sometimes uses `StructPartial` to check only the fields the user sent:

```go
func (h *Handler) Patch(req UpdateUser, sent []string) error {
	return validate.StructPartial(req, sent...)
}
```

Careful: `sent` must hold **Go names** (`"Name"`), not the JSON names from the body (`"name"`). If it holds JSON names, no field gets checked (see the gotcha above), so names from the body must first be translated to Go field names.

## With context (advanced, fine to skip for now)

A `context` in Go is a container for carrying extra data from the request (and a cancel signal). There are `...Ctx` versions that also take a context:

```go
err := validate.StructCtx(ctx, req)
err  = validate.VarCtx(ctx, value, "required,uniqueemail")
```

The context is only passed to rules you write yourself and register with `RegisterValidationCtx`. Built-in tags don't use it at all.

## Checking a map without a struct (rarely used)

`ValidateMap` checks data shaped as a `map[string]interface{}`. For example, JSON read into a map instead of a struct. The rules are also written as a map, with the same keys:

```go
data := map[string]interface{}{"email": "x", "age": 15}
rules := map[string]interface{}{
	"email": "required,email",
	"age":   "gte=17",
}

errs := validate.ValidateMap(data, rules) // map[string]interface{}: key = failed field
if len(errs) > 0 { /* ... */ }
```

How it differs from `Struct`:

- The result is **not** an `error`, but a map. The key is the name of the failed field, and the value is the error for that field.
- If the result map is empty (`len(errs) == 0`), everything is valid.

If the data always has the same shape, a struct is still easier to maintain.

**In short:** one value uses `Var`, two values to compare use `VarWithValue`, full data uses `Struct`, and only some fields use `StructPartial` or `StructExcept`.
