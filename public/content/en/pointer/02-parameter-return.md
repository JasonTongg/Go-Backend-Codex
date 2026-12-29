This page answers a question that often comes up after learning `&` and `*`: *"If I send an address with `&`, and open it with `*`, why do parameters and return types say `*Product`?"*

To keep things clear, this page only uses the word **address**.

## Hold on to one rule

**`*Product` written where a type goes means "the address of a Product".** It doesn't mean "open the locker".

`*` has two meanings, depending on where it's written:

| Where `*` is written | Meaning |
| --- | --- |
| in a **type** (parameter, return, `var`) | "this holds an address" |
| before a **variable** in code (`*p`) | "open that address and get what's inside" |

Both meanings in code:

```go
coffee := Product{Name: "Coffee", Price: 25000}

var p *Product = &coffee  // * in a var type: p holds the address of a Product
value := *p               // * before a variable: open the address, get the value
fmt.Println(value.Name)   // Coffee
```

So:

- `p *Product` means: `p` holds the **address** of a Product.
- `func find(...) *Product` means: this function returns the **address** of a Product.
- `&coffee` means: **take the address** of `coffee`.

## Example 1: sending an address INTO a function

```go
func raisePrice(p *Product) {
	p.Price = 30000
}

coffee := Product{Name: "Coffee", Price: 25000}
raisePrice(&coffee)
```

Step by step:

1. `coffee` is created with price 25000.
2. `&coffee` takes the address of `coffee`.
3. That address is passed to the function and stored in `p`. That's why `p`'s type is written `*Product`: "address of a Product".
4. `p.Price = 30000` means: go to that address and change the price.
5. Since that address belongs to `coffee`, the original `coffee` price becomes 30000.

The sender and the receiver write different things because they play different roles:

```anim
{
  "title": "raisePrice(&coffee): the address of coffee is sent to p",
  "layout": "flow",
  "nodes": [
    {"id": "kopi", "label": "`coffee`", "sub": "Price 25000"},
    {"id": "s", "label": "sender", "sub": "`raisePrice(&coffee)`"},
    {"id": "r", "label": "receiver", "sub": "`p *Product`"}
  ],
  "edges": [
    {"from": "kopi", "to": "s", "label": "`&coffee`"},
    {"from": "s", "to": "r", "label": "address"},
    {"from": "r", "to": "kopi", "label": "`p.Price = 30000`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["kopi"], "text": "`coffee` is created with price 25000."},
    {"nodes": ["s"], "edges": ["kopi>s"], "token": {"edge": "kopi>s", "label": "&coffee"}, "text": "`&coffee` takes the address of `coffee`; on the sender side, `&coffee` is a value."},
    {"nodes": ["r"], "edges": ["s>r"], "token": {"edge": "s>r", "label": "address"}, "text": "That address is passed to the function and stored in `p`; that is why the type of `p` is written `*Product`: \"address of a Product\"."},
    {"nodes": ["r"], "text": "On the receiver side, `*Product` is a type: \"p holds a Product's address\"."},
    {"nodes": ["kopi"], "edges": ["r>kopi"], "token": {"edge": "r>kopi", "label": "30000"}, "text": "`p.Price = 30000` means: go to that address and change the price."},
    {"nodes": ["kopi"], "text": "Since that address belongs to `coffee`, the original `coffee` price becomes 30000."}
  ]
}
```

Go has no `&Product` type. The type for "address of a Product" is always written `*Product`. `&` is only used to **take** the address of a variable.

## Example 2: sending an address OUT of a function

```go
func find(id int) *Product {
	p := Product{Name: "Coffee", Price: 25000}
	return &p
}

result := find(42)
```

Step by step:

1. Inside `find`, `p` is created with price 25000.
2. `&p` takes the address of `p`.
3. That address is returned. That's why the return type is written `*Product`: "address of a Product".
4. Outside, `result` receives that address.
5. `result.Name` means: go to that address and look at the name.

```anim
{
  "title": "find(42) returns the address of p to result",
  "layout": "flow",
  "nodes": [
    {"id": "p", "label": "`p`", "sub": "inside `find`"},
    {"id": "ret", "label": "`return &p`", "sub": "`*Product`"},
    {"id": "hasil", "label": "`result`", "sub": "outside"}
  ],
  "edges": [
    {"from": "p", "to": "ret"},
    {"from": "ret", "to": "hasil", "label": "address"}
  ],
  "steps": [
    {"nodes": ["p"], "text": "Inside `find`, `p` is created with price 25000."},
    {"nodes": ["ret"], "edges": ["p>ret"], "text": "`&p` takes the address of `p`."},
    {"nodes": ["ret"], "text": "That address is returned; that is why the return type is written `*Product`: \"address of a Product\"."},
    {"nodes": ["hasil"], "edges": ["ret>hasil"], "token": {"edge": "ret>hasil", "label": "address of p"}, "text": "Outside, `result` receives that address."},
    {"nodes": ["hasil", "p"], "text": "`result.Name` means: go to that address and look at the name."},
    {"nodes": ["p"], "text": "Returning `&p` is safe: Go keeps the data alive as long as something still holds its address."}
  ]
}
```

In Go, returning the address of a local variable like `&p` is safe. Go keeps the data alive as long as something still holds its address.

## The proof: the addresses are identical

The program below prints the address at each step with `%p`:

```go
func raisePrice(p *Product) {
	fmt.Printf("p inside the function = %p\n", p)
	p.Price = 30000
}

func find(id int) *Product {
	p := Product{Name: "Coffee", Price: 25000}
	fmt.Printf("address of p inside find = %p\n", &p)
	return &p
}

coffee := Product{Name: "Coffee", Price: 25000}
fmt.Printf("address of coffee     = %p\n", &coffee)
raisePrice(&coffee)
fmt.Println("coffee price now      =", coffee.Price)

result := find(42)
fmt.Printf("result                   = %p\n", result)
fmt.Println(result.Name, result.Price)
```

Output:

```
address of coffee     = 0x15aef9bae048
p inside the function = 0x15aef9bae048
coffee price now      = 30000
address of p inside find = 0x15aef9d02000
result                   = 0x15aef9d02000
Coffee 25000
```

- **Example 1:** `p` inside the function holds **exactly the same** address as `coffee`. So changing `p.Price` changes `coffee`.
- **Example 2:** `result` holds **exactly the same** address as `p` inside `find`. So data created inside a function can be used outside through its address.

## So when is it "opened"?

When you use the result. With structs, Go opens the address for you:

```go
result := find(42)            // result is a *Product (an address)
fmt.Println(result.Name)      // Go opens the address for you → Coffee
fmt.Println((*result).Name)   // the same, written by hand → Coffee
```

## In short

| | In (parameter) | Out (return) |
| --- | --- | --- |
| Who writes `&` | the caller: `raisePrice(&coffee)` | the function: `return &p` |
| Who writes `*Product` | the function, in the parameter: `p *Product` | the function, in the return type: `) *Product` |
| What moves | the address of `coffee` | the address of `p` |

In both cases, `*Product` is just a **type label** meaning "this holds an address". The thing that actually takes an address is always `&`.
