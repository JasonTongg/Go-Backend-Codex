A store program needs to make decisions ("is it out of stock or not?") and repeat work ("add up the total of every item in the cart"). Go has only three tools for this: `if`, `for`, and `switch`.

## `if`, `else if`, `else`

**What it is for:** running code only when a condition is met: reject an order when stock runs out, give a discount when the total is over 100 thousand, send an error when the input is empty.

```go
stok := 3
if stok == 0 {
	fmt.Println("habis")
} else if stok < 5 {
	fmt.Println("hampir habis")
} else {
	fmt.Println("tersedia")
}
```

Output:

```
hampir habis
```

- The condition doesn't use parentheses, but curly braces `{ }` are required, even when the body is one line.
- Conditions are checked from the top. As soon as one is true, the rest are skipped.

```anim
{
  "title": "if / else if / else with stok = 3: the first true condition wins",
  "layout": "graph",
  "nodes": [
    {"id": "in", "label": "`stok := 3`"},
    {"id": "nol", "label": "`stok == 0`?", "kind": "decision"},
    {"id": "habis", "label": "habis", "kind": "end"},
    {"id": "lima", "label": "`stok < 5`?", "kind": "decision"},
    {"id": "hampir", "label": "hampir habis", "kind": "end"},
    {"id": "ada", "label": "tersedia", "kind": "end"}
  ],
  "edges": [
    {"from": "in", "to": "nol"},
    {"from": "nol", "to": "habis", "label": "yes", "beside": true},
    {"from": "nol", "to": "lima", "label": "no"},
    {"from": "lima", "to": "hampir", "label": "yes", "beside": true},
    {"from": "lima", "to": "ada", "label": "no (else)"}
  ],
  "steps": [
    {"nodes": ["in"], "text": "The value of `stok` is 3."},
    {"nodes": ["nol"], "edges": ["in>nol"], "text": "First condition: `stok == 0`? No, because 3 is not 0."},
    {"nodes": ["lima"], "edges": ["nol>lima"], "text": "On to `else if`: `stok < 5`? Yes."},
    {"nodes": ["hampir"], "edges": ["lima>hampir"], "text": "This block runs and prints hampir habis."},
    {"nodes": ["ada"], "text": "The `else` block is skipped, because a condition above it was already true."}
  ]
}
```

### Combining conditions: `&&`, `||`, `!`

```go
umur, punyaKTP := 20, true
if umur >= 17 && punyaKTP {
	fmt.Println("boleh daftar")
}
if !punyaKTP || umur < 17 {
	fmt.Println("tidak boleh")
}
```

Output:

```
boleh daftar
```

| Write | Meaning |
| --- | --- |
| `a && b` | and: true if both are true |
| `a \|\| b` | or: true if either one is true |
| `!a` | not: flips `true` to `false` |
| `==`, `!=`, `<`, `<=`, `>`, `>=` | equal, not equal, and comparisons |

### `if` with a starting statement

**What it is for:** the most common pattern in Go code: call a function, then check its error right away, in one `if` line.

An `if` can start with one statement, separated by a semicolon, before its condition:

```go
for _, input := range []string{"5", "lima"} {
	if n, err := strconv.Atoi(input); err != nil {
		fmt.Println("bukan angka:", err)
	} else {
		fmt.Println("angka:", n*2)
	}
}
```

Output:

```
angka: 10
bukan angka: strconv.Atoi: parsing "lima": invalid syntax
```

Variables created in the starting statement (`n` and `err`) only live inside the `if` and its `else`. Using them outside is rejected:

```go
if n, err := strconv.Atoi("5"); err == nil {
	fmt.Println(n)
}
fmt.Println(n)
```

```
./main.go:12:14: undefined: n
```

This is on purpose: the `err` from one step doesn't "leak" and get mixed up with the next step. The form you'll see often:

```go
if err := simpan(p); err != nil {
	return err
}
```

If you still need the result after the `if`, create the variable on its own line:

```go
n, err := strconv.Atoi(input)
if err != nil {
	return err
}
fmt.Println(n) // n can still be used here
```

## `for`: the only loop

**What it is for:** repeating work: adding up the prices of all items, retrying a database connection, processing each line of a file.

Go has no `while` or `do-while`. Everything is written with `for`:

```go
for i := 0; i < 3; i++ {
	fmt.Print(i, " ")
}
fmt.Println()

n := 1
for n < 100 {
	n *= 2
}
fmt.Println(n)

percobaan := 0
for {
	percobaan++
	if percobaan == 3 {
		break
	}
}
fmt.Println("berhenti di percobaan", percobaan)

for i := 1; i <= 6; i++ {
	if i%2 == 0 {
		continue
	}
	fmt.Print(i, " ")
}
fmt.Println()
```

Output:

```
0 1 2 
128
berhenti di percobaan 3
1 3 5 
```

| Form | Like | Used for |
| --- | --- | --- |
| `for i := 0; i < 3; i++ { }` | classic for | repeating a set number of times |
| `for n < 100 { }` | `while` | repeating while a condition is true |
| `for { }` | endless loop | servers, workers, retries; leave with `break` or `return` |
| `for i := range 3 { }` | shorter classic for | `i` = 0, 1, 2 |
| `for i, v := range daftar { }` | foreach | each item of a slice, map, string, or channel |

- `break` leaves the loop.
- `continue` jumps to the next pass.

### `range`: each item of a list

```go
menu := []string{"kopi", "teh", "susu"}
for i, item := range menu {
	fmt.Println(i, item)
}
for _, item := range menu {
	fmt.Print(item, " ")
}
fmt.Println()

for i := range 3 {
	fmt.Print(i, " ")
}
fmt.Println()
```

Output:

```
0 kopi
1 teh
2 susu
kopi teh susu 
0 1 2 
```

- `range` gives two values: the position (index) and the item.
- If you don't use the index, write `_`. The compiler rejects a variable that is created but not used.
- `range 3` (a number) is available since Go 1.22.

### `range` over a map is always in random order

**What it is for:** avoiding the "JSON order keeps changing" bug, or tests that sometimes pass and sometimes fail.

```go
stok := map[string]int{"kopi": 10, "teh": 5, "susu": 0, "gula": 7}
for run := 1; run <= 3; run++ {
	for nama := range stok {
		fmt.Print(nama, " ")
	}
	fmt.Println()
}
```

Output (three passes in a single run):

```
kopi teh susu gula 
susu gula kopi teh 
kopi teh susu gula 
```

Go shuffles map order on purpose. If order matters, sort the keys first. You'll see how in [Arrays, Slices & Maps](#dasar-go--slice-map).

### Leaving nested loops: labels

```go
rak := [][]string{{"teh", "kopi"}, {"susu", "gula"}}
cari:
	for i, baris := range rak {
		for j, item := range baris {
			if item == "susu" {
				fmt.Println("ketemu di", i, j)
				break cari
			}
		}
	}
```

Output:

```
ketemu di 1 0
```

A plain `break` only leaves the innermost loop. `break cari` leaves the loop with the label `cari:`. It's rarely used, but handy when searching nested data.

## `switch`

**What it is for:** picking one of many options neatly: an action per HTTP method, an order status, an error code turned into an HTTP status.

```go
for _, method := range []string{"GET", "DELETE", "PATCH"} {
	switch method {
	case "GET":
		fmt.Println(method, "→ baca data")
	case "POST", "PUT":
		fmt.Println(method, "→ simpan data")
	case "DELETE":
		fmt.Println(method, "→ hapus data")
	default:
		fmt.Println(method, "→ tidak dikenal")
	}
}
```

Output:

```
GET → baca data
DELETE → hapus data
PATCH → tidak dikenal
```

- One `case` can hold several values: `case "POST", "PUT":`.
- Once one `case` matches, the `switch` is **done**. You don't need `break` like in other languages.
- `default` runs when nothing matches.

### `switch` with no value: a replacement for chained `if`s

```go
for _, nilai := range []int{95, 72, 40} {
	switch {
	case nilai >= 90:
		fmt.Println(nilai, "A")
	case nilai >= 70:
		fmt.Println(nilai, "B")
	default:
		fmt.Println(nilai, "C")
	}
}
```

Output:

```
95 A
72 B
40 C
```

A `switch` with no value is the same as `switch true`: each `case` is a condition, and the first true one runs. This form is easier to read than a long `if ... else if ...`. The same pattern is used in Gin's error middleware to pick an HTTP status: [Gin Error Handling](#gin--error-handling).

### `fallthrough`

```go
switch n := 1; n {
case 1:
	fmt.Println("satu")
	fallthrough
case 2:
	fmt.Println("dua")
case 3:
	fmt.Println("tiga")
}
```

Output:

```
satu
dua
```

`fallthrough` forces the code to continue into the next `case` body **without** checking its condition. It's almost never used; just know what it means if you see it.

A `switch` can also check the **type** of a value (`switch v := x.(type)`). That form is covered in [Interfaces](#dasar-go--interface).

## Summary

| You want | Write |
| --- | --- |
| check a condition | `if stok == 0 { } else if stok < 5 { } else { }` |
| call, then check the error | `if err := f(); err != nil { return err }` |
| repeat n times | `for i := range n { }` or `for i := 0; i < n; i++ { }` |
| repeat while a condition is true | `for syarat { }` |
| repeat forever | `for { ... break }` |
| each item of a list | `for i, v := range daftar { }` |
| pick from many values | `switch x { case a, b: ... default: ... }` |
| pick from many conditions | `switch { case x > 90: ... }` |

Next page: wrapping code into [Functions](#dasar-go--fungsi).
