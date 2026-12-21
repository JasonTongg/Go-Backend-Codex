In these slides we build **one shop API** (product data) from zero, then improve it bit by bit until it is ready for real use. Every step adds **one new thing**, so you always know why a line of code is there.

Every step follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **Change:** the new code, or a `diff` (`+` lines are added, `-` lines are removed).
3. **Run and try it:** curl commands and their real responses.
4. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every response is a real result. The full code of each step is in `examples/gin-dari-nol/step01` to `step12` in this docs repo.

Move between slides with the arrow buttons, or the ← → keys on your keyboard.

## The road ahead

| Step | What is added | Why |
| --- | --- | --- |
| 1 | plain `net/http`, one endpoint | the zero point: Go alone can already be a server |
| 2 | Gin | shorter routing and JSON |
| 3 | product CRUD in memory | an API that is actually useful |
| 4 | `sync.RWMutex` | data doesn't break under many requests at once |
| 5 | Binding + validation | wrong input is rejected with a clear message |
| 6 | handler / service / repository | tidy code that is easy to swap and test |
| 7 | PostgreSQL + GORM | data survives a server restart |
| 8 | Viper | the database address and port are no longer in the code |
| 9 | Redis cache | faster product GETs, a lighter database |
| 10 | Rate limit | one client can't flood the API |
| 11 | Google Wire | the wiring in `main.go` is generated |
| 12 | `http.Server` + graceful shutdown | a server that is safe in production |

What you need: Go 1.22 or later and curl. PostgreSQL and Redis come in at steps 7 and 9.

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

For now the data lives in a **slice** in memory. The database comes in step 7.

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

## Step 6: splitting main.go

**Problem:** `main.go` is now 162 lines and mixes everything: routes, business rules, and data storage. If the data later moves to PostgreSQL, almost every function has to be rewritten.

We split it into **three layers**, each with one job:

| Layer | Job | Must not know about |
| --- | --- | --- |
| `handler` | read the request, send the response | the database |
| `service` | business rules (for example tidying the name) | HTTP and Gin |
| `repository` | store and fetch data | HTTP and business rules |

```text
toko/
├── cmd/api/main.go            wires everything, then starts the server
└── internal/
    ├── model/product.go       structs every layer uses
    ├── repository/
    │   ├── product.go         the ProductRepository interface
    │   └── memory.go          in-memory storage (step 5's code)
    ├── service/product.go
    └── handler/
        ├── product.go         routes and handlers
        └── response.go        fail, failBind, failErr, paramID
```

The `internal/` folder can only be imported from inside the `toko` module itself.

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

`ErrNotFound` is how the repository says "no such product" without knowing about HTTP. The handler later turns it into a 404.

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

This is the key to all of step 6. **The service only knows this interface.** In step 7 we just write a new implementation for PostgreSQL, without changing the service or the handler.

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

## Step 6: service (1/2)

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

The service gets the repository through the `NewProductService` parameter instead of creating it. This pattern is called **dependency injection**, and Wire uses it in step 11.

## Step 6: service (2/2)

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

The service is still thin for now: it only tidies the name and passes the call to the repository. That is fine. In step 9, the Redis cache logic goes here.

## Step 6: handler (1/4)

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

## Step 6: handler (2/4)

```go
func (h *ProductHandler) list(c *gin.Context) {
	var q model.ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	out, err := h.svc.List(c.Request.Context(), q)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, out)
}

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
```

Every handler follows the same pattern: read the input, call the service, then turn the result into a response.

## Step 6: handler (3/4)

```go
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

func (h *ProductHandler) update(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

## Step 6: handler (4/4)

```go
func (h *ProductHandler) delete(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
		return
	}
	c.Status(http.StatusNoContent) // 204: success, no body
}
```

## Step 6: response.go

```go
// failErr: turns a service error into an HTTP status
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // the details only go to the log, never to the client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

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

`fail` and `failBind` are exactly the same as in step 5. The new `failErr` is the only place that turns an error into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500. The details of a 500 only go to the log through `c.Error`, because they can contain internal information.

## Step 6: main.go and the result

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

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

The responses are exactly the same as in step 5. That is the point: we tidied the structure **without changing the behaviour**.

**Now our API can** swap its storage without touching the handler or the service.

## Step 7: PostgreSQL + GORM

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

## Step 7: the GORM repository (1/3)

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

## Step 7: the GORM repository (2/3)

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

## Step 7: the GORM repository (3/3)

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

## Step 7: main.go and what didn't change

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

Compare the whole step 6 and step 7 folders with `diff -rq`:

```text
Files step06/cmd/api/main.go and step07/cmd/api/main.go differ
Files step06/go.mod and step07/go.mod differ
Files step06/go.sum and step07/go.sum differ
Files step06/internal/model/product.go and step07/internal/model/product.go differ
Only in step07/internal/repository: gorm.go
```

`handler` and `service` **didn't change by a single line**. That is what the interface from step 6 buys us.

## Step 7: run and try it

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

## Step 8: configuration with Viper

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

## Step 8: the config package (1/2)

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

## Step 8: the config package (2/2)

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

## Step 8: main.go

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

## Step 8: run and try it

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

## Step 9: Redis cache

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

## Step 9: config and service (1/3)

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

## Step 9: service (2/3)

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

## Step 9: service (3/3)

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

## Step 9: handler and main.go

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

## Step 9: run and try it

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

## Step 10: rate limit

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

Middleware is a function that runs **before** the handler. `c.Next()` passes the request on to the handler, while `c.AbortWithStatusJSON` stops it here. See also [Golang Gin: Middleware](#gin--middleware).

## Step 10: adding the middleware

`config.yaml` gets `rate.per_minute: 60`, and `config.go` gets `RateConfig`. In `main.go`:

```diff
 
 	"github.com/gin-gonic/gin"
+	"github.com/go-redis/redis_rate/v10"
 	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
@@ ... @@
 	"toko/internal/config"
 	"toko/internal/handler"
+	"toko/internal/middleware"
 	"toko/internal/model"
 	"toko/internal/repository"
@@ ... @@
 
 	r := gin.Default()
+	r.SetTrustedProxies(nil) // don't trust X-Forwarded-For: the client IP can't be faked
+	r.Use(middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate))
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

`SetTrustedProxies(nil)` matters. By default Gin trusts the `X-Forwarded-For` header from anyone, so a client could fake its IP and slip past the limit.

## Step 10: run and try it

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

## Step 11: Google Wire

**Problem:** `main.go` now holds all the wiring: config, database, Redis, limiter, repository, service, handler, and router. Every new component means writing the order by hand and closing its connections by hand.

**Wire** reads a list of "ingredients" (constructor functions, called **providers**), then writes the wiring code for us. The result is plain Go code, with no reflection at run time.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

First, every component gets its own constructor. The database and Redis constructors move to `internal/platform/platform.go`:

```go
// NewDB opens PostgreSQL. The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	// create the products table from the Product struct (fine for learning)
	if err := db.AutoMigrate(&model.Product{}); err != nil {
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
```

A function that returns a second `func()` gives a **cleanup**. Wire calls every cleanup in reverse order when the app stops.

## Step 11: router

Setting up Gin moves to `internal/server/router.go`:

```go
package server

import (
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/middleware"
)

// NewRouter sets up Gin: mode, middleware, then every route
func NewRouter(srv config.ServerConfig, rate config.RateConfig, limiter *redis_rate.Limiter, h *handler.ProductHandler) *gin.Engine {
	gin.SetMode(srv.Mode)
	r := gin.Default()
	r.SetTrustedProxies(nil) // don't trust X-Forwarded-For: the client IP can't be faked
	r.Use(middleware.RateLimit(limiter, rate))
	h.Register(r)
	return r
}
```

It is the same as the end of step 10's `main.go`. The difference is that everything it needs now comes in through parameters.

## Step 11: wire.go

Then `internal/di/wire.go`, the list of ingredients:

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
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Rate"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		repository.NewGorm,
		service.NewProductService,
		handler.NewProductHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
```

The `//go:build wireinject` line keeps this file **out of** normal builds. Only the `wire` command reads it.

## Step 11: what wire generates

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

```go
// InitializeRouter is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	serverConfig := cfg.Server
	rateConfig := cfg.Rate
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
	productRepository := repository.NewGorm(db)
	cacheConfig := cfg.Cache
	productService := service.NewProductService(productRepository, client, cacheConfig)
	productHandler := handler.NewProductHandler(productService)
	engine := server.NewRouter(serverConfig, rateConfig, limiter, productHandler)
	return engine, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

Wire works out the order itself from each provider's parameter and result types. If an ingredient is missing, `wire` fails before the program ever runs. For example, if `platform.NewRedis` is left out:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:44:6)
```

## Step 11: the new main.go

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
	r, cleanup, err := di.InitializeRouter(cfg) // generated by Wire
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // close Redis, then the database

	r.Run(cfg.Server.Addr)
}
```

From 51 lines down to 22. The API behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Whenever you add a provider, register it in `wire.go` and run `wire ./internal/di` again. The full explanation is in [Golang Wire](#wire--pengantar).

**Now our API can** grow new components without making `main.go` longer.

## Step 12: a server that is safe in production

**Problem:** `r.Run()` uses an `http.Server` with no time limits. A client that deliberately sends its headers very slowly can hold a connection forever. Also, when the server stops (a new deploy, Ctrl+C), the requests that are running are cut off at once.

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
@@ ... @@
 		handler.NewProductHandler,
 		server.NewRouter,
+		server.NewHTTPServer,
 	)
 	return nil, nil, nil
```

## Step 12: graceful shutdown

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

## Step 12: run and try it

We sent one POST that uploads slowly on purpose (a 3 KB body with `curl --limit-rate 1000`), then sent SIGTERM 1 second later:

| Time | Event |
| --- | --- |
| 09:18:13 | the POST starts uploading |
| 09:18:14 | SIGTERM sent, log: `shutting down...` |
| 09:18:14 | a new request is refused (curl can't connect) |
| 09:18:16 | the running POST still finishes: **201** `{"id":3,"name":"Roti","price":12000}` |
| 09:18:17 | log: `server stopped`, the program exits |

The request that was in progress when the server stopped still finishes correctly. Without graceful shutdown, that POST would be cut off halfway. The full explanation is in [Golang Gin: Server](#gin--server).

**Now our API can** be stopped and redeployed without cutting off running requests.

## Wrap-up: the final structure

```text
toko/
├── config.yaml
├── cmd/api/main.go             read config, let Wire wire it, run, shut down
└── internal/
    ├── config/config.go        Viper: config.yaml + APP_... env vars
    ├── model/product.go        Product, ProductInput, ListQuery, ErrNotFound
    ├── repository/
    │   ├── product.go          the ProductRepository interface
    │   ├── gorm.go             PostgreSQL through GORM
    │   └── memory.go           the in-memory version (handy for tests)
    ├── service/product.go      business rules + Redis cache
    ├── handler/                routes, handlers, error shape
    ├── middleware/ratelimit.go redis_rate per IP
    ├── platform/platform.go    opens the database and Redis
    ├── server/                 the Gin router and http.Server
    └── di/                     wire.go + wire_gen.go
```

## Wrap-up: from step 1 to step 12

| Topic | Step 1 | Step 12 |
| --- | --- | --- |
| Routing and JSON | `net/http`, encode by hand | Gin, `c.JSON` |
| Data | none | PostgreSQL through GORM, safe from races |
| Wrong input | not checked | `binding` validation + per-field errors |
| Structure | one file | handler / service / repository |
| Settings | written in the code | `config.yaml` + env vars |
| Read speed | | Redis cache, still works when Redis is down |
| Protection | | per-IP rate limit, server time limits |
| Wiring | | Wire |
| Stopping the server | requests cut off | graceful shutdown |

## Wrap-up: next steps

What these slides don't cover, and where to learn it:

- **Login and JWT** to protect the write endpoints: [JWT Concepts](#jwt--pengantar).
- **Testing** handlers with `httptest`: [Golang Gin: Testing](#gin--testing). The memory repository from step 6 fits tests well.
- Real **migrations** instead of `AutoMigrate`, and fuller GORM queries: [Golang GORM](#gorm--ringkasan).
- More settings with Viper: [Golang Viper](#viper--pengantar).

Want to see a fuller version, with users, JWT, and bcrypt? Open [Example Project: Shop API Project (Gin)](#gin-project--readme-md). It has the same structure as the end result of these slides.
