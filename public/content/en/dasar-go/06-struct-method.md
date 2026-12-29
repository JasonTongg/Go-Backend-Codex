A product has several pieces of data: ID, name, price, stock. Instead of keeping them in four separate variables, Go groups them into one **struct**. A struct can also have its own functions, called **methods**.

## Creating a struct

**What it is for:** every "thing" in an app becomes a struct: `Product`, `User`, `Order`, request bodies, JSON responses, configuration, and database table models.

```go
type Product struct {
	ID    int
	Name  string
	Price int
	Stock int
}

func main() {
	kopi := Product{ID: 1, Name: "Kopi", Price: 25000, Stock: 10}
	fmt.Println(kopi)
	fmt.Printf("%+v\n", kopi)

	fmt.Println(kopi.Name, kopi.Price)
	kopi.Stock -= 3
	fmt.Println(kopi.Stock)

	var kosong Product
	fmt.Printf("%+v\n", kosong)

	teh := Product{Name: "Teh"}
	fmt.Printf("%+v\n", teh)

	a := Product{ID: 1, Name: "Kopi"}
	b := Product{ID: 1, Name: "Kopi"}
	fmt.Println(a == b)
}
```

Output:

```
{1 Kopi 25000 10}
{ID:1 Name:Kopi Price:25000 Stock:10}
Kopi 25000
7
{ID:0 Name: Price:0 Stock:0}
{ID:0 Name:Teh Price:0 Stock:0}
true
```

- `type Product struct { ... }` creates a new type. Each line inside it is a **field**: a name, then a type.
- `Product{ID: 1, Name: "Kopi"}` creates a value. Fields you don't write hold the zero value.
- You read and change fields with a dot: `kopi.Name`, `kopi.Stock -= 3`.
- `%+v` prints the field names, which helps a lot when hunting bugs.
- Two structs can be compared with `==` if all their fields can be compared (a struct that holds a slice or map can't).

Always write the field names (`Name: "Kopi"`). The form without names (`Product{1, "Kopi", 25000, 10}`) breaks silently if the field order changes.

## A slice of structs

**What it is for:** product lists, query results, cart contents: almost always shaped like `[]Product`.

```go
products := []Product{
	{Name: "Kopi", Price: 25000},
	{Name: "Teh", Price: 15000},
}
products = append(products, Product{Name: "Susu", Price: 18000})

total := 0
for _, p := range products {
	total += p.Price
}
fmt.Println(len(products), total)

for _, p := range products {
	p.Price = 0
}
fmt.Println(products[0].Price)

for i := range products {
	products[i].Price += 1000
}
fmt.Println(products[0].Price)
```

Output:

```
3 58000
25000
26000
```

- Inside `[]Product{...}`, you don't have to repeat the type name: `{Name: "Kopi", ...}` is enough.
- `for _, p := range products` gives you a **copy** of each product. Changing `p.Price` does not change what's in the slice.
- To change the values in the slice, use the index: `products[i].Price += 1000`.

Why `range` gives you a copy is explained in [Go Always Copies](#pointer--salinan).

## Constructor functions

**What it is for:** making sure a struct is always created in a valid state, for example the name is not empty and the price is more than 0, before other parts of the program use it.

Go has no special constructors. The convention is a normal function named `NewXxx`:

```go
func NewProduct(name string, price int) (*Product, error) {
	if name == "" {
		return nil, errors.New("nama wajib diisi")
	}
	if price <= 0 {
		return nil, errors.New("harga harus lebih dari 0")
	}
	return &Product{Name: name, Price: price}, nil
}

func main() {
	p, err := NewProduct("Kopi", 25000)
	fmt.Println(p.Name, err)

	_, err = NewProduct("Teh", 0)
	fmt.Println(err)
}
```

Output:

```
Kopi <nil>
harga harus lebih dari 0
```

`&Product{...}` creates a struct and returns its address (a pointer). When to return a pointer and when to return a plain value is covered in [When to Use a Pointer, and When Not](#pointer--kapan-pakai). This `NewXxx` pattern is used in every layer of a Gin project, for example `NewProductService(repo)`.

## A struct inside a struct (embedding)

**What it is for:** fields that many structs use, for example `ID` and `CreatedAt`, are written once and then attached to `Product`, `User`, and `Order`. GORM uses this approach for `gorm.Model`.

```go
type Base struct {
	ID        int
	CreatedAt time.Time
}

type Product struct {
	Base
	Name  string
	Price int
}

type User struct {
	Base
	Email string
}

func main() {
	p := Product{
		Base:  Base{ID: 7},
		Name:  "Kopi",
		Price: 25000,
	}
	fmt.Println(p.ID, p.Base.ID, p.Name)

	u := User{Base: Base{ID: 1}, Email: "andi@mail.com"}
	fmt.Println(u.ID, u.Email, u.CreatedAt.IsZero())
}
```

Output:

```
7 7 Kopi
1 andi@mail.com true
```

- Writing only a type name (`Base`) with no field name is called **embedding**.
- Fields that belong to `Base` can be accessed directly: `p.ID` is the same as `p.Base.ID`.
- When creating the value, the embedded field is written with its type name: `Base: Base{ID: 7}`.
- A `CreatedAt` that hasn't been set holds the zero time; `IsZero()` checks for it.

Methods that belong to `Base` also get "promoted" to `Product`. Embedding is not inheritance like in Java: `Product` is still not a `Base`, it only **contains** a `Base`.

## Methods

**What it is for:** functions attached to a type, so logic about products lives together with the product data: `p.Total(3)`, `p.Tersedia()`, `order.Bayar()`.

```go
type Product struct {
	Name  string
	Price int
	Stock int
}

func (p Product) Total(jumlah int) int {
	return p.Price * jumlah
}

func (p Product) Tersedia() bool {
	return p.Stock > 0
}

func main() {
	kopi := Product{Name: "Kopi", Price: 25000, Stock: 2}
	fmt.Println(kopi.Total(3))
	fmt.Println(kopi.Tersedia())
}
```

Output:

```
75000
true
```

`(p Product)` before the function name is called the **receiver**. Inside the method, `p` is the product the method was called on, like `this` or `self` in other languages.

### Value receiver vs pointer receiver

**What it is for:** a method that **changes** data (reduce stock, change an order's status) must use a pointer receiver, or the change is lost.

```go
type Product struct {
	Name  string
	Stock int
}

func (p Product) KurangiSalah(n int) {
	p.Stock -= n
}

func (p *Product) Kurangi(n int) {
	p.Stock -= n
}

func main() {
	kopi := Product{Name: "Kopi", Stock: 10}

	kopi.KurangiSalah(3)
	fmt.Println(kopi.Stock)

	kopi.Kurangi(3)
	fmt.Println(kopi.Stock)
}
```

Output:

```
10
7
```

| Receiver | The method receives | Changes |
| --- | --- | --- |
| `(p Product)` | a **copy** of the product | lost when the method ends |
| `(p *Product)` | the address of the original product | saved in the original product |

- You still write `kopi.Kurangi(3)` normally. Go automatically passes `&kopi` because the method asks for a pointer.
- Convention: if one method of a type uses a pointer receiver, make all methods of that type use pointer receivers too, to stay consistent.

The full explanation, with locker pictures, is in [Go Always Copies](#pointer--salinan) and [When to Use a Pointer, and When Not](#pointer--kapan-pakai). The choice of receiver also decides whether a type satisfies an interface; that's covered in [Interfaces](#dasar-go--interface).

## Struct tags: labels for other libraries

**What it is for:** telling a library how to treat each field: the key name in JSON (`json:"name"`), validation rules in Gin (`binding:"required"`), the column name in GORM (`gorm:"column:name"`), the key name in a Viper config file (`mapstructure:"port"`).

A tag is written in backticks after the field type:

```go
type ProductTanpaTag struct {
	ID    int
	Name  string
	Price int
}

type Product struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price"`
}

func main() {
	a, _ := json.Marshal(ProductTanpaTag{ID: 1, Name: "Kopi", Price: 25000})
	fmt.Println(string(a))

	b, _ := json.Marshal(Product{ID: 1, Name: "Kopi", Price: 25000})
	fmt.Println(string(b))
}
```

Output:

```
{"ID":1,"Name":"Kopi","Price":25000}
{"id":1,"name":"Kopi","price":25000}
```

- Without tags, JSON uses the Go field name as it is (`Name`).
- With `json:"name"`, the key becomes `name`, the style APIs usually use.
- One field can have several tags, separated by spaces: `` `json:"name" binding:"required"` ``.
- A tag is just text. Go itself doesn't use it; libraries like `encoding/json`, Gin, and GORM read it.

Details of JSON tags (`omitempty`, `-`) are in [JSON](#dasar-go--json). Gin validation tags are in [Gin Validation](#gin-validation--pengantar), and GORM tags are in [GORM Models & Tags](#gorm--model-tag).

## Anonymous structs

**What it is for:** one-off structs that don't need a type name, especially for lists of test cases ([Testing Basics](#dasar-go--testing)) and for small JSON bodies.

```go
titik := struct {
	X, Y int
}{X: 3, Y: 4}
fmt.Println(titik.X, titik.Y)

kasus := []struct {
	input string
	mau   int
}{
	{"1", 1},
	{"20", 20},
}
fmt.Println(len(kasus), kasus[1].input)
```

Output:

```
3 4
2 20
```

## Summary

| You want | Write |
| --- | --- |
| a new type | `type Product struct { Name string; Price int }` |
| create a value | `p := Product{Name: "Kopi", Price: 25000}` |
| create + validate | `func NewProduct(...) (*Product, error)` |
| attach shared fields | `type Product struct { Base; Name string }` |
| a method that only reads | `func (p Product) Total() int` |
| a method that changes data | `func (p *Product) Kurangi(n int)` |
| a JSON key name | `` Name string `json:"name"` `` |

Next page: writing code that doesn't care about the real type with [Interfaces](#dasar-go--interface).
