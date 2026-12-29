In these slides we build an **Online Shop API** from zero to a proper API. It has product data (for example Kopi (coffee) priced at 20000), user accounts with register and login, and product image uploads. We start with a very simple version, then improve it bit by bit. By the end, the API is ready for real use.

Every step adds only **one new thing**. So you always know why a line of code is there.

Every step follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **Change:** the new code, or a `diff`. In a `diff`, lines starting with `+` are added, and lines starting with `-` are removed.
3. **Run and try it:** the commands to check it, their real result, and which part of that result proves the code works.
4. **But something is still missing:** we try what isn't handled yet, look at the result, then decide what the next step adds.
5. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every result shown is a real result. The full code of each step is in `examples/gin-dari-nol/step01` to `step33` in this docs repo.

Move between slides with the arrow buttons, or the ← → keys on your keyboard.

> **When to read these slides?** Steps 1 to 8 only need Go and Gin basics. From step 9, the slides use PostgreSQL, GORM, Viper, Redis, JWT, and Wire, which are stages 3 to 6 in the menu. They are best read after stage 5, as practice that brings everything together. Reading them now is fine too: each new tool is introduced slowly in its own step.

## Words you will see a lot

Picture a restaurant. You (the customer) order from a waiter, the waiter passes it to the kitchen, then brings your order back. An API works in a similar way.

| Term | Meaning | In the restaurant |
| --- | --- | --- |
| **server** | a program that waits for requests and answers them | the restaurant |
| **client** | a program that sends requests, for example a browser, a phone app, or `curl` | the customer |
| **request** | a message from the client to the server asking for something | the order |
| **response** | the server's answer to the client | the food that arrives |
| **API** | the list of requests a server can handle, and the shape of each answer | the menu |
| **endpoint** / **route** | one address you can ask for, for example `GET /products` | one item on the menu |
| **handler** | the function that runs for one route | the cook who makes that dish |
| **JSON** | a text format for sending data, for example `{"name":"Kopi","price":20000}` | the language written on the order slip |
| **status code** | a number in the response that tells the result: `200` success, `404` not found, `400` bad request, `500` server error | "your order is ready" or "sold out" |

`curl` is a terminal program for sending requests. We use it as our client throughout these slides.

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
| 22 | Uploading one file | products can have photos |
| 23 | Uploading many files | several photos in one request |
| 24 | Simple upload checks | clearly wrong files are rejected, names don't clash |
| 25 | A complete upload | body limit, real content check, login required, all or nothing |
| 26 | `r.Static` | uploaded images can be opened through a URL |
| 27 | Wiring by hand (providers) | a short `main.go`, every component has its own constructor |
| 28 | Google Wire | the wiring code is generated |
| 29 | `http.Server` + graceful shutdown | a server that is safe in production |
| 30 | Testing with `httptest` | the API's behaviour is checked automatically, without a database |
| 31 | Our own error messages | `min=8` becomes a readable sentence |
| 32 | The validator's translation package | validation messages in English or Indonesian, following `Accept-Language` |
| 33 | Field names from the `json` tag | the key and the sentence use the same name as the JSON |

You may not know many of the terms in this table yet. That's fine: every term is explained the first time it is used.

What you need: Go 1.26 or later and curl. PostgreSQL (a database) comes in at step 9, and Redis at step 11. Steps 1 to 11 build the API. Steps 12 to 33 make it ready for real use. Note: some outputs in these slides show ports 15433 (PostgreSQL) and 16390 (Redis), because the experiments ran on separate databases. On your computer, use the default ports 5432 and 6379 as in `config.yaml`.

## Step 1: the simplest API

In this step you will build your first server, which answers `GET /ping` with `{"message":"pong"}`.

**What it is for:** seeing that Go alone, with no extra **library** (ready-made code written by someone else), can already be a web server. This is the zero point we will keep improving.

Create the project folder, then the file `main.go`:

```bash
mkdir toko && cd toko
go mod init toko
```

`go mod init toko` creates a `go.mod` file. This file marks the folder as one Go project (called a **module**) named `toko`.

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

- `http.HandleFunc("GET /ping", ...)` registers a **route**: "when a `GET` to `/ping` arrives, run this function". That function is the **handler**.
- The handler receives `w` (where the response is written) and `r` (the client's request).
- `w.Header().Set(...)` tells the client the content is JSON. `json.NewEncoder(w).Encode(...)` writes the JSON.
- `http.ListenAndServe(":8080", nil)` starts the server on **port** 8080. A port is a numbered "door" on the computer where the server waits for requests.

## Step 1: run and try it

Start the server in one terminal. The server keeps running until you press Ctrl+C. Then send requests from another terminal. The `-i` option makes curl print the response status and **headers** too. Headers are extra notes above the content of the response:

```bash
go run .
curl -i localhost:8080/ping
```

```text
HTTP/1.1 200 OK
Content-Type: application/json
Date: Thu, 24 Dec 2026 03:57:42 GMT
Content-Length: 19

{"message":"pong"}
```

How to read this output:

| Part | Meaning |
| --- | --- |
| `200 OK` | the route was found and the handler ran without an error |
| `Content-Type: application/json` | the client knows the content is JSON. We wrote this header ourselves |
| `{"message":"pong"}` | the **body** (the main content of the response), from `json.NewEncoder(w).Encode(...)` |

Look at the first line: `200 OK` and the body `{"message":"pong"}` are the sign that our server works.

The **method** is the kind of request: `GET` to read, `POST` to add, and so on. The `-X POST` option changes the method. `curl -i -X POST localhost:8080/ping` answers `405 Method Not Allowed`, because our route is only for `GET`.

## Step 1: but something is still missing

Look at the server terminal after those two requests:

```text
2026/12/24 10:57:41 listening on :8080
```

There is only the one line from our `log.Println`. **Requests are not logged at all.** If a client gets an error, we will never know.

The second gap: we write everything ourselves, so it is easy to forget something. As an experiment, we temporarily removed the `w.Header().Set(...)` line, then ran `curl -i` again:

```text
HTTP/1.1 200 OK
Date: Thu, 24 Dec 2026 03:57:49 GMT
Content-Length: 19
Content-Type: text/plain; charset=utf-8

{"message":"pong"}
```

Look at the line `Content-Type: text/plain`. The body is still JSON, but Go guesses it is plain text. A client that reads the header will get it wrong. Other features we need later would have to be written by hand too: path parameters, validation, and middleware (all explained in later steps).

In step 2 we use **Gin**: JSON takes one line, `c.JSON(...)`, the header is filled in for us, and every request is logged.

**Now our API can** answer `GET /ping` with JSON.

## Step 2: moving to Gin

In this step you will replace the step 1 code with **Gin**, the most popular web framework in Go.

**Problem:** in step 1, every handler has to write the header and turn the data into JSON itself.

A **framework** is a big library that already provides the skeleton, so we only fill in the parts that matter. Gin handles the header and the JSON with one line, `c.JSON(...)`. Install it first:

```bash
go get github.com/gin-gonic/gin
```

`go get` downloads a library and records it in `go.mod`.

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

- `gin.Default()` creates a **router**, the part that matches each request with its handler. This router already has two built-in features attached: **Logger** (logs every request) and **Recovery** (if our code **panics**, meaning it crashes halfway, the server doesn't die with it).
- `r.GET("/ping", ...)` registers a route. A Gin handler takes one parameter, `c *gin.Context`, which holds the request and the tools to answer it.
- `c.JSON(http.StatusOK, gin.H{...})` sends status 200 and a JSON body. `gin.H` is just `map[string]any`, a shorthand for building JSON.
- `r.Run(":8080")` starts the server on port 8080.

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

How to read one log line: time, status, how long it took, the client's address (`::1` means your own computer), the method, then the path.

Two things prove the move to Gin worked:

- The body `{"message":"pong"}` is the same as in step 1, and `curl -i` shows `Content-Type: application/json; charset=utf-8`. We didn't write that header: `c.JSON` filled it in.
- Every request shows up in the terminal, with its status, duration, and path. In step 1 this terminal stayed empty.

## Step 2: but something is still missing

This API only has `/ping`. Ask for product data:

```bash
curl -i localhost:8080/products
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Thu, 24 Dec 2026 03:57:55 GMT
Content-Length: 18

404 page not found
```

Look at `404 Not Found`: the `/products` route doesn't exist yet. The Gin log also records it as `| 404 | ... | GET "/products"`. A shop needs a list of products that can be read, added, changed, and deleted. That is what we build in step 3.

**Now our API can** do the same with shorter code, plus logging and protection from panics.

## Step 3: product CRUD in memory (1/5)

In this step you will build five routes for managing products.

**Problem:** `/ping` is useless for a shop. We need a product list that can be read, added to, changed, and deleted. These four actions are called **CRUD** for short (Create, Read, Update, Delete).

| New term | Meaning |
| --- | --- |
| **struct** | a container with several named pieces of data, for example `Product` holds `ID`, `Name`, `Price` |
| **slice** | a list of data in Go, for example `[]Product` is a list of products |
| **memory** | where a program keeps data while it runs. Its content is lost when the program stops |
| **path parameter** | the part of an address that changes, for example `2` in `/products/2` |

For now the data lives in a **slice** in memory. The database comes in step 9.

## Step 3: product CRUD in memory (2/5)

The `Product` struct, the starting data, and the list of routes:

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

- The text `` `json:"id"` `` next to a field is called a **struct tag**. It sets the key name in JSON (`id`, not `ID`).
- Every route is written with its own method: `GET` (read), `POST` (add), `PUT` (change), `DELETE` (remove).
- The `:id` part of a route is where the path parameter goes. `/products/2` matches `/products/:id`, with `id` set to `2`.

## Step 3: product CRUD in memory (3/5)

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

- `c.Query("q")` reads the **query string**, the part of the address after `?`, for example `?q=ko`. If it is missing the result is an empty string, and every product matches.
- `c.Param("id")` reads the path parameter. It is always text (a string), so `strconv.ParseInt` turns it into a number.
- If the id is not a number, `findIndex` answers 400 right away. If the product doesn't exist, it answers 404.

## Step 3: product CRUD in memory (4/5)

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

- `c.ShouldBindJSON(&p)` reads the JSON body of the request and fills it into the struct `p`. The `&` means "fill this variable `p` itself", not a copy of it.
- `p.ID = nextID`: the server picks the id, not the client.
- A new product is answered with **201 Created**, not 200. The right status tells the client what happened.

## Step 3: product CRUD in memory (5/5)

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

- `updateProduct` reads the body, finds the product, then overwrites the old data with the new data.
- `deleteProduct` removes the product from the slice.
- `c.Status(http.StatusNoContent)` sends **204** with no body: "it worked, nothing to send back".

## Step 3: run and try it (1/2)

Run `go run .`, then send requests from another terminal. A curl example for POST:

```bash
curl -i -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

- `-X POST` picks the POST method.
- `-H '...'` adds a header. Here we tell the server: "the body I'm sending is JSON".
- `-d '...'` is the body being sent, which is the new product.
- The `\` at the end of a line means the command continues on the next line.

The other requests on the next slide are sent the same way. For `GET`, just `curl -i localhost:8080/products`.

## Step 3: run and try it (2/2)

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

What proves the CRUD works:

- POST answers 201 with a new id (`3`).
- PUT changes that same product (the id stays `3`).
- The first `DELETE /products/2` answers 204, and the second one 404, because the product really is gone.

## Step 3: but something is still missing

First, look at the last row of that table: a product with no name and a negative price, `{"name":"","price":-5}`, is still stored with **201**.

Second, restart the server. Add Susu, stop the server with Ctrl+C, start it again, then read again:

| When | Request | Response |
| --- | --- | --- |
| before the restart | `POST /products` `{"name":"Susu","price":18000}` | `{"id":3,"name":"Susu","price":18000}` |
| before the restart | `GET /products` | `[{"id":1,...Kopi...},{"id":2,...Teh...},{"id":3,"name":"Susu","price":18000}]` |
| after the restart | `GET /products` | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

Susu is gone. The slice only lives in the program's memory, so it disappears when the program stops.

Third, and most dangerous: when many requests arrive at once, the data can break **without any error**. We prove it on the next slide.

| Gap | Fixed in |
| --- | --- |
| data breaks under many requests at once | step 4 |
| wrong input is accepted | step 5 |
| data is lost on restart | step 9 |

**Now our API can** do product CRUD, but its data is not safe yet.

## Step 4: the data race problem (1/2)

In this step you will watch data break when many requests arrive at once, then fix it with a lock.

**Problem:** Gin runs every request in its own **goroutine**. A goroutine is a small "worker" in Go that can run at the same time as other workers. So many requests can be handled **at the same time**. In step 3, all of them read and write the same `products` and `nextID` with no protection.

When two goroutines change the same data at the same moment, the result can be a mess. This is called a **data race**. Picture two cashiers writing on the same line of the same order book.

Let's prove it with the **race detector**, a tool built into Go that detects data races. Start the server with `-race`, then send 50 POSTs at once from another terminal:

```bash
go run -race .

for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
curl -s localhost:8080/products | jq length
```

- The `&` at the end of the curl line runs the request in the background, so all 50 requests go out almost at once. `wait` waits for all of them to finish.
- `jq length` counts the products in the JSON. `jq` is a small program for reading JSON in the terminal (installed separately).

## Step 4: the data race problem (2/2)

There should be 2 + 50 = **52** products. The result on our machine (the numbers can differ on every try):

| Version | `jq length` | `WARNING: DATA RACE` warnings in the log |
| --- | --- | --- |
| Step 3 (no protection) | 44 | 7 |
| Step 4 (with a mutex) | 52 | 0 |

Look at the step 3 row: only 44 products, and 7 warnings. That means **8 products vanished** without a single error in any response. The cause: two requests read the same `nextID`, then overwrote each other in `append`.

```anim
{
  "title": "Two requests write the same data without protection",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "data", "label": "`products`", "sub": "`nextID`"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "data", "id": "ra", "label": "read `nextID`"},
    {"from": "b", "to": "data", "id": "rb", "label": "read `nextID`"},
    {"from": "a", "to": "data", "id": "wa", "label": "`append`"},
    {"from": "b", "to": "data", "id": "wb", "label": "`append`"},
    {"from": "data", "to": "data", "id": "lost", "label": "1 product lost"}
  ],
  "steps": [
    {"nodes": ["a", "b"], "text": "Gin runs every request in its own goroutine, so requests A and B are handled at the same time."},
    {"nodes": ["a", "data"], "edges": ["ra"], "token": {"edge": "ra", "label": "A"}, "text": "Request A reads `nextID`."},
    {"nodes": ["b", "data"], "edges": ["rb"], "token": {"edge": "rb", "label": "B"}, "text": "Request B reads the same `nextID` before A is done."},
    {"nodes": ["a", "data"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "Request A adds its product with `append`."},
    {"nodes": ["b", "data"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "Request B does an `append` too, and the two overwrite each other."},
    {"nodes": ["data"], "edges": ["lost"], "text": "One product vanishes without a single error in any response; in the run above, 8 vanished."}
  ]
}
```

## Step 4: adding sync.RWMutex (1/2)

The fix is a **mutex** (short for *mutual exclusion*), a lock for data. Like the lock on a fitting room in a clothes shop: while one person is inside, the others wait outside.

`sync.RWMutex` is a mutex with two kinds of lock: only one goroutine may **write** at a time, but many goroutines may **read** at once.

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
```

- `mu` is the lock for `products` and `nextID`.
- `RLock`/`RUnlock` for handlers that only read, such as `list`.
- `findIndex` doesn't lock by itself. Whoever calls it must already hold `mu`.

## Step 4: adding sync.RWMutex (2/2)

The other handlers:

```diff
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

- `get` only reads, so it uses `RLock`/`RUnlock`.
- `Lock`/`Unlock` for handlers that change data (`create`, `update`, `delete`).
- `defer` means "run this when the function ends". So the lock is always released, even if the function stops halfway (for example a `return` after a 404).

## Step 4: run and try it

Repeat exactly the same experiment (`go run -race .` then 50 POSTs at once) with the step 4 code. The result of `jq length`:

```text
52
```

The server log has not a single `WARNING: DATA RACE`. These two things are the proof:

- `52` = 2 starting products + 50 POSTs. Nothing was lost.
- The race detector watches every memory access. No warning means no two goroutines touched `products` at the same time without the lock.

## Step 4: but something is still missing

The data is safe from races now, but it can still contain data that makes no sense. Still with the step 4 code:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"","price":-5}'
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

`-s` stops curl from printing progress information. `-w ' [%{http_code}]\n'` makes curl print the status at the end, in square brackets.

```text
{"id":3,"name":"","price":-5} [201]
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"","price":-5}] [200]
```

- Look at `[201]` on the first line: a product with no name and a price of −5 is accepted. On the second line, that product shows up in the product list for everyone.
- Errors are only text too: `{"error":"product not found"}`, `{"error":"invalid JSON body"}`. There is no error code that a client program can check. The client also doesn't know which field is wrong.

In step 5 we add **input validation** (checking the data before it is saved) and one error shape for every response.

**Now our API can** serve many requests at once without losing data.

## Step 5: input validation (1/4)

In this step you will reject wrong input, and give every error the same shape.

**Problem:** in step 3, `{"name":"","price":-5}` is still saved. Errors are also sent as plain text, so a client can't easily tell kinds of errors apart.

The fix has two parts:

1. An **input-only** struct, with `binding` tags that hold the rules. Gin checks those rules automatically in `ShouldBindJSON` (for the body) or `ShouldBindQuery` (for the query string).
2. One **error shape** for every response: `{"error": {"code", "message"}}`. `code` is a short code for programs to read, `message` is a message for people to read.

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
- `form:"limit,default=10"`: `?limit=` is read from the query string, and is 10 when not sent. `limit` is the most products to return.

A client can no longer send an `id`, because `ProductInput` has no such field.

## Step 5: input validation (2/4)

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

- `fail` sends an error in the shape `{"error": {"code", "message"}}`. Every error uses this function.
- `failBind` is used when `ShouldBind...` fails. There are two cases: the JSON is broken (answer `bad_request`), or a `binding` rule isn't met (answer `validation_failed`).
- In the second case, the error has the type `validator.ValidationErrors`, which holds one `FieldError` per failed rule. From it we take the field name and the rule, then send them to the client as `fields`.

## Step 5: input validation (3/4)

The `create` handler now reads a `ProductInput`, then builds the `Product` itself:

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
```

- If `ShouldBindJSON` fails, the handler calls `failBind` and stops (`return`). Nothing is saved.
- `strings.TrimSpace` drops spaces at the start and end of the name.

## Step 5: input validation (4/4)

The `update` handler works the same way:

```go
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

- `listProducts` uses `ShouldBindQuery(&q)` the same way, and `findIndex` uses `fail(...)` for 400 and 404.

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

How to read the first row: `fields` holds `"name":"required"` (the name must be filled in) and `"price":"gt=0"` (the price must be more than 0). So the client knows exactly which field is wrong.

Note that `price: 0` fails the `required` rule, not `gt=0`. For numbers, `required` rejects zero. The full list of rules is in [Golang Gin Validation](#gin-validation--pengantar).

Note: `required` and `gt=0` are still **rule codes**, not sentences. In steps 31 to 33 we turn these codes into sentences that are ready to display, in English or Indonesian.

Compare with step 4: the input `{"name":"","price":-5}` that used to get 201 now gets **400**. Correct input still gets 201, and the spaces in `"  Susu  "` are gone.

## Step 5: but something is still missing

Every response is right now. The gap is in the **code**. We use `grep`, a command that searches for text in files, to find the lines that touch the `products` slice directly (`-n` also prints the line numbers):

```bash
grep -nE 'range products|products\[i\]|append\(products' main.go
```

```text
83:	for _, p := range products {
103:	for i, p := range products {
119:	c.JSON(http.StatusOK, products[i])
132:	products = append(products, p)
148:	products[i].Name = strings.TrimSpace(in.Name)
149:	products[i].Price = in.Price
150:	c.JSON(http.StatusOK, products[i])
160:	products = append(products[:i], products[i+1:]...)
```

The number at the start of each line is its line number. There are eight lines, spread over **six functions** (`listProducts`, `findIndex`, `getProduct`, `createProduct`, `updateProduct`, `deleteProduct`). On top of that, `mu.Lock` is in five places.

- If the data moves to PostgreSQL (step 9), all of those functions have to be rewritten.
- Routes, **business rules** (the shop's rules, for example "tidy the product name first"), and data storage are mixed in one 162-line file.

In steps 6 to 8 we split that code into several layers, starting with data storage.

**Now our API can** reject wrong input and always answer errors in the same shape.

## Step 6: splitting main.go, starting with the data

In this step you will move data storage out of `main.go`, into its own folder.

**Problem:** `main.go` is now 162 lines and mixes everything: routes, business rules, and data storage. As the `grep` just showed, if the data moves to PostgreSQL, almost every function has to be rewritten.

We are going to split it into **three layers**, each with one job. Like a restaurant: the waiter, the cook, and the storeroom each have their own job.

| Layer | Job | Must not know about | In the restaurant |
| --- | --- | --- | --- |
| `handler` | read the request, send the response | the database | waiter |
| `service` | business rules (for example tidying the name) | HTTP and Gin | cook |
| `repository` | store and fetch data | HTTP and business rules | storeroom |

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

- In Go, one folder of `.go` files is called a **package**. `model` and `repository` are two new packages.
- The `internal/` folder can only be imported (used) from inside the `toko` module itself.
- Packages are imported with the module name in front: `toko/internal/model`.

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

- The content is the same as the structs in step 5, only in a new place.
- `ErrNotFound` is an error prepared in advance, with a fixed name. The repository uses it to say "no such product" without knowing about HTTP. `main.go` later turns it into a 404.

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

An **interface** is a list of abilities, without their code. Like a job ad that says "can store and find products": anyone who can do these five things may be used. Each ability is called a **method**, a function attached to a type.

This is the key to the split. **The code that uses the repository only knows this interface.** In step 9 we just write a new implementation (code that actually does those five methods) for PostgreSQL, without changing the code that uses it.

Every method takes `ctx context.Context`. A **context** is a "note" that travels along with one request. One thing it carries: a sign that the client has gone. The handler fills it with `c.Request.Context()`, so a query can be cancelled when the client has gone. The full explanation is in [Golang Gin: Context & Goroutines](#gin--context).

## Step 6: the memory repository (1/4)

The slice and mutex from step 5 move here. The difference is that they are now **fields** (parts) of the `memoryRepo` struct, not **global variables** (variables outside any function that can be used and changed from anywhere):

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

- `NewMemory` creates a new repository. Its result has the interface type `ProductRepository`, so its users don't need to know the `memoryRepo` struct.

## Step 6: the memory repository (2/4)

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
```

- `func (r *memoryRepo) List(...)` is the `List` method of `memoryRepo`. Its body is the same as `listProducts` in step 5, but it uses `r.mu` and `r.products`.
- `List` takes the read lock (`RLock`), then stops once the number of results equals `limit`.

## Step 6: the memory repository (3/4)

```go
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

- `index` finds the product's position in the slice, or `-1` if it isn't there.
- `Get` returns `model.ErrNotFound` when the product doesn't exist.

## Step 6: the memory repository (4/4)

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

- `Create`, `Update`, and `Delete` take the write lock (`Lock`), just like in step 4.
- The repository returns an **error** instead of sending a response. It knows nothing about Gin.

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

- `var repo = repository.NewMemory()` creates the in-memory repository. Every handler uses this `repo`.
- The structs are no longer written in `main.go`. Their names now start with the package name: `model.Product`, `model.ProductInput`, `model.ListQuery`.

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

- `failErr` is the only place that turns an error from the repository into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500. `errors.Is` checks "is this error `ErrNotFound`?".
- For a 500, the details are only recorded through `c.Error`, not sent to the client, because they can contain internal server information.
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

Every handler follows the same pattern:

1. Read the input (`paramID` or `ShouldBindJSON`).
2. Call `repo` (`repo.Get`, `repo.Create`).
3. Turn the result into a response. If there is an error, hand it to `failErr`.

The handlers no longer hold the mutex. `listProducts`, `updateProduct`, and `deleteProduct` change the same way.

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

The responses are exactly the same as in step 5. That is the point: we tidy how the code is arranged **without changing the behaviour**. Look at the second `DELETE /products/2`, which answers 404: the repository really deletes the product.

## Step 6: but something is still missing

Storage has moved. Now look for the business rule "tidy the name":

```bash
grep -n 'TrimSpace' main.go
```

```text
107:	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
125:	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
```

There are two result lines. That means the same rule is written **twice**: in the handlers `createProduct` (lines 101-113) and `updateProduct` (lines 115-131).

- If the rule changes, we must remember to change both.
- The rule also can't be used without Gin, because it sits inside the handlers.

In step 7 the business rules move to a **service** layer.

**Now our API can** store data through a repository, so the storage can be swapped without touching the handlers.

## Step 7: service

In this step you will move the business rules out of the handlers, into a **service** layer.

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

- `ProductService` keeps the repository in its `repo` field.
- `List` and `Get` simply pass the call on to the repository.

The service gets the repository through the `NewProductService` parameter instead of creating it. This pattern is called **dependency injection**: the things a piece of code needs (its dependencies) are handed to it from outside. Like a cook who gets ingredients from the storeroom instead of growing vegetables himself. We keep using this pattern, all the way to wiring the whole app in steps 27 and 28.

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

- `strings.TrimSpace` now lives here, in `Create` and `Update`. If the rule changes, only the service changes.
- The service returns a product and an error. It doesn't send a response.

The service is still thin for now: it only tidies the name and passes the call to the repository. That is fine. In step 11, the Redis cache logic goes here.

## Step 7: main.go uses the service (1/2)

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
```

- `-` lines are the old code, `+` lines are the new code.
- `repo` is replaced by `svc`. The repository is created and handed straight to the service.
- The handlers now call `svc.List` and `svc.Get` instead of `repo.List` and `repo.Get`.

## Step 7: main.go uses the service (2/2)

```diff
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

- `strings.TrimSpace` and building the `model.Product` disappear from the handlers. A handler only reads the input, calls the service, then sends the response.

```anim
{
  "title": "One request through the handler, service, and repository",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"}
  ],
  "edges": [
    {"from": "client", "to": "h", "label": "`POST /products`"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "svc", "dashed": true},
    {"from": "svc", "to": "h", "dashed": true},
    {"from": "h", "to": "client", "label": "201", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>h"], "token": {"edge": "client>h", "label": "JSON"}, "text": "The client sends `POST /products` with the name `\"  Susu  \"`."},
    {"nodes": ["h"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "input"}, "text": "The handler only reads the input, then calls the service."},
    {"nodes": ["svc"], "text": "The service tidies the name with `strings.TrimSpace`, then builds the `model.Product`."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "product"}, "text": "The repository stores the product."},
    {"nodes": ["svc", "h"], "edges": ["repo>svc", "svc>h"], "token": {"edge": "svc>h", "label": "product"}, "text": "The service returns the product and an error to the handler; it does not send a response."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "The handler sends the response: 201 `{\"id\":3,\"name\":\"Susu\",\"price\":18000}`."}
  ]
}
```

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

Look at the first row: the spaces in the name `"  Susu  "` are still removed (`"Susu"` in the response). The difference is that the service removes them now. `grep -n 'TrimSpace' main.go` finds nothing any more.

## Step 7: but something is still missing

Look for the `svc` variable, then count the lines of `main.go` with `wc -l`:

```bash
grep -n 'var svc' main.go
wc -l main.go
```

```text
18:var svc = service.NewProductService(repository.NewMemory())
144 main.go
```

- Line 18: `svc` is a **global variable**. It is created when the program starts and always uses the in-memory repository. Five handlers use it directly (`svc.List`, `svc.Get`, ...). To test the handlers with other data, or to use PostgreSQL later, that line has to change.
- `main.go` is still 144 lines: routes, five handlers, and the error helpers are all in one file.

In step 8 the handlers move to their own package, and the service is passed in as a parameter instead of a global variable.

**Now our API can** keep its business rules in one place that knows nothing about HTTP.

## Step 8: the handler package

In this step you will move the handlers to their own package, so `main.go` only wires things together.

**Problem:** `main.go` still holds every handler, plus the global variable `svc`. A global variable can be changed from anywhere, and it is hard to swap for something else (for example in **tests**, code that checks our code automatically).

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

- `NewProductHandler(svc)` takes the service from outside (dependency injection again).
- `Register` attaches all the product routes to the router.
- `r.Group("/products")` creates a shared prefix, so the routes inside are just `""` and `"/:id"`.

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

The bodies are the same as in step 7. Only two things differ:

- Each function becomes a method. The text `(h *ProductHandler)` before the function name means "this method belongs to `ProductHandler`, and inside it the handler is called `h`". The `*` means the method uses the real handler, not a copy.
- `svc` becomes `h.svc`, the service kept in the handler.

The `list`, `update`, and `delete` handlers change the same way.

`fail`, `failBind`, `failErr`, and `paramID` move as they are to `internal/handler/response.go`.

## Step 8: main.go only wires things together

`main.go` moves to `cmd/api/main.go`. All it does now is wire the layers from the bottom up: the repository first, then the service that uses the repository, then the handler that uses the service.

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

## Step 8: the folder structure now

The `cmd/` folder is a Go project habit: every program you can run gets its own folder inside it. The structure now (the text on the right is a note, not part of the file name):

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

The result is still exactly the same as step 5. The last three steps really only moved code. Note the command is now `go run ./cmd/api`, because `main.go` moved folders.

## Step 8: but something is still missing

The structure is tidy, but the data is still in memory. The restart experiment from step 3, repeated with the step 8 code:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"Susu","price":18000}'
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
# Ctrl+C in the server terminal, then go run ./cmd/api again
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
```

```text
{"id":3,"name":"Susu","price":18000} [201]
{"id":3,"name":"Susu","price":18000} [200]
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Look at the last two lines: product 3 exists before the restart (`[200]`), then `[404]` after it. The data can't be shared either: if we run two servers, each has its own slice.

In step 9 we add **PostgreSQL**, a **database** (a program made for storing data permanently on disk). Thanks to the `ProductRepository` interface, it only takes one new repository file.

**Now our API can** be wired in one place, with every layer in its own package.

## Step 9: PostgreSQL + GORM

In this step you will store products in a PostgreSQL database, so the data isn't lost when the server stops.

**Problem:** as the experiment at the end of step 8 showed, in-memory data is lost every time the server restarts, and it can't be shared by more than one server.

| New term | Meaning |
| --- | --- |
| **table**, **column**, **row** | a database stores data like a spreadsheet: one `products` table, columns `id`/`name`/`price`, one row per product |
| **SQL** | the language for asking a database for data, for example `SELECT * FROM products` |
| **ORM** | a library that translates Go structs into SQL, so we don't have to write SQL ourselves. **GORM** is the most popular ORM in Go |
| **driver** | the connector between GORM and one kind of database (here PostgreSQL) |

## Step 9: preparing the database

Prepare a `toko` database with a `toko` user. Run these SQL commands as a PostgreSQL **superuser** (an admin user allowed to create new users and databases, for example `postgres`):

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

- `primaryKey`: `ID` is the column that uniquely marks each row.
- `size:100;not null`: the name is at most 100 characters and may not be empty (`null`).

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

- `NewGorm(db)` takes the database connection from outside, just like `NewMemory` but for PostgreSQL.
- `WithContext(ctx)`: the query is cancelled too if its request is cancelled.
- `Where("name ILIKE ?", ...)`: GORM fills the `?` safely. So there is no **SQL injection**, an attack that slips SQL commands in through the input.
- `ILIKE` is `LIKE` (search for similar text) that ignores upper/lower case in PostgreSQL.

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

- `First(&p, id)` fetches one product with that id. If there is none, the result is the error `gorm.ErrRecordNotFound`.
- We translate that error into `model.ErrNotFound`, so the handler can still answer 404.
- `Create(p)` saves the product. GORM fills `p.ID` with the id from the database.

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

- `RowsAffected` is the number of rows that were changed or deleted.
- `RowsAffected == 0` means no row has that id, so we return `ErrNotFound`.

## Step 9: main.go opens the database (1/2)

New imports in `main.go`:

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
```

- `gorm.io/gorm` is GORM, and `gorm.io/driver/postgres` is the **driver**: the connector between GORM and PostgreSQL.
- `log` and `os` are used on the next slide.

## Step 9: main.go opens the database (2/2)

```diff
 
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

- `dsn` is a **DSN** (*data source name*): one line of text holding the database address, user, password, and database name.
- `os.Getenv("DATABASE_URL")` reads an **env** var (*environment variable*), a setting given to the program from outside when it starts. If it is empty, we use a local address.
- `gorm.Open` opens the connection to the database.
- `db.AutoMigrate(&model.Product{})` creates the `products` table from the `Product` struct if the table doesn't exist yet. A change to the shape of the tables like this is called a **migration**.

## Step 9: what didn't change

Compare the whole step 8 and step 9 folders with `diff -rq` (a command that only names the files that differ):

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

Look: not a single file in `handler/` or `service/` is in that list. That means `handler` and `service` **didn't change by a single line**. That is what the interface from step 6 buys us.

## Step 9: run and try it

```bash
go run ./cmd/api
```

PostgreSQL must already be running. If your database is not at `localhost:5432` (5432 is PostgreSQL's default port), put its address in the `DATABASE_URL` env. The table starts empty:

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

The table `AutoMigrate` created, seen with the command `\d products` in `psql` (PostgreSQL's terminal program):

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

The proof that the data really lives in PostgreSQL, not in memory:

- The table starts empty (`[]`), because there is no built-in Kopi and Teh any more.
- After the restart, Kopi and Teh **are still there**. In step 8, the same product was lost.
- The three columns in the table match the three fields of `Product`.

## Step 9: but something is still missing

The server settings (the database address and the port) are still written in the code:

```bash
grep -n 'postgres://\|Run(' cmd/api/main.go
```

```text
21:		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
38:	r.Run(":8080")
```

The port can't be changed without editing the code. An experiment: one step 9 server is already running, then we start a second server with `PORT=9090`:

```bash
PORT=9090 go run ./cmd/api
```

```text
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
```

Look at the second line: `address already in use` means port 8080 is already taken by the first server. `PORT` is ignored. The server still tries `:8080`, fails, and exits.

The database address can be changed through `DATABASE_URL`, but that is an `os.Getenv` we wrote by hand. Every new setting (Redis, how long to cache, and so on) would need code like that again.

In step 10 every setting moves to `config.yaml`, and each value can be overridden by an env var.

**Now our API can** store data permanently in PostgreSQL.

## Step 10: configuration with Viper

In this step you will move every setting out of the code, into a `config.yaml` file.

**Problem:** the database address and the port are still written in the code. Just changing the port means editing the code and building again. Every environment also needs different values: your laptop, **staging** (a test server used before a release), and **production** (the real server customers use).

The fix: every setting moves to `config.yaml`, and every value can be overridden by an env var without editing the file. We use **Viper**, a library for reading settings from files and env vars.

```bash
go get github.com/spf13/viper
```

`config.yaml` in the project's root folder. **YAML** is an easy-to-read settings file format: each line holds `name: value`, and the spaces in front of a line show which group it belongs to:

```yaml
server:
  addr: ":8080"
  mode: debug # debug or release
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
```

`mode: debug` makes Gin print extra information for learning. In production, set it to `release`.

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

- The structs follow the shape of `config.yaml`: `server.addr` becomes `cfg.Server.Addr`.
- The `mapstructure:"..."` tag tells Viper each field's key name in `config.yaml`.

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

- `SetConfigFile` and `ReadInConfig` read the `config.yaml` file.
- `SetEnvPrefix("APP")` and `AutomaticEnv()`: env vars starting with `APP_` override the values in the file.
- `SetEnvKeyReplacer` turns dots into underscores, so the key `database.dsn` can be overridden by the env var `APP_DATABASE_DSN`.
- `Unmarshal(&cfg)` fills the `Config` struct with all those values.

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

- `config.Load("config.yaml")` reads the settings. If it fails, the server stops with an error message.
- `os.Getenv` and the built-in DSN are gone from the code. Every value comes from `cfg`.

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

What proves the config works:

- Second row: the Gin log says `:9090`. The port changed without editing the code or the file.
- Last row: with no `config.yaml`, the server refuses to start. This is on purpose. It is better for the server to stop with a clear message than to run with wrong settings.

## Step 10: but something is still missing

Every `GET /products/1` reads the table in PostgreSQL, even though the data is the same. Let's count it with PostgreSQL's built-in statistics, which record how many times a table was read. How:

1. Run the query below in psql.
2. Send 100 requests.
3. Wait about 10 seconds (PostgreSQL doesn't update the number right away).
4. Run the same query again.

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products';
```

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

| When | `total_reads` |
| --- | --- |
| before | 261 |
| after 100 GETs | 361 |

Look at the difference: it went up by exactly **100**, which means one database read for every request. Products rarely change, but thousands of clients a second may read them, and every read loads the database.

In step 11 we keep products in **Redis**, so later requests don't need the database.

**Now our API can** be configured through a file or env vars without changing the code.

## Step 11: Redis cache

In this step you will keep a copy of each product in Redis, so later GETs don't need the database.

**Problem:** every `GET /products/:id` always asks the database. Yet products rarely change, while the number of readers can be huge.

| New term | Meaning |
| --- | --- |
| **cache** | a place that keeps copies of often-requested data, so it can be fetched faster. Like favourite dishes already waiting on the counter, so nobody has to go to the storeroom |
| **Redis** | a small database that keeps data in memory, so it is very fast. A good fit for a cache |
| **key** | the name of one piece of data in Redis, for example `product:1` |
| **HIT** / **MISS** | HIT: the data was found in the cache. MISS: it isn't in the cache, so we must go to the database |
| **TTL** (*time to live*) | how long data stays in the cache before it is deleted automatically |
| **stale data** | a copy in the cache that no longer matches the real data in the database |

## Step 11: the cache-aside pattern

We use the **cache-aside** pattern ("the cache sits beside the database"):

1. Check Redis for the key `product:<id>`.
2. If it is there (**HIT**), send it right away, without touching the database.
3. If not (**MISS**), fetch it from the database, store it in Redis with a 60-second TTL, then send it.
4. When a product is changed or deleted, delete its key so no stale data is served.

```anim
{
  "title": "Cache-aside: a MISS, then a HIT, then the key is deleted",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "id": "get1", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "miss", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "label": "fetch"},
    {"from": "db", "to": "svc", "label": "product", "dashed": true},
    {"from": "svc", "to": "redis", "id": "set", "label": "store, TTL 60 s"},
    {"from": "svc", "to": "redis", "id": "get2", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "hit", "label": "HIT", "dashed": true},
    {"from": "svc", "to": "redis", "id": "del", "label": "delete key"}
  ],
  "steps": [
    {"nodes": ["svc", "redis"], "edges": ["get1"], "token": {"edge": "get1", "label": "key"}, "text": "First request: the service checks Redis for the key `product:<id>`."},
    {"nodes": ["redis", "svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "The key is not there (**MISS**), so it has to go to the database."},
    {"nodes": ["svc", "db"], "edges": ["svc>db", "db>svc"], "token": {"edge": "db>svc", "label": "product"}, "text": "The service fetches the product from the database."},
    {"nodes": ["svc", "redis"], "edges": ["set"], "token": {"edge": "set", "label": "product"}, "text": "The product is stored in Redis with a 60-second TTL, then sent."},
    {"nodes": ["svc", "redis"], "edges": ["get2", "hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "The next request: the key is there (**HIT**), so it is sent right away without touching the database."},
    {"nodes": ["svc", "redis"], "edges": ["del"], "token": {"edge": "del", "label": "key"}, "text": "When the product is changed or deleted, its key is deleted so no stale data is served."}
  ]
}
```

```bash
go get github.com/redis/go-redis/v9
```

New config: the Redis address, and the cache TTL:

```diff
 database:
   dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+redis:
+  addr: "localhost:6379"
+cache:
+  ttl: 60s # how long one product stays in Redis
```

The full explanation of cache patterns is in [Caching Concepts](#caching--pengantar).

## Step 11: config

`config.go` gets two new structs, matching the two new sections in `config.yaml`:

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

## Step 11: service (1/3)

The service now holds a Redis client (the connector to Redis) and the cache settings:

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

`cacheKey(1)` produces the key `"product:1"`.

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

- The top part: try to fetch from Redis. If that works, turn the JSON back into a `Product` (`json.Unmarshal`) and return it with `hit = true`.
- `redis.Nil` is not a real error, it means "the key isn't there yet".
- If Redis is down or slow, we only log it and still fetch from the database. **A cache must never take the API down with it.**
- The bottom part: fetch from the database, turn it into JSON (`json.Marshal`), then store it in Redis with the TTL (`s.cfg.TTL`).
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

- `forget` deletes the cache key of one product.
- After an update or delete succeeds in the database, `forget` is called. The next GET is a MISS and reads the fresh data.

## Step 11: handler

The `get` handler adds an `X-Cache` header holding `HIT` or `MISS`, so we can see where the data came from:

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

## Step 11: main.go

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

## Step 11: run and try it (1/2)

Start Redis and PostgreSQL, then `go run ./cmd/api`. The `X-Cache` header is visible when curl uses `-i`.

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| `PUT /products/1` `{"name":"Kopi Susu","price":25000}` | 200 | | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi Susu","price":25000}` |

How to read the results:

- `MISS` then `HIT` for the same request: the first request fills Redis, the second is answered from Redis.
- After the PUT, `MISS` again with the new data: the old key was deleted, so there is no stale data.

## Step 11: run and try it (2/2)

Redis after the first GET, seen with `redis-cli` (Redis's terminal program):

| Command | Result |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000}` |
| `TTL product:1` | `60` |
| `EXISTS product:1` (after the PUT) | `0` |

- `GET product:1` shows the product JSON stored in Redis.
- `TTL product:1` = `60`: the time left, in seconds.
- `EXISTS product:1` = `0` after the PUT: the key has been deleted.

Then we stopped Redis. `GET /products/2` still answers **200** with `X-Cache: MISS`, and the log says:

```text
cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

`connection refused` means Redis can't be reached. But the status is still 200: the cache only speeds things up, it isn't required.

## Step 11: a lighter load on the database

The read-count experiment from step 10, repeated with the step 11 code (Redis emptied first with `redis-cli flushall`):

| Code | `total_reads` before | after 100 GETs | Increase |
| --- | --- | --- | --- |
| step 10 | 261 | 361 | 100 |
| step 11 | 362 | 363 | 1 |

Look at the "Increase" column: from 100 down to 1. Only the first request (`MISS`) reads the database. The other 99 are answered by Redis.

## Step 11: but something is still missing

The cache is cleared when a product is changed **through the API**. What if the data is changed directly in the database, for example by an admin in psql?

```sql
UPDATE products SET price = 30000 WHERE id = 1;
```

| When | `X-Cache` | Response |
| --- | --- | --- |
| before the UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| right after the UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000}`, the old price |
| 60 seconds later | `MISS` | `{"id":1,"name":"Kopi","price":30000}` |

Look at the second row: the price in the database is already 30000, but the API still answers 20000 from the cache. Cached data can be **stale** for up to the TTL.

That is the price we accept for speed, and the TTL caps it at 60 seconds. The rule: change data through the API. If the data must always be exact, lower the TTL.

## Step 11: a log we can't control

The gap we will fix is in the log. This is the Gin log for three GETs (`MISS`, `HIT`, `HIT`):

```text
[GIN] 2026/12/24 - 11:05:53 | 200 |   4.66ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/24 - 11:05:53 | 200 | 453.33µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/24 - 11:05:53 | 200 | 351.304µs |             ::1 | GET      "/products/1"
```

Look at the duration column: the first request (`MISS`) took 4.66ms, the next two (`HIT`) under 0.5ms.

This log comes from the `Logger` that `gin.Default()` attaches. Its shape is fixed: we can't add information (for example a request ID) or change the format. For that we need to understand **middleware**, which the next step covers.

In step 12 we write our own logger middleware.

**Now our API can** serve product GETs from Redis, and keep working even when Redis is down.

## Step 12: our first middleware

In this step you will write your first middleware: a logger of your own.

**Middleware** is code that runs for every request, before and after the handler. Like a security guard at the restaurant door: every guest passes the guard before meeting the waiter, and passes again on the way out.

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

The comments 1, 2, 3 in the code show the order things run in. The next slide explains it.

## Step 12: how `c.Next()` works

Middleware is a `func(c *gin.Context)` function, just like a handler. The difference is `c.Next()`:

| Part | When it runs | Example in `Logger` |
| --- | --- | --- |
| code **before** `c.Next()` | when the request comes in | note the start time |
| `c.Next()` | runs the next middleware and the handler | the product handler does its work |
| code **after** `c.Next()` | when the handler has finished | the status and duration are known |

That is why `c.Writer.Status()` (the response status) is only useful **after** `c.Next()`. Before the handler runs, there is no status yet. `time.Since(start)` measures how long it took since the start time.

```anim
{
  "title": "Logger: before and after c.Next()",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "log", "label": "Logger"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "log", "label": "request"},
    {"from": "log", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "log", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "log"], "edges": ["client>log"], "token": {"edge": "client>log", "label": "request"}, "text": "The request comes in; the code before `c.Next()` notes the start time."},
    {"nodes": ["log"], "edges": ["log>h"], "token": {"edge": "log>h", "label": "request"}, "text": "`c.Next()` runs the next middleware and the handler."},
    {"nodes": ["h"], "text": "The product handler does its work; Logger waits at `c.Next()`."},
    {"nodes": ["log"], "edges": ["h>log"], "token": {"edge": "h>log", "label": "done"}, "text": "The handler finishes, then the code after `c.Next()` runs."},
    {"nodes": ["log"], "text": "The status and duration are known now: `c.Writer.Status()` and `time.Since(start)`."}
  ]
}
```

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

- `r.Use(...)` attaches middleware for every route.
- The order in `r.Use` matters: what is attached first sits on the **outside**, like the layers of an onion. `Logger` is outside `Recovery`, so a request that panics is still logged (with status 500).
- `r.Use` must also be called **before** the routes are registered.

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

- Each line holds the method, the path, the status after the `->`, and the duration. This is the format we wrote in `log.Printf`.
- `GET /nope` is logged too, even though the route doesn't exist. Middleware attached with `r.Use` (global middleware) also runs for 404 requests.

The full explanation is in [Golang Gin: Middleware](#gin--middleware).

## Step 12: but something is still missing

Two different clients, Budi and Ani, both ask for a product that doesn't exist (`-A` changes the app name curl sends):

```bash
curl -s -A budi localhost:8080/products/99
curl -s -A ani localhost:8080/products/99
```

The server log (GORM's log lines hidden):

```text
2026/12/24 11:07:10 GET /products/99 -> 404 (1.913372ms)
2026/12/24 11:07:10 GET /products/99 -> 404 (868.5µs)
```

If Ani reports "I just got a 404", which line is hers? **There is no way to tell.** The two lines are identical apart from the duration. Free-text log lines like these are also hard to search and to process with a program.

In step 13 every request gets an **ID** that is also sent to the client, and the log is written with `slog`.

**Now our API can** run our own code before and after every handler.

## Step 13: request ID

In this step you will give every request a unique number, and write a tidy log.

**Problem:** step 12's log is plain text. With thousands of requests per minute, when a client reports "I just got an error", we can't tell which log line is theirs.

The fix has two parts:

1. **Request ID:** every request gets a unique ID, like a queue ticket number. The ID is sent to the client in the `X-Request-ID` header and written in the log.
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

- If the client already sent an `X-Request-ID` (at most 64 characters), that ID is used. If not, the server makes a random ID.
- `c.Set("request_id", id)` stores the ID in the request's context, so other middleware can read it.
- The header is set **before** `c.Next()`. Once the handler writes the body, the headers are already sent and can't be added to.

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
- The **log level** is how important a log line is. Here the level follows the status: 2xx (success) `INFO`, 4xx (client mistake) `WARN`, 5xx (server mistake) `ERROR`.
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

- `slog.NewTextHandler(os.Stdout, nil)` creates a logger that writes to the terminal in `name=value` format.
- `RequestID` is attached first, so the ID already exists when `Logger` writes the log at the end of the request.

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

How to read this log:

- Every value has a name: `status=404`, `route=/products/:id`, `request_id=abc-123`.
- The second line uses `request_id=abc-123`, the ID the client sent. A client reporting a problem just gives that ID, and we search the log for `request_id=abc-123`.
- The route `/nope` doesn't exist, so `route=""`.

But something is still missing: not every answer is JSON. Panics, routes that don't exist, and wrong methods are still answered with plain text or an empty body. We prove it at the start of step 14.

**Now our API can** trace every request in the log with an ID the client knows too.

## Step 14: panic, 404, and 405 in JSON

In this step you will make panics, routes that don't exist, and wrong methods all answer in JSON.

**What it is for:** API clients (a **frontend** such as a website, or a mobile app) always read the response as JSON. If even one kind of error comes in another shape, their JSON-reading code (the parser) fails.

**Problem:** to test this, we temporarily added a route `GET /boom` that calls `panic("demo")` on purpose (this route is not in the final code). The result with step 13's code:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | empty |
| `GET /nope` (no such route) | 404 | `404 page not found` (plain text) |
| `PATCH /products` (wrong method) | 404 | `404 page not found` (plain text) |

Look at the Body column: none of the three is JSON. The last row is also wrong: the path `/products` exists, only the method is wrong. The right answer is **405 Method Not Allowed**.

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

- `Panic` is called by Recovery when a panic happens. `c.Abort()` stops the remaining middleware and handlers.
- The panic value (`demo`) and the **stack trace** (the list of functions that were running at the crash) are still written to the server log, but they are never sent to the client.
- `NoRoute` answers 404, `NoMethod` answers 405, both in JSON.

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

Look at the Body column: all three are now JSON with the same shape, and `PATCH /products` answers 405. The 405 response also carries an `Allow: GET, POST` header (the allowed methods), filled in by Gin automatically. The log:

```text
time=2026-12-23T17:23:53.822+07:00 level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=516.204µs request_id=2e71831a8487dbf5
time=2026-12-23T17:23:53.828+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=40.195µs request_id=593517941c209236
time=2026-12-23T17:23:53.833+07:00 level=WARN msg=request method=PATCH path=/products route="" status=405 latency=39.405µs request_id=bbd2fe78278489fa
```

First line: the request that panicked is still logged with `level=ERROR status=500`, because `Logger` is attached outside Recovery. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

But something is still missing: when a 500 happens, our log doesn't keep its **cause**. The experiment is at the start of step 15.

**Now our API can** answer with JSON in every case, including panics and wrong addresses.

## Step 15: central error handling

In this step you will move every way of answering errors into one middleware, so the cause of a 500 is logged too.

First, meet `c.Errors`. Every request in Gin has its own **error notebook**, called `c.Errors`. `c.Error(err)` writes one error into that notebook. It only writes: nothing is sent to the client.

**Problem:** in step 14, `failErr` writes a 500 error into the `c.Errors` notebook. But since step 12 we use our own logger, and that logger **never opens the notebook**. So nobody reads what is written there.

A test with step 14's code: PostgreSQL is stopped, then `GET /products`:

| What we see | Content |
| --- | --- |
| Response | `500 {"error":{"code":"internal","message":"something went wrong"}}` |
| Our log | `level=ERROR msg=request ... status=500 ... request_id=3473aabca807e57c` |
| The cause | not in our log, only in GORM's log, with no request ID |

Look at the "The cause" row: it isn't in our log. We know there was a 500, but not **why**.

## Step 15: the idea

Like a waiter who just reports "the order failed" to the manager, and the manager talks to the customer. The order of things:

1. The handler finds an error and writes it in the notebook: `c.Error(err)`, then `return`.
2. One middleware, `ErrorHandler`, waits at `c.Next()` until the handler is done.
3. After `c.Next()`, the middleware opens the `c.Errors` notebook, reads the last entry, and writes the response.

```anim
{
  "title": "The handler records the error, ErrorHandler answers",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "h", "label": "handler"},
    {"id": "errs", "label": "`c.Errors`", "sub": "notebook"}
  ],
  "edges": [
    {"from": "eh", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "eh", "label": "`return`", "dashed": true},
    {"from": "h", "to": "errs", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "errs", "label": "read"},
    {"from": "eh", "to": "client", "label": "response", "dashed": true}
  ],
  "steps": [
    {"nodes": ["eh", "h"], "edges": ["eh>h"], "token": {"edge": "eh>h", "label": "request"}, "text": "`ErrorHandler` runs the handler through `c.Next()`, then waits until the handler is done."},
    {"nodes": ["h", "errs"], "edges": ["h>errs"], "token": {"edge": "h>errs", "label": "err"}, "text": "The handler finds an error and writes it in the notebook: `c.Error(err)`."},
    {"nodes": ["h", "eh"], "edges": ["h>eh"], "text": "The handler does `return`; `c.Error` does not write a response."},
    {"nodes": ["eh", "errs"], "edges": ["eh>errs"], "token": {"edge": "eh>errs", "label": "err", "back": true}, "text": "After `c.Next()`, `ErrorHandler` opens the `c.Errors` notebook and reads the last entry."},
    {"nodes": ["eh", "client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "JSON"}, "text": "`ErrorHandler` writes the response, from one place only."}
  ]
}
```

| | Before | After |
| --- | --- | --- |
| In the handler | `failErr(c, err)` | `c.Error(err)` then `return` |
| Who picks the status | `failErr`, called from every handler | the `ErrorHandler` middleware, one place |
| Details of a 500 | lost | in the log, together with `request_id` |

`c.Error` does **not** write a response and does **not** stop the handler. That is why the `return` after it is required.

## Step 15: the ErrorHandler middleware (1/2)

A new file `internal/middleware/errors.go`. Its first part:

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
```

- `c.Next()` runs the handler first. The lines after it only run once the handler is done.
- `len(c.Errors) == 0` means the notebook is empty: no error, so there is nothing to do.
- `c.Writer.Written()` is true when the response has already been written. If so, this middleware doesn't overwrite it.

## Step 15: the ErrorHandler middleware (2/2)

The rest picks the answer:

```go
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

- `c.Errors.Last().Err` takes the **last** entry in the notebook.
- If the error is `ErrNotFound`, the answer is 404.
- Any other error is logged through `log.Error(...)` together with the `request_id`, then the client only gets a general 500 message.

## Step 15: what `errors.Is` does

`model.ErrNotFound` is a **sentinel error**: one fixed error value, made once with `errors.New` in `internal/model/product.go` (since step 6). The repository returns it, the service passes it on.

`errors.Is(err, model.ErrNotFound)` answers one yes/no question: "is this error `ErrNotFound`?"

| Error the handler recorded | `errors.Is(err, model.ErrNotFound)` | Answer to the client |
| --- | --- | --- |
| `GET /products/99`: the repository returns `ErrNotFound` | yes | 404 `not_found` |
| `GET /products` while PostgreSQL is stopped: a connection error | no | 500 `internal` |

Why not just `err == model.ErrNotFound`? An error can be **wrapped** (put inside another error, as we will do in step 16). `==` doesn't look inside the wrapping, but `errors.Is` still finds it.

## Step 15: handlers just record the error

In the handler, every `failErr(c, err)` is replaced by `c.Error(err)` (see the `-` and `+` lines):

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

The `return` after it stays, so the handler stops right there.

## Step 15: `failErr` is removed

`failErr` isn't used anymore, so it is removed from `response.go`, together with the `model` import only it used:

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
```

The new `fmt` import is used on the next slide.

## Step 15: a panic becomes a normal error

A panic also becomes an entry in the `c.Errors` notebook, so it goes the same way:

```diff
 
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

- `fmt.Errorf("panic: %v", recovered)` makes an error with the text `panic: ...`.
- `Panic` no longer writes a response itself. `ErrorHandler` answers with the 500.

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

Remember, what is attached first sits on the **outside**, like the layers of an onion. The request travels from left to right, then the answer comes back from right to left:

```anim
{
  "title": "Middleware order: the request goes right, the answer comes back left",
  "layout": "flow",
  "nodes": [
    {"id": "rid", "label": "RequestID"},
    {"id": "log", "label": "Logger"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "rec", "label": "Recovery"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "rid", "to": "log"},
    {"from": "log", "to": "eh"},
    {"from": "eh", "to": "rec"},
    {"from": "rec", "to": "h"},
    {"from": "h", "to": "rec", "dashed": true},
    {"from": "rec", "to": "eh", "dashed": true},
    {"from": "eh", "to": "log", "dashed": true},
    {"from": "log", "to": "rid", "dashed": true}
  ],
  "steps": [
    {"nodes": ["rid"], "edges": ["rid>log"], "token": {"edge": "rid>log", "label": "request"}, "text": "What is attached first sits on the outside: the request goes through `RequestID` first."},
    {"nodes": ["log", "eh", "rec"], "edges": ["log>eh", "eh>rec"], "token": {"edge": "eh>rec", "label": "request"}, "text": "The request travels from left to right: `Logger`, `ErrorHandler`, `Recovery`."},
    {"nodes": ["h"], "edges": ["rec>h"], "token": {"edge": "rec>h", "label": "request"}, "text": "Then the handler runs."},
    {"nodes": ["h", "rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "On a panic, `Recovery` calls `c.Error`."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "`ErrorHandler` is outside `Recovery`, so it writes the 500 response."},
    {"nodes": ["log"], "edges": ["eh>log"], "token": {"edge": "eh>log", "label": "500"}, "text": "`Logger` is outside `ErrorHandler`, so the log records the final status `ErrorHandler` picked."},
    {"nodes": ["rid"], "edges": ["log>rid"], "token": {"edge": "log>rid", "label": "500"}, "text": "The answer comes back from right to left, out through `RequestID`."}
  ]
}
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

For the client nothing changes. The difference is in the log. Now the cause of a 500 is logged with the same `request_id` as its request line:

```text
level=ERROR msg="request failed" error="panic: demo" request_id=70f0ebd9017a0c27
level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=354.032µs request_id=70f0ebd9017a0c27
level=ERROR msg="request failed" error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused" request_id=ce481ac6ad996763
level=ERROR msg=request method=GET path=/products route=/products status=500 latency=543.78µs request_id=ce481ac6ad996763
```

(The `time=...` prefix is removed so the lines fit.) How to read it:

- Lines 1 and 2 have the same `request_id`: the `request failed` line names the cause, `panic: demo`.
- Lines 3 and 4 are a pair too: the cause is `connection refused` to the database.
- That database message is only in the log, it never reaches the client.

## Step 15: but something is still missing

Look for every place that still writes error JSON:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

```text
internal/handler/response.go:16:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
internal/handler/response.go:34:	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:39:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

There are three result lines, so there are still **three places** that write error JSON.

- `fail` and `failBind` in the handler package still answer wrong input, a non-numeric id, unknown routes, and wrong methods themselves.
- If the error JSON shape has to change (for example to add `request_id`), all three must change.

In step 16 every error goes through `c.Error`, and only `ErrorHandler` writes error JSON.

**Now our API can** log the cause of every 500, and handlers don't need to know how to answer errors.

## Step 16: AppError

In this step you will make an error type of your own that carries its HTTP status, so `ErrorHandler` answers every error.

**Problem:** the `ErrorHandler` middleware only knows one error, `ErrNotFound`. Other errors are still answered in many places:

| Case | Who answers in step 15 |
| --- | --- |
| invalid input | `failBind` in the handler |
| id is not a number | `paramID` calls `fail` |
| no such route, wrong method | `NoRoute`, `NoMethod` call `fail` |
| product not found, database error, panic | the `ErrorHandler` middleware |

There are still two ways of answering an error. We want **only one**: everything goes through `c.Error`, and only `ErrorHandler` writes the response.

The catch is that `ErrorHandler` can't guess that "id is not a number" should be answered with 400 and the code `bad_request`. The error itself has to **carry** that answer, like an order slip already marked "return to the customer with this message".

## Step 16: two kinds of error

Now we have two kinds of error:

| | Sentinel error (`ErrNotFound`) | `AppError` (new) |
| --- | --- | --- |
| Holds | only a message: `product not found` | status `400`, code `bad_request`, message `id must be a number`, and the original cause |
| Used when | the data isn't there (repository, service) | whoever makes the error already knows the answer for the client (handler, service) |
| How it's made | `errors.New("product not found")`, once in `internal/model` | `apperror.New(400, "bad_request", "id must be a number", err)`, where the error happens |

- Sentinels are still used for general cases that know nothing about HTTP.
- An `AppError` is like a complete order slip: `ErrorHandler` just reads what is on it.

## Step 16: `errors.Is` and `errors.As`

`ErrorHandler` recognises both kinds with two functions:

| Function | The question it answers |
| --- | --- |
| `errors.Is(err, model.ErrNotFound)` | "Is this error `ErrNotFound`?" The answer is yes or no. |
| `errors.As(err, &appErr)` | "Is this error an `AppError`? If so, take out its content (`Status`, `Code`, `Message`)." |

An example with `GET /products/abc`. `paramID` records `apperror.New(400, "bad_request", "id must be a number", err)`:

- `errors.Is(err, model.ErrNotFound)`: no.
- `errors.As(err, &appErr)`: yes. Now `appErr.Status` holds `400` and `appErr.Code` holds `"bad_request"`.

`&appErr` is the **place** to put the content: before the call `appErr` is still empty, after it it's filled in.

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

- `AppError` is a struct with four fields: status, code, message, and the original cause.
- In Go, anything with an `Error() string` method counts as an `error`. So `*AppError` is a normal `error` and can be passed to `c.Error`.
- `Unwrap` lets `errors.Is` see the original cause, stored in `Err`.
- `Err` is only for the log. Only `Code` and `Message` are sent to the client.

## Step 16: ErrorHandler maps every error (1/3)

The first part of `ErrorHandler` is the same as in step 15. What's new is in the last three lines:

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
```

- `last` is the last entry in the `c.Errors` notebook.
- `var appErr` and `var ve` are two **empty places**. Later `errors.As` fills one of them if the error matches.

## Step 16: ErrorHandler maps every error (2/3)

Then the answer is picked with a `switch`:

```go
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

`switch {` with nothing after it is a short way to write `if ... else if ... else`. Each `case` holds one yes/no question. The next slide translates it.

## Step 16: ErrorHandler maps every error (3/3)

If that `switch` were written with `if`, it would look like this. It is read from the top: **the first match wins**, the rest are skipped.

| Written with `if` | The question | Answer to the client |
| --- | --- | --- |
| `if errors.As(last.Err, &appErr)` | is this an `AppError`? | that error's `Status` and `Code` |
| `else if errors.As(last.Err, &ve)` | is a `binding` rule broken? | 400 `validation_failed` + `fields` |
| `else if last.IsType(gin.ErrorTypeBind)` | is this some other binding error (broken JSON, wrong type)? | 400 `bad_request` |
| `else if errors.Is(last.Err, model.ErrNotFound)` | is the product missing? | 404 `not_found` |
| `else` (in a `switch` it's called `default`) | none of the above | 500 `internal`, details only in the log |

The `default` branch is the safety net. An unknown error always becomes a 500 with a general message. We never send `err.Error()` (the raw error text) to the client.

```anim
{
  "title": "ErrorHandler: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`"},
    {"id": "app", "label": "an `AppError`?", "kind": "decision"},
    {"id": "appS", "label": "that error's `Status` and `Code`", "kind": "end"},
    {"id": "ve", "label": "a `binding` rule broken?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "another binding error?", "sub": "broken JSON, wrong type", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "nf", "label": "the product is missing?", "sub": "`ErrNotFound`", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, details only in the log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "yes", "beside": true},
    {"from": "app", "to": "ve", "label": "no"},
    {"from": "ve", "to": "s400v", "label": "yes", "beside": true},
    {"from": "ve", "to": "bind", "label": "no"},
    {"from": "bind", "to": "s400b", "label": "yes", "beside": true},
    {"from": "bind", "to": "nf", "label": "no"},
    {"from": "nf", "to": "s404", "label": "yes", "beside": true},
    {"from": "nf", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "`last` is the last entry in the `c.Errors` book; the questions are read from the top, and the first match wins."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: if it is an `AppError`, the client gets that error's `Status` and `Code`."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "`errors.As(last.Err, &ve)`: a `binding` rule is broken → 400 `validation_failed` + `fields`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "`last.IsType(gin.ErrorTypeBind)`: another binding error (broken JSON, wrong type) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: the product is missing → 404 `not_found`."},
    {"nodes": ["s500"], "edges": ["nf>s500"], "token": {"edge": "nf>s500", "label": "500"}, "text": "None of the above: `default` is the safety net, 500 `internal` with a general message, the details only in the log."}
  ]
}
```

The old body of `failBind` moves into a small function `fieldErrors` in the same file, unchanged. `fieldErrors` still sends rule codes (`gt=0`). Steps 31 to 33 turn them into sentences.

## Step 16: handlers label input errors

Every entry in the `c.Errors` notebook can get a **label**. Gin calls it an `ErrorType`. The label `gin.ErrorTypeBind` means "an input mistake from the client":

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

- `c.Error(err).SetType(gin.ErrorTypeBind)`: record the error from `ShouldBind...`, then give it the binding label.
- In `ErrorHandler`, `last.IsType(gin.ErrorTypeBind)` asks "does this entry have the binding label?". If so, the answer is 400.

## Step 16: response.go without error JSON

`response.go` now doesn't write error responses at all. Code that needs a special status makes an `AppError` with `apperror.New(status, code, message, cause)`:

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

For example `paramID`: if the id is not a number, it records a 400 `bad_request` `AppError`, and `ErrorHandler` sends it.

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

Every response is the same as before. For the client nothing changes. For us, changing the shape of error responses now takes **one file**. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

But something is still missing: this API can't be called yet from a frontend on another website. The browser blocks it, as we try at the start of step 17.

**Now our API can** answer every kind of error from one place, and a handler just writes `c.Error(err)` and then `return`.

## Step 17: CORS

In this step you will allow other websites to call our API from the browser.

**What it is for:** letting a frontend at another address (for example React at `http://localhost:3000`) call our API from the **browser**.

| New term | Meaning |
| --- | --- |
| **origin** | the address a website comes from: scheme + host name + port, for example `http://localhost:3000` |
| **CORS** (*Cross-Origin Resource Sharing*) | a browser rule: a website from another origin may only read an API's response if the API allows it |
| **preflight** | an `OPTIONS` request the browser sends first to ask "may I?", before the real request |

```anim
{
  "title": "Preflight: the browser asks \"may I?\" first",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser", "sub": "`localhost:3000`"},
    {"id": "api", "label": "API"}
  ],
  "edges": [
    {"from": "br", "to": "api", "id": "pre", "label": "`OPTIONS`"},
    {"from": "api", "to": "br", "id": "preok", "label": "204 + Allow-Origin", "dashed": true},
    {"from": "br", "to": "api", "id": "post", "label": "`POST`"},
    {"from": "api", "to": "br", "id": "res", "label": "response + Allow-Origin", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["pre"], "token": {"edge": "pre", "label": "Origin"}, "text": "For a `POST` with a JSON body, the browser first sends a **preflight**: an `OPTIONS` request that asks \"may I?\"."},
    {"nodes": ["api"], "edges": ["preok"], "token": {"edge": "preok", "label": "204"}, "text": "An API that allows that origin answers with an `Access-Control-Allow-Origin` header."},
    {"nodes": ["br"], "edges": ["post"], "token": {"edge": "post", "label": "JSON"}, "text": "Only then does the browser send the real request."},
    {"nodes": ["api", "br"], "edges": ["res"], "token": {"edge": "res", "label": "response"}, "text": "Its response carries `Access-Control-Allow-Origin` too, so the JavaScript on that website may read it."}
  ]
}
```

## Step 17: the problem

**Problem:** a browser only lets JavaScript (the code running in a website) read responses from the same origin. For a `POST` with a JSON body, the browser first sends a **preflight**. A test with step 16's code, imitating the browser with curl:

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

Look at the response headers: there is no `Access-Control-Allow-Origin`. That means the API gives no permission, so the browser blocks that `POST`. The browser console (the error message window for developers) only shows "CORS error". A plain GET is also answered without that header, so JavaScript may not read the result.

## Step 17: gin-contrib/cors

No need to write it ourselves. Use the official library from gin-contrib (a collection of extra middleware for Gin):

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

Each field in `cors.Config` becomes one response header. The browser reads those headers to decide whether the request is allowed.

CORS is attached **globally** with `r.Use`. A preflight has no route of its own, so middleware attached to only one route group would never answer it.

## Step 17: run and try it

| Request | Status | CORS headers in the response |
| --- | --- | --- |
| preflight `OPTIONS /products`, `Origin: http://localhost:3000` | 204 | `Allow-Origin: http://localhost:3000`, `Allow-Methods: GET,POST,PUT,DELETE`, `Allow-Headers: Content-Type`, `Max-Age: 600` |
| the same preflight, `Origin: https://evil.com` | 403 | none, empty body |
| `GET /products/1`, `Origin: http://localhost:3000` | 200 | `Allow-Origin: http://localhost:3000`, `Expose-Headers: X-Request-Id` |
| `GET /products/1`, `Origin: https://evil.com` | 403 | none |
| `GET /products/1` without `Origin` (curl, Postman, another server) | 200 | none, and none is needed |

How to read this table:

- The allowed origin (`localhost:3000`) gets the `Allow-Origin` header. Another origin (`evil.com`) is refused with 403.
- A request with no `Origin` (for example from curl, or Postman, an app for trying APIs) still gets 200.

CORS only applies in the browser. curl and other apps don't send `Origin`, so they are not affected. That is why **CORS is not API security**. The security is login (steps 19 and 20) and the rate limit (step 18). The full explanation is in [Golang Gin: Middleware](#gin--middleware).

## Step 17: but something is still missing

CORS doesn't limit **how many** requests come in. Send 200 requests as fast as possible from one terminal:

```bash
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

`sort | uniq -c` counts how many times each status appears:

```text
    200 200
```

This means: status `200` appeared 200 times. All 200 requests are served, in 0.9 seconds. A bot (an automated program) can keep doing this, and every request also loads Redis and the database.

In step 18 we limit the number of requests per IP per minute. An **IP** is the address of the computer sending the request.

**Now our API can** be called from a frontend at another address, only from the websites we allow.

## Step 18: rate limit

In this step you will cap the number of requests from one client.

**Problem:** one client (or bot) can send thousands of requests per second and make the API slow for everyone.

A **rate limit** is a cap on the number of requests in a period of time. Like a rule of "at most 3 free samples per person". We cap the number of requests **per IP per minute** with `redis_rate`. The count lives in Redis, so it stays right even when there are several servers later.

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

- The count is kept per client IP (`c.ClientIP()`), so every IP has its own allowance. If Redis has a problem, the request is still served.
- The `X-RateLimit-Remaining` header tells the client how many requests it has left.
- This middleware can **reject** a request: `c.AbortWithStatusJSON` stops the chain, so the handler doesn't run. Status **429 Too Many Requests** means "too many requests".
- The 429 response is written right here. The `ErrorHandler` middleware sees that the response is already written (`c.Writer.Written()`) and doesn't overwrite it.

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

`SetTrustedProxies(nil)` matters. A **proxy** is a go-between server in front of our API, which passes on the real client IP in the `X-Forwarded-For` header. By default Gin trusts that header from anyone, so a client could fake its IP and slip past the limit. `nil` means "trust no proxy at all". (That is also what the `You trusted all proxies` warning, shown at every server start until now, means.)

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

Look at the `X-Ratelimit-Remaining` column going down 2, 1, 0, then the 4th request is refused with 429. `Retry-After: 20` means "try again in 20 seconds". The body of the 4th response: `{"error":{"code":"rate_limited","message":"too many requests"}}`.

```anim
{
  "title": "A limit of 3 per minute: the 4th request is refused",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "rl", "label": "RateLimit"},
    {"id": "redis", "label": "Redis"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "rl", "id": "r1", "label": "request 1"},
    {"from": "rl", "to": "redis", "id": "c1", "label": "count per IP"},
    {"from": "rl", "to": "h", "label": "`c.Next()`"},
    {"from": "rl", "to": "client", "id": "ok", "label": "2 left", "dashed": true},
    {"from": "client", "to": "rl", "id": "r4", "label": "request 4"},
    {"from": "rl", "to": "redis", "id": "c4", "label": "count per IP"},
    {"from": "rl", "to": "client", "id": "no", "label": "429", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "rl"], "edges": ["r1"], "token": {"edge": "r1", "label": "request"}, "text": "Every request goes through the rate limit middleware first."},
    {"nodes": ["rl", "redis"], "edges": ["c1"], "token": {"edge": "c1", "label": "IP"}, "text": "The count is kept in Redis per client IP (`c.ClientIP()`)."},
    {"nodes": ["h", "client"], "edges": ["rl>h", "ok"], "token": {"edge": "ok", "label": "200"}, "text": "There is allowance left: the handler runs, and `X-Ratelimit-Remaining` drops to 2."},
    {"nodes": ["client", "rl", "redis"], "edges": ["r4", "c4"], "token": {"edge": "r4", "label": "request"}, "text": "Requests 2 and 3 pass too (1 left, then 0), then the 4th request arrives."},
    {"nodes": ["rl", "client"], "edges": ["no"], "token": {"edge": "no", "label": "429"}, "text": "The allowance is used up: `c.AbortWithStatusJSON` answers 429 and the handler does not run."}
  ]
}
```

A fifth request with a fake `X-Forwarded-For: 1.2.3.4` header still gets **429**, because the IP can't be faked. The meaning of the `Retry-After` header is covered in [Golang Gin: Headers](#gin--header), and how limits work in [Rate Limit Concepts](#rate-limit--pengantar).

The 200-request loop from the end of step 17, repeated with the default limit (60 per minute):

```text
     60 200
    140 429
```

This means: the first 60 requests are served (status 200), the other 140 are turned away (status 429) before they reach a handler.

But something is still missing: anyone, without logging in, may change and delete products. The experiment is at the start of step 19.

**Now our API can** turn away clients that send too many requests, with the same rule on every server.

## Step 19: users, register, and login

In this step you will build user accounts: sign up (register) and sign in (login), with passwords stored safely.

**Problem:** anyone can change and delete products. A test with step 18's code, with no login at all:

```bash
curl -i -X DELETE localhost:8080/products/3
```

```text
HTTP/1.1 204 No Content
```

Look at `204 No Content`: the product is deleted right away. We need **accounts**: only logged-in users may write data. The next two steps:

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

- `User` is stored in the `users` table. What is stored is not the password but `PasswordHash` (explained on the next slide).
- `PasswordHash` has the tag `json:"-"`, so it is never sent to the client.
- `uniqueIndex` makes PostgreSQL reject the same email twice.
- `binding:"required,email"`: the email must be filled in and must look like an email.
- `max=72` because bcrypt only reads the first 72 bytes of a password.
- `ErrEmailTaken` is a new sentinel, just like `ErrNotFound`: made once with `errors.New` in the `model` package.

## Step 19: why bcrypt

**A password must never be stored as it is.** If the database leaks, every password leaks with it. What we store is a **hash**: the result of "scrambling" the password into other text that can't be turned back. **bcrypt** is a way of making hashes built specially for passwords:

| | Content of the `password_hash` column |
| --- | --- |
| The real password | `rahasia123` (not stored) |
| What bcrypt stores | `$2a$10$LsAJsDS5gcBQDCvmV.jnveddaVa3MbZAp35iFpdnM0npx.IDtQFT.` |

- A hash is **one-way**: it can't be turned back into the password.
- At login, bcrypt scrambles the typed password the same way, then compares the result with the stored hash.
- Every hash uses a **salt**, a random extra added before scrambling. So two users with the same password get different hashes.
- `$10$` is the **cost** (the amount of work): bcrypt is slow on purpose, so an attacker can't try millions of passwords per second.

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

- The pattern is the same as the product repository: a `UserRepository` interface, then an implementation with GORM.
- `Create` turns the "email already exists" error (`gorm.ErrDuplicatedKey`) into `model.ErrEmailTaken`.
- `ByEmail` finds a user by email.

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
- The repository returns the sentinel `model.ErrEmailTaken`. The service knows what it means for the client, so the service turns it into a 409 `AppError`. Status **409 Conflict** means "clashes with data that already exists". The original cause is still kept in `Err`.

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

- `bcrypt.CompareHashAndPassword` compares the typed password with the stored hash.
- `errBadLogin` is one `AppError` (status **401 Unauthorized**, meaning "we don't know who you are yet") made once above `NewAuthService`.
- An unknown email and a wrong password both return `errBadLogin`. If the messages were different, an attacker could guess which emails are registered.

## Step 19: handler (1/2)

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
```

- Two new routes: `POST /auth/register` and `POST /auth/login`.
- `register` reads the input, calls the service, then answers 201 with the user's data.

## Step 19: handler (2/2)

```go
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

- `login` has the same shape, it just calls `h.svc.Login` and answers 200.
- The handler only does `c.Error(err)` and then `return`. **`ErrorHandler` doesn't need to change at all**: the 409 and 401 errors already carry their own status and code. This is what the `AppError` from step 16 is for.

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

- `TranslateError: true` makes GORM turn PostgreSQL errors into GORM errors we can check, for example `gorm.ErrDuplicatedKey`.
- `AutoMigrate` now also creates the `users` table.
- Auth is wired from the bottom up (repository, service, handler), then its routes are registered.

## Step 19: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi@example.com","password":"rahasia123"}` | 201 | `{"id":1,"email":"budi@example.com"}` |
| the same register again | 409 | `{"error":{"code":"email_taken","message":"email already registered"}}` |
| `POST /auth/register` `{"email":"bukan-email","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}}` |
| `POST /auth/login` with the right password | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |
| `POST /auth/login` with a wrong password | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/login` with an unregistered email | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |

How to read this table:

- The same register twice: the second gets 409 `email_taken`.
- A wrong password and an unknown email get **exactly the same** answer, as planned.
- The register and login responses never contain `password_hash`.

Login can already check the password, but it **doesn't give back anything yet** that can be used in the next request. That is step 20's job. A fuller example project with bcrypt is in [Example Project: Shop API Project (Gin)](#gin-project--readme-md).

## Step 19: but something is still missing

Log in, then try to delete a product **without** anything from that login:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
curl -i -X DELETE localhost:8080/products/7
```

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}
HTTP/1.1 204 No Content
```

- First line: the login response holds nothing that could be sent again in the next request.
- `DELETE` without logging in still gets **204**. Login and the product routes aren't connected at all yet.

In step 20 login hands out a **token**, and the write routes require it.

**Now our API can** register users and check passwords safely.

## Step 20: JWT token

In this step you will hand out a token at login, then require that token for POST, PUT, and DELETE.

**Problem:** login in step 19 only answers "login ok". HTTP doesn't remember anything between requests, so the next request (for example `DELETE /products/3`) can't prove that its sender has logged in.

The fix is a **token**, something like a concert wristband. When login succeeds, the server gives a token. The client sends that token in a header on every following request:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

```anim
{
  "title": "Login hands out a token, the Auth middleware checks it",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "login", "label": "login"},
    {"id": "auth", "label": "Auth"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "login", "label": "email + password"},
    {"from": "login", "to": "client", "label": "token", "dashed": true},
    {"from": "client", "to": "auth", "label": "Bearer token"},
    {"from": "auth", "to": "auth", "label": "check token"},
    {"from": "auth", "to": "h", "label": "`c.Next()`"},
    {"from": "auth", "to": "client", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "login"], "edges": ["client>login"], "token": {"edge": "client>login", "label": "login"}, "text": "The client logs in with an email and a password."},
    {"nodes": ["login", "client"], "edges": ["login>client"], "token": {"edge": "login>client", "label": "token"}, "text": "Login succeeds: the server gives a token, like a concert wristband."},
    {"nodes": ["client", "auth"], "edges": ["client>auth"], "token": {"edge": "client>auth", "label": "token"}, "text": "The next request, for example `POST /products`, sends the token in the `Authorization` header."},
    {"nodes": ["auth"], "edges": ["auth>auth"], "text": "The `Auth` middleware checks the token's signature and expiry."},
    {"nodes": ["auth", "h"], "edges": ["auth>h"], "token": {"edge": "auth>h", "label": "user_id"}, "text": "The token is valid: the user ID is stored with `c.Set(\"user_id\", ...)`, then `c.Next()` passes on to the handler."},
    {"nodes": ["auth", "client"], "edges": ["auth>client"], "token": {"edge": "auth>client", "label": "401"}, "text": "No token, or an invalid one: answer 401, and the handler never runs."}
  ]
}
```

## Step 20: what a JWT is

A **JWT** (*JSON Web Token*) is a token that holds data plus a **signature**. The data inside is called **claims**, for example the user ID and the expiry time. The signature is made with a **secret** (a secret key) only the server knows. If the token's content changes even slightly, the signature no longer matches and the token is rejected.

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

- `newToken` makes a token. `Subject` holds the user ID, `ExpiresAt` the expiry time. The library checks `exp` automatically.
- `SignedString([]byte(s.cfg.Secret))` signs the token with the secret.
- `ParseToken` checks the signature and the expiry, then returns the user ID.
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

- `strings.CutPrefix(..., "Bearer ")` takes the token from the `Authorization` header. If there is none, answer 401 `login required`.
- If the token isn't valid or has expired, answer 401 `invalid or expired token`.
- If it is valid, the user ID is stored with `c.Set("user_id", ...)`, then `c.Next()` passes on to the handler.

Just like the rate limit, this middleware can **reject** a request with `AbortWithStatusJSON`, so the handler never runs.

## Step 20: only for write routes

Middleware can be attached to **a single route**, just by writing it before the handler. `g.POST("", auth, h.create)` means: run `auth` first, then `h.create`. GET doesn't get `auth`, so it stays open to everyone:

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

## Step 20: main.go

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

## Step 20: run and try it (1/2)

```bash
curl -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4MDc5NTE0LCJpYXQiOjE3OTgwNzg2MTR9.5TfQHFaxTWp8nOuA1joKX-tt04GPVD1_l1ElPFA_FwY"}
```

This token has three parts separated by dots. Its middle part is only written in **base64** (a way of writing data as letters and digits), not locked. Anyone can read it: `{"sub":"1","exp":1798079514,"iat":1798078614}` (user ID 1, expiry time, time created). So never put secret data in a JWT.

## Step 20: run and try it (2/2)

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST /products` with the token from login | 201 | `{"id":4,"name":"Roti","price":12000}` |
| `POST /products` with the token changed by one letter | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `DELETE /products/4` with an expired token (`APP_AUTH_TOKEN_TTL=1s`, wait 2 seconds) | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `GET /products/1` without a token | 200 | `{"id":1,"name":"Kopi","price":20000}` |

How to send the token: add `-H 'Authorization: Bearer <token>'` to curl. Look at the third row: a token with one letter changed is rejected right away, and the last row: GET stays open without a token.

Refresh tokens, logout, and how to store the token on the client are covered in [JWT Concepts](#jwt--pengantar) and [JWT Middleware](#jwt--middleware).

But something is still missing: the server waits for the database for as long as it takes. If one query is very slow, the client waits with no limit too. The experiment is at the start of step 21.

**Now our API can** allow data changes only for users who have logged in.

## Step 21: a time limit per request

In this step you will give every request a time limit, so the server stops waiting when something takes too long.

**What it is for:** stopping one slow query from holding the client and a database connection without limit. It is better to answer `504` (**Gateway Timeout**, "the server took too long to answer") after a few seconds than to make the client wait forever.

**Problem:** to test this, the `products` table is locked from `psql` for 8 seconds, as if another query were very slow. While it is locked, other queries have to wait:

```sql
BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;
```

With step 20's code, `GET /products` waits too. A curl limited to 6 seconds (`--max-time 6`) gives up without getting any answer:

| What we measured | Result |
| --- | --- |
| Time | 6.0 seconds, then curl gives up |
| Status | none (curl records `000`) |
| curl exit code | `28` (timeout) |

Look at the status `000`: the server answered nothing at all. The server never decides "this is taking too long". It waits as long as the database waits.

## Step 21: what a context is

In step 6 we called a **context** a "note" that travels with one request. Now we use the most useful thing in it: **news of a cancel**.

Think of a context as a **stopwatch** passed from hand to hand: the handler gives it to the service, the service to the repository, the repository to GORM. Anyone holding it can ask "has the time run out yet?".

| New term | What it means |
| --- | --- |
| `ctx` | the variable name usually used for a context |
| `context.WithTimeout(parent, d)` | makes a new context from the `parent` context, with a stopwatch of `d` (for example 2 seconds) |
| **cancelled** | the stopwatch ran out, or was stopped by hand. Once cancelled, a context can't come back to life |
| `ctx.Done()` | the context's "bell": quiet while the context is alive, rings as soon as the context is cancelled |
| `context.DeadlineExceeded` | Go's built-in error that means "cancelled because the time ran out" |

A context **does not force** any code to stop. It only carries the news. Only code that listens for the bell stops.

## Step 21: the idea

What happens to `GET /products` while the table is locked, with a 2-second limit:

| No | What happens | The code |
| --- | --- | --- |
| 1 | the request comes in. The middleware makes a new context with a 2-second stopwatch | `context.WithTimeout(c.Request.Context(), d)` |
| 2 | that context is attached to the request, then the handler runs | `c.Request.WithContext(ctx)`, then `c.Next()` |
| 3 | the handler, service and repository pass that context on to GORM. The query is sent, then waits for the table to be released | `db.WithContext(ctx)` |
| 4 | second 2: the stopwatch runs out, the `ctx.Done()` bell rings | (automatic) |
| 5 | GORM hears that bell, stops waiting, then returns an error that wraps `context.DeadlineExceeded` | (inside GORM) |
| 6 | the handler records that error, then `ErrorHandler` answers 504 | `c.Error(err)` |
| 7 | the middleware finishes, the stopwatch is released | `defer cancel()` |

```anim
{
  "title": "A 2-second stopwatch for GET /products",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "Timeout"},
    {"id": "h", "label": "handler", "sub": "down to repository"},
    {"id": "gorm", "label": "GORM"}
  ],
  "edges": [
    {"from": "mw", "to": "mw", "id": "start", "label": "2 s stopwatch"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "gorm", "label": "`ctx`"},
    {"from": "gorm", "to": "gorm", "id": "bell", "label": "`ctx.Done()`"},
    {"from": "gorm", "to": "h", "label": "error", "dashed": true},
    {"from": "h", "to": "h", "id": "ans", "label": "ErrorHandler: 504"},
    {"from": "mw", "to": "mw", "id": "cancel", "label": "`cancel()`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["start"], "text": "The request comes in; the middleware makes a new context with a 2-second stopwatch."},
    {"nodes": ["mw", "h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "That context is attached to the request, then the handler runs."},
    {"nodes": ["h", "gorm"], "edges": ["h>gorm"], "token": {"edge": "h>gorm", "label": "ctx"}, "text": "The handler, service and repository pass the context on to GORM; the query waits for the table to be released."},
    {"nodes": ["gorm"], "edges": ["bell"], "text": "Second 2: the stopwatch runs out, the `ctx.Done()` bell rings."},
    {"nodes": ["gorm", "h"], "edges": ["gorm>h"], "token": {"edge": "gorm>h", "label": "err"}, "text": "GORM stops waiting and returns an error that wraps `context.DeadlineExceeded`."},
    {"nodes": ["h"], "edges": ["ans"], "text": "The handler records that error, then `ErrorHandler` answers 504."},
    {"nodes": ["mw"], "edges": ["cancel"], "text": "The middleware finishes, and the stopwatch is released with `defer cancel()`."}
  ]
}
```

The next slides show the code for each number.

## Step 21: the Timeout middleware

New file `internal/middleware/timeout.go`:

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

| Line | What it means |
| --- | --- |
| `context.WithTimeout(c.Request.Context(), d)` | make a new context from the request's context, with a stopwatch of `d`. It returns **two** things: `ctx` and `cancel` (number 1) |
| `ctx` | the new context, to be passed on to the handler |
| `cancel` | a function that stops the stopwatch by hand |
| `defer cancel()` | call `cancel` when the middleware finishes (number 7) |
| `c.Request = c.Request.WithContext(ctx)` | replace the request with a copy that carries the new `ctx` (number 2) |
| `c.Next()` | run the handler. The middleware waits on this line until the handler is done |

## Step 21: why `defer cancel()`

Most requests finish long before the limit. For example, a normal `GET /products`: 4.7 ms.

| Without `cancel()` | With `defer cancel()` |
| --- | --- |
| the request finishes in 4.7 ms, but the stopwatch keeps running until the limit runs out | the stopwatch is stopped as soon as the request finishes |
| every request leaves one stopwatch behind in memory | nothing is left behind |

- `defer` means "run this when the function finishes", however it ends: success, error, or time running out.
- Calling `cancel` after the time has run out is safe: it has no effect.
- The new context is made from `c.Request.Context()`, so it is also cancelled if the client leaves first, as in step 6.

## Step 21: how the query knows time is up

The handler doesn't check the stopwatch itself. It only **passes the context on**, as it has done since steps 6 and 9 (number 3):

| Where | The line | What it does |
| --- | --- | --- |
| handler `list` | `h.svc.List(c.Request.Context(), q)` | takes the context from the request (now holding the stopwatch), then gives it to the service |
| service | `s.repo.List(ctx, q.Q, q.Limit)` | passes it on to the repository |
| repository | `r.db.WithContext(ctx)` | gives it to GORM |
| GORM | (inside the library) | waits for the database's answer **while** listening for the `ctx.Done()` bell. Whichever comes first wins |

So not a single line in the handler, service or repository has to change.

What does **not** stop: code that doesn't take a context, for example `time.Sleep` or a long loop. This middleware doesn't "kill" the handler. It only rings the bell.

## Step 21: mapped to 504

When the time runs out, GORM returns an error that wraps `context.DeadlineExceeded` (number 5). One new branch in `ErrorHandler` turns it into a 504 (number 6):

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

- `errors.Is` (step 15) looks inside the wrapping, so GORM's error is still recognised as `context.DeadlineExceeded`.
- This branch comes before `default`, so a timeout no longer becomes a 500.

## Step 21: attaching the middleware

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

Look at `latency=2.002967825s` in the log: the request stops at exactly 2 seconds with a clear JSON answer. Once the lock is released, requests are back to normal (200, 4 ms). The full explanation is in [Golang Gin: Context, Goroutines & Timeout](#gin--context).

## Step 21: but something is still missing

Shop products need photos. Try sending a small PNG image, `kopi.png`. The option `-F image=@kopi.png` sends the file `kopi.png` as a field named `image`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

There is no route that accepts files yet. In step 22 we start with the simplest upload of one file.

**Now our API can** stop waiting for work that takes too long and tell the client clearly.

## Step 22: uploading one file

In this step you will build a route that accepts one image file and saves it in a folder.

**What it is for:** shop products need photos. The admin app (or Postman, or curl) sends an image file to the API, and the API stores it. Sending a file to a server is called an **upload**.

**Problem:** up to step 21, our API only accepts JSON. Files aren't sent as JSON. Browsers and curl send files in the **`multipart/form-data`** format: one body with several parts (**fields**), and each part can be text or a file. Like an envelope holding several sheets: a letter (text) and a photo (a file).

We start with the **simplest** version, then improve it over five steps. At every step we check it with curl, then look for what is still missing:

| Step | What is added |
| --- | --- |
| 22 (this one) | upload one file, saved as it is |
| 23 | upload many files at once |
| 24 | simple checks: required, count, size, extension, unique name |
| 25 | the complete version: body limit, real content check, login, check everything first, config |
| 26 | saved files can be downloaded through a URL |

## Step 22: the upload handler (1/2)

A new file, `internal/handler/upload.go`:

```go
package handler

import (
	"net/http"
	"path/filepath"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// UploadHandler: receives product image files and saves them in the dir folder.
type UploadHandler struct {
	dir string
}

func NewUploadHandler(dir string) *UploadHandler {
	return &UploadHandler{dir: dir}
}

func (h *UploadHandler) Register(r gin.IRouter) {
	r.POST("/images", h.single)
}
```

- `UploadHandler` keeps the target folder's name in its `dir` field. Its route is `POST /images`.

## Step 22: the upload handler (2/2)

```go
// single: one file from the "image" field
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // the field name in the form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	dst := filepath.Join(h.dir, file.Filename) // save with the original name from the client
	if err := c.SaveUploadedFile(file, dst); err != nil {
		c.Error(err) // failed to write to disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
}
```

- `c.FormFile("image")` looks for the form part named `image` that holds a file. The result is a `*multipart.FileHeader`: the file name, its size, and a way to open its content. Nothing is saved yet.
- `filepath.Join(h.dir, file.Filename)` builds the target path, for example `uploads/kopi.png`. The file name is taken as it is from the client.
- `c.SaveUploadedFile(file, dst)` copies the file's content to `dst`. The `uploads` folder is created automatically if it doesn't exist.
- If there is no `image` field, the handler sends a 400 `AppError` through `c.Error`, just like `paramID` in step 16.

## Step 22: main.go

```diff
 	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
 	authH := handler.NewAuthHandler(authSvc)
+	uploadH := handler.NewUploadHandler("uploads") // target folder for uploads
 
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
@@ ... @@
 	h.Register(r, middleware.Auth(authSvc)) // auth for the write routes
 	authH.Register(r)
+	uploadH.Register(r)
 	r.Run(cfg.Server.Addr)
 }
```

The upload handler is created with the folder `"uploads"`, then its routes are registered. The target folder is still written straight in the code. It moves to the config in step 25.

## Step 22: run and try it (1/2)

Get a small PNG image ready. Any image will do; we use `kopi.png` (74 bytes).

```bash
go run ./cmd/api
curl -i -F image=@kopi.png localhost:8080/images
```

- `-F` makes curl send `multipart/form-data`.
- `image=@kopi.png` means: the field `image`, whose content is the **file** `kopi.png`. The `@` means "read from a file".

## Step 22: run and try it (2/2)

The response from curl:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 59
X-Request-Id: e910c7814f03e83d
Date: Thu, 24 Dec 2026 03:36:34 GMT
Content-Length: 29

{"file":"kopi.png","size":74}
```

Look at `201 Created` and the body `{"file":"kopi.png","size":74}`: the server received a 74-byte file. Check with `ls -l uploads` too (a command that lists a folder's content with sizes): there is a `kopi.png` of 74 bytes, the same as the original file. So its content was copied whole.

| Request | Status | Response |
| --- | --- | --- |
| `-F image=@kopi.png` | 201 | `{"file":"kopi.png","size":74}` |
| `-F name=kopi` (a form without a file) | 400 | `{"error":{"code":"bad_request","message":"field image is required"}}` |

## Step 22: but something is still missing

The upload works. Now let's send some odd things:

```bash
# another file (79 bytes), but sent with the name kopi.png
curl -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
# plain text named .png
echo 'echo hacked' > virus.png
curl -F image=@virus.png localhost:8080/images
# a 50 MB file
head -c 52428800 /dev/zero > raksasa.png
curl -F image=@raksasa.png localhost:8080/images
```

- `;filename=kopi.png` changes the file name curl sends.
- `echo 'echo hacked' > virus.png` creates a plain text file named `virus.png`.
- `head -c 52428800 /dev/zero > raksasa.png` creates a file holding 50 MB of zeros.

| Attempt | Response | What happens |
| --- | --- | --- |
| another file named `kopi.png` | 201 `{"file":"kopi.png","size":79}` | the old `kopi.png` (74 bytes) is **overwritten**, gone without a warning |
| the text file `virus.png` | 201 `{"file":"virus.png","size":12}` | saved. `file uploads/virus.png` answers `ASCII text`, not an image |
| `raksasa.png`, 50 MB | 201 `{"file":"raksasa.png","size":52428800}` | saved in full, with no size limit |
| every attempt above | | sent **without a token**: anyone can fill up the server's disk |

Look at the Response column: all of them are 201. The `file` command in the second row is a program that guesses a file's type from its content.

## Step 22: what about dangerous file names?

The file name comes from the client. Let's try names that try to get out of the `uploads` folder. This attack is called **path traversal**: `..` means "the folder above", so `../../config.yaml` tries to write a file two folders above `uploads`:

| Name sent | Result |
| --- | --- |
| `../../config.yaml` | 201, saved as `uploads/config.yaml`. Go already strips the folder part (`filepath.Base` in the `mime/multipart` package), so it **can't get out** of the folder |
| `..\..\evil.exe` | 201, saved inside `uploads` with that odd name. On Linux, `\` is not a folder separator. The file doesn't show up in a plain `ls` because its name starts with a dot |
| `..` | 500. The server tries to write to `uploads/..` (the project folder itself), fails with `open .: is a directory`, and the project folder's permissions change from `755` to `750` |

So path traversal with `/` is **already prevented by Go**. But a name from the client still can't be trusted: it can overwrite another file, it can be odd, and it can cause a 500 error.

**Now our API can** accept one file, but it accepts **anything**: any name, any content, any size, from anyone. We fix this bit by bit. Before that, step 23 adds uploading many files.

## Step 23: uploading many files

In this step you will accept several files at once in one request.

**What it is for:** a product usually has several photos (front, side, packaging). It is handier to send them in **one request**.

**Problem:** `c.FormFile` only takes the **first file**. A test with step 22's code, two files in the same field:

```bash
curl -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

The result is 201 `{"file":"kopi.png","size":74}`, and `ls uploads` only holds `kopi.png`. Look: there is only one file name in the response. The file `teh.png` is ignored without any message.

## Step 23: c.MultipartForm

For many files, use `c.MultipartForm()`, which reads the **whole form** at once. A new route, `POST /images/many`:

```diff
 func (h *UploadHandler) Register(r gin.IRouter) {
 	r.POST("/images", h.single)
+	r.POST("/images/many", h.many)
 }
 
@@ ... @@
 	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
 }
+
+// many: many files at once, all with the field name "images"
+func (h *UploadHandler) many(c *gin.Context) {
+	form, err := c.MultipartForm() // the whole form: text fields and files
+	if err != nil {
+		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err))
+		return
+	}
+	files := form.File["images"] // []*multipart.FileHeader
+	names := make([]string, 0, len(files))
+	for _, file := range files {
+		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, file.Filename)); err != nil {
+			c.Error(err)
+			return
+		}
+		names = append(names, file.Filename)
+	}
+	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
+}
```

- `form.File` is a **map** (key → value pairs): field name → list of files (`[]*multipart.FileHeader`). Every file is sent with the same field name, `images`.
- `form.Value` (not used here) holds the plain text fields of the same form.
- Every file is saved the same way as in step 22.

## Step 23: run and try it

```bash
curl -i -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

`-F` can be repeated. Every `-F images=@...` adds one file to the `images` field.

| Request | Status | Response |
| --- | --- | --- |
| `-F images=@kopi.png -F images=@teh.png` | 201 | `{"count":2,"files":["kopi.png","teh.png"]}` |
| a JSON body (`-H 'Content-Type: application/json' -d '{}'`) | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |

Look at `"count":2` and the two file names in the response. `ls -l uploads` now holds `kopi.png` and `teh.png`, 74 bytes each. Second row: a body that isn't multipart is rejected with 400.

## Step 23: but something is still missing

Three attempts: a form with no file, 30 files at once (the `for` loop builds 30 `-F` options), and a mix of odd files:

```bash
# a form with no file at all
curl -F title=kosong localhost:8080/images/many
# 30 files at once
args=""; for i in $(seq 30); do args="$args -F images=@kopi.png;filename=k$i.png"; done
curl $args localhost:8080/images/many
# a real PNG + text + a random 3 MB file
head -c 3145728 /dev/urandom > besar.jpg
curl -F images=@teh.png -F images=@virus.png -F images=@besar.jpg localhost:8080/images/many
```

| Attempt | Status | Response |
| --- | --- | --- |
| a form with no file | 201 | `{"count":0,"files":[]}`: "success", although nothing was uploaded |
| 30 files at once | 201 | `{"count":30,"files":["k1.png","k2.png",...]}`, and the `uploads` folder now holds 32 files |
| `teh.png` + `virus.png` + `besar.jpg` (3 MB) | 201 | `{"count":3,"files":["teh.png","virus.png","besar.jpg"]}` |

All of them get 201, including the ones that are clearly wrong. Plus every shortcoming from step 22. What we will fix in step 24:

| Shortcoming | Simple fix |
| --- | --- |
| no file still gives 201 | at least 1 file is required |
| no limit on the number of files | 5 files at most |
| no size limit | `file.Size` at most 2 MiB (about 2 MB) |
| any content is accepted | the **extension** (the end of the file name) must be `.png`, `.jpg`, or `.jpeg` |
| files with the same name overwrite each other | make a new, unique name |

**Now our API can** accept many files in one request.

## Step 24: simple checks

In this step you will reject files that are clearly wrong, with the simplest checks.

**Problem:** the five shortcomings in the table above. We fix them the **simplest** way first, using only the data already in the `*multipart.FileHeader`: `Size` and `Filename`.

The rules go at the top of `upload.go`:

```go
const (
	maxFiles = 5       // at most 5 files per request
	maxSize  = 2 << 20 // 2 MiB per file
)

// allowed extensions, taken from the file name
var allowedExt = map[string]bool{".png": true, ".jpg": true, ".jpeg": true}
```

- `maxFiles` and `maxSize` are the limits on count and size. `2 << 20` means 2 × 1,048,576 bytes = **2 MiB**.
- `allowedExt` is the list of allowed extensions.

## Step 24: the check and uniqueName functions

At the end of `upload.go`:

```go
// check: simple checks for one file, from its size and name
func check(file *multipart.FileHeader) error {
	if file.Size > maxSize {
		return apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", "each file must be at most 2 MiB", nil)
	}
	ext := strings.ToLower(filepath.Ext(file.Filename)) // "Foto.PNG" -> ".png"
	if !allowedExt[ext] {
		return apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "only .png and .jpg files are allowed", nil)
	}
	return nil
}

// uniqueName: a new name from the current time, so files don't overwrite each other
func uniqueName(file *multipart.FileHeader) string {
	ext := strings.ToLower(filepath.Ext(file.Filename))
	return strconv.FormatInt(time.Now().UnixNano(), 10) + ext // e.g. 1798086134123456789.png
}
```

- `filepath.Ext("Foto.PNG")` gives `.PNG`, then `strings.ToLower` turns it into `.png`.
- `check` rejects a file that is too big, then a file whose extension isn't on the list.
- The error statuses are chosen to fit: **413** Payload Too Large ("too big") for the size, **415** Unsupported Media Type ("file type not supported") for the file type.
- `uniqueName` doesn't use the original name. The new name is made from the current time in nanoseconds, plus the extension.

## Step 24: used in single

```go
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // the field name in the form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	if err := check(file); err != nil {
		c.Error(err)
		return
	}
	name := uniqueName(file)
	if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
		c.Error(err) // failed to write to disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": name, "size": file.Size})
}
```

The order: read the file, **check** it, make a new name, and only then save. The response now holds the new name, not the name from the client.

## Step 24: used in many

```go
	files := form.File["images"] // []*multipart.FileHeader
	if len(files) == 0 {
		c.Error(apperror.New(http.StatusBadRequest, "no_file", "send at least one file in field images", nil))
		return
	}
	if len(files) > maxFiles {
		c.Error(apperror.New(http.StatusBadRequest, "too_many_files", "at most 5 files per request", nil))
		return
	}
	names := make([]string, 0, len(files))
	for _, file := range files {
		if err := check(file); err != nil {
			c.Error(err)
			return
		}
		name := uniqueName(file)
		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
			c.Error(err)
			return
		}
		names = append(names, name)
	}
	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
```

The number of files is checked first (0 and more than 5 are rejected). Then every file is checked right before it is saved.

## Step 24: run and try it

To see the status without `-i`, add `-w ' [%{http_code}]\n'`: curl prints the status after the body. `echo halo > catatan.txt` creates a small text file to try:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
echo halo > catatan.txt
curl -s -w ' [%{http_code}]\n' -F image=@catatan.txt localhost:8080/images
```

| Attempt | Status | Response |
| --- | --- | --- |
| `kopi.png` | 201 | `{"file":"1798083477456197291.png","size":74}` |
| another file named `kopi.png` | 201 | `{"file":"1798083477461482185.png","size":79}` |
| `catatan.txt` | 415 | `{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}}` |
| `besar.jpg`, 3 MB | 413 | `{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}}` |
| the name `..` | 415 | same as `catatan.txt` (in step 22 it became a 500) |
| many: no file | 400 | `{"error":{"code":"no_file","message":"send at least one file in field images"}}` |
| many: 6 files | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"count":2,"files":["1798083477500359392.png","1798083477500435020.png"]}` |

How to read this table:

- The first two rows: the file name in the response is now a number, not `kopi.png`. `ls -l uploads` holds two files (74 and 79 bytes). Files with the same name **no longer overwrite each other**.
- Wrong files are rejected with a clear code: 415, 413, or 400.

## Step 24: but something is still missing (1/2)

Send `virus.png` again, then one good file and one file that is too big in one request:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
ls uploads
```

| Attempt | Status | What happens |
| --- | --- | --- |
| `virus.png` (text) | 201 `{"file":"1798083477505563965.png","size":12}` | it gets through. The extension is only a **name**, and the client writes the name |
| `kopi.png` + `besar.jpg` (3 MB) | 413 | but `kopi.png` was **already saved** first (the `uploads` folder gains 1 file). The client thinks everything failed, but half of it was saved |
| every attempt above | | still **without a token** |

Names made from the time are also easy to guess: if one file is called `1798083477456197291.png`, other files have names close to that number.

## Step 24: but something is still missing (2/2)

A 50 MB file is rejected with 413, but **when** is it rejected? We send it with the speed limited to 10 MB/second (`--limit-rate 10M`, like a fast internet connection), while watching the system's **temp folder** in another terminal. The temp folder is the folder for temporary files:

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' \
  -F image=@raksasa.png localhost:8080/images
# another terminal, while the upload runs
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

| Time | What we see |
| --- | --- |
| second 4 | the temp folder holds `multipart-1376977635`, 42,205,037 bytes |
| second 5 | the 413 `file_too_large` response. curl records `upload=52429001 time=4.997592`: the **whole** 50 MB was sent first |
| after the response | `multipart-1376977635` (52,428,800 bytes) is **still there** |

Look at `upload=52429001` in the second row: the whole file was sent before it was rejected.

## Step 24: why the server takes in 50 MB first

- `file.Size` can only be checked **after** the whole body has been read. The server takes in 50 MB first, and only then rejects it.
- `router.MaxMultipartMemory` (32 MiB by default) is **not an upload limit**. It is only a memory limit. The rest is written to a temporary file on disk.

## Step 24: why the temporary file is left behind

Remember the result: `multipart-1376977635` (52,428,800 bytes) is **still there** after the response. Why?

1. **Where a big file is stored:** an upload bigger than `MaxMultipartMemory` (32 MiB) isn't kept in memory. Go writes it to the temp folder as a temporary file. That is `multipart-1376977635`.
2. **Who normally deletes it:** when the request ends, Go deletes that temporary file itself. But Go only looks at the form of the **original request**.
3. **Why it fails this time:** the `Timeout` middleware (step 21) replaces `c.Request` with a **copy** (`c.Request.WithContext(ctx)`). The handler reads the form through that copy, so the temporary file is recorded on the copy, not on the original request. Go cleans up the original request, and the file is missed.
4. **The fix (step 25):** the handler itself calls `RemoveAll()` once it is done with the form.

Like a cleaner who only clears the table written on the original order slip, while the guest has already moved to another table. We checked: without `Timeout`, the file is deleted.

```anim
{
  "title": "Why multipart-... is left in the temp folder",
  "layout": "sequence",
  "nodes": [
    {"id": "asli", "label": "original request"},
    {"id": "copy", "label": "copy"},
    {"id": "h", "label": "handler"},
    {"id": "temp", "label": "temp folder"}
  ],
  "edges": [
    {"from": "asli", "to": "copy", "label": "`WithContext(ctx)`"},
    {"from": "h", "to": "copy", "label": "read form"},
    {"from": "copy", "to": "temp", "label": "> 32 MiB"},
    {"from": "asli", "to": "asli", "id": "clean", "label": "clean up form"},
    {"from": "temp", "to": "temp", "id": "left", "label": "still there"},
    {"from": "h", "to": "temp", "label": "`RemoveAll()`"}
  ],
  "steps": [
    {"nodes": ["asli", "copy"], "edges": ["asli>copy"], "token": {"edge": "asli>copy", "label": "ctx"}, "text": "The `Timeout` middleware replaces `c.Request` with a copy: `c.Request.WithContext(ctx)`."},
    {"nodes": ["h", "copy"], "edges": ["h>copy"], "text": "The handler reads the form through that copy."},
    {"nodes": ["copy", "temp"], "edges": ["copy>temp"], "token": {"edge": "copy>temp", "label": "file"}, "text": "An upload bigger than 32 MiB is written by Go to the temp folder, and recorded on the copy."},
    {"nodes": ["asli"], "edges": ["clean"], "text": "When the request ends, Go only cleans up the form of the original request."},
    {"nodes": ["temp"], "edges": ["left"], "text": "The temporary file is missed, and is still there after the response."},
    {"nodes": ["h", "temp"], "edges": ["h>temp"], "token": {"edge": "h>temp", "label": "delete"}, "text": "The fix in step 25: the handler itself calls `RemoveAll()` once it is done with the form."}
  ]
}
```

## Step 24: the list of fixes

| Shortcoming | Fix in step 25 |
| --- | --- |
| the file content isn't checked | read the first 512 bytes with `http.DetectContentType` |
| a big body is read first | `http.MaxBytesReader`: stop reading as soon as the limit is passed |
| temporary files are left behind | `RemoveAll()` once the form has been used |
| a batch gets half saved | check **all** files first, then save; delete them again if it fails halfway |
| names can be guessed | random names from `crypto/rand` |
| no login | the `Auth` middleware from step 20 |
| limits written in the code | move them to `config.yaml` |

**Now our API can** reject files that are clearly wrong (no file, too many, too big, wrong extension), and files no longer overwrite each other.

## Step 25: a complete upload

In this step you will close the seven upload gaps from step 24, so uploads are ready for real use.

**Problem:** the seven shortcomings in step 24's table. The code will get much longer, so the upload rules move into a **service**, just like the products in step 7. The handler only deals with HTTP.

| Part | Its job |
| --- | --- |
| `config.yaml` + `UploadConfig` | the folder, the size limit per file, the number of files |
| `service/upload.go` (new) | count, size, real type, random name, save everything or nothing |
| `handler/upload.go` | body limit, read the form, turn form errors into an `AppError`, send the URLs |
| `main.go` | upload routes go through the `Auth` middleware |

## Step 25: config

```diff
   secret: "ganti-dengan-rahasia-panjang" # in production set it with the APP_AUTH_SECRET env var
   token_ttl: 15m # the token is valid for 15 minutes
+upload:
+  dir: uploads # target folder for image files
+  max_file_size: 2097152 # limit for one file in bytes (2 MiB)
+  max_files: 5 # most files per request
```

```diff
 	Rate     RateConfig     `mapstructure:"rate"`
 	Auth     AuthConfig     `mapstructure:"auth"`
+	Upload   UploadConfig   `mapstructure:"upload"`
 }
 
@@ ... @@
 }
 
+type UploadConfig struct {
+	Dir         string `mapstructure:"dir"`
+	MaxFileSize int64  `mapstructure:"max_file_size"` // bytes per file
+	MaxFiles    int    `mapstructure:"max_files"`
+}
+
 // Load reads the config file, then APP_... env vars override the same keys.
 func Load(path string) (*Config, error) {
```

- Three new upload settings: the target folder, the maximum size per file, and the maximum number of files.
- Viper reads `max_file_size` as a number of bytes. The values can be changed through env vars, for example `APP_UPLOAD_MAX_FILES=3`.

## Step 25: UploadService (1/6)

A new file, `internal/service/upload.go`:

```go
// allowed types, taken from the file CONTENT, with the extension for the new name
var allowedTypes = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

// UploadService: the image upload rules (count, size, type) and how files are saved.
type UploadService struct {
	cfg config.UploadConfig
}

func NewUploadService(cfg config.UploadConfig) *UploadService {
	return &UploadService{cfg: cfg}
}

// MaxBody: the limit for the whole request body, for http.MaxBytesReader in the handler.
// Every file may be full size, plus 1 MiB for the multipart boundaries.
func (s *UploadService) MaxBody() int64 {
	return int64(s.cfg.MaxFiles)*s.cfg.MaxFileSize + 1<<20
}
```

- `allowedTypes` maps the type **detected from the file content** to the extension for the new name. A type such as `image/png` is called a **MIME type**: the standard name for a kind of file content. The extension from the client's name is no longer used.
- `MaxBody` = 5 × 2 MiB + 1 MiB = **11 MiB**, the biggest body that still makes sense. The extra 1 MiB is for the boundaries and headers of each multipart part.

## Step 25: UploadService (2/6)

`Save` starts by **checking** every file:

```go
// Save checks ALL files first, then saves. It returns the new file names.
// If one file fails to save, the files already saved are deleted again.
func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error) {
	if len(files) == 0 {
		return nil, apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", nil)
	}
	if len(files) > s.cfg.MaxFiles {
		msg := fmt.Sprintf("at most %d files per request", s.cfg.MaxFiles)
		return nil, apperror.New(http.StatusBadRequest, "too_many_files", msg, nil)
	}

	// 1. check everything; nothing has been written to disk yet
	exts := make([]string, len(files))
	for i, f := range files {
		ext, err := s.check(f)
		if err != nil {
			return nil, err
		}
		exts[i] = ext
	}
```

- The number of files is checked first: 0 files or more than `MaxFiles` is rejected with 400.
- Pass 1 (the first `for` loop) only **checks** each file's size and type through `check`. If one file is wrong, the function stops before anything is written to disk.

The errors use `AppError`, just like `AuthService` in step 19, because the service already knows the answer for the client (400, 413, 415).

## Step 25: UploadService (3/6)

Only when everything passes are the files saved:

```go
	// 2. only then save, one by one
	if err := os.MkdirAll(s.cfg.Dir, 0o755); err != nil {
		return nil, err
	}
	names := make([]string, 0, len(files))
	for i, f := range files {
		name, err := s.save(f, exts[i])
		if err != nil {
			s.remove(names) // don't leave a half-saved batch behind
			return nil, err
		}
		names = append(names, name)
	}
	return names, nil
}
```

- Pass 2 saves the files one by one. If saving fails halfway (a full disk, for example), `s.remove(names)` deletes the files already saved.
- The result: every file is saved, or none at all.

Other errors (failing to open or write a file) are returned as they are, then `ErrorHandler` answers 500 and logs the details.

## Step 25: UploadService (4/6)

```go
// check: the file size, then its real type from the first 512 bytes
func (s *UploadService) check(f *multipart.FileHeader) (string, error) {
	if f.Size > s.cfg.MaxFileSize {
		msg := fmt.Sprintf("%s: each file must be at most %d bytes", f.Filename, s.cfg.MaxFileSize)
		return "", apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", msg, nil)
	}
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	head := make([]byte, 512)
	n, _ := io.ReadFull(src, head) // small file: n < 512, that's fine
	ext, ok := allowedTypes[http.DetectContentType(head[:n])]
	if !ok {
		msg := f.Filename + ": only PNG and JPEG images are allowed"
		return "", apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", msg, nil)
	}
	return ext, nil
}
```

- `http.DetectContentType` reads the **marks at the start of the file content** (called *magic bytes*). Like the stamp on a book cover: a PNG always starts with `\x89PNG`, a JPEG with `\xFF\xD8\xFF`. Text named `virus.png` is detected as `text/plain; charset=utf-8`.
- `io.ReadFull` reads up to 512 bytes. Smaller files are fine: `n` holds the number of bytes read.

## Step 25: UploadService (5/6)

```go
// save writes one file with a random name. O_EXCL: fails if the name already exists,
// so an old file is never overwritten.
func (s *UploadService) save(f *multipart.FileHeader, ext string) (string, error) {
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	name := randomName(ext)
	path := filepath.Join(s.cfg.Dir, name)
	dst, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
	if err != nil {
		return "", err
	}
	_, err = io.Copy(dst, src)
	if cerr := dst.Close(); err == nil {
		err = cerr
	}
	if err != nil {
		os.Remove(path) // throw away the partly written file
		return "", err
	}
	return name, nil
}
```

- `os.O_EXCL` makes `OpenFile` fail if the name already exists. So even if a random name happens to repeat, an old file is **never overwritten**.
- The service doesn't use `c.SaveUploadedFile`, because the service doesn't know about Gin. It does the same thing: open the file, create the target file, then `io.Copy` (copy the content from one file to another).

## Step 25: UploadService (6/6)

```go
// remove deletes files that were already saved (used when a batch fails)
func (s *UploadService) remove(names []string) {
	for _, name := range names {
		os.Remove(filepath.Join(s.cfg.Dir, name))
	}
}

// randomName: 16 random hex characters from crypto/rand, e.g. 3f9a1c0be2d47a65.png
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}
```

- `remove` is used in pass 2 when a batch fails halfway.
- `randomName` uses `crypto/rand`: 8 random bytes = 16 **hex** characters (digits 0-9 and letters a-f) that can't be guessed.

## Step 25: handler (1/2)

`UploadHandler` now takes the service, not a folder name:

```go
// Register: uploads only for logged-in users
func (h *UploadHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	r.POST("/images", auth, h.single)
	r.POST("/images/many", auth, h.many)
}

// single: one file from the "image" field
func (h *UploadHandler) single(c *gin.Context) {
	h.limitBody(c)
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // delete temporary files, if any
	names, err := h.svc.Save([]*multipart.FileHeader{file})
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"url": "/uploads/" + names[0]})
}
```

- The upload routes go through `auth`, just like `POST /products` in step 20.
- `limitBody` is called **before** the form is read.
- `RemoveAll()` deletes the temporary files that were left behind in step 24. With an 11 MiB limit (smaller than `MaxMultipartMemory`, 32 MiB) everything usually stays in memory, but this is a safety net in case the limits in the config are raised.
- The response holds a **URL**, not just a file name.

## Step 25: handler (2/2)

```go
// many: up to max_files files from the "images" field
func (h *UploadHandler) many(c *gin.Context) {
	h.limitBody(c)
	form, err := c.MultipartForm()
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer form.RemoveAll()
	names, err := h.svc.Save(form.File["images"])
	if err != nil {
		c.Error(err)
		return
	}
	urls := make([]string, len(names))
	for i, name := range names {
		urls[i] = "/uploads/" + name
	}
	c.JSON(http.StatusCreated, gin.H{"urls": urls})
}
```

`many` follows the same pattern for several files from the `images` field: limit the body, read the form, `defer form.RemoveAll()`, hand over to the service, then answer with a list of URLs.

## Step 25: what `MaxBytesReader` is

`limitBody` is called at the start of `single` and `many`. Before looking inside it, meet three terms:

| New term | What it means |
| --- | --- |
| **body** | the content of a request after the headers. For an upload, the body holds the bytes of the files being sent |
| **reader** | a data source that is read bit by bit. `c.Request.Body` is a reader: Go doesn't receive the body all at once, it reads it piece by piece as it arrives over the network |
| `http.MaxBytesReader` | a reader that **wraps** the original body and counts every byte that passes. As soon as the limit is passed, it stops reading |

Like a water meter with an automatic tap: the water (bytes) still flows through the same pipe, but as soon as the amount passes the limit, the tap closes.

## Step 25: the body limit, the idea

What happens when `raksasa.png` (50 MB) is sent to `POST /images`:

| No | What happens |
| --- | --- |
| 1 | `limitBody` wraps the body in a `MaxBytesReader` with a limit of `MaxBody()` = 11 MiB. No byte has been read yet |
| 2 | `c.FormFile("image")` starts reading the body **through that wrapper**. Every piece is counted |
| 3 | as long as the total is still under 11 MiB, pieces are passed on as usual |
| 4 | as soon as it passes 11 MiB, the wrapper stops reading and returns a `*http.MaxBytesError` |
| 5 | `FormFile` fails with that error, then `formError` turns it into an `AppError` 413 `too_large` |
| 6 | Go sends the 413 response, then closes the connection. The client stops sending the rest of the file |

The real result is on the "run and try it (2/2)" slide: 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent. In step 24, all 52,429,001 bytes were sent first, over 5 seconds.

```anim
{
  "title": "MaxBytesReader stops raksasa.png at 11 MiB",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mbr", "label": "`MaxBytesReader`", "sub": "limit 11 MiB"},
    {"id": "ff", "label": "`FormFile`"},
    {"id": "fe", "label": "`formError`"}
  ],
  "edges": [
    {"from": "client", "to": "mbr", "label": "body"},
    {"from": "mbr", "to": "ff"},
    {"from": "ff", "to": "fe", "label": "error"},
    {"from": "fe", "to": "client", "label": "413", "dashed": true}
  ],
  "steps": [
    {"nodes": ["mbr"], "text": "`limitBody` wraps the body in a `MaxBytesReader` with an 11 MiB limit; no byte has been read yet."},
    {"nodes": ["mbr", "ff"], "edges": ["mbr>ff"], "text": "`c.FormFile(\"image\")` starts reading the body through that wrapper; every piece is counted."},
    {"nodes": ["client", "mbr", "ff"], "edges": ["client>mbr", "mbr>ff"], "token": {"edge": "mbr>ff", "label": "bytes"}, "text": "As long as the total is under 11 MiB, pieces are passed on as usual."},
    {"nodes": ["mbr", "ff"], "edges": ["mbr>ff"], "token": {"edge": "mbr>ff", "label": "err"}, "text": "As soon as it passes 11 MiB, the wrapper stops reading and returns a `*http.MaxBytesError`."},
    {"nodes": ["ff", "fe"], "edges": ["ff>fe"], "token": {"edge": "ff>fe", "label": "err"}, "text": "`FormFile` fails, then `formError` turns it into an `AppError` 413 `too_large`."},
    {"nodes": ["fe", "client"], "edges": ["fe>client"], "token": {"edge": "fe>client", "label": "413"}, "text": "Go sends the 413 response, then closes the connection; the client stops sending the rest of the file."}
  ]
}
```

## Step 25: why checking each file's size is not enough

The service already checks the size of each file (at most 2 MiB). Why do we still need `MaxBytesReader`?

| | Per-file check (`check` in the service) | `MaxBytesReader` (in the handler) |
| --- | --- | --- |
| When it works | **after** the whole body has arrived and the form has been read | **while** the body is being read |
| What it counts | the size of one file | the total bytes of the whole body |
| Its limit | 2 MiB per file, exact | 11 MiB for everything, rough |
| `raksasa.png` 50 MB | if it is the only check (step 24): 50 MB is received first, then rejected | stops at about 11 MiB |
| `besar.jpg` 3 MB | rejected with 413 `file_too_large`, with the file name in the message | passes, because 3 MB is still under 11 MiB |

So the two complete each other. `MaxBytesReader` is the front door that turns away huge uploads from the start. The per-file check gives an exact limit and a clear message.

## Step 25: `limitBody`

```go
// limitBody: a body over the limit stops being read, instead of being taken in first
func (h *UploadHandler) limitBody(c *gin.Context) {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())
}
```

| Part | What it means |
| --- | --- |
| `c.Request.Body` | the original body: a reader from the network |
| `http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())` | wrap the original body in a counter, with a limit of `MaxBody()` = 11 MiB (number 1) |
| `c.Writer` | passed in so the wrapper can ask Go to close the connection after the response is sent (number 6) |
| `c.Request.Body = ...` | replace the body with its wrapper. Everything that reads the body after this (`FormFile`, `MultipartForm`) goes through the counter |

That is why `limitBody` must be called **before** the form is read. If it came after, the body would already be read in full, and the limit would be useless.

## Step 25: `formError`

```go
// formError: turns an error from reading the form into an AppError with the right status
func formError(err error) error {
	var tooBig *http.MaxBytesError
	switch {
	case errors.As(err, &tooBig): // the body went over the MaxBytesReader limit
		return apperror.New(http.StatusRequestEntityTooLarge, "too_large", "request body is too large", err)
	case errors.Is(err, http.ErrMissingFile): // there is no image field
		return apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", err)
	default: // not multipart/form-data, or broken
		return apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err)
	}
}
```

An error from `FormFile` or `MultipartForm` is turned into an `AppError`. Read from the top, the first match wins:

| The question | Answer to the client |
| --- | --- |
| `errors.As(err, &tooBig)`: is this an error from `MaxBytesReader`? (number 5) | 413 `too_large` |
| `errors.Is(err, http.ErrMissingFile)`: is the `image` field missing? | 400 `no_file` |
| neither: the body isn't multipart, or is broken | 400 `bad_request` |

```anim
{
  "title": "formError: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "error from `FormFile`", "sub": "or `MultipartForm`"},
    {"id": "big", "label": "from `MaxBytesReader`?", "sub": "`errors.As(err, &tooBig)`", "kind": "decision"},
    {"id": "s413", "label": "413", "sub": "`too_large`", "kind": "end"},
    {"id": "miss", "label": "the `image` field missing?", "sub": "`http.ErrMissingFile`", "kind": "decision"},
    {"id": "s400n", "label": "400", "sub": "`no_file`", "kind": "end"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`: not multipart, or broken", "kind": "end"}
  ],
  "edges": [
    {"from": "err", "to": "big"},
    {"from": "big", "to": "s413", "label": "yes", "beside": true},
    {"from": "big", "to": "miss", "label": "no"},
    {"from": "miss", "to": "s400n", "label": "yes", "beside": true},
    {"from": "miss", "to": "s400b", "label": "no"}
  ],
  "steps": [
    {"nodes": ["err", "big"], "edges": ["err>big"], "token": {"edge": "err>big", "label": "err"}, "text": "An error from `FormFile` or `MultipartForm` is turned into an `AppError`; read from the top, the first match wins."},
    {"nodes": ["s413"], "edges": ["big>s413"], "token": {"edge": "big>s413", "label": "413"}, "text": "`errors.As(err, &tooBig)`: an error from `MaxBytesReader` (number 5) → 413 `too_large`."},
    {"nodes": ["miss", "s400n"], "edges": ["big>miss", "miss>s400n"], "token": {"edge": "big>miss", "label": "err"}, "text": "`errors.Is(err, http.ErrMissingFile)`: the `image` field is missing → 400 `no_file`."},
    {"nodes": ["s400b"], "edges": ["miss>s400b"], "token": {"edge": "miss>s400b", "label": "400"}, "text": "Neither: the body isn't multipart, or is broken → 400 `bad_request`."}
  ]
}
```

- `var tooBig *http.MaxBytesError` is an empty spot for `errors.As`, just like `var appErr` in step 16.
- The `ErrorHandler` middleware doesn't need to change at all: what reaches it is already an `AppError`.

## Step 25: main.go

```diff
 	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
 	authH := handler.NewAuthHandler(authSvc)
-	uploadH := handler.NewUploadHandler("uploads") // target folder for uploads
+	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))
 
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
@@ ... @@
 		middleware.Timeout(cfg.Server.RequestTimeout),              // 7. time limit per request
 	)
-	r.NoRoute(handler.NoRoute)              // 404 as JSON
-	r.NoMethod(handler.NoMethod)            // 405 as JSON
-	h.Register(r, middleware.Auth(authSvc)) // auth for the write routes
+	r.NoRoute(handler.NoRoute)   // 404 as JSON
+	r.NoMethod(handler.NoMethod) // 405 as JSON
+	requireLogin := middleware.Auth(authSvc)
+	h.Register(r, requireLogin) // auth for the write routes
 	authH.Register(r)
-	uploadH.Register(r)
+	uploadH.Register(r, requireLogin) // uploads require login too
 	r.Run(cfg.Server.Addr)
 }
```

The `Auth` middleware is created once, named `requireLogin`, then used for both the product routes and the upload routes. The `NoRoute` and `NoMethod` lines only change their spacing, tidied by `gofmt` (Go's built-in code formatter).

## Step 25: run and try it (1/2)

Log in first to get a token (as in step 20), then keep it in the terminal variable `TOKEN`. `jq -r .token` takes the content of the `token` field from the login JSON:

```bash
TOKEN=$(curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}' | jq -r .token)
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

| Attempt | Status | Response |
| --- | --- | --- |
| `kopi.png` **without** a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `kopi.png` | 201 | `{"url":"/uploads/b193323899594be1.png"}` |
| `virus.png` (text) | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| `besar.jpg`, 3 MB | 413 | `{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}}` |
| a form without a file | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |
| a JSON body | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"urls":["/uploads/dc4446c0b6557802.png","/uploads/e93232cee7be88ef.png"]}` |
| many: 6 files | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |

Look at the first row (no token, refused with 401) and the `virus.png` row (refused with 415, even though its name ends in `.png`). A successful upload now answers with a URL holding a random name.

## Step 25: run and try it (2/2)

Step 24's shortcomings, tried again:

| Attempt | Step 24 | Step 25 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` (3 MB) | 413, but `kopi.png` was already saved | 413, `uploads` doesn't grow: **nothing** is saved |
| many: `kopi.png` + `virus.png` | `virus.png` gets through | 415, `uploads` doesn't grow |
| `raksasa.png`, 50 MB, `--limit-rate 10M` | 413 after 5.0 seconds, 52,429,001 bytes sent, a 50 MB temporary file left behind | 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent, the temp folder is empty |
| the disk fails while saving the second file | (not tried yet) | 500, `uploads` doesn't grow: the `kopi.png` that was already saved is deleted again |

Look at the "Step 25" column: no files are saved halfway any more, and the 50 MB file is rejected after 1.1 seconds, not after all of it was sent.

The last row was simulated with `ulimit -f 1000` before starting the server. `ulimit -f` limits the size of the files a program may write (here about 1 MB). Then we sent `kopi.png` + `galeri.png` (a real 1.4 MB PNG). The cause is logged, not sent to the client:

```text
level=ERROR msg="request failed" error="write uploads/0ea3ebe156d801bb.png: file too large" request_id=af32d624b8d16747
```

## Step 25: but one thing is still missing

The API gives back a URL. Let's open that URL:

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -i localhost:8080/uploads/57f8b258ef93142a.png
```

| Request | Status | Response |
| --- | --- | --- |
| upload `kopi.png` | 201 | `{"url":"/uploads/57f8b258ef93142a.png"}` |
| `GET /uploads/57f8b258ef93142a.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |

Look at the second row: 404. The file is in the `uploads` folder, but there is no route that serves it yet. The product image can't be shown in the app.

**Now our API can** accept uploads with complete checks: logged-in users only, the size limited from the start, the real content checked, all files succeed or none do, and random names.

## Step 26: serving the images

In this step you will make uploaded images openable through a URL.

**Problem:** the URL from step 25 is answered with 404.

Gin can serve a folder's content with one line, `r.Static`. "Static" means the files are served as they are, with no handler processing them:

```diff
 	authH.Register(r)
 	uploadH.Register(r, requireLogin) // uploads require login too
+	// GET /uploads/<name>: files from the upload folder, readable by anyone
+	r.Static("/uploads", cfg.Upload.Dir)
 	r.Run(cfg.Server.Addr)
 }
```

- `r.Static("/uploads", dir)` registers `GET /uploads/*filepath`. `*filepath` means "whatever the rest of the address is". A request for `/uploads/abc.png` reads the file `abc.png` from the upload folder.
- It doesn't clash with the upload routes, because uploads use another prefix (`POST /images`). If `Static` and another route share a prefix, Gin panics at startup. The explanation is in [Golang Gin: Uploads, Files & Static](#gin--file-static).
- Anyone may see product images, so `Static` doesn't use `Auth`.

## Step 26: run and try it

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -s -D - -o unduh.png localhost:8080/uploads/4c10e40cdcbc2ab5.png
cmp unduh.png kopi.png && echo SAMA
```

The upload answers `{"url":"/uploads/4c10e40cdcbc2ab5.png"}`. `-D -` prints the response headers, `-o unduh.png` saves the body to a file:

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 74
Content-Type: image/png
Last-Modified: Thu, 24 Dec 2026 03:49:18 GMT
X-Ratelimit-Remaining: 59
X-Request-Id: 90b2c2db72f0919c
Date: Thu, 24 Dec 2026 03:49:22 GMT

SAMA
```

- Look at `200 OK` and `Content-Type: image/png`: the server sends an image.
- `cmp` compares two files. It finds no difference, so `SAMA` ("same") is printed: the downloaded file is exactly the same as the uploaded one.

| Request | Status | Result |
| --- | --- | --- |
| `GET /uploads/tidakada.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `GET /uploads/` | 404 | an empty HTML page, the file names in the folder are not shown |
| `curl --path-as-is localhost:8080/uploads/../config.yaml` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}`: files outside the upload folder can't be read |

`Content-Type: image/png` is picked from the file extension. Because the extension comes from the content detection (step 25), a text file will never be served as an image or as HTML.

## Step 26: in production

Keeping files on the server's disk is fine for learning and for small apps. In production, usually:

| Problem with a local disk | The common solution |
| --- | --- |
| more than one server: a file only exists on one of them | **object storage** (a service made for storing files): Amazon S3, Google Cloud Storage, Cloudflare R2, MinIO |
| the server or container is replaced on **deploy** (installing a new version): the files go with it | object storage, separate from the API server |
| images put load on the API and its bandwidth | a **CDN** (a network of servers in many cities that keep copies of files) in front of the storage |
| big files through the API take time and connections | **presigned URLs** (one-time upload addresses with temporary permission): the client uploads straight to the storage |

The checks from step 25 stay the same. Only the `save` function changes, and the URL that is returned points to the storage or the CDN. That part isn't built in these slides.

## Step 26: but something is still missing

The API's features are complete. Now look at `main.go`:

```bash
wc -l cmd/api/main.go
```

```text
84 cmd/api/main.go
```

`main.go` is already 84 lines. All the wiring is in the one `main` function: config, database, Redis, repositories, services, handlers, middleware, and routes.

- Every new feature adds lines here.
- No part can be reused, for example in tests.

In step 27 we split it into small constructor functions.

**Now our API can** accept, check, and serve product images.

## Step 27: wiring by hand

In this step you will split the long `main.go` into small constructor functions.

**Problem:** `main.go` is now 84 lines and holds all the wiring: config, database, Redis, limiter, logger, two repositories, three services, three handlers, seven middleware, and the routes. It is all in one function, so it is hard to read and can't be reused anywhere else.

We tidy it with the same pattern as the service in step 7: **every component** (a part of the app, for example the database or a handler) **gets its own constructor**, and everything it needs comes in through parameters. A constructor like this is called a **provider**. For example `NewProductService`, which we have used since step 7.

| New file | What it holds |
| --- | --- |
| `internal/platform/platform.go` | providers for the database, Redis, limiter, and logger |
| `internal/server/router.go` | the provider for the Gin router: middleware and routes |
| `internal/di/di.go` | one function that calls every provider in the right order |

## Step 27: platform (1/2)

It is the same as the start of step 26's `main.go`, only split per component. First, `NewDB`:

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
```

- `NewDB` returns three values: the database, a `func()`, and an error.
- That second function is called a **cleanup**: a function that closes the connection when the app stops, like turning off the stove after cooking.

## Step 27: platform (2/2)

```go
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

- `NewRedis` also returns a cleanup, just like `NewDB`.
- `NewLimiter` and `NewLogger` don't open a connection, so they need no cleanup.

## Step 27: router (1/2)

It is the same as the end of step 26's `main.go`. The difference is that everything it needs now comes in through the parameters of `NewRouter`:

```go
// NewRouter sets up Gin: mode, middleware, then every route
func NewRouter(
	cfg *config.Config,
	logger *slog.Logger,
	limiter *redis_rate.Limiter,
	authSvc *service.AuthService,
	products *handler.ProductHandler,
	auth *handler.AuthHandler,
	uploads *handler.UploadHandler,
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
```

Each parameter is one component that another provider has already made: the config, the logger, the limiter, the auth service, and three handlers.

## Step 27: router (2/2)

```go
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
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	requireLogin := middleware.Auth(authSvc)
	products.Register(r, requireLogin) // auth for the write routes
	auth.Register(r)
	uploads.Register(r, requireLogin) // uploads require login too
	// GET /uploads/<name>: files from the upload folder, readable by anyone
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
```

Middleware, the product routes, auth, uploads, and `r.Static`, the same as before. The name `auth` is already taken by the `*handler.AuthHandler` parameter, so the login middleware is called `requireLogin` here.

## Step 27: wiring in one function (1/2)

The file `internal/di/di.go` (`di` is short for dependency injection). The order goes from the bottom up, starting with the connections:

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
```

If Redis fails to open, the database that is already open is closed again (`closeDB()`) before returning.

## Step 27: wiring in one function (2/2)

```go
	// 2. repository -> service -> handler, the same as step 8
	productRepo := repository.NewGorm(db)
	userRepo := repository.NewGormUser(db)
	productSvc := service.NewProductService(productRepo, rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	productH := handler.NewProductHandler(productSvc)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))

	// 3. the Gin router with every middleware and route
	r := server.NewRouter(cfg, logger, limiter, authSvc, productH, authH, uploadH)

	cleanup := func() {
		closeRedis()
		closeDB()
	}
	return r, cleanup, nil
}
```

- Then the repositories, services, handlers, and finally the router.
- `cleanup` closes Redis, then the database: the reverse of the order they were opened in.

```anim
{
  "title": "The wiring order in di.go",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "database", "sub": "`NewDB`"},
    {"id": "redis", "label": "Redis", "sub": "`NewRedis`"},
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "router", "label": "router", "sub": "`NewRouter`"}
  ],
  "edges": [
    {"from": "db", "to": "redis"},
    {"from": "redis", "to": "repo"},
    {"from": "repo", "to": "svc"},
    {"from": "svc", "to": "h"},
    {"from": "h", "to": "router"},
    {"from": "redis", "to": "db", "label": "cleanup", "dashed": true}
  ],
  "steps": [
    {"nodes": ["db"], "text": "The wiring starts with the connections: the database is opened first."},
    {"nodes": ["redis"], "edges": ["db>redis"], "text": "Then Redis; if Redis fails to open, the database is closed again (`closeDB()`)."},
    {"nodes": ["repo"], "edges": ["redis>repo"], "text": "Then the repositories."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "text": "Then the services."},
    {"nodes": ["h"], "edges": ["svc>h"], "text": "Then the handlers."},
    {"nodes": ["router"], "edges": ["h>router"], "text": "Finally the router, which `di.InitializeRouter(cfg)` returns to `main`."},
    {"nodes": ["redis", "db"], "edges": ["redis>db"], "token": {"edge": "redis>db", "label": "close"}, "text": "`cleanup` closes Redis, then the database: the reverse of the order they were opened in."}
  ]
}
```

## Step 27: the new main.go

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

- `di.InitializeRouter(cfg)` wires every component and returns the router.
- `defer cleanup()` closes Redis and the database when `main` ends.

From 84 lines down to 22. The API behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Uploads still work too: `POST /images` with a token is answered 201 `{"url":"/uploads/a1922ec3a1736588.png"}`, and that URL is answered 200 `image/png`.

Look at `MISS` then `HIT`, and the rate-limit allowance going down (59, 58): the cache and the rate limit still work. If Redis can't be reached at startup (we tried `APP_REDIS_ADDR=127.0.0.1:16391`, a port nobody uses), the server stops with a clear message:

```text
2026/12/24 10:44:35 init: redis: dial tcp 127.0.0.1:16391: i/o timeout
```

## Step 27: but something is still missing

We write and maintain `di.go` (47 lines) by hand. To add one component, we must:

- call its provider in the right order,
- pass its parameters one by one,
- close the connections already opened if something fails.

Forgetting to close a connection doesn't break the **compile** (Go turning the code into a program), so the mistake isn't caught right away.

In step 28, **Wire** writes this function for us.

**Now our API can** be wired by one function with a clear order, and `main.go` is only 22 lines.

## Step 28: Google Wire

In this step you will let a tool called Wire write the wiring code for us.

**Problem:** we have to write and maintain `di.go` ourselves. Every new component means working out the order, passing the right parameters, and not forgetting to close connections when something fails. The bigger the app, the easier it is to get wrong.

**Wire** (made by Google) writes a function like `di.go` for us. We only give it the list of providers. Wire looks at what each provider needs (its parameters) and what it produces, then works out the order itself. Like a recipe: Wire knows the eggs must be beaten before they are fried. The result is plain Go code, with no **reflection** (the trick of inspecting types while the program runs).

`go install` installs the `wire` command on your computer. `go get` adds the Wire library to the project.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

## Step 28: wire.go

`di.go` is deleted. It is replaced by `internal/di/wire.go`, which only holds the list of ingredients (the `import` part isn't shown):

```go
//go:build wireinject

package di
```

```go
// InitializeRouter is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Database", "Redis", "Cache", "Auth", "Upload"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		platform.NewLogger,
		repository.NewGorm,
		repository.NewGormUser,
		service.NewProductService,
		service.NewAuthService,
		service.NewUploadService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
```

- The `//go:build wireinject` line keeps this file **out of** normal builds. Only the `wire` command reads it.
- `wire.Build(...)` holds the list of every provider, in no particular order.
- `wire.FieldsOf` splits `Config` into its parts (`cfg.Database`, `cfg.Redis`, ...), just like we wrote by hand in `di.go`.
- `return nil, nil, nil` is only a placeholder. The body of this function never runs.

## Step 28: what wire generates (1/2)

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

The `wire` command writes a new file, `wire_gen.go`. It holds the wiring function, generated automatically (you don't need to edit it). The first part opens the connections:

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
```

If the database fails to open, `cleanup()` closes Redis, which is already open, just like `closeDB()` in `di.go`.

## Step 28: what wire generates (2/2)

The second part makes the repositories, services, handlers, and router, then returns the cleanup function:

```go
	userRepository := repository.NewGormUser(db)
	authConfig := cfg.Auth
	authService := service.NewAuthService(userRepository, authConfig)
	productRepository := repository.NewGorm(db)
	cacheConfig := cfg.Cache
	productService := service.NewProductService(productRepository, client, cacheConfig)
	productHandler := handler.NewProductHandler(productService)
	authHandler := handler.NewAuthHandler(authService)
	uploadConfig := cfg.Upload
	uploadService := service.NewUploadService(uploadConfig)
	uploadHandler := handler.NewUploadHandler(uploadService)
	engine := server.NewRouter(cfg, logger, limiter, authService, productHandler, authHandler, uploadHandler)
	return engine, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

Wire works out by itself which provider makes each parameter. For example `NewProductHandler` needs `productService`, so `NewProductService` is called first.

## Step 28: the same as the hand-written one

Compare `wire_gen.go` with `di.go` from step 27.

**The same:** the providers that are called, and the function's shape `InitializeRouter(cfg) (*gin.Engine, func(), error)`. That is why **`main.go` doesn't change by a single line**.

**Different** (the end result is still the same):

| What | The difference |
| --- | --- |
| Opening order | `di.go` opens the database first, then Redis. Wire opens Redis first, then the database. |
| When stopping | `di.go` closes Redis, then the database. Wire calls `cleanup2()` (database), then `cleanup()` (Redis). |
| Variable names | `di.go` uses `productSvc`, `authH`, ... Wire takes them from the type names: `productService`, `authHandler`, ... |

Compare both folders with `diff -rq`. Only the Wire files and `go.mod`/`go.sum` differ:

```text
Files step27/go.mod and step28/go.mod differ
Files step27/go.sum and step28/go.sum differ
Only in step27/internal/di: di.go
Only in step28/internal/di: wire.go
Only in step28/internal/di: wire_gen.go
```

## Step 28: when an ingredient is missing

Wire fails before the program ever runs, so the mistake is caught right away. For example, if `platform.NewRedis` is left out:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:48:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (.../internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

How to read this message: `no provider found for *redis.Client` means no provider makes a Redis client. The `needed by` lines show who needs it: `NewLimiter`, then `NewRouter`.

## Step 28: the API still behaves the same

With `wire_gen.go`, the API still behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |
| `POST /images` with a token, `image=@kopi.png` | 201 | `{"url":"/uploads/90c052e14db09b4e.png"}` | |

Whenever you add a provider, register it in `wire.go` and run `wire ./internal/di` again. The full explanation is in [Golang Wire](#wire--pengantar).

## Step 28: but something is still missing (1/2)

`main.go` still uses `r.Run()`. What happens if the server is stopped while a request is running?

We sent a POST uploaded slowly (`lambat.json`: a product with lots of spaces, 3 KB, sent at 1000 bytes per second). Then 1 second later we sent **SIGTERM**, the operating system's "please stop" signal to a program. This signal is sent on a deploy or by running `kill`:

```bash
curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  --data-binary @lambat.json
# in another terminal, 1 second later
kill -TERM <PID server>
```

```text
curl: (52) Empty reply from server
 [000]
```

Look at `Empty reply from server` and the status `[000]`: the server dies at once. The POST is cut off halfway with no answer. The client doesn't know whether the product was saved or not.

## Step 28: but something is still missing (2/2)

A malicious client can open a connection and then send its headers **very slowly**, never finishing:

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
time timeout 20 cat <&3
```

- Line 1 opens a **TCP** connection (the basic channel HTTP runs on) to the server, with a built-in bash feature.
- Line 2 sends headers without the closing empty line, so the server waits for the rest.
- Line 3 waits at most 20 seconds for the server to answer or close the connection.

```text
real	0m20.003s
```

`real 0m20.003s` means we waited the full 20 seconds. **Exit code** (the number a program returns when it ends) `124` means `timeout` stopped `cat`. The server is still waiting and never closes the connection. Hundreds of connections like this can use up the server (a **slowloris** attack).

In step 29 we use an `http.Server` with time limits, plus **graceful shutdown** (stopping the server politely: finish what is being served first).

**Now our API can** grow new components without writing wiring code by hand.

## Step 29: a server that is safe in production

In this step you will give the server time limits, and make it stop politely.

**Problem:** `r.Run()` in `main.go` uses an `http.Server` with no time limits. A client that deliberately sends its headers very slowly can hold a connection forever. Also, when the server stops (a new deploy, Ctrl+C), the requests that are running are cut off at once.

First, an `http.Server` (Go's built-in HTTP server, which `r.Run()` has quietly been creating all along) with time limits in `internal/server/http.go`:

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

- `ReadHeaderTimeout: 5 * time.Second`: if the headers aren't complete within 5 seconds, the connection is closed. This is what stops slowloris.
- The other three limits cap the time for reading the request, writing the response, and idle connections.

## Step 29: Wire builds the http.Server

The `NewHTTPServer` provider is added to `wire.go`, and `InitializeRouter` is replaced by `InitializeServer`, which returns an `*http.Server`:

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
-		wire.FieldsOf(new(*config.Config), "Database", "Redis", "Cache", "Auth", "Upload"),
+		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Auth", "Upload"),
 		platform.NewDB,
 		platform.NewRedis,
@@ ... @@
 		handler.NewUploadHandler,
 		server.NewRouter,
+		server.NewHTTPServer,
 	)
 	return nil, nil, nil
```

- `"Server"` is added to `wire.FieldsOf`, because `NewHTTPServer` needs `cfg.Server` (the server address).
- After running `wire ./internal/di` again, `main.go` gets an `*http.Server` that is ready to use.

## Step 29: graceful shutdown, the idea

**Graceful shutdown** means stopping the server politely. Like a restaurant about to close: the door is locked to new guests, but guests who are already eating may finish.

The order of things, and the lines in `main.go` that do each one:

| No | What happens | The code |
| --- | --- | --- |
| 1 | the server starts serving requests in a separate goroutine | `go func() { ... srv.ListenAndServe() ... }()` |
| 2 | `main` waits for Ctrl+C or SIGTERM | `<-ctx.Done()` |
| 3 | the signal arrives: the server stops accepting new requests | `srv.Shutdown(shutdownCtx)` |
| 4 | the server waits for the running requests, 10 seconds at most | `context.WithTimeout(..., 10*time.Second)` |
| 5 | Redis and the database are closed, the program exits | `defer cleanup()` |

```anim
{
  "title": "Graceful shutdown: no new guests, current guests finish",
  "layout": "sequence",
  "nodes": [
    {"id": "sig", "label": "signal", "sub": "Ctrl+C / SIGTERM"},
    {"id": "main", "label": "`main`"},
    {"id": "srv", "label": "server", "sub": "goroutine"},
    {"id": "res", "label": "Redis + DB"}
  ],
  "edges": [
    {"from": "main", "to": "srv", "label": "`go func()`"},
    {"from": "main", "to": "main", "id": "wait", "label": "`<-ctx.Done()`"},
    {"from": "sig", "to": "main", "label": "SIGTERM"},
    {"from": "main", "to": "srv", "id": "stop", "label": "`Shutdown`"},
    {"from": "srv", "to": "srv", "id": "drain", "label": "max 10 s"},
    {"from": "main", "to": "res", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["main", "srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "srv"}, "text": "The server starts serving requests in a separate goroutine."},
    {"nodes": ["main"], "edges": ["wait"], "text": "`main` waits for Ctrl+C or SIGTERM."},
    {"nodes": ["sig", "main"], "edges": ["sig>main"], "token": {"edge": "sig>main", "label": "signal"}, "text": "The signal arrives: the `ctx` bell rings."},
    {"nodes": ["main", "srv"], "edges": ["stop"], "token": {"edge": "stop", "label": "Shutdown"}, "text": "`srv.Shutdown` makes the server stop accepting new requests."},
    {"nodes": ["srv"], "edges": ["drain"], "text": "The server waits for the running requests, 10 seconds at most."},
    {"nodes": ["main", "res"], "edges": ["main>res"], "token": {"edge": "main>res", "label": "close"}, "text": "Redis and the database are closed (`defer cleanup()`), the program exits."}
  ]
}
```

The next three slides show `main.go` piece by piece.

## Step 29: graceful shutdown (1/3)

The first part of `main`:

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
```

- `di.InitializeServer(cfg)` is made by Wire and returns an `*http.Server`. `defer cleanup()` only runs at the end of `main` (number 5).
- `signal.NotifyContext(...)` makes a `ctx` that is **cancelled** as soon as the program gets Ctrl+C (`os.Interrupt`) or SIGTERM. Think of `ctx` as a bell: silent while the server runs, ringing when it's told to stop.
- `defer stop()` stops listening for signals when `main` ends.

## Step 29: graceful shutdown (2/3)

The server is started, then `main` waits (numbers 1 and 2):

```go
	go func() {
		log.Printf("listening on %s", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // wait for the stop signal
	log.Println("shutting down...")
```

- `go func() { ... }()` runs its body in a new goroutine, next to `main`. Without `go`, `main` would be stuck in `ListenAndServe` (it keeps serving requests and never finishes by itself), and would never reach the next line.
- When `Shutdown` closes the server, `ListenAndServe` ends with `http.ErrServerClosed`. That is normal, so it doesn't count as a failure. Any other error stops the program through `log.Fatalf`.
- `<-ctx.Done()`: `main` stops at this line and waits until `ctx` is cancelled, that is, when the signal arrives.

## Step 29: graceful shutdown (3/3)

The signal has arrived. Now the server is closed politely (numbers 3 and 4):

```go
	// stop taking new requests, wait for running ones (10 seconds at most)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		log.Printf("shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

- `context.WithTimeout(..., 10*time.Second)` is the waiting limit: 10 seconds.
- `srv.Shutdown(shutdownCtx)` stops accepting new requests, then waits for the running requests to finish. If some are still running after 10 seconds, `Shutdown` stops waiting and its error is logged.
- After `main` ends, the `defer cleanup()` from part (1/3) closes Redis and the database (number 5).

## Step 29: run and try it

We first logged in to get a token, then sent one POST that uploads slowly on purpose (a 3 KB body with `curl --limit-rate 1000`), then sent SIGTERM 1 second later:

| Time | Event |
| --- | --- |
| 10:45:07 | the POST starts uploading |
| 10:45:08 | SIGTERM sent, log: `shutting down...` |
| 10:45:08 | a new request is not served (curl gives up after 2 seconds with no answer) |
| 10:45:11 | the running POST still finishes: **201** `{"id":7,"name":"Roti Bakar","price":15000}` |
| 10:45:11 | log: `server stopped`, the program exits |

Look at 10:45:11: the POST that was running still finishes with **201**, three seconds after SIGTERM. Without graceful shutdown, that POST would be cut off halfway (see step 28). The full explanation is in [Golang Gin: Server](#gin--server).

## Step 29: slow headers, tried again

The slow-header experiment from step 28, repeated with the step 29 code:

```text
real	0m5.003s
```

Exit code `0`: `cat` finishes on its own because the server **closes the connection** after 5 seconds (`ReadHeaderTimeout`). In step 28, the same connection was still open after 20 seconds.

## Step 29: debug and release mode

The output when the step 29 server starts:

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (8 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (8 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (9 handlers)
...
2026/12/24 11:11:44 listening on :8080
```

This is **debug mode**, Gin's default. On every start, Gin prints a warning and a list of every route with the function names inside the code. Useful while learning, but in production it only clutters the log and reveals the inside of the code. Gin itself recommends **release mode** (the mode for real servers), see the line `Switch to "release" mode in production`.

## Step 29: switching to release mode

Our code has been ready since step 10: we call `gin.SetMode(cfg.Server.Mode)` (now in `server/router.go`), and `config.yaml` has `server.mode: debug`. So an env var is enough, with no code change:

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

```text
2026/12/24 11:11:47 listening on :8080
time=2026-12-24T11:11:49.728+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=2.49019ms request_id=bd6b0aeefa9e9d48
```

The warning and the route list are gone. Only our own log is left, one line per request. On a production server, set `APP_SERVER_MODE=release` (or change `mode` in `config.yaml`).

## Step 29: behind Nginx or a load balancer

Since step 18, the router calls `r.SetTrustedProxies(nil)`: the `X-Forwarded-For` header isn't trusted, so `c.ClientIP()` is the address connected directly to the server. That is right when clients connect directly.

In production, an API often sits behind **Nginx** (a program often placed in front of an API as its front door) or a **load balancer** (which spreads requests over several servers). Both are **proxies**: middlemen. Only that proxy connects to our server, and the proxy sends the real client IP in the `X-Forwarded-For` header.

We checked it with `httptest` (Go's built-in test tool, covered in step 30), with the proxy at `10.0.0.5` and `SetTrustedProxies(nil)`:

| Request through the proxy | `c.ClientIP()` |
| --- | --- |
| user A, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| user B, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |

Every user looks like `10.0.0.5` (the proxy's IP). As a result the limit of 60 requests a minute is shared by **everyone at once**.

## Step 29: trust only our proxy's IP

The fix: tell Gin that `10.0.0.5` is our proxy, with `r.SetTrustedProxies([]string{"10.0.0.5"})`. The result:

| Request | `c.ClientIP()` |
| --- | --- |
| user A through the proxy, `X-Forwarded-For: 1.2.3.4` | `1.2.3.4` |
| user B through the proxy, `X-Forwarded-For: 5.6.7.8` | `5.6.7.8` |
| directly from `203.0.113.9`, with a fake `X-Forwarded-For: 1.2.3.4` | `203.0.113.9` |

- The first two rows: each user has their own IP again, so each user gets their own rate limit.
- The last row: that request doesn't come from our proxy, so its header is ignored. A fake header from outside can't fool the server.

## Step 29: but something is still missing

For 29 steps, we checked every change by hand:

1. starting PostgreSQL and Redis,
2. running the server,
3. sending curl requests one by one,
4. reading the output by eye.

If someone later changes `ErrorHandler` and the 404 answer breaks, nothing tells us until a client complains.

In step 30 we write **automated tests**: checks like those curl requests run with one command, `go test`, with no database.

**Now our API can** be stopped and redeployed without cutting off running requests.

## Step 30: testing with httptest

In this step you will write automated tests: code that checks the API's behaviour for us.

**What it is for:** making sure the API is still correct after every code change, with a single `go test` command. These tests need no PostgreSQL, no Redis, and no running server.

**Problem:** for 29 steps, we checked every change by starting the server and sending curl requests one by one. That is slow, it is easy to miss something, and it needs a running database.

The tools, all built into Go:

| Tool | What it does |
| --- | --- |
| the `testing` package | `xxx_test.go` files hold `TestXxx(t *testing.T)` functions, run with `go test` |
| `httptest.NewRequest` | builds a fake request, with no network |
| `httptest.NewRecorder` | a fake response notebook: the handler writes the status, headers, and body here, not to the network |
| `r.ServeHTTP(w, req)` | runs the request through the Gin router, just like the real server |

Picture testing a recipe in a practice kitchen: the ingredients and the customer are pretend, but the recipe and the cook are real. The requests and responses in a test are "pretend" too (they don't go over the network), but the router, the middleware, and the handlers are real.

## Step 30: the idea

One test is the same as one curl, only without the network. For example, checking `GET /products/1`:

| No | What happens | The code | With curl |
| --- | --- | --- | --- |
| 1 | build the same router as the app | `r := newTestRouter(t)` | `go run ./cmd/api` |
| 2 | build a fake request | `httptest.NewRequest(http.MethodGet, "/products/1", nil)` | `curl localhost:8080/products/1` |
| 3 | get an empty notebook ready for the response | `w := httptest.NewRecorder()` | the terminal screen |
| 4 | run the request through the router. The middleware and handler work as usual, but the answer is written to `w`, not to the network | `r.ServeHTTP(w, req)` | the server answers over the network |
| 5 | read the notebook: status, headers, and body | `w.Code`, `w.Header()`, `w.Body.String()` | reading the output by eye |
| 6 | compare with what is expected. If it differs, report a failure | `t.Errorf(...)` | "huh, why a 404?" |

The `nil` in number 2 means a request with no body.

```anim
{
  "title": "One test: a fake request through the real router",
  "layout": "sequence",
  "nodes": [
    {"id": "test", "label": "test"},
    {"id": "router", "label": "router", "sub": "middleware + handler"},
    {"id": "w", "label": "`w`", "sub": "recorder"}
  ],
  "edges": [
    {"from": "test", "to": "test", "id": "mk", "label": "`newTestRouter`"},
    {"from": "test", "to": "test", "id": "req", "label": "`NewRequest`"},
    {"from": "test", "to": "test", "id": "rec", "label": "`NewRecorder`"},
    {"from": "test", "to": "router", "label": "`ServeHTTP(w, req)`"},
    {"from": "router", "to": "w", "label": "status, body"},
    {"from": "test", "to": "w", "label": "read"},
    {"from": "test", "to": "test", "id": "cmp", "label": "`t.Errorf`"}
  ],
  "steps": [
    {"nodes": ["test", "router"], "edges": ["mk"], "text": "Build the same router as the app."},
    {"nodes": ["test"], "edges": ["req"], "text": "Build a fake request, without the network."},
    {"nodes": ["test", "w"], "edges": ["rec"], "text": "Get an empty notebook `w` ready for the response."},
    {"nodes": ["router", "w"], "edges": ["test>router", "router>w"], "token": {"edge": "test>router", "label": "req"}, "text": "The request runs through the router; the middleware and handler work, but the answer is written to `w`, not to the network."},
    {"nodes": ["test", "w"], "edges": ["test>w"], "token": {"edge": "test>w", "label": "w.Code", "back": true}, "text": "Read the notebook: status, headers, and body."},
    {"nodes": ["test"], "edges": ["cmp"], "text": "Compare with what is expected; if it differs, `t.Errorf` reports a failure."}
  ]
}
```

## Step 30: a router for tests (1/2)

A new file, `internal/server/router_test.go`. `newTestRouter` starts with a small config just for tests:

```go
// newTestRouter: exactly the same router as the app, but without PostgreSQL and Redis.
func newTestRouter(t *testing.T) *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // required by cors.New
		Rate:   config.RateConfig{PerMinute: 60},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute},
		// a temporary upload folder, deleted automatically after the test; small limits keep test bodies small
		Upload: config.UploadConfig{Dir: t.TempDir(), MaxFileSize: 1 << 10, MaxFiles: 2},
	}
```

- `Upload.Dir` is set to `t.TempDir()`: a temporary folder that is deleted automatically when the test ends. That is why `newTestRouter` now takes `t`.
- `CORS.Origins` must be filled in. Without it, our first test run failed with `panic: conflict settings: all origins disabled` from `cors.New`.

## Step 30: a router for tests (2/2)

Then the router is built, without PostgreSQL and Redis:

```go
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
		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc),
		handler.NewUploadHandler(service.NewUploadService(cfg.Upload)))
}
```

- The router is built by the same `server.NewRouter` as the app (the provider from step 27), so every middleware is tested too.
- The database is replaced by `repository.NewMemory()` from step 6. This is what the `ProductRepository` interface is for.
- Redis is replaced by a client that always fails to connect. The cache (step 11) and the rate limit (step 18) were built to keep working when Redis is down, so the tests don't need a real Redis.

## Step 30: the first test

The simplest test in this file: one request, then check its headers.

```go
func TestGetSetsCacheHeader(t *testing.T) {
	r := newTestRouter(t)
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))

	// Redis is down: the data still comes from the repository, so it is always a MISS
	if got := w.Header().Get("X-Cache"); got != "MISS" {
		t.Errorf("X-Cache = %q, want MISS", got)
	}
	if w.Header().Get("X-Request-ID") == "" {
		t.Error("X-Request-ID is empty")
	}
}
```

| Line | What it means |
| --- | --- |
| `func TestGetSetsCacheHeader(t *testing.T)` | its name starts with `Test`, so `go test` runs it. `t` is used to report failures |
| `w := httptest.NewRecorder()` | an empty notebook (number 3) |
| `r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))` | build a `GET /products/1` request, then run it through the router (numbers 2 and 4) |
| `w.Header().Get("X-Cache")` | read the `X-Cache` header from the notebook (number 5) |
| `t.Errorf(...)`, `t.Error(...)` | report a failure, then carry on to the next line (number 6) |

Redis is down on purpose in the tests, so `X-Cache` is always `MISS`, just like when we stopped Redis in step 11.

## Step 30: the first test, run it

`-run` picks tests by name:

```bash
go test -v -run TestGetSetsCacheHeader ./internal/server/
```

```text
=== RUN   TestGetSetsCacheHeader
--- PASS: TestGetSetsCacheHeader (0.00s)
PASS
ok  	toko/internal/server	0.006s
```

`--- PASS` means every check in that test passed. No PostgreSQL, no Redis, and no port was opened.

**The shortcoming:** this test checks only one request. For products we want to check 12 requests (the product list, one product, 404, 400, 401, ...). If each one were written as a function like this, there would be 12 nearly identical functions. Only the method, path, body, token, and expected answer differ. Those differing parts are what we turn into a **table**.

## Step 30: a token for the write routes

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

- The test makes its own JWT with the same secret as the test config (`secret` is the constant `"test-secret"` at the top of the file).
- The `Auth` middleware can't tell it apart from a token you get by logging in.
- `t.Fatal` stops the test if the token can't be created.

## Step 30: a table test (1/4)

A **table test** is a way of writing tests as a table. Every row of the table is one case: the request to send, then the expected status and body. First, the table's columns:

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
```

`tests` is a slice of structs with no name. Its fields are the table's columns: the case name, method, path, body, token, status, and expected body.

## Step 30: a table test (2/4)

Then the rows. Every `{...}` is one case:

```go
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

- Take the third row: send `GET /products/99` with no body and no token, and expect status 404 with a `not_found` body.
- Adding a new case is just adding one row.

## Step 30: a table test (3/4)

Then every row of the table is sent, with the same numbers 1 to 4 as the first test:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t) // a new router per case: the data always starts with Kopi and Teh

			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", "application/json")
			if tt.token != "" {
				req.Header.Set("Authorization", "Bearer "+tt.token)
			}
			w := httptest.NewRecorder() // captures the response, without opening a port
			r.ServeHTTP(w, req)
```

| Line | What it means |
| --- | --- |
| `for _, tt := range tests` | repeat for every row of the table. `tt` is the row being checked |
| `t.Run(tt.name, func(t *testing.T) {` | run that row as a subtest (a small test inside a test) with its own name |
| `r := newTestRouter(t)` | a new router for every case: the data always starts with Kopi and Teh, so the `delete ok` case doesn't affect the others |
| `httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))` | a request from the table's columns. `strings.NewReader` turns the body text into a reader (step 25) |
| `req.Header.Set(...)` | the JSON header, and the `Authorization` header if the `token` column is filled in |
| `w := httptest.NewRecorder()`, `r.ServeHTTP(w, req)` | the same as the first test |

## Step 30: a table test (4/4)

Finally, the notebook's contents are compared with the table's columns (numbers 5 and 6):

```go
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

| Line | What it means |
| --- | --- |
| `w.Code != tt.status` | the status we got is compared with the `status` column |
| `got := w.Body.String(); got != tt.want` | the body we got (`got`), as text, must be **exactly** the same as the `want` column |
| `t.Errorf(...)` | record a failure and keep going, so a wrong status and a wrong body both show up |

Take the `product not found` row: `w.Code` holds 404 and `w.Body` holds `{"error":{"code":"not_found","message":"product not found"}}`. Both match the table's columns, so this case passes.

## Step 30: a test for ErrorHandler (1/2)

The second file, `internal/middleware/errors_test.go`, tests the `ErrorHandler` middleware on its own. Its table:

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
```

- Every row of the table holds one error passed to `c.Error`, then the expected status and body.
- The second row wraps `ErrNotFound` with `fmt.Errorf("... %w", ...)`. `errors.Is` still recognises it, so the answer is 404.

## Step 30: a test for ErrorHandler (2/2)

Its small route only calls `c.Error`, exactly like our handlers:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := gin.New()
			r.Use(middleware.ErrorHandler(slog.New(slog.NewTextHandler(io.Discard, nil))))
			r.GET("/", func(c *gin.Context) {
				c.Error(tt.err) // exactly like our handlers
			})
```

- The end of it (checking `w.Code` and `w.Body`) is the same as in the router test.

This test guards the error mapping from steps 15, 16, and 21: sentinels, `AppError`, and timeouts.

## Step 30: testing uploads (1/4)

Uploads are tested without a server too. The `multipart/form-data` body is built with the `mime/multipart` package, the same thing curl's `-F` does:

```go
// the PNG mark at the start of a file; http.DetectContentType only looks at the first bytes
const pngHead = "\x89PNG\r\n\x1a\n"

// multipartBody: a multipart/form-data body with one file in the "image" field.
// If file is empty, the form only holds a text field (no file).
func multipartBody(t *testing.T, file, content string) (*bytes.Buffer, string) {
	var buf bytes.Buffer
	w := multipart.NewWriter(&buf)
	if file == "" {
		w.WriteField("title", "kopi")
	} else {
		part, err := w.CreateFormFile("image", file)
		if err != nil {
			t.Fatal(err)
		}
		part.Write([]byte(content))
	}
	w.Close()
	return &buf, w.FormDataContentType() // "multipart/form-data; boundary=..."
}
```

`multipartBody` is a helper that builds a multipart body in memory, with one file in the `image` field.

## Step 30: testing uploads (2/4)

The table of upload cases:

```go
func TestUpload(t *testing.T) {
	tests := []struct {
		name    string
		file    string // the file name sent; empty = no file
		content string
		login   bool
		status  int
		code    string // the expected error.code; empty on success
	}{
		{"valid png", "kopi.png", pngHead + "pixels", true, 201, ""},
		{"text named .png", "virus.png", "echo hacked", true, 415, "unsupported_type"},
		{"file too large", "besar.png", pngHead + strings.Repeat("x", 2<<10), true, 413, "file_too_large"},
		{"no file", "", "", true, 400, "no_file"},
		{"without token", "kopi.png", pngHead + "pixels", false, 401, "unauthorized"},
	}
```

- The limits in the test config are small on purpose (1 KiB per file, see `newTestRouter`), so a "too large" file only needs 2 KiB.

These five cases are the same ones we checked with curl in step 25.

## Step 30: testing uploads (3/4)

Every case sends a request, then checks the status and `error.code`:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t)
			body, contentType := multipartBody(t, tt.file, tt.content)
			req := httptest.NewRequest(http.MethodPost, "/images", body)
			req.Header.Set("Content-Type", contentType)
			if tt.login {
				req.Header.Set("Authorization", "Bearer "+token(t))
			}
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			var got struct {
				URL   string `json:"url"`
				Error struct {
					Code string `json:"code"`
				} `json:"error"`
			}
			json.Unmarshal(w.Body.Bytes(), &got)
			if w.Code != tt.status || got.Error.Code != tt.code {
				t.Fatalf("got %d %q, want %d %q (body %s)", w.Code, got.Error.Code, tt.status, tt.code, w.Body)
			}
```

- The response is read with `json.Unmarshal` into a small struct, because the URL holds a random name that is different every time.
- `t.Fatalf` stops that case at once. If the status is already wrong, checking the download is pointless.

## Step 30: testing uploads (4/4)

```go
			if tt.status != http.StatusCreated {
				return
			}
			// the saved file must be downloadable again from its URL, with the same content
			w = httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, got.URL, nil))
			if w.Code != http.StatusOK || w.Body.String() != tt.content {
				t.Errorf("GET %s = %d, body %q", got.URL, w.Code, w.Body)
			}
		})
	}
}
```

- A case that fails (not 201) stops at `return`.
- A successful case also **downloads** the file again from its URL (`r.Static` from step 26), then compares the content.

## Step 30: run and try it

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
--- PASS: TestProductRoutes (0.01s)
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
--- PASS: TestUpload (0.00s)
    --- PASS: TestUpload/valid_png (0.00s)
    --- PASS: TestUpload/text_named_.png (0.00s)
    --- PASS: TestUpload/file_too_large (0.00s)
    --- PASS: TestUpload/no_file (0.00s)
    --- PASS: TestUpload/without_token (0.00s)
PASS
ok  	toko/internal/server	0.017s
```

(The per-case `=== RUN` lines and the packages without tests were removed to make it fit.) How to read it:

- `-v` makes `go test` print every case. `./...` means "every package in the project".
- `--- PASS` means that case passed. The name after it is the name of the row in the table.
- `ok  toko/internal/server  0.017s`: every test in that package passed.

22 cases finish in milliseconds, with no database.

## Step 30: when something breaks

To see what a failure looks like, we temporarily changed the expected status for `product not found` from 404 to 400:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.00s)
    --- FAIL: TestProductRoutes/product_not_found (0.00s)
        router_test.go:123: status = 404, want 400
FAIL
FAIL	toko/internal/server	0.018s
FAIL
```

How to read it: `--- FAIL` names the failing case (`product_not_found`). `router_test.go:123` is the line of code. `status = 404, want 400` is the value it got compared with the one it expected.

A good habit: run `go test ./...` before every **commit** (saving your changes in git). The full explanation is in [Golang Gin: Testing](#gin--testing).

## Step 30: but something is still missing

All tests pass, so the API's behaviour is protected. Now look at the answers from the side of an **app user**. Try registering with a wrong email and password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

`fields` still holds **rule codes** from the `binding` tag, not sentences:

| Field | What the API sends | What the user should read |
| --- | --- | --- |
| `email` | `email` | email must be a valid email address |
| `password` | `min=8` | password must be at least 8 characters |

- `"email":"email"` is confusing. It means "the `email` field failed the `email` rule".
- Every frontend (web, Android, iOS) has to turn every code into a sentence on its own. When a rule changes, every frontend has to change too.

In steps 31 to 33 the API sends sentences that are ready to display. We start with the simplest way: our own sentences, with no extra library.

**Now our API can** be checked automatically with one command, with no database and no curl.

## Step 31: our own error messages

In this step you'll turn rule codes like `min=8` into sentences, with no extra library.

**What it's for:** the frontend only has to show what's in `fields` under the wrong input. No app needs its own list of code translations.

**Problem:** in step 30, `fields` holds codes like `"password":"min=8"`. The other messages in this API (`input is not valid`, `product not found`) are in English, so we write these sentences in English too.

Which rules need a sentence? We check every input struct in `internal/model`:

| Struct | Field | `binding` rules |
| --- | --- | --- |
| `ProductInput` | `Name` | `required,min=2,max=100` |
| `ProductInput` | `Price` | `required,gt=0` |
| `ListQuery` | `Limit` | `min=1,max=100` |
| `AuthInput` | `Email` | `required,email` |
| `AuthInput` | `Password` | `required,min=8,max=72` |

So there are only **five rules**: `required`, `email`, `gt`, `min`, and `max`.

## Step 31: the idea

| New term | Meaning |
| --- | --- |
| `validator.FieldError` | one rule that failed on one field. `validator.ValidationErrors` is a list of `FieldError` |
| `fe.Tag()` | the name of the failed rule, for example `"min"` |
| `fe.Param()` | the value after `=`, for example `"8"` from `min=8`. Always text |
| `fe.Kind()` | the field's kind of data: text (`reflect.String`), number (`reflect.Int`), and so on |
| `reflect` | Go's built-in package for looking at kinds of data while the program runs |

What happens to the body `{"email":"budi","password":"123"}`:

1. `ShouldBindJSON` fails on two rules. `ErrorHandler` receives `ValidationErrors` with two `FieldError`s, same as before.
2. `fieldErrors` loops over each `FieldError` and calls a new function, `message`.
3. `message` looks at `fe.Tag()`. For `"email"`, the result is `email must be a valid email address`.
4. For `"min"`, `message` also looks at `fe.Kind()`. The password is text, so `min=8` means 8 **characters**.
5. A rule that isn't in the list gets a general sentence, `... is not valid`.

## Step 31: fieldErrors calls message

In `internal/middleware/errors.go`, `fieldErrors` no longer builds codes like `min=8`. It calls `message`:

```go
// fieldErrors: {"name": "name is required", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		field := strings.ToLower(fe.Field()) // "Price" -> "price"
		fields[field] = message(field, fe)
	}
	return fields
}
```

| Line | Meaning |
| --- | --- |
| `field := strings.ToLower(fe.Field())` | the Go field name (`Price`) in lower case (`price`), same as step 16 |
| `fields[field] = message(field, fe)` | the value is now a sentence from `message`, no longer a rule code |

In the imports, `"reflect"` is added for `fe.Kind()` on the next slide.

## Step 31: the message function (1/2)

```go
// message: one sentence for one failed rule.
// Only the rules this project uses; other rules get a general sentence.
func message(field string, fe validator.FieldError) string {
	switch fe.Tag() {
	case "required":
		return field + " is required"
	case "email":
		return field + " must be a valid email address"
	case "gt":
		return field + " must be greater than " + fe.Param()
```

- `switch fe.Tag()` picks the `case` that matches the name of the failed rule. Unlike `switch {` in step 16, each `case` here is one value, not a yes/no question.
- `field + " is required"` joins two texts: `"name"` + `" is required"` becomes `"name is required"`.
- `fe.Param()` fills in the number: `gt=0` becomes `price must be greater than 0`.

## Step 31: the message function (2/2)

```go
	case "min":
		if fe.Kind() == reflect.String { // for text, min = number of characters
			return field + " must be at least " + fe.Param() + " characters"
		}
		return field + " must be at least " + fe.Param()
	case "max":
		if fe.Kind() == reflect.String {
			return field + " must be at most " + fe.Param() + " characters"
		}
		return field + " must be at most " + fe.Param()
	}
	return field + " is not valid" // a rule that doesn't have a sentence yet
}
```

`min` and `max` mean different things, depending on the kind of data:

| Field | Rule | `fe.Kind()` | Sentence |
| --- | --- | --- | --- |
| `name` | `min=2` | `reflect.String` (text) | `name must be at least 2 characters` |
| `password` | `min=8` | `reflect.String` (text) | `password must be at least 8 characters` |
| `limit` | `min=1` | `reflect.Int` (number) | `limit must be at least 1` |

The last line is the fallback: a rule without its own `case` still gets a sentence, `... is not valid`.

## Step 31: the old test fails

The tests from step 30 still expect rule codes. Run them:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.01s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.00s)
        router_test.go:126: body = {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}
FAIL
FAIL	toko/internal/server	0.020s
FAIL
```

We expected this failure, because we changed the API's answer on purpose. How to read it:

- `body = ...` is the body it got. It already holds sentences.
- `want ...` is the body in the test table. It still holds the old codes, `"name":"required","price":"gt=0"`.

This is what the step 30 tests are for: every change in the API's answers shows up right away. We just update the table.

## Step 31: updating the test

The old row is changed, and three new rows are added so that every rule has a case:

```diff
 		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
-			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}`},
+		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
+			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}`},
+		{"limit too small", "GET", "/products?limit=0", "", "", 400,
+			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}`},
+		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
+			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}`},
 		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

- `name too short`: `min` on text.
- `limit too small`: `min` on a number, through the query string.
- `register with invalid input`: `email`, and `min` on the password. This route needs no token, and validation fails before the repository is used, so the `nil` in `NewAuthService` is fine.

## Step 31: run and try it

```bash
go test -v ./internal/server/
```

```text
    --- PASS: TestProductRoutes/create_with_invalid_input (0.00s)
    --- PASS: TestProductRoutes/name_too_short (0.00s)
    --- PASS: TestProductRoutes/limit_too_small (0.00s)
    --- PASS: TestProductRoutes/register_with_invalid_input (0.00s)
ok  	toko/internal/server	0.023s
```

(Only the validation cases are shown. The other cases also `PASS`.) With the server running:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"S","price":18000}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}` |

Compare with step 30: `"password":"min=8"` is now `"password":"password must be at least 8 characters"`. The frontend just shows it.

## Step 31: but something is still missing

Apps for Indonesian users usually send the header `Accept-Language: id`, which means "I want Indonesian". Try it:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

The answer is still in English. What's missing:

| Shortcoming | Why |
| --- | --- |
| one language only | `message` only has English sentences. A second language means writing every sentence again, plus code to pick the language |
| every rule is written by hand | the validator has more than 100 built-in rules, and we wrote 5. If a field later uses `oneof` or `url`, its sentence is just `... is not valid` |
| details are easy to miss | `min` and `max` alone already need a text-or-number check. Other rules have their own details |

In step 32 we use the validator's **official translation package**. It holds sentences for every built-in rule, in many languages.

**Now our API can** send validation error messages that people can read right away.

## Step 32: the validator's official translator

In this step you'll use the validator's official translation package, so every built-in rule has a sentence in English and Indonesian.

**What it's for:** one API for users with different languages. The app sends the user's language in a header, and the server answers in that language, with no separate endpoint.

**Problem:** in step 31, `Accept-Language: id` is still answered in English, and only 5 rules have a sentence.

| New term | Meaning |
| --- | --- |
| **translator** | a translator for one language. It holds one sentence for each rule, for example `{0} is a required field`. `{0}` is later filled with the field name |
| **locale** | a language code, for example `en` (English) and `id` (Indonesian) |
| **fallback** | the backup language, used when the requested language isn't available. Here it's English |
| `Accept-Language` | a header with the language the client wants, for example `id`, or from a browser `id-ID,id;q=0.9,en;q=0.8` |
| `fe.Translate(trans)` | a method of `FieldError`: takes the sentence for the failed rule from the translator `trans` |

## Step 32: the packages we use

| Import | What it holds |
| --- | --- |
| `github.com/go-playground/locales/en` and `.../locales/id` | the English and Indonesian language rules (numbers, plurals) |
| `ut "github.com/go-playground/universal-translator"` | a collection of translators for several languages, given the short name `ut` |
| `en_translations ".../validator/v10/translations/en"` | the validator's error sentences in English |
| `id_translations ".../validator/v10/translations/id"` | the validator's error sentences in Indonesian |

The last folders of `locales/en` and `translations/en` are both called `en`. So they don't clash, the last two lines get other names (`en_translations`, `id_translations`).

These packages were already downloaded together with Gin. After writing the imports on the next slide, run:

```bash
go mod tidy
```

These two lines move from the `// indirect` list to the main list in `go.mod`:

```text
github.com/go-playground/locales v0.14.1
github.com/go-playground/universal-translator v0.18.1
```

## Step 32: the idea

| No | What happens | The code |
| --- | --- | --- |
| 1 | when the server starts, the English and Indonesian translators are created and their sentences are registered with Gin's validator. Only once | `validation.Setup()` |
| 2 | a request comes in with the header `Accept-Language: id`. `ShouldBindJSON` fails, the handler calls `c.Error` | (same as before) |
| 3 | `ErrorHandler` reads that header and picks the Indonesian translator | `validation.Translator(uni, c.GetHeader("Accept-Language"))` |
| 4 | every `FieldError` is translated with that translator | `fe.Translate(trans)` |
| 5 | no header, or a language that isn't supported (for example `ja`): use English | (fallback) |

The code goes in a new package, `internal/validation`, because it prepares the validator for the whole app, not for one middleware.

## Step 32: the validation package (1/3)

New file `internal/validation/validation.go`. The first part of the `Setup` function:

```go
// Setup registers English and Indonesian error sentences with Gin's validator.
// Called once, before the router receives its first request.
func Setup() (*ut.UniversalTranslator, error) {
	// the validator every ShouldBind... uses
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return nil, errors.New("gin validator is not *validator.Validate")
	}

	// 1. two languages; the first argument = the backup language (fallback)
	uni := ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")
```

| Line | Meaning |
| --- | --- |
| `binding.Validator.Engine().(*validator.Validate)` | get the validator that every `ShouldBind...` uses. The sentences must be registered with that same validator |
| `if !ok` | Gin's validator was replaced with another one. Rare, but it's better to fail clearly |
| `ut.New(en.New(), en.New(), id.New())` | the first argument = the fallback, the rest = the supported languages. That's why `en` is written twice |
| `uni.GetTranslator("en")` | get the translator for one language |

## Step 32: the validation package (2/3)

The rest of `Setup`:

```go
	// 2. sentences for every built-in rule, per language
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return nil, err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return nil, err
	}
	return uni, nil
}
```

- `RegisterDefaultTranslations(v, transEN)` registers the English sentences for every built-in rule with the validator `v`. The next line does the same for Indonesian.
- `uni` is returned, so `ErrorHandler` can pick a language for each request.

Why call it **once, before the first request**? The `Register...` functions change the validator's contents without a lock. Called while other requests are being validated, they cause a data race like in step 4.

## Step 32: the validation package (3/3)

The second function picks the language from the header:

```go
// Translator picks the language from the Accept-Language header, for example "id-ID,id;q=0.9,en;q=0.8".
// Every language in the header is tried in order; if none is supported, the result is English.
func Translator(uni *ut.UniversalTranslator, header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // drop ";q=0.9"
		if lang == "" {
			continue
		}
		base := strings.SplitN(lang, "-", 2)[0] // "id-ID" -> "id"
		langs = append(langs, lang, base)
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}
```

An example with the header `fr-FR,id;q=0.8` (French first, then Indonesian):

```anim
{
  "title": "From the header fr-FR,id;q=0.8 to the id translator",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "raw", "label": "`fr-FR,id;q=0.8`", "sub": "Accept-Language"},
    {"id": "split", "label": "split on commas", "sub": "fr-FR, id;q=0.8"},
    {"id": "q", "label": "drop ;q=...", "sub": "fr-FR, id"},
    {"id": "base", "label": "add the part before -", "sub": "fr-FR, fr, id, id"},
    {"id": "find", "label": "`FindTranslator`", "sub": "result: id"}
  ],
  "edges": [
    {"from": "raw", "to": "split"},
    {"from": "split", "to": "q"},
    {"from": "q", "to": "base"},
    {"from": "base", "to": "find"}
  ],
  "steps": [
    {"nodes": ["raw"], "text": "The header is `fr-FR,id;q=0.8`: French first, then Indonesian."},
    {"nodes": ["split"], "edges": ["raw>split"], "text": "Split on commas: `\"fr-FR\"`, `\"id;q=0.8\"`."},
    {"nodes": ["q"], "edges": ["split>q"], "text": "The `;q=...` part is dropped: `\"fr-FR\"`, `\"id\"`."},
    {"nodes": ["base"], "edges": ["q>base"], "text": "The part before `-` is added: `\"fr-FR\"`, `\"fr\"`, `\"id\"`, `\"id\"`."},
    {"nodes": ["find"], "edges": ["base>find"], "token": {"edge": "base>find", "label": "list"}, "text": "`FindTranslator(...)` picks `\"id\"`, the first one supported."},
    {"nodes": ["find"], "text": "`FindTranslator` never returns nil: if nothing matches, the result is the fallback (English)."}
  ]
}
```

`FindTranslator` never returns nil. If nothing matches, the result is the fallback (English).

## Step 32: ErrorHandler uses the translator (1/2)

```diff
 	"net/http"
-	"reflect"
 	"strings"
@@ ... @@
 	"github.com/gin-gonic/gin"
+	ut "github.com/go-playground/universal-translator"
 	"github.com/go-playground/validator/v10"
@@ ... @@
 	"toko/internal/model"
+	"toko/internal/validation"
 )
@@ ... @@
 // A handler just calls c.Error(err) and returns.
-func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
+func ErrorHandler(log *slog.Logger, uni *ut.UniversalTranslator) gin.HandlerFunc {
 	return func(c *gin.Context) {
@@ ... @@
 		case errors.As(last.Err, &ve):
+			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // the client's language
 			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
-				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
+				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
 			}})
```

- `ErrorHandler` now receives `uni`, the collection of translators from `Setup`.
- In the validation branch, the translator is picked from the `Accept-Language` header and given to `fieldErrors`.
- The `reflect` import is removed because the `message` function isn't used any more (next slide).

## Step 32: ErrorHandler uses the translator (2/2)

```diff
 
-// fieldErrors: {"name": "name is required", "price": "price must be greater than 0"}
-func fieldErrors(ve validator.ValidationErrors) gin.H {
+// fieldErrors: {"name": "Name is a required field", "price": "Price must be greater than 0"}
+func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
 	fields := gin.H{}
 	for _, fe := range ve {
-		field := strings.ToLower(fe.Field()) // "Price" -> "price"
-		fields[field] = message(field, fe)
+		fields[strings.ToLower(fe.Field())] = fe.Translate(trans) // a sentence in the language of trans
 	}
```

- `fe.Translate(trans)` takes the sentence for the failed rule, in the language of `trans`, and fills in the field name and the number.
- The `message` function from step 31 (23 lines) is removed. The sentences for those five rules, and for every other built-in rule, now come from the translation package.
- The key is still `strings.ToLower(fe.Field())`, same as before.

## Step 32: wired by Wire (1/2)

`ErrorHandler` is created in `server.NewRouter`, so `NewRouter` also receives `uni`:

```diff
 	cfg *config.Config,
 	logger *slog.Logger,
+	uni *ut.UniversalTranslator,
 	limiter *redis_rate.Limiter,
 	authSvc *service.AuthService,
@@ ... @@
 	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
 	r.Use(
-		middleware.RequestID(),            // 1. ID first, so every log has a request_id
-		middleware.Logger(logger),         // 2. one log line per request
-		middleware.ErrorHandler(logger),   // 3. c.Errors -> JSON response
-		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
+		middleware.RequestID(),               // 1. ID first, so every log has a request_id
+		middleware.Logger(logger),            // 2. one log line per request
+		middleware.ErrorHandler(logger, uni), // 3. c.Errors -> JSON response
+		gin.CustomRecovery(handler.Panic),    // 4. panic -> c.Error -> 500 through ErrorHandler
 		cors.New(cors.Config{ // 5. permission for frontends on other domains
 			AllowOrigins:  cfg.CORS.Origins, // from config.yaml
```

Lines 1, 2, and 4 in `r.Use` only changed their spacing, tidied by `gofmt`.

## Step 32: wired by Wire (2/2)

`validation.Setup` is registered as a provider in `wire.go`:

```diff
 		platform.NewLimiter,
 		platform.NewLogger,
+		validation.Setup,
 		repository.NewGorm,
 		repository.NewGormUser,
```

After `wire ./internal/di`, `wire_gen.go` calls `Setup` before the router is built. If `Setup` fails, the server doesn't start at all:

```go
	universalTranslator, err := validation.Setup()
	if err != nil {
		return nil, nil, err
	}
```

## Step 32: the tests follow

`go test ./...` tells us right away that the tests still use the old shape:

```text
# toko/internal/middleware_test [toko/internal/middleware.test]
internal/middleware/errors_test.go:44:34: not enough arguments in call to middleware.ErrorHandler
	have (*slog.Logger)
	want (*slog.Logger, *ut.UniversalTranslator)
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:62:3: not enough arguments in call to server.NewRouter
FAIL	toko/internal/middleware [build failed]
FAIL	toko/internal/server [build failed]
FAIL
```

(The long `have`/`want` lines for `NewRouter` were removed to fit.) `not enough arguments` means an argument is missing: `uni` isn't passed yet. In `newTestRouter`:

```diff
 	"toko/internal/service"
+	"toko/internal/validation"
 )
@@ ... @@
 	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
+	uni, err := validation.Setup() // error sentences en + id, same as the app
+	if err != nil {
+		t.Fatal(err)
+	}
 	authSvc := service.NewAuthService(nil, cfg.Auth) // the user repository is not used in this test
 	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache)
-	return server.NewRouter(cfg, logger, platform.NewLimiter(rdb), authSvc,
+	return server.NewRouter(cfg, logger, uni, platform.NewLimiter(rdb), authSvc,
 		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc),
```

`errors_test.go` gets the same addition: `validation.Setup()`, then `uni` is passed to `ErrorHandler`.

## Step 32: new sentences in the tests

The tests run now, but the validation cases fail because the sentences changed:

```text
--- FAIL: TestProductRoutes (0.01s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.00s)
        router_test.go:137: body = {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
    --- FAIL: TestProductRoutes/limit_too_small (0.00s)
        router_test.go:137: body = {"error":{"code":"validation_failed","fields":{"limit":"Limit must be 1 or greater"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}
```

(Two more cases that fail the same way, and the summary lines at the end, were removed to fit.) The translation package's sentences differ a little from ours, for example `Name is a required field`. The four table rows are updated:

```diff
 		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
-			`{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}`},
 		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
-			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"name":"Name must be at least 2 characters in length"},"message":"input is not valid"}}`},
 		{"limit too small", "GET", "/products?limit=0", "", "", 400,
-			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"limit":"Limit must be 1 or greater"},"message":"input is not valid"}}`},
 		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
-			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`},
 		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

## Step 32: a language test (1/2)

A new test in `router_test.go`: the same body is sent with different `Accept-Language` headers.

```go
// Validation messages follow the Accept-Language header; an unsupported language falls back to English.
func TestValidationLanguage(t *testing.T) {
	en := `{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}`
	tests := []struct {
		lang string // the Accept-Language header value
		want string
	}{
		{"en", en},
		{"id", id},
		{"id-ID,id;q=0.9,en;q=0.8", id}, // an example header from a browser
		{"ja", en},                      // not supported: the backup language
	}
```

- `en` and `id` are the expected bodies for each language, kept in variables so they aren't written over and over.
- The third row copies a browser header. The fourth row uses a language that isn't supported, so the result must be English.

## Step 32: a language test (2/2)

```go
	for _, tt := range tests {
		t.Run(tt.lang, func(t *testing.T) {
			r := newTestRouter(t)
			body := strings.NewReader(`{"email":"budi","password":"123"}`)
			req := httptest.NewRequest(http.MethodPost, "/auth/register", body)
			req.Header.Set("Content-Type", "application/json")
			req.Header.Set("Accept-Language", tt.lang)
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			if w.Code != http.StatusBadRequest {
				t.Errorf("status = %d, want 400", w.Code)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}
```

| Line | Meaning |
| --- | --- |
| `t.Run(tt.lang, ...)` | the sub-test's name is the header value, so a failing case shows its language right away |
| `req.Header.Set("Accept-Language", tt.lang)` | the only thing that differs between cases: the language header |
| the rest | the same as the table test in step 30 |

## Step 32: run and try it

```bash
go test -v ./internal/server/
```

```text
--- PASS: TestValidationLanguage (0.00s)
    --- PASS: TestValidationLanguage/en (0.00s)
    --- PASS: TestValidationLanguage/id (0.00s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.00s)
    --- PASS: TestValidationLanguage/ja (0.00s)
ok  	toko/internal/server	0.033s
```

(The other tests and the `PASS` line were removed to fit. Everything passed.) With the server running, the body `{"email":"budi","password":"123"}` to `POST /auth/register`, all 400:

| `Accept-Language` | `fields` |
| --- | --- |
| not sent | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |
| `id` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `id-ID,id;q=0.9,en;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `fr-FR,id;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `ja` | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |

`POST /products` `{"name":"","price":-5}` with `Accept-Language: id` answers `{"name":"Name wajib diisi","price":"Price harus lebih besar dari 0"}`. The `code` and `message` outside `fields` stay in English: only the per-field messages are translated, since those are the ones shown to the user.

## Step 32: compared with step 31

| | Step 31 (our own `message`) | Step 32 (translation package) |
| --- | --- | --- |
| Languages | English only | English and Indonesian, picked per request |
| Rules with a sentence | 5, written by hand | every built-in rule (more than 100) |
| `min` on text and numbers | checked by us with `fe.Kind()` | handled by the package: `... 8 characters in length` and `... must be 1 or greater` |
| Code we write | the `message` function, 23 lines | `Setup` and `Translator`, without a single sentence |

Is the step 31 approach useless now? No. The idea is still used, just somewhere else:

- **Our own rules** (`RegisterValidation`) aren't known to the translation package. Their sentences are registered with the translator ourselves, with `RegisterTranslation`. The same way replaces a built-in sentence that doesn't fit.
- **A small API with one language** and only a few rules is fine with a `switch` like step 31.

The full explanation, including `RegisterTranslation`, is in [Golang Gin Validation: Error Messages & Translation](#gin-validation--terjemahan).

## Step 32: but something is still missing

Look at the Indonesian answer again:

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

- `panjang minimal Password adalah 8 karakter` ("the minimum length of Password is 8 characters"): the Go name `Password` (capital P) shows up in the middle of the sentence, even though the client sent `password`.
- The cause: `{0}` in a translated sentence is filled with `fe.Field()`, and the validator only knows the Go field name.
- The key (`password`) is right only because we guess it with `strings.ToLower`. That guess only works for one-word names. A two-word field, for example `MinPrice` with the tag `json:"min_price"`, would get the key `minprice`, and the frontend couldn't match it to the `min_price` input.

In step 33, the validator is told the names the client uses: the names from the `json` and `form` tags.

**Now our API can** answer validation errors in English or Indonesian, following the `Accept-Language` header.

## Step 33: field names from the json tag

In this step you'll make the validator use the field names the client knows (`password`, `limit`), not the Go names (`Password`, `Limit`).

**What it's for:** the key in `fields` and the name inside the sentence always match the name in the JSON or query string, including two-word names like `min_price`. The frontend can put each message right under the correct input.

**Problem:** in step 32 the sentences use Go names (`panjang minimal Password ...`), and the keys come from a `strings.ToLower` guess.

| New term | Meaning |
| --- | --- |
| `RegisterTagNameFunc(fn)` | tells the validator how to find the "name" of a field. `fn` is called once for each struct field |
| `reflect.StructField` | the description of one struct field: its Go name, its type, and its tags |
| `f.Tag.Get("json")` | the content of that field's `json` tag, for example `"name"` or `"limit,default=10"` |

Once that function is set, `fe.Field()` holds the name from the tag, and `{0}` in every translated sentence uses it too.

## Step 33: the idea

| Go field | Tag | `fe.Field()` in step 32 | `fe.Field()` in step 33 |
| --- | --- | --- | --- |
| `Password` | `json:"password"` | `Password` | `password` |
| `Limit` | `form:"limit,default=10"` | `Limit` | `limit` |
| `MinPrice` (example, not in the project yet) | `json:"min_price"` | `MinPrice` | `min_price` |

1. `Setup` sets the `fieldName` function on the validator, before the first request.
2. The first time a struct is validated, the validator calls `fieldName` for each field and stores the result.
3. `fe.Field()` holds that name, so `fieldErrors` no longer needs `strings.ToLower`.

The order matters: the validator stores (caches) field names per struct. If `RegisterTagNameFunc` is called after a struct has been validated, that struct keeps using the Go names. That's why the function is set in `Setup`, which Wire calls before the router is built.

## Step 33: the fieldName function (1/2)

In `Setup`, one new line goes first, before the translated sentences:

```diff
 import (
 	"errors"
+	"reflect"
 	"strings"
 
@@ ... @@
 	}
 
+	// 0. field names come from the json/form tag, not the Go name
+	v.RegisterTagNameFunc(fieldName)
+
 	// 1. two languages; the first argument = the backup language (fallback)
 	uni := ut.New(en.New(), en.New(), id.New())
```

- It's numbered `0.` because it must run before the existing steps 1 and 2.
- The `reflect` import is needed for the `reflect.StructField` type on the next slide.

## Step 33: the fieldName function (2/2)

The `fieldName` function is added below `Setup`:

```diff
 	}
 	return uni, nil
+}
+
+// fieldName: the name the client knows. The json tag first (body), then form (query string).
+// Example: `json:"name"` -> "name", `form:"limit,default=10"` -> "limit".
+func fieldName(f reflect.StructField) string {
+	for _, key := range []string{"json", "form"} {
+		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0] // drop ",default=10"
+		if name == "-" {
+			return "" // json:"-": use the Go name
+		}
+		if name != "" {
+			return name
+		}
+	}
+	return "" // no tag: use the Go name
 }
 
```

## Step 33: reading fieldName

| Line | Meaning |
| --- | --- |
| `for _, key := range []string{"json", "form"}` | try the `json` tag first (JSON body), then `form` (query string) |
| `strings.SplitN(f.Tag.Get(key), ",", 2)[0]` | take the part before the comma: `"limit,default=10"` becomes `"limit"` |
| `if name == "-"` then `return ""` | `json:"-"` means the field is never sent. An empty string makes the validator use the Go name |
| `if name != ""` then `return name` | a tag was found: use its name |
| `return ""` on the last line | a field without a tag: use the Go name |

Examples from our project:

| Struct | Go field | Tag | `fieldName` result |
| --- | --- | --- | --- |
| `ProductInput` | `Price` | `json:"price"` | `price` |
| `ListQuery` | `Limit` | `form:"limit,default=10"` | `limit` |
| `User` | `PasswordHash` | `json:"-"` | `""`, so the Go name `PasswordHash` |

## Step 33: fieldErrors without guessing

```diff
 	"net/http"
-	"strings"
 
@@ ... @@
 
-// fieldErrors: {"name": "Name is a required field", "price": "Price must be greater than 0"}
+// fieldErrors: {"name": "name is a required field", "price": "price must be greater than 0"}
 func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
@@ ... @@
 	for _, fe := range ve {
-		fields[strings.ToLower(fe.Field())] = fe.Translate(trans) // a sentence in the language of trans
+		fields[fe.Field()] = fe.Translate(trans) // Field() is already the name from the json/form tag
 	}
```

- `fe.Field()` already holds `password`, so `strings.ToLower` is removed, and so is the `strings` import.
- The example in the comment changes too: `name is a required field`, in lower case.

## Step 33: the tests are updated

The step 32 tests fail again, this time only because of capital letters:

```text
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.00s)
        router_test.go:137: body = {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
    --- FAIL: TestValidationLanguage/id (0.00s)
        router_test.go:170: body = {"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}
```

(Six more cases that fail the same way, and the summary lines, were removed to fit.) In `router_test.go`, four table rows and the two bodies in `TestValidationLanguage` are changed to lower case. For example, those two bodies:

```diff
-	en := `{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`
-	id := `{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}`
+	en := `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}}`
+	id := `{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}`
```

## Step 33: a test for fieldName

Our project has no two-word field yet, so `fieldName` is tested directly with a sample struct. New file `internal/validation/validation_test.go`:

```go
// fieldName must pick the name from the tag, including two-word names like min_price.
func TestFieldName(t *testing.T) {
	type sample struct {
		Name     string `json:"name"`
		Limit    int    `form:"limit,default=10"`
		MinPrice int64  `json:"min_price"` // strings.ToLower would give "minprice"
		Secret   string `json:"-"`
		Note     string // no tag
	}
	want := []string{"name", "limit", "min_price", "", ""}
	typ := reflect.TypeOf(sample{})
	for i, w := range want {
		f := typ.Field(i)
		if got := fieldName(f); got != w {
			t.Errorf("%s: got %q, want %q", f.Name, got, w)
		}
	}
```

- `sample` exists only in this test. The `MinPrice` field stands for a two-word field that may be added later.
- `reflect.TypeOf(sample{}).Field(i)` takes the `i`-th field, exactly what the validator gives to `fieldName`.
- This file uses `package validation` (not `validation_test`), so it can call `fieldName`, whose first letter is lower case.

## Step 33: run and try it

```bash
go test -v ./...
```

```text
--- PASS: TestValidationLanguage (0.00s)
    --- PASS: TestValidationLanguage/en (0.00s)
    --- PASS: TestValidationLanguage/id (0.00s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.00s)
    --- PASS: TestValidationLanguage/ja (0.00s)
ok  	toko/internal/server	0.030s
--- PASS: TestFieldName (0.00s)
PASS
ok  	toko/internal/validation	0.004s
```

(The other tests and the other `PASS` lines were removed to fit. Everything passed.) With the server running, all 400:

| Request | `Accept-Language` | `fields` |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `en` | `{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"}` |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `id` | `{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"}` |
| `POST /products` `{"name":"","price":-5}` | `id` | `{"name":"name wajib diisi","price":"price harus lebih besar dari 0"}` |
| `GET /products?limit=0` | `id` | `{"limit":"limit harus 1 atau lebih besar"}` |

Now the key and the name inside the sentence always match: `password` and `panjang minimal password ...`.

## Step 33: the journey of one error message

The `password` field from the body `{"email":"budi","password":"123"}`, step by step:

| Step | `fields.password` | What changed |
| --- | --- | --- |
| 30 | `min=8` | a rule code |
| 31 | `password must be at least 8 characters` | our own sentence, English only |
| 32 | `panjang minimal Password adalah 8 karakter` (`id`) | the translation package, two languages, but the Go name |
| 33 | `panjang minimal password adalah 8 karakter` (`id`), `password must be at least 8 characters in length` (`en`) | the name from the `json` tag |

```anim
{
  "title": "fields.password from step 30 to step 33",
  "layout": "flow",
  "nodes": [
    {"id": "s30", "label": "step 30", "sub": "`min=8`"},
    {"id": "s31", "label": "step 31", "sub": "own sentence"},
    {"id": "s32", "label": "step 32", "sub": "two languages, Go name"},
    {"id": "s33", "label": "step 33", "sub": "name from json tag"}
  ],
  "edges": [
    {"from": "s30", "to": "s31"},
    {"from": "s31", "to": "s32"},
    {"from": "s32", "to": "s33"}
  ],
  "steps": [
    {"nodes": ["s30"], "text": "Step 30: it holds a rule code, `min=8`."},
    {"nodes": ["s31"], "edges": ["s30>s31"], "token": {"edge": "s30>s31", "label": "password"}, "text": "Step 31: our own sentence, English only: `password must be at least 8 characters`."},
    {"nodes": ["s32"], "edges": ["s31>s32"], "token": {"edge": "s31>s32", "label": "password"}, "text": "Step 32: the translation package, two languages, but the Go name: `panjang minimal Password adalah 8 karakter`."},
    {"nodes": ["s33"], "edges": ["s32>s33"], "token": {"edge": "s32>s33", "label": "password"}, "text": "Step 33: the name from the `json` tag: `password must be at least 8 characters in length` (`en`)."}
  ]
}
```

Not covered here: our own rules and aliases (`RegisterAlias`) need their own translated sentences through `RegisterTranslation`. How to do that is in [Golang Gin Validation: Error Messages & Translation](#gin-validation--terjemahan).

**Now our API can** answer validation errors with sentences in the client's language, using the same field names as the JSON.

## Wrap-up: the final structure

```text
toko/
├── config.yaml
├── uploads/                    uploaded images, created automatically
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
    ├── service/                business rules: products + Redis cache, auth (bcrypt, JWT), image uploads
    ├── handler/                routes and handlers, just c.Error(err) on failure
    ├── middleware/             request ID, logger, errors (+ test), rate limit, auth, timeout
    ├── validation/             Gin's validator: field names from tags, error sentences en + id (+ test)
    ├── platform/platform.go    opens the database, Redis, limiter, logger
    ├── server/                 the Gin router, http.Server, and the router test
    └── di/                     wire.go + wire_gen.go
```

## Wrap-up: why the `internal/` folder

All our packages sit under `internal/`. Go has a special rule for this folder name: the packages inside it **may only be imported from the same module**.

We tried it from another module called `luar`, which imports `toko/internal/model`:

```bash
go build .
```

```text
package luar
	main.go:6:2: use of internal package toko/internal/model not allowed
```

The **compiler** (the program that turns Go code into a finished program) refuses: `use of internal package ... not allowed`. So we may change anything in `internal/` at any time without fear of breaking someone else's program. Only code in the `toko` module itself uses it.

## Wrap-up: the dependency direction

A **dependency** here means "a package that is used". Who imports whom, from `go list` on the step 33 code (project packages only). The `→` means "imports":

```text
cmd/api      → config, di
di           → config, platform, repository, service, handler, server, validation
server       → config, handler, middleware, service
handler      → service, model, apperror
middleware   → service, model, apperror, config, validation
service      → repository, model, apperror, config
platform     → model, config
repository   → model
model, apperror, config, validation → nothing
```

The direction is always **downward**: `cmd/api → di → server → handler → service → repository → model`. A lower layer never imports a higher one. That is why each layer can be tested or replaced on its own, like the in-memory repository in the step 30 tests.

## Wrap-up: when the direction is broken

As an experiment, in a copy of the code we added `import "toko/internal/service"` to `repository/gorm.go`. The repository now imports the service, while the service already imports the repository:

```bash
go build ./...
```

```text
package toko/cmd/api
	imports toko/internal/di from main.go
	imports toko/internal/handler from wire_gen.go
	imports toko/internal/service from auth.go
	imports toko/internal/repository from auth.go
	imports toko/internal/service from gorm.go: import cycle not allowed
```

Read it from the top: `service` imports `repository`, then `repository` imports `service` again. This is called an **import cycle**. Go **does not allow imports that go in a circle**. If the repository needs something from the service, that is a sign the code is in the wrong layer. Move it to `model` (for example a sentinel error), which every layer may use.

## Wrap-up: what goes where

| Folder | Its job | Not allowed |
| --- | --- | --- |
| `handler` | read and validate input (`ShouldBind...`), call the service, send JSON, `c.Error(err)` on failure | querying the database, writing error JSON itself |
| `service` | business rules, cache, turning sentinels into `AppError` | using `gin.Context` or anything about HTTP |
| `repository` | store and load data from the database | knowing about HTTP or business rules |
| `model` | data structs, inputs, sentinel errors | importing other project packages |
| `apperror` | the `AppError` type | importing other project packages |
| `middleware` | code for many routes: logging, errors, auth, rate limit, timeout | the business rules of one feature |
| `validation` | preparing Gin's validator once when the server starts: field names from tags, error sentences en + id | routes, business rules, writing responses |
| `platform` | opening connections: database, Redis, limiter, logger | routes or business rules |
| `server` | building the router and the `http.Server` | handler logic |
| `di` | wiring everything together (Wire) | any logic other than wiring |
| `config` | reading `config.yaml` and env vars | importing other project packages |

The journey of one request through these layers is covered in [Golang Gin: Request Flow & Goroutines](#gin--alur-request), its error path in [Golang Gin: Error Handling](#gin--error-handling), and other structure choices in [Golang Gin: Project Structure](#gin--struktur-proyek).

## Wrap-up: exercise, adding a category feature

How is this structure used when adding a feature? Example: **product categories**, with just two endpoints, `GET /categories` and `POST /categories`.

This is an **extra exercise**, not part of step 33. The code is in `examples/gin-dari-nol/extra-category`: a copy of step 33 plus this feature. The order goes from the bottom up, the same as the dependency direction:

| No | File | What it does |
| --- | --- | --- |
| 1 | `model/category.go` (new) | the `Category` struct, `CategoryInput`, the `ErrCategoryExists` sentinel |
| 2 | `repository/category.go` (new) | the interface + a GORM implementation |
| 3 | `service/category.go` (new) | tidy the name, turn the sentinel into a 409 `AppError` |
| 4 | `handler/category.go` (new) | routes, binding, `c.Error` |
| 5 | `server/router.go` | register the category routes |
| 6 | `platform/platform.go` | `AutoMigrate` the `categories` table |
| 7 | `di/wire.go` | add three providers, then `wire ./internal/di` |

## Wrap-up: categories, model

```go
package model

import "errors"

// Category: a product category, for example "Minuman"
type Category struct {
	ID   int64  `json:"id" gorm:"primaryKey"`
	Name string `json:"name" gorm:"size:50;not null;uniqueIndex"`
}

// CategoryInput: what the client may send when creating a category
type CategoryInput struct {
	Name string `json:"name" binding:"required,min=2,max=50"`
}

// ErrCategoryExists: the category name is already taken
var ErrCategoryExists = errors.New("category already exists")
```

- `uniqueIndex` makes PostgreSQL reject the same category name twice.
- The `binding` rules are like `ProductInput`: the name is required, 2 to 50 characters.

## Wrap-up: categories, repository

```go
// CategoryRepository: category storage. Knows nothing about HTTP.
type CategoryRepository interface {
	List(ctx context.Context) ([]model.Category, error)
	Create(ctx context.Context, c *model.Category) error
}

type gormCategoryRepo struct{ db *gorm.DB }

func NewGormCategory(db *gorm.DB) CategoryRepository {
	return &gormCategoryRepo{db: db}
}

func (r *gormCategoryRepo) List(ctx context.Context) ([]model.Category, error) {
	out := []model.Category{}
	err := r.db.WithContext(ctx).Order("name").Find(&out).Error
	return out, err
}

func (r *gormCategoryRepo) Create(ctx context.Context, c *model.Category) error {
	err := r.db.WithContext(ctx).Create(c).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // the name already exists (uniqueIndex)
		return model.ErrCategoryExists
	}
	return err
}
```

Just like the user repository in step 19: GORM's duplicate error is translated into the `model.ErrCategoryExists` sentinel. The repository doesn't know which HTTP status fits.

## Wrap-up: categories, service

```go
// CategoryService: the business rules for categories. Knows nothing about Gin.
type CategoryService struct {
	repo repository.CategoryRepository
}

func NewCategoryService(repo repository.CategoryRepository) *CategoryService {
	return &CategoryService{repo: repo}
}

func (s *CategoryService) List(ctx context.Context) ([]model.Category, error) {
	return s.repo.List(ctx)
}

func (s *CategoryService) Create(ctx context.Context, in model.CategoryInput) (model.Category, error) {
	c := model.Category{Name: strings.TrimSpace(in.Name)}
	if err := s.repo.Create(ctx, &c); err != nil {
		if errors.Is(err, model.ErrCategoryExists) { // sentinel from the repository -> a 409 answer
			return model.Category{}, apperror.New(http.StatusConflict, "category_exists", "category already exists", err)
		}
		return model.Category{}, err
	}
	return c, nil
}
```

The service decides the answer for the client: the sentinel becomes a 409 `AppError`, like `email_taken` in step 19. The service doesn't use Gin at all.

## Wrap-up: categories, handler

```go
// Register: GET for everyone, POST requires login
func (h *CategoryHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	g := r.Group("/categories")
	g.GET("", h.list)
	g.POST("", auth, h.create)
}

func (h *CategoryHandler) list(c *gin.Context) {
	out, err := h.svc.List(c.Request.Context())
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, out)
}

func (h *CategoryHandler) create(c *gin.Context) {
	var in model.CategoryInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	cat, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, cat)
}
```

The shape is the same as `ProductHandler`: read the input, call the service, send JSON. On failure, just `c.Error(err)` and `return`. `ErrorHandler` **doesn't need to change**: it already knows validation errors, 409s, and 500s.

## Wrap-up: categories, router and table

The routes are registered in the router, with the same login middleware for `POST`:

```diff
 	auth *handler.AuthHandler,
 	uploads *handler.UploadHandler,
+	categories *handler.CategoryHandler,
 ) *gin.Engine {
 	gin.SetMode(cfg.Server.Mode)
@@ ... @@
 	products.Register(r, requireLogin) // auth for the write routes
 	auth.Register(r)
-	uploads.Register(r, requireLogin) // uploads require login too
+	uploads.Register(r, requireLogin)    // uploads require login too
+	categories.Register(r, requireLogin) // new feature: categories
 	// GET /uploads/<name>: files from the upload folder, readable by anyone
 	r.Static("/uploads", cfg.Upload.Dir)
```

The `uploads.Register` line only changes its spacing, tidied by `gofmt`. The table is created by `AutoMigrate`:

```diff
 	}
 	cleanup := func() { sqlDB.Close() }
-	// create the products and users tables from their structs (enough for learning)
-	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
+	// create the products, users, and categories tables from their structs
+	if err := db.AutoMigrate(&model.Product{}, &model.User{}, &model.Category{}); err != nil {
 		cleanup()
 		return nil, nil, fmt.Errorf("migrate: %w", err)
```

## Wrap-up: categories, Wire

```diff
 		repository.NewGorm,
 		repository.NewGormUser,
+		repository.NewGormCategory, // new feature: categories
 		service.NewProductService,
 		service.NewAuthService,
 		service.NewUploadService,
+		service.NewCategoryService,
 		handler.NewProductHandler,
 		handler.NewAuthHandler,
 		handler.NewUploadHandler,
+		handler.NewCategoryHandler,
 		server.NewRouter,
 		server.NewHTTPServer,
```

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Wire works out the order by itself. The new `wire_gen.go` has three extra lines, then `categoryHandler` is passed to `server.NewRouter`:

```go
	categoryRepository := repository.NewGormCategory(db)
	categoryService := service.NewCategoryService(categoryRepository)
	categoryHandler := handler.NewCategoryHandler(categoryService)
	engine := server.NewRouter(cfg, logger, universalTranslator, limiter, authService, productHandler, authHandler, uploadHandler, categoryHandler)
```

## Wrap-up: categories, run and try it

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
curl -s -w ' [%{http_code}]\n' localhost:8080/categories
```

| Try | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"Minuman"}` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST` `{"name":"Minuman"}` | 201 | `{"id":1,"name":"Minuman"}` |
| `POST` `{"name":"  Makanan  "}` | 201 | `{"id":2,"name":"Makanan"}` |
| `GET /categories` | 200 | `[{"id":2,"name":"Makanan"},{"id":1,"name":"Minuman"}]` |
| `POST` `{"name":"A"}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters in length"},"message":"input is not valid"}}` |
| `POST` `{"name":"A"}`, `Accept-Language: id` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"panjang minimal name adalah 2 karakter"},"message":"input is not valid"}}` |
| `POST` `{"name":"Minuman"}` again | 409 | `{"error":{"code":"category_exists","message":"category already exists"}}` |

What proves the structure works: without changing a single line of middleware, the new feature gets login (401), validation with messages in two languages (400), the same error shape (409), logs with `request_id`, the rate limit, and the timeout.

Note too: the list is sorted by name, and the spaces in `"  Makanan  "` are removed by the service.

## Wrap-up: from step 1 to step 33

| Topic | Step 1 | Step 33 |
| --- | --- | --- |
| Routing and JSON | `net/http`, encode by hand | Gin, `c.JSON` |
| Data | none | PostgreSQL through GORM, safe from races |
| Wrong input | not checked | `binding` validation + per-field messages in English or Indonesian |
| Structure | one file | handler / service / repository |
| Settings | written in the code | `config.yaml` + env vars |
| Read speed | | Redis cache, still works when Redis is down |
| Logs | | one `slog` line per request, with a request ID |
| Errors | | one `ErrorHandler`, JSON in every case including panic, 404, 405 |
| Access | anyone can do anything | CORS per origin, bcrypt login + JWT to write |
| Image files | | upload one or many files, real content check, size limited from the start, served with `r.Static` |
| Protection | | per-IP rate limit, per-request timeout, server time limits |
| Wiring | | providers + Wire |
| Stopping the server | requests cut off | graceful shutdown |
| Checking behaviour | curl one by one | `go test`, no database |

## Wrap-up: next steps

What these slides don't cover, and where to learn it:

- **More testing** (services, repositories against a real test database, **mocks**, meaning fake components for tests): [Golang Gin: Testing](#gin--testing).
- **Refresh tokens and logout** for JWT: [JWT Concepts](#jwt--pengantar).
- Real **migrations** instead of `AutoMigrate`, and fuller GORM queries: [Golang GORM](#gorm--ringkasan).
- More settings with Viper: [Golang Viper](#viper--pengantar).
- Fuller **uploads, downloads, and static files** (the original name in a download header, `embed.FS`): [Golang Gin: Uploads, Files & Static](#gin--file-static).
- **Health checks** (`/healthz` and `/readyz`, addresses for asking "is the server healthy?"), needed when the API is run by a load balancer, Docker, or Kubernetes: [Golang Gin: Server](#gin--server).

Want to see a fuller version? Open [Example Project: Shop API Project (Gin)](#gin-project--readme-md). Its structure is similar to the end result of these slides.
