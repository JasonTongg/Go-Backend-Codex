In these slides we build **one shop API** (product data) from zero, then improve it bit by bit until it is ready for real use. Every step adds **one new thing**, so you always know why a line of code is there.

Every step follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **Change:** the new code, or a `diff` (`+` lines are added, `-` lines are removed).
3. **Run and try it:** curl commands and their real responses.
4. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every response is a real result. The full code of each step is in `examples/gin-dari-nol/step01` to `step25` in this docs repo.

Move between slides with the arrow buttons, or the ← → keys on your keyboard.

## The road ahead

| Step | What is added | Why |
| --- | --- | --- |
| 1 | plain `net/http`, one endpoint | the zero point: Go alone can already be a server |
| 2 | Gin | shorter routing and JSON |
| 3 | product CRUD in memory | an API that is actually useful |
| 4 | `sync.RWMutex` | data doesn't break under many requests at once |
| 5 | Binding + validation | wrong input is rejected with a clear message |
| 6 | `model` + `repository` | data storage is separated from the routes |
| 7 | `service` | business rules get their own place |
| 8 | `handler` + `cmd/api` | `main.go` only wires things together |
| 9 | PostgreSQL + GORM | data survives a server restart |
| 10 | Viper | the database address and port are no longer in the code |
| 11 | Redis cache | faster product GETs, a lighter database |
| 12 | Our own logger middleware | understand how middleware and `c.Next()` work |
| 13 | Request ID + `slog` logs | every request can be traced in the log |
| 14 | Recovery, 404, 405 in JSON | the client always receives JSON |
| 15 | `c.Error` + error middleware | errors are answered in one place, the cause of a 500 is logged |
| 16 | `AppError` | every kind of error goes the same way |
| 17 | CORS | a frontend at another address may call the API |
| 18 | Rate limit | one client can't flood the API |
| 19 | User, register, login + bcrypt | accounts with safely stored passwords |
| 20 | JWT token + auth middleware | only logged-in users may write data |
| 21 | Per-request timeout | a slow query doesn't hold the client forever |
| 22 | Wiring by hand (providers) | a short `main.go`, every component has its own constructor |
| 23 | Google Wire | the wiring code is generated |
| 24 | `http.Server` + graceful shutdown | a server that is safe in production |
| 25 | Testing with `httptest` | the API's behaviour is checked automatically, without a database |

What you need: Go 1.26 or later and curl. PostgreSQL and Redis come in at steps 9 and 11. Steps 1 to 11 build the API, steps 12 to 25 make it ready for real use.

## Step 1: the simplest API

**What it is for:** seeing that Go with no library at all can already be a web server. This is the zero point we will keep improving.

Create the project folder, then the file `main.go`:

```bash
mkdir toko && cd toko
go mod init toko
```

```go
package main

import (
	"encoding/json"
	"log"
	"net/http"
)

func main() {
	// "GET /ping": method and path together (Go 1.22 and later)
	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
	})

	log.Println("listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
```

`http.HandleFunc` registers a function for one route. The function receives `w` (where the response is written) and `r` (the client's request).

## Step 1: run and try it

```bash
go run .
curl -i localhost:8080/ping
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /ping` | 200 | `{"message":"pong"}` |
| `POST /ping` | 405 | `Method Not Allowed` |

For one endpoint, this is enough. But we have to write the `Content-Type` header ourselves, call `json.NewEncoder` ourselves, and later read path parameters, validate, and add middleware ourselves too. The more endpoints, the more repeated code.

**Now our API can** answer `GET /ping` with JSON.

## Step 2: moving to Gin

**Problem:** in step 1, every handler writes the header and encodes the JSON itself.

Gin handles that with one line, `c.JSON(...)`. Install it first:

```bash
go get github.com/gin-gonic/gin
```

```diff
 package main
 
 import (
-	"encoding/json"
-	"log"
 	"net/http"
+
+	"github.com/gin-gonic/gin"
 )
 
 func main() {
-	// "GET /ping": method and path together (Go 1.22 and later)
-	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
-		w.Header().Set("Content-Type", "application/json")
-		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
+	r := gin.Default() // already includes the Logger and Recovery middleware
+
+	r.GET("/ping", func(c *gin.Context) {
+		c.JSON(http.StatusOK, gin.H{"message": "pong"})
 	})
 
-	log.Println("listening on :8080")
-	log.Fatal(http.ListenAndServe(":8080", nil))
+	r.Run(":8080")
 }
```

- `gin.Default()` creates a router with **Logger** (logs every request) and **Recovery** (a panic doesn't kill the server) already attached.
- `gin.H` is just `map[string]any`, a shorthand for building JSON.
- `r.Run(":8080")` starts the server.

## Step 2: run and try it

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /ping` | 200 | `{"message":"pong"}` |
| `POST /ping` | 404 | `404 page not found` |

Note the difference from step 1. By default, Gin answers **404** for a wrong method, not 405. The full explanation and how to change it are in [Golang Gin: Routing](#gin--routing).

In the terminal, the Logger from `gin.Default()` logs every request:

```text
[GIN] 2026/12/21 - 09:05:19 | 200 |  167.6µs |             ::1 | GET      "/ping"
[GIN] 2026/12/21 - 09:05:19 | 404 |    483ns |             ::1 | POST     "/ping"
```

**Now our API can** do the same with shorter code, plus logging and protection from panics.

## Step 3: product CRUD in memory (1/4)

**Problem:** `/ping` is useless for a shop. We need a product list that can be read, added to, changed, and deleted (CRUD).

For now the data lives in a **slice** in memory. The database comes in step 9.

```go
package main

import (
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
)

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// data lives in memory: it is lost every time the server stops
var (
	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
	nextID   = int64(3)
)

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}
```

The tag `json:"id"` sets the key name in JSON. Every route is written with its own method: `GET`, `POST`, `PUT`, `DELETE`. The `:id` part is a **path parameter**, for example `/products/2`.

## Step 3: product CRUD in memory (2/4)

The product list and a helper that finds one product:

```go
// GET /products?q=ko : search by name
func listProducts(c *gin.Context) {
	q := strings.ToLower(c.Query("q"))
	out := []Product{} // not nil, so the JSON is [] and not null
	for _, p := range products {
		if strings.Contains(strings.ToLower(p.Name), q) {
			out = append(out, p)
		}
	}
	c.JSON(http.StatusOK, out)
}

// findIndex reads :id and looks for its position in the slice.
// On failure the error response is already sent and ok is false.
func findIndex(c *gin.Context) (int, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "id must be a number"})
		return 0, false
	}
	for i, p := range products {
		if p.ID == id {
			return i, true
		}
	}
	c.JSON(http.StatusNotFound, gin.H{"error": "product not found"})
	return 0, false
}
```

- `c.Query("q")` reads the query string `?q=...`. If it is missing the result is an empty string, and every product matches.
- `c.Param("id")` reads the path parameter. It is always a string, so `strconv.ParseInt` turns it into a number.

## Step 3: product CRUD in memory (3/4)

```go
func getProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	c.JSON(http.StatusOK, products[i])
}

func createProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	p.ID = nextID // the server picks the ID, not the client
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}
```

- `c.ShouldBindJSON(&p)` reads the JSON body into the struct `p`.
- A new product is answered with **201 Created**, not 200. The right status tells the client what happened.

## Step 3: product CRUD in memory (4/4)

```go
func updateProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	i, ok := findIndex(c)
	if !ok {
		return
	}
	p.ID = products[i].ID
	products[i] = p
	c.JSON(http.StatusOK, p)
}

func deleteProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products = append(products[:i], products[i+1:]...)
	c.Status(http.StatusNoContent) // 204: success, no body
}
```

`c.Status(http.StatusNoContent)` sends **204** with no body: "it worked, nothing to send back".

## Step 3: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products?q=ko` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products/99` | 404 | `{"error":"product not found"}` |
| `GET /products/abc` | 400 | `{"error":"id must be a number"}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":21000}` | 200 | `{"id":3,"name":"Susu Coklat","price":21000}` |
| `DELETE /products/2` | 204 | (empty) |
| `DELETE /products/2` | 404 | `{"error":"product not found"}` |
| `POST /products` `{"name":"","price":-5}` | 201 | `{"id":4,"name":"","price":-5}` |

A curl example for POST:

```bash
curl -i -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Now our API can** do product CRUD. But look at the last row: a product with no name and a price of −5 is still accepted. Step 5 fixes that. There is another, more hidden problem, covered on the next slide.

## Step 4: the data race problem

**Problem:** Gin runs every request in its own **goroutine**, so many requests can run **at the same time**. In step 3, all of them read and write the same `products` and `nextID` with no protection.

Let's prove it with Go's built-in race detector. Start the server with `-race`, then send 50 POSTs at once from another terminal:

```bash
go run -race .

for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
curl -s localhost:8080/products | jq length
```

There should be 2 + 50 = **52** products. The result on our machine (the numbers can differ on every try):

| Version | `jq length` | `WARNING: DATA RACE` warnings in the log |
| --- | --- | --- |
| Step 3 (no protection) | 44 | 7 |
| Step 4 (with a mutex) | 52 | 0 |

In step 3, **8 products vanished** without a single error. Two requests read the same `nextID`, then overwrote each other in `append`.

## Step 4: adding sync.RWMutex

`sync.RWMutex` is a lock: only one goroutine may **write** at a time, but many goroutines may **read** at once.

```diff
 	"strings"
+	"sync"
 
@@ ... @@
 var (
+	mu       sync.RWMutex // guards products and nextID
 	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
@@ ... @@
 	q := strings.ToLower(c.Query("q"))
+	mu.RLock() // RLock: many readers may hold it at once
+	defer mu.RUnlock()
 	out := []Product{} // not nil, so the JSON is [] and not null
@@ ... @@
 // On failure the error response is already sent and ok is false.
+// The caller must already hold mu.
 func findIndex(c *gin.Context) (int, bool) {
@@ ... @@
 func getProduct(c *gin.Context) {
+	mu.RLock()
+	defer mu.RUnlock()
 	i, ok := findIndex(c)
@@ ... @@
 	}
+	mu.Lock() // Lock: one writer only, readers wait
+	defer mu.Unlock()
 	p.ID = nextID // the server picks the ID, not the client
@@ ... @@
 	}
+	mu.Lock() // lock after reading the body: a slow client doesn't hold up others
+	defer mu.Unlock()
 	i, ok := findIndex(c)
@@ ... @@
 func deleteProduct(c *gin.Context) {
+	mu.Lock()
+	defer mu.Unlock()
 	i, ok := findIndex(c)
```

- `RLock`/`RUnlock` for handlers that only read (`list`, `get`).
- `Lock`/`Unlock` for handlers that change data (`create`, `update`, `delete`).
- `defer` makes sure the lock is released even if the function stops halfway (for example a `return` after a 404).

**Now our API can** serve many requests at once without losing data.

## Step 5: input validation (1/3)

**Problem:** in step 3, `{"name":"","price":-5}` is still saved. Errors are also sent as plain strings, so a client can't easily tell kinds of errors apart.

The fix has two parts:

1. An **input-only** struct with `binding` tags. Gin checks it automatically in `ShouldBindJSON` or `ShouldBindQuery`.
2. One **error shape** for every response: `{"error": {"code", "message"}}`.

```go
// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}
```

- `binding:"required,min=2,max=100"`: the name must be present and 2 to 100 characters long.
- `binding:"required,gt=0"`: the price must be present and greater than 0.
- `form:"limit,default=10"`: `?limit=` is read from the query string, and is 10 when not sent.

A client can no longer send an `id`, because `ProductInput` has no such field.

## Step 5: input validation (2/3)

Two helpers for sending errors:

```go
// fail: every error has the same shape {"error": {"code", "message"}}
func fail(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: turns a ShouldBind... error into a list of wrong fields
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) { // not a validation error: broken JSON, wrong type, etc.
		fail(c, http.StatusBadRequest, "bad_request", "invalid request")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // e.g. "required", or "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}
```

`validator.ValidationErrors` holds one `FieldError` per failed rule. From it we take the field name and the rule, then send them to the client as `fields`.

## Step 5: input validation (3/3)

The `create` and `update` handlers now read a `ProductInput`, then build the `Product` themselves:

```go
func createProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // Lock: one writer only, readers wait
	defer mu.Unlock()
	p := Product{ID: nextID, Name: strings.TrimSpace(in.Name), Price: in.Price}
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}

func updateProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // lock after reading the body: a slow client doesn't hold up others
	defer mu.Unlock()
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products[i].Name = strings.TrimSpace(in.Name)
	products[i].Price = in.Price
	c.JSON(http.StatusOK, products[i])
}
```

`strings.TrimSpace` drops spaces at the start and end of the name. `listProducts` uses `ShouldBindQuery(&q)` the same way, and `findIndex` uses `fail(...)` for 400 and 404.

## Step 5: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST` `{"name":"S","price":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}}` |
| `POST` `{"price":"mahal"}` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `POST` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `GET /products?limit=1` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

Note that `price: 0` fails the `required` rule, not `gt=0`. For numbers, `required` rejects zero. The full list of rules is in [Golang Gin Validation](#gin-validation--pengantar).

**Now our API can** reject wrong input and always answer errors in the same shape.

## Step 6: splitting main.go, starting with the data

**Problem:** `main.go` is now 162 lines and mixes everything: routes, business rules, and data storage. If the data later moves to PostgreSQL, almost every function has to be rewritten.

We are going to split it into **three layers**, each with one job:

| Layer | Job | Must not know about |
| --- | --- | --- |
| `handler` | read the request, send the response | the database |
| `service` | business rules (for example tidying the name) | HTTP and Gin |
| `repository` | store and fetch data | HTTP and business rules |

To keep it easy to follow, we move one layer per step. After every step the API still runs with the same responses:

| Step | What moves | What `main.go` holds afterwards |
| --- | --- | --- |
| 6 (this one) | structs to `model`, slice + mutex to `repository` | routes and handlers |
| 7 | business rules to `service` | thinner routes and handlers |
| 8 | handlers to the `handler` package | only the wiring |

## Step 6: new folders

```text
toko/
├── main.go                    routes and handlers (still here)
└── internal/
    ├── model/product.go       structs every layer uses
    └── repository/
        ├── product.go         the ProductRepository interface
        └── memory.go          in-memory storage (the slice + mutex from step 5)
```

The `internal/` folder can only be imported from inside the `toko` module itself. Its packages are imported with the module name in front: `toko/internal/model`.

## Step 6: model

Every struct moves to one package, plus one shared error:

```go
package model

import "errors"

// Product: the product data that is stored and sent to the client
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound is used by every layer for "no such product"
var ErrNotFound = errors.New("product not found")
```

`ErrNotFound` is how the repository says "no such product" without knowing about HTTP. `main.go` later turns it into a 404.

## Step 6: the repository as an interface

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: how products are stored. The service only knows this interface,
// so the storage (memory, PostgreSQL) can be swapped without changing the service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
}
```

This is the key to the split. **The code that uses the repository only knows this interface.** In step 9 we just write a new implementation for PostgreSQL, without changing the code that uses it.

Every method takes `ctx context.Context`. It holds `c.Request.Context()` from the handler, so a query can be cancelled when the client has gone. The full explanation is in [Golang Gin: Context & Goroutines](#gin--context).

## Step 6: the memory repository (1/3)

The slice and mutex from step 5 move here. The difference is that they are now struct fields, not global variables:

```go
package repository

import (
	"context"
	"strings"
	"sync"

	"toko/internal/model"
)

// memoryRepo: step 5's main.go (slice + mutex), now behind an interface
type memoryRepo struct {
	mu       sync.RWMutex
	products []model.Product
	nextID   int64
}

func NewMemory() ProductRepository {
	return &memoryRepo{
		products: []model.Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}},
		nextID:   3,
	}
}

```

`NewMemory` returns the interface type `ProductRepository`, so its users don't need to know the `memoryRepo` struct.

## Step 6: the memory repository (2/3)

```go
func (r *memoryRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	needle := strings.ToLower(q)
	out := []model.Product{}
	for _, p := range r.products {
		if len(out) == limit {
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
	}
	return out, nil
}

// index finds a product's position; -1 if missing. The caller holds r.mu.
func (r *memoryRepo) index(id int64) int {
	for i, p := range r.products {
		if p.ID == id {
			return i
		}
	}
	return -1
}

func (r *memoryRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	i := r.index(id)
	if i < 0 {
		return model.Product{}, model.ErrNotFound
	}
	return r.products[i], nil
}
```

## Step 6: the memory repository (3/3)

```go
func (r *memoryRepo) Create(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = r.nextID
	r.nextID++
	r.products = append(r.products, *p)
	return nil
}

func (r *memoryRepo) Update(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(p.ID)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products[i] = *p
	return nil
}

func (r *memoryRepo) Delete(ctx context.Context, id int64) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(id)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products = append(r.products[:i], r.products[i+1:]...)
	return nil
}
```

The repository returns an **error** instead of sending a response. It knows nothing about Gin.

## Step 6: main.go uses the repository (1/3)

The global variables `mu`, `products`, and `nextID` are replaced by one variable, `repo`:

```go
package main

import (
	"errors"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"toko/internal/model"
	"toko/internal/repository"
)

// repo: where products are stored. The slice and mutex now live inside it.
var repo = repository.NewMemory()

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}
```

The structs are no longer written in `main.go`. Their names now start with the package name: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Step 6: main.go uses the repository (2/3)

Two new helper functions, next to `fail` and `failBind`, which don't change:

```go
// failErr: an error from the repository becomes an HTTP status
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // the details only go to the log, never to the client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}
```

```go
// paramID reads :id. If it is not a number, a 400 response is already sent.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
		return 0, false
	}
	return id, true
}
```

- `failErr` is the only place that turns an error from the repository into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500. The details of a 500 are only recorded through `c.Error`, because they can contain internal information.
- `paramID` replaces `findIndex`. It only reads the id. Finding the product is now the repository's job.

## Step 6: main.go uses the repository (3/3)

```go
func getProduct(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := repo.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func createProduct(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := repo.Create(c.Request.Context(), &p); err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}
```

Every handler follows the same pattern: read the input, call `repo`, then turn the result into a response. The handlers no longer hold the mutex. `listProducts`, `updateProduct`, and `deleteProduct` change the same way.

## Step 6: run and try it

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `DELETE /products/2` | 204 | (empty) |
| `DELETE /products/2` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

The responses are exactly the same as in step 5. That is the point: we tidy the structure **without changing the behaviour**.

**Now our API can** store data through a repository, so the storage can be swapped without touching the handlers.

## Step 7: service

**Problem:** the `createProduct` and `updateProduct` handlers still hold business rules: tidying the name with `strings.TrimSpace`, then building a `model.Product`. Rules like these have nothing to do with HTTP, and there will be more of them later (for example the Redis cache in step 11).

The business rules move to a new layer, `internal/service/product.go`:

```go
package service

import (
	"context"
	"strings"

	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo repository.ProductRepository
}

func NewProductService(repo repository.ProductRepository) *ProductService {
	return &ProductService{repo: repo}
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.Limit)
}

func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, error) {
	return s.repo.Get(ctx, id)
}
```

The service gets the repository through the `NewProductService` parameter instead of creating it. This pattern is called **dependency injection**. We keep using it, all the way to wiring the whole app in steps 22 and 23.

## Step 7: service (2/2)

```go
func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	return s.repo.Delete(ctx, id)
}
```

The service is still thin for now: it only tidies the name and passes the call to the repository. That is fine. In step 11, the Redis cache logic goes here.

## Step 7: main.go uses the service

```diff
 	"toko/internal/repository"
+	"toko/internal/service"
 )
 
-// repo: where products are stored. The slice and mutex now live inside it.
-var repo = repository.NewMemory()
+// svc: the product business rules. The repository is handed in from outside through a parameter.
+var svc = service.NewProductService(repository.NewMemory())
 
@@ ... @@
 
-// failErr: an error from the repository becomes an HTTP status
+// failErr: turns a service error into an HTTP status
 func failErr(c *gin.Context, err error) {
@@ ... @@
 	}
-	out, err := repo.List(c.Request.Context(), q.Q, q.Limit)
+	out, err := svc.List(c.Request.Context(), q)
 	if err != nil {
@@ ... @@
 	}
-	p, err := repo.Get(c.Request.Context(), id)
+	p, err := svc.Get(c.Request.Context(), id)
 	if err != nil {
@@ ... @@
 	}
-	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
-	if err := repo.Create(c.Request.Context(), &p); err != nil {
+	p, err := svc.Create(c.Request.Context(), in)
+	if err != nil {
 		failErr(c, err)
@@ ... @@
 	}
-	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
-	if err := repo.Update(c.Request.Context(), &p); err != nil {
+	p, err := svc.Update(c.Request.Context(), id, in)
+	if err != nil {
 		failErr(c, err)
@@ ... @@
 	}
-	if err := repo.Delete(c.Request.Context(), id); err != nil {
+	if err := svc.Delete(c.Request.Context(), id); err != nil {
 		failErr(c, err)
```

- `repo` is replaced by `svc`. The repository is created and handed straight to the service.
- `strings.TrimSpace` and building the `model.Product` disappear from the handlers. A handler only reads the input, calls the service, then sends the response.

## Step 7: run and try it

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":21000}` | 200 | `{"id":3,"name":"Susu Coklat","price":21000}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |

The spaces in the name `"  Susu  "` are still removed, now by the service.

**Now our API can** keep its business rules in one place that knows nothing about HTTP.

## Step 8: the handler package

**Problem:** `main.go` still holds every handler, plus the global variable `svc`. A global variable can be changed from anywhere, and it is hard to swap for something else (for example in tests).

The handlers move to `internal/handler/product.go`, as **methods** of the `ProductHandler` struct. The service is no longer global; it is kept in the `svc` field:

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// ProductHandler: HTTP only (read the request, send the response).
// The real work is handed to the service.
type ProductHandler struct {
	svc *service.ProductService
}

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

// Register mounts every product route on the router
func (h *ProductHandler) Register(r gin.IRouter) {
	g := r.Group("/products")
	g.GET("", h.list)
	g.GET("/:id", h.get)
	g.POST("", h.create)
	g.PUT("/:id", h.update)
	g.DELETE("/:id", h.delete)
}
```

`r.Group("/products")` creates a shared prefix, so the routes inside are just `""` and `"/:id"`.

## Step 8: handlers become methods

```go
func (h *ProductHandler) get(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func (h *ProductHandler) create(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}
```

The bodies are the same as in step 7. Only two things differ: each function becomes a method `(h *ProductHandler)`, and `svc` becomes `h.svc`. The `list`, `update`, and `delete` handlers change the same way.

`fail`, `failBind`, `failErr`, and `paramID` move as they are to `internal/handler/response.go`.

## Step 8: main.go only wires things together

`main.go` moves to `cmd/api/main.go`. All it does now is wire the layers from the bottom up:

```go
package main

import (
	"github.com/gin-gonic/gin"

	"toko/internal/handler"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	// wire from the bottom up: repository -> service -> handler
	repo := repository.NewMemory()
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(":8080")
}
```

The `cmd/` folder is a Go project habit: every program you can run gets its own folder inside it. The structure now:

```text
toko/
├── cmd/api/main.go            wires everything, then starts the server
└── internal/
    ├── model/product.go       structs every layer uses
    ├── repository/
    │   ├── product.go         the ProductRepository interface
    │   └── memory.go          in-memory storage
    ├── service/product.go     business rules
    └── handler/
        ├── product.go         routes and handlers
        └── response.go        fail, failBind, failErr, paramID
```

## Step 8: run and try it

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

Still exactly the same as step 5. The last three steps only moved code.

**Now our API can** be wired in one place, with every layer in its own package.

## Step 9: PostgreSQL + GORM

**Problem:** in-memory data is lost every time the server restarts, and it can't be shared by more than one server.

Prepare a `toko` database with a `toko` user (run this as a PostgreSQL superuser, for example `postgres`):

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Then install GORM and its PostgreSQL driver:

```bash
go get gorm.io/gorm gorm.io/driver/postgres
```

In `model`, `Product` gets `gorm` tags so GORM knows the shape of its columns:

```diff
 import "errors"
 
-// Product: the product data that is stored and sent to the client
+// Product: the product data that is stored and sent to the client.
+// AutoMigrate uses the gorm tags to create the products table columns.
 type Product struct {
-	ID    int64  `json:"id"`
-	Name  string `json:"name"`
-	Price int64  `json:"price"`
+	ID    int64  `json:"id" gorm:"primaryKey"`
+	Name  string `json:"name" gorm:"size:100;not null"`
+	Price int64  `json:"price" gorm:"not null"`
 }
 
```

## Step 9: the GORM repository (1/3)

A new file `internal/repository/gorm.go`, a second implementation of the same interface:

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: a ProductRepository that stores in PostgreSQL through GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}
```

`Where("name ILIKE ?", ...)`: GORM fills the `?` safely, so there is no SQL injection. `ILIKE` is PostgreSQL's case-insensitive `LIKE`.

## Step 9: the GORM repository (2/3)

```go
func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // translate GORM's error into ours
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM fills p.ID from the database
}
```

`First(&p, id)` returns `gorm.ErrRecordNotFound` when nothing is found. We translate that into `model.ErrNotFound`, so the handler can still answer 404.

## Step 9: the GORM repository (3/3)

```go
func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // no row with that id
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

`RowsAffected == 0` means no row has that id, so we return `ErrNotFound`.

## Step 9: main.go and what didn't change

```diff
 
 import (
+	"log"
+	"os"
+
 	"github.com/gin-gonic/gin"
+	"gorm.io/driver/postgres"
+	"gorm.io/gorm"
 
 	"toko/internal/handler"
+	"toko/internal/model"
 	"toko/internal/repository"
 	"toko/internal/service"
@@ ... @@
 
 func main() {
-	// wire from the bottom up: repository -> service -> handler
-	repo := repository.NewMemory()
+	// database address from the DATABASE_URL env; if empty, use a local default
+	dsn := os.Getenv("DATABASE_URL")
+	if dsn == "" {
+		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+	}
+	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
+	if err != nil {
+		log.Fatalf("open database: %v", err)
+	}
+	// create the products table from the Product struct (fine for learning)
+	if err := db.AutoMigrate(&model.Product{}); err != nil {
+		log.Fatalf("migrate: %v", err)
+	}
+
+	repo := repository.NewGorm(db) // the only wiring line that changes
 	svc := service.NewProductService(repo)
 	h := handler.NewProductHandler(svc)
```

Compare the whole step 8 and step 9 folders with `diff -rq`:

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

`handler` and `service` **didn't change by a single line**. That is what the interface from step 6 buys us.

## Step 9: run and try it

```bash
go run ./cmd/api
```

If your database is not at `localhost:5432`, put its address in the `DATABASE_URL` env. The table starts empty:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[]` |
| `POST /products` `{"name":"Kopi","price":20000}` | 201 | `{"id":1,"name":"Kopi","price":20000}` |
| `POST /products` `{"name":"Teh","price":15000}` | 201 | `{"id":2,"name":"Teh","price":15000}` |
| `GET /products?q=KO` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |

Stop the server with Ctrl+C, start it again, then read again:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

The table `AutoMigrate` created, seen with `\d products` in psql:

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

**Now our API can** store data permanently in PostgreSQL.

## Step 10: configuration with Viper

**Problem:** the database address and the port are still written in the code. Just changing the port means editing the code and building again. Every environment (laptop, staging, production) also needs different values.

The fix: every setting moves to `config.yaml`, and every value can be overridden by an env var without editing the file.

```bash
go get github.com/spf13/viper
```

`config.yaml` in the project's root folder:

```yaml
server:
  addr: ":8080"
  mode: debug # debug or release
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
```

## Step 10: the config package (1/2)

```go
package config

import (
	"fmt"
	"strings"

	"github.com/spf13/viper"
)

// Config: every app setting in one struct.
// The mapstructure tag = the key name in config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}

type DatabaseConfig struct {
	DSN string `mapstructure:"dsn"`
}
```

The structs follow the shape of `config.yaml`: `server.addr` becomes `cfg.Server.Addr`.

## Step 10: the config package (2/2)

```go
// Load reads the config file, then APP_... env vars override the same keys.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // every env var starts with APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	return &cfg, nil
}
```

`SetEnvKeyReplacer` turns dots into underscores, so the key `database.dsn` can be overridden by the env var `APP_DATABASE_DSN`.

## Step 10: main.go

```diff
 	"log"
-	"os"
 
@@ ... @@
 
+	"toko/internal/config"
 	"toko/internal/handler"
@@ ... @@
 func main() {
-	// database address from the DATABASE_URL env; if empty, use a local default
-	dsn := os.Getenv("DATABASE_URL")
-	if dsn == "" {
-		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+	cfg, err := config.Load("config.yaml")
+	if err != nil {
+		log.Fatalf("config: %v", err)
 	}
-	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
+	gin.SetMode(cfg.Server.Mode)
+
+	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
 	if err != nil {
@@ ... @@
 
-	repo := repository.NewGorm(db) // the only wiring line that changes
+	repo := repository.NewGorm(db)
 	svc := service.NewProductService(repo)
@@ ... @@
 	h.Register(r)
-	r.Run(":8080")
+	r.Run(cfg.Server.Addr)
 }
```

`os.Getenv` and the built-in DSN are gone from the code. Every value comes from `cfg`.

## Step 10: run and try it

```bash
go run ./cmd/api                        # uses the values in config.yaml
APP_SERVER_ADDR=:9090 go run ./cmd/api  # port overridden by env, file unchanged
```

| Try | Result |
| --- | --- |
| Normal run, `GET /products` | 200 `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `APP_SERVER_ADDR=:9090`, `GET :9090/products` | 200, and the Gin log says `Listening and serving HTTP on :9090` |
| Run from a folder with no `config.yaml` | stops with `config: read config: open config.yaml: no such file or directory` |

The error in the last row is on purpose. It is better for the server to refuse to start with a clear message than to run with wrong settings.

**Now our API can** be configured through a file or env vars without changing the code.

## Step 11: Redis cache

**Problem:** every `GET /products/:id` always asks the database. Yet products rarely change, while the number of readers can be huge.

We use the **cache-aside** pattern:

1. Check Redis for the key `product:<id>`.
2. If it is there (**HIT**), send it right away, without touching the database.
3. If not (**MISS**), fetch it from the database, store it in Redis with a 60-second TTL, then send it.
4. When a product is changed or deleted, delete its key so no stale data is served.

```bash
go get github.com/redis/go-redis/v9
```

New config:

```diff
 database:
   dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+redis:
+  addr: "localhost:6379"
+cache:
+  ttl: 60s # how long one product stays in Redis
```

The full explanation of cache patterns is in [Caching Concepts](#caching--pengantar).

## Step 11: config and service (1/3)

`config.go` gets two new structs:

```diff
 	"fmt"
 	"strings"
+	"time"
 
 	"github.com/spf13/viper"
@@ ... @@
 	Server   ServerConfig   `mapstructure:"server"`
 	Database DatabaseConfig `mapstructure:"database"`
+	Redis    RedisConfig    `mapstructure:"redis"`
+	Cache    CacheConfig    `mapstructure:"cache"`
 }
 
@@ ... @@
 type DatabaseConfig struct {
 	DSN string `mapstructure:"dsn"`
+}
+
+type RedisConfig struct {
+	Addr string `mapstructure:"addr"`
+}
+
+type CacheConfig struct {
+	TTL time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
 }
 
```

The service now holds a Redis client:

```go
// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo  repository.ProductRepository
	cache *redis.Client
	cfg   config.CacheConfig
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg}
}

func cacheKey(id int64) string {
	return fmt.Sprintf("product:%d", id)
}
```

## Step 11: service (2/3)

```go
// Get uses the cache-aside pattern: check Redis first, and only on a miss go to the database.
// hit is true when the data came from Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		log.Printf("cache get %s: %v", key, err) // Redis is in trouble: still serve from the database
	}

	p, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, false, err
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.cfg.TTL).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return p, false, nil
}
```

- `redis.Nil` is not a real error, it means "the key isn't there yet".
- If Redis is down or slow, we only log it and still fetch from the database. **A cache must never take the API down with it.**
- `Get` now also returns `hit`, so the handler can tell the client.

## Step 11: service (3/3)

```go
// forget deletes the cache so the next GET reads fresh data
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		log.Printf("cache del %d: %v", id, err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.forget(ctx, id)
	return nil
}
```

After an update or delete succeeds in the database, the cache key is deleted. The next GET is a MISS and reads the fresh data.

## Step 11: handler and main.go

The `get` handler adds an `X-Cache` header:

```diff
 		return
 	}
-	p, err := h.svc.Get(c.Request.Context(), id)
+	p, hit, err := h.svc.Get(c.Request.Context(), id)
 	if err != nil {
 		failErr(c, err)
 		return
 	}
+	status := "MISS"
+	if hit {
+		status = "HIT"
+	}
+	c.Header("X-Cache", status) // makes it easy to see where the data came from
 	c.JSON(http.StatusOK, p)
 }
```

In `main.go`, the Redis client is created and passed to the service:

```diff
 
 import (
+	"context"
 	"log"
 
 	"github.com/gin-gonic/gin"
+	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
 	"gorm.io/gorm"
@@ ... @@
 	}
 
+	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
+	if err := rdb.Ping(context.Background()).Err(); err != nil {
+		log.Fatalf("redis: %v", err)
+	}
+
 	repo := repository.NewGorm(db)
-	svc := service.NewProductService(repo)
+	svc := service.NewProductService(repo, rdb, cfg.Cache)
 	h := handler.NewProductHandler(svc)
 
```

## Step 11: run and try it

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| `PUT /products/1` `{"name":"Kopi Susu","price":25000}` | 200 | | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi Susu","price":25000}` |

Redis after the first GET, seen with `redis-cli`:

| Command | Result |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000}` |
| `TTL product:1` | `60` |
| `EXISTS product:1` (after the PUT) | `0` |

Then we stopped Redis. `GET /products/2` still answers **200** with `X-Cache: MISS`, and the log says:

```text
cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

**Now our API can** serve product GETs from Redis, and keep working even when Redis is down.

## Step 12: our first middleware

**What it is for:** middleware puts code that is the same for **every** request in one place. For example logging, giving a request an ID, or rejecting a request. The handler doesn't need to know anything about it.

**Problem:** so far `gin.Default()` has attached two built-in middleware: `Logger` (colored logs in the terminal) and `Recovery` (catches panics). We use them without knowing how they work, and we can't control what the log contains.

In this step we write the simplest **logger of our own**, with plain `log.Printf`:

```go
// Logger logs one line for every request: method, path, status, and duration.
func Logger() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now() // 1. runs BEFORE the handler

		c.Next() // 2. run the handler

		// 3. runs AFTER the handler: the status and duration are known
		log.Printf("%s %s -> %d (%v)", c.Request.Method, c.Request.URL.Path, c.Writer.Status(), time.Since(start))
	}
```

## Step 12: how `c.Next()` works

Middleware is a `func(c *gin.Context)` function, just like a handler. The difference is `c.Next()`:

| Part | When it runs | Example in `Logger` |
| --- | --- | --- |
| code **before** `c.Next()` | when the request comes in | note the start time |
| `c.Next()` | runs the next middleware and the handler | the product handler does its work |
| code **after** `c.Next()` | when the handler has finished | the status and duration are known |

That is why `c.Writer.Status()` is only useful **after** `c.Next()`. Before the handler runs, there is no status yet.

## Step 12: attaching the middleware

In `main.go`, `gin.Default()` is replaced by `gin.New()` (an empty router), and we attach the middleware ourselves with `r.Use`:

```diff
 	"toko/internal/config"
 	"toko/internal/handler"
+	"toko/internal/middleware"
 	"toko/internal/model"
 	"toko/internal/repository"
@@ ... @@
 	h := handler.NewProductHandler(svc)
 
-	r := gin.Default()
+	r := gin.New() // empty, no built-in middleware
+	// same order as gin.Default(): Logger first, then Recovery
+	r.Use(middleware.Logger(), gin.Recovery())
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

| Way | Middleware attached |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | none, we attach our own |

The order in `r.Use` matters: what is attached first sits on the **outside**. `Logger` is outside `Recovery`, so a request that panics is still logged (with status 500). `r.Use` must also be called **before** the routes are registered.

## Step 12: run and try it

```bash
curl localhost:8080/products
curl localhost:8080/products/99
curl -X POST localhost:8080/products -d '{"name":""}'
curl localhost:8080/nope
```

The log in the server terminal, one line per request:

```text
2026/12/23 17:22:30 GET /products -> 200 (3.484828ms)
2026/12/23 17:22:30 GET /products/99 -> 404 (1.212035ms)
2026/12/23 17:22:30 POST /products -> 400 (114.613µs)
2026/12/23 17:22:30 GET /nope -> 404 (784ns)
```

`GET /nope` is logged too, even though the route doesn't exist. Global middleware also runs for 404 requests.

The full explanation is in [Golang Gin: Middleware](#gin--middleware).

**Now our API can** run our own code before and after every handler.

## Step 13: request ID

**Problem:** step 12's log is plain text. With thousands of requests per minute, when a client reports "I just got an error", we can't tell which log line is theirs.

The fix has two parts:

1. **Request ID:** every request gets a unique ID. The ID is sent to the client in the `X-Request-ID` header and written in the log.
2. **Structured logs** with `log/slog` (built into Go): every value has a name (`status=404`), so it is easy to search and easy for programs to read.

```go
// RequestID gives every request an ID. If the client already sent an
// X-Request-ID header, that ID is used; otherwise a random ID is made.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 { // don't trust the client's ID: limit its length
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b) // 16 hex characters
		}
		c.Set("request_id", id)      // for the logger and handlers
		c.Header("X-Request-ID", id) // for the client, set BEFORE c.Next()
		c.Next()
	}
}
```

The header is set **before** `c.Next()`. Once the handler writes the body, the headers are already sent and can't be added to.

## Step 13: a logger with slog

```go
// Logger writes one structured log line (key=value) for every request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx and 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // route pattern, e.g. /products/:id
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"), // set by the RequestID middleware
		)
	}
}
```

- `route` holds the route **pattern** (`/products/:id`), not the real path (`/products/2`). That makes the log easy to group by endpoint.
- The log level follows the status: 2xx `INFO`, 4xx `WARN`, 5xx `ERROR`.
- `c.GetString("request_id")` reads the value `RequestID` stored with `c.Set`.

## Step 13: main.go

```diff
 	"context"
 	"log"
+	"log/slog"
+	"os"
 
 	"github.com/gin-gonic/gin"
@@ ... @@
 	h := handler.NewProductHandler(svc)
 
+	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
+
 	r := gin.New() // empty, no built-in middleware
-	// same order as gin.Default(): Logger first, then Recovery
-	r.Use(middleware.Logger(), gin.Recovery())
+	// RequestID first, so the ID exists when Logger writes the log
+	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

`RequestID` is attached first, so the ID already exists when `Logger` writes the log at the end of the request.

## Step 13: run and try it

| Request | `X-Request-ID` header in the response |
| --- | --- |
| `GET /products/2` | `2b29b9a90b85c2dc` (made by the server) |
| `GET /products/99` with the header `X-Request-ID: abc-123` | `abc-123` (from the client) |

The log in the server terminal:

```text
time=2026-12-23T17:22:56.476+07:00 level=INFO msg=request method=GET path=/products/2 route=/products/:id status=200 latency=635.904µs request_id=2b29b9a90b85c2dc
time=2026-12-23T17:22:56.487+07:00 level=WARN msg=request method=GET path=/products/99 route=/products/:id status=404 latency=2.316598ms request_id=abc-123
time=2026-12-23T17:22:56.496+07:00 level=WARN msg=request method=POST path=/products route=/products status=400 latency=145.067µs request_id=12645194f2413e8c
time=2026-12-23T17:22:56.503+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=901ns request_id=ce1e34ea33f0096f
```

A client reporting a problem just gives the ID from its header, for example `abc-123`, and we search the log for `request_id=abc-123`. The route `/nope` doesn't exist, so `route=""`.

**Now our API can** trace every request in the log with an ID the client knows too.

## Step 14: panic, 404, and 405 in JSON

**What it is for:** API clients (a frontend, a mobile app) always read the response as JSON. If even one kind of error comes in another shape, their parser breaks.

**Problem:** to test this, we temporarily added a route `GET /boom` that calls `panic("demo")` (this route is not in the final code). The result with step 13's code:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | empty |
| `GET /nope` (no such route) | 404 | `404 page not found` (plain text) |
| `PATCH /products` (wrong method) | 404 | `404 page not found` (plain text) |

None of the three is JSON. The last row is also wrong: the path `/products` exists, only the method is wrong. The right answer is **405 Method Not Allowed**.

## Step 14: handlers for panic, 404, 405

Three new functions in `response.go`, all using `fail` so the JSON has the same shape:

```go
// Panic is called by gin.CustomRecovery on a panic. The panic value is already logged
// by Recovery; the client only gets a general message.
func Panic(c *gin.Context, recovered any) {
	c.Abort() // stop the rest of the chain
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

// NoRoute: a path with no route at all
func NoRoute(c *gin.Context) {
	fail(c, http.StatusNotFound, "route_not_found", "route not found")
}

// NoMethod: the path exists, but the method is wrong (e.g. PATCH /products)
func NoMethod(c *gin.Context) {
	fail(c, http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed")
}
```

`Panic` is called by Recovery. The panic value (`demo`) and the stack trace are still written to the server log, but they are never sent to the client.

## Step 14: main.go

```diff
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
 
-	r := gin.New() // empty, no built-in middleware
+	r := gin.New()                  // empty, no built-in middleware
+	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
 	// RequestID first, so the ID exists when Logger writes the log
-	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
+	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.CustomRecovery(handler.Panic))
+	r.NoRoute(handler.NoRoute)   // 404 as JSON
+	r.NoMethod(handler.NoMethod) // 405 as JSON
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

| Line | What it does |
| --- | --- |
| `gin.CustomRecovery(handler.Panic)` | the same as `gin.Recovery()`, but we write the response |
| `HandleMethodNotAllowed = true` | the default is `false`, so a wrong method is answered with 404 |
| `r.NoRoute(...)` | called when no route matches |
| `r.NoMethod(...)` | called when the path exists but the method is wrong |

## Step 14: run and try it

With the same temporary `/boom` route:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |

The 405 response also carries an `Allow: GET, POST` header, filled in by Gin automatically. The log:

```text
time=2026-12-23T17:23:53.822+07:00 level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=516.204µs request_id=2e71831a8487dbf5
time=2026-12-23T17:23:53.828+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=40.195µs request_id=593517941c209236
time=2026-12-23T17:23:53.833+07:00 level=WARN msg=request method=PATCH path=/products route="" status=405 latency=39.405µs request_id=bbd2fe78278489fa
```

The request that panicked is still logged with status 500, because `Logger` is attached outside Recovery. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

**Now our API can** answer with JSON in every case, including panics and wrong addresses.

## Step 15: central error handling

**Problem:** every handler calls `failErr` itself, and `failErr` calls `c.Error(err)` for a 500. Since step 12 we use our own logger, and **nothing reads `c.Errors` anymore**. A test with step 14's code: PostgreSQL is stopped, then `GET /products`:

| What we see | Content |
| --- | --- |
| Response | `500 {"error":{"code":"internal","message":"something went wrong"}}` |
| Our log | `level=ERROR msg=request ... status=500 ... request_id=3473aabca807e57c` |
| The cause | not in our log, only in GORM's log, with no request ID |

We know there was a 500, but not **why**.

## Step 15: the idea

Handlers stop writing error responses. A handler only **records** the error with `c.Error(err)`, then does `return`. One middleware reads that record **after** `c.Next()` and writes the answer.

| | Before | After |
| --- | --- | --- |
| In the handler | `failErr(c, err)` | `c.Error(err)` then `return` |
| Who picks the status | `failErr`, called from every handler | the `ErrorHandler` middleware, one place |
| Details of a 500 | lost | in the log, together with `request_id` |

`c.Error` does **not** write a response and does **not** stop the handler. That is why the `return` after it is required.

## Step 15: the ErrorHandler middleware

A new file `internal/middleware/errors.go`:

```go
// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the answer from the last error
		err := c.Errors.Last().Err
		if errors.Is(err, model.ErrNotFound) {
			writeError(c, http.StatusNotFound, "not_found", "product not found")
			return
		}

		// 4. any other error: details only go to the log, the client gets a general message
		log.Error("request failed", "error", err, "request_id", c.GetString("request_id"))
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: the same shape as fail in the handler {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}
```

`model.ErrNotFound` is a **sentinel error**: one fixed error value, made once with `errors.New` in `internal/model/product.go` (since step 6). The repository returns it, the service passes it on, and here `errors.Is` recognises it. `errors.Is` still finds it even after `c.Error` has wrapped the error.

## Step 15: handler and Recovery

In the handler, every `failErr(c, err)` is replaced by `c.Error(err)`:

```diff
 	if err != nil {
-		failErr(c, err)
+		c.Error(err) // the ErrorHandler middleware answers
 		return
@@ ... @@
 	if err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
@@ ... @@
 	if err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
@@ ... @@
 	if err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
@@ ... @@
 	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
```

`failErr` is removed from `response.go`. A panic also becomes a normal error, so it goes the same way:

```diff
 	"errors"
+	"fmt"
 	"net/http"
@@ ... @@
 	"github.com/go-playground/validator/v10"
-
-	"toko/internal/model"
 )
@@ ... @@
 
-// failErr: turns a service error into an HTTP status
-func failErr(c *gin.Context, err error) {
-	if errors.Is(err, model.ErrNotFound) {
-		fail(c, http.StatusNotFound, "not_found", "product not found")
-		return
-	}
-	_ = c.Error(err) // the details only go to the log, never to the client
-	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
-}
-
 // paramID reads :id. If it is not a number, a 400 response is already sent.
@@ ... @@
 
-// Panic is called by gin.CustomRecovery on a panic. The panic value is already logged
-// by Recovery; the client only gets a general message.
+// Panic is called by gin.CustomRecovery on a panic. The panic is recorded as a
+// normal error, then the ErrorHandler middleware answers 500.
 func Panic(c *gin.Context, recovered any) {
+	c.Error(fmt.Errorf("panic: %v", recovered))
 	c.Abort() // stop the rest of the chain
-	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
 }
```

## Step 15: middleware order

```diff
 	r := gin.New()                  // empty, no built-in middleware
 	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
-	// RequestID first, so the ID exists when Logger writes the log
-	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.CustomRecovery(handler.Panic))
+	r.Use(
+		middleware.RequestID(),            // 1. ID first, so every log has a request_id
+		middleware.Logger(logger),         // 2. one log line per request
+		middleware.ErrorHandler(logger),   // 3. c.Errors -> JSON response
+		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
+	)
 	r.NoRoute(handler.NoRoute)   // 404 as JSON
 	r.NoMethod(handler.NoMethod) // 405 as JSON
```

Remember, what is attached first sits on the **outside**, like the layers of an onion:

```text
RequestID → Logger → ErrorHandler → Recovery → handler
```

- `ErrorHandler` must be outside `Recovery`. On a panic, Recovery calls `c.Error`, then `ErrorHandler` writes the 500 response.
- `Logger` is outside `ErrorHandler`, so the log records the final status `ErrorHandler` picked.

## Step 15: run and try it

The responses to the client don't change:

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `GET /boom` (temporary route, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /products`, PostgreSQL stopped | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

The difference is in the log. Now the cause of a 500 is logged with the same `request_id` as its request line:

```text
level=ERROR msg="request failed" error="panic: demo" request_id=70f0ebd9017a0c27
level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=354.032µs request_id=70f0ebd9017a0c27
level=ERROR msg="request failed" error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused" request_id=ce481ac6ad996763
level=ERROR msg=request method=GET path=/products route=/products status=500 latency=543.78µs request_id=ce481ac6ad996763
```

(The `time=...` prefix is removed so the lines fit.) The database message never reaches the client.

**Now our API can** log the cause of every 500, and handlers don't need to know how to answer errors.

## Step 16: AppError

**Problem:** the `ErrorHandler` middleware only knows one error, `ErrNotFound`. Other errors are still answered in many places:

| Case | Who answers in step 15 |
| --- | --- |
| invalid input | `failBind` in the handler |
| id is not a number | `paramID` calls `fail` |
| no such route, wrong method | `NoRoute`, `NoMethod` call `fail` |
| product not found, database error, panic | the `ErrorHandler` middleware |

There are still two ways of answering an error. We want **only one**: everything goes through `c.Error`, and only `ErrorHandler` writes the response.

The catch is that `ErrorHandler` can't guess that "id is not a number" should be answered with 400 and the code `bad_request`. The error itself has to **carry** that answer.

## Step 16: two kinds of error

| | Sentinel error | `AppError` |
| --- | --- | --- |
| Made with | `errors.New("product not found")` | `apperror.New(400, "bad_request", "id must be a number", err)` |
| Defined in | `internal/model` (once, as the variable `ErrNotFound`) | the type is in `internal/apperror`, the value is made where the error happens |
| Holds | only a message | the HTTP status, `code`, `message`, and the original cause |
| Used by | repository and service: "the data isn't there" | handler and service: "answer the client with this status" |
| Recognised by `ErrorHandler` with | `errors.Is(err, model.ErrNotFound)` | `errors.As(err, &appErr)` |

Sentinels are still used for general cases that know nothing about HTTP. `AppError` is used when whoever makes the error already knows the answer for the client.

## Step 16: the apperror package

A new file `internal/apperror/apperror.go`:

```go
package apperror

// AppError: an error that already knows its answer for the client.
// Made in a handler or service when a special status is needed, e.g. 400 or 409.
type AppError struct {
	Status  int    // HTTP status, e.g. 400
	Code    string // for client programs to read, e.g. "bad_request"
	Message string // for humans to read
	Err     error  // the original cause (may be nil), only for the log
}

// Error makes *AppError satisfy the error interface
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap lets errors.Is and errors.As see the original cause
func (e *AppError) Unwrap() error { return e.Err }

// New: a short way to make an AppError
func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```

- Because it has an `Error() string` method, `*AppError` is a normal `error` and can be passed to `c.Error`.
- `Unwrap` lets `errors.Is` see the original cause, stored in `Err`.
- `Err` is only for the log. Only `Code` and `Message` are sent to the client.

## Step 16: ErrorHandler maps every error (1/2)

```go
// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		default:
			// 4. any other error: details only go to the log, the client gets a general message
			log.Error("request failed", "error", last.Err, "request_id", c.GetString("request_id"))
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}
```

## Step 16: ErrorHandler maps every error (2/2)

The `switch` is read from the top. **The first match wins:**

| Error | Status | `code` |
| --- | --- | --- |
| `*apperror.AppError` | that error's `Status` | that error's `Code` |
| `validator.ValidationErrors` (a `binding` rule is broken) | 400 | `validation_failed` + `fields` |
| any other binding error (broken JSON, wrong type) | 400 | `bad_request` |
| `model.ErrNotFound` | 404 | `not_found` |
| anything else | 500 | `internal`, details only in the log |

The `default` branch is the safety net. An unknown error always becomes a 500 with a general message. We never send `err.Error()` to the client.

The old body of `failBind` moves into a small function `fieldErrors` in the same file, unchanged.

## Step 16: uniform handlers

Errors from `ShouldBind...` are marked with `SetType(gin.ErrorTypeBind)`, so `ErrorHandler` knows they are input mistakes from the client:

```diff
 	if err := c.ShouldBindQuery(&q); err != nil {
-		failBind(c, err)
+		c.Error(err).SetType(gin.ErrorTypeBind) // mark it: a binding error
 		return
@@ ... @@
 	if err := c.ShouldBindJSON(&in); err != nil {
-		failBind(c, err)
+		c.Error(err).SetType(gin.ErrorTypeBind)
 		return
@@ ... @@
 	if err := c.ShouldBindJSON(&in); err != nil {
-		failBind(c, err)
+		c.Error(err).SetType(gin.ErrorTypeBind)
 		return
```

`response.go` now doesn't write error responses at all. Code that needs a special status makes an `AppError`:

```go
// paramID reads :id. If it is not a number, the error is already recorded with c.Error.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))
		return 0, false
	}
	return id, true
}

// Panic is called by gin.CustomRecovery on a panic. The panic is recorded as a
// normal error, then the ErrorHandler middleware answers 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // stop the rest of the chain
}

// NoRoute: a path with no route at all
func NoRoute(c *gin.Context) {
	c.Error(apperror.New(http.StatusNotFound, "route_not_found", "route not found", nil))
}

// NoMethod: the path exists, but the method is wrong (e.g. PATCH /products)
func NoMethod(c *gin.Context) {
	c.Error(apperror.New(http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed", nil))
}
```

## Step 16: run and try it

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{bad` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |
| `GET /boom` (temporary route, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

For the client nothing changes. For us, changing the shape of error responses now takes **one file**. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

**Now our API can** answer every kind of error from one place, and a handler just writes `c.Error(err)` and then `return`.

## Step 17: CORS

**What it is for:** letting a frontend at another address (for example React at `http://localhost:3000`) call our API from the **browser**.

**Problem:** a browser only lets JavaScript read responses from the same address (origin). For a `POST` with a JSON body, the browser first sends a **preflight**: an `OPTIONS` request that asks "may I?". A test with step 16's code, imitating the browser with curl:

```bash
curl -i -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

There is no `Access-Control-Allow-Origin` header, so the browser blocks that `POST`. The browser console only shows "CORS error". A plain GET is also answered without that header, so JavaScript may not read the result.

## Step 17: gin-contrib/cors

No need to write it ourselves. Use the official library from gin-contrib:

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

(v1.7.10 and later require Go 1.26.10 or newer.) The list of origins comes from the config, so development and production can differ without changing the code:

```diff
 cache:
   ttl: 60s # how long one product stays in Redis
+cors:
+  origins: # websites (frontends) allowed to call this API from a browser
+    - "http://localhost:3000"
```

```diff
 	Redis    RedisConfig    `mapstructure:"redis"`
 	Cache    CacheConfig    `mapstructure:"cache"`
+	CORS     CORSConfig     `mapstructure:"cors"`
 }
 
@@ ... @@
 }
 
+type CORSConfig struct {
+	Origins []string `mapstructure:"origins"`
+}
+
 // Load reads the config file, then APP_... env vars override the same keys.
 func Load(path string) (*Config, error) {
```

## Step 17: attaching CORS

```diff
 	"log/slog"
 	"os"
+	"time"
 
+	"github.com/gin-contrib/cors"
 	"github.com/gin-gonic/gin"
 	"github.com/redis/go-redis/v9"
@@ ... @@
 		middleware.ErrorHandler(logger),   // 3. c.Errors -> JSON response
 		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
+		cors.New(cors.Config{ // 5. permission for frontends on other domains
+			AllowOrigins:  cfg.CORS.Origins, // from config.yaml
+			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
+			AllowHeaders:  []string{"Content-Type"},
+			ExposeHeaders: []string{"X-Request-ID"}, // headers JavaScript may read
+			MaxAge:        10 * time.Minute,         // the browser keeps the preflight result
+		}),
 	)
 	r.NoRoute(handler.NoRoute)   // 404 as JSON
```

| Field | Response header | What it means to the browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | which websites are allowed |
| `AllowMethods` | `Access-Control-Allow-Methods` | allowed methods (answered in the preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | headers the frontend may send |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | response headers JavaScript may read |
| `MaxAge` | `Access-Control-Max-Age: 600` | the preflight result is kept for 600 seconds |

CORS is attached **globally** with `r.Use`. A preflight has no route of its own, so group middleware would never answer it.

## Step 17: run and try it

| Request | Status | CORS headers in the response |
| --- | --- | --- |
| preflight `OPTIONS /products`, `Origin: http://localhost:3000` | 204 | `Allow-Origin: http://localhost:3000`, `Allow-Methods: GET,POST,PUT,DELETE`, `Allow-Headers: Content-Type`, `Max-Age: 600` |
| the same preflight, `Origin: https://evil.com` | 403 | none, empty body |
| `GET /products/1`, `Origin: http://localhost:3000` | 200 | `Allow-Origin: http://localhost:3000`, `Expose-Headers: X-Request-Id` |
| `GET /products/1`, `Origin: https://evil.com` | 403 | none |
| `GET /products/1` without `Origin` (curl, Postman, another server) | 200 | none, and none is needed |

CORS only applies in the browser. curl and other apps don't send `Origin`, so they are not affected. That is why **CORS is not API security**. The security is login (steps 19 and 20) and the rate limit (step 18). The full explanation is in [Golang Gin: Middleware](#gin--middleware).

**Now our API can** be called from a frontend at another address, only from the websites we allow.

## Step 18: rate limit

**Problem:** one client (or bot) can send thousands of requests per second and make the API slow for everyone.

We cap the number of requests **per IP per minute** with `redis_rate`. The count lives in Redis, so it stays right even when there are several servers later.

```bash
go get github.com/go-redis/redis_rate/v10
```

```go
// RateLimit caps the number of requests per IP. The count lives in Redis,
// so it stays right even with more than one server running.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key = client IP; redis_rate itself adds the "rate:" prefix in Redis
		res, err := limiter.Allow(c.Request.Context(), c.ClientIP(), limit)
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis is in trouble: still serve the request
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: how many seconds the client must wait
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests",
			}})
			return
		}
		c.Next()
	}
}
```

This middleware can **reject** a request: `c.AbortWithStatusJSON` stops the chain, so the handler doesn't run. The 429 response is written right here. The `ErrorHandler` middleware sees that the response is already written (`c.Writer.Written()`) and doesn't overwrite it.

## Step 18: adding the middleware

`config.yaml` gets `rate.per_minute: 60`, and `config.go` gets `RateConfig`. In `main.go`:

```diff
 	"github.com/gin-contrib/cors"
 	"github.com/gin-gonic/gin"
+	"github.com/go-redis/redis_rate/v10"
 	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
@@ ... @@
 	r := gin.New()                  // empty, no built-in middleware
 	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
+	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
 	r.Use(
 		middleware.RequestID(),            // 1. ID first, so every log has a request_id
@@ ... @@
 			MaxAge:        10 * time.Minute,         // the browser keeps the preflight result
 		}),
+		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. request limit per IP
 	)
 	r.NoRoute(handler.NoRoute)   // 404 as JSON
```

`SetTrustedProxies(nil)` matters. By default Gin trusts the `X-Forwarded-For` header from anyone, so a client could fake its IP and slip past the limit. (That is also what the `You trusted all proxies` warning, shown at every server start until now, means.)

The rate limit is attached after CORS. Browser preflights are already answered by CORS, so they are not counted.

## Step 18: run and try it

To see it quickly, the limit is lowered to 3 per minute through an env var:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

| Request no. | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- |
| 1 | 200 | 2 | |
| 2 | 200 | 1 | |
| 3 | 200 | 0 | |
| 4 | 429 | 0 | 20 |

The 4th response: `{"error":{"code":"rate_limited","message":"too many requests"}}`.

A fifth request with a fake `X-Forwarded-For: 1.2.3.4` header still gets **429**, because the IP can't be faked. The meaning of the `Retry-After` header is covered in [Golang Gin: Headers](#gin--header), and how limits work in [Rate Limit Concepts](#rate-limit--pengantar).

**Now our API can** turn away clients that send too many requests, with the same rule on every server.

## Step 19: users, register, and login

**Problem:** anyone can change and delete products. A test with step 18's code, with no login at all:

```bash
curl -i -X DELETE localhost:8080/products/3
```

```text
HTTP/1.1 204 No Content
```

The product is deleted right away. We need **accounts**: only logged-in users may write data. The next two steps:

| Step | What is added |
| --- | --- |
| 19 (this one) | a user table, register, login with a bcrypt-hashed password |
| 20 | a JWT token at login, then middleware that requires the token for POST, PUT, DELETE |

```bash
go get golang.org/x/crypto/bcrypt
```

## Step 19: the User model

```go
package model

import "errors"

// User: an account that may change data. The password is never stored as is.
type User struct {
	ID           int64  `json:"id" gorm:"primaryKey"`
	Email        string `json:"email" gorm:"size:255;uniqueIndex;not null"`
	PasswordHash string `json:"-" gorm:"not null"` // json:"-": never sent to the client
}

// AuthInput: the body for register and login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt only reads 72 bytes
}

// ErrEmailTaken: returned by the repository when the email is already registered
var ErrEmailTaken = errors.New("email already registered")
```

- `PasswordHash` has the tag `json:"-"`, so it is never sent to the client.
- `uniqueIndex` makes PostgreSQL reject the same email twice.
- `max=72` because bcrypt only reads the first 72 bytes of a password.
- `ErrEmailTaken` is a new sentinel, just like `ErrNotFound`: made once with `errors.New` in the `model` package.

## Step 19: why bcrypt

**A password must never be stored as it is.** If the database leaks, every password leaks with it. What we store is a **hash**:

| | Content of the `password_hash` column |
| --- | --- |
| The real password | `rahasia123` (not stored) |
| What bcrypt stores | `$2a$10$LsAJsDS5gcBQDCvmV.jnveddaVa3MbZAp35iFpdnM0npx.IDtQFT.` |

- A hash is **one-way**: it can't be turned back into the password.
- Every hash uses a random **salt**, so two users with the same password get different hashes.
- `$10$` is the **cost**: bcrypt is slow on purpose, so an attacker can't try millions of passwords per second.

## Step 19: the user repository

```go
// UserRepository: how users are stored
type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	ByEmail(ctx context.Context, email string) (model.User, error)
}

type gormUserRepo struct {
	db *gorm.DB
}

func NewGormUser(db *gorm.DB) UserRepository {
	return &gormUserRepo{db: db}
}

func (r *gormUserRepo) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // the email already exists (uniqueIndex)
		return model.ErrEmailTaken
	}
	return err
}

func (r *gormUserRepo) ByEmail(ctx context.Context, email string) (model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.User{}, model.ErrNotFound
	}
	return u, err
}
```

`gorm.ErrDuplicatedKey` only appears when GORM is opened with `TranslateError: true` (see `main.go` later). Without it, the error is a raw PostgreSQL message.

## Step 19: the auth service (1/2)

```go
// AuthService: register and login
type AuthService struct {
	users repository.UserRepository
}

// errBadLogin: an unknown email and a wrong password get exactly the same answer
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository) *AuthService {
	return &AuthService{users: users}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: a one-way hash with a random salt. It can't be turned back into the password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel from the repository -> a 409 answer
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}
```

- `bcrypt.GenerateFromPassword` makes the hash and its salt in one go.
- The email is stored in lowercase, so `Budi@Example.com` and `budi@example.com` count as the same.
- The repository returns the sentinel `model.ErrEmailTaken`. The service knows what it means for the client, so the service turns it into a 409 `AppError`. The original cause is still kept in `Err`.

## Step 19: the auth service (2/2)

```go
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.User, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		return model.User{}, errBadLogin // don't reveal that the email is not registered
	}
	if err != nil {
		return model.User{}, err
	}
	// compare the password with the stored hash
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return model.User{}, errBadLogin
	}
	return u, nil
}
```

`errBadLogin` is one `AppError` made once above `NewAuthService`. An unknown email and a wrong password both return it. If the messages were different, an attacker could guess which emails are registered.

## Step 19: handler

```go
func (h *AuthHandler) Register(r gin.IRouter) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, u)
}

func (h *AuthHandler) login(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"message": "login ok", "user": u})
}
```

The handler only does `c.Error(err)` and then `return`. **`ErrorHandler` doesn't need to change at all**: the 409 and 401 errors already carry their own status and code. This is what the `AppError` from step 16 is for.

## Step 19: main.go

```diff
 	gin.SetMode(cfg.Server.Mode)
 
-	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
+	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
+		TranslateError: true, // PostgreSQL "duplicate key" error -> gorm.ErrDuplicatedKey
+	})
 	if err != nil {
 		log.Fatalf("open database: %v", err)
 	}
-	// create the products table from the Product struct (fine for learning)
-	if err := db.AutoMigrate(&model.Product{}); err != nil {
+	// create the products and users tables from their structs (enough for learning)
+	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
 		log.Fatalf("migrate: %v", err)
 	}
@@ ... @@
 	svc := service.NewProductService(repo, rdb, cfg.Cache)
 	h := handler.NewProductHandler(svc)
+	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))
 
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
@@ ... @@
 	r.NoMethod(handler.NoMethod) // 405 as JSON
 	h.Register(r)
+	authH.Register(r)
 	r.Run(cfg.Server.Addr)
 }
```

## Step 19: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi@example.com","password":"rahasia123"}` | 201 | `{"id":1,"email":"budi@example.com"}` |
| the same register again | 409 | `{"error":{"code":"email_taken","message":"email already registered"}}` |
| `POST /auth/register` `{"email":"bukan-email","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}}` |
| `POST /auth/login` with the right password | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |
| `POST /auth/login` with a wrong password | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/login` with an unregistered email | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |

The register and login responses never contain `password_hash`. Login can already check the password, but it **doesn't give back anything yet** that can be used in the next request. That is step 20's job. A fuller example project with bcrypt is in [Example Project: Shop API Project (Gin)](#gin-project--readme-md).

**Now our API can** register users and check passwords safely.

## Step 20: JWT token

**Problem:** login in step 19 only answers "login ok". HTTP doesn't remember anything between requests, so the next request (for example `DELETE /products/3`) can't prove that its sender has logged in.

The fix is a **token**. When login succeeds, the server gives a token. The client sends that token in a header on every following request:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

A **JWT** is a token that holds data (for example the user ID and the expiry time) plus a **signature**. The signature is made with a secret only the server knows. If the token's content changes even slightly, the signature no longer matches and the token is rejected.

```bash
go get github.com/golang-jwt/jwt/v5
```

The secret and the token lifetime go into the config:

```diff
 rate:
   per_minute: 60 # request limit per IP per minute
+auth:
+  secret: "ganti-dengan-rahasia-panjang" # in production set it with the APP_AUTH_SECRET env var
+  token_ttl: 15m # the token is valid for 15 minutes
```

## Step 20: making and checking tokens

`AuthService` now takes a `config.AuthConfig`, and `Login` returns a token instead of the user:

```go
// newToken makes a JWT holding the user ID, signed with the secret (HS256)
func (s *AuthService) newToken(userID int64) (string, error) {
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(userID, 10), // who owns the token
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // after this the token is rejected
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))
}

// ParseToken checks the signature and expiry, then returns the user ID
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	}, jwt.WithValidMethods([]string{"HS256"})) // reject tokens with another algorithm
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

- `Subject` holds the user ID, `ExpiresAt` the expiry time. The library checks `exp` automatically.
- `WithValidMethods` rejects tokens that use another algorithm. Without it, an attacker could send a token with an algorithm we don't expect.

## Step 20: the Auth middleware

```go
// Auth requires the header "Authorization: Bearer <token>".
// If the token is valid, the user ID is stored with c.Set("user_id", ...).
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, err := auth.ParseToken(token)
		if err != nil { // wrong signature, expired, or broken
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Next()
	}
}

func unauthorized(c *gin.Context, message string) {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
		"code": "unauthorized", "message": message,
	}})
}
```

Just like the rate limit, this middleware can **reject** a request with `AbortWithStatusJSON`, so the handler never runs.

## Step 20: only for write routes

Middleware can be attached to **a single route**, just by writing it before the handler:

```diff
 
-// Register mounts every product route on the router
-func (h *ProductHandler) Register(r gin.IRouter) {
+// Register adds all product routes to the router.
+// GET is open to everyone; POST, PUT, DELETE must pass the auth middleware first.
+func (h *ProductHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
 	g := r.Group("/products")
@@ ... @@
 	g.GET("/:id", h.get)
-	g.POST("", h.create)
-	g.PUT("/:id", h.update)
-	g.DELETE("/:id", h.delete)
+	g.POST("", auth, h.create)
+	g.PUT("/:id", auth, h.update)
+	g.DELETE("/:id", auth, h.delete)
 }
```

In `main.go`, the `Auth` middleware is created and passed to `Register`. CORS also has to allow the `Authorization` header:

```diff
 	h := handler.NewProductHandler(svc)
-	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))
+	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
+	authH := handler.NewAuthHandler(authSvc)
 
@@ ... @@
 			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
-			AllowHeaders:  []string{"Content-Type"},
+			AllowHeaders:  []string{"Content-Type", "Authorization"},
 			ExposeHeaders: []string{"X-Request-ID"}, // headers JavaScript may read
@@ ... @@
 	)
-	r.NoRoute(handler.NoRoute)   // 404 as JSON
-	r.NoMethod(handler.NoMethod) // 405 as JSON
-	h.Register(r)
+	r.NoRoute(handler.NoRoute)              // 404 as JSON
+	r.NoMethod(handler.NoMethod)            // 405 as JSON
+	h.Register(r, middleware.Auth(authSvc)) // auth for the write routes
 	authH.Register(r)
```

## Step 20: run and try it

```bash
curl -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4MDc5NTE0LCJpYXQiOjE3OTgwNzg2MTR9.5TfQHFaxTWp8nOuA1joKX-tt04GPVD1_l1ElPFA_FwY"}
```

The middle part of the token (between the dots) is just base64, not a secret. It holds: `{"sub":"1","exp":1798079514,"iat":1798078614}`. Never put secret data in a JWT.

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST /products` with the token from login | 201 | `{"id":4,"name":"Roti","price":12000}` |
| `POST /products` with the token changed by one letter | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `DELETE /products/4` with an expired token (`APP_AUTH_TOKEN_TTL=1s`, wait 2 seconds) | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `GET /products/1` without a token | 200 | `{"id":1,"name":"Kopi","price":20000}` |

Refresh tokens, logout, and how to store the token on the client are covered in [JWT Concepts](#jwt--pengantar) and [JWT Middleware](#jwt--middleware).

**Now our API can** allow data changes only for users who have logged in.

## Step 21: a time limit per request

**What it is for:** stopping one slow query from holding the client and a database connection without limit. It is better to answer `504` after a few seconds than to make the client wait forever.

**Problem:** to test this, the `products` table is locked from `psql` for 8 seconds, as if another query were very slow:

```sql
BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;
```

With step 20's code, `GET /products` waits too. A curl limited to 6 seconds (`--max-time 6`) gives up without getting any answer:

| What we measured | Result |
| --- | --- |
| Time | 6.0 seconds, then curl gives up |
| Status | none (curl records `000`) |
| curl exit code | `28` (timeout) |

The server never decides "this is taking too long". It waits as long as the database waits.

## Step 21: the Timeout middleware

```go
// Timeout gives every request a time limit. Database and Redis calls that use
// c.Request.Context() stop automatically when the time runs out.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // required: release the timer when the request ends
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
```

- `context.WithTimeout` makes a context that is **cancelled** automatically after the time `d`.
- `c.Request.WithContext(ctx)` attaches that context to the request. Since step 9, the repository uses `db.WithContext(ctx)` with the `ctx` from `c.Request.Context()`, so the query stops too.
- This middleware doesn't "kill" the handler. It only gives a cancel signal. Code that doesn't use the context won't stop.

The time limit comes from the config (`server.request_timeout: 5s`):

```diff
 
 type ServerConfig struct {
-	Addr string `mapstructure:"addr"`
-	Mode string `mapstructure:"mode"`
+	Addr           string        `mapstructure:"addr"`
+	Mode           string        `mapstructure:"mode"`
+	RequestTimeout time.Duration `mapstructure:"request_timeout"`
 }
 
```

## Step 21: mapped to 504

When the time runs out, GORM returns an error that wraps `context.DeadlineExceeded`. One new branch in `ErrorHandler`:

```diff
 
 import (
+	"context"
 	"errors"
 	"log/slog"
@@ ... @@
 		case errors.Is(last.Err, model.ErrNotFound):
 			writeError(c, http.StatusNotFound, "not_found", "product not found")
+		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
+			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
 		default:
 			// 4. any other error: details only go to the log, the client gets a general message
```

Then `Timeout` is attached last, closest to the handler:

```diff
 		}),
 		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. request limit per IP
+		middleware.Timeout(cfg.Server.RequestTimeout),              // 7. time limit per request
 	)
 	r.NoRoute(handler.NoRoute)              // 404 as JSON
```

## Step 21: run and try it

To see it quickly, the time limit is lowered to 2 seconds through an env var, then the table is locked again the same way:

```bash
APP_SERVER_REQUEST_TIMEOUT=2s go run ./cmd/api
```

| Event | Status | Time | Body |
| --- | --- | --- | --- |
| `GET /products` while the table is locked | 504 | 2.00 seconds | `{"error":{"code":"timeout","message":"server took too long to respond"}}` |
| `GET /products` after the lock is released | 200 | 4.7 ms | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":4,"name":"Roti","price":12000}]` |

```text
level=ERROR msg=request method=GET path=/products route=/products status=504 latency=2.002967825s request_id=a2c3fc8f112ebf56
level=INFO msg=request method=GET path=/products route=/products status=200 latency=4.279676ms request_id=f18bbae72a1702ca
```

The request stops at exactly 2 seconds with a clear JSON answer. The full explanation is in [Golang Gin: Context, Goroutines & Timeout](#gin--context).

**Now our API can** stop waiting for work that takes too long and tell the client clearly.

## Step 22: wiring by hand

**Problem:** `main.go` is now 79 lines and holds all the wiring: config, database, Redis, limiter, logger, two repositories, two services, two handlers, seven middleware, and the routes. It is all in one function, so it is hard to read and can't be reused anywhere else.

We tidy it with the same pattern as the service in step 7: **every component gets its own constructor**, and everything it needs comes in through parameters. A constructor like this is called a **provider**.

| New file | What it holds |
| --- | --- |
| `internal/platform/platform.go` | providers for the database, Redis, limiter, and logger |
| `internal/server/router.go` | the provider for the Gin router: middleware and routes |
| `internal/di/di.go` | one function that calls every provider in the right order |

## Step 22: platform

```go
// NewDB opens PostgreSQL. The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL "duplicate key" error -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	// create the products and users tables from their structs (enough for learning)
	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}

func NewLogger() *slog.Logger {
	return slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
}
```

It is the same as the start of step 21's `main.go`, only split per component. A function that returns a second `func()` gives a **cleanup**: a function that closes the connection when the app stops.

## Step 22: router

```go
// NewRouter sets up Gin: mode, middleware, then every route
func NewRouter(
	cfg *config.Config,
	logger *slog.Logger,
	limiter *redis_rate.Limiter,
	authSvc *service.AuthService,
	products *handler.ProductHandler,
	auth *handler.AuthHandler,
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
	r.Use(
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
		middleware.Logger(logger),         // 2. one log line per request
		middleware.ErrorHandler(logger),   // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
			AllowOrigins:  cfg.CORS.Origins, // from config.yaml
			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders:  []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{"X-Request-ID"}, // headers JavaScript may read
			MaxAge:        10 * time.Minute,         // the browser keeps the preflight result
		}),
		middleware.RateLimit(limiter, cfg.Rate),       // 6. request limit per IP
		middleware.Timeout(cfg.Server.RequestTimeout), // 7. time limit per request
	)
	r.NoRoute(handler.NoRoute)                     // 404 as JSON
	r.NoMethod(handler.NoMethod)                   // 405 as JSON
	products.Register(r, middleware.Auth(authSvc)) // auth for the write routes
	auth.Register(r)
	return r
}
```

It is the same as the end of step 21's `main.go`. The difference is that everything it needs now comes in through parameters.

## Step 22: wiring in one function

The file `internal/di/di.go` (`di` is short for dependency injection):

```go
// InitializeRouter wires every component by hand, from the bottom up.
// The second function (cleanup) closes the database and Redis when the app stops.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	// 1. outgoing connections: database, Redis, and what is built on them
	db, closeDB, err := platform.NewDB(cfg.Database)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // the database is already open: close it again before returning
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)
	logger := platform.NewLogger()

	// 2. repository -> service -> handler, the same as step 8
	productRepo := repository.NewGorm(db)
	userRepo := repository.NewGormUser(db)
	productSvc := service.NewProductService(productRepo, rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	productH := handler.NewProductHandler(productSvc)
	authH := handler.NewAuthHandler(authSvc)

	// 3. the Gin router with every middleware and route
	r := server.NewRouter(cfg, logger, limiter, authSvc, productH, authH)

	cleanup := func() {
		closeRedis()
		closeDB()
	}
	return r, cleanup, nil
```

- The order goes from the bottom up: connections first, then repositories, services, handlers, and finally the router.
- If Redis fails to open, the database that is already open is closed again before returning.
- `cleanup` closes Redis, then the database: the reverse of the order they were opened in.

## Step 22: the new main.go

```go
package main

import (
	"log"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	r, cleanup, err := di.InitializeRouter(cfg) // wire every component
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // close Redis, then the database

	r.Run(cfg.Server.Addr)
}
```

From 79 lines down to 22. The API behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

If Redis can't be reached at startup (we tried `APP_REDIS_ADDR=127.0.0.1:16391`), the server stops with a clear message:

```text
2026/12/24 09:33:07 init: redis: dial tcp 127.0.0.1:16391: i/o timeout
```

**Now our API can** be wired by one function with a clear order, and `main.go` is only 22 lines.

## Step 23: Google Wire

**Problem:** we have to write and maintain `di.go` ourselves. Every new component means working out the order, passing the right parameters, and not forgetting to close connections when something fails. The bigger the app, the easier it is to get wrong.

**Wire** writes a function like `di.go` for us. We only give it the list of providers, and Wire works out the order from each provider's parameter and result types. The result is plain Go code, with no reflection at run time.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

## Step 23: wire.go

`di.go` is deleted. It is replaced by `internal/di/wire.go`, which only holds the list of ingredients:

```go
//go:build wireinject

package di

import (
	"github.com/gin-gonic/gin"
	"github.com/google/wire"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
)

// InitializeRouter is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Database", "Redis", "Cache", "Auth"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		platform.NewLogger,
		repository.NewGorm,
		repository.NewGormUser,
		service.NewProductService,
		service.NewAuthService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
```

- The `//go:build wireinject` line keeps this file **out of** normal builds. Only the `wire` command reads it.
- `wire.FieldsOf` splits `Config` into its parts (`cfg.Database`, `cfg.Redis`, ...), just like we wrote by hand in `di.go`.

## Step 23: what wire generates

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

```go
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	logger := platform.NewLogger()
	redisConfig := cfg.Redis
	client, cleanup, err := platform.NewRedis(redisConfig)
	if err != nil {
		return nil, nil, err
	}
	limiter := platform.NewLimiter(client)
	databaseConfig := cfg.Database
	db, cleanup2, err := platform.NewDB(databaseConfig)
	if err != nil {
		cleanup()
		return nil, nil, err
	}
	userRepository := repository.NewGormUser(db)
	authConfig := cfg.Auth
	authService := service.NewAuthService(userRepository, authConfig)
	productRepository := repository.NewGorm(db)
	cacheConfig := cfg.Cache
	productService := service.NewProductService(productRepository, client, cacheConfig)
	productHandler := handler.NewProductHandler(productService)
	authHandler := handler.NewAuthHandler(authService)
	engine := server.NewRouter(cfg, logger, limiter, authService, productHandler, authHandler)
	return engine, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

## Step 23: the same as the hand-written one

Compare `wire_gen.go` with `di.go` from step 22:

| | `di.go` (step 22, written by us) | `wire_gen.go` (step 23, written by Wire) |
| --- | --- | --- |
| Providers called | the same | the same |
| Opening order | database, then Redis | Redis, then database |
| If the second one fails | `closeDB()` | `cleanup()` |
| When stopping | close Redis, then the database | `cleanup2()` (database), then `cleanup()` (Redis) |
| Variable names | `productSvc`, `authH`, ... | taken from the type names: `productService`, `authHandler`, ... |

The content is the same; only the order and the variable names differ. The function's name and shape are the same too, `InitializeRouter(cfg) (*gin.Engine, func(), error)`, so **`main.go` doesn't change by a single line**. Comparing both folders with `diff -rq`:

```text
Files step22/go.mod and step23/go.mod differ
Files step22/go.sum and step23/go.sum differ
Only in step22/internal/di: di.go
Only in step23/internal/di: wire.go
Only in step23/internal/di: wire_gen.go
```

## Step 23: when an ingredient is missing

Wire fails before the program ever runs. For example, if `platform.NewRedis` is left out:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:48:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (.../internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

The API still behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Whenever you add a provider, register it in `wire.go` and run `wire ./internal/di` again. The full explanation is in [Golang Wire](#wire--pengantar).

**Now our API can** grow new components without writing wiring code by hand.

## Step 24: a server that is safe in production

**Problem:** `r.Run()` in `main.go` uses an `http.Server` with no time limits. A client that deliberately sends its headers very slowly can hold a connection forever. Also, when the server stops (a new deploy, Ctrl+C), the requests that are running are cut off at once.

First, an `http.Server` with time limits in `internal/server/http.go`:

```go
// NewHTTPServer: an http.Server with time limits, so a slow
// or malicious client can't hold a connection forever.
func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              srv.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // limit for reading the request headers
		ReadTimeout:       10 * time.Second, // limit for reading the whole request
		WriteTimeout:      15 * time.Second, // limit for writing the response
		IdleTimeout:       60 * time.Second, // idle keep-alive connections
	}
}
```

This provider is added to `wire.go`, and `InitializeRouter` is replaced by `InitializeServer`, which returns an `*http.Server`:

```diff
 
 import (
-	"github.com/gin-gonic/gin"
+	"net/http"
+
 	"github.com/google/wire"
 
@@ ... @@
 )
 
-// InitializeRouter is just a list of ingredients. The `wire` command reads this file
+// InitializeServer is just a list of ingredients. The `wire` command reads this file
 // and writes wire_gen.go: the wiring code that calls everything in order.
-func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
+func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
 	wire.Build(
 		// split Config into its parts; each provider asks only for what it needs
-		wire.FieldsOf(new(*config.Config), "Database", "Redis", "Cache", "Auth"),
+		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Auth"),
 		platform.NewDB,
 		platform.NewRedis,
@@ ... @@
 		handler.NewAuthHandler,
 		server.NewRouter,
+		server.NewHTTPServer,
 	)
 	return nil, nil, nil
```

## Step 24: graceful shutdown

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	srv, cleanup, err := di.InitializeServer(cfg) // generated by Wire
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // close Redis, then the database

	// ctx is cancelled on Ctrl+C (SIGINT) or when the platform stops the app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		log.Printf("listening on %s", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // wait for the stop signal
	log.Println("shutting down...")

	// stop taking new requests, wait for running ones (10 seconds at most)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		log.Printf("shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

The order:

1. The server runs in a goroutine, so `main` can wait for a signal.
2. Ctrl+C or `kill` (SIGTERM) cancels `ctx`.
3. `srv.Shutdown` closes the port to new requests, then waits for the running ones to finish (10 seconds at most).
4. `defer cleanup()` closes Redis and the database.

## Step 24: run and try it

We first logged in to get a token, then sent one POST that uploads slowly on purpose (a 3 KB body with `curl --limit-rate 1000`), then sent SIGTERM 1 second later:

| Time | Event |
| --- | --- |
| 09:18:12 | the POST starts uploading |
| 09:18:13 | SIGTERM sent, log: `shutting down...` |
| 09:18:13 | a new request is refused (curl can't connect) |
| 09:18:15 | the running POST still finishes: **201** `{"id":5,"name":"Roti Bakar","price":15000}` |
| 09:18:15 | log: `server stopped`, the program exits |

The request that was in progress when the server stopped still finishes correctly. Without graceful shutdown, that POST would be cut off halfway. The full explanation is in [Golang Gin: Server](#gin--server).

**Now our API can** be stopped and redeployed without cutting off running requests.

## Step 25: testing with httptest

**What it is for:** making sure the API is still correct after every code change, with a single `go test` command. These tests need no PostgreSQL, no Redis, and no running server.

**Problem:** for 24 steps, we checked every change by starting the server and sending curl requests one by one. That is slow, it is easy to miss something, and it needs a running database.

The tools, all built into Go:

| Tool | What it does |
| --- | --- |
| the `testing` package | `xxx_test.go` files hold `TestXxx(t *testing.T)` functions, run with `go test` |
| `httptest.NewRequest` | builds a fake request, with no network |
| `httptest.NewRecorder` | captures the response: status, headers, and body |
| `r.ServeHTTP(w, req)` | runs the request through the Gin router, just like the real server |

## Step 25: a router for tests

A new file, `internal/server/router_test.go`:

```go
// newTestRouter: exactly the same router as the app, but without PostgreSQL and Redis.
func newTestRouter() *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // required by cors.New
		Rate:   config.RateConfig{PerMinute: 60},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute},
	}
	// Redis is missing on purpose: every connection fails at once, with no retries.
	// The cache and the rate limit were built to keep working when Redis is down.
	rdb := redis.NewClient(&redis.Options{
		Dialer: func(ctx context.Context, network, addr string) (net.Conn, error) {
			return nil, errors.New("no redis in tests")
		},
		MaxRetries:    -1,
		DialerRetries: 1,
	})
	log.SetOutput(io.Discard) // our own "Redis is down" logs don't belong in the test output
	logging.Disable()         // nor do the logs from the go-redis library

	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
	authSvc := service.NewAuthService(nil, cfg.Auth) // the user repository is not used in this test
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache)
	return server.NewRouter(cfg, logger, platform.NewLimiter(rdb), authSvc,
		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc))
}
```

- The router is built by the same `server.NewRouter` as the app (the provider from step 22), so every middleware is tested too.
- The database is replaced by `repository.NewMemory()` from step 6. This is what the `ProductRepository` interface is for.
- Redis is replaced by a client that always fails to connect. The cache (step 11) and the rate limit (step 18) were built to keep working when Redis is down, so the tests don't need a real Redis.
- `CORS.Origins` must be filled in. Without it, our first test run failed with `panic: conflict settings: all origins disabled` from `cors.New`.

## Step 25: a token for the write routes

```go
// token makes a valid JWT for user 1, signed with the same secret
func token(t *testing.T) string {
	claims := jwt.RegisteredClaims{Subject: "1", ExpiresAt: jwt.NewNumericDate(time.Now().Add(time.Hour))}
	s, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))
	if err != nil {
		t.Fatal(err)
	}
	return s
}
```

The test makes its own JWT with the same secret as the test config (`secret` is the constant `"test-secret"` at the top of the file). The `Auth` middleware can't tell it apart from a token you get by logging in. `t.Fatal` stops the test if the token can't be created.

## Step 25: a table test (1/2)

Every row of the table is one case: the request to send, then the expected status and body.

```go
func TestProductRoutes(t *testing.T) {
	tok := token(t)
	tests := []struct {
		name   string
		method string
		path   string
		body   string
		token  string
		status int
		want   string // the exact expected body
	}{
		{"list products", "GET", "/products", "", "", 200,
			`[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]`},
		{"one product", "GET", "/products/1", "", "", 200,
			`{"id":1,"name":"Kopi","price":20000}`},
		{"product not found", "GET", "/products/99", "", "", 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"id is not a number", "GET", "/products/abc", "", "", 400,
			`{"error":{"code":"bad_request","message":"id must be a number"}}`},
		{"create without token", "POST", "/products", `{"name":"Susu","price":18000}`, "", 401,
			`{"error":{"code":"unauthorized","message":"login required"}}`},
		{"create with fake token", "POST", "/products", `{"name":"Susu","price":18000}`, "abc", 401,
			`{"error":{"code":"unauthorized","message":"invalid or expired token"}}`},
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
			`{"error":{"code":"bad_request","message":"invalid request"}}`},
		{"create ok", "POST", "/products", `{"name":"  Susu  ","price":18000}`, tok, 201,
			`{"id":3,"name":"Susu","price":18000}`},
		{"delete ok", "DELETE", "/products/2", "", tok, 204, ``},
		{"route not found", "GET", "/nope", "", "", 404,
			`{"error":{"code":"route_not_found","message":"route not found"}}`},
		{"wrong method", "PATCH", "/products", "", "", 405,
			`{"error":{"code":"method_not_allowed","message":"method not allowed"}}`},
	}
```

Adding a new case is just adding one row.

## Step 25: a table test (2/2)

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter() // a new router per case: the data always starts with Kopi and Teh

			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", "application/json")
			if tt.token != "" {
				req.Header.Set("Authorization", "Bearer "+tt.token)
			}
			w := httptest.NewRecorder() // captures the response, without opening a port
			r.ServeHTTP(w, req)

			if w.Code != tt.status {
				t.Errorf("status = %d, want %d", w.Code, tt.status)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}
```

- `t.Run` runs every row as a subtest with its own name.
- Every case uses a new router, so the data always starts with Kopi and Teh. The `delete ok` case doesn't affect the others.
- `t.Errorf` records a failure and keeps going, so a wrong status and a wrong body both show up.

## Step 25: a test for ErrorHandler

The second file, `internal/middleware/errors_test.go`, tests the `ErrorHandler` middleware on its own. Its small route only calls `c.Error`, exactly like our handlers:

```go
// Every error a handler records with c.Error must become the right status and JSON.
func TestErrorHandler(t *testing.T) {
	gin.SetMode(gin.TestMode)
	tests := []struct {
		name   string
		err    error
		status int
		want   string
	}{
		{"AppError carries its own answer",
			apperror.New(409, "email_taken", "email already registered", nil), 409,
			`{"error":{"code":"email_taken","message":"email already registered"}}`},
		{"sentinel ErrNotFound, even when wrapped",
			fmt.Errorf("get product 9: %w", model.ErrNotFound), 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"timeout",
			fmt.Errorf("query: %w", context.DeadlineExceeded), 504,
			`{"error":{"code":"timeout","message":"server took too long to respond"}}`},
		{"other error: details are not sent",
			errors.New("wrong database password"), 500,
			`{"error":{"code":"internal","message":"something went wrong"}}`},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := gin.New()
			r.Use(middleware.ErrorHandler(slog.New(slog.NewTextHandler(io.Discard, nil))))
			r.GET("/", func(c *gin.Context) {
				c.Error(tt.err) // exactly like our handlers
			})
```

The end of it (checking `w.Code` and `w.Body`) is the same as in the router test. This test guards the error mapping from steps 15, 16, and 21: sentinels, `AppError`, and timeouts.

## Step 25: run and try it

```bash
go test -v ./...
```

```text
--- PASS: TestErrorHandler (0.00s)
    --- PASS: TestErrorHandler/AppError_carries_its_own_answer (0.00s)
    --- PASS: TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped (0.00s)
    --- PASS: TestErrorHandler/timeout (0.00s)
    --- PASS: TestErrorHandler/other_error:_details_are_not_sent (0.00s)
PASS
ok  	toko/internal/middleware	0.006s
--- PASS: TestProductRoutes (0.00s)
    --- PASS: TestProductRoutes/list_products (0.00s)
    --- PASS: TestProductRoutes/one_product (0.00s)
    --- PASS: TestProductRoutes/product_not_found (0.00s)
    --- PASS: TestProductRoutes/id_is_not_a_number (0.00s)
    --- PASS: TestProductRoutes/create_without_token (0.00s)
    --- PASS: TestProductRoutes/create_with_fake_token (0.00s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.00s)
    --- PASS: TestProductRoutes/create_with_broken_JSON (0.00s)
    --- PASS: TestProductRoutes/create_ok (0.00s)
    --- PASS: TestProductRoutes/delete_ok (0.00s)
    --- PASS: TestProductRoutes/route_not_found (0.00s)
    --- PASS: TestProductRoutes/wrong_method (0.00s)
--- PASS: TestGetSetsCacheHeader (0.00s)
PASS
ok  	toko/internal/server	0.008s
```

(The per-case `=== RUN` lines and the packages without tests were removed to make it fit.) 17 cases finish in milliseconds, with no database.

## Step 25: when something breaks

To see what a failure looks like, we temporarily changed the expected status for `product not found` from 404 to 400:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.00s)
    --- FAIL: TestProductRoutes/product_not_found (0.00s)
        router_test.go:117: status = 404, want 400
FAIL
FAIL	toko/internal/server	0.010s
FAIL
```

The test names the failing case, the line, and the value it got compared with the one it expected. A good habit: run `go test ./...` before every commit. The full explanation is in [Golang Gin: Testing](#gin--testing).

**Now our API can** be checked automatically with one command, with no database and no curl.

## Wrap-up: the final structure

```text
toko/
├── config.yaml
├── cmd/api/main.go             read config, let Wire wire it, run, shut down
└── internal/
    ├── config/config.go        Viper: config.yaml + APP_... env vars
    ├── model/                  Product, User, inputs, sentinel errors (ErrNotFound, ErrEmailTaken)
    ├── apperror/apperror.go    AppError: an error that carries a status and a code
    ├── repository/
    │   ├── product.go          the ProductRepository interface
    │   ├── gorm.go             products in PostgreSQL through GORM
    │   ├── user.go             users in PostgreSQL
    │   └── memory.go           the in-memory version, used in tests
    ├── service/                business rules: products + Redis cache, auth (bcrypt, JWT)
    ├── handler/                routes and handlers, just c.Error(err) on failure
    ├── middleware/             request ID, logger, errors (+ test), rate limit, auth, timeout
    ├── platform/platform.go    opens the database, Redis, limiter, logger
    ├── server/                 the Gin router, http.Server, and the router test
    └── di/                     wire.go + wire_gen.go
```

## Wrap-up: from step 1 to step 25

| Topic | Step 1 | Step 25 |
| --- | --- | --- |
| Routing and JSON | `net/http`, encode by hand | Gin, `c.JSON` |
| Data | none | PostgreSQL through GORM, safe from races |
| Wrong input | not checked | `binding` validation + per-field errors |
| Structure | one file | handler / service / repository |
| Settings | written in the code | `config.yaml` + env vars |
| Read speed | | Redis cache, still works when Redis is down |
| Logs | | one `slog` line per request, with a request ID |
| Errors | | one `ErrorHandler`, JSON in every case including panic, 404, 405 |
| Access | anyone can do anything | CORS per origin, bcrypt login + JWT to write |
| Protection | | per-IP rate limit, per-request timeout, server time limits |
| Wiring | | providers + Wire |
| Stopping the server | requests cut off | graceful shutdown |
| Checking behaviour | curl one by one | `go test`, no database |

## Wrap-up: next steps

What these slides don't cover, and where to learn it:

- **More testing** (services, repositories against a real test database, mocks): [Golang Gin: Testing](#gin--testing).
- **Refresh tokens and logout** for JWT: [JWT Concepts](#jwt--pengantar).
- Real **migrations** instead of `AutoMigrate`, and fuller GORM queries: [Golang GORM](#gorm--ringkasan).
- More settings with Viper: [Golang Viper](#viper--pengantar).

Want to see a fuller version? Open [Example Project: Shop API Project (Gin)](#gin-project--readme-md). Its structure is similar to the end result of these slides.
