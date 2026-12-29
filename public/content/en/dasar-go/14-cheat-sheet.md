A quick-lookup summary of basic Go syntax. Each section shows several forms of the syntax as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, just hover over a card to peek at its explanation. Cards marked ★ with a colored border are the most commonly used form. Full explanations are in each chapter.

All code on this page was compiled with Go 1.26, and the behaviour named under **Watch out** was tried directly.

```guide
{
  "q": "What code are you looking for?",
  "options": [
    {
      "label": "Variables and loops",
      "hint": ":= · const · iota · for · range",
      "q": "About what?",
      "options": [
        {
          "label": "Creating a variable",
          "hint": ":= · var",
          "cards": [
            "Variables and constants / New variable: := ★",
            "Variables and constants / var and zero values"
          ]
        },
        {
          "label": "Constants and a list of statuses",
          "hint": "const · iota",
          "cards": [
            "Variables and constants / const and iota"
          ]
        },
        {
          "label": "Repeating n times",
          "hint": "for i := range n",
          "cards": [
            "Loops / Classic for and range over a number"
          ]
        },
        {
          "label": "Every item of a slice or map",
          "hint": "for i, v := range",
          "cards": [
            "Loops / range over slices and maps ★"
          ]
        },
        {
          "label": "Loop until it succeeds",
          "hint": "for { break }",
          "cards": [
            "Loops / Endless loop"
          ]
        }
      ]
    },
    {
      "label": "Functions",
      "hint": "(T, error) · ... · closure · defer",
      "q": "What kind of function?",
      "options": [
        {
          "label": "Can fail",
          "hint": "(T, error)",
          "cards": [
            "Functions / Result + error ★"
          ]
        },
        {
          "label": "Any number of arguments",
          "hint": "...int · s...",
          "cards": [
            "Functions / Variadic"
          ]
        },
        {
          "label": "Returns a function",
          "hint": "func() func() int",
          "cards": [
            "Functions / Closure"
          ]
        },
        {
          "label": "Cleanup at the end",
          "hint": "defer",
          "cards": [
            "Functions / defer for cleanup ★"
          ]
        }
      ]
    },
    {
      "label": "Slices and maps",
      "hint": "append · make · v, ok · delete",
      "q": "About what?",
      "options": [
        {
          "label": "Adding items to a slice",
          "hint": "append · make",
          "cards": [
            "Slices and maps / append and make ★"
          ]
        },
        {
          "label": "Cutting or copying",
          "hint": "s[a:b] · slices.Clone",
          "cards": [
            "Slices and maps / Slicing and copying"
          ]
        },
        {
          "label": "Reading from a map",
          "hint": "v, ok := m[k] · delete",
          "cards": [
            "Slices and maps / Map: read with ok ★"
          ]
        },
        {
          "label": "Map in a fixed order",
          "hint": "slices.Sorted(maps.Keys)",
          "cards": [
            "Slices and maps / Sorted map keys"
          ]
        }
      ]
    },
    {
      "label": "Structs and interfaces",
      "hint": "struct · *T receiver · interface",
      "q": "About what?",
      "options": [
        {
          "label": "Creating a struct",
          "hint": "struct · NewXxx",
          "cards": [
            "Structs and methods / Struct + constructor ★"
          ]
        },
        {
          "label": "Method that changes data",
          "hint": "func (p *Product)",
          "cards": [
            "Structs and methods / Pointer receiver ★"
          ]
        },
        {
          "label": "Shared fields",
          "hint": "embedding",
          "cards": [
            "Structs and methods / Embedding"
          ]
        },
        {
          "label": "Creating an interface",
          "hint": "interface · var _ I = (*T)(nil)",
          "cards": [
            "Interfaces / Interface + compile check ★"
          ]
        },
        {
          "label": "Getting a value out of any",
          "hint": "v.(T) · switch v.(type)",
          "cards": [
            "Interfaces / Safe type assertion",
            "Interfaces / Type switch"
          ]
        }
      ]
    },
    {
      "label": "Errors",
      "hint": "errors.Is · %w · errors.As · recover",
      "q": "What do you want?",
      "options": [
        {
          "label": "Recognizing the kind of error",
          "hint": "var ErrX · errors.Is",
          "cards": [
            "Errors / Sentinel + errors.Is ★"
          ]
        },
        {
          "label": "Adding context to the message",
          "hint": "fmt.Errorf %w",
          "cards": [
            "Errors / Wrap with %w ★"
          ]
        },
        {
          "label": "Error with data",
          "hint": "Error() string · errors.As",
          "cards": [
            "Errors / Error type + errors.As"
          ]
        },
        {
          "label": "Catching a panic",
          "hint": "defer · recover",
          "cards": [
            "Errors / recover at the edge of the program"
          ]
        }
      ]
    },
    {
      "label": "Goroutines and channels",
      "hint": "wg.Go · chan · select · Mutex",
      "q": "What do you want?",
      "options": [
        {
          "label": "Run at the same time, wait for all",
          "hint": "sync.WaitGroup · wg.Go",
          "cards": [
            "Goroutines and channels / WaitGroup.Go ★"
          ]
        },
        {
          "label": "Send data between goroutines",
          "hint": "chan · close · range",
          "cards": [
            "Goroutines and channels / Channel: send, close, range"
          ]
        },
        {
          "label": "A time limit for waiting",
          "hint": "select · time.After",
          "cards": [
            "Goroutines and channels / select with timeout"
          ]
        },
        {
          "label": "Safe shared data",
          "hint": "sync.Mutex · Lock · Unlock",
          "cards": [
            "Goroutines and channels / Mutex for shared data ★"
          ]
        }
      ]
    },
    {
      "label": "Context",
      "hint": "WithTimeout · ctx.Done · WithValue",
      "q": "What do you want?",
      "options": [
        {
          "label": "Time limit",
          "hint": "WithTimeout · defer cancel",
          "cards": [
            "Context / WithTimeout + defer cancel ★"
          ]
        },
        {
          "label": "Stop when canceled",
          "hint": "select · ctx.Done · ctx.Err",
          "cards": [
            "Context / Stop on ctx.Done"
          ]
        },
        {
          "label": "Carry request data",
          "hint": "WithValue · ctx.Value",
          "cards": [
            "Context / WithValue"
          ]
        }
      ]
    },
    {
      "label": "JSON",
      "hint": "Marshal · Decoder · map[string]any",
      "q": "Which direction?",
      "options": [
        {
          "label": "Struct to JSON",
          "hint": "json.Marshal · omitempty",
          "cards": [
            "JSON / Marshal a struct ★"
          ]
        },
        {
          "label": "JSON to struct",
          "hint": "NewDecoder · DisallowUnknownFields",
          "cards": [
            "JSON / Strict body decode ★"
          ]
        },
        {
          "label": "Free-form JSON",
          "hint": "map[string]any · float64",
          "cards": [
            "JSON / Free-form JSON: map[string]any"
          ]
        }
      ]
    },
    {
      "label": "Testing",
      "hint": "t.Run · t.Errorf · t.Fatalf",
      "q": "What do you want?",
      "options": [
        {
          "label": "Many cases at once",
          "hint": "table-driven · t.Run",
          "cards": [
            "Testing / Table-driven test ★"
          ]
        },
        {
          "label": "Testing a function that returns an error",
          "hint": "t.Fatalf · errors.Is",
          "cards": [
            "Testing / Fatalf for errors"
          ]
        }
      ]
    }
  ]
}
```

## What is used on this page

**What it is for:** knowing which names every card assumes already exist, so the code stays short.

Unless stated otherwise:

- card code is **inside a function**; cards whose first line is `func ...`, `type ...`, or `var ...` are file-level code;
- `Product` is `struct { ID int; Name string; Price int; Stock int }`;
- `kirimEmail`, `panggilAPI`, `find`, and `repo` are your own functions and variables;
- the needed imports (`fmt`, `errors`, `strconv`, `os`, `sync`, `time`, `context`, `encoding/json`, `slices`, `maps`) are not written on the cards.

## Variables and constants

**What it is for:** storing data (price, stock, name) and fixed values (limits, a list of statuses).

**Input:** none.

<div class="versions">

#### New variable: := ★

- `:=` creates a new variable and guesses its type from the value on the right.
- Several variables at once: `a, b := 1, 2`.
- `=` (without the colon) replaces the value of a variable that already exists.
- `:=` can be used again if at least one variable on the left is still new, like `err` on the second line.

**Use when:** almost always, inside a function.

**Watch out:** `:=` only works inside a function. At file level, Go rejects it with `syntax error: non-declaration statement outside function body`.

```go
nama := "Kopi"
harga, stok := 25000, 10
stok = stok - 3

n, err := strconv.Atoi("42")
m, err := strconv.Atoi("7")
fmt.Println(nama, harga, stok, n+m, err)
```

#### var and zero values

- `var x T` creates a variable holding the **zero value** of its type: `0`, `""`, `false`, or `nil`.
- The type can be written or guessed: `var harga = 25000`.
- It can be used at file level, for package variables.

**Use when:** the variable will be filled later (for example inside an `if`), or for package-level variables.

**Watch out:** a map from `var m map[string]int` is `nil`. Reading it is safe, but writing to it panics: `assignment to entry in nil map`.

```go
var total int
var nama string
var m map[string]int

fmt.Println(total, nama == "", m == nil)
m = map[string]int{}
m["kopi"] = 1
```

#### const and iota

- `const` creates a value that cannot be changed.
- `type Status int` creates your own type for statuses.
- `iota` starts at 0 and goes up by 1 on every line in a `const (...)` block.

**Use when:** fixed limits, the app name, a list of order statuses or user roles.

**Watch out:** the first `iota` value is 0, which is also the zero value. A status you forget to set will read as `Draft`. If that is dangerous, start from `iota + 1`.

```go
const MaxItem = 100

type Status int

const (
	Draft Status = iota
	Aktif
	Arsip
)
```

</div>

**Recommendation:** use `:=` inside functions, `var` only when you need the zero value, and your own type + `iota` for a list of statuses. Details in [Variables, Types & Constants](#dasar-go--variabel-tipe).

## Loops

**What it is for:** repeating work: adding up prices, processing every item, retrying.

**Input:** `menu` = `[]string{"kopi", "teh"}`, `stok` = `map[string]int{"kopi": 10}`.

<div class="versions">

#### Classic for and range over a number

- `for i := 0; i < n; i++` is the classic form: start, condition, step.
- `for i := range n` (Go 1.22+) is the same as `i` = 0 to n-1.
- `for condition { }` replaces `while`.

**Use when:** repeating a known number of times.

**Watch out:** Go has no `while`; write `for condition { }`.

```go
for i := 0; i < 3; i++ {
	fmt.Print(i, " ")
}
for i := range 3 {
	fmt.Print(i, " ")
}
n := 1
for n < 100 {
	n *= 2
}
```

#### range over slices and maps ★

- `for i, v := range slice` gives the index and the value.
- `_` throws away what you do not use.
- `for k, v := range m` gives the key and the value.
- To change the items of a slice, use the index: `s[i] = ...`.

**Use when:** every item of a list or map.

**Watch out:** `v` is a **copy**; changing `v` does not change the slice. The `range` order over a map is **random** every time.

```go
for i, item := range menu {
	fmt.Println(i, item)
}
for _, item := range menu {
	fmt.Println(item)
}
for nama, n := range stok {
	fmt.Println(nama, n)
}
```

#### Endless loop

- `for { }` keeps going forever.
- `break` leaves the loop, `continue` goes on to the next round.
- `return` leaves the whole function.

**Use when:** retrying until it succeeds, a worker that waits for jobs, a server.

**Watch out:** without `break` or `return`, the loop never ends and the lines after it never run.

```go
coba := 0
for {
	coba++
	if coba == 3 {
		break
	}
}
fmt.Println("berhenti di", coba)
```

</div>

**Recommendation:** `range` for lists, `range n` for counting, `for { }` + `break` for retries. Details in [Control Flow](#dasar-go--kontrol-alur).

## Functions

**What it is for:** wrapping one job under a name, returning a result and an error.

**Input:** none.

<div class="versions">

#### Result + error ★

- Several results are written in parentheses: `(int, error)`.
- `error` is always the **last** result.
- Success: `return value, nil`. Failure: `return 0, err`.
- The caller checks `if err != nil` right away.

**Use when:** any function that can fail: database, files, user input, network.

**Watch out:** the number of variables on the left must match the number of results. `h := cariHarga("kopi")` is rejected: `assignment mismatch: 1 variable but cariHarga returns 2 values`.

```go
func cariHarga(nama string) (int, error) {
	if nama != "kopi" {
		return 0, errors.New("tidak ada")
	}
	return 25000, nil
}

func pakai() {
	h, err := cariHarga("kopi")
	if err != nil {
		return
	}
	fmt.Println(h)
}
```

#### Variadic

- `n ...int` accepts zero or more `int` values. Inside the function, `n` is an `[]int`.
- The variadic parameter must be the last one.
- A slice is passed with `...`: `jumlah(harga...)`.

**Use when:** a function that accepts "any number" of values, like `append` or `fmt.Println`.

**Watch out:** forgetting `...` when passing a slice is rejected: `cannot use harga (variable of type []int) as int value in argument to jumlah`.

```go
func jumlah(n ...int) int {
	total := 0
	for _, x := range n {
		total += x
	}
	return total
}

func pakaiJumlah() {
	harga := []int{10, 20}
	fmt.Println(jumlah(1, 2))
	fmt.Println(jumlah(harga...))
}
```

#### Closure

- A function inside a function can use the variables of the outer function.
- Those variables stay alive as long as the inner function is still in use.
- Every call to the outer function creates new variables.

**Use when:** counters, functions with "locked-in" settings, Gin middleware that takes settings.

**Watch out:** `a := penghitung()` and `b := penghitung()` each have their own `n`; `b()` starts again from 1.

```go
func penghitung() func() int {
	n := 0
	return func() int {
		n++
		return n
	}
}

func pakaiPenghitung() {
	a := penghitung()
	fmt.Println(a(), a(), a()) // 1 2 3
}
```

#### defer for cleanup ★

- `defer f()` runs `f` when the function ends, through `return`, the end of the function, or a panic.
- Several `defer`s run in reverse: the last one registered runs first.
- The arguments of `defer` are evaluated when the `defer` line runs.

**Use when:** closing a file or connection, `Unlock`, `cancel()`, logging how long a process took.

**Watch out:** a `defer` inside a loop only runs when the **function** ends, not at the end of each round. `defer fmt.Println(x)` prints the value of `x` at the time `defer` is written, not the final value.

```go
func baca(path string) error {
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close()
	// use f here
	return nil
}
```

</div>

**Recommendation:** `(T, error)` for everything that can fail, and `defer` right below the line that opens something. Details in [Functions](#dasar-go--fungsi).

## Slices and maps

**What it is for:** storing a lot of data: a product list, stock per name, query results.

**Input:** `menu` = `[]string{"kopi", "teh", "susu"}`.

<div class="versions">

#### append and make ★

- `append(s, x)` adds to the end and returns a new slice.
- `make([]T, 0, n)` prepares room for `n` items.
- `len` = number of items, `cap` = room available.

**Use when:** collecting results inside a loop.

**Watch out:** the result of `append` must be saved: `s = append(s, x)`. Writing just `append(s, 1)` is rejected: `append(s, 1) (value of type []int) is not used`.

```go
hasil := make([]string, 0, len(menu))
for _, m := range menu {
	hasil = append(hasil, "es "+m)
}
fmt.Println(hasil, len(hasil), cap(hasil))
```

#### Slicing and copying

- `s[a:b]` takes index `a` up to just before `b`.
- The slice part **shares its items** with the original slice.
- `slices.Clone(s)` makes a separate copy.

**Use when:** pagination, taking part of a list.

**Watch out:** changing the part also changes the original: after `bagian[0] = "x"`, `menu[1]` also becomes `"x"`.

```go
bagian := menu[1:3]
salinan := slices.Clone(menu)

bagian[0] = "x"
fmt.Println(menu)    // [kopi x susu]
fmt.Println(salinan) // [kopi teh susu]
```

#### Map: read with ok ★

- `m[k] = v` adds or replaces.
- `v, ok := m[k]`: `ok` is `false` if the key does not exist.
- `delete(m, k)` removes; a missing key is not an error.

**Use when:** looking up data by key: stock per name, cache per ID.

**Watch out:** a missing key gives the zero value, so stock `0` and "not sold" both read as `0` without `ok`.

```go
stok := map[string]int{"teh": 0}
stok["kopi"] = 10

if n, ok := stok["teh"]; ok {
	fmt.Println("ada, stok", n)
}
if _, ok := stok["jus"]; !ok {
	fmt.Println("tidak dijual")
}
delete(stok, "teh")
```

#### Sorted map keys

- `maps.Keys(m)` gives all the keys.
- `slices.Sorted(...)` sorts them into a slice.
- Then `range` over that slice for a fixed order.

**Use when:** output, reports, or tests that need the same order every time.

**Watch out:** the order of `for k := range m` is random every time, even though `fmt.Println(m)` looks sorted.

```go
harga := map[string]int{
	"teh":  15000,
	"kopi": 25000,
}
keys := slices.Sorted(maps.Keys(harga))
for _, k := range keys {
	fmt.Println(k, harga[k])
}
```

</div>

**Recommendation:** `make` + `append` to collect, and `v, ok :=` every time you read a map built from outside data. Details in [Arrays, Slices & Maps](#dasar-go--slice-map).

## Structs and methods

**What it is for:** one type for one "thing" (product, user, order) together with its logic.

**Input:** none.

<div class="versions">

#### Struct + constructor ★

- `type Product struct { ... }` creates a type with fields.
- `NewProduct` is an ordinary function that validates and then builds the struct.
- `&Product{...}` returns the address of the struct.

**Use when:** the struct must always be created in a valid state; used in every layer of a project (`NewProductService`).

**Watch out:** when `err != nil`, `p` is `nil`; using `p.Name` causes the panic `invalid memory address or nil pointer dereference`. Check `err` first.

```go
func NewProduct(
	name string, price int,
) (*Product, error) {
	if name == "" {
		return nil, errors.New("nama wajib")
	}
	return &Product{
		Name:  name,
		Price: price,
	}, nil
}
```

#### Pointer receiver ★

- `(p *Product)` receives the address of the original product, so changes are kept.
- `(p Product)` receives a copy; good for methods that only read.
- `kopi.Kurangi(3)` is written normally; Go passes `&kopi` automatically.

**Use when:** methods that change fields (stock, status), or large structs.

**Watch out:** with a value receiver, `p.Stock -= n` only changes the copy: the stock stays 10.

```go
func (p *Product) Kurangi(n int) {
	p.Stock -= n
}

func (p Product) Tersedia() bool {
	return p.Stock > 0
}
```

#### Embedding

- Writing a type name without a field name attaches all its fields and methods.
- `p.ID` is the same as `p.Base.ID`.
- When creating a value, write `Base: Base{...}`.

**Use when:** shared fields like `ID` and `CreatedAt` in many structs (similar to `gorm.Model`).

**Watch out:** this is not inheritance. A function that asks for a `Base` does not accept a `Product`: `cannot use p (variable of struct type Product) as Base value`.

```go
type Base struct {
	ID        int
	CreatedAt time.Time
}

type User struct {
	Base
	Email string
}
```

</div>

**Recommendation:** a `NewXxx` constructor that returns `(*T, error)`, and pointer receivers for all methods of a type that has a method that changes data. Details in [Structs & Methods](#dasar-go--struct-method).

## Interfaces

**What it is for:** code that does not care about the real type: a real or fake repository, email or SMS.

**Input:** `v` = an `any` holding `"kopi"`.

<div class="versions">

#### Interface + compile check ★

- An interface is a list of methods.
- A type satisfies it just by having those methods; there is no `implements` keyword.
- `var _ I = (*T)(nil)` makes the compile fail if `*T` loses a method.

**Use when:** a service that uses a repository, a notifier, anything that must be swappable in tests.

**Watch out:** methods with a pointer receiver only make `*T` (the pointer) satisfy the interface; `T{}` is rejected with `method ... has pointer receiver`.

```go
type ProductRepo interface {
	FindByID(id int) (Product, error)
}

type MemRepo struct {
	data map[int]Product
}

func (r *MemRepo) FindByID(
	id int,
) (Product, error) {
	return r.data[id], nil
}

var _ ProductRepo = (*MemRepo)(nil)
```

#### Safe type assertion

- `v.(T)` gets a value of type `T` out of an `any` or an interface.
- The form `x, ok := v.(T)` never panics; `ok` is `false` if the type is wrong.

**Use when:** reading values from `map[string]any`, `ctx.Value`, or `c.Get` in Gin.

**Watch out:** the single-value form panics if the type is wrong: `interface conversion: interface {} is int, not string`.

```go
s, ok := v.(string)
if !ok {
	return
}
fmt.Println(len(s))
```

#### Type switch

- `switch x := v.(type)` checks the type of `v`.
- Inside each `case`, `x` already has the type of that `case`.
- `default` is for other types.

**Use when:** handling several possible types at once.

**Watch out:** in `case int, int64:` (more than one type), `x` stays `any`, so `x * 2` is rejected: `mismatched types any and untyped int`.

```go
switch x := v.(type) {
case int:
	fmt.Println("int", x*2)
case string:
	fmt.Println("string", len(x))
default:
	fmt.Printf("lain: %T\n", x)
}
```

</div>

**Recommendation:** small interfaces on the user's side, the `var _` compile check, and always `x, ok :=` for data from outside. Details in [Interfaces](#dasar-go--interface).

## Errors

**What it is for:** telling the caller what failed, adding context, and recognizing the kind of error.

**Input:** none.

<div class="versions">

#### Sentinel + errors.Is ★

- `var ErrNotFound = errors.New(...)` is an error with a name, at package level.
- `errors.Is(err, ErrNotFound)` recognizes it even after it has been wrapped.

**Use when:** the kind of failure decides the reaction: not found → 404, out of stock → 409.

**Watch out:** do not compare messages. `errors.New("not found") == errors.New("not found")` is `false`, and `err.Error() == "..."` breaks as soon as the message changes.

```go
var ErrNotFound = errors.New(
	"produk tidak ditemukan",
)

func cek(err error) int {
	if errors.Is(err, ErrNotFound) {
		return 404
	}
	return 500
}
```

#### Wrap with %w ★

- `fmt.Errorf("...: %w", err)` adds context and keeps the original error inside.
- The messages are joined: `service get product 7: not found`.
- `errors.Is` and `errors.As` unwrap it.

**Use when:** passing an error up to the next layer (repository → service → handler).

**Watch out:** `%v` gives exactly the same message, but the original error is lost: `errors.Is` becomes `false`.

```go
func get(id int) error {
	err := find(id)
	if err != nil {
		return fmt.Errorf(
			"get product %d: %w", id, err,
		)
	}
	return nil
}
```

#### Error type + errors.As

- Any type with an `Error() string` method is an error, and it can carry data.
- `errors.As(err, &ve)` looks for an error of that type inside the wrapping and fills `ve`.
- Go 1.26: `ve, ok := errors.AsType[*ValidationError](err)`.

**Use when:** errors that carry data, for example the name of the invalid field for a validation response.

**Watch out:** `errors.As` needs an **address**. `errors.As(err, ve)` panics with `errors: target must be a non-nil pointer`, and `go vet` warns about it.

```go
type ValidationError struct {
	Field string
}

func (e *ValidationError) Error() string {
	return e.Field + " tidak valid"
}

func field(err error) string {
	var ve *ValidationError
	if errors.As(err, &ve) {
		return ve.Field
	}
	return ""
}
```

#### recover at the edge of the program

- `recover()` inside a `defer` function stops a panic.
- A named result `(err error)` can be changed by `defer`, so the panic becomes an error.

**Use when:** keeping one request or one job that panics from killing the whole program (like `gin.Recovery()`).

**Watch out:** `recover()` called outside a `defer` function is always `nil`, and the panic keeps going. For ordinary failures, return an `error`, not a `panic`.

```go
func aman(f func()) (err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("panic: %v", r)
		}
	}()
	f()
	return nil
}
```

</div>

**Recommendation:** sentinel + `errors.Is` for kinds of errors, `%w` in every layer, and your own error type only when you need data. Details in [Errors](#dasar-go--error).

## Goroutines and channels

**What it is for:** running work at the same time safely: sending emails in parallel, workers, time limits.

**Input:** `users` = `[]string{"andi", "budi"}`.

<div class="versions">

#### WaitGroup.Go ★

- `wg.Go(f)` (Go 1.25+) runs `f` in a new goroutine and records it.
- `wg.Wait()` waits until everything recorded is done.
- Before Go 1.25: `wg.Add(1)`, `go func() { defer wg.Done(); ... }()`.

**Use when:** several jobs at the same time, then wait for all of them.

**Watch out:** without `Wait`, `main` can finish first and the goroutines stop with it. The function in `wg.Go` must not panic: its panic still kills the program.

```go
var wg sync.WaitGroup
for _, u := range users {
	wg.Go(func() {
		kirimEmail(u)
	})
}
wg.Wait()
```

#### Channel: send, close, range

- `make(chan T)` creates a channel; `ch <- v` sends, `v := <-ch` receives.
- `close(ch)` marks "no more data"; only the sender closes.
- `for v := range ch` receives until the channel is closed.

**Use when:** moving results or jobs between goroutines.

**Watch out:** sending to a closed channel panics: `send on closed channel`. Sending to an unbuffered channel with no receiver in another goroutine: `all goroutines are asleep - deadlock!`.

```go
ch := make(chan int)
go func() {
	for i := 1; i <= 3; i++ {
		ch <- i * 10
	}
	close(ch)
}()
for v := range ch {
	fmt.Println(v)
}
```

#### select with timeout

- `select` waits on several channels and runs the first one that is ready.
- `time.After(d)` is a channel that becomes ready after `d`.
- The result channel gets a buffer of 1, so a late goroutine can still send and then finish.

**Use when:** waiting for a result with a time limit.

**Watch out:** with an unbuffered channel, every timeout leaves one goroutine stuck forever (tried: 10 timeouts → 10 goroutines left behind; with a buffer of 1 → 0).

```go
ch := make(chan string, 1)
go func() { ch <- panggilAPI() }()

select {
case v := <-ch:
	fmt.Println(v)
case <-time.After(200 * time.Millisecond):
	fmt.Println("timeout")
}
```

#### Mutex for shared data ★

- `mu.Lock()` makes other goroutines wait until `mu.Unlock()`.
- `defer mu.Unlock()` makes sure the lock is always released.
- The mutex is stored together with the data it guards, and its methods use a pointer receiver.

**Use when:** several goroutines read and change the same data (a counter, an in-memory cache).

**Watch out:** a value receiver copies the mutex; `go vet` warns `passes lock by value`. Without a mutex, 1000 goroutines doing `views++` give 999 or 993; check with `go run -race .`.

```go
type Counter struct {
	mu sync.Mutex
	n  int
}

func (c *Counter) Inc() {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.n++
}
```

</div>

**Recommendation:** `wg.Go` to wait, channels to move data, a mutex for shared data, and `-race` in every test run. Details in [Goroutines & Channels](#dasar-go--goroutine-channel).

## Context

**What it is for:** carrying a time limit and a cancel signal from the handler all the way to the database.

**Input:** `ctx` = the context from the caller (in Gin: `c.Request.Context()`).

<div class="versions">

#### WithTimeout + defer cancel ★

- `context.WithTimeout(ctx, d)` creates a context that cancels itself after `d`.
- `defer cancel()` releases its timer even if the work finishes sooner.
- Recognize a timeout with `errors.Is(err, context.DeadlineExceeded)`.

**Use when:** database queries, calls to outside APIs, anything that must not hang.

**Watch out:** throwing away `cancel` (`ctx, _ :=`) is flagged by `go vet`: `the cancel function returned by context.WithTimeout should be called, not discarded`.

```go
ctx, cancel := context.WithTimeout(
	ctx, 2*time.Second,
)
defer cancel()

p, err := repo.FindByID(ctx, id)
timeout := errors.Is(
	err, context.DeadlineExceeded,
)
if timeout {
	fmt.Println("timeout")
}
fmt.Println(p)
```

#### Stop on ctx.Done

- `ctx.Done()` is a channel that is closed when the context is canceled or its time runs out.
- `ctx.Err()` explains why: `context.Canceled` or `context.DeadlineExceeded`.
- `ctx` is always the first parameter.

**Use when:** writing your own function that waits or loops for a long time.

**Watch out:** `time.Sleep` ignores the context: with a 100 ms limit, `time.Sleep(300ms)` still sleeps 300 ms. Wait with `select` instead.

```go
func tunggu(
	ctx context.Context, d time.Duration,
) error {
	select {
	case <-time.After(d):
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}
```

#### WithValue

- `context.WithValue(ctx, key, v)` stores one value.
- `ctx.Value(key)` returns `any`; get it out with `v, ok := ....(T)`.
- The key uses its own type so it does not clash with other packages.

**Use when:** a request ID for logs, the ID of the logged-in user.

**Watch out:** a missing key gives `nil`; the single-value assertion panics: `interface conversion: interface {} is nil, not string`.

```go
type ctxKey string

const reqIDKey ctxKey = "request_id"

func reqID(ctx context.Context) string {
	id, _ := ctx.Value(reqIDKey).(string)
	return id
}
```

</div>

**Recommendation:** take `ctx` as the first parameter, pass it on as is, and use `WithTimeout` + `defer cancel()` at the edge (middleware). Details in [Context](#dasar-go--context).

## JSON

**What it is for:** API request and response bodies, cache data, config files.

**Input:** `body` = an `io.Reader` holding `{"name":"Kopi","price":25000}` (in Gin: `c.Request.Body`).

<div class="versions">

#### Marshal a struct ★

- The tag `json:"name"` sets the key name.
- `omitempty` drops fields with a zero value; `json:"-"` is never written.
- Only fields starting with a capital letter are written.

**Use when:** building a response body, saving to Redis.

**Watch out:** `omitempty` also drops a meaningful `0` (stock 0 disappears). Use `*int` for optional fields that can be 0. A `nil` slice becomes `null`, not `[]`.

```go
type Item struct {
	Name  string `json:"name"`
	Note  string `json:"note,omitempty"`
	Token string `json:"-"`
}

b, err := json.Marshal(Item{Name: "Kopi"})
fmt.Println(string(b), err)
// {"name":"Kopi"} <nil>
```

#### Strict body decode ★

- `json.NewDecoder(r)` reads straight from an `io.Reader`.
- `DisallowUnknownFields()` rejects keys that are not in the struct.
- `Decode(&v)` needs an address.

**Use when:** reading a request body that must match the contract exactly.

**Watch out:** without `DisallowUnknownFields`, `"is_admin": true` is silently ignored. Keys are matched without caring about upper or lower case (`"NAME"` goes into `Name`).

```go
type Input struct {
	Name  string `json:"name"`
	Price int    `json:"price"`
}

var in Input
dec := json.NewDecoder(body)
dec.DisallowUnknownFields()
if err := dec.Decode(&in); err != nil {
	fmt.Println("400:", err)
}
```

#### Free-form JSON: map[string]any

- Decode into `map[string]any` when the shape is unknown.
- Objects become `map[string]any`, arrays `[]any`, numbers `float64`.

**Use when:** webhooks from other services, free-form metadata fields.

**Watch out:** every number becomes `float64`, including `25000`; `data["price"].(int)` gives `ok = false`.

```go
var data map[string]any
err := json.NewDecoder(body).Decode(&data)
if err != nil {
	return
}
price, ok := data["price"].(float64)
fmt.Println(int(price), ok)
```

</div>

**Recommendation:** structs with tags for all JSON whose shape is known, `DisallowUnknownFields` for request bodies, and `map[string]any` only for data that is truly free-form. Details in [JSON](#dasar-go--json).

## Testing

**What it is for:** making sure functions stay correct after changes, with one command: `go test ./...`.

**Input:** the functions `Rupiah(n int) string` and `ParseHarga(s string) (int, error)` in the same package.

<div class="versions">

#### Table-driven test ★

- File `xxx_test.go`, function `TestXxx(t *testing.T)`.
- One slice of structs holds all the cases; adding a case = adding one line.
- `t.Run(tt.name, ...)` creates a subtest whose name shows up in the output.

**Use when:** almost every function test.

**Watch out:** the same result is shown as `(cached)` if the code has not changed; use `-count=1` to force a fresh run.

```go
func TestRupiah(t *testing.T) {
	tests := []struct {
		name string
		in   int
		want string
	}{
		{"ribuan", 25000, "Rp25.000"},
		{"negatif", -5000, "-Rp5.000"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := Rupiah(tt.in)
			if got != tt.want {
				t.Errorf("got %q, want %q",
					got, tt.want)
			}
		})
	}
}
```

#### Fatalf for errors

- `t.Fatalf` marks the test as failed and **stops**; `t.Errorf` marks it as failed and keeps going.
- Errors are checked with `errors.Is`, not by their message.

**Use when:** the next results cannot be trusted if `err` is not `nil`.

**Watch out:** without `t.Run`, `t.Fatalf` inside a loop stops **all** the remaining cases (tried: the third case never ran). Inside `t.Run`, only that subtest stops.

```go
func TestParseHarga(t *testing.T) {
	got, err := ParseHarga("Rp25.000")
	if err != nil {
		t.Fatalf("error: %v", err)
	}
	if got != 25000 {
		t.Errorf("got %d", got)
	}
}
```

</div>

**Recommendation:** table-driven + `t.Run` as the standard form, `t.Fatalf` for errors that make the rest of the test meaningless, and `go test -race ./...` before every commit. Details in [Testing Basics](#dasar-go--testing).
