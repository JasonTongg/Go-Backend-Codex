Client data is not always flat. Often there is an object inside an object (an address inside a profile), a list of things (items inside an order), or a map (stock per warehouse). This chapter explains how Gin checks nested data like that through the `binding` tag.

Every result in this chapter was measured with Gin v1.12.0 and validator v10.30.1 (the version installed together with Gin), through `c.ShouldBindJSON` and `httptest`.

## When contents are checked automatically, and when you need `dive`

**What it is for:** knowing when the `binding` rules inside another struct are checked too, so wrong data does not slip through because of a forgotten `dive`, and you do not write `dive` where it is not needed.

There are two rules:

1. **A field whose type is another struct is checked automatically.** The validator sees that the field is a struct, goes inside on its own, and uses the `binding` tags there. No tag is needed. This also works at any depth: a struct inside a struct inside a struct is still fully checked.
2. **The contents of slices, arrays, and maps are not checked without `dive`.** Think of a slice or map as a **box holding many items**. Without `dive`, the validator only looks at the box (is it there, how many items it holds), without opening the items inside. `dive` tells the validator to go in and check each item one by one.

| Field type | Are its contents checked automatically? |
| --- | --- |
| `Address` (struct) | yes |
| `*Address` (pointer to a struct) | yes, when not `nil` |
| `[]Item` (slice of structs) | **no**, needs `dive` |
| `[]string` (slice of plain values) | **no**, needs `dive` |
| `map[string]Item` or `map[string]int` | **no**, needs `dive` |

In a tag that uses `dive`:

- tags **before** `dive` apply to the box (slice or map) as a whole
- tags **after** `dive` apply to each of its elements

```text
Tags []string `binding:"max=5,dive,max=20"`
                        ^^^^^      ^^^^^^
                        the box    each element
                        max 5      max 20 chars
```

`dive` is used in these cases (the full explanation and test results are in the sections with the same names below):

| Case | Example tag | Meaning |
| --- | --- | --- |
| Slices of structs | `Items []Item` `binding:"required,min=1,dive"` | at least 1 item, then every `Item` is checked with the tags inside `Item` |
| Slices of plain values | `Tags []string` `binding:"max=5,dive,required,max=20"` | at most 5 tags, each tag not empty and at most 20 characters |
| Pointers inside a slice | `Items []*Item` `binding:"min=1,dive,required"` | no element may be `null` |
| Maps (values) | `Stock map[string]int` `binding:"min=1,dive,gte=0"` | no stock may be negative |
| Maps (keys and values) | `binding:"dive,keys,alphanum,max=8,endkeys,gte=0"` | keys only letters and digits, at most 8 characters; values not negative |
| Maps of structs | `Prices map[string]Item` `binding:"required,dive"` | every `Item` is checked |
| Data nested more than one level | `Rows [][]int` `binding:"min=1,dive,min=1,dive,gte=0"` | at least 1 row, each row at least 1 seat, each number not negative |

When the two are combined, `dive` is only needed on the slice. Once inside `Item`, the next struct is checked automatically again:

```go
type Item struct {
	ProductID string   `json:"product_id" binding:"required"`
	Qty       int      `json:"qty" binding:"gte=1,lte=100"`
	Ship      *Address `json:"ship"` // struct inside Item: checked automatically
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,dive"` // slice: needs dive
}
```

| Body | With `dive` | Without `dive` |
| --- | --- | --- |
| `{"items":[{"product_id":"p1","qty":2}]}` | passes | passes |
| `{"items":[{"product_id":"p1","qty":2,"ship":{"city":"","zip_code":"40a"}}]}` | `Items[0].Ship.City` (`required`), `Items[0].Ship.ZipCode` (`numeric`) | **passes** |
| `{"items":[{"product_id":"","qty":0,"ship":{"city":"Bandung"}}]}` | `Items[0].ProductID` (`required`), `Items[0].Qty` (`gte`), `Items[0].Ship.ZipCode` (`required`) | **passes** |

Without `dive`, every body passes, including a `Ship` with wrong contents. The validator never goes into the slice, so the struct inside `Item` is never reached either. The first row also shows that a `ship` that is not sent (`nil`) is skipped.

```anim
{
  "title": "The validator goes in level by level: Items, then each Item, then Ship",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "`CreateOrderRequest`"},
    {"id": "items", "label": "`Items []Item`", "sub": "`required,min=1,dive`"},
    {"id": "item", "label": "each `Item`", "sub": "`ProductID`, `Qty`"},
    {"id": "ship", "label": "`Ship *Address`", "sub": "checked automatically"}
  ],
  "edges": [
    {"from": "req", "to": "items"},
    {"from": "items", "to": "item", "label": "`dive`"},
    {"from": "item", "to": "ship"}
  ],
  "steps": [
    {"nodes": ["req", "items"], "edges": ["req>items"], "text": "The tags before `dive` (`required,min=1`) apply to the `Items` slice as a whole."},
    {"nodes": ["item"], "edges": ["items>item"], "token": {"edge": "items>item", "label": "Items[0]"}, "text": "`dive` tells the validator to go in and check each `Item` one by one."},
    {"nodes": ["item"], "text": "Inside `Item`, its own `binding` tags are used, for example `Items[0].ProductID` (`required`) and `Items[0].Qty` (`gte`)."},
    {"nodes": ["ship"], "edges": ["item>ship"], "token": {"edge": "item>ship", "label": "Ship"}, "text": "`Ship` is a struct inside `Item`, so it is checked automatically without `dive`, for example `Items[0].Ship.City` (`required`)."},
    {"nodes": ["ship"], "text": "A `ship` that is not sent (`nil`) is skipped."},
    {"nodes": ["items"], "text": "Without `dive`, the validator never goes into the slice, so `Item` and the `Ship` inside it are never checked either."}
  ]
}
```

## Structs used

```go
type Address struct {
	City    string `json:"city" binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}
```

The handler used for testing (the error response is still raw, it is cleaned up in the [Error Handling](#gin-validation--error-handling) chapter):

```go
func CreateOrder(c *gin.Context) {
	var req CreateOrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(req.Items)})
}
```

Example: the second item has no `product_id` and its `qty` is 0:

```json
{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}
```

The response is `400`:

```json
{"error":"Key: 'CreateOrderRequest.Items[1].ProductID' Error:Field validation for 'ProductID' failed on the 'required' tag\nKey: 'CreateOrderRequest.Items[1].Qty' Error:Field validation for 'Qty' failed on the 'gte' tag"}
```

To keep things short, the result tables in this chapter write an error as the field path + the rule that failed, for example `Items[1].Qty` (`gte`). The path comes from `fe.Namespace()` with the struct name at the front removed. The names are still Go names (`Items`, `Qty`). The [Error Handling](#gin-validation--error-handling) chapter turns them into JSON names (`items[1].qty`) plus a readable message.

## Structs inside structs (nested structs)

**What it is for:** a profile form with a home address, a checkout with a shipping address and a billing address, company data with an office address. The content is a JSON object inside a JSON object.

A field whose content is another struct is **automatically** checked, without any tag. For a pointer to a struct, `nil` (not sent or `null`) is skipped.

```go
type UpdateProfileRequest struct {
	Name    string   `json:"name" binding:"required,min=3,max=100"`
	Address Address  `json:"address"`                    // City & ZipCode are checked too
	Office  *Address `json:"office"`                     // nil = skipped
	Billing *Address `json:"billing" binding:"required"` // must be sent, then its content is checked
}
```

Test results (every body contains `"name":"Budi"`, and `A` means the full address `{"city":"Bandung","zip_code":"40111"}`):

| Body (besides `name`) | Result |
| --- | --- |
| `"address":A, "billing":A` | passes |
| `"billing":A` (`address` not sent) | `Address.City` (`required`), `Address.ZipCode` (`required`) |
| `"address":{"city":"","zip_code":"40a"}, "billing":A` | `Address.City` (`required`), `Address.ZipCode` (`numeric`) |
| `"address":A` (`billing` not sent) | `Billing` (`required`) |
| `"address":A, "billing":{}` | `Billing.City` (`required`), `Billing.ZipCode` (`required`) |
| `"address":A, "billing":A, "office":{"city":"Jakarta"}` | `Office.ZipCode` (`required`) |
| `"address":A, "billing":A, "office":null` | passes |

What the table shows:

- **A plain struct (not a pointer) is always checked**, even when it is not sent. If `address` is missing from the body, the `Address` field holds an empty struct, and `City` and `ZipCode` inside it fail `required`.
- **A `nil` pointer is skipped.** `office` is not sent or is `null`, so it is not checked. As soon as `office` is sent, its content is checked as usual.
- **Pointer + `required`** means the object must be sent, and then its content is checked too.
- **Each field only reports the first rule that fails.** `"40a"` fails `numeric`, so `len=5` is not checked anymore.

### The difference between `Address` and `*Address`

The `*` makes the field a **pointer**. The difference comes down to one question: **can this field be "absent"?**

| | `Address Address` (no `*`) | `Office *Address` (with `*`) |
| --- | --- | --- |
| Kind | a plain struct | a pointer to a struct |
| When not sent in the JSON | an empty struct `{City:"", ZipCode:""}` | `nil`, meaning "absent" |
| Tells "not sent" apart from "sent `{}`" | no, both become an empty struct | yes: not sent becomes `nil`, `{}` becomes an empty struct |
| Validation of its contents | always checked | checked only when not `nil` |

Think of a box on a form. Without `*`, the box is always there: if nobody fills it in, the box is still there but empty, and the validator complains "City is required". With `*`, the box may be missing entirely: if it is not sent, the validator skips it.

Field contents after the JSON body is read (Go 1.26, `encoding/json`):

| Body | `Address` | `Office` |
| --- | --- | --- |
| `{}` | `{City: ZipCode:}` | `nil` |
| `{"address":{},"office":{}}` | `{City: ZipCode:}` | `&{City: ZipCode:}` (not `nil`) |
| `{"address":null,"office":null}` | `{City: ZipCode:}` | `nil` |
| `{"address":{"city":"Bandung"},"office":{"city":"Jakarta"}}` | `{City:Bandung ZipCode:}` | `&{City:Jakarta ZipCode:}` |

A plain struct can never be `nil`, so there is no way to tell whether the client sent it. A pointer can, and that is why the validator can skip a `nil` pointer.

The three styles used in `UpdateProfileRequest` above:

| You want the data to be... | Write | Result in the test table |
| --- | --- | --- |
| always there, with its contents checked | `Address Address` | not sent → `Address.City`, `Address.ZipCode` fail `required` |
| optional, checked only when sent | `Office *Address` | `null` or not sent → passes; sent incomplete → `Office.ZipCode` fails |
| required, then its contents checked | `Billing *Address` + `binding:"required"` | not sent → `Billing` fails `required` |

For a required object, use a pointer + `required`, not a plain struct + `required`. The reason is in the next section: Gin's validator ignores `required` on a plain struct.

**Be careful when reading a pointer in code.** If `Office` is `nil`, reading `req.Office.City` stops the program with `panic: runtime error: invalid memory address or nil pointer dereference`. Check first:

```go
if req.Office != nil {
	fmt.Println(req.Office.City) // safe: office was actually sent
}
```

`req.Address.City` is safe to read at any time (it is `""` when not sent), because a plain struct is never `nil`.

## `required` on a struct field: ignored by Gin's validator

**What it is for:** the goal of writing `required` on a struct field is to make sure the client really sends an object, for example `billing` must be present at checkout, or `note` must be present even though its content is optional. This section shows that this goal is **not reached** when the field is a plain struct, and the right way to do it.

### What we expect and what happens

For example, the client must send a `note` object, but its content may be empty:

```go
type Note struct {
	Text string `json:"text" binding:"omitempty,max=10"` // its content is optional
}

type ProfileB struct {
	Note Note `json:"note" binding:"required"` // the hope: note must be sent
}
```

| Body | What we expect | What happens in Gin |
| --- | --- | --- |
| `{}` (no `note`) | rejected: "note is required" | **passes** |
| `{"note":{}}` | passes | passes |

A body without `note` is still accepted. The `required` you wrote **does nothing**, and no error or warning tells you so.

### Why is it ignored?

As in the previous section, **a plain struct can never be "absent"**:

| Body | Contents of `Note Note` after reading |
| --- | --- |
| `{}` | `{Text:""}` |
| `{"note":{}}` | `{Text:""}` |

Both results are exactly the same, so the validator cannot tell "not sent" apart from "sent but empty". That is why validator v10 **skips** `required` on a plain struct by default. The rule only applies when the validator is created with the option `validator.WithRequiredStructEnabled()`.

Gin does **not** use that option. In the Gin v1.12.0 source (`binding/default_validator.go`, function `lazyinit`), the validator is created with `validator.New()` and then `SetTagName("binding")`, with no options at all. The option cannot be turned on later either, because there is no method to change it after the validator is created. The only way to use it is to replace Gin's validator with your own, covered in the [Replacing Gin's Validator](#gin-validation--validator-sendiri) chapter.

### The fix: use a pointer

A pointer **can** be "absent" (`nil`), so `required` can work:

```go
type ProfileC struct {
	Note *Note `json:"note" binding:"required"` // pointer: required applies
}
```

| Body | `Note Note` + `required` | `Note *Note` + `required` |
| --- | --- | --- |
| `{}` | **passes** (wrong) | rejected: `Note` (`required`) |
| `{"note":{}}` | passes | passes |
| `{"note":{"text":"x"}}` | passes | passes |

### Why is the example `Note` and not `Address`?

Because this trap is **hidden** when the struct has `required` fields inside it. With `Address` (whose `City` and `ZipCode` are `required`):

1. The body `{}` makes `Address` an empty struct.
2. Its contents are still checked: the empty `City` fails `required`, and the empty `ZipCode` fails `required`.
3. The body is rejected, so it looks like `required` on the `Address` field works.

In fact, what rejects it is the `required` **inside** `Address`, not the `required` written on the `Address` field. The table below proves it: `Address Address` + `required` gives the same result as no tag. As soon as the struct's contents are all optional (like `Note`), nothing rejects the body anymore, and only then do you notice that the `required` does not work.

Other tags on a struct field, measured with `Address` (whose `City` and `ZipCode` are `required`):

| Field | `{}` | `{"address":{"city":"Bandung"}}` |
| --- | --- | --- |
| `Address Address` (no tag) | `Address.City` (`required`), `Address.ZipCode` (`required`) | `Address.ZipCode` (`required`) |
| `Address Address` + `required` | same as no tag | `Address.ZipCode` (`required`) |
| `Address Address` + `omitempty` | **passes** (empty struct is skipped) | `Address.ZipCode` (`required`) |
| `Address *Address` (no tag) | passes | `Address.ZipCode` (`required`) |
| `Address *Address` + `omitempty` | passes | `Address.ZipCode` (`required`) |
| `Address Address` + `-` | passes | passes (not checked at all) |

### Practical rule

| You want the object to be... | Write |
| --- | --- |
| required | `*Address` + `binding:"required"` |
| optional | `*Address` with no tag (or `omitempty`) |
| never use | `Address` (plain struct) + `binding:"required"`, because it looks like it works when it does not |

## Slices of structs

**What it is for:** items in an order, passengers in a ticket booking, rows in an import form. The content is an array of JSON objects.

```go
type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}
```

How to read `required,min=1,max=50,dive` from left to right:

1. `required`: the slice must not be `nil` (not sent or `null`).
2. `min=1,max=50`: 1 to 50 items.
3. `dive`: after this, check each item one by one.
4. Each element is an `Item` struct, so the tags inside `Item` (`ProductID` and `Qty`) are used.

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
    {"nodes": ["r"], "text": "`required`: the slice must not be `nil` (not sent or `null`), so `{}` fails at `Items` (`required`)."},
    {"nodes": ["m"], "edges": ["r>m"], "text": "`min=1,max=50`: 1 to 50 items, so `{\"items\":[]}` fails at `min`."},
    {"nodes": ["d"], "edges": ["m>d"], "text": "`dive`: after this, check each item one by one."},
    {"nodes": ["it"], "edges": ["d>it"], "token": {"edge": "d>it", "label": "Items[1]"}, "text": "Each element is an `Item` struct, so the tags inside `Item` are used: `Items[1].Qty` means `Qty` in the second item."}
  ]
}
```

Test results:

| Body | Result |
| --- | --- |
| `{}` | `Items` (`required`) |
| `{"items":null}` | `Items` (`required`) |
| `{"items":[]}` | `Items` (`min`) |
| `{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}` | `Items[1].ProductID` (`required`), `Items[1].Qty` (`gte`) |
| `{"items":[{"product_id":"p1","qty":101}]}` | `Items[0].Qty` (`lte`) |
| 50 valid items | passes |
| 51 valid items | `Items` (`max`) |

Field names in errors use the position (index, starting at 0): `Items[1].Qty` means `Qty` in the second item.

**Pitfall 1: a slice of structs needs `dive`.** Without `dive`, the structs inside the slice are **not checked at all**. This differs from a plain struct field (previous section), which is checked automatically.

```go
type OrderNoDive struct {
	Items []Item `json:"items" binding:"required,min=1"` // forgot dive
}
```

With this struct, `{"items":[{"product_id":"","qty":0}]}` **passes**, even though `product_id` is empty and `qty` is 0.

**Pitfall 2: `required` on a slice only rejects `nil`.** An empty array `[]` still passes `required`. With `binding:"required,dive"` (no `min=1`), the body `{"items":[]}` passes. If there must be at least 1 item, add `min=1` before `dive`.

### Limiting the number of items

`max=50` limits the number of items, but the check only runs **after** the whole body has been read into the struct. If a client sends 1 million items, all of them are read into memory first, and only then rejected by `max`. That is why `max` on a slice should be paired with a body size limit (`413`), covered in the [Error Handling](#gin-validation--error-handling) chapter.

## Slices of plain values

**What it is for:** article tags, a list of invitation emails, a list of IDs to delete at once.

For a slice of strings or numbers, the tags after `dive` apply directly to each value:

```go
type CreatePostRequest struct {
	Tags []string `json:"tags" binding:"omitempty,max=5,unique,dive,required,max=20"`
}
```

| Part | Applies to | Meaning |
| --- | --- | --- |
| `omitempty` | the slice | not sent = not checked |
| `max=5` | the slice | at most 5 tags |
| `unique` | the slice | no duplicate tags |
| `dive` | (separator) | start checking each element |
| `required` | each string | must not be an empty string |
| `max=20` | each string | at most 20 characters |

Test results:

| Body | Result |
| --- | --- |
| `{}` | passes |
| `{"tags":["go","gin"]}` | passes |
| `{"tags":["go","go"]}` | `Tags` (`unique`) |
| `{"tags":["go","","validation-in-gin-framework"]}` | `Tags[1]` (`required`), `Tags[2]` (`max`) |
| `{"tags":["a","b","c","d","e","f"]}` | `Tags` (`max`) |

`max` appears twice with different meanings: `max=5` before `dive` counts the tags, `max=20` after `dive` counts the length of each tag.

## unique: no duplicates

**What it is for:** one product may not appear twice in one order, invitation emails may not be duplicated.

For a slice of structs, `unique=FieldName` checks one specific field. The field name is the Go name (`ProductID`), not the JSON name:

```go
type CreateOrderUniqueRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,unique=ProductID,dive"`
}
```

| Body | Result |
| --- | --- |
| `{"items":[{"product_id":"p1","qty":1},{"product_id":"p1","qty":2}]}` | `Items` (`unique`) |

The error is reported on `Items` (the slice), not on a specific item. For a plain slice (`[]string`), just `unique` without a parameter is enough, like `Tags` in the previous section.

## Pointers inside a slice

**What it is for:** APIs that receive `null` inside an array and need to reject it clearly.

```go
type CreateOrderPtrRequest struct {
	Items []*Item `json:"items" binding:"required,min=1,dive,required"`
}
```

The second `required` (after `dive`) applies to each pointer: it must not be `nil`. If it is not `nil`, the `Item` content is then checked as usual.

| Body | Result |
| --- | --- |
| `{"items":[null,{"product_id":"p1","qty":0}]}` | `Items[0]` (`required`), `Items[1].Qty` (`gte`) |
| `{"items":[{"product_id":"p1","qty":1}]}` | passes |

For most APIs, `[]Item` (not pointers) is enough. A `null` inside `[]Item` is read as an empty `Item`, which then fails the rules of `Item`: `{"items":[null,{"product_id":"p1","qty":1}]}` gives `Items[0].ProductID` (`required`), `Items[0].Qty` (`gte`).

## Maps

**What it is for:** stock per warehouse (`{"jkt01": 5}`), price per variant, free-form labels on a resource. The content is a JSON object whose keys are not fixed.

In a map, you can check only the values, or both keys and values. The `keys ... endkeys` part holds the rules for keys:

```go
type UpdateStockRequest struct {
	Stock map[string]int `json:"stock" binding:"required,min=1,dive,keys,alphanum,max=8,endkeys,gte=0"`
}
```

```text
required,min=1 , dive , keys , alphanum,max=8 , endkeys , gte=0
└ for the map ┘         └─ rules for the KEY ────────┘   └ for the VALUE
```

| Part | Applies to | Meaning |
| --- | --- | --- |
| `required` | the map | must not be `nil` (not sent) |
| `min=1` | the map | at least 1 entry |
| `dive` | (separator) | start checking each map entry |
| `keys` | (opener) | "the tags after this are for the key" |
| `alphanum,max=8` | each key | letters and digits only, at most 8 characters |
| `endkeys` | (closer) | "key rules end here" |
| `gte=0` | each value | stock may not be negative |

Test results:

| Body | Result |
| --- | --- |
| `{"stock":{"jkt01":5,"bdg":0}}` | passes |
| `{}` | `Stock` (`required`) |
| `{"stock":{}}` | `Stock` (`min`) |
| `{"stock":{"jkt-1":5}}` | `Stock[jkt-1]` (`alphanum`) |
| `{"stock":{"surabaya01":5}}` | `Stock[surabaya01]` (`max`) |
| `{"stock":{"bdg":-1}}` | `Stock[bdg]` (`gte`) |

Field names in errors use the key: `Stock[bdg]`.

**Pitfall 1: without `dive`, the meaning changes completely.** Tags written without `dive` apply to the map itself. For a map, `gt=0` means "the number of entries is greater than 0", not "each value is greater than 0":

```go
type StockNoDive struct {
	Stock map[string]int `json:"stock" binding:"required,gt=0"`
}
```

| Body | Result |
| --- | --- |
| `{"stock":{"bdg":-1}}` | **passes** (1 entry, and 1 > 0) |
| `{"stock":{}}` | `Stock` (`gt`) |

**Pitfall 2: `keys` must come right after `dive`.** Otherwise the validator **panics** on the first request that uses that struct:

```go
type StockKeysNoDive struct {
	Stock map[string]int `json:"stock" binding:"keys,alphanum,endkeys"` // wrong: no dive
}
```

The panic message is `'keys' tag must be immediately preceded by the 'dive' tag`. With the Recovery middleware (included in `gin.Default()`), the client gets `500` with an empty body. Without Recovery, the server closes the connection without any response (curl prints `Empty reply from server`). This mistake only shows up when the endpoint is called, so test every endpoint at least once.

### Maps of structs

When the value is a struct, `dive` makes each struct be checked with its own tags:

```go
type SetPricesRequest struct {
	Prices map[string]Item `json:"prices" binding:"required,dive"`
}
```

| Body | Result |
| --- | --- |
| `{"prices":{"promo":{"product_id":"","qty":0}}}` | `Prices[promo].ProductID` (`required`), `Prices[promo].Qty` (`gte`) |

## More than one level deep

**What it is for:** a seat map (rows and columns), a table from a spreadsheet, a matrix. Rarely used.

Each level whose content should be checked needs its own `dive`:

```go
type SeatMapRequest struct {
	Rows [][]int `json:"rows" binding:"min=1,dive,min=1,dive,gte=0"`
}
```

| Tag | Applies to |
| --- | --- |
| `min=1` (first) | the outer slice `[][]int`: at least 1 row |
| `min=1` (second) | each row `[]int`: at least 1 seat |
| `gte=0` | each number |

| Body | Result |
| --- | --- |
| `{"rows":[[1,0],[],[2,-1]]}` | `Rows[1]` (`min`), `Rows[2][1]` (`gte`) |
| `{"rows":[]}` | `Rows` (`min`) |

## A JSON array as the body

**What it is for:** bulk endpoints, for example `POST /items/bulk` that accepts `[{...}, {...}]` directly without a wrapping object.

Gin can read a JSON array directly into a slice:

```go
func BulkCreateItems(c *gin.Context) {
	var items []Item
	if err := c.ShouldBindJSON(&items); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(items)})
}
```

Gin's validator checks each element of the slice one by one (in the source: `ValidateStruct` with `case reflect.Slice, reflect.Array`). But the result differs from usual:

- The error type is `binding.SliceValidationError`, **not** `validator.ValidationErrors`. So `errors.As(err, &verrs)` returns `false`, and helpers that look for `ValidationErrors` (like `FieldErrors` in the [Error Handling](#gin-validation--error-handling) chapter) do not recognise it.
- The numbers `[0]`, `[1]` in the error message are the **order of the errors**, not the item numbers.
- There is no place to write the slice rules (`min=1`, `max=50`), because there is no field to tag. `[]` passes.

Example: the first item is valid, the second and third are not:

```json
[{"product_id":"p1","qty":1},{"product_id":"","qty":0},{"product_id":"p3","qty":0}]
```

The response is `400`:

```json
{"error":"[0]: Key: 'Item.ProductID' Error:Field validation for 'ProductID' failed on the 'required' tag\nKey: 'Item.Qty' Error:Field validation for 'Qty' failed on the 'gte' tag\n[1]: Key: 'Item.Qty' Error:Field validation for 'Qty' failed on the 'gte' tag"}
```

`[0]` here is the **second** item (index 1), and `[1]` is the **third** item (index 2). The first item has no error, so it is not counted.

**Recommendation:** wrap the array in an object, `{"items": [...]}`, and bind it to `CreateOrderRequest`. The result is a regular `ValidationErrors`, the item numbers are correct (`Items[1].Qty`), and `min=1,max=50` can be applied.

**In short:** a struct inside a struct is checked automatically (use a pointer if it may be left out, pointer + `required` if it must be sent). Slices and maps only have their contents checked when there is a `dive`. `required` on a plain struct does not apply in Gin.
