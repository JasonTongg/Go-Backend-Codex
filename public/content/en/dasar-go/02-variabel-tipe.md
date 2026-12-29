A store program needs to keep data: product name, price, stock, whether the product is active. This page covers how to keep it in **variables**, Go's basic data types, how to change types, and **constants**.

## Creating variables: `var` and `:=`

**What it is for:** keeping a value you use again later, for example a product price or a stock count.

```go
var nama string = "Kopi"
var harga = 25000
stok := 10
var a, b = 1, 2
x, y := "kiri", "kanan"

stok = stok - 3
fmt.Println(nama, harga, stok)
fmt.Println(a, b, x, y)
```

Output:

```
Kopi 25000 7
1 2 kiri kanan
```

| Way | When to use it |
| --- | --- |
| `var nama string = "Kopi"` | type written out in full; rare, because Go can guess it |
| `var harga = 25000` | Go guesses the type from the value (`int`) |
| `stok := 10` | the most common way, **only works inside a function** |
| `var total int` | no starting value yet, so it holds the "zero value" (see below) |

`:=` means "create a new variable". To change the value of a variable that already exists, use just `=`, like `stok = stok - 3`.

Writing `:=` twice for the same name is rejected:

```go
stok := 10
stok := 20
```

```
./main.go:7:7: no new variables on left side of :=
```

A common exception: you can use `:=` again if **at least one** variable on the left is new. That's why this pattern is allowed:

```go
a, err := langkahSatu()
b, err := langkahDua()   // b is new, err is reused
```

## Zero value

**What it is for:** knowing what an unset variable holds, so you're not surprised when a struct field or function result is `0` or `""`.

In Go, a variable created without a starting value is never "random". It always holds the **zero value** for its type:

```go
var i int
var f float64
var s string
var ok bool
var p *int
var list []string
var m map[string]int

fmt.Println(i, f, ok, p, list, m)
fmt.Printf("%q\n", s)
fmt.Println(list == nil, m == nil)
```

Output:

```
0 0 false <nil> [] map[]
""
true true
```

| Type | Zero value |
| --- | --- |
| numbers (`int`, `float64`, …) | `0` |
| `string` | `""` (empty text) |
| `bool` | `false` |
| pointer, slice, map, channel, function, interface | `nil` |
| struct | each field holds its own zero value |

`nil` means "not pointing at anything yet". `nil` pointers are covered in [What & and * Mean](#pointer--arti), `nil` slices and maps in [Arrays, Slices & Maps](#dasar-go--slice-map).

## Basic types

**What it is for:** picking the right type for each piece of data: price and stock `int`, name `string`, active status `bool`, rating `float64`.

| Type | Holds | Example |
| --- | --- | --- |
| `int` | whole number (64-bit on modern computers) | `25000`, `-3` |
| `int8`, `int16`, `int32`, `int64` | whole number with a fixed size | `int64(9000000000)` |
| `uint`, `uint8`, … | whole number with no minus | `uint(7)` |
| `float64` | decimal number | `4.5`, `0.1` |
| `string` | text | `"Kopi"` |
| `bool` | true / false | `true`, `false` |
| `byte` | same as `uint8`, one byte | `'A'` as a byte |
| `rune` | same as `int32`, one Unicode character | `'é'` |

For everyday work, `int`, `float64`, `string`, and `bool` are enough. Sized types (`int64`, `int32`) usually show up because a library or database asks for them.

### Number operations

```go
fmt.Println(7 / 2)
fmt.Println(7.0 / 2)
fmt.Println(7 % 2)

var total int = 10
total += 5
total++
fmt.Println(total)

var kecil int8 = 127
kecil++
fmt.Println(kecil)

a, b := 0.1, 0.2
fmt.Println(a + b)
```

Output:

```
3
3.5
1
16
-128
0.30000000000000004
```

- `7 / 2` between two `int`s gives `3`: the decimal part is dropped, not rounded.
- `%` is the remainder.
- `+=`, `-=`, `++`, `--` are short for `total = total + 5` and `total = total + 1`.
- `int8` only fits up to 127. Add 1, and the value "wraps around" to -128 with no error. Use plain `int` so this doesn't happen.
- `float64` can't store `0.1` exactly. That's why **money is stored as `int`** (in rupiah or cents), not `float64`.

## Changing types (conversion)

**What it is for:** working out a total from a quantity (`int`) times a decimal price (`float64`), or passing an `int` to a library that asks for `int64`.

Go never changes types quietly. Mixing `int` and `float64` is rejected:

```go
jumlah := 3
harga := 2.5
fmt.Println(jumlah * harga)
```

```
./main.go:8:14: invalid operation: jumlah * harga (mismatched types int and float64)
```

Change the type yourself by writing `Type(value)`:

```go
jumlah := 3
harga := 2.5
total := float64(jumlah) * harga
fmt.Println(total)

nilai := 3.9
fmt.Println(int(nilai))

var besar int64 = 300
fmt.Println(int8(besar))
```

Output:

```
7.5
3
44
```

- `int(3.9)` becomes `3`: the decimal part is **cut off**, not rounded.
- `int8(300)` becomes `44` because 300 doesn't fit in `int8`. Converting to a smaller type can break a number with no error.

## Text to number and back: `strconv`

**What it is for:** everything that comes from outside the program is text: the URL path `/products/42`, the query `?page=2`, a config file, terminal input. `strconv` turns it into a number, and it can fail if the text is not a number.

```go
n, err := strconv.Atoi("42")
fmt.Println(n+1, err)

n, err = strconv.Atoi("abc")
fmt.Println(n, err)

s := strconv.Itoa(42)
fmt.Println(s + "1")

f, err := strconv.ParseFloat("2.5", 64)
fmt.Println(f, err)

b, err := strconv.ParseBool("true")
fmt.Println(b, err)

id, err := strconv.ParseInt("9000000000", 10, 64)
fmt.Println(id, err)

fmt.Println(string(rune(65)), strconv.Itoa(65))
```

Output:

```
43 <nil>
0 strconv.Atoi: parsing "abc": invalid syntax
421
2.5 <nil>
true <nil>
9000000000 <nil>
A 65
```

| Function | From → to |
| --- | --- |
| `strconv.Atoi(s)` | string → `int`, plus `error` |
| `strconv.Itoa(n)` | `int` → string |
| `strconv.ParseFloat(s, 64)` | string → `float64`, plus `error` |
| `strconv.ParseBool(s)` | `"true"`, `"false"`, `"1"`, `"0"` → `bool`, plus `error` |
| `strconv.ParseInt(s, 10, 64)` | base-10 string → `int64`, plus `error` |

A function that can fail returns **two values**: the result and `err`. If it works, `err` is `nil`. This pattern is everywhere in Go and is covered in [Functions](#dasar-go--fungsi) and [Errors](#dasar-go--error).

Trap: `string(65)` gives the letter `"A"` (character number 65), **not** the text `"65"`. To turn a number into text, always use `strconv.Itoa`.

Used later in Gin to turn `c.Param("id")` into a number: [Gin Request](#gin--request).

## Constants: `const` and `iota`

**What it is for:** values that must not change while the program runs: the app name, a maximum item limit, the list of order statuses.

```go
const AppName = "Toko"
const MaxItem = 100

type Status int

const (
	Draft Status = iota
	Aktif
	Arsip
)

const (
	_  = iota
	KB = 1 << (10 * iota)
	MB
)

func main() {
	fmt.Println(AppName, MaxItem)
	fmt.Println(Draft, Aktif, Arsip)
	fmt.Println(KB, MB)

	var s Status = Aktif
	fmt.Println(s == Aktif)
}
```

Output:

```
Toko 100
0 1 2
1024 1048576
true
```

- A `const` can't be changed. Writing `MaxItem = 200` is rejected at compile time.
- `iota` is an automatic counter inside one `const (...)` block: it starts at 0 and goes up by 1 each line. A line with no value repeats the formula of the line above.
- `type Status int` creates a new type called `Status`. With your own type, a function can ask for a `Status`, not just any `int`.
- `_` is a "throwaway name": the value `iota = 0` is skipped.

To make `Status` print as `aktif` instead of `1`, add a `String()` method. You'll see how in [Interfaces](#dasar-go--interface).

## Strings, bytes, and runes

**What it is for:** cutting, searching, and joining text: cleaning user input, checking a path prefix, building a query.

```go
s := "kopi"
fmt.Println(len(s), s[0], string(s[0]))

cafe := "café"
fmt.Println(len(cafe), len([]rune(cafe)))
for i, r := range cafe {
	fmt.Println(i, string(r))
}
```

Output:

```
4 107 k
5 4
0 c
1 a
2 f
3 é
```

- A string in Go is a sequence of **bytes**. `len(s)` counts bytes, not letters.
- `s[0]` is one byte (`107`, the code for the letter `k`), not a string.
- A letter like `é` uses 2 bytes. That's why `len("café")` = 5, while the number of letters (`rune`s) = 4.
- `for ... range` on a string goes one **rune** (one letter) at a time. The number on the left is the byte position, so it can jump.

For plain Indonesian text (no accented letters), the number of bytes and letters is the same. The difference only shows up for names with accents or emoji.

### The `strings` package

```go
fmt.Println(strings.ToUpper(s))
fmt.Println(strings.Contains("kopi susu", "susu"))
fmt.Println(strings.HasPrefix("/api/products", "/api"))
fmt.Println(strings.Split("a,b,c", ","))
fmt.Println(strings.Join([]string{"a", "b", "c"}, "-"))
fmt.Printf("%q\n", strings.TrimSpace("  halo  "))
fmt.Println(strings.ReplaceAll("a-b-c", "-", "_"))
```

Output:

```
KOPI
true
true
[a b c]
a-b-c
"halo"
a_b_c
```

### Joining text

```go
nama := "Kopi" + " " + "Susu"
fmt.Println(nama)

query := `SELECT *
FROM products`
fmt.Println(query)

var sb strings.Builder
for i := 1; i <= 3; i++ {
	fmt.Fprintf(&sb, "item%d;", i)
}
fmt.Println(sb.String())
```

Output:

```
Kopi Susu
SELECT *
FROM products
item1;item2;item3;
```

- `+` joins strings.
- Text between backticks (`` ` ``) is called a **raw string**: it can span several lines, and `\n` is not read as a new line. It's used for SQL, sample JSON, and **struct tags** (see [Structs & Methods](#dasar-go--struct-method)).
- A string can't be changed after it's created. To build long text inside a loop, use `strings.Builder` so you don't make a new string on every pass.

## Summary

| You want | Write |
| --- | --- |
| a new variable inside a function | `x := 10` |
| a variable with no starting value | `var x int` (holds `0`) |
| change the value | `x = 20` |
| change the type | `float64(x)`, `int(f)` |
| text → number | `n, err := strconv.Atoi(s)` |
| number → text | `strconv.Itoa(n)` |
| a fixed value | `const MaxItem = 100` |
| a list of statuses | `const ( Draft Status = iota; Aktif )` |

Next page: making decisions and loops in [Control Flow](#dasar-go--kontrol-alur).
