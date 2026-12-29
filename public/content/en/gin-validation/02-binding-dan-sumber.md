This chapter covers two things. First, how to write rules in the `binding` tag: which symbols to use and the traps. Second, where the data is read from: the JSON body, the query string, the path, headers, or a form, with the `ShouldBind...` method for each. At the end it explains the difference between `Bind` and `ShouldBind`.

Every result in this chapter was measured with Gin v1.12.0 (validator v10.30.1). The example handlers use the response shape from the [Introduction & Setup chapter](#gin-validation--pengantar): 422 `{"errors": {...}}` for validation failures and 400 `{"message": "..."}` for data that cannot be read. The content of `errors` here is still `Go field → rule name` from the temporary `fieldTags` helper. The version with proper messages is in the [Error Handling chapter](#gin-validation--error-handling).

## The shape of the `binding` tag

**What it is for:** writing all the rules of one field on one line, for example "required and must be an email", "may be empty, but if filled at least 3 letters", or "an email or a phone number".

```go
Field Type `binding:"rule1,rule2=param,rule3|rule4"`
```

| Symbol | Meaning | Example |
| --- | --- | --- |
| `,` | **AND**: every rule must pass, checked from left to right | `required,email` |
| `=` | gives a parameter to a rule | `min=3` |
| `\|` | **OR**: one passing rule is enough | `email\|e164` |
| space inside a parameter | separator when the parameter holds several values | `oneof=admin user guest` |
| `omitempty` (in front) | if empty, skip every rule after it | `omitempty,min=3` |
| `-` | do not check this field at all | `binding:"-"` |
| `0x2C` / `0x7C` | how to write a `,` / `\|` character inside a parameter | `excludesall=0x2C` |

All symbols in one struct:

```go
type SignupForm struct {
	Contact string `json:"contact" binding:"required,email|e164"`
	Role    string `json:"role"    binding:"omitempty,oneof=admin user guest"`
	Nick    string `json:"nick"    binding:"omitempty,min=3"`
	Tags    string `json:"tags"    binding:"excludesall=0x2C"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"contact":"budi@mail.com","tags":"a b"}` | 200 | passes |
| `{"contact":"+628123456789","role":"admin"}` | 200 | passes (a phone number is accepted through `e164`) |
| `{"contact":"0812","role":"root","nick":"ab","tags":"a,b"}` | 422 | `{"Contact":"email\|e164","Nick":"min","Role":"oneof","Tags":"excludesall"}` |
| `{"contact":"budi@mail.com","nick":""}` | 200 | passes (an empty `nick` is skipped by `omitempty`) |

From this table:

- When an OR rule fails, its full name is reported: `email|e164`.
- `0x2C` is the code for the comma character. It is written this way because `,` already means AND. `"a,b"` is rejected, `"a b"` passes.

### Rule order

Rules are checked from left to right. As soon as one rule fails, that field **stops being checked**, so one field produces at most one error.

With `RegisterRequest` from the Introduction chapter, the body `{"name":"","email":"","age":20,"password":""}` produces:

```json
{"errors":{"Email":"required","Name":"required","Password":"required"}}
```

`Name` fails on `required`, not on `min=3`, because `min` is never reached. That is why `required` or `omitempty` always goes **first**.

```anim
{
  "title": "Rules are checked left to right and stop at the first one that fails",
  "layout": "flow",
  "nodes": [
    {"id": "v", "label": "`Name`", "sub": "value `\"\"`"},
    {"id": "req", "label": "`required`"},
    {"id": "min", "label": "`min=3`"}
  ],
  "edges": [
    {"from": "v", "to": "req"},
    {"from": "req", "to": "min", "dashed": true}
  ],
  "steps": [
    {"nodes": ["v"], "edges": ["v>req"], "token": {"edge": "v>req", "label": "\"\""}, "text": "The empty `Name` value goes to the leftmost rule, `required`."},
    {"nodes": ["req"], "text": "`required` fails, so checking `Name` stops and it has only one error: `required`."},
    {"nodes": ["min"], "edges": ["req>min"], "text": "`min=3` is never reached; that is why `required` or `omitempty` always goes first."}
  ]
}
```

### `-`: skip a field

For plain fields (strings, numbers), `binding:"-"` is the same as writing no `binding` tag. The difference shows on **struct**-typed fields. Gin always checks the rules inside nested structs, unless the field is marked with `-`:

```go
type Shipment struct {
	From Address `json:"from"`
	To   Address `json:"to" binding:"-"`
}
```

The body `{}` produces errors only from `From`:

```text
Key: 'Shipment.From.City' Error:Field validation for 'City' failed on the 'required' tag
Key: 'Shipment.From.ZipCode' Error:Field validation for 'ZipCode' failed on the 'required' tag
```

The `City` and `ZipCode` rules inside `To` are not checked at all.

### Three traps

- **No space after a comma.** `binding:"required, email"` is read as the rule `" email"` (with a leading space).
- **Upper and lower case are different.** `Required` is not the same as `required`.
- **An unknown rule causes a panic, not an error.** The validator does not return `err`; it panics straight away.

Test results for the first two traps with `gin.Recovery()` installed:

| Tag | Status | Panic message in the log |
| --- | --- | --- |
| `binding:"required, email"` | 500 | `Undefined validation function ' email' on field 'Email'` |
| `binding:"Required,email"` | 500 | `Undefined validation function 'Required' on field 'Email'` |

This panic happens the **first time the struct is validated**, not when the program starts. The program runs fine, then the endpoint fails when it is called. With `gin.New()` and no `Recovery`, the client gets no response at all (see the Introduction chapter). The safest habit: every endpoint has at least one test that sends a real request.

## Name tags and rule tags

**What it is for:** reading data from the right place. One endpoint may take the ID from the path, filters from the query string, a token from a header, and the main data from the body.

Every field needs two kinds of tags:

- **a name tag**: the name of the data in the request that is read into this field. The kind of tag depends on the data source.
- **the `binding` tag**: the validation rules. The same for every source.

| Data source | Method | Name tag | Request example |
| --- | --- | --- | --- |
| JSON body | `ShouldBindJSON` | `json` | `{"email":"budi@mail.com"}` |
| query string | `ShouldBindQuery` | `form` | `/products?page=2` |
| path (route) | `ShouldBindUri` | `uri` | `/users/:id` |
| header | `ShouldBindHeader` | `header` | `X-Request-ID: ...` |
| HTML form / file upload | `ShouldBind` | `form` | `email=budi%40mail.com` |
| automatic, by `Content-Type` | `ShouldBind` | `json` or `form` | see the `ShouldBind` section |

Every method above does the same two steps: **fill the struct from the request, then run the `binding` rules**. If the first step fails (for example `page=abc` cannot become a number), the second step does not run and the error is not a `validator.ValidationErrors`.

```anim
{
  "title": "Two steps in every ShouldBind...: fill the struct, then run the binding rules",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request"},
    {"id": "fill", "label": "1. fill the struct", "sub": "`json` / `form` / `uri`"},
    {"id": "rules", "label": "2. `binding` rules"},
    {"id": "h", "label": "handler", "sub": "`err == nil`"}
  ],
  "edges": [
    {"from": "req", "to": "fill"},
    {"from": "fill", "to": "rules"},
    {"from": "rules", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>fill"], "token": {"edge": "req>fill", "label": "request"}, "text": "A request comes in, and the handler calls one of the `ShouldBind...` methods."},
    {"nodes": ["fill"], "text": "Step 1: fill the struct from the request, using the name tag (`json`, `form`, `uri`, `header`)."},
    {"nodes": ["fill"], "text": "If step 1 fails (for example `page=abc` cannot become a number), step 2 does not run and the error is not a `validator.ValidationErrors`."},
    {"nodes": ["rules"], "edges": ["fill>rules"], "token": {"edge": "fill>rules", "label": "struct"}, "text": "Step 2: run the rules in the `binding` tag, the same for every source."},
    {"nodes": ["h"], "edges": ["rules>h"], "token": {"edge": "rules>h", "label": "err == nil"}, "text": "If `err == nil`, the data passed every rule and the handler can go on."}
  ]
}
```

If the name tag is missing, Gin uses **the Go field name as is**. For example, for a query:

```go
type SearchQuery struct {
	Search string // no form tag
}
```

| URL | Value of `Search` |
| --- | --- |
| `/search?Search=kopi` | `"kopi"` |
| `/search?search=kopi` | `""` (lowercase does not match) |

So always write the name tag explicitly.

## Query string: `ShouldBindQuery` and the `form` tag

**What it is for:** list pages with paging, sorting, and filters, such as `/products?page=2&per_page=20&sort=-created_at&tag=promo`.

```go
type ListQuery struct {
	Page    int      `form:"page"                json:"page"     binding:"omitempty,min=1"`
	PerPage int      `form:"per_page,default=20" json:"per_page" binding:"min=1,max=100"`
	Sort    string   `form:"sort"                json:"sort"     binding:"omitempty,oneof=name created_at -created_at"`
	Tags    []string `form:"tag"                 json:"tags"     binding:"omitempty,max=3"`
}

func listProducts(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}
	c.JSON(http.StatusOK, q)
}
```

What the `form` tags do here:

- `form:"page"`: the `page` parameter in the URL goes into `Page`. The text `"2"` is converted to the number `2` automatically.
- `form:"per_page,default=20"`: if `per_page` is not sent or is empty, its value is `20`. The default is applied **before** validation, so `min=1` on `PerPage` never fails because the parameter was left out.
- `form:"tag"` on a slice: `?tag=promo&tag=baru` becomes `["promo","baru"]`.

The `json` tag is only for the `c.JSON(..., q)` response in this example; it is not used to read the query.

| URL | Status | Response |
| --- | --- | --- |
| `/products?page=2&per_page=50&sort=-created_at&tag=promo&tag=baru` | 200 | `{"page":2,"per_page":50,"sort":"-created_at","tags":["promo","baru"]}` |
| `/products` | 200 | `{"page":0,"per_page":20,"sort":"","tags":null}` |
| `/products?per_page=` | 200 | `{"page":0,"per_page":20,"sort":"","tags":null}` |
| `/products?page=0&per_page=500&sort=price&tag=a&tag=b&tag=c&tag=d` | 422 | `{"errors":{"PerPage":"max","Sort":"oneof","Tags":"max"}}` |
| `/products?page=abc` | 400 | `{"message":"strconv.ParseInt: parsing \"abc\": invalid syntax"}` |

From this table:

- `page=0` passes because of `omitempty`: the number `0` counts as empty.
- `max=3` on a slice means at most 3 items. Four `tag` values are rejected.
- `page=abc` gets 400, not 422. The text `abc` cannot be converted to a number, so validation never runs.

### Dates in the query

A `time.Time` field needs a `time_format` tag holding a Go date layout. Add `time_utc:"1"` so the date is read as UTC. Without it, the date is read in the server's local time zone.

```go
type ReportQuery struct {
	From time.Time `form:"from" time_format:"2006-01-02" time_utc:"1" binding:"required"`
	To   time.Time `form:"to"   time_format:"2006-01-02" time_utc:"1" binding:"required,gtfield=From"`
}
```

| URL | Status | Response |
| --- | --- | --- |
| `/reports?from=2026-01-01&to=2026-01-31` | 200 | `{"From":"2026-01-01T00:00:00Z","To":"2026-01-31T00:00:00Z"}` |
| `/reports?from=2026-01-31&to=2026-01-01` | 422 | `{"errors":{"To":"gtfield"}}` |
| `/reports?from=2026-01-31` | 422 | `{"errors":{"To":"required"}}` |
| `/reports?from=31-01-2026&to=2026-02-01` | 400 | `{"message":"parsing time \"31-01-2026\" as \"2006-01-02\": cannot parse \"31-01-2026\" as \"2006\""}` |

`gtfield=From` means `To` must be after `From`. Rules that compare fields are covered in the [Built-in Rules chapter](#gin-validation--tag-bawaan).

#### Why `2006-01-02`?

`2006-01-02` is not a real date but a **format example**. Go does not use codes like `YYYY-MM-DD`. Go uses one fixed **reference date**, and you write that reference date in the shape you want:

```text
Mon Jan 2 15:04:05 MST 2006
```

Its numbers are deliberately in order, 1 to 7:

| Part | Code in the layout | Reference number |
| --- | --- | --- |
| month | `01`, `1`, or `Jan` | 1 |
| day | `02` or `2` | 2 |
| hour | `15` (24-hour) or `03` (12-hour) | 3 (PM) |
| minute | `04` | 4 |
| second | `05` | 5 |
| year | `2006` or `06` | 6 |
| time zone | `-0700` | 7 |

So `time_format:"2006-01-02"` means "4-digit year, dash, 2-digit month, dash, 2-digit day". Go does not read `2006` as the year 2006, but as "put the year here".

Experiment with Go 1.26, formatting 24 December 2026 at 09:05:07:

| Layout | Result |
| --- | --- |
| `2006-01-02` | `2026-12-24` |
| `02/01/2006` | `24/12/2026` |
| `02-01-2006 15:04` | `24-12-2026 09:05` |
| `2 Jan 2006` | `24 Dec 2026` |
| `YYYY-MM-DD` | `YYYY-MM-DD` (not recognized, printed as is) |
| `2026-27-03` | `24246-247-09` (garbled) |

The layout `2026-27-03` is garbled because Go reads every piece as a code, not as a plain number:

| Piece | Read as | Result |
| --- | --- | --- |
| `2` | day | `24` |
| `02` | 2-digit day | `24` |
| `6` | not a code, printed as is | `6` |
| `-` | dash | `-` |
| `2` | day | `24` |
| `7` | not a code, printed as is | `7` |
| `-` | dash | `-` |
| `03` | hour (12-hour) | `09` |

When reading input, a wrong layout gives an error right away:

| Layout | Input | Result |
| --- | --- | --- |
| `2006-01-02` | `2026-01-31` | 31 January 2026 |
| `02-01-2006` | `31-01-2026` | 31 January 2026 |
| `2006-01-02` | `31-01-2026` | error `cannot parse "31-01-2026" as "2006"` |
| `2026-27-03` | `2026-01-31` | error `cannot parse "-01-31" as "6-"` |

The third row is what causes the 400 reply in the `/reports` table above: the input order does not match the layout.

How to use it: write **Go's reference date** in the shape of the input you accept.

- Input `2026-12-24` → `time_format:"2006-01-02"`.
- Input `24/12/2026` → `time_format:"02/01/2006"`.

The order to remember: **01/02 03:04:05 PM '06 -0700**. Go also has ready-made names, such as `time.DateOnly` (`"2006-01-02"`) and `time.RFC3339` (`"2006-01-02T15:04:05Z07:00"`).

## Path: `ShouldBindUri` and the `uri` tag

**What it is for:** detail, update, or delete endpoints that carry an ID in the path, such as `GET /users/:id` or `DELETE /orders/:id`.

The name in the `uri` tag must match the parameter name in the route (`:id` → `uri:"id"`).

```go
type UserURI struct {
	ID string `uri:"id" binding:"required,uuid"`
}

type OrderURI struct {
	ID int `uri:"id" binding:"required,gt=0"`
}

// router.GET("/users/:id", ...)  → c.ShouldBindUri(&UserURI{})
// router.GET("/orders/:id", ...) → c.ShouldBindUri(&OrderURI{})
```

| URL | Status | Response |
| --- | --- | --- |
| `/users/550e8400-e29b-41d4-a716-446655440000` | 200 | `{"ID":"550e8400-e29b-41d4-a716-446655440000"}` |
| `/users/42` | 422 | `{"errors":{"ID":"uuid"}}` |
| `/orders/42` | 200 | `{"ID":42}` |
| `/orders/0` | 422 | `{"errors":{"ID":"required"}}` |
| `/orders/abc` | 400 | `{"message":"strconv.ParseInt: parsing \"abc\": invalid syntax"}` |

`/orders/0` fails on `required`, not on `gt=0`, because `0` is the empty value of an `int`.

For paths, many APIs choose to reply **404** for every invalid ID (both 400 and 422), because for the client it means the same thing: "that data does not exist". There is an example in the Combining section below.

## `uri` or `form`?

**What it is for:** picking the right tag when an ID or another value can come from the URL. Both look like they "read the URL", but they read different parts of it.

```text
POST /orders/42?id=99
     └───┬────┘ └─┬─┘
       path     query string

body (form):  id=7
```

| Tag | Reads from | Example | Method |
| --- | --- | --- | --- |
| `uri` | the **path**, the part declared in the route (`:id`) | `/orders/`**`42`** | `ShouldBindUri` |
| `form` | the **query string**, the part after `?` | `/orders/42?`**`id=99`** | `ShouldBindQuery` |
| `form` | the **form body** from an HTML form (`application/x-www-form-urlencoded` or a file upload) | body **`id=7`** | `ShouldBind` |

The name `form` is misleading. It comes from HTML forms, but in Go the query string and the form body are stored in the same place (`Request.Form`), so Gin uses one tag for both. Only `uri` reads the path.

Experiment: the route `/orders/:id` with the two structs below, read with three methods.

```go
type ByURI struct {
	ID int `uri:"id"`
}

type ByForm struct {
	ID int `form:"id"`
}
```

| Request | `ShouldBindUri` (`uri`) | `ShouldBindQuery` (`form`) | `ShouldBind` (`form`) |
| --- | --- | --- | --- |
| `GET /orders/42` | 42 | 0 | 0 |
| `GET /orders/42?id=99` | 42 | 99 | 99 |
| `POST /orders/42`, body `id=7` | 42 | 0 | 7 |
| `POST /orders/42?id=99`, body `id=7` | 42 | 99 | 7 |

From this table:

- `uri` is always `42`. It only looks at `/orders/42`; `?id=99` and the body are not read.
- `ShouldBindQuery` only reads the part after `?`. For `/orders/42` without `?id=...` the result is `0`, even though the path contains `42`.
- `ShouldBind` with the `form` tag reads both the query and the body. When both are present, the body value wins (`7`, not `99`).

| The data is in | Example | Tag and method |
| --- | --- | --- |
| the route, pointing at a record | `GET /users/:id`, `DELETE /orders/:id` | `uri` + `ShouldBindUri` |
| filters or paging | `/products?page=2&sort=name` | `form` + `ShouldBindQuery` |
| an HTML form or upload | login form, avatar upload | `form` + `ShouldBind` |
| a JSON body | `{"name":"Kopi"}` | `json` + `ShouldBindJSON` |

An easy way to remember: a colon (`:id`) in the route means `uri`. A question mark (`?`) or an HTML form means `form`.

## Headers: `ShouldBindHeader` and the `header` tag

**What it is for:** headers the client must send, such as `X-Request-ID` for tracing, the app version, or the client type.

```go
type ClientHeader struct {
	RequestID string `header:"X-Request-ID" binding:"required,uuid"`
	Client    string `header:"X-Client"     binding:"omitempty,oneof=web android ios"`
}
```

| Headers sent | Status | Response |
| --- | --- | --- |
| `X-Request-ID: 550e8400-e29b-41d4-a716-446655440000`, `X-Client: android` | 200 | `{"RequestID":"550e8400-e29b-41d4-a716-446655440000","Client":"android"}` |
| (none) | 422 | `{"errors":{"RequestID":"required"}}` |
| `x-request-id: 550e8400-e29b-41d4-a716-446655440000`, `x-client: desktop` | 422 | `{"errors":{"Client":"oneof"}}` |

The third row shows that header names are **case-insensitive**: `x-request-id` is still read. Gin normalizes the header name before matching.

## `ShouldBind`: automatic choice by `Content-Type`

**What it is for:** one endpoint that accepts JSON from a mobile app **and** a plain HTML form from a website, such as `POST /login`.

`ShouldBind` looks at the method and the `Content-Type` header, then picks the matching reader. The struct needs both `json` **and** `form` tags:

```go
type LoginForm struct {
	Email    string `form:"email"    json:"email"    binding:"required,email"`
	Password string `form:"password" json:"password" binding:"required,min=8"`
}
```

| Request | Read as | Status | Result |
| --- | --- | --- | --- |
| `POST`, `Content-Type: application/json`, JSON body | JSON | 200 | passes |
| `POST`, `Content-Type: application/x-www-form-urlencoded`, `email=budi%40mail.com&password=rahasia123` | form | 200 | passes |
| `GET /login?email=budi%40mail.com&password=rahasia123` (a JSON body is also sent) | query | 200 | passes, the body is ignored |
| `POST` without `Content-Type`, JSON body | form | 422 | `{"Email":"required","Password":"required"}` |
| `POST`, `Content-Type: text/plain`, JSON body | form | 422 | `{"Email":"required","Password":"required"}` |

From this table:

- **A `GET` request is always read from the query string**, whatever its `Content-Type`.
- **An unknown or empty `Content-Type` is read as a form.** The JSON body is not read, so every field is empty. This is different from `ShouldBindJSON`, which ignores `Content-Type`.
- **A missing `form` tag makes forms always fail.** A struct with only `json` tags receives the form `email=...&password=...` with the result 422 `{"Email":"required","Password":"required"}`, because Gin looks for parameters named `Email` and `Password` (the Go field names).

If an endpoint only accepts JSON, use `ShouldBindJSON`. It is clearer and does not depend on a header from the client.

## Forms and file uploads

**What it is for:** forms for uploading a profile photo, attaching a document, or a proof of transfer.

A `multipart/form-data` body is read with `ShouldBind`. A file is read into a field of type `*multipart.FileHeader`, and `required` makes sure the file is there:

```go
type AvatarForm struct {
	Name   string                `form:"name"   binding:"required"`
	Avatar *multipart.FileHeader `form:"avatar" binding:"required"`
}

func uploadAvatar(c *gin.Context) {
	var form AvatarForm
	if err := c.ShouldBind(&form); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}
	c.JSON(http.StatusOK, gin.H{
		"name":     form.Name,
		"filename": form.Avatar.Filename,
		"size":     form.Avatar.Size,
	})
}
```

```bash
curl -X POST localhost:8080/avatar -F name=Budi -F avatar=@budi.png
```

| Form content | Status | Response |
| --- | --- | --- |
| `name=Budi`, file `budi.png` (10 bytes) | 200 | `{"filename":"budi.png","name":"Budi","size":10}` |
| `name=Budi`, no file | 422 | `{"errors":{"Avatar":"required"}}` |

The validator can only check **whether** a file is there. Size and file type (for example PNG only, at most 2 MB) are checked in the handler from `form.Avatar.Size` and the file content.

## Combining: path, query, and body at once

**What it is for:** endpoints such as `POST /orders/:id/items?dry_run=true` that take the ID from the path, options from the query, and data from the body.

Make **one struct per source**, then bind them one by one:

```go
type ItemURI struct {
	OrderID int `uri:"id" binding:"required,gt=0"`
}

type ItemQuery struct {
	DryRun bool `form:"dry_run"`
}

type AddItemRequest struct {
	ProductID int `json:"product_id" binding:"required,gt=0"`
	Qty       int `json:"qty"        binding:"required,min=1,max=99"`
}

// router.POST("/orders/:id/items", addItem)
func addItem(c *gin.Context) {
	var uri ItemURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusNotFound, gin.H{"message": "order not found"})
		return
	}

	var q ItemQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	var item AddItemRequest
	if err := c.ShouldBindJSON(&item); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	c.JSON(http.StatusCreated, gin.H{
		"order_id": uri.OrderID,
		"dry_run":  q.DryRun,
		"item":     item,
	})
}
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /orders/7/items?dry_run=true`, `{"product_id":10,"qty":2}` | 201 | `{"dry_run":true,"item":{"product_id":10,"qty":2},"order_id":7}` |
| `POST /orders/0/items`, `{"product_id":10,"qty":2}` | 404 | `{"message":"order not found"}` |
| `POST /orders/abc/items`, `{"product_id":10,"qty":2}` | 404 | `{"message":"order not found"}` |
| `POST /orders/7/items?dry_run=maybe`, `{"product_id":10,"qty":2}` | 400 | `{"message":"strconv.ParseBool: parsing \"maybe\": invalid syntax"}` |
| `POST /orders/7/items`, `{"product_id":10,"qty":0}` | 422 | `{"errors":{"Qty":"required"}}` |
| `POST /orders/7/items`, `{"qty":100}` | 422 | `{"errors":{"ProductID":"required","Qty":"max"}}` |

Why not one struct with `uri`, `form`, and `json` tags together? Because every `ShouldBind...` runs **all** the rules in the struct. When `ShouldBindUri` runs, the body fields are still empty and fail `required` immediately.

### One request, four sources

**Use it for:** seeing clearly **which part of the request is read by which method**. This example uses all four sources at once: path, query string, header, and JSON body.

The request the client sends:

```http
PUT /users/7?notify=true&tag=go&tag=sql
X-Request-Id: abc-123
Content-Type: application/json

{"name":"Ann","address":{"city":"Jakarta"}}
```

One struct per source, then bind them one by one:

```go
type UserURI struct {
	ID int `uri:"id" binding:"required,min=1"`
}

type UserQuery struct {
	Notify bool     `form:"notify"`
	Tags   []string `form:"tag"`
	Page   int      `form:"page,default=1"`
}

type UserHeader struct {
	RequestID string `header:"X-Request-Id"`
}

type UpdateUserRequest struct {
	Name    string `json:"name" binding:"required"`
	Address struct {
		City string `json:"city"`
	} `json:"address"`
}

// router.PUT("/users/:id", updateUser)
func updateUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}

	var q UserQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	var h UserHeader
	if err := c.ShouldBindHeader(&h); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	var body UpdateUserRequest
	if err := c.ShouldBindJSON(&body); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"id":         uri.ID,
		"notify":     q.Notify,
		"tags":       q.Tags,
		"page":       q.Page,
		"request_id": h.RequestID,
		"name":       body.Name,
		"city":       body.Address.City,
	})
}
```

The part of the request each method reads, and what the struct holds afterwards:

| Method | Part of the request it reads | Struct after binding |
| --- | --- | --- |
| `ShouldBindUri(&uri)` | `7` from `/users/7`, matched to `:id` in the route | `UserURI{ID: 7}` |
| `ShouldBindQuery(&q)` | `notify=true&tag=go&tag=sql` (after `?`) | `UserQuery{Notify: true, Tags: ["go","sql"], Page: 1}` |
| `ShouldBindHeader(&h)` | the line `X-Request-Id: abc-123` | `UserHeader{RequestID: "abc-123"}` |
| `ShouldBindJSON(&body)` | the body `{"name":"Ann","address":{"city":"Jakarta"}}` | `Name: "Ann"`, `Address.City: "Jakarta"` |

Each method **only looks at its own part**: `ShouldBindQuery` does not read the body, `ShouldBindJSON` does not read the URL, and `ShouldBindUri` only reads the parameters written with `:` in the route. `Page` is `1` because `page` was not sent, so `default=1` applies.

Results for a few request variations (all with `Content-Type: application/json`):

| Request | Status | Response |
| --- | --- | --- |
| the request above | 200 | `{"city":"Jakarta","id":7,"name":"Ann","notify":true,"page":1,"request_id":"abc-123","tags":["go","sql"]}` |
| `PUT /users/7`, no header, `{"name":"Ann"}` | 200 | `{"city":"","id":7,"name":"Ann","notify":false,"page":1,"request_id":"","tags":null}` |
| `PUT /users/7?page=3`, `x-request-id: abc-123`, `{"name":"Ann","age":30}` | 200 | `{"city":"","id":7,"name":"Ann","notify":false,"page":3,"request_id":"abc-123","tags":null}` |
| `PUT /users/abc`, `{"name":"Ann"}` | 404 | `{"message":"user not found"}` |
| `PUT /users/0`, `{"name":"Ann"}` | 404 | `{"message":"user not found"}` |
| `PUT /users/7?notify=maybe`, `{"name":"Ann"}` | 400 | `{"message":"strconv.ParseBool: parsing \"maybe\": invalid syntax"}` |
| `PUT /users/7`, `{"address":{"city":"Jakarta"}}` | 422 | `{"errors":{"Name":"required"}}` |
| `PUT /users/7`, empty body | 400 | `{"message":"EOF"}` |

From this table:

- **Anything not sent is not an error**, unless the field has `binding:"required"`. A missing header leaves `request_id` empty, and a missing `tag` makes `tags` `null`.
- **A default is only used when the parameter is not sent.** `?page=3` still gives `3`.
- **Header names ignore upper and lower case.** `x-request-id` still lands in `RequestID`.
- **JSON fields that are not in the struct are ignored.** `"age":30` causes no error.
- **Text that cannot become the field's type** (`abc` to `int`, `maybe` to `bool`) fails before validation, so the error is not a validation error. `/users/0` fails the `required` rule because `0` is the empty value for `int`.
- **An empty body** makes `ShouldBindJSON` fail with `EOF`.

## Reading the body twice: `ShouldBindBodyWith`

**What it is for:** bodies that can have several shapes, such as a payment whose `type` is card or transfer, each with its own required fields.

A request body can only be read **once**. A second `ShouldBindJSON` in the same handler gets a body that has already been consumed:

```go
type CardPayment struct {
	Type string `json:"type" binding:"required,eq=card"`
	Card string `json:"card" binding:"required,len=16"`
}

type TransferPayment struct {
	Type string `json:"type" binding:"required,eq=transfer"`
	Bank string `json:"bank" binding:"required"`
}

func twice(c *gin.Context) {
	var card CardPayment
	var transfer TransferPayment
	err1 := c.ShouldBindJSON(&card)
	err2 := c.ShouldBindJSON(&transfer) // the body has already been read
	c.JSON(http.StatusOK, gin.H{"err1": fmt.Sprint(err1), "err2": fmt.Sprint(err2)})
}
```

With the body `{"type":"transfer","bank":"BCA"}`, `err1` holds a `CardPayment` validation error (expected, since this is a transfer), but `err2` holds `EOF`: the body is empty, even though the data fits `TransferPayment`.

`ShouldBindBodyWithJSON` stores the body in the context the first time it is read, then reuses that copy for later calls:

```go
func pay(c *gin.Context) {
	var card CardPayment
	if err := c.ShouldBindBodyWithJSON(&card); err == nil {
		c.JSON(http.StatusOK, gin.H{"via": "card", "card": card.Card})
		return
	}

	var transfer TransferPayment
	if err := c.ShouldBindBodyWithJSON(&transfer); err == nil {
		c.JSON(http.StatusOK, gin.H{"via": "transfer", "bank": transfer.Bank})
		return
	}

	c.JSON(http.StatusUnprocessableEntity, gin.H{"message": "type must be card or transfer"})
}
```

| Body | Status | Response |
| --- | --- | --- |
| `{"type":"card","card":"4111111111111111"}` | 200 | `{"card":"4111111111111111","via":"card"}` |
| `{"type":"transfer","bank":"BCA"}` | 200 | `{"bank":"BCA","via":"transfer"}` |
| `{"type":"cash"}` | 422 | `{"message":"type must be card or transfer"}` |

`ShouldBindBodyWithJSON` is the same as `ShouldBindBodyWith(&obj, binding.JSON)`. There are also XML, YAML, TOML, and plain-text versions. If the body is read only once, use plain `ShouldBindJSON`, because there is no need to copy the body into memory.

### What `required,eq=card` and `required,len=16` mean

One `binding` tag can hold several rules separated by commas, and **all of them must pass**:

| Field | Rule | Meaning |
| --- | --- | --- |
| `Type` | `required` | `type` must be sent and must not be empty |
| `Type` | `eq=card` | its value must be exactly `card` (`eq` = *equal*) |
| `Card` | `required` | `card` must be sent and must not be empty |
| `Card` | `len=16` | its length must be exactly 16 characters |

Test results for `CardPayment` alone (`ShouldBindJSON`; the right column is the field and the rule that failed):

| Body | Status | Failed on |
| --- | --- | --- |
| `{"type":"card","card":"4111111111111111"}` | 200 | passes |
| `{"card":"4111111111111111"}` | 422 | `Type` (`required`) |
| `{"type":"","card":"4111111111111111"}` | 422 | `Type` (`required`) |
| `{"type":"transfer","card":"4111111111111111"}` | 422 | `Type` (`eq`) |
| `{"type":"Card","card":"4111111111111111"}` | 422 | `Type` (`eq`) |
| `{"type":"card","card":"411111111111"}` | 422 | `Card` (`len`) |
| `{"type":"card"}` | 422 | `Card` (`required`) |
| `{"type":"card","card":"abcdefghijklmnop"}` | 200 | passes |
| `{"type":"transfer","bank":"BCA"}` | 422 | `Type` (`eq`), `Card` (`required`) |

From this table:

- **`eq` is case-sensitive.** `"Card"` is rejected.
- **Rules are checked left to right and stop at the first failure.** A `type` that is missing or empty fails `required`. A `type` that is sent with another value fails `eq`.
- **`len=16` only counts the length**; it does not check that the contents are digits. `"abcdefghijklmnop"` (16 letters) passes.

If the card number must be digits, add `numeric`: `binding:"required,len=16,numeric"`.

| Body | Status | Failed on |
| --- | --- | --- |
| `{"card":"4111111111111111"}` | 200 | passes |
| `{"card":"abcdefghijklmnop"}` | 422 | `Card` (`numeric`) |
| `{"card":"411111111111"}` | 422 | `Card` (`len`) |

**Why does this example use `eq`?** `eq=card` and `eq=transfer` act as a **type marker**. A transfer body always fails `CardPayment` because `Type` fails `eq` (the last row of the first table), so `pay` moves on to try `TransferPayment`. Without `eq`, a body that happens to have matching fields could be accepted by the wrong struct.

## `Bind` vs `ShouldBind`

**What it is for:** choosing the method that does not lock the response status, so you can reply 422 for validation failures and 400 for a broken body.

Every `ShouldBind...` has a twin without "Should": `Bind`, `BindJSON`, `BindQuery`, `BindUri`, `BindHeader`, and so on. The differences:

| | `ShouldBindJSON` | `BindJSON` |
| --- | --- | --- |
| Returns the error | yes | yes |
| Replies by itself on failure | no | yes: `c.AbortWithError(400, err)` |
| Status when the body is too large (`http.MaxBytesReader`) | you decide | 413 |
| Later handlers (the next middleware) | still run | stopped (`Abort`) |

The problem is that `BindJSON` has already written status 400 before you get a chance to choose another status:

```go
func registerWithBind(c *gin.Context) {
	var req RegisterRequest
	if err := c.BindJSON(&req); err != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"message": "validation failed"})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"name": req.Name})
}
```

With the body `{"name":"Jo"}`, the client receives status **400** (not 422) with the body `{"message":"validation failed"}`, and in debug mode Gin prints:

```text
[GIN-debug] [WARNING] Headers were already written. Wanted to override status code 400 with 422
```

If the handler simply `return`s after `BindJSON` fails, the client receives status 400 with an **empty body**. The error is only stored in `c.Errors` for middleware to read.

| Handler | Body | Status | Response body |
| --- | --- | --- | --- |
| `BindJSON` then `c.JSON(422, ...)` | `{"name":"Jo"}` | 400 | `{"message":"validation failed"}` |
| `BindJSON` then `return` | `{"name":"Jo"}` | 400 | (empty) |
| `BindJSON` with a 64-byte `http.MaxBytesReader` | 211-byte body | 413 | (empty) |

**In short:** use `ShouldBind...` in every handler. `Bind...` only fits when an empty 400 response is good enough, or when a middleware reads `c.Errors` to build the response.

## Summary

| Source | Method | Name tag | Notes |
| --- | --- | --- | --- |
| JSON body | `ShouldBindJSON` | `json` | ignores `Content-Type` |
| query string | `ShouldBindQuery` | `form` | `default=...`, slices from repeated parameters, `time_format` |
| path | `ShouldBindUri` | `uri` | same name as `:param` in the route |
| header | `ShouldBindHeader` | `header` | names are case-insensitive |
| form / upload | `ShouldBind` | `form` | file: `*multipart.FileHeader` |
| automatic | `ShouldBind` | `json` + `form` | `GET` → query; unknown `Content-Type` → form |
| body twice | `ShouldBindBodyWithJSON` | `json` | the body is stored in the context |

Next: the rules you can write in the `binding` tag are listed in the [Built-in Rules chapter](#gin-validation--tag-bawaan).
