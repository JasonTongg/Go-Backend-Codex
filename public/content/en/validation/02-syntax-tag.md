All the rules for one field are written in **one tag string**, for example `validate:"required,email"`. This chapter explains how to write that string: which symbols to use, the order, and the gotchas. The list of all available rules (tags) is in the Built-in Tags chapter.

## Basic form

The general shape looks like this:

```go
Field Type `validate:"tag1,tag2=param,tag3|tag4"`

// an example for each symbol in the table
Email   string `validate:"required,email"`         // comma: required AND email format
Name    string `validate:"min=3"`                  // =: parameter 3
Contact string `validate:"email|e164"`             // pipe: email OR phone number
Role    string `validate:"oneof=admin user guest"` // space: three allowed values
Secret  string `validate:"-"`                      // -: not checked
Tags    string `validate:"excludesall=0x2C"`       // 0x2C: must not contain a comma
Title   string `validate:"excludesall=0x7C"`       // 0x7C: must not contain a pipe (|)
```

Each word inside it (`required`, `email`, `min=3`, and so on) is called a **tag**, which is one rule. The symbols between them decide how the rules are combined:

| Symbol | Meaning | Example |
| --- | --- | --- |
| `,` | **AND**: all tags must pass, checked left to right | `required,email` |
| `=` | Gives a parameter (a number or value) to the tag | `min=3`, `oneof=red green` |
| `\|` | **OR**: passing one of them is enough | `email\|e164` |
| space inside a parameter | Separator when the parameter holds several values | `oneof=admin user guest` |
| `-` | Don't check this field | `validate:"-"` |
| `0x2C` | How to write a comma character inside a parameter | `excludesall=0x2C` |
| `0x7C` | How to write a pipe character (`\|`) inside a parameter | `excludesall=0x7C` |

Why do the comma and pipe have to be written as `0x2C` and `0x7C`? Because `,` and `|` already have their own meaning (AND and OR). If you write them directly, the validator thinks they separate tags.

Three common gotchas:

- **Don't put a space after a comma.** `"required, email"` is read as the tag `" email"` (with a leading space). That tag is unknown, and the program panics (crashes).
- **Upper and lower case matter.** `Required` is not the same as `required`.
- **An unknown tag causes a panic, not a normal error.** The message looks like `Undefined validation function 'xyz' on field 'Name'`. The panic shows up the first time validation runs, so it is usually caught right away in tests.

## Tag order

Tags are checked one by one from left to right. As soon as one tag fails, checking for that field **stops**. So one field produces at most one error.

```go
Email string `validate:"required,email"`
```

If `Email` is empty, the error is `required`, not `email`. The `email` tag never gets checked.

```anim
{
  "title": "Tags are checked left to right and stop at the first one that fails",
  "layout": "flow",
  "nodes": [
    {"id": "v", "label": "`Email`", "sub": "value `\"\"`"},
    {"id": "req", "label": "`required`"},
    {"id": "em", "label": "`email`"}
  ],
  "edges": [
    {"from": "v", "to": "req"},
    {"from": "req", "to": "em", "dashed": true}
  ],
  "steps": [
    {"nodes": ["v"], "edges": ["v>req"], "token": {"edge": "v>req", "label": "\"\""}, "text": "The empty `Email` goes to the leftmost tag, `required`."},
    {"nodes": ["req"], "text": "`required` fails, so checking `Email` stops and the error is `required`."},
    {"nodes": ["em"], "edges": ["req>em"], "text": "The `email` tag never gets checked; one field gives at most one error."}
  ]
}
```

That is why the tags that decide "required or may be empty" (`required`, `omitempty`) always go **first**.

## Required or optional

The first thing to decide for every field: **must it be filled, or may it be empty?**

In Go, a field that is not filled automatically has its **zero value**, the built-in empty value: `""` for text, `0` for numbers, `false` for bool, `nil` for pointers/slices/maps.

Four tags control this. They all go **first**, before any other rule:

| Tag | Meaning in one sentence |
| --- | --- |
| `required` | "Must be filled." If empty, it **fails**. |
| `omitempty` | "May be empty." If empty, the rules after it are **skipped**. |
| `omitnil` | "May be left out." Skipped only if the value is **`nil`**. `""` and `0` are still checked. |
| `omitzero` | Like `omitempty`, but looser: an empty slice `[]` and a pointer to an empty value are skipped too. |

If you use none of the four, the rules after it are **always checked**, even when the value is empty.

### An example with the same values

Picture a `Nickname` field with the rule `min=3` (at least 3 letters), with a different tag in front each time:

```go
Nickname string `validate:"required,min=3"`
Nickname string `validate:"omitempty,min=3"`
Nickname string `validate:"omitnil,min=3"`
Nickname string `validate:"omitzero,min=3"`
```

| `Nickname` value | `required,min=3` | `omitempty,min=3` | `omitnil,min=3` | `omitzero,min=3` |
| --- | --- | --- | --- | --- |
| `""` (empty) | fails `required` | passes (skipped) | **fails `min`** | passes (skipped) |
| `"ab"` | fails `min` | fails `min` | fails `min` | fails `min` |
| `"jason"` | passes | passes | passes | passes |

When the value **has something in it**, all four behave the same: the rules after them are checked. They only differ when the value is **empty**.

`omitnil` fails on the first row because `""` is not `nil`. For a plain `string`, `omitnil` is useless. It is meant for **pointers**.

### Test results for different types

Every row below uses a rule that is sure to fail if checked (for example `min=3` for text, `gt=5` for numbers, `min=1` for slices). So "skipped" means the check **did not run**.

| Value | `required` | `omitempty` | `omitnil` | `omitzero` |
| --- | --- | --- | --- | --- |
| `string` `""` | fails | skipped | checked | skipped |
| `int` `0` | fails | skipped | checked | skipped |
| `time.Time{}` | fails | skipped | checked | skipped |
| pointer `nil` | fails | skipped | skipped | skipped |
| pointer to `""` | passes | **checked** | checked | skipped |
| slice `nil` | fails | skipped | skipped | skipped |
| empty slice `[]string{}` | passes | **checked** | checked | skipped |
| empty struct (not a pointer) | fails | skipped | checked | skipped |

Things that often confuse people, as the table shows:

- **`omitempty` on pointers and slices only looks at `nil`.** A pointer to `""` and an empty slice `[]` are **still checked**. If you want those skipped too, use `omitzero`.
- **`omitnil` only looks at `nil`.** For a plain `string` or `int` (which are never `nil`), it is the same as using no tag at all.
- **`required` on pointers and slices also only looks at `nil`.** A pointer to `""` and a slice `[]` count as filled.

### Which one to use

| Situation | Tag |
| --- | --- |
| The field must be filled | `required` |
| The field may be left empty, but if filled it must be valid (e.g. nickname, second phone number) | `omitempty` |
| A pointer field: "not sent" is fine, but if sent, its value is still checked, including `""` (e.g. PATCH, where sending `""` should be rejected) | `omitnil` |
| Empty in any form counts as "not filled" (`nil`, `[]`, pointer to `""`) | `omitzero` |

**In short:** for most cases `required` (must fill) or `omitempty` (optional) is enough. You only need `omitnil` and `omitzero` when using pointers or slices and `omitempty` does not behave the way you want.

### An `omitnil` example for PATCH (advanced)

A PATCH endpoint updates part of the data. Fields that are not sent should be left alone, but fields that are sent must be valid:

```go
type UpdateProfile struct {
	Bio *string `validate:"omitnil,min=3"`
}
```

| JSON body | `Bio` value | Result |
| --- | --- | --- |
| `{}` | `nil` | passes (not sent, not changed) |
| `{"bio": ""}` | pointer to `""` | fails `min` (clearing the bio is not allowed) |
| `{"bio": "Hello all"}` | pointer to `"Hello all"` | passes |

For a pointer, `omitempty` gives the same result as `omitnil` here, because `omitempty` on a pointer also only looks at `nil`. `omitnil` is used so the intent is clearer to readers.

### What `required` treats as "empty"

`required` treats a value as empty if it equals the Go zero value:

| Type | Fails `required` if |
| --- | --- |
| `string` | `""` |
| `int`, `float64` | `0` |
| `bool` | `false` |
| slice, map | `nil`. An empty slice `[]int{}` is not nil, so it **passes**. Add `min=1` if there must be at least one item |
| pointer | `nil`. A pointer to `""` or `0` **passes** |
| struct | zero value, but only with `WithRequiredStructEnabled()` |
| `time.Time` | `time.Time{}` |

**Gotcha:** `required` on an `int` rejects `0`, and on a `bool` it rejects `false`. But sometimes `0` or `false` is a valid value. For example, a product stock that really is 0, or a product that is deliberately turned off (`false`).

The fix is to use a **pointer** (`*int`, `*bool`). With a pointer, you can tell two cases apart:

- not sent at all: the value is `nil`, it fails `required`
- sent with the value 0: the value is a pointer to `0`, it passes `required`

```go
type UpdateProduct struct {
	Stock    *int  `validate:"required,gte=0"` // 0 is allowed, not sent = error
	IsActive *bool `validate:"required"`       // false is allowed
}
```

## What `min`, `max`, `len` mean depends on the type

The same tag can mean different things depending on the field type:

| Field type | `min=3` means |
| --- | --- |
| `string` | at least 3 **characters**. It counts letters, not bytes: `"héllo"` counts as 5 |
| number | the value is at least 3 |
| slice, array, map | at least 3 items |
| `time.Duration` | a minimum duration, written as a duration: `min=1m` (1 minute) |

Examples of the items in the table above:

```go
type CreateProduct struct {
	Name     string        `validate:"min=3"`  // at least 3 characters
	Stock    int           `validate:"min=3"`  // value is at least 3
	Tags     []string      `validate:"min=3"`  // at least 3 items
	CacheTTL time.Duration `validate:"min=1m"` // duration of at least 1 minute
}
```

The same applies to `max`, `len`, `eq`, `ne`, `gt`, `gte`, `lt`, and `lte`.

## Using a tag name other than `validate` (rarely used)

By default, the validator reads the tag named `validate`. You can change this name. For example, the Gin framework uses the name `binding`:

```go
validate.SetTagName("binding")

type Login struct {
	Email string `binding:"required,email"`
}
```

After `SetTagName("binding")`, the validator reads rules from `binding:"..."` instead of `validate:"..."`.
