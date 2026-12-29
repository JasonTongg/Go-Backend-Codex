Why does a function return `*Product` for one item but `[]Product` (no `*`) for a list? Because **slices and maps already work like pointers**.

## A slice is a small note holding an address

A slice doesn't hold its data itself. A slice is just a **small note** that records three things: the address of the data, the length, and the capacity. The data lives somewhere else.

```
slice (small note, 24 bytes)
┌──────────────────────────┐
│ data address ────────────┼──► [ {1 Drinks} {2 Food} ... ]  ← the real data
│ length: 2                │
│ capacity: 2              │
└──────────────────────────┘
```

The proof:

```go
type Category struct {
	ID   int64
	Name string
}

small := []Category{{1, "Drinks"}}
big := make([]Category, 10000)
fmt.Println(unsafe.Sizeof(small), unsafe.Sizeof(big))  // 24 24
```

A slice with 1 item and a slice with 10,000 items are **both 24 bytes**. When a slice is passed or returned, only that small note is copied, not the data.

## Changing a slice's items in a function: no `&` needed

The copied note still carries the same data address, so the function can change the items directly:

```go
func rename(cs []Category) {
	cs[0].Name = "CHANGED"
}

rename(small)
fmt.Println(small[0].Name)  // CHANGED
```

## A slice can already be `nil`

An unfilled slice is `nil` with length 0. For a list, "no data" is just an empty slice:

```go
var empty []Category
fmt.Println(empty == nil, len(empty))  // true 0
```

The two reasons to use a pointer for a struct, being able to be `nil` and not copying all the data, **are already covered by slices**. That's why `*[]Category` is almost never used.

## The trap: `append` inside a function

Changing a slice's **items** is visible to the caller. But `append` can make a new note with a new length, and that new note only exists inside the function:

```go
func addWrong(cs []Category, c Category) {
	cs = append(cs, c)          // only changes the copied note
}

func add(cs []Category, c Category) []Category {
	return append(cs, c)        // return the new note
}

func addPointer(cs *[]Category, c Category) {
	*cs = append(*cs, c)        // replace the caller's note
}

list := []Category{{1, "Drinks"}}
addWrong(list, Category{2, "Food"})
fmt.Println(len(list))
list = add(list, Category{2, "Food"})
fmt.Println(len(list))
addPointer(&list, Category{3, "Snacks"})
fmt.Println(len(list))
```

Output:

```
1
2
3
```

- `addWrong`: `list` stays at length 1. The new note from `append` is lost when the function ends.
- `add`: the new note is returned and stored back in `list`. This is the most common way, and it's how `append` itself works.
- `addPointer`: the function gets the address of the note, so it can replace the caller's note. This is one of the few cases where `*[]T` is used.

```anim
{
  "title": "append inside a function: the new note is lost unless it is returned",
  "layout": "flow",
  "nodes": [
    {"id": "salah", "label": "`addWrong`"},
    {"id": "list", "label": "`list`", "sub": "length 1"},
    {"id": "tambah", "label": "`add`"}
  ],
  "edges": [
    {"from": "list", "to": "salah", "label": "copied note"},
    {"from": "list", "to": "tambah", "label": "copied note"},
    {"from": "tambah", "to": "list", "label": "new note"}
  ],
  "steps": [
    {"nodes": ["list"], "text": "`list` holds 1 item, so its length is 1."},
    {"nodes": ["salah"], "edges": ["list>salah"], "token": {"edge": "list>salah", "label": "note"}, "text": "`addWrong(list, ...)`: the function gets a copy of the note."},
    {"nodes": ["salah"], "text": "`append` makes a new note with a new length, but that note only exists inside the function."},
    {"nodes": ["list"], "text": "The function ends and the new note is lost: `len(list)` stays 1."},
    {"nodes": ["tambah"], "edges": ["list>tambah"], "token": {"edge": "list>tambah", "label": "note"}, "text": "`add(list, ...)` also gets a copy of the note, then calls `append`."},
    {"nodes": ["list"], "edges": ["tambah>list"], "token": {"edge": "tambah>list", "label": "new note"}, "text": "The new note is returned and stored back in `list`: `len(list)` becomes 2."}
  ]
}
```

## Maps work the same way

A map also holds an address to its data, so changes inside a function are visible outside without `&`:

```go
func changeMap(m map[string]int) {
	m["coffee"] = 99
}

stock := map[string]int{"coffee": 10}
changeMap(stock)
fmt.Println(stock["coffee"])  // 99
```

## In short

| Type | Use `*`? | Why |
| --- | --- | --- |
| struct (`Product`) | often | so it can be `nil`, be shared, or be changed by another function |
| slice (`[]Category`) | rarely | already holds the data address and can already be `nil` |
| map (`map[string]int`) | almost never | already holds the data address |

The exception for slices: if a function must **replace the note itself** (its length or data address), for example because of `append`, return the new slice or take a `*[]T`.
