Why do we need pointers? The answer is one thing about Go: **every time you pass or store a value, what moves is a copy (a photocopy), not the original.**

## Functions receive a copy

```go
type Product struct {
	Name  string
	Price int
}

func raisePriceCopy(p Product) {   // receives a copy
	p.Price = 30000
}

func raisePrice(p *Product) {      // receives the address
	p.Price = 30000
}

coffee := Product{Name: "Coffee", Price: 25000}

raisePriceCopy(coffee)
fmt.Println(coffee.Price)

raisePrice(&coffee)
fmt.Println(coffee.Price)
```

Output:

```
25000
30000
```

- **Without a pointer:** the function changes the photocopy. The original `coffee` price stays 25000.
- **With a pointer:** the function gets the address, so it changes the original `coffee`.

```anim
{
  "title": "Copy vs address: only raisePrice changes the original coffee",
  "layout": "flow",
  "nodes": [
    {"id": "cp", "label": "`raisePriceCopy`", "sub": "receives a copy"},
    {"id": "kopi", "label": "`coffee`", "sub": "Price 25000"},
    {"id": "pt", "label": "`raisePrice`", "sub": "receives the address"}
  ],
  "edges": [
    {"from": "kopi", "to": "cp", "label": "copy"},
    {"from": "kopi", "to": "pt", "label": "`&coffee`"}
  ],
  "steps": [
    {"nodes": ["kopi"], "text": "`coffee` is created with `Price: 25000`."},
    {"nodes": ["cp"], "edges": ["kopi>cp"], "token": {"edge": "kopi>cp", "label": "photocopy"}, "text": "`raisePriceCopy(coffee)`: what moves is a copy (a photocopy), not the original."},
    {"nodes": ["cp"], "text": "The function changes the photocopy: `p.Price = 30000`."},
    {"nodes": ["kopi"], "text": "The original `coffee` price stays 25000, so the first output is `25000`."},
    {"nodes": ["pt"], "edges": ["kopi>pt"], "token": {"edge": "kopi>pt", "label": "address"}, "text": "`raisePrice(&coffee)`: the function gets the address."},
    {"nodes": ["pt", "kopi"], "text": "It changes the original `coffee`, so the second output is `30000`."}
  ]
}
```

## Methods receive a copy too

The same rule applies to methods. A receiver without `*` gets a copy of the struct.

```go
type Counter struct {
	n int
}

func (c Counter) AddCopy() { c.n++ }  // copy receiver
func (c *Counter) Add()    { c.n++ }  // pointer receiver

var c Counter
c.AddCopy()
c.AddCopy()
fmt.Println(c.n)

c.Add()
c.Add()
fmt.Println(c.n)
```

Output:

```
0
2
```

`AddCopy` increments a copy, so the original `c.n` stays 0. `Add` uses a pointer receiver, so the original `c.n` goes up.

When calling `c.Add()`, you don't need to write `(&c).Add()`. Go takes the address for you.

## Storing in another struct copies too

Copying also happens when a value is stored in a field of another struct. This matters for objects that must be **shared**.

Example: two cashiers take goods from the same warehouse.

```go
type Warehouse struct {
	stock int
}

func (w *Warehouse) Take(n int) { w.stock -= n }

type Cashier struct {
	warehouse *Warehouse       // stores the warehouse's address
}

type CashierCopy struct {
	warehouse Warehouse        // stores a copy of the warehouse
}

w := &Warehouse{stock: 10}
a := Cashier{warehouse: w}
b := Cashier{warehouse: w}
a.warehouse.Take(3)
b.warehouse.Take(2)
fmt.Println("with a pointer:", w.stock, a.warehouse.stock, b.warehouse.stock)

w2 := Warehouse{stock: 10}
c := CashierCopy{warehouse: w2}
d := CashierCopy{warehouse: w2}
c.warehouse.Take(3)
d.warehouse.Take(2)
fmt.Println("with copies:", w2.stock, c.warehouse.stock, d.warehouse.stock)
```

Output:

```
with a pointer: 5 5 5
with copies: 10 7 8
```

- **With a pointer:** both cashiers hold the address of the same warehouse. Stock goes down by 3 then 2, so everyone sees 5.
- **With copies:** each cashier has its own photocopied warehouse. The original stays 10, cashier c sees 7, and cashier d sees 8. The stock is out of sync.

That's why objects that hold shared data or connections are almost always stored and passed as pointers.

## In short

| What happens | Without a pointer | With a pointer |
| --- | --- | --- |
| passing to a function | the function changes a copy | the function changes the original |
| methods | the method changes a copy | the method changes the original |
| storing in another struct | each owner has its own copy | all owners share one object |

When to use a pointer and when a plain value is enough is covered on the next page.
