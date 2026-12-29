APIs talk in JSON: the client sends a JSON body, and the server replies with JSON. The built-in package `encoding/json` turns a Go struct into JSON (**marshal**) and JSON into a struct (**unmarshal**). Gin uses this package behind `c.JSON` and `c.ShouldBindJSON`.

## Struct → JSON: `json.Marshal`

**What it is for:** building an API response body, saving data to a Redis cache as text, writing structured logs.

```go
type Product struct {
	ID       int      `json:"id"`
	Name     string   `json:"name"`
	Price    int      `json:"price"`
	Tags     []string `json:"tags"`
	Password string   `json:"-"`
	internal string
}

func main() {
	p := Product{ID: 1, Name: "Kopi", Price: 25000, Tags: []string{"panas"}, Password: "rahasia", internal: "x"}
	b, err := json.Marshal(p)
	fmt.Println(string(b), err)

	b, _ = json.MarshalIndent(p, "", "  ")
	fmt.Println(string(b))

	b, _ = json.Marshal(Product{ID: 2, Name: "Teh"})
	fmt.Println(string(b))
}
```

Output:

```
{"id":1,"name":"Kopi","price":25000,"tags":["panas"]} <nil>
{
  "id": 1,
  "name": "Kopi",
  "price": 25000,
  "tags": [
    "panas"
  ]
}
{"id":2,"name":"Teh","price":0,"tags":null}
```

- `json.Marshal` returns a `[]byte` and an `error`. `string(b)` turns it into text.
- The tag `json:"name"` sets the key name (see [Structs & Methods](#dasar-go--struct-method)).
- `json:"-"` is **never** written to JSON. Use it for passwords, tokens, and other secret data.
- Lowercase fields (`internal`) are ignored, because `encoding/json` can only see exported fields (see [Packages & Modules](#dasar-go--package-module)).
- `MarshalIndent` makes neat JSON for humans to read.
- Fields that aren't filled in are still written with their zero value: `"price":0`, and a `nil` slice becomes `null`.

### `omitempty`: drop empty fields

```go
type Product struct {
	Name     string   `json:"name"`
	Note     string   `json:"note,omitempty"`
	Stock    int      `json:"stock,omitempty"`
	Discount *int     `json:"discount,omitempty"`
	Tags     []string `json:"tags,omitempty"`
}

func main() {
	b, _ := json.Marshal(Product{Name: "Kopi"})
	fmt.Println(string(b))

	b, _ = json.Marshal(Product{Name: "Teh", Stock: 0, Note: "habis"})
	fmt.Println(string(b))

	nol := 0
	b, _ = json.Marshal(Product{Name: "Susu", Discount: &nol})
	fmt.Println(string(b))
}
```

Output:

```
{"name":"Kopi"}
{"name":"Teh","note":"habis"}
{"name":"Susu","discount":0}
```

- `omitempty` drops fields that hold a zero value: `""`, `0`, `false`, `nil`, an empty slice or map.
- **Trap:** the tea's stock really is `0`, but it disappears from the JSON too. The client can't tell "stock is 0" apart from "stock wasn't sent".
- The fix is a pointer: a `*int` that is `nil` is dropped, while a pointer to `0` is still written (`"discount":0`).

So don't put `omitempty` on numbers or bools whose zero value means something. Pointers for optional fields are also used in PATCH requests: [Gin Validation: Optional & PATCH](#gin-validation--opsional-patch).

### Empty slice: `null` or `[]`

```go
type Response struct {
	Data  []Product `json:"data"`
	Total int       `json:"total"`
}

var kosong []Product
b, _ := json.Marshal(Response{Data: kosong})
fmt.Println(string(b))

b, _ = json.Marshal(Response{Data: []Product{}})
fmt.Println(string(b))
```

Output:

```
{"data":null,"total":0}
{"data":[],"total":0}
```

A `nil` slice becomes `null`, and an empty slice that has been created becomes `[]`. Many clients (for example JavaScript calling `data.map(...)`) break when they get `null`. For lists in API responses, start from `[]Product{}` or `make([]Product, 0)`.

## JSON → struct: `json.Unmarshal`

**What it is for:** reading a request body from the client, reading data from a cache, reading a config file or another API's reply.

```go
type Product struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price"`
}

func main() {
	body := []byte(`{"id": 1, "name": "Kopi", "price": 25000}`)
	var p Product
	err := json.Unmarshal(body, &p)
	fmt.Printf("%+v %v\n", p, err)

	var q Product
	json.Unmarshal([]byte(`{"name": "Teh"}`), &q)
	fmt.Printf("%+v\n", q)

	var r Product
	json.Unmarshal([]byte(`{"NAME": "Susu"}`), &r)
	fmt.Printf("%+v\n", r)
}
```

Output:

```
{ID:1 Name:Kopi Price:25000} <nil>
{ID:0 Name:Teh Price:0}
{ID:0 Name:Susu Price:0}
```

- `json.Unmarshal(data, &p)` needs an **address** (`&p`), so it can fill in the variable.
- A key that's missing from the JSON leaves its field at the zero value. There's no error. To make a field required, use validation (see [Gin Validation](#gin-validation--pengantar)).
- Key names are matched **without caring about uppercase or lowercase**: `"NAME"` still goes into `Name`.

```anim
{
  "title": "Marshal and Unmarshal: the json tag links Go fields and JSON keys",
  "layout": "flow",
  "nodes": [
    {"id": "s1", "label": "struct `Product`", "sub": "`Name: \"Kopi\"`"},
    {"id": "js", "label": "JSON", "sub": "`{\"name\":\"Kopi\"}`"},
    {"id": "s2", "label": "struct `Product`", "sub": "filled via `&p`"}
  ],
  "edges": [
    {"from": "s1", "to": "js", "label": "`json.Marshal`"},
    {"from": "js", "to": "s2", "label": "`json.Unmarshal`"}
  ],
  "steps": [
    {"nodes": ["s1"], "text": "A Go struct with a field `Name` and the tag `json:\"name\"`."},
    {"nodes": ["js"], "edges": ["s1>js"], "token": {"edge": "s1>js", "label": "[]byte"}, "text": "`json.Marshal` reads the tag, so the key is `name`, not `Name`. The result is a `[]byte` holding JSON."},
    {"nodes": ["js"], "text": "This JSON text is what gets sent to the client as the response body, or saved in Redis."},
    {"nodes": ["s2"], "edges": ["js>s2"], "token": {"edge": "js>s2", "label": "&p"}, "text": "`json.Unmarshal(b, &p)` matches the key `name` to the field `Name` and fills the struct through its address."}
  ]
}
```

### Unknown fields are ignored, unless you ask for strict mode

**What it is for:** rejecting a request body that has fields you don't know, for example a sneaky client sending `"is_admin": true`, or a typo in a field name that makes the data silently not get saved.

By default, keys that aren't in the struct are ignored without an error:

```go
body := []byte(`{"name": "Kopi", "price": 25000, "is_admin": true}`)
var p Product
err := json.Unmarshal(body, &p)
fmt.Printf("%+v %v\n", p, err)
```

Output:

```
{Name:Kopi Price:25000} <nil>
```

To reject them, use `json.Decoder` with `DisallowUnknownFields`:

```go
body := `{"name": "Kopi", "price": 25000, "is_admin": true}`
dec := json.NewDecoder(strings.NewReader(body))
dec.DisallowUnknownFields()

var p Product
err := dec.Decode(&p)
fmt.Println(err)
```

Output:

```
json: unknown field "is_admin"
```

`json.NewDecoder` reads straight from an `io.Reader` (see [Interfaces](#dasar-go--interface)), such as an HTTP request body, without needing `io.ReadAll` first.

### Errors when unmarshaling

```go
var p Product
err := json.Unmarshal([]byte(`{"name": "Kopi", "price": "25000"}`), &p)
fmt.Println(err)

err = json.Unmarshal([]byte(`{"name": "Kopi",}`), &p)
fmt.Println(err)

err = json.Unmarshal([]byte(`{"name": "Kopi"}`), p)
fmt.Println(err)
```

Output:

```
json: cannot unmarshal string into Go struct field Product.price of type int
invalid character '}' looking for beginning of object key string
json: Unmarshal(non-pointer main.Product)
```

| Error | Cause |
| --- | --- |
| `cannot unmarshal string into ... of type int` | wrong type: `"25000"` (text) for an `int` field |
| `invalid character ...` | broken JSON, for example a trailing comma |
| `Unmarshal(non-pointer ...)` | forgot the `&` |

In an API, the first two errors mean the client's request is wrong, so the answer is `400 Bad Request`. See [Gin Validation: Error Handling](#gin-validation--error-handling).

## Free-form JSON: `map[string]any`

**What it is for:** reading JSON whose structure is unknown or keeps changing, for example a webhook from another service or a free-form `metadata` field.

```go
body := []byte(`{"name": "Kopi", "price": 25000, "tags": ["panas", "manis"], "meta": {"rating": 4.5}}`)
var data map[string]any
err := json.Unmarshal(body, &data)
fmt.Println(data, err)

fmt.Printf("%T %T %T %T\n", data["name"], data["price"], data["tags"], data["meta"])

price, ok := data["price"].(float64)
fmt.Println(int(price), ok)

_, ok = data["price"].(int)
fmt.Println(ok)

meta := data["meta"].(map[string]any)
fmt.Println(meta["rating"])
```

Output:

```
map[meta:map[rating:4.5] name:Kopi price:25000 tags:[panas manis]] <nil>
string float64 []interface {} map[string]interface {}
25000 true
false
4.5
```

| JSON | Go type inside `any` |
| --- | --- |
| text | `string` |
| number (including `25000`) | `float64` |
| `true` / `false` | `bool` |
| array | `[]any` |
| object | `map[string]any` |
| `null` | `nil` |

- **Trap:** every number becomes a `float64`, including whole numbers. `data["price"].(int)` fails (`ok = false`).
- Every value has to be taken out with a type assertion. The code quickly gets long and can easily panic.

If you already know the shape of the JSON, **always use a struct**. `map[string]any` is only for JSON that is truly free-form.

## Lists and nested structs

```go
type Product struct {
	Name  string `json:"name"`
	Price int    `json:"price"`
}

type Response struct {
	Data  []Product `json:"data"`
	Total int       `json:"total"`
}

func main() {
	body := []byte(`[{"name":"Kopi","price":25000},{"name":"Teh","price":15000}]`)
	var list []Product
	json.Unmarshal(body, &list)
	fmt.Println(len(list), list[1].Name)

	b, _ := json.Marshal(Response{Data: list, Total: len(list)})
	fmt.Println(string(b))
}
```

Output:

```
2 Teh
{"data":[{"name":"Kopi","price":25000},{"name":"Teh","price":15000}],"total":2}
```

A JSON array is unmarshaled into a slice, and an object inside an object into a struct inside a struct. This `{"data": [...], "total": n}` shape is often used as a list response in APIs.

## Summary

| Want to | Write |
| --- | --- |
| struct → JSON | `b, err := json.Marshal(v)` |
| neat JSON | `json.MarshalIndent(v, "", "  ")` |
| JSON → struct | `err := json.Unmarshal(b, &v)` |
| read from a reader (body) | `json.NewDecoder(r).Decode(&v)` |
| reject unknown fields | `dec.DisallowUnknownFields()` |
| key name | `` `json:"name"` `` |
| drop if empty | `` `json:"note,omitempty"` `` (careful with the number 0) |
| never write it | `` `json:"-"` `` |
| optional that can be 0 | pointer: `*int` |
| empty list becomes `[]` | `make([]T, 0)` |

Next page: checking that your code is correct automatically with [Testing Basics](#dasar-go--testing).
