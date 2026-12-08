Should every function take and return pointers? **No.** It's the opposite: **by default, pass and return plain values (no pointer)**. Use a pointer only when there's a reason.

Many of Go's built-in functions don't use pointers at all:

```go
fmt.Println(strings.ToUpper("coffee"), strconv.Itoa(42))  // COFFEE 42
fmt.Printf("%T\n", time.Now())                            // time.Time
```

`strings.ToUpper` takes and returns a `string`. `time.Now()` returns a `time.Time`, not a `*time.Time`.

## When a PARAMETER should be a pointer

Use a pointer if one of these is true:

**1. The function needs to change or fill the caller's variable.**

```go
func raisePrice(p *Product) { p.Price = 30000 }
raisePrice(&coffee)
```

If the parameter is a `*Product` and you forget `&`, Go refuses at compile time:

```
cannot use coffee (variable of struct type Product) as *Product value in argument to raisePrice
```

Watch out for functions whose parameter type is `any`, like `fmt.Sscan`. The compiler **won't** warn you if you forget `&`. The error only shows up when the program runs:

```go
var age int
_, err := fmt.Sscan("25", age)
fmt.Println(age, err)
_, err = fmt.Sscan("25", &age)
fmt.Println(age, err)
```

Output:

```
0 type not a pointer: int
25 <nil>
```

**2. The object must be shared.** Like the warehouse on the previous page: every cashier must hold the same warehouse, not a copy. The same goes for objects that hold connections or other state.

Otherwise, pass a **plain value**: numbers, strings, bools, `time.Time`, `time.Duration`, slices, maps, or small structs that are only read.

```go
func total(price int, qty int) int      // all plain values
func printProduct(p Product)            // only reads, a copy is fine
func raisePrice(p *Product)             // changes it → pointer
```

## When a RETURN value should be a pointer

Use a pointer if one of these is true:

**1. A constructor for a shared object.**

```go
func NewWarehouse(stock int) *Warehouse {
	return &Warehouse{stock: stock}  // build the struct, then return its address
}
```

`&Warehouse{...}` means: build a new struct, then take its address right away. Whoever receives the result shares the same warehouse.

**2. The result might "not exist".** A pointer can be `nil`. A plain struct can't.

```go
func find(id int) (*Product, error) {
	if id != 42 {
		return nil, ErrNotFound
	}
	return &Product{Name: "Coffee", Price: 25000}, nil
}
```

Otherwise, return a **plain value**: `string`, `int`, `bool`, slices, maps, or small computed structs.

## Pointers have a risk: `nil`

A plain value is never `nil`. A pointer can be `nil`, and if you forget to check, the program panics:

```go
p, err := find(99)
if err != nil {
	fmt.Println("error:", err)
}
fmt.Println(p == nil)
fmt.Println(p.Name)   // p is nil → panic
```

Output:

```
error: product not found
true
panic: runtime error: invalid memory address or nil pointer dereference
```

The code prints the error but keeps using `p`. The right way: if `err != nil`, `return` right away and don't touch `p`. This risk is one reason not to use pointers everywhere.

## Be consistent with receivers

If a struct has methods with a pointer receiver, like `(w *Warehouse) Take(...)`, use that struct as a pointer everywhere. Store it as `*Warehouse`, pass it as `*Warehouse`, and return it as `*Warehouse`. Mixing copies and pointers of the same type easily causes bugs like out-of-sync stock.

## Quick guide

| Situation | Use |
| --- | --- |
| numbers, strings, bools, `time.Time`, `time.Duration` | plain value |
| slices and maps | plain value (see the next page) |
| small structs that are only read | plain value |
| the function must change or fill the caller's variable | pointer (`&x` when passing) |
| shared objects (holding state or connections) | pointer |
| a result that might be "not found" | pointer (can be `nil`) |

So the question isn't "pointer or not?" but **"is there a reason to use a pointer?"** If there isn't, use a plain value.
