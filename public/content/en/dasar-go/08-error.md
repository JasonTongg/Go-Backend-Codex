Go has no `try`/`catch`. An error is a **normal value** that a function returns, and you check it with `if err != nil`. This page covers how to create errors, how to add context without losing the original error, and how to recognize the kind of error somewhere else. The [Gin Error Handling](#gin--error-handling) chapter is built on all of this.

## Errors are values

**What it is for:** every function that can fail (saving to a database, reading a file, parsing input) tells its caller through an `error` value, and the caller decides what to do.

```go
func kurangiStok(stok, jumlah int) (int, error) {
	if jumlah <= 0 {
		return stok, errors.New("jumlah harus lebih dari 0")
	}
	if jumlah > stok {
		return stok, fmt.Errorf("stok kurang: sisa %d, diminta %d", stok, jumlah)
	}
	return stok - jumlah, nil
}

func main() {
	sisa, err := kurangiStok(10, 3)
	fmt.Println(sisa, err)

	sisa, err = kurangiStok(10, 30)
	if err != nil {
		fmt.Println("gagal:", err)
	}
	fmt.Println(sisa)

	_, err = kurangiStok(10, 0)
	fmt.Printf("%v | %T\n", err, err)
}
```

Output:

```
7 <nil>
gagal: stok kurang: sisa 10, diminta 30
10
jumlah harus lebih dari 0 | *errors.errorString
```

- `errors.New("...")` creates an error with a fixed message.
- `fmt.Errorf("...", value)` creates an error with a formatted message, like `Sprintf`.
- Success = return `nil` as the error.
- `error` is an interface (`Error() string`), so `%T` shows the real type. See [Interfaces](#dasar-go--interface).

The convention for error messages: start with a lowercase letter and no period at the end, because these messages are often joined with other messages (`gagal: stok kurang: ...`).

## Sentinel errors: errors with a name

**What it is for:** the caller needs to know the **kind** of failure, not just the message. Product doesn't exist → 404, out of stock → 409, anything else → 500.

```go
var ErrNotFound = errors.New("produk tidak ditemukan")
var ErrOutOfStock = errors.New("stok habis")

func beli(id int) error {
	switch id {
	case 1:
		return nil
	case 2:
		return ErrOutOfStock
	default:
		return ErrNotFound
	}
}

func main() {
	for _, id := range []int{1, 2, 3} {
		err := beli(id)
		switch {
		case err == nil:
			fmt.Println(id, "berhasil")
		case err == ErrNotFound:
			fmt.Println(id, "→ 404:", err)
		case err == ErrOutOfStock:
			fmt.Println(id, "→ 409:", err)
		}
	}
}
```

Output:

```
1 berhasil
2 → 409: stok habis
3 → 404: produk tidak ditemukan
```

- A sentinel error is a package-level error variable whose name starts with `Err`.
- Comparing it with `==` is enough **as long as the error isn't wrapped**. Once it's wrapped (next section), `==` fails, and you need `errors.Is`.

Don't compare error messages. Two errors with the same message are still two different errors:

```go
a := errors.New("not found")
b := errors.New("not found")
fmt.Println(a == b, a.Error() == b.Error())
```

Output:

```
false true
```

Comparing `err.Error() == "not found"` is fragile: change the message even slightly and the check silently breaks.

Libraries have sentinel errors too, for example `gorm.ErrRecordNotFound` in GORM and `redis.Nil` in go-redis.

## Wrapping errors: `fmt.Errorf` with `%w`

**What it is for:** in a layered project (handler → service → repository), each layer adds context about "where and what it was doing", but the original error can still be recognized further up.

```go
var ErrNotFound = errors.New("not found")

func repoFind(id int) error {
	return ErrNotFound
}

func serviceGet(id int) error {
	if err := repoFind(id); err != nil {
		return fmt.Errorf("service get product %d: %w", id, err)
	}
	return nil
}

func handler(id int) error {
	if err := serviceGet(id); err != nil {
		return fmt.Errorf("handler: %w", err)
	}
	return nil
}

func main() {
	err := handler(7)
	fmt.Println(err)
	fmt.Println(err == ErrNotFound)
	fmt.Println(errors.Is(err, ErrNotFound))

	fmt.Println(errors.Unwrap(err))
	fmt.Println(errors.Unwrap(errors.Unwrap(err)))
}
```

Output:

```
handler: service get product 7: not found
false
true
service get product 7: not found
not found
```

- `%w` (wrap) puts the original error **inside** the new error. The messages are joined, and the original error stays stored inside.
- `err == ErrNotFound` is now `false`, because `err` is the wrapper, not `ErrNotFound`.
- `errors.Is(err, ErrNotFound)` opens the wrappers one by one and answers `true`.
- `errors.Unwrap` opens one layer. You rarely call it yourself; `errors.Is` and `errors.As` already do it.

```anim
{
  "title": "ErrNotFound travels up from the repository and is wrapped at every layer",
  "layout": "flow",
  "nodes": [
    {"id": "repo", "label": "`repoFind`", "sub": "`return ErrNotFound`"},
    {"id": "svc", "label": "`serviceGet`", "sub": "`%w` + context"},
    {"id": "h", "label": "`handler`", "sub": "`%w` + context"},
    {"id": "main", "label": "`main`", "sub": "print and check"}
  ],
  "edges": [
    {"from": "repo", "to": "svc", "label": "err"},
    {"from": "svc", "to": "h", "label": "err"},
    {"from": "h", "to": "main", "label": "err"}
  ],
  "steps": [
    {"nodes": ["repo"], "text": "The repository finds no data and returns `ErrNotFound` (message: not found)."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "not found"}, "text": "The service wraps it: `fmt.Errorf(\"service get product %d: %w\", id, err)`."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "2 layers"}, "text": "The handler wraps it again with `handler: %w`."},
    {"nodes": ["main"], "edges": ["h>main"], "token": {"edge": "h>main", "label": "3 layers"}, "text": "The message becomes handler: service get product 7: not found. `ErrNotFound` is still there in the innermost layer."}
  ]
}
```

### `errors.Is` opens the wrappers one by one

```anim
{
  "title": "errors.Is(err, ErrNotFound) checks every layer until it finds a match",
  "layout": "flow",
  "nodes": [
    {"id": "l1", "label": "handler: …", "sub": "outer layer"},
    {"id": "l2", "label": "service get product 7: …", "sub": "middle layer"},
    {"id": "l3", "label": "`ErrNotFound`", "sub": "original error"}
  ],
  "edges": [
    {"from": "l1", "to": "l2", "label": "Unwrap"},
    {"from": "l2", "to": "l3", "label": "Unwrap"}
  ],
  "steps": [
    {"nodes": ["l1"], "text": "Is the outer layer equal to `ErrNotFound`? No. Open one layer."},
    {"nodes": ["l2"], "edges": ["l1>l2"], "token": {"edge": "l1>l2", "label": "check"}, "text": "Is the middle layer equal to `ErrNotFound`? No. Open another."},
    {"nodes": ["l3"], "edges": ["l2>l3"], "token": {"edge": "l2>l3", "label": "check"}, "text": "The innermost layer is `ErrNotFound`. `errors.Is` answers `true`."},
    {"nodes": ["l1", "l2", "l3"], "text": "If it was wrapped with `%v`, the chain breaks at the middle layer, and the answer is `false`."}
  ]
}
```

### `%w` or `%v`?

```go
func serviceGetV(id int) error {
	if err := repoFind(id); err != nil {
		return fmt.Errorf("service get product %d: %v", id, err)
	}
	return nil
}

errV := serviceGetV(7)
fmt.Println(errV)
fmt.Println(errors.Is(errV, ErrNotFound))
```

Output:

```
service get product 7: not found
false
```

The message is exactly the same, but `%v` only copies the **text**. The original error is lost, so `errors.Is` can't find it. Use `%w` if the caller might need to recognize the original error (almost always, inside your own project).

## Your own error types and `errors.As`

**What it is for:** errors that carry **extra data**, not just a message. For example, a validation error that stores the name of the invalid field, so the handler can respond with `{"field": "price", "message": "..."}`.

```go
type ValidationError struct {
	Field   string
	Message string
}

func (e *ValidationError) Error() string {
	return e.Field + ": " + e.Message
}

func validasi(nama string, harga int) error {
	if nama == "" {
		return &ValidationError{Field: "name", Message: "wajib diisi"}
	}
	if harga <= 0 {
		return &ValidationError{Field: "price", Message: "harus lebih dari 0"}
	}
	return nil
}

func simpan(nama string, harga int) error {
	if err := validasi(nama, harga); err != nil {
		return fmt.Errorf("simpan produk: %w", err)
	}
	return nil
}

func main() {
	err := simpan("Kopi", 0)
	fmt.Println(err)

	var ve *ValidationError
	if errors.As(err, &ve) {
		fmt.Println("field:", ve.Field)
		fmt.Println("pesan:", ve.Message)
	}

	err = simpan("Kopi", 25000)
	fmt.Println(err, errors.As(err, &ve))
}
```

Output:

```
simpan produk: price: harus lebih dari 0
field: price
pesan: harus lebih dari 0
<nil> false
```

- Any type that has an `Error() string` method is an error.
- `errors.As(err, &ve)` opens the wrappers one by one, looking for an error of type `*ValidationError`. If it finds one, it fills `ve` and returns `true`.
- Note the `&ve`: `errors.As` needs the variable's address so it can fill it.

| Use | To ask |
| --- | --- |
| `errors.Is(err, ErrNotFound)` | "is this **that particular** error?" (sentinel) |
| `errors.As(err, &ve)` | "is this an error **of that type**? if so, give me its data" |

Go 1.26 adds a shorter form, `errors.AsType`, with no need to prepare a variable first:

```go
err := fmt.Errorf("simpan produk: %w",
	&ValidationError{Field: "price", Message: "harus lebih dari 0"})

if ve, ok := errors.AsType[*ValidationError](err); ok {
	fmt.Println("field:", ve.Field)
}
```

Output:

```
field: price
```

In Gin, a central error middleware uses `errors.Is` and `errors.As` exactly like this to pick the HTTP status: [Gin Error Handling](#gin--error-handling).

## Combining several errors: `errors.Join`

**What it is for:** validation that collects **all** input mistakes at once, instead of stopping at the first one.

```go
var ErrNameRequired = errors.New("name wajib diisi")
var ErrPriceInvalid = errors.New("price harus > 0")

func main() {
	var errs []error
	errs = append(errs, ErrNameRequired)
	errs = append(errs, ErrPriceInvalid)
	err := errors.Join(errs...)
	fmt.Println(err)
	fmt.Println(errors.Is(err, ErrPriceInvalid))
	fmt.Println(errors.Join() == nil)
}
```

Output:

```
name wajib diisi
price harus > 0
true
true
```

`errors.Join` joins the messages with newlines, and `errors.Is` still finds every error inside it. With no errors at all, the result is `nil`.

## Trap: a `nil` pointer that isn't equal to `nil`

**What it is for:** avoiding the "the function succeeded but `err != nil`" bug, which often shows up when you use your own error types.

```go
type MyErr struct{}

func (*MyErr) Error() string { return "my error" }

func cekSalah(ok bool) error {
	var e *MyErr
	if !ok {
		e = &MyErr{}
	}
	return e
}

func cekBenar(ok bool) error {
	if !ok {
		return &MyErr{}
	}
	return nil
}

func main() {
	fmt.Println(cekSalah(true) == nil)
	fmt.Println(cekBenar(true) == nil)
}
```

Output:

```
false
true
```

`cekSalah` returns a `*MyErr` pointer whose value is `nil`. But once it's put into the `error` interface, the value carries a type (`*MyErr`), so that interface is **not** `nil`. The rule is simple: on success, write `return nil` directly; don't return an error pointer variable.

## `panic` and `recover`

**What it is for:** `panic` is for mistakes that make it impossible for the program to continue (a bug, a required config missing at startup). `recover` is for keeping one request that panics from killing the whole server. The `Recovery()` middleware in Gin works this way.

```go
func main() {
	fmt.Println("mulai")
	defer fmt.Println("defer tetap jalan")
	angka := []int{1, 2, 3}
	i := 5
	fmt.Println(angka[i])
	fmt.Println("tidak pernah dicetak")
}
```

Output:

```
mulai
defer tetap jalan
panic: runtime error: index out of range [5] with length 3
```

After that, Go prints a stack trace and the program exits with status 2. A panic stops the function, runs every `defer` already registered, then moves up to the caller, and keeps going until the program dies, **unless** there's a `recover`.

```go
func aman(f func()) (err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("panic ditangkap: %v", r)
		}
	}()
	f()
	return nil
}

func main() {
	err := aman(func() {
		var m map[string]int
		m["x"] = 1
	})
	fmt.Println(err)

	err = aman(func() {
		panic(errors.New("config wajib ada"))
	})
	fmt.Println(err)

	err = aman(func() {})
	fmt.Println(err)
	fmt.Println("program tetap jalan")
}
```

Output:

```
panic ditangkap: assignment to entry in nil map
panic ditangkap: config wajib ada
<nil>
program tetap jalan
```

- `recover()` only works inside a function called by `defer`. If there's no panic, it returns `nil`.
- Here the named result `(err error)` is used: the `defer` function changes `err` after the panic, and that value is what gets returned.

```anim
{
  "title": "A panic in f() is caught by defer + recover in aman()",
  "layout": "flow",
  "nodes": [
    {"id": "f", "label": "`f()`", "sub": "writes to a nil map"},
    {"id": "d", "label": "`defer` in `aman`", "sub": "`recover()`"},
    {"id": "m", "label": "`main`", "sub": "receives err"}
  ],
  "edges": [
    {"from": "f", "to": "d", "label": "panic"},
    {"from": "d", "to": "m", "label": "`return err`"}
  ],
  "steps": [
    {"nodes": ["f"], "text": "`f()` writes to a `nil` map and panics: assignment to entry in nil map."},
    {"nodes": ["d"], "edges": ["f>d"], "token": {"edge": "f>d", "label": "panic"}, "text": "`f()` stops. Go runs the `defer` of `aman()` before going any further up."},
    {"nodes": ["d"], "text": "`recover()` takes the panic value, and the panic stops here. `err` is set to panic ditangkap: …"},
    {"nodes": ["m"], "edges": ["d>m"], "token": {"edge": "d>m", "label": "err"}, "text": "`aman()` returns normally with `err`. `main` prints it and the program keeps running."}
  ]
}
```

For normal failures (bad input, missing data, database down), **always return an `error`**, not `panic`. A panic is a sign of a bug or a state that can't be fixed.

## Practical rules

1. A function that can fail returns `error` as its last result.
2. Check `err` right away: `if err != nil { return ... }`.
3. Add context when passing it on: `fmt.Errorf("simpan produk: %w", err)`.
4. Give a name to errors that need to be recognized: `var ErrNotFound = errors.New(...)`.
5. Recognize them with `errors.Is` (sentinel) and `errors.As` / `errors.AsType` (type). Don't compare messages.
6. Handle an error **only once**: log it **or** return it, not both at every layer.
7. `panic` only for bugs and failures at startup; `recover` only at the edge of the program (middleware).

Next page: splitting code into several folders with [Packages & Modules](#dasar-go--package-module).
