A function wraps one job with a name, so you can call it many times: work out a total, find a product, validate input. In Go, functions also carry the most important pattern: **returning a result and an error**.

## Basic functions

**What it is for:** breaking a program into small parts with clear names, like `totalHarga` or `kirimEmail`, so it's easy to read and test.

```go
func sapa(nama string) {
	fmt.Println("Halo,", nama)
}

func tambah(a, b int) int {
	return a + b
}

func totalHarga(harga int, jumlah int, diskon float64) float64 {
	return float64(harga*jumlah) * (1 - diskon)
}

func main() {
	sapa("Andi")
	hasil := tambah(2, 3)
	fmt.Println(hasil)
	fmt.Println(totalHarga(25000, 2, 0.1))
}
```

Output:

```
Halo, Andi
5
45000
```

The shape is: `func name(parameter type) resultType { ... }`.

- The type is written **after** the name: `harga int`, not `int harga`.
- Parameters of the same type can be grouped: `a, b int`.
- A function with no result (like `sapa`) doesn't write a result type.
- `return` gives back a value and leaves the function right away.

A function name that starts with a **capital letter** (`TotalHarga`) can be used from other packages; a lowercase one (`totalHarga`) only inside its own package. This rule is covered in [Packages & Modules](#dasar-go--package-module).

## Returning more than one value

**What it is for:** a function that can fail returns its result **and** the reason it failed, both at once: `cariProduk` returns a product and an error, `strconv.Atoi` returns a number and an error.

```go
func bagi(a, b int) (int, int) {
	return a / b, a % b
}

func cariHarga(nama string) (int, error) {
	harga := map[string]int{"kopi": 25000, "teh": 15000}
	h, ada := harga[nama]
	if !ada {
		return 0, errors.New("produk tidak ditemukan")
	}
	return h, nil
}

func main() {
	hasil, sisa := bagi(7, 2)
	fmt.Println(hasil, sisa)

	hasil, _ = bagi(9, 4)
	fmt.Println(hasil)

	for _, nama := range []string{"kopi", "jus"} {
		h, err := cariHarga(nama)
		if err != nil {
			fmt.Println("gagal:", err)
			continue
		}
		fmt.Println(nama, h)
	}
}
```

Output:

```
3 1
2
kopi 25000
gagal: produk tidak ditemukan
```

- Several result types are written in parentheses: `(int, error)`.
- A value you don't use is thrown away with `_`.
- The number of variables on the left must match the number of results. `hasil := bagi(7, 2)` is rejected:

```
./main.go:10:11: assignment mismatch: 1 variable but bagi returns 2 values
```

### The `(value, error)` pattern

This is the pattern you'll see in almost every Go function that touches the outside world (database, files, network, user input):

```go
func cariHarga(nama string) (int, error)   // error is always the last result

h, err := cariHarga(nama)
if err != nil {
	// failed: handle it or return err to the caller
	return
}
// success: h is safe to use
```

The rules:

1. `error` is always the **last** result.
2. If it works, `err` is `nil`.
3. If it fails, the other values are usually zero values (`0`, `""`, `nil`) and **must not be used**.
4. Check `err` **right after** calling the function.

How to create, wrap, and check errors is covered in full in [Errors](#dasar-go--error).

### Named results

```go
func luasKeliling(p, l int) (luas int, keliling int) {
	luas = p * l
	keliling = 2 * (p + l)
	return
}

fmt.Println(luasKeliling(4, 3))
```

Output:

```
12 14
```

Results can have names. The variables are ready right away with their zero values, and an empty `return` gives back what they hold. This helps as documentation in short functions, but in long functions an empty `return` makes code hard to read. One important use is in the `recover` section of [Errors](#dasar-go--error).

## Variadic: any number of arguments

**What it is for:** a function that takes "any number" of values, like `fmt.Println(a, b, c)`, `append(s, x, y)`, or `jumlah(1, 2, 3)`.

```go
func jumlah(angka ...int) int {
	total := 0
	for _, n := range angka {
		total += n
	}
	return total
}

func main() {
	fmt.Println(jumlah())
	fmt.Println(jumlah(1, 2, 3))

	harga := []int{10, 20, 30}
	fmt.Println(jumlah(harga...))
}
```

Output:

```
0
6
60
```

- `angka ...int` means zero or more `int`s. Inside the function, `angka` is a `[]int` slice.
- The variadic parameter must be the last one.
- An existing slice is passed with `...` after it: `jumlah(harga...)`.

## Functions as values

**What it is for:** passing "how to do something" to another function. For example `r.GET("/ping", handler)` in Gin: you pass a handler function, and Gin calls it when a request comes in.

```go
func terapkan(daftar []string, ubah func(string) string) []string {
	hasil := []string{}
	for _, s := range daftar {
		hasil = append(hasil, ubah(s))
	}
	return hasil
}

func teriak(s string) string {
	return strings.ToUpper(s) + "!"
}

func main() {
	var op func(int, int) int
	op = func(a, b int) int { return a * b }
	fmt.Println(op(3, 4))

	menu := []string{"kopi", "teh"}
	fmt.Println(terapkan(menu, teriak))
	fmt.Println(terapkan(menu, func(s string) string {
		return "es " + s
	}))

	func() {
		fmt.Println("langsung dipanggil")
	}()
}
```

Output:

```
12
[KOPI! TEH!]
[es kopi es teh]
langsung dipanggil
```

- Functions have types, for example `func(string) string` ("takes a string, returns a string").
- A function can be stored in a variable, passed as an argument, and returned from another function.
- A function with no name (an **anonymous function**) is written right where it's used: `func(s string) string { ... }`.
- `func() { ... }()` creates a function and calls it right away. This form often shows up with `go` and `defer`.

Used in Gin for every handler: `r.GET("/products", func(c *gin.Context) { ... })`. See [Gin Routing](#gin--routing).

## Closures: functions that remember variables

**What it is for:** making functions that carry their own data: counters, functions with settings already "locked in", and Gin **middleware** that takes settings and returns a handler.

```go
func penghitung() func() int {
	n := 0
	return func() int {
		n++
		return n
	}
}

func pengali(x int) func(int) int {
	return func(y int) int { return x * y }
}

func main() {
	a := penghitung()
	fmt.Println(a(), a(), a())

	b := penghitung()
	fmt.Println(b())

	kaliDua := pengali(2)
	kaliTiga := pengali(3)
	fmt.Println(kaliDua(10), kaliTiga(10))
}
```

Output:

```
1 2 3
1
20 30
```

- The function inside `penghitung` uses the `n` that belongs to its outer function. Even after `penghitung` has finished, `n` stays alive as long as the inner function is still in use.
- Each call to `penghitung()` creates a new `n`. That's why `b()` starts again from 1.
- `pengali(2)` "locks in" `x = 2` inside the function it returns.

The shape of `pengali` is exactly the shape of Gin middleware that takes settings: `func Timeout(d time.Duration) gin.HandlerFunc { return func(c *gin.Context) { ... } }`. See [Gin Middleware](#gin--middleware).

## `defer`: run later, when the function ends

**What it is for:** "clean-up" work that must run no matter what happens: closing a file, closing a connection, unlocking (`Unlock`), cancelling a context (`cancel()`), logging how long something took.

```go
func proses() {
	fmt.Println("1. buka koneksi")
	defer fmt.Println("tutup koneksi")

	fmt.Println("2. buka file")
	defer fmt.Println("tutup file")

	fmt.Println("3. kerjakan sesuatu")
}

func main() {
	proses()
	fmt.Println("kembali ke main")
}
```

Output:

```
1. buka koneksi
2. buka file
3. kerjakan sesuatu
tutup file
tutup koneksi
kembali ke main
```

- `defer` delays a call until the function around it ends (through `return`, by reaching the end, or because of a panic).
- Several `defer`s run in **reverse**: the last one registered runs first. Like a stack of plates.
- That's why the habit is: open something, then **right away** write the `defer` that closes it on the next line.

```anim
{
  "title": "defer order: registered from the top, run from the bottom",
  "layout": "flow",
  "nodes": [
    {"id": "body", "label": "body of `proses()`", "sub": "runs from the top"},
    {"id": "stack", "label": "defer stack", "sub": "last in, first out"},
    {"id": "out", "label": "output", "sub": "when `proses()` ends"}
  ],
  "edges": [
    {"from": "body", "to": "stack", "label": "`defer`"},
    {"from": "stack", "to": "out", "label": "runs"}
  ],
  "steps": [
    {"nodes": ["body"], "text": "Prints 1. buka koneksi."},
    {"nodes": ["stack"], "edges": ["body>stack"], "token": {"edge": "body>stack", "label": "conn"}, "text": "`defer fmt.Println(\"tutup koneksi\")` doesn't run yet; it goes on the stack."},
    {"nodes": ["body"], "text": "Prints 2. buka file."},
    {"nodes": ["stack"], "edges": ["body>stack"], "token": {"edge": "body>stack", "label": "file"}, "text": "`defer fmt.Println(\"tutup file\")` goes on top of the stack."},
    {"nodes": ["body"], "text": "Prints 3. kerjakan sesuatu, then the function reaches the end."},
    {"nodes": ["out"], "edges": ["stack>out"], "token": {"edge": "stack>out", "label": "file"}, "text": "The top one comes out first: tutup file."},
    {"nodes": ["out"], "edges": ["stack>out"], "token": {"edge": "stack>out", "label": "conn"}, "text": "Then tutup koneksi. Only after that does `proses()` really return to `main`."}
  ]
}
```

### `defer` arguments are evaluated right away

```go
func cariProduk() string {
	mulai := time.Now()
	defer func() {
		fmt.Println("selesai, lama > 10ms:", time.Since(mulai) > 10*time.Millisecond)
	}()
	time.Sleep(20 * time.Millisecond)
	return "kopi"
}

func main() {
	x := 1
	defer fmt.Println("defer melihat x =", x)
	x = 2
	fmt.Println("x sekarang", x)

	for i := 1; i <= 3; i++ {
		defer fmt.Println("defer loop", i)
	}

	fmt.Println(cariProduk())
}
```

Output:

```
x sekarang 2
selesai, lama > 10ms: true
kopi
defer loop 3
defer loop 2
defer loop 1
defer melihat x = 1
```

- `defer fmt.Println("...", x)` saves the value of `x` **at the moment the `defer` line runs** (which is 1), not when the function ends.
- To use the latest value, wrap it in an anonymous function: `defer func() { ... }()`. In `cariProduk`, `time.Since(mulai)` is only worked out when the function ends, so the duration is correct.
- A `defer` inside a loop only runs when the **function** ends, not at the end of each pass. Be careful using `defer file.Close()` in a loop that opens thousands of files.

A pattern you'll see often:

```go
f, err := os.Open("config.yaml")
if err != nil {
	return err
}
defer f.Close()

mu.Lock()
defer mu.Unlock()

ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
defer cancel()
```

`Lock`/`Unlock` is covered in [Goroutines & Channels](#dasar-go--goroutine-channel), `cancel()` in [Context](#dasar-go--context), and `defer` with `recover` in [Errors](#dasar-go--error).

## Summary

| You want | Write |
| --- | --- |
| a normal function | `func tambah(a, b int) int { return a + b }` |
| result + error | `func cari(id int) (Product, error)` |
| throw away a result | `_, err := cari(1)` |
| any number of arguments | `func jumlah(n ...int)` then `jumlah(s...)` |
| a function in a variable | `op := func(a, b int) int { return a * b }` |
| a function that returns a function | `func pengali(x int) func(int) int` |
| clean up at the end | `defer f.Close()` |

Next page: storing lots of data at once with [Arrays, Slices & Maps](#dasar-go--slice-map).
