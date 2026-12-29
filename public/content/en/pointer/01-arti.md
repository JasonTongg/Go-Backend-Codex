Pointers are the part of Go that confuses people most, especially the `&` and `*` symbols. This page explains them slowly, starting with plain numbers and no structs.

## Think of a locker

Every variable is stored in a **locker** in the computer's memory. Every locker has a **number**.

```go
x := 10
```

This means: there's a locker called `x`, and it holds `10`.

```
 locker number 0x184cfcd94008
┌──────┐
│  10  │  ← this is x
└──────┘
```

## `&` = "what's the locker number?"

```go
fmt.Println(x)   // what's inside the locker
fmt.Println(&x)  // the locker number
```

Output:

```
10
0x184cfcd94008
```

The locker number changes every time the program runs. That's normal.

- `x` = **what's inside**
- `&x` = **the locker number**

## `*` has 2 meanings

This is the most confusing part: `*` is used for two different things, depending on where it appears.

### Meaning 1: `*` before a **type** = "a note holding a locker number"

```go
var p *int
```

Read it as: *"`p` is a note for writing down the number of a locker that holds an int."*

`p` itself doesn't hold the number 10. `p` only holds a **locker number**.

```go
p = &x          // write x's locker number on note p
fmt.Println(p)  // 0x184cfcd94008
```

### Meaning 2: `*` before a **variable** = "open the locker"

```go
fmt.Println(*p)  // 10
```

Read it as: *"go to the locker whose number is written on `p`, and look inside."*

## Why it's useful: you can change what's in the locker

If you have the locker number, you can **replace what's inside**:

```go
*p = 20          // open locker p, put 20 inside
fmt.Println(x)   // 20  ← x changed too!
```

`x` changed because `p` points to **the same locker** as `x`.

All together:

```go
x := 10          // locker x holds 10
var p *int       // p = a note for a locker number
p = &x           // write x's locker number on note p
fmt.Println(*p)  // open the locker → 10
*p = 20          // open the locker, replace its content → 20
fmt.Println(x)   // 20
```

```anim
{
  "title": "p holds the locker number of x, then *p replaces what is inside",
  "layout": "flow",
  "nodes": [
    {"id": "p", "label": "`p`", "sub": "note with a locker number"},
    {"id": "x", "label": "`x`", "sub": "locker"}
  ],
  "edges": [
    {"from": "p", "to": "x", "label": "`&x`"}
  ],
  "steps": [
    {"nodes": ["x"], "text": "`x := 10`: locker `x` holds 10."},
    {"nodes": ["p"], "text": "`var p *int`: `p` is a note for a locker number."},
    {"nodes": ["p"], "edges": ["p>x"], "text": "`p = &x`: write the locker number of `x` on note `p`."},
    {"nodes": ["x"], "edges": ["p>x"], "token": {"edge": "p>x", "label": "open"}, "text": "`fmt.Println(*p)`: open the locker whose number is on `p`; it holds 10."},
    {"nodes": ["x"], "edges": ["p>x"], "token": {"edge": "p>x", "label": "20"}, "text": "`*p = 20`: open the locker and put 20 inside."},
    {"nodes": ["x"], "text": "`fmt.Println(x)` prints 20: `x` changed too, because `p` points to the same locker."}
  ]
}
```

## `*p` only works when `p` is a pointer

You can only "open a locker" if what you're holding is **a note with a locker number**. If you're holding the content itself, there's no locker to open.

```go
x := 10
fmt.Println(*x)  // ❌ x is an int, not a pointer
```

Go refuses right away, at compile time:

```
invalid operation: cannot indirect x (variable of type int)
```

"Cannot indirect" means "can't be opened like a pointer".

`&` and `*` undo each other:

| Variable of type | You can write | Result |
| --- | --- | --- |
| `int` (e.g. `x`) | `&x` | its locker number, of type `*int` |
| `*int` (e.g. `p`) | `*p` | its content, of type `int` |

## Why is `p := &x` a `*int` right away?

Because `:=` makes Go **guess the type from the value on the right**, as usual:

```go
a := 10        // right side is a whole number      → a is an int
b := "hello"   // right side is text                 → b is a string
p := &x        // right side is the locker number of an int → p is a *int
```

The rule never changes: **`&` of any type gives you `*` + that type**.

| `x` is a | `&x` is a |
| --- | --- |
| `int` | `*int` |
| `string` | `*string` |
| `Product` | `*Product` |

So `p := &x` is the same as writing the type out in full:

```go
var p *int = &x
```

To check a variable's type, print it with `%T`:

```go
q := &x
fmt.Printf("%T %T\n", x, q)

s := "hello"
coffee := Product{Name: "Coffee", Price: 25000}
fmt.Printf("%T %T\n", &s, &coffee)
```

Output:

```
int *int
*string *main.Product
```

## Pointers to structs: no need to write `*`

With structs, Go opens the locker for you when you access a field. These two are the same:

```go
pk := &coffee
fmt.Println(pk.Price, (*pk).Price)  // 25000 25000
```

That's why you rarely see `(*p).Price` in everyday code. Just write `p.Price`.

## The empty pointer: `nil`

A pointer that hasn't been given any locker number is `nil`, meaning "the note is still blank". If you try to open a locker from a blank note, the program stops immediately (*panic*):

```go
var p *int
fmt.Println(p)        // <nil>
fmt.Println(p == nil) // true
fmt.Println(*p)       // panic!
```

Output:

```
<nil>
true
panic: runtime error: invalid memory address or nil pointer dereference
```

This is one of the most common errors in Go. Usually a function returned `nil` (for example, data not found), and the result was used without checking. Always check `err` or `p == nil` before using a pointer.

## How to remember it

| You see | Read it as |
| --- | --- |
| `&x` | "x's locker number" |
| `*int`, `*Product` | "a note holding a locker number" (this is a **type**) |
| `*p` | "open locker p" |
| `nil` | "the note is still blank" |

When to use `&` and pointers in real code is explained on the next page.
