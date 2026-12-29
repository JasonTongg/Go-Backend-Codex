User data is not always flat. Often there is a struct inside a struct (for example, an address inside the user data), or a list of things (for example, items inside an order). This chapter explains how to check nested data like that.

The key is the `dive` tag (as in "dive into"):

- tags **before** `dive` apply to the list (slice or map) as a whole
- tags **after** `dive` apply to each item in it

```text
Tags []string `validate:"min=1,dive,max=20"`
                         ^^^^^      ^^^^^^
                         the list   each item
                         at least 1 max 20 chars
```

## A struct inside a struct (nested struct)

A field that holds another struct (or a pointer to a struct) has its contents checked **automatically**, with no tag needed.

```go
type Address struct {
	City    string `validate:"required"`
	Country string `validate:"required,iso3166_1_alpha2"`
}

type User struct {
	Name    string   `validate:"required"`
	Address Address  // City and Country are validated too
	Office  *Address `validate:"omitempty"` // nil = skipped, filled = validated
	Billing *Address `validate:"required"`   // must not be nil, then its fields are checked
	Old     Address  `validate:"-"`          // old address: not checked at all
	Home    Address  `validate:"structonly"` // only struct-level validation for Address
}
```

In this example, `City` and `Country` inside `Address` are checked even though the `Address` field has no tag.

Tags you can put on a struct field, and what they do:

| Tag on a struct field | Effect |
| --- | --- |
| (no tag) | The struct contents are checked. If it is a pointer and the value is `nil`, it is skipped without error |
| `required` | The struct must not be empty (needs `WithRequiredStructEnabled()`). A pointer must not be `nil` |
| `omitempty` | A `nil` pointer is skipped |
| `-` | The struct is not checked at all |
| `structonly` | Only struct-level validation (`RegisterStructValidation`) runs, the tags on the fields inside are skipped |

If something fails, the field name in the error is written in full with dots: `User.Address.City`. That shows which field is wrong, even when it is deep inside.

## Slices and arrays

For example, an order that holds several items:

```go
type Order struct {
	Items []Item   `validate:"required,min=1,max=50,dive"` // each Item is validated
	Tags  []string `validate:"omitempty,unique,dive,required,max=20"`
}

type Item struct {
	ProductID string `validate:"required,uuid4"`
	Qty       int    `validate:"gte=1"`
}
```

How to read `required,min=1,max=50,dive` from left to right:

1. `required`: the slice must not be `nil`.
2. `min=1,max=50`: there are 1 to 50 items.
3. `dive`: after this, check each item one by one.
4. Since each item is an `Item` struct, the tags inside `Item` (`ProductID` and `Qty`) are used.

```anim
{
  "title": "Reading required,min=1,max=50,dive from left to right",
  "layout": "flow",
  "nodes": [
    {"id": "r", "label": "`required`", "sub": "not `nil`"},
    {"id": "m", "label": "`min=1,max=50`", "sub": "1 to 50 items"},
    {"id": "d", "label": "`dive`", "sub": "go into each item"},
    {"id": "it", "label": "tags in `Item`", "sub": "`ProductID`, `Qty`"}
  ],
  "edges": [
    {"from": "r", "to": "m"},
    {"from": "m", "to": "d"},
    {"from": "d", "to": "it"}
  ],
  "steps": [
    {"nodes": ["r"], "text": "`required`: the slice must not be `nil`."},
    {"nodes": ["m"], "edges": ["r>m"], "text": "`min=1,max=50`: 1 to 50 items."},
    {"nodes": ["d"], "edges": ["m>d"], "text": "`dive`: after this, check each item one by one."},
    {"nodes": ["it"], "edges": ["d>it"], "token": {"edge": "d>it", "label": "Items[2]"}, "text": "Each item is an `Item` struct, so the tags inside `Item` are used: `Order.Items[2].Qty` means `Qty` of the third item."}
  ]
}
```

For `Tags []string`, the tags after `dive` (`required,max=20`) are used for each string in it.

**Gotcha: a slice of structs must use `dive`.** Without `dive`, the structs inside the slice are **not checked at all**. This is different from a regular struct field (previous section), which is checked automatically.

The field name in the error uses the position number (index, starting from 0): `Order.Items[2].Qty` means the `Qty` field of the third item.

## Maps

A map is a set of key and value pairs, for example `{"env": "production"}`. In a map, you can check only the values, or both the keys and the values.

```go
type Config struct {
	// values: each value must be > 0
	Limits map[string]int `validate:"required,dive,gt=0"`

	// keys and values: key is 2–10 letters, value is required
	Labels map[string]string `validate:"dive,keys,alpha,min=2,max=10,endkeys,required"`
}
```

### Reading `Limits`: `required,dive,gt=0`

Picture it holding request limits per plan, for example `{"free": 100, "pro": 1000}`. Read it left to right, with `dive` as the divider:

| Part | Applies to | Meaning |
| --- | --- | --- |
| `required` | **the map** (because it is before `dive`) | the map must not be `nil` (not sent at all) |
| `dive` | (divider) | "after this, check each entry of the map one by one" |
| `gt=0` | **each value** (because it is after `dive`) | each number must be greater than 0 |

Test results:

| `Limits` value | Result |
| --- | --- |
| `nil` (not sent) | fails on `required` |
| `{}` (empty map) | **passes** |
| `{"free": 100, "pro": 0}` | `Limits[pro]` fails on `gt` |
| `{"free": 100, "pro": 1000}` | passes |

**Gotcha 1: `required` on a map only rejects `nil`.** An empty map `{}` still passes. If the map must hold at least 1 entry, add `min=1` before `dive`: `required,min=1,dive,gt=0`.

**Gotcha 2: without `dive`, the meaning changes completely.** A `gt` written before `dive` (or with no `dive`) applies to the map itself, and for a map it means "the number of entries is greater than 0":

| Tag | `{"pro": 0}` | `{}` |
| --- | --- | --- |
| `required,dive,gt=0` | fails (value 0 is not > 0) | passes |
| `required,gt=0` (no `dive`) | **passes** (1 entry, 1 > 0) | fails (0 entries) |

So `gt=0` without `dive` does not check the numbers inside at all.

### Reading `Labels`: `dive,keys,...,endkeys,required`

Picture it holding server labels, for example `{"env": "prod", "team": "payment"}`. Here the keys are checked too, so there is a `keys ... endkeys` part:

```text
dive , keys , alpha,min=2,max=10 , endkeys , required
       └──── rules for the KEY ───────────┘   └ rules for the VALUE
```

| Part | Applies to | Meaning |
| --- | --- | --- |
| (no tag before `dive`) | the map | the map is not checked, it may be `nil` or empty |
| `dive` | (divider) | start checking each entry of the map |
| `keys` | (opener) | "the tags after this are for the key" |
| `alpha,min=2,max=10` | **each key** | key is letters only, 2 to 10 long |
| `endkeys` | (closer) | "key rules end here" |
| `required` | **each value** | value must not be an empty string |

Test results:

| `Labels` value | Result |
| --- | --- |
| `{"env": "prod"}` | passes |
| `{"e": "prod"}` | `Labels[e]` fails on `min` (key is only 1 letter) |
| `{"env1": "prod"}` | `Labels[env1]` fails on `alpha` (key has a digit) |
| `{"env": ""}` | `Labels[env]` fails on `required` (empty value) |
| `nil` | passes (the map itself has no rules) |

### Does `keys` need `dive` in front of it?

**Yes, always, and it must come right after `dive`.** Otherwise the validator does not return a validation error, it **panics** (the program crashes) when validation runs:

| Tag | Result |
| --- | --- |
| `dive,keys,alpha,endkeys,required` | correct |
| `keys,alpha,endkeys,required` (no `dive`) | panic: `'keys' tag must be immediately preceded by the 'dive' tag` |
| `dive,required,keys,alpha,endkeys` (a tag between `dive` and `keys`) | the same panic |

The reason makes sense: keys and values only exist in the map's **entries**, so you have to "dive in" with `dive` before you can check keys.

`keys ... endkeys` itself is **optional**. If you only want to check values, `dive,<value rules>` is enough, like `Limits`. And if you only want to check keys, `dive,keys,<key rules>,endkeys` with nothing after it is enough.

### The full pattern

```text
<tags for the map>,dive,keys,<tags for the key>,endkeys,<tags for the value>
```

- Tags before `dive`: for the map itself (`required` = not `nil`, `min=1` = at least 1 entry).
- `keys` must come **right** after `dive`, and is closed with `endkeys`.
- Without `keys ... endkeys`, the tags after `dive` apply only to values.
- The field name in the error uses the key: `Config.Labels[env]`.

## Data nested more than one level deep (rarely used)

Every level whose contents you want to check needs its own `dive`. For example, a slice inside a slice (`[][]string`, like a table of rows and columns):

```go
// [][]string
Matrix [][]string `validate:"min=1,dive,min=1,dive,required"`
//                   └ [][]  └ []string    └ string
```

| Tag | Applies to |
| --- | --- |
| `min=1` (first) | the outer slice `[][]string` |
| `min=1` (second) | each inner slice `[]string` |
| `required` | each `string` |

`dive,dive,required` (with no tag in the middle) is also allowed. It means the inner slices are not checked, and it goes straight to each string.

## unique: no duplicates allowed

```go
Emails  []string  `validate:"unique"`        // no duplicate strings allowed
Members []Member  `validate:"unique=Email"`  // no Members with a duplicate Email allowed
Scores  map[string]int `validate:"unique"`  // for maps: the values must be unique
```

- For a plain slice: the same value must not appear twice.
- For a slice of structs: `unique=Email` means no two `Member`s may have the same `Email`.
- For a map: the values must be unique.

## Pointers inside a slice

```go
Items []*Item `validate:"dive,required"` // each pointer must not be nil, then its contents are validated
```

With `dive,required`, every pointer in the slice must not be `nil`. If it is not `nil`, the `Item` it points to is then checked as usual.

**In short:** a struct inside a struct is checked automatically. Slices and maps only have their contents checked when there is a `dive`.
