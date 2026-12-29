An interface is a list of methods a type **must have**. A function that asks for an interface doesn't care what the real type is, as long as the methods are there. This is what lets a Go project swap the database for a fake one in tests, or swap email for SMS, without changing the calling code.

## A first interface

**What it is for:** one function can work with many types. For example, `KirimStruk` can send through email or SMS, and a service can use a database repository or an in-memory repository.

```go
type Notifier interface {
	Send(to, msg string) error
}

type EmailNotifier struct{}

func (EmailNotifier) Send(to, msg string) error {
	fmt.Println("email ke", to+":", msg)
	return nil
}

type SMSNotifier struct {
	Sender string
}

func (s SMSNotifier) Send(to, msg string) error {
	fmt.Println("SMS dari", s.Sender, "ke", to+":", msg)
	return nil
}

func KirimStruk(n Notifier, to string) {
	n.Send(to, "terima kasih sudah belanja")
}

func main() {
	KirimStruk(EmailNotifier{}, "andi@mail.com")
	KirimStruk(SMSNotifier{Sender: "TOKO"}, "0812")

	semua := []Notifier{EmailNotifier{}, SMSNotifier{Sender: "TOKO"}}
	for _, n := range semua {
		n.Send("budi", "promo hari ini")
	}
}
```

Output:

```
email ke andi@mail.com: terima kasih sudah belanja
SMS dari TOKO ke 0812: terima kasih sudah belanja
email ke budi: promo hari ini
SMS dari TOKO ke budi: promo hari ini
```

- `type Notifier interface { Send(to, msg string) error }` means: "any type that has the method `Send(string, string) error` is a `Notifier`".
- `EmailNotifier` and `SMSNotifier` **don't write** "implements Notifier". Having the method is enough. This is called **implicit implementation**.
- `KirimStruk` only knows `Notifier`. It doesn't know, and doesn't need to know, whether it's sending an email or an SMS.
- A `[]Notifier` slice can hold different types.

## The pattern in real projects: repository

**What it is for:** the service isn't tied to one database. When the program runs, the service uses a PostgreSQL repository; in tests, it uses a fake in-memory repository that is fast and needs no database.

```go
type ProductRepository interface {
	FindByID(id int) (Product, error)
}

type MemoryRepo struct {
	data map[int]Product
}

func (r MemoryRepo) FindByID(id int) (Product, error) {
	p, ok := r.data[id]
	if !ok {
		return Product{}, errors.New("produk tidak ditemukan")
	}
	return p, nil
}

type FakeRepo struct{}

func (FakeRepo) FindByID(id int) (Product, error) {
	return Product{ID: id, Name: "Palsu"}, nil
}

type ProductService struct {
	repo ProductRepository
}

func (s ProductService) NamaProduk(id int) string {
	p, err := s.repo.FindByID(id)
	if err != nil {
		return "error: " + err.Error()
	}
	return p.Name
}

var _ ProductRepository = MemoryRepo{}

func main() {
	mem := MemoryRepo{data: map[int]Product{1: {ID: 1, Name: "Kopi"}}}
	svc := ProductService{repo: mem}
	fmt.Println(svc.NamaProduk(1))
	fmt.Println(svc.NamaProduk(2))

	svc = ProductService{repo: FakeRepo{}}
	fmt.Println(svc.NamaProduk(2))
}
```

Output:

```
Kopi
error: produk tidak ditemukan
Palsu
```

```anim
{
  "title": "ProductService calls an interface, so the implementation can be swapped",
  "layout": "graph",
  "nodes": [
    {"id": "svc", "label": "ProductService", "sub": "`s.repo.FindByID(id)`"},
    {"id": "repo", "label": "ProductRepository", "sub": "interface"},
    {"id": "mem", "label": "MemoryRepo", "sub": "data in a map"},
    {"id": "fake", "label": "FakeRepo", "sub": "always Palsu"}
  ],
  "edges": [
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "mem"},
    {"from": "repo", "to": "fake"}
  ],
  "steps": [
    {"nodes": ["svc"], "text": "`ProductService` only has the field `repo ProductRepository`. It doesn't know the real type."},
    {"nodes": ["repo", "mem"], "edges": ["svc>repo", "repo>mem"], "token": {"edge": "repo>mem", "label": "id 1"}, "text": "Filled with `MemoryRepo`: the call `FindByID(1)` reaches the map and returns Kopi."},
    {"nodes": ["repo", "fake"], "edges": ["svc>repo", "repo>fake"], "token": {"edge": "repo>fake", "label": "id 2"}, "text": "Filled with `FakeRepo`: the `ProductService` code is exactly the same, but the result is Palsu."},
    {"nodes": ["repo"], "text": "In a Gin project, it holds a GORM repository when the program runs and a fake repository in tests."}
  ]
}
```

- `var _ ProductRepository = MemoryRepo{}` is a **compile-time check**: if `MemoryRepo` loses the `FindByID` method, this line fails right away. `_` throws the value away, so it costs nothing when the program runs.
- Interfaces should be small: one to a few methods that the caller really uses.
- An interface is usually written on the **user's** side (the service), not on the implementer's side (the repository).

This pattern is used in [Gin Project Structure](#gin--struktur-proyek), and Wire connects an interface to its implementation in [Wire: Binding Interfaces](#wire--binding-interface).

## Pointer receivers and interfaces

**What it is for:** understanding a compile error that shows up often when a method uses a pointer receiver, for example a repository that stores data inside its struct.

If a method is written with a pointer receiver `(h *Hits)`, the type that satisfies the interface is `*Hits` (the pointer), not `Hits`:

```go
type Counter interface {
	Inc()
}

type Hits struct{ n int }

func (h *Hits) Inc() { h.n++ }

func main() {
	var c Counter = Hits{}
	c.Inc()
	fmt.Println(c)
}
```

```
./main.go:14:18: cannot use Hits{} (value of struct type Hits) as Counter value in variable declaration: Hits does not implement Counter (method Inc has pointer receiver)
```

The fix: pass a pointer.

```go
var _ Counter = (*Hits)(nil)

func main() {
	h := &Hits{}
	var c Counter = h
	c.Inc()
	c.Inc()
	fmt.Println(h.n)
}
```

Output:

```
2
```

`var _ Counter = (*Hits)(nil)` is the same compile-time check as before, in its pointer version. That's why constructors in a project usually return a pointer: `func NewProductRepo(db *gorm.DB) *ProductRepo`.

## `any`: any type

**What it is for:** storing a value whose type isn't known yet: decoded JSON with a free-form shape, `gin.H{"data": ...}`, or the arguments of `fmt.Println`.

```go
var v any
v = 42
fmt.Println(v)
v = "kopi"
fmt.Println(v)

data := map[string]any{
	"name":  "Kopi",
	"price": 25000,
	"aktif": true,
}
fmt.Println(data)
```

Output:

```
42
kopi
map[aktif:true name:Kopi price:25000]
```

`any` is another name for `interface{}`: an interface with no methods, so **every** type satisfies it. `gin.H` in Gin is actually `map[string]any`.

The price of this freedom: the compiler doesn't know what's inside. To use the value as a `string` or `int`, you first have to take it out with a **type assertion**.

## Type assertion: `v.(T)`

**What it is for:** getting the real value out of an `any` or an interface, for example reading `price` from JSON decoded into a map, or getting a value from `c.Get("user")` in Gin.

```go
s, ok := v.(string)
fmt.Println(s, ok)

n, ok := v.(int)
fmt.Println(n, ok)
```

Output (with `v = "kopi"`):

```
kopi true
0 false
```

- `v.(string)` means "I'm sure it holds a `string`, take it out".
- With the two-value form (`s, ok :=`), if the guess is wrong, `ok` is `false` and `s` holds the zero value. The program keeps running.
- With the one-value form, a wrong guess causes a **panic**:

```go
var v any = 42
s := v.(string)
```

```
panic: interface conversion: interface {} is int, not string
```

Always use the `v, ok :=` form for data that comes from outside.

## Type switch

**What it is for:** handling several possible types at once, for example formatting a log value, or picking an HTTP status from the kind of error.

```go
func jelaskan(v any) string {
	switch x := v.(type) {
	case nil:
		return "kosong"
	case int:
		return fmt.Sprintf("int, dikali 2 = %d", x*2)
	case string:
		return fmt.Sprintf("string, panjang %d", len(x))
	case []string:
		return fmt.Sprintf("daftar berisi %d", len(x))
	default:
		return fmt.Sprintf("tipe lain: %T", x)
	}
}

func main() {
	fmt.Println(jelaskan(21))
	fmt.Println(jelaskan("kopi"))
	fmt.Println(jelaskan([]string{"a", "b"}))
	fmt.Println(jelaskan(3.5))
	fmt.Println(jelaskan(nil))
}
```

Output:

```
int, dikali 2 = 42
string, panjang 4
daftar berisi 2
tipe lain: float64
kosong
```

`switch x := v.(type)` checks the type of `v`. Inside each `case`, `x` already has that case's type: in `case int`, `x` is an `int` and can be multiplied.

```anim
{
  "title": "Type switch with jelaskan(3.5): cases are checked from the top",
  "layout": "graph",
  "nodes": [
    {"id": "v", "label": "`v = 3.5`"},
    {"id": "isInt", "label": "`case int`?", "kind": "decision"},
    {"id": "rInt", "label": "times 2", "kind": "end"},
    {"id": "isStr", "label": "`case string`?", "kind": "decision"},
    {"id": "rStr", "label": "length", "kind": "end"},
    {"id": "def", "label": "`default`", "sub": "tipe lain: float64", "kind": "end"}
  ],
  "edges": [
    {"from": "v", "to": "isInt"},
    {"from": "isInt", "to": "rInt", "label": "yes", "beside": true},
    {"from": "isInt", "to": "isStr", "label": "no"},
    {"from": "isStr", "to": "rStr", "label": "yes", "beside": true},
    {"from": "isStr", "to": "def", "label": "no"}
  ],
  "steps": [
    {"nodes": ["v"], "text": "`jelaskan(3.5)`: the value in `v` is a `float64`."},
    {"nodes": ["isInt"], "edges": ["v>isInt"], "text": "Is it an `int`? No."},
    {"nodes": ["isStr"], "edges": ["isInt>isStr"], "text": "Is it a `string`? No. (`case nil` and `[]string` are skipped the same way.)"},
    {"nodes": ["def"], "edges": ["isStr>def"], "text": "Nothing matches, so `default` runs: tipe lain: float64."}
  ]
}
```

## Interfaces you use every day

**What it is for:** a few small interfaces from the standard library show up in almost all Go code. Recognizing them makes library docs much easier to read.

| Interface | Method | Used for |
| --- | --- | --- |
| `error` | `Error() string` | every error in Go |
| `fmt.Stringer` | `String() string` | how a type is printed by `fmt` |
| `io.Reader` | `Read(p []byte) (int, error)` | data sources: files, request bodies, strings |
| `io.Writer` | `Write(p []byte) (int, error)` | data destinations: files, the terminal, responses |

### `error` and `fmt.Stringer`

```go
type Status int

const (
	Draft Status = iota
	Aktif
)

func (s Status) String() string {
	switch s {
	case Draft:
		return "draft"
	case Aktif:
		return "aktif"
	}
	return "tidak dikenal"
}

type Rupiah int

func (r Rupiah) String() string {
	return fmt.Sprintf("Rp%d", int(r))
}

func main() {
	fmt.Println(Draft, Aktif)
	fmt.Println(Rupiah(25000))
	fmt.Printf("%v %d\n", Aktif, Aktif)

	var err error = errors.New("stok habis")
	fmt.Println(err.Error())
}
```

Output:

```
draft aktif
Rp25000
aktif 1
stok habis
```

- A type that has a `String() string` method is automatically printed through that method by `fmt.Println` and `%v`. `%d` still prints the number.
- `error` is just an interface with one method: `Error() string`. That's why you can make your own error types; how to do it is in [Errors](#dasar-go--error).

### `io.Reader` and `io.Writer`

```go
func hitungBaris(r io.Reader) int {
	sc := bufio.NewScanner(r)
	n := 0
	for sc.Scan() {
		n++
	}
	return n
}

func main() {
	r := strings.NewReader("baris 1\nbaris 2\nbaris 3")
	fmt.Println(hitungBaris(r))

	isi, _ := io.ReadAll(strings.NewReader(`{"name":"Kopi"}`))
	fmt.Println(string(isi), len(isi))

	var w io.Writer = os.Stdout
	fmt.Fprintln(w, "ditulis ke os.Stdout")

	var sb strings.Builder
	fmt.Fprintf(&sb, "ditulis ke %s", "strings.Builder")
	fmt.Println(sb.String())
}
```

Output:

```
3
{"name":"Kopi"} 15
ditulis ke os.Stdout
ditulis ke strings.Builder
```

- `hitungBaris` takes an `io.Reader`, so it works for a string (`strings.NewReader`), a file (`os.Open`), or an HTTP request body, without any changes.
- `io.ReadAll` reads everything from a reader into a `[]byte`.
- `fmt.Fprintln` and `fmt.Fprintf` write to any `io.Writer`: the terminal, a file, or a `strings.Builder`.

The request body in Gin (`c.Request.Body`) is an `io.Reader`, and `json.NewDecoder` reads it. See [JSON](#dasar-go--json).

## Summary

| You want | Write |
| --- | --- |
| create an interface | `type Notifier interface { Send(to, msg string) error }` |
| satisfy an interface | have all its methods (no `implements` keyword) |
| check at compile time | `var _ Notifier = (*Email)(nil)` |
| any type | `any` (= `interface{}`) |
| take a value out safely | `s, ok := v.(string)` |
| many possible types | `switch x := v.(type) { case int: ... }` |
| how a type is printed | a `String() string` method |

Next page: creating, wrapping, and checking [Errors](#dasar-go--error).
