This chapter covers fields that **may be left out**: when rules are skipped (`omitempty`, `omitnil`, `omitzero`), why `0` and `false` are often rejected by `required`, and how to build a PATCH endpoint that only changes the fields the client sent.

Versions used: Gin v1.12.0 with validator v10.30.1 inside it. Every result in this chapter was measured through `c.ShouldBindJSON` / `c.ShouldBindQuery` with Gin's built-in validator (the `binding` tag).

The response shapes are the same as in the other chapters: **422** `{"errors": {...}}` for validation failures (built by `FieldErrors` from the [Error Handling](#gin-validation--error-handling) chapter) and **400** `{"message": "..."}` for broken input. In the result tables, a 422 error is written as the field name and the rule that failed, for example `name` (`min`). The message text follows `FieldErrors` or whatever translation you set up (the [Error Messages & Translation](#gin-validation--terjemahan) chapter).

## Structs used

```go
// stored data
type User struct {
	ID    int     `json:"id"`
	Name  string  `json:"name"`
	Email string  `json:"email"`
	Age   int     `json:"age"`
	Bio   *string `json:"bio"` // a column that may be NULL
}

// body of PATCH /users/:id: every field is a pointer + omitnil
type UpdateUserRequest struct {
	Name  *string `json:"name" binding:"omitnil,min=3,max=50"`
	Email *string `json:"email" binding:"omitnil,email"`
	Age   *int    `json:"age" binding:"omitnil,gte=17,lte=120"`
	Bio   *string `json:"bio" binding:"omitnil,min=3,max=160"`
}

// path /users/:id
type UserURI struct {
	ID int `uri:"id" binding:"required,gt=0"`
}
```

`UpdateUserRequest` is the "partial" version of `RegisterRequest{Name, Email, Age, Password}`: the same rules, but every field may be left out.

## Not sent vs sent empty

**What it is for:** edit-profile, account-settings or product-update endpoints, where "the client did not touch this field" must be told apart from "the client deliberately emptied it".

`ShouldBindJSON` uses `encoding/json`. A field missing from the JSON keeps its **zero value**: `""` for strings, `0` for numbers, `false` for bools, `nil` for pointers and slices. So on a plain `string`, "not sent" and "sent empty" both become `""`.

Pointers fix this, because a pointer has one extra state: `nil`.

```go
type NameTest struct {
	Name  string  `json:"name"`
	NameP *string `json:"name_p"`
}
```

**Data:**

| Body |
| --- |
| `{}` |
| `{"name":null,"name_p":null}` |
| `{"name":"","name_p":""}` |
| `{"name":"Budi","name_p":"Budi"}` |

**Result** after `ShouldBindJSON`:

| Body | `Name string` | `NameP *string` |
| --- | --- | --- |
| `{}` | `""` | `nil` |
| `null` | `""` | `nil` |
| `""` | `""` | pointer to `""` |
| `"Budi"` | `"Budi"` | pointer to `"Budi"` |

- A plain `string` only has two states you can tell apart: empty and filled.
- A `*string` has three: `nil` (not sent), pointer to `""` (sent empty), pointer to a value.
- `null` and "not sent" **are both `nil`**. If the two must be told apart, see the **null = delete** section at the end of the chapter.

## omitempty, omitnil, omitzero

**What it is for:** optional fields such as nickname, a second phone number, website, or search filters. If not filled in, skip it. If filled in, the value must still be right.

These three tags go **first**, before the other rules. They differ in what counts as "not filled in":

| Tag | The following rules are skipped when |
| --- | --- |
| `omitempty` | the value is the zero value. For pointers and slices: only when `nil` |
| `omitnil` | the value is `nil`. `""` and `0` are still checked |
| `omitzero` | the value is the zero value, including a pointer to `""`/`0` and an empty slice `[]` |
| (none of them) | never skipped, even when `nil` |

### Test results

Each row uses a rule that always fails when checked (`min=3` for text, `gt=5` for numbers, `min=1` for slices). So "passes" means the rule was **skipped**.

**Data:** a JSON body with one field `v`, of the type in the first column.

| Field type | Body |
| --- | --- |
| `string` | `{}` or `{"v":""}` |
| `*string` | `{}` or `{"v":null}` |
| `*string` | `{"v":""}` |
| `int` | `{}` or `{"v":0}` |
| `*int` | `{}` |
| `*int` | `{"v":0}` |
| `[]string` | `{}` |
| `[]string` | `{"v":[]}` |

**Result:**

| Value in Go | `required` | `omitempty` | `omitnil` | `omitzero` | no tag |
| --- | --- | --- | --- | --- | --- |
| `string` `""` | fails `required` | passes | fails `min` | passes | fails `min` |
| `*string` `nil` | fails `required` | passes | passes | passes | fails `min` |
| `*string` to `""` | fails `min` | **fails `min`** | fails `min` | passes | fails `min` |
| `int` `0` | fails `required` | passes | fails `gt` | passes | fails `gt` |
| `*int` `nil` | fails `required` | passes | passes | passes | fails `gt` |
| `*int` to `0` | fails `gt` | **fails `gt`** | fails `gt` | passes | fails `gt` |
| `[]string` `nil` | fails `required` | passes | passes | passes | fails `min` |
| `[]string{}` | fails `min` | **fails `min`** | fails `min` | passes | fails `min` |

Common sources of confusion, from the table:

- **`omitempty` on pointers and slices only looks at `nil`.** A pointer to `""` and a slice `[]` are still checked. For pointers, `omitempty` and `omitnil` give the same result.
- **`omitnil` on a plain `string` or `int` is useless.** The value is never `nil`, so the rules are always checked, the same as with no tag.
- **`required` on a pointer only looks at `nil`.** A pointer to `""` passes `required` and is then caught by the following rule (here `min`).
- **A `nil` pointer without an omit tag is still checked** and fails on `min`. An optional pointer field always needs `omitnil` (or `omitempty`).

### Which one to use

| Situation | Tag |
| --- | --- |
| Required field | `required` |
| Plain field that may be empty, but must be right when filled in (nickname, second phone) | `omitempty` |
| Pointer field: may be left out, but checked when sent, including `""` (PATCH) | `omitnil` |
| Empty in any form (`nil`, `""`, `[]`, pointer to `""`) counts as not filled in | `omitzero` |

## `required` with 0 and false

**What it is for:** values that are valid even though they are zero or `false`: stock `0`, discount `0`, a free price `0`, `is_active: false`, `notify_email: false`.

`required` checks "not the zero value". For an `int`, `0` is the zero value. For a `bool`, `false` is the zero value. So `required` **rejects** values that are actually valid.

```go
type StockRequest struct {
	Stock  *int  `json:"stock" binding:"required,gte=0"` // must be sent, 0 allowed
	Active *bool `json:"active" binding:"required"`      // must be sent, false allowed
}
```

**Data:**

| Body |
| --- |
| `{}` |
| `{"stock":0,"active":false}` |
| `{"stock":-1,"active":true}` |
| `{"stock":0}` |

**Result** with `StockRequest`:

| Body | Result |
| --- | --- |
| `{}` | 422: `stock` (`required`), `active` (`required`) |
| `{"stock":0,"active":false}` | passes |
| `{"stock":-1,"active":true}` | 422: `stock` (`gte`) |
| `{"stock":0}` | 422: `active` (`required`) |

Compared with plain types. The body has one field `v` of the type in the column:

| Body | `int` `required,gte=0` | `int` `gte=0` | `*int` `required,gte=0` |
| --- | --- | --- | --- |
| `{}` | fails `required` | passes | fails `required` |
| `{"v":0}` | **fails `required`** | passes | passes |
| `{"v":-1}` | fails `gte` | fails `gte` | fails `gte` |
| `{"v":5}` | passes | passes | passes |

For bools:

| Body | `bool` `required` | `*bool` `required` |
| --- | --- | --- |
| `{}` | fails `required` | fails `required` |
| `{"v":false}` | **fails `required`** | passes |
| `{"v":true}` | passes | passes |

The options:

| Need | Write |
| --- | --- |
| `0` allowed, and not sending it is also fine (treated as `0`) | `int` with `gte=0`, no `required` |
| `0` allowed, but the field **must** be sent | `*int` with `required,gte=0` |
| `false` allowed, but the field **must** be sent | `*bool` with `required` |
| a `bool` that is not sent means `false` | `bool` with no tag |

For values that may never be `0`, `required` is often unnecessary. `Item{ProductID, Qty}` in this collection writes `Qty int binding:"gte=1,lte=100"` without `required`: `{"product_id":"P-1"}` and `{"product_id":"P-1","qty":0}` both fail on `gte`, so the message says "at least 1", not "required".

**Trap: pointer to an empty string.** A `*string` with only `required` lets `{"v":""}` through. If `""` is not allowed, add a content rule:

| Body | `*string` `required` | `*string` `required,min=1` |
| --- | --- | --- |
| `{}` | fails `required` | fails `required` |
| `{"v":""}` | **passes** | fails `min` |
| `{"v":"a"}` | passes | passes |

## PATCH handler

**What it is for:** `PATCH /users/:id`, `PATCH /products/:id`, `PATCH /settings`: the client only sends the fields that changed, the rest must stay as they were.

### Why not a plain struct

If the PATCH body is read into a struct with plain fields and every field is copied, the fields that were not sent get overwritten with zero values:

```go
type PlainUpdate struct {
	Name  string `json:"name"`
	Email string `json:"email"`
	Age   int    `json:"age"`
}
```

**Data:** the stored user.

| id | name | email | age |
| --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | 25 |

Body `{"age":30}`, then `u.Name, u.Email, u.Age = req.Name, req.Email, req.Age`.

**Result:**

| id | name | email | age |
| --- | --- | --- | --- |
| 1 | `""` | `""` | 30 |

The name and email are gone, although the client only wanted to change the age.

### The right version: pointers + `omitnil` + `Apply`

Use `UpdateUserRequest` (every field a pointer with `omitnil`), then copy **only** the fields that are not `nil`:

```go
// Apply only changes the fields that were sent (pointer not nil).
func (r UpdateUserRequest) Apply(u *User) {
	if r.Name != nil {
		u.Name = *r.Name
	}
	if r.Email != nil {
		u.Email = *r.Email
	}
	if r.Age != nil {
		u.Age = *r.Age
	}
	if r.Bio != nil {
		u.Bio = r.Bio
	}
}
```

The full handler, with in-memory storage so the example runs as is:

```go
import (
	"encoding/json"
	"log"
	"net/http"
	"sync"

	"github.com/gin-gonic/gin"
)

var (
	mu    sync.Mutex
	users = map[int]*User{
		1: {ID: 1, Name: "Budi", Email: "budi@mail.com", Age: 25},
	}
)

func updateUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": "invalid id"})
		return
	}

	var req UpdateUserRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		if errs := FieldErrors(err); errs != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": "invalid JSON body"})
		return
	}

	mu.Lock()
	defer mu.Unlock()
	u, ok := users[uri.ID]
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}
	req.Apply(u)
	c.JSON(http.StatusOK, u)
}

func newRouter() *gin.Engine {
	router := gin.New()
	router.PATCH("/users/:id", updateUser)
	router.PATCH("/v2/users/:id", updateUserNull) // null = delete section
	router.GET("/products", listProducts)         // query string section
	return router
}

func main() {
	log.Fatal(newRouter().Run(":8080"))
}
```

`encoding/json` is used by `updateUserNull` in the next section. In a real app, `users` becomes a database query, and `Apply` becomes an `UPDATE` that only touches the columns that were sent.

```anim
{
  "title": "The updateUser flow for PATCH /users/1 with the body {\"age\":30}",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`PATCH /users/1`"},
    {"id": "uri", "label": "`ShouldBindUri`", "sub": "`id`"},
    {"id": "body", "label": "`ShouldBindJSON`", "sub": "`omitnil`"},
    {"id": "find", "label": "find the user", "sub": "`users[uri.ID]`"},
    {"id": "apply", "label": "`Apply`", "sub": "only non-`nil` fields"},
    {"id": "c", "label": "client"}
  ],
  "edges": [
    {"from": "req", "to": "uri"},
    {"from": "uri", "to": "body"},
    {"from": "body", "to": "find"},
    {"from": "find", "to": "apply"},
    {"from": "apply", "to": "c"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>uri"], "token": {"edge": "req>uri", "label": "PATCH"}, "text": "`PATCH /users/1` arrives with the body `{\"age\":30}`."},
    {"nodes": ["uri"], "text": "`ShouldBindUri` reads `id` from the path; if it is not valid (for example `/users/abc`), the reply is `400` `invalid id`."},
    {"nodes": ["body"], "edges": ["uri>body"], "text": "`ShouldBindJSON` fills `UpdateUserRequest`: only `Age` is not `nil`, and validation still runs for the fields that were sent."},
    {"nodes": ["body"], "text": "A wrong body is rejected here (`422` or `400`), before touching the storage."},
    {"nodes": ["find"], "edges": ["body>find"], "text": "The user is looked up in `users`; if it does not exist (for example `/users/9`), the reply is `404`."},
    {"nodes": ["apply"], "edges": ["find>apply"], "token": {"edge": "find>apply", "label": "age = 30"}, "text": "`Apply` copies only the fields whose pointer is not `nil`, so only `Age` changes, to 30."},
    {"nodes": ["c"], "edges": ["apply>c"], "token": {"edge": "apply>c", "label": "200"}, "text": "The client gets `200` with the name and email unchanged: `{\"id\":1,\"name\":\"Budi\",\"email\":\"budi@mail.com\",\"age\":30,\"bio\":null}`."}
  ]
}
```

**Data:** the stored user before the first request.

| id | name | email | age | bio |
| --- | --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | 25 | null |

**Result**, requests run in order against `PATCH /users/1` (except the last two rows):

| Body | Status | Response / failed field |
| --- | --- | --- |
| `{"age":30}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":30,"bio":null}` |
| `{"name":"Budi Santoso","email":"budi.s@mail.com"}` | 200 | `{"id":1,"name":"Budi Santoso","email":"budi.s@mail.com","age":30,"bio":null}` |
| `{}` | 200 | nothing changes |
| `{"name":null}` | 200 | nothing changes |
| `{"name":""}` | 422 | `name` (`min`) |
| `{"email":"budi@","age":15}` | 422 | `email` (`email`), `age` (`gte`) |
| `{"bio":"Suka kopi"}` | 200 | `{"id":1,"name":"Budi Santoso","email":"budi.s@mail.com","age":30,"bio":"Suka kopi"}` |
| `{"bio":null}` | 200 | nothing changes, `bio` stays `"Suka kopi"` |
| `{"name":` | 400 | `{"message":"invalid JSON body"}` |
| `{"age":30}` to `/users/9` | 404 | `{"message":"user not found"}` |
| `{"age":30}` to `/users/abc` | 400 | `{"message":"invalid id"}` |

Things to know:

- **Validation still runs for the fields that were sent.** `{"name":""}` is rejected, so the client cannot empty the name through PATCH.
- **The body `{}` passes** and changes nothing. If you want to reject it, check `req == (UpdateUserRequest{})` after binding. Every field is a pointer, so this comparison is `true` only when they are all `nil`.
- **`null` is the same as not sent.** `{"bio":null}` does not delete the bio. If the client needs to delete a value, go on to the next section.
- **Validate before loading data.** A wrong body is rejected before touching storage, so no query is wasted.

## null = delete (advanced)

**What it is for:** columns that may be `NULL` and that the user may delete, for example bio, profile photo, birth date, or a second phone number. Three meanings are needed: not sent = keep, `null` = delete, a value = replace.

Pointers alone are not enough, because `null` and "not sent" are both `nil`. The way out: read the body **twice**, once into the struct (for validation) and once into a `map[string]json.RawMessage` (to know which keys were sent, including those set to `null`).

A request body in Gin can only be read once. `c.ShouldBindBodyWithJSON` stores the body in the context on the first call, so the second call reads that copy (see the [The binding Tag & Data Sources](#gin-validation--binding-sumber) chapter).

```go
func updateUserNull(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": "invalid id"})
		return
	}

	// 1. read into the struct + validate (body is stored in the context)
	var req UpdateUserRequest
	if err := c.ShouldBindBodyWithJSON(&req); err != nil {
		if errs := FieldErrors(err); errs != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": "invalid JSON body"})
		return
	}

	// 2. read the same body into a map: which keys were sent?
	var sent map[string]json.RawMessage
	if err := c.ShouldBindBodyWithJSON(&sent); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": "invalid JSON body"})
		return
	}

	mu.Lock()
	defer mu.Unlock()
	u, ok := users[uri.ID]
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}
	req.Apply(u)
	if raw, ok := sent["bio"]; ok && string(raw) == "null" {
		u.Bio = nil // "bio": null → delete the bio
	}
	c.JSON(http.StatusOK, u)
}
```

Gin's validator skips maps (only structs are validated), so the second call triggers no validation.

**Data:** the stored user before the first request.

| id | name | email | age | bio |
| --- | --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | 25 | null |

**Result**, in order against `PATCH /v2/users/1`:

| Body | Status | Response / failed field |
| --- | --- | --- |
| `{"bio":"Suka kopi"}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":25,"bio":"Suka kopi"}` |
| `{"age":31}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":31,"bio":"Suka kopi"}` |
| `{"bio":null}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":31,"bio":null}` |
| `{"bio":""}` | 422 | `bio` (`min`) |

- `{"age":31}` does not touch the bio (the `bio` key is not in the map).
- `{"bio":null}` deletes the bio. `omitnil` skips `nil`, so `null` passes validation.
- `{"bio":""}` is still rejected. The only way to delete is `null`.

Use this only for fields that may really be deleted. For other fields (`name`, `email`), treating `null` as "not sent", as in the previous handler, is enough.

## Query strings and pointers

**What it is for:** product-list or report filters where `0` is a valid filter value, for example `?min_price=0` (price from 0, including free products), which differs from "not filtered".

Pointers also work with `ShouldBindQuery` (the `form` tag):

```go
type ProductQuery struct {
	MinPrice *int `form:"min_price" binding:"omitnil,gte=0"`
	Page     int  `form:"page,default=1" binding:"gte=1"`
}

func listProducts(c *gin.Context) {
	var q ProductQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		if errs := FieldErrors(err); errs != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": "invalid query"})
		return
	}
	if q.MinPrice == nil {
		c.JSON(http.StatusOK, gin.H{"min_price": "not filtered", "page": q.Page})
		return
	}
	c.JSON(http.StatusOK, gin.H{"min_price": *q.MinPrice, "page": q.Page})
}
```

**Data:** `GET /products` with different queries.

**Result:**

| Query | Status | Response / failed field |
| --- | --- | --- |
| (empty) | 200 | `{"min_price":"not filtered","page":1}` |
| `?min_price=0` | 200 | `{"min_price":0,"page":1}` |
| `?min_price=` | 200 | `{"min_price":0,"page":1}` |
| `?min_price=-5` | 422 | `min_price` (`gte`) |
| `?min_price=abc` | 400 | `{"message":"invalid query"}` |
| `?page=0` | 422 | `page` (`gte`) |
| `?page=` | 200 | `{"min_price":"not filtered","page":1}` |

- **Parameter missing** → `nil` pointer, the filter is not used.
- **`?min_price=` (present but empty)** → pointer to `0`, **not** `nil`. If `?min_price=` should mean "not filtered", don't rely on the pointer. Check `c.Query("min_price") == ""` yourself.
- **`default=1`** in the `form` tag fills `page` when the parameter is missing **or** empty, before validation runs.
- **`abc` is not a number** → a conversion error from Gin (not a validation error), so 400.

**In short:** required fields use `required`, plain optional fields use `omitempty`. If `0`/`false` is valid or "not sent" must be detected, use pointers: `required` for must-be-sent, `omitnil` for may-be-left-out. PATCH = every field a pointer + `omitnil` + an `Apply` that only copies non-`nil` fields. Need `null` = delete? Read the body a second time into a `map[string]json.RawMessage` with `ShouldBindBodyWithJSON`.
