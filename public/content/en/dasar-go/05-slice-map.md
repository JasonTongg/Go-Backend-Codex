A shop has more than one product. This page covers three ways to store many values: **arrays** (fixed length, rarely used directly), **slices** (lists that can grow, used most often), and **maps** (key → value pairs, like a dictionary).

## Array: fixed length

**What it is for:** data whose count is known and never changes, for example the 7 days of a week. In everyday code you almost always use slices, but slices are built on top of arrays, so you need to know what they look like.

```go
var nilai [3]int
nilai[0] = 90
fmt.Println(nilai, len(nilai))

hari := [...]string{"Sen", "Sel", "Rab"}
salin := hari
salin[0] = "Min"
fmt.Println(hari, salin)
```

Output:

```
[90 0 0] 3
[Sen Sel Rab] [Min Sel Rab]
```

- `[3]int` means exactly 3 `int`s. The length is part of the type: `[3]int` and `[4]int` are different types.
- `[...]` lets Go count the length from the values.
- Indexes start at 0.
- `salin := hari` **copies all the values**. Changing `salin` does not change `hari`.

## Slice: a list that can grow

**What it is for:** almost every list in a program: products in a cart, database query results, lines of a file, a list of validation errors.

```go
menu := []string{"kopi", "teh"}
fmt.Println(menu, len(menu))

menu = append(menu, "susu")
menu = append(menu, "jus", "air")
fmt.Println(menu, len(menu))

menu[0] = "kopi susu"
fmt.Println(menu[0], menu[len(menu)-1])

var kosong []int
fmt.Println(kosong, len(kosong), kosong == nil)
kosong = append(kosong, 1)
fmt.Println(kosong)
```

Output:

```
[kopi teh] 2
[kopi teh susu jus air] 5
kopi susu air
[] 0 true
[1]
```

- `[]string` (no number inside the brackets) is a slice.
- `append` adds values at the end and **returns a new slice**. Always write `menu = append(menu, ...)`. If you don't store the result, the added values are lost.
- The last value: `menu[len(menu)-1]`.
- A slice that hasn't been filled is `nil`, but it's still safe to use: `len` is 0, `range` doesn't loop, and `append` works right away.

Reading an index that is out of range stops the program (panic):

```go
menu := []string{"kopi", "teh"}
fmt.Println(menu[5])
```

```
panic: runtime error: index out of range [5] with length 2
```

After that line, Go prints a *stack trace*: the list of functions that were running, with the file name and line number that caused it. Always check `len` before reading an index from data that comes from outside.

### `make`, `len`, and `cap`

**What it is for:** preparing a slice with a starting size, for example when you already know you'll store 100 results, so `append` doesn't have to move the data many times.

```go
a := make([]int, 3)
fmt.Println(a, len(a), cap(a))

b := make([]int, 0, 10)
fmt.Println(b, len(b), cap(b))

for i := 1; i <= 3; i++ {
	b = append(b, i*10)
}
fmt.Println(b, len(b), cap(b))
```

Output:

```
[0 0 0] 3 3
[] 0 10
[10 20 30] 3 10
```

- `len` = how many values there are now.
- `cap` (capacity) = how many slots are already prepared in the array behind it.
- `make([]int, 3)` creates 3 values set to zero. `make([]int, 0, 10)` creates an empty slice with 10 slots ready to use.

When the slots run out, `append` creates a new, bigger array and moves the values into it:

```go
var s []int
lastCap := -1
for i := 0; i < 20; i++ {
	s = append(s, i)
	if cap(s) != lastCap {
		fmt.Printf("len=%d cap=%d\n", len(s), cap(s))
		lastCap = cap(s)
	}
}
```

Output (Go 1.26):

```
len=1 cap=4
len=5 cap=8
len=9 cap=16
len=17 cap=32
```

The exact numbers may differ in other Go versions. What matters: the capacity grows by doubling, so `append` stays fast, and every time it moves, the slice points to a **new** array.

### Slicing a slice: `s[a:b]`

**What it is for:** taking part of a list, for example page 2 of search results (pagination) or everything except the first item.

```go
angka := []int{10, 20, 30, 40, 50}
fmt.Println(angka[1:3])
fmt.Println(angka[:2])
fmt.Println(angka[3:])

bagian := angka[1:3]
bagian[0] = 99
fmt.Println(angka)

salinan := make([]int, len(angka))
n := copy(salinan, angka)
salinan[0] = 1
fmt.Println(n, angka, salinan)
```

Output:

```
[20 30]
[10 20]
[40 50]
[10 99 30 40 50]
5 [10 99 30 40 50] [1 99 30 40 50]
```

- `s[a:b]` takes index `a` up to **before** `b`. `s[:2]` starts from the beginning, `s[3:]` goes to the end.
- A slice of a slice **shares the same array** as the original. Changing `bagian[0]` also changes `angka[1]`.
- For a truly separate copy, use `copy` into a new slice.

Why slices share their values, and the `append` trap inside functions, are explained with pictures in [Pointer: Slices & Maps](#pointer--slice-map).

### The `slices` package

**What it is for:** common work on slices without writing your own loop: check for a value, find its position, sort, delete, insert.

```go
harga := []int{30, 10, 20}
fmt.Println(slices.Contains(harga, 20))
fmt.Println(slices.Index(harga, 10))
fmt.Println(slices.Max(harga))

slices.Sort(harga)
fmt.Println(harga)

nama := []string{"teh", "Kopi", "air"}
slices.Sort(nama)
fmt.Println(nama)
```

Output:

```
true
1
30
[10 20 30]
[Kopi air teh]
```

```go
menu := []string{"kopi", "teh", "susu", "jus"}
menu = slices.Delete(menu, 1, 2)
fmt.Println(menu)

menu = slices.Insert(menu, 1, "teh tarik")
fmt.Println(menu)
```

Output:

```
[kopi susu jus]
[kopi teh tarik susu jus]
```

- `slices.Index` returns `-1` if the value is not found.
- `slices.Sort` sorts strings byte by byte, so uppercase letters (`Kopi`) come before lowercase ones.
- `slices.Delete(s, i, j)` deletes index `i` up to before `j`. Store the result, just like with `append`.

## Map: key → value

**What it is for:** finding data quickly by a key: stock per product name, a product cache per ID, counting how many times a word appears, HTTP headers.

```go
stok := map[string]int{
	"kopi": 10,
	"teh":  0,
}
stok["susu"] = 7
stok["kopi"] = 12
fmt.Println(stok["kopi"], len(stok))

fmt.Println(stok["jus"])
```

Output:

```
12 3
0
```

- `map[string]int` means the key is a `string` and the value is an `int`.
- `stok["susu"] = 7` adds a new key; `stok["kopi"] = 12` replaces the old value.
- Reading a key that **doesn't exist** is not an error. You get the zero value, here `0`.

### `v, ok :=`: telling "missing" apart from "zero"

The stock of teh really is `0`, and the stock of jus also reads as `0` because it doesn't exist. To tell them apart, take the second value:

```go
if n, ok := stok["teh"]; ok {
	fmt.Println("teh ada, stok", n)
}
if _, ok := stok["jus"]; !ok {
	fmt.Println("jus tidak dijual")
}
```

Output:

```
teh ada, stok 0
jus tidak dijual
```

`ok` is `true` if the key is in the map. The same `v, ok :=` pattern is used again for type assertions in [Interfaces](#dasar-go--interface) and for reading channels in [Goroutines & Channels](#dasar-go--goroutine-channel).

### Deleting and sorting

```go
delete(stok, "teh")
delete(stok, "tidak-ada")
fmt.Println(stok)

for _, k := range slices.Sorted(maps.Keys(stok)) {
	fmt.Println(k, stok[k])
}

harga := make(map[string]int)
harga["kopi"] = 25000
fmt.Println(harga)
```

Output:

```
map[kopi:12 susu:7]
kopi 12
susu 7
map[kopi:25000]
```

- `delete(m, key)` deletes a key. Deleting a key that doesn't exist is not an error.
- `fmt.Println` prints a map with sorted keys, but `for range` over a map goes in **random** order (see [Control Flow](#dasar-go--kontrol-alur)). For a fixed order: `slices.Sorted(maps.Keys(m))`.
- `make(map[string]int)` and `map[string]int{}` both create an empty map that's ready to fill.

### A `nil` map: you can read it, but not write to it

```go
var stok map[string]int
fmt.Println(stok["kopi"], len(stok))
stok["kopi"] = 10
```

Output:

```
0 0
panic: assignment to entry in nil map
```

A map declared with `var` and no value is `nil`. Reading it is safe, but writing to it causes a panic. Always create it with `make(...)` or `map[...]...{}` before filling it. This often happens with a map field inside a struct that you forgot to create.

### Everyday patterns: counting and grouping

```go
teks := "kopi teh kopi susu kopi teh"
jumlah := map[string]int{}
for _, kata := range strings.Fields(teks) {
	jumlah[kata]++
}
fmt.Println(jumlah)

kategori := map[string][]string{}
kategori["minuman"] = append(kategori["minuman"], "kopi")
kategori["minuman"] = append(kategori["minuman"], "teh")
kategori["makanan"] = append(kategori["makanan"], "roti")
fmt.Println(kategori)
```

Output:

```
map[kopi:3 susu:1 teh:2]
map[makanan:[roti] minuman:[kopi teh]]
```

- `jumlah[kata]++` is safe even if the key doesn't exist yet, because its starting value is `0`.
- `append` to `kategori["minuman"]` is safe even if it doesn't exist yet, because its starting value is a `nil` slice.

Passing a slice or map to a function does **not** need `&`. The reason is in [Pointer: Slices & Maps](#pointer--slice-map).

## Summary

| You want | Write |
| --- | --- |
| a new slice | `s := []string{"a", "b"}` or `make([]T, 0, n)` |
| add a value | `s = append(s, x)` |
| number of values | `len(s)` |
| slice it | `s[1:3]`, `s[:2]`, `s[2:]` (shares values) |
| a separate copy | `copy(baru, s)` or `slices.Clone(s)` |
| check for a value, sort | `slices.Contains`, `slices.Sort` |
| a new map | `m := map[string]int{}` or `make(map[string]int)` |
| get + check it exists | `v, ok := m[k]` |
| delete a key | `delete(m, k)` |
| sorted keys | `slices.Sorted(maps.Keys(m))` |

Next page: grouping the data of one product into one type with [Structs & Methods](#dasar-go--struct-method).
