In these slides we build **one shop API** (product data) from zero, then improve it bit by bit until it is ready for real use. Every step adds **one new thing**, so you always know why a line of code is there.

Every step follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **Change:** the new code, or a `diff` (`+` lines are added, `-` lines are removed).
3. **Run and try it:** the commands to check it, their real output, and which part of that output proves the code works.
4. **But something is still missing:** we try what isn't handled yet, look at the output, then decide what the next step adds.
5. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every response is a real result. The full code of each step is in `examples/gin-dari-nol/step01` to `step30` in this docs repo.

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
| 22 | Uploading one file | products can have photos |
| 23 | Uploading many files | several photos in one request |
| 24 | Simple upload checks | clearly wrong files are rejected, names don't clash |
| 25 | A complete upload | body limit, real content check, login required, all or nothing |
| 26 | `r.Static` | uploaded images can be opened through a URL |
| 27 | Wiring by hand (providers) | a short `main.go`, every component has its own constructor |
| 28 | Google Wire | the wiring code is generated |
| 29 | `http.Server` + graceful shutdown | a server that is safe in production |
| 30 | Testing with `httptest` | the API's behaviour is checked automatically, without a database |

What you need: Go 1.26 or later and curl. PostgreSQL and Redis come in at steps 9 and 11. Steps 1 to 11 build the API, steps 12 to 30 make it ready for real use.

## Step 1: the simplest API

**What it is for:** seeing that Go with no library at all can already be a web server. This is the zero point we will keep improving.

Create the project folder, then the file `main.go`:

```bash
mkdir toko && cd toko
go mod init toko
```

@@code step01/main.go@@

`http.HandleFunc` registers a function for one route. The function receives `w` (where the response is written) and `r` (the client's request).

## Step 1: run and try it

Start the server in one terminal, then send requests from another. `-i` makes curl print the response status and headers too:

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
| `Content-Type: application/json` | the client knows the body is JSON. We wrote this header ourselves |
| `{"message":"pong"}` | the body from `json.NewEncoder(w).Encode(...)` |

`curl -i -X POST localhost:8080/ping` answers `405 Method Not Allowed`, because the route is only for `GET`.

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

The body is still JSON, but Go guesses `text/plain`. A client that reads the header will think it is plain text. Later, path parameters, validation, and middleware would all have to be written by hand too.

In step 2 we use **Gin**: JSON takes one line, `c.JSON(...)`, the header is filled in for us, and every request is logged.

**Now our API can** answer `GET /ping` with JSON.

## Step 2: moving to Gin

**Problem:** in step 1, every handler writes the header and encodes the JSON itself.

Gin handles that with one line, `c.JSON(...)`. Install it first:

```bash
go get github.com/gin-gonic/gin
```

@@diff step01/main.go step02/main.go n=20@@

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

The Gin log records it as `| 404 | ... | GET "/products"`. A shop needs a list of products that can be read, added, changed, and deleted. That is what we build in step 3.

**Now our API can** do the same with shorter code, plus logging and protection from panics.

## Step 3: product CRUD in memory (1/4)

**Problem:** `/ping` is useless for a shop. We need a product list that can be read, added to, changed, and deleted (CRUD).

For now the data lives in a **slice** in memory. The database comes in step 9.

@@code step03/main.go 1-31@@

The tag `json:"id"` sets the key name in JSON. Every route is written with its own method: `GET`, `POST`, `PUT`, `DELETE`. The `:id` part is a **path parameter**, for example `/products/2`.

## Step 3: product CRUD in memory (2/4)

The product list and a helper that finds one product:

@@code step03/main.go 33-60@@

- `c.Query("q")` reads the query string `?q=...`. If it is missing the result is an empty string, and every product matches.
- `c.Param("id")` reads the path parameter. It is always a string, so `strconv.ParseInt` turns it into a number.

## Step 3: product CRUD in memory (3/4)

@@code step03/main.go 62-80@@

- `c.ShouldBindJSON(&p)` reads the JSON body into the struct `p`.
- A new product is answered with **201 Created**, not 200. The right status tells the client what happened.

## Step 3: product CRUD in memory (4/4)

@@code step03/main.go 82-104@@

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

What proves the CRUD works: POST answers 201 with a new id (`3`), PUT changes that same product, then the first `DELETE /products/2` answers 204 and the second one 404, because the product really is gone.

## Step 3: but something is still missing

First, look at the last row of that table: `{"name":"","price":-5}` is stored with **201**.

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

@@diff step03/main.go step04/main.go n=1@@

- `RLock`/`RUnlock` for handlers that only read (`list`, `get`).
- `Lock`/`Unlock` for handlers that change data (`create`, `update`, `delete`).
- `defer` makes sure the lock is released even if the function stops halfway (for example a `return` after a 404).

## Step 4: run and try it

Repeat exactly the same experiment (`go run -race .` then 50 POSTs at once) with the step 4 code:

```text
52
```

The server log has not a single `WARNING: DATA RACE`. These two things are the proof:

- `52` = 2 starting products + 50 POSTs. Nothing was lost.
- The race detector watches every memory access. No warning means no two goroutines touched `products` at the same time without the lock.

## Step 4: but something is still missing

The data is safe from races now, but its content can still be junk. Still with the step 4 code:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"","price":-5}'
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

`-w ' [%{http_code}]\n'` makes curl print the status after the body.

```text
{"id":3,"name":"","price":-5} [201]
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"","price":-5}] [200]
```

- A product with no name and a price of −5 is accepted, then shows up in the product list for everyone.
- Errors are only text too: `{"error":"product not found"}`, `{"error":"invalid JSON body"}`. The client has no code a program can check, and doesn't know which field is wrong.

In step 5 we add **input validation** and one error shape for every response.

**Now our API can** serve many requests at once without losing data.

## Step 5: input validation (1/3)

**Problem:** in step 3, `{"name":"","price":-5}` is still saved. Errors are also sent as plain strings, so a client can't easily tell kinds of errors apart.

The fix has two parts:

1. An **input-only** struct with `binding` tags. Gin checks it automatically in `ShouldBindJSON` or `ShouldBindQuery`.
2. One **error shape** for every response: `{"error": {"code", "message"}}`.

@@code step05/main.go 20-30@@

- `binding:"required,min=2,max=100"`: the name must be present and 2 to 100 characters long.
- `binding:"required,gt=0"`: the price must be present and greater than 0.
- `form:"limit,default=10"`: `?limit=` is read from the query string, and is 10 when not sent.

A client can no longer send an `id`, because `ProductInput` has no such field.

## Step 5: input validation (2/3)

Two helpers for sending errors:

@@code step05/main.go 48-71@@

`validator.ValidationErrors` holds one `FieldError` per failed rule. From it we take the field name and the rule, then send them to the client as `fields`.

## Step 5: input validation (3/3)

The `create` and `update` handlers now read a `ProductInput`, then build the `Product` themselves:

@@code step05/main.go 122-151@@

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

Compare with step 4: the input `{"name":"","price":-5}` that used to get 201 now gets **400**, and `fields` says which field is wrong and which rule failed. Correct input still gets 201.

## Step 5: but something is still missing

Every response is right now. The gap is in the **code**. Look for the lines that touch the `products` slice directly:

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

Eight lines, spread over **six functions** (`listProducts`, `findIndex`, `getProduct`, `createProduct`, `updateProduct`, `deleteProduct`), plus `mu.Lock` in five places. If the data moves to PostgreSQL (step 9), all of those functions have to be rewritten. Routes, business rules, and storage are also mixed in one 162-line file.

In steps 6 to 8 we split that code into layers, starting with data storage.

**Now our API can** reject wrong input and always answer errors in the same shape.

## Step 6: splitting main.go, starting with the data

**Problem:** `main.go` is now 162 lines and mixes everything: routes, business rules, and data storage. As the `grep` just showed, if the data moves to PostgreSQL, almost every function has to be rewritten.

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

@@code step06/internal/model/product.go@@

`ErrNotFound` is how the repository says "no such product" without knowing about HTTP. `main.go` later turns it into a 404.

## Step 6: the repository as an interface

@@code step06/internal/repository/product.go@@

This is the key to the split. **The code that uses the repository only knows this interface.** In step 9 we just write a new implementation for PostgreSQL, without changing the code that uses it.

Every method takes `ctx context.Context`. It holds `c.Request.Context()` from the handler, so a query can be cancelled when the client has gone. The full explanation is in [Golang Gin: Context & Goroutines](#gin--context).

## Step 6: the memory repository (1/3)

The slice and mutex from step 5 move here. The difference is that they are now struct fields, not global variables:

@@code step06/internal/repository/memory.go 1-24@@

`NewMemory` returns the interface type `ProductRepository`, so its users don't need to know the `memoryRepo` struct.

## Step 6: the memory repository (2/3)

@@code step06/internal/repository/memory.go 25-59@@

## Step 6: the memory repository (3/3)

@@code step06/internal/repository/memory.go 61-90@@

The repository returns an **error** instead of sending a response. It knows nothing about Gin.

## Step 6: main.go uses the repository (1/3)

The global variables `mu`, `products`, and `nextID` are replaced by one variable, `repo`:

@@code step06/main.go 1-27@@

The structs are no longer written in `main.go`. Their names now start with the package name: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Step 6: main.go uses the repository (2/3)

Two new helper functions, next to `fail` and `failBind`, which don't change:

@@code step06/main.go 54-62@@

@@code step06/main.go 78-86@@

- `failErr` is the only place that turns an error from the repository into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500. The details of a 500 are only recorded through `c.Error`, because they can contain internal information.
- `paramID` replaces `findIndex`. It only reads the id. Finding the product is now the repository's job.

## Step 6: main.go uses the repository (3/3)

@@code step06/main.go 88-113@@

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

The responses are exactly the same as in step 5. That is the point: we tidy the structure **without changing the behaviour**. The second `DELETE /products/2` answers 404, so the repository really deletes the product.

## Step 6: but something is still missing

Storage has moved. Now look for the business rule "tidy the name":

```bash
grep -n 'TrimSpace' main.go
```

```text
107:	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
125:	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
```

The same rule is written **twice**, inside the HTTP handlers `createProduct` (lines 101-113) and `updateProduct` (lines 115-131). If the rule changes, we must remember to change both. The rule also can't be used without Gin.

In step 7 the business rules move to a **service** layer.

**Now our API can** store data through a repository, so the storage can be swapped without touching the handlers.

## Step 7: service

**Problem:** the `createProduct` and `updateProduct` handlers still hold business rules: tidying the name with `strings.TrimSpace`, then building a `model.Product`. Rules like these have nothing to do with HTTP, and there will be more of them later (for example the Redis cache in step 11).

The business rules move to a new layer, `internal/service/product.go`:

@@code step07/internal/service/product.go 1-26@@

The service gets the repository through the `NewProductService` parameter instead of creating it. This pattern is called **dependency injection**. We keep using it, all the way to wiring the whole app in steps 27 and 28.

## Step 7: service (2/2)

@@code step07/internal/service/product.go 28-46@@

The service is still thin for now: it only tidies the name and passes the call to the repository. That is fine. In step 11, the Redis cache logic goes here.

## Step 7: main.go uses the service

@@diff step06/main.go step07/main.go n=1@@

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

The spaces in the name `"  Susu  "` are still removed (`"Susu"` in the response), now by the service. `grep -n 'TrimSpace' main.go` finds nothing any more.

## Step 7: but something is still missing

```bash
grep -n 'var svc' main.go
wc -l main.go
```

```text
18:var svc = service.NewProductService(repository.NewMemory())
144 main.go
```

- `svc` is a **global variable**, created when the program starts and always using the in-memory repository. Five handlers use it directly (`svc.List`, `svc.Get`, ...). To test the handlers with other data, or to use PostgreSQL later, that line has to change.
- `main.go` is still 144 lines: routes, five handlers, and the error helpers are all in one file.

In step 8 the handlers move to their own package, and the service is passed in as a parameter instead of a global variable.

**Now our API can** keep its business rules in one place that knows nothing about HTTP.

## Step 8: the handler package

**Problem:** `main.go` still holds every handler, plus the global variable `svc`. A global variable can be changed from anywhere, and it is hard to swap for something else (for example in tests).

The handlers move to `internal/handler/product.go`, as **methods** of the `ProductHandler` struct. The service is no longer global; it is kept in the `svc` field:

@@code step08/internal/handler/product.go 1-30@@

`r.Group("/products")` creates a shared prefix, so the routes inside are just `""` and `"/:id"`.

## Step 8: handlers become methods

@@code step08/internal/handler/product.go 46-71@@

The bodies are the same as in step 7. Only two things differ: each function becomes a method `(h *ProductHandler)`, and `svc` becomes `h.svc`. The `list`, `update`, and `delete` handlers change the same way.

`fail`, `failBind`, `failErr`, and `paramID` move as they are to `internal/handler/response.go`.

## Step 8: main.go only wires things together

`main.go` moves to `cmd/api/main.go`. All it does now is wire the layers from the bottom up:

@@code step08/cmd/api/main.go@@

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

Still exactly the same as step 5. The last three steps only moved code. Note the command is now `go run ./cmd/api`, because `main.go` moved folders.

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

Product 3 exists before the restart, then 404 after it. The data can't be shared either: if we run two servers, each has its own slice.

In step 9 we add **PostgreSQL**. Thanks to the `ProductRepository` interface, it only takes one new repository file.

**Now our API can** be wired in one place, with every layer in its own package.

## Step 9: PostgreSQL + GORM

**Problem:** as the experiment at the end of step 8 showed, in-memory data is lost every time the server restarts, and it can't be shared by more than one server.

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

@@diff step08/internal/model/product.go step09/internal/model/product.go@@

## Step 9: the GORM repository (1/3)

A new file `internal/repository/gorm.go`, a second implementation of the same interface:

@@code step09/internal/repository/gorm.go 1-30@@

`Where("name ILIKE ?", ...)`: GORM fills the `?` safely, so there is no SQL injection. `ILIKE` is PostgreSQL's case-insensitive `LIKE`.

## Step 9: the GORM repository (2/3)

@@code step09/internal/repository/gorm.go 32-43@@

`First(&p, id)` returns `gorm.ErrRecordNotFound` when nothing is found. We translate that into `model.ErrNotFound`, so the handler can still answer 404.

## Step 9: the GORM repository (3/3)

@@code step09/internal/repository/gorm.go 45-65@@

`RowsAffected == 0` means no row has that id, so we return `ErrNotFound`.

## Step 9: main.go and what didn't change

@@diff step08/cmd/api/main.go step09/cmd/api/main.go@@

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

The proof that the data really lives in PostgreSQL, not in memory: the table starts empty (no built-in Kopi and Teh), and after the restart Kopi and Teh **are still there**. In step 8, the same product was lost.

## Step 9: but something is still missing

The server settings are still written in the code:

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

`PORT` is ignored. The server still tries `:8080`, fails, and exits. The database address can be changed through `DATABASE_URL`, but that is an `os.Getenv` we wrote by hand. Every new setting (Redis, the cache TTL, and so on) would need code like that again.

In step 10 every setting moves to `config.yaml`, and each value can be overridden by an env var.

**Now our API can** store data permanently in PostgreSQL.

## Step 10: configuration with Viper

**Problem:** the database address and the port are still written in the code. Just changing the port means editing the code and building again. Every environment (laptop, staging, production) also needs different values.

The fix: every setting moves to `config.yaml`, and every value can be overridden by an env var without editing the file.

```bash
go get github.com/spf13/viper
```

`config.yaml` in the project's root folder:

@@code step10/config.yaml@@

## Step 10: the config package (1/2)

@@code step10/internal/config/config.go 1-24@@

The structs follow the shape of `config.yaml`: `server.addr` becomes `cfg.Server.Addr`.

## Step 10: the config package (2/2)

@@code step10/internal/config/config.go 26-42@@

`SetEnvKeyReplacer` turns dots into underscores, so the key `database.dsn` can be overridden by the env var `APP_DATABASE_DSN`.

## Step 10: main.go

@@diff step09/cmd/api/main.go step10/cmd/api/main.go n=1@@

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

## Step 10: but something is still missing

Every `GET /products/1` reads the table in PostgreSQL, even though the data is the same. Let's count it with PostgreSQL's built-in statistics. Run this query in psql, send 100 requests, wait about 10 seconds (PostgreSQL doesn't update the number right away), then run the same query again:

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

It went up by exactly **100**: one database read for every request. Products rarely change, but thousands of clients a second may read them, and every read loads the database.

In step 11 we keep products in **Redis**, so later requests don't need the database.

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

@@diff step10/config.yaml step11/config.yaml@@

The full explanation of cache patterns is in [Caching Concepts](#caching--pengantar).

## Step 11: config and service (1/3)

`config.go` gets two new structs:

@@diff step10/internal/config/config.go step11/internal/config/config.go@@

The service now holds a Redis client:

@@code step11/internal/service/product.go 18-31@@

## Step 11: service (2/3)

@@code step11/internal/service/product.go 37-61@@

- `redis.Nil` is not a real error, it means "the key isn't there yet".
- If Redis is down or slow, we only log it and still fetch from the database. **A cache must never take the API down with it.**
- `Get` now also returns `hit`, so the handler can tell the client.

## Step 11: service (3/3)

@@code step11/internal/service/product.go 63-93@@

After an update or delete succeeds in the database, the cache key is deleted. The next GET is a MISS and reads the fresh data.

## Step 11: handler and main.go

The `get` handler adds an `X-Cache` header:

@@diff step10/internal/handler/product.go step11/internal/handler/product.go@@

In `main.go`, the Redis client is created and passed to the service:

@@diff step10/cmd/api/main.go step11/cmd/api/main.go@@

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

How to read the results:

- `MISS` then `HIT` for the same request: the first request fills Redis, the second is answered from Redis.
- After the PUT, `MISS` again with the new data: the old key was deleted, so there is no stale data.
- Redis down but the status is still 200: the cache only speeds things up, it isn't required.

## Step 11: a lighter load on the database

The read-count experiment from step 10, repeated with the step 11 code (Redis emptied first with `redis-cli flushall`):

| Code | `total_reads` before | after 100 GETs | Increase |
| --- | --- | --- | --- |
| step 10 | 261 | 361 | 100 |
| step 11 | 362 | 363 | 1 |

Only the first request (`MISS`) reads the database. The other 99 are answered by Redis.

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

Cached data can be **stale** for up to the TTL. That is the price we accept for speed, and the TTL caps it at 60 seconds. The rule: change data through the API. If the data must always be exact, lower the TTL.

## Step 11: a log we can't control

The gap we will fix is in the log. This is the Gin log for the three GETs above (`MISS`, `HIT`, `HIT`):

```text
[GIN] 2026/12/24 - 11:05:53 | 200 |   4.66ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/24 - 11:05:53 | 200 | 453.33µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/24 - 11:05:53 | 200 | 351.304µs |             ::1 | GET      "/products/1"
```

This log comes from the `Logger` middleware that `gin.Default()` attaches. Its shape is fixed: we can't add information (for example a request ID) or change the format, because we don't know yet how middleware works.

In step 12 we write our own logger middleware.

**Now our API can** serve product GETs from Redis, and keep working even when Redis is down.

## Step 12: our first middleware

**What it is for:** middleware puts code that is the same for **every** request in one place. For example logging, giving a request an ID, or rejecting a request. The handler doesn't need to know anything about it.

**Problem:** so far `gin.Default()` has attached two built-in middleware: `Logger` (colored logs in the terminal) and `Recovery` (catches panics). We use them without knowing how they work, and we can't control what the log contains.

In this step we write the simplest **logger of our own**, with plain `log.Printf`:

@@code step12/internal/middleware/logger.go 10-19@@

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

@@diff step11/cmd/api/main.go step12/cmd/api/main.go@@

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

If Ani reports "I just got a 404", which line is hers? **There is no way to tell.** Free-text log lines like these are also hard to search and to process with a program.

In step 13 every request gets an **ID** that is also sent to the client, and the log is written with `slog`.

**Now our API can** run our own code before and after every handler.

## Step 13: request ID

**Problem:** step 12's log is plain text. With thousands of requests per minute, when a client reports "I just got an error", we can't tell which log line is theirs.

The fix has two parts:

1. **Request ID:** every request gets a unique ID. The ID is sent to the client in the `X-Request-ID` header and written in the log.
2. **Structured logs** with `log/slog` (built into Go): every value has a name (`status=404`), so it is easy to search and easy for programs to read.

@@code step13/internal/middleware/requestid.go 10-24@@

The header is set **before** `c.Next()`. Once the handler writes the body, the headers are already sent and can't be added to.

## Step 13: a logger with slog

@@code step13/internal/middleware/logger.go 10-32@@

- `route` holds the route **pattern** (`/products/:id`), not the real path (`/products/2`). That makes the log easy to group by endpoint.
- The log level follows the status: 2xx `INFO`, 4xx `WARN`, 5xx `ERROR`.
- `c.GetString("request_id")` reads the value `RequestID` stored with `c.Set`.

## Step 13: main.go

@@diff step12/cmd/api/main.go step13/cmd/api/main.go@@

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

But something is still missing: not every answer is JSON. Panics, routes that don't exist, and wrong methods are still answered with plain text or an empty body. We prove it at the start of step 14.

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

@@code step14/internal/handler/response.go 60-75@@

`Panic` is called by Recovery. The panic value (`demo`) and the stack trace are still written to the server log, but they are never sent to the client.

## Step 14: main.go

@@diff step13/cmd/api/main.go step14/cmd/api/main.go@@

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

But something is still missing: when a 500 happens, our log doesn't keep its **cause**. The experiment is at the start of step 15.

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

@@code step15/internal/middleware/errors.go 13-40@@

`model.ErrNotFound` is a **sentinel error**: one fixed error value, made once with `errors.New` in `internal/model/product.go` (since step 6). The repository returns it, the service passes it on, and here `errors.Is` recognises it. `errors.Is` still finds it even after `c.Error` has wrapped the error.

## Step 15: handler and Recovery

In the handler, every `failErr(c, err)` is replaced by `c.Error(err)`:

@@diff step14/internal/handler/product.go step15/internal/handler/product.go n=1@@

`failErr` is removed from `response.go`. A panic also becomes a normal error, so it goes the same way:

@@diff step14/internal/handler/response.go step15/internal/handler/response.go n=1@@

## Step 15: middleware order

@@diff step14/cmd/api/main.go step15/cmd/api/main.go@@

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

Still **three places**. `fail` and `failBind` in the handler package still answer wrong input, a non-numeric id, unknown routes, and wrong methods themselves. If the error JSON shape has to change (for example to add `request_id`), all three must change.

In step 16 every error goes through `c.Error`, and only `ErrorHandler` writes error JSON.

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

@@code step16/internal/apperror/apperror.go@@

- Because it has an `Error() string` method, `*AppError` is a normal `error` and can be passed to `c.Error`.
- `Unwrap` lets `errors.Is` see the original cause, stored in `Err`.
- `Err` is only for the log. Only `Code` and `Message` are sent to the client.

## Step 16: ErrorHandler maps every error (1/2)

@@code step16/internal/middleware/errors.go 16-48@@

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

@@diff step15/internal/handler/product.go step16/internal/handler/product.go n=1@@

`response.go` now doesn't write error responses at all. Code that needs a special status makes an `AppError`:

@@code step16/internal/handler/response.go 13-38@@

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

But something is still missing: this API can't be called yet from a frontend on another website. The browser blocks it, as we try at the start of step 17.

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

@@diff step16/config.yaml step17/config.yaml@@

@@diff step16/internal/config/config.go step17/internal/config/config.go@@

## Step 17: attaching CORS

@@diff step16/cmd/api/main.go step17/cmd/api/main.go@@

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

All 200 requests are served, in 0.9 seconds. A bot can keep doing this, and every request also loads Redis and the database.

In step 18 we limit the number of requests per IP per minute.

**Now our API can** be called from a frontend at another address, only from the websites we allow.

## Step 18: rate limit

**Problem:** one client (or bot) can send thousands of requests per second and make the API slow for everyone.

We cap the number of requests **per IP per minute** with `redis_rate`. The count lives in Redis, so it stays right even when there are several servers later.

```bash
go get github.com/go-redis/redis_rate/v10
```

@@code step18/internal/middleware/ratelimit.go 15-38@@

This middleware can **reject** a request: `c.AbortWithStatusJSON` stops the chain, so the handler doesn't run. The 429 response is written right here. The `ErrorHandler` middleware sees that the response is already written (`c.Writer.Written()`) and doesn't overwrite it.

## Step 18: adding the middleware

`config.yaml` gets `rate.per_minute: 60`, and `config.go` gets `RateConfig`. In `main.go`:

@@diff step17/cmd/api/main.go step18/cmd/api/main.go@@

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

The 200-request loop from the end of step 17, repeated with the default limit (60 per minute):

```text
     60 200
    140 429
```

The first 60 requests are served, the other 140 are turned away before they reach a handler.

But something is still missing: anyone, without logging in, may change and delete products. The experiment is at the start of step 19.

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

@@code step19/internal/model/user.go@@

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

@@code step19/internal/repository/user.go 12-41@@

`gorm.ErrDuplicatedKey` only appears when GORM is opened with `TranslateError: true` (see `main.go` later). Without it, the error is a raw PostgreSQL message.

## Step 19: the auth service (1/2)

@@code step19/internal/service/auth.go 16-42@@

- `bcrypt.GenerateFromPassword` makes the hash and its salt in one go.
- The email is stored in lowercase, so `Budi@Example.com` and `budi@example.com` count as the same.
- The repository returns the sentinel `model.ErrEmailTaken`. The service knows what it means for the client, so the service turns it into a 409 `AppError`. The original cause is still kept in `Err`.

## Step 19: the auth service (2/2)

@@code step19/internal/service/auth.go 44-57@@

`errBadLogin` is one `AppError` made once above `NewAuthService`. An unknown email and a wrong password both return it. If the messages were different, an attacker could guess which emails are registered.

## Step 19: handler

@@code step19/internal/handler/auth.go 21-53@@

The handler only does `c.Error(err)` and then `return`. **`ErrorHandler` doesn't need to change at all**: the 409 and 401 errors already carry their own status and code. This is what the `AppError` from step 16 is for.

## Step 19: main.go

@@diff step18/cmd/api/main.go step19/cmd/api/main.go@@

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

- The login response holds nothing that could be sent again in the next request.
- `DELETE` without logging in still gets **204**. Login and the product routes aren't connected at all yet.

In step 20 login hands out a **token**, and the write routes require it.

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

@@diff step19/config.yaml step20/config.yaml@@

## Step 20: making and checking tokens

`AuthService` now takes a `config.AuthConfig`, and `Login` returns a token instead of the user:

@@code step20/internal/service/auth.go 65-86@@

- `Subject` holds the user ID, `ExpiresAt` the expiry time. The library checks `exp` automatically.
- `WithValidMethods` rejects tokens that use another algorithm. Without it, an attacker could send a token with an algorithm we don't expect.

## Step 20: the Auth middleware

@@code step20/internal/middleware/auth.go 12-35@@

Just like the rate limit, this middleware can **reject** a request with `AbortWithStatusJSON`, so the handler never runs.

## Step 20: only for write routes

Middleware can be attached to **a single route**, just by writing it before the handler:

@@diff step19/internal/handler/product.go step20/internal/handler/product.go n=1@@

In `main.go`, the `Auth` middleware is created and passed to `Register`. CORS also has to allow the `Authorization` header:

@@diff step19/cmd/api/main.go step20/cmd/api/main.go n=1@@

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

But something is still missing: the server waits for the database for as long as it takes. If one query is very slow, the client waits with no limit too. The experiment is at the start of step 21.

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

@@code step21/internal/middleware/timeout.go 10-19@@

- `context.WithTimeout` makes a context that is **cancelled** automatically after the time `d`.
- `c.Request.WithContext(ctx)` attaches that context to the request. Since step 9, the repository uses `db.WithContext(ctx)` with the `ctx` from `c.Request.Context()`, so the query stops too.
- This middleware doesn't "kill" the handler. It only gives a cancel signal. Code that doesn't use the context won't stop.

The time limit comes from the config (`server.request_timeout: 5s`):

@@diff step20/internal/config/config.go step21/internal/config/config.go@@

## Step 21: mapped to 504

When the time runs out, GORM returns an error that wraps `context.DeadlineExceeded`. One new branch in `ErrorHandler`:

@@diff step20/internal/middleware/errors.go step21/internal/middleware/errors.go@@

Then `Timeout` is attached last, closest to the handler:

@@diff step20/cmd/api/main.go step21/cmd/api/main.go@@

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

## Step 21: but something is still missing

Shop products need photos. Try sending a small PNG image, `kopi.png`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

There is no route that accepts files yet. In step 22 we start with the simplest upload of one file.

**Now our API can** stop waiting for work that takes too long and tell the client clearly.

## Step 22: uploading one file

**What it is for:** shop products need photos. The admin app (or Postman, or curl) sends an image file to the API, and the API stores it.

**Problem:** up to step 21, our API only accepts JSON. Files aren't sent as JSON. Browsers and curl send files in the **`multipart/form-data`** format: one body with several parts (fields), and each part can be text or a file.

We start with the **simplest** version, then improve it over five steps. At every step we check it with curl, then look for what is still missing:

| Step | What is added |
| --- | --- |
| 22 (this one) | upload one file, saved as it is |
| 23 | upload many files at once |
| 24 | simple checks: required, count, size, extension, unique name |
| 25 | the complete version: body limit, real content check, login, check everything first, config |
| 26 | saved files can be downloaded through a URL |

## Step 22: the upload handler

A new file, `internal/handler/upload.go`:

@@code step22/internal/handler/upload.go@@

- `c.FormFile("image")` looks for the form part named `image` that holds a file. The result is a `*multipart.FileHeader`: the file name, its size, and a way to open its content. Nothing is saved yet.
- `c.SaveUploadedFile(file, dst)` copies the file's content to `dst`. The `uploads` folder is created automatically if it doesn't exist.
- If there is no `image` field, the handler sends a 400 `AppError` through `c.Error`, just like `paramID` in step 16.

## Step 22: main.go

@@diff step21/cmd/api/main.go step22/cmd/api/main.go@@

The target folder is still written straight in the code (`"uploads"`). It moves to the config in step 25.

## Step 22: run and try it

Get a small PNG image ready. Any image will do; we use `kopi.png` (74 bytes).

```bash
go run ./cmd/api
curl -i -F image=@kopi.png localhost:8080/images
```

- `-F` makes curl send `multipart/form-data`.
- `image=@kopi.png` means: the field `image`, whose content is the **file** `kopi.png`. The `@` means "read from a file".

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 59
X-Request-Id: e910c7814f03e83d
Date: Thu, 24 Dec 2026 03:36:34 GMT
Content-Length: 29

{"file":"kopi.png","size":74}
```

Check with `ls -l uploads`: there is a `kopi.png` of 74 bytes, the same as the original file. So its content was copied whole.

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

`;filename=kopi.png` changes the file name curl sends.

| Attempt | Response | What happens |
| --- | --- | --- |
| another file named `kopi.png` | 201 `{"file":"kopi.png","size":79}` | the old `kopi.png` (74 bytes) is **overwritten**, gone without a warning |
| the text file `virus.png` | 201 `{"file":"virus.png","size":12}` | saved. `file uploads/virus.png` answers `ASCII text`, not an image |
| `raksasa.png`, 50 MB | 201 `{"file":"raksasa.png","size":52428800}` | saved in full, with no size limit |
| every attempt above | | sent **without a token**: anyone can fill up the server's disk |

## Step 22: what about dangerous file names?

The file name comes from the client. Let's try names that try to get out of the `uploads` folder (**path traversal**):

| Name sent | Result |
| --- | --- |
| `../../config.yaml` | 201, saved as `uploads/config.yaml`. Go already strips the folder part (`filepath.Base` in the `mime/multipart` package), so it **can't get out** of the folder |
| `..\..\evil.exe` | 201, saved inside `uploads` with that odd name. On Linux, `\` is not a folder separator. The file doesn't show up in a plain `ls` because its name starts with a dot |
| `..` | 500. The server tries to write to `uploads/..` (the project folder itself), fails with `open .: is a directory`, and the project folder's permissions change from `755` to `750` |

So path traversal with `/` is **already prevented by Go**. But a name from the client still can't be trusted: it can overwrite another file, it can be odd, and it can cause a 500 error.

**Now our API can** accept one file, but it accepts **anything**: any name, any content, any size, from anyone. We fix this bit by bit. Before that, step 23 adds uploading many files.

## Step 23: uploading many files

**What it is for:** a product usually has several photos (front, side, packaging). It is handier to send them in **one request**.

**Problem:** `c.FormFile` only takes the **first file**. A test with step 22's code, two files in the same field:

```bash
curl -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

The result is 201 `{"file":"kopi.png","size":74}`, and `ls uploads` only holds `kopi.png`. The file `teh.png` is ignored without any message.

## Step 23: c.MultipartForm

For many files, use `c.MultipartForm()`, which reads the **whole form** at once. A new route, `POST /images/many`:

@@diff step22/internal/handler/upload.go step23/internal/handler/upload.go@@

- `form.File` is a map: field name → list of files (`[]*multipart.FileHeader`). Every file is sent with the same field name, `images`.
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

`ls -l uploads` now holds `kopi.png` and `teh.png`, 74 bytes each.

## Step 23: but something is still missing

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

Plus every shortcoming from step 22. What we will fix in step 24:

| Shortcoming | Simple fix |
| --- | --- |
| no file still gives 201 | at least 1 file is required |
| no limit on the number of files | 5 files at most |
| no size limit | `file.Size` at most 2 MiB |
| any content is accepted | the extension must be `.png`, `.jpg`, or `.jpeg` |
| files with the same name overwrite each other | make a new, unique name |

**Now our API can** accept many files in one request.

## Step 24: simple checks

**Problem:** the five shortcomings in the table above. We fix them the **simplest** way first, using only the data already in the `*multipart.FileHeader`: `Size` and `Filename`.

The rules go at the top of `upload.go`:

@@code step24/internal/handler/upload.go 16-22@@

`2 << 20` means 2 × 1,048,576 bytes = **2 MiB**.

## Step 24: the check and uniqueName functions

At the end of `upload.go`:

@@code step24/internal/handler/upload.go 89-105@@

- `filepath.Ext("Foto.PNG")` gives `.PNG`, then `strings.ToLower` turns it into `.png`.
- The error statuses are chosen to fit: **413** Payload Too Large for the size, **415** Unsupported Media Type for the file type.
- `uniqueName` doesn't use the original name. The new name is made from the current time in nanoseconds, plus the extension.

## Step 24: used in single

@@code step24/internal/handler/upload.go 39-55@@

The order: read the file, **check** it, make a new name, and only then save. The response now holds the new name, not the name from the client.

## Step 24: used in many

@@code step24/internal/handler/upload.go 64-86@@

The number of files is checked first (0 and more than 5 are rejected). Then every file is checked right before it is saved.

## Step 24: run and try it

To see the status without `-i`, add `-w ' [%{http_code}]\n'`: curl prints the status after the body.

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

After the first two rows, `ls -l uploads` holds two files (74 and 79 bytes). Files with the same name **no longer overwrite each other**.

## Step 24: but something is still missing (1/2)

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

A 50 MB file is rejected with 413, but **when** is it rejected? We send it with the speed limited to 10 MB/second (like a fast internet connection), while watching the system temp folder in another terminal:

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

- `file.Size` can only be checked **after** the whole body has been read. The server takes in 50 MB first, and only then rejects it.
- `router.MaxMultipartMemory` (32 MiB by default) is **not an upload limit**. It is only a memory limit. The rest is written to a temporary file on disk.
- Go normally deletes that temporary file when the request ends. Here the file is **left behind**, because the `Timeout` middleware (step 21) replaces `c.Request` with a copy (`WithContext`), while Go only cleans up the form on the original request. We checked: without `Timeout`, the file is deleted.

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

**Problem:** the seven shortcomings in step 24's table. The code will get much longer, so the upload rules move into a **service**, just like the products in step 7. The handler only deals with HTTP.

| Part | Its job |
| --- | --- |
| `config.yaml` + `UploadConfig` | the folder, the size limit per file, the number of files |
| `service/upload.go` (new) | count, size, real type, random name, save everything or nothing |
| `handler/upload.go` | body limit, read the form, turn form errors into an `AppError`, send the URLs |
| `main.go` | upload routes go through the `Auth` middleware |

## Step 25: config

@@diff step24/config.yaml step25/config.yaml@@

@@diff step24/internal/config/config.go step25/internal/config/config.go@@

Viper reads `max_file_size` as a number of bytes. The values can be changed through env vars, for example `APP_UPLOAD_MAX_FILES=3`.

## Step 25: UploadService (1/4)

A new file, `internal/service/upload.go`:

@@code step25/internal/service/upload.go 17-33@@

- `allowedTypes` maps the type **detected from the file content** to the extension for the new name. The extension from the client's name is no longer used.
- `MaxBody` = 5 × 2 MiB + 1 MiB = **11 MiB**, the biggest body that still makes sense. The extra 1 MiB is for the boundaries and headers of each multipart part.

## Step 25: UploadService (2/4)

@@code step25/internal/service/upload.go 35-70@@

There are two passes. Pass 1 only **checks**: if one file is wrong, the function stops before anything is written to disk. Pass 2 saves. If saving fails halfway (a full disk, for example), the files already saved are deleted again.

The errors use `AppError`, just like `AuthService` in step 19, because the service already knows the answer for the client (400, 413, 415). Other errors (failing to open or write a file) are returned as they are, then `ErrorHandler` answers 500 and logs the details.

## Step 25: UploadService (3/4)

@@code step25/internal/service/upload.go 72-92@@

- `http.DetectContentType` reads the **marks at the start of the file content** (magic bytes). A PNG always starts with `\x89PNG`, a JPEG with `\xFF\xD8\xFF`. Text named `virus.png` is detected as `text/plain; charset=utf-8`.
- `io.ReadFull` reads up to 512 bytes. Smaller files are fine: `n` holds the number of bytes read.

## Step 25: UploadService (4/4)

@@code step25/internal/service/upload.go 94-132@@

- `os.O_EXCL` makes `OpenFile` fail if the name already exists. So even if a random name happens to repeat, an old file is **never overwritten**.
- `randomName` uses `crypto/rand`: 8 random bytes = 16 hex characters that can't be guessed.
- The service doesn't use `c.SaveUploadedFile`, because the service doesn't know about Gin. It does the same thing: open the file, create the target file, then `io.Copy`.

## Step 25: handler (1/2)

`UploadHandler` now takes the service, not a folder name:

@@code step25/internal/handler/upload.go 23-44@@

- The upload routes go through `auth`, just like `POST /products` in step 20.
- `limitBody` is called **before** the form is read.
- `RemoveAll()` deletes the temporary files that were left behind in step 24. With an 11 MiB limit (smaller than `MaxMultipartMemory`, 32 MiB) everything usually stays in memory, but this is a safety net in case the limits in the config are raised.
- The response holds a **URL**, not just a file name.

## Step 25: handler (2/2)

@@code step25/internal/handler/upload.go 46-83@@

- `http.MaxBytesReader` wraps the body. As soon as more than `MaxBody()` bytes are read, reading stops with a `*http.MaxBytesError`, and Go closes the connection after the response is sent.
- `formError` turns an error from `FormFile` or `MultipartForm` into an `AppError`: 413, 400 `no_file`, or 400 `bad_request`. The `ErrorHandler` middleware doesn't need to change at all.

## Step 25: main.go

@@diff step24/cmd/api/main.go step25/cmd/api/main.go@@

The `Auth` middleware is created once, named `requireLogin`, then used for both the product routes and the upload routes. The `NoRoute` and `NoMethod` lines only change their spacing, tidied by `gofmt`.

## Step 25: run and try it (1/2)

Log in first to get a token (as in step 20), then keep it in the `TOKEN` variable:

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

## Step 25: run and try it (2/2)

Step 24's shortcomings, tried again:

| Attempt | Step 24 | Step 25 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` (3 MB) | 413, but `kopi.png` was already saved | 413, `uploads` doesn't grow: **nothing** is saved |
| many: `kopi.png` + `virus.png` | `virus.png` gets through | 415, `uploads` doesn't grow |
| `raksasa.png`, 50 MB, `--limit-rate 10M` | 413 after 5.0 seconds, 52,429,001 bytes sent, a 50 MB temporary file left behind | 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent, the temp folder is empty |
| the disk fails while saving the second file | (not tried yet) | 500, `uploads` doesn't grow: the `kopi.png` that was already saved is deleted again |

The last row was simulated with `ulimit -f 1000` before starting the server (files of about 1 MB at most), then sending `kopi.png` + `galeri.png` (a real 1.4 MB PNG). The cause is logged, not sent to the client:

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

The file is in the `uploads` folder, but there is no route that serves it yet. The product image can't be shown in the app.

**Now our API can** accept uploads with complete checks: logged-in users only, the size limited from the start, the real content checked, all files succeed or none do, and random names.

## Step 26: serving the images

**Problem:** the URL from step 25 is answered with 404.

Gin can serve a folder's content with one line, `r.Static`:

@@diff step25/cmd/api/main.go step26/cmd/api/main.go@@

- `r.Static("/uploads", dir)` registers `GET /uploads/*filepath`. A request for `/uploads/abc.png` reads the file `abc.png` from the upload folder.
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

`cmp` finds no difference: the downloaded file is exactly the same as the uploaded one.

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
| more than one server: a file only exists on one of them | **object storage**: Amazon S3, Google Cloud Storage, Cloudflare R2, MinIO |
| the server or container is replaced on deploy: the files go with it | object storage, separate from the API server |
| images put load on the API and its bandwidth | a **CDN** in front of the storage |
| big files through the API take time and connections | **presigned URLs**: the client uploads straight to the storage |

The checks from step 25 stay the same. Only the `save` function changes, and the URL that is returned points to the storage or the CDN. That part isn't built in these slides.

## Step 26: but something is still missing

The API's features are complete. Now look at `main.go`:

```bash
wc -l cmd/api/main.go
```

```text
84 cmd/api/main.go
```

All the wiring is in the one `main` function: config, database, Redis, repositories, services, handlers, middleware, and routes. Every new feature adds lines here, and no part can be reused, for example in tests.

In step 27 we split it into small constructor functions.

**Now our API can** accept, check, and serve product images.

## Step 27: wiring by hand

**Problem:** `main.go` is now 84 lines and holds all the wiring: config, database, Redis, limiter, logger, two repositories, three services, three handlers, seven middleware, and the routes. It is all in one function, so it is hard to read and can't be reused anywhere else.

We tidy it with the same pattern as the service in step 7: **every component gets its own constructor**, and everything it needs comes in through parameters. A constructor like this is called a **provider**.

| New file | What it holds |
| --- | --- |
| `internal/platform/platform.go` | providers for the database, Redis, limiter, and logger |
| `internal/server/router.go` | the provider for the Gin router: middleware and routes |
| `internal/di/di.go` | one function that calls every provider in the right order |

## Step 27: platform

@@code step27/internal/platform/platform.go 18-54@@

It is the same as the start of step 26's `main.go`, only split per component. A function that returns a second `func()` gives a **cleanup**: a function that closes the connection when the app stops.

## Step 27: router

@@code step27/internal/server/router.go 17-55@@

It is the same as the end of step 26's `main.go`, including the upload routes and `r.Static`. The difference is that everything it needs now comes in through parameters. The name `auth` is already taken by the `*handler.AuthHandler` parameter, so the login middleware is called `requireLogin` here.

## Step 27: wiring in one function

The file `internal/di/di.go` (`di` is short for dependency injection):

@@code step27/internal/di/di.go 14-47@@

- The order goes from the bottom up: connections first, then repositories, services, handlers, and finally the router.
- If Redis fails to open, the database that is already open is closed again before returning.
- `cleanup` closes Redis, then the database: the reverse of the order they were opened in.

## Step 27: the new main.go

@@code step27/cmd/api/main.go@@

From 84 lines down to 22. The API behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Uploads still work too: `POST /images` with a token is answered 201 `{"url":"/uploads/a1922ec3a1736588.png"}`, and that URL is answered 200 `image/png`.

If Redis can't be reached at startup (we tried `APP_REDIS_ADDR=127.0.0.1:16391`), the server stops with a clear message:

```text
2026/12/24 10:44:35 init: redis: dial tcp 127.0.0.1:16391: i/o timeout
```

## Step 27: but something is still missing

We write and maintain `di.go` (47 lines) by hand. To add one component, we must call its provider in the right order, pass its parameters one by one, and close the connections already opened if something fails. Forgetting to close a connection doesn't break the compile, so the mistake isn't caught right away.

In step 28, **Wire** writes this function for us.

**Now our API can** be wired by one function with a clear order, and `main.go` is only 22 lines.

## Step 28: Google Wire

**Problem:** we have to write and maintain `di.go` ourselves. Every new component means working out the order, passing the right parameters, and not forgetting to close connections when something fails. The bigger the app, the easier it is to get wrong.

**Wire** writes a function like `di.go` for us. We only give it the list of providers, and Wire works out the order from each provider's parameter and result types. The result is plain Go code, with no reflection at run time.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

## Step 28: wire.go

`di.go` is deleted. It is replaced by `internal/di/wire.go`, which only holds the list of ingredients:

@@code step28/internal/di/wire.go@@

- The `//go:build wireinject` line keeps this file **out of** normal builds. Only the `wire` command reads it.
- `wire.FieldsOf` splits `Config` into its parts (`cfg.Database`, `cfg.Redis`, ...), just like we wrote by hand in `di.go`.

## Step 28: what wire generates

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

@@code step28/internal/di/wire_gen.go 23-53@@

## Step 28: the same as the hand-written one

Compare `wire_gen.go` with `di.go` from step 27:

| | `di.go` (step 27, written by us) | `wire_gen.go` (step 28, written by Wire) |
| --- | --- | --- |
| Providers called | the same | the same |
| Opening order | database, then Redis | Redis, then database |
| If the second one fails | `closeDB()` | `cleanup()` |
| When stopping | close Redis, then the database | `cleanup2()` (database), then `cleanup()` (Redis) |
| Variable names | `productSvc`, `authH`, ... | taken from the type names: `productService`, `authHandler`, ... |

The content is the same; only the order and the variable names differ. The function's name and shape are the same too, `InitializeRouter(cfg) (*gin.Engine, func(), error)`, so **`main.go` doesn't change by a single line**. Comparing both folders with `diff -rq`:

```text
Files step27/go.mod and step28/go.mod differ
Files step27/go.sum and step28/go.sum differ
Only in step27/internal/di: di.go
Only in step28/internal/di: wire.go
Only in step28/internal/di: wire_gen.go
```

## Step 28: when an ingredient is missing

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
| `POST /images` with a token, `image=@kopi.png` | 201 | `{"url":"/uploads/90c052e14db09b4e.png"}` | |

Whenever you add a provider, register it in `wire.go` and run `wire ./internal/di` again. The full explanation is in [Golang Wire](#wire--pengantar).

## Step 28: but something is still missing (1/2)

`main.go` still uses `r.Run()`. What happens if the server is stopped while a request is running? We sent a POST uploaded slowly (`lambat.json`: a product with lots of spaces, 3 KB, sent at 1000 bytes per second), then 1 second later sent SIGTERM, the signal sent on a deploy or by `kill`:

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

The server dies at once. The POST is cut off halfway with no answer: the client doesn't know whether the product was saved or not.

## Step 28: but something is still missing (2/2)

A malicious client can open a connection and then send its headers **very slowly**, never finishing:

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
time timeout 20 cat <&3
```

- Line 1 opens a TCP connection to the server (a built-in bash feature).
- Line 2 sends headers without the closing empty line, so the server waits for the rest.
- Line 3 waits at most 20 seconds for the server to answer or close the connection.

```text
real	0m20.003s
```

Exit code `124` means `timeout` stopped `cat`. The server is still waiting and never closes the connection. Hundreds of connections like this can use up the server (a **slowloris** attack).

In step 29 we use an `http.Server` with time limits, plus graceful shutdown.

**Now our API can** grow new components without writing wiring code by hand.

## Step 29: a server that is safe in production

**Problem:** `r.Run()` in `main.go` uses an `http.Server` with no time limits. A client that deliberately sends its headers very slowly can hold a connection forever. Also, when the server stops (a new deploy, Ctrl+C), the requests that are running are cut off at once.

First, an `http.Server` with time limits in `internal/server/http.go`:

@@code step29/internal/server/http.go 12-23@@

This provider is added to `wire.go`, and `InitializeRouter` is replaced by `InitializeServer`, which returns an `*http.Server`:

@@diff step28/internal/di/wire.go step29/internal/di/wire.go@@

## Step 29: graceful shutdown

@@code step29/cmd/api/main.go 17-49@@

The order:

1. The server runs in a goroutine, so `main` can wait for a signal.
2. Ctrl+C or `kill` (SIGTERM) cancels `ctx`.
3. `srv.Shutdown` closes the port to new requests, then waits for the running ones to finish (10 seconds at most).
4. `defer cleanup()` closes Redis and the database.

## Step 29: run and try it

We first logged in to get a token, then sent one POST that uploads slowly on purpose (a 3 KB body with `curl --limit-rate 1000`), then sent SIGTERM 1 second later:

| Time | Event |
| --- | --- |
| 10:45:07 | the POST starts uploading |
| 10:45:08 | SIGTERM sent, log: `shutting down...` |
| 10:45:08 | a new request is not served (curl gives up after 2 seconds with no answer) |
| 10:45:11 | the running POST still finishes: **201** `{"id":7,"name":"Roti Bakar","price":15000}` |
| 10:45:11 | log: `server stopped`, the program exits |

The request that was in progress when the server stopped still finishes correctly. Without graceful shutdown, that POST would be cut off halfway. The full explanation is in [Golang Gin: Server](#gin--server).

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

This is **debug mode**, Gin's default. On every start, Gin prints a warning and a list of every route with the function names inside the code. Useful while learning, but in production it only clutters the log and reveals the inside of the code. Gin itself recommends release mode.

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

In production, an API often sits behind **Nginx** or a **load balancer**. Only that proxy connects to our server, and the proxy sends the real client IP in `X-Forwarded-For`. We checked it with `httptest`, with the proxy at `10.0.0.5`:

| `SetTrustedProxies` | Request | `c.ClientIP()` |
| --- | --- | --- |
| `nil` | user A through the proxy, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| `nil` | user B through the proxy, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |
| `[]string{"10.0.0.5"}` | user A through the proxy | `1.2.3.4` |
| `[]string{"10.0.0.5"}` | user B through the proxy | `5.6.7.8` |
| `[]string{"10.0.0.5"}` | directly from `203.0.113.9`, with a fake `X-Forwarded-For: 1.2.3.4` | `203.0.113.9` |

With `nil` behind a proxy, every user looks like `10.0.0.5`, so the limit of 60 requests a minute is shared by **everyone at once**. The fix: trust only our proxy's IP, for example `r.SetTrustedProxies([]string{"10.0.0.5"})`. The last row shows a fake header from outside is still ignored.

## Step 29: but something is still missing

For 29 steps, we checked every change by starting PostgreSQL and Redis, running the server, sending curl requests one by one, and reading the output by eye. If someone later changes `ErrorHandler` and the 404 answer breaks, nothing tells us until a client complains.

In step 30 we write **automated tests**: checks like those curl requests run with one command, `go test`, with no database.

**Now our API can** be stopped and redeployed without cutting off running requests.

## Step 30: testing with httptest

**What it is for:** making sure the API is still correct after every code change, with a single `go test` command. These tests need no PostgreSQL, no Redis, and no running server.

**Problem:** for 29 steps, we checked every change by starting the server and sending curl requests one by one. That is slow, it is easy to miss something, and it needs a running database.

The tools, all built into Go:

| Tool | What it does |
| --- | --- |
| the `testing` package | `xxx_test.go` files hold `TestXxx(t *testing.T)` functions, run with `go test` |
| `httptest.NewRequest` | builds a fake request, with no network |
| `httptest.NewRecorder` | captures the response: status, headers, and body |
| `r.ServeHTTP(w, req)` | runs the request through the Gin router, just like the real server |

## Step 30: a router for tests

A new file, `internal/server/router_test.go`:

@@code step30/internal/server/router_test.go 34-63@@

- The router is built by the same `server.NewRouter` as the app (the provider from step 27), so every middleware is tested too.
- The database is replaced by `repository.NewMemory()` from step 6. This is what the `ProductRepository` interface is for.
- Redis is replaced by a client that always fails to connect. The cache (step 11) and the rate limit (step 18) were built to keep working when Redis is down, so the tests don't need a real Redis.
- `Upload.Dir` is set to `t.TempDir()`: a temporary folder that is deleted automatically when the test ends. That is why `newTestRouter` now takes `t`.
- `CORS.Origins` must be filled in. Without it, our first test run failed with `panic: conflict settings: all origins disabled` from `cors.New`.

## Step 30: a token for the write routes

@@code step30/internal/server/router_test.go 65-73@@

The test makes its own JWT with the same secret as the test config (`secret` is the constant `"test-secret"` at the top of the file). The `Auth` middleware can't tell it apart from a token you get by logging in. `t.Fatal` stops the test if the token can't be created.

## Step 30: a table test (1/2)

Every row of the table is one case: the request to send, then the expected status and body.

@@code step30/internal/server/router_test.go 75-109@@

Adding a new case is just adding one row.

## Step 30: a table test (2/2)

@@code step30/internal/server/router_test.go 110-130@@

- `t.Run` runs every row as a subtest with its own name.
- Every case uses a new router, so the data always starts with Kopi and Teh. The `delete ok` case doesn't affect the others.
- `t.Errorf` records a failure and keeps going, so a wrong status and a wrong body both show up.

## Step 30: a test for ErrorHandler

The second file, `internal/middleware/errors_test.go`, tests the `ErrorHandler` middleware on its own. Its small route only calls `c.Error`, exactly like our handlers:

@@code step30/internal/middleware/errors_test.go 19-47@@

The end of it (checking `w.Code` and `w.Body`) is the same as in the router test. This test guards the error mapping from steps 15, 16, and 21: sentinels, `AppError`, and timeouts.

## Step 30: testing uploads (1/2)

Uploads are tested without a server too. The `multipart/form-data` body is built with the `mime/multipart` package, the same thing curl's `-F` does:

@@code step30/internal/server/router_test.go 146-165@@

@@code step30/internal/server/router_test.go 167-181@@

The limits in the test config are small on purpose (1 KiB per file, see `newTestRouter`), so a "too large" file only needs 2 KiB. These five cases are the same ones we checked with curl in step 25.

## Step 30: testing uploads (2/2)

@@code step30/internal/server/router_test.go 182-215@@

- The response is read with `json.Unmarshal` into a small struct, because the URL holds a random name that is different every time.
- `t.Fatalf` stops that case at once. If the status is already wrong, checking the download is pointless.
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

(The per-case `=== RUN` lines and the packages without tests were removed to make it fit.) 22 cases finish in milliseconds, with no database.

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

The test names the failing case, the line, and the value it got compared with the one it expected. A good habit: run `go test ./...` before every commit. The full explanation is in [Golang Gin: Testing](#gin--testing).

**Now our API can** be checked automatically with one command, with no database and no curl.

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

The compiler refuses. So we may change anything in `internal/` at any time without fear of breaking someone else's program. Only code in the `toko` module itself uses it.

## Wrap-up: the dependency direction

Who imports whom, from `go list` on the step 30 code (project packages only):

```text
cmd/api      → config, di
di           → config, platform, repository, service, handler, server
server       → config, handler, middleware, service
handler      → service, model, apperror
middleware   → service, model, apperror, config
service      → repository, model, apperror, config
platform     → model, config
repository   → model
model, apperror, config → nothing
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

Go **does not allow imports that go in a circle**. If the repository needs something from the service, that is a sign the code is in the wrong layer. Move it to `model` (for example a sentinel error), which every layer may use.

## Wrap-up: what goes where

| Folder | Its job | Not allowed |
| --- | --- | --- |
| `handler` | read and validate input (`ShouldBind...`), call the service, send JSON, `c.Error(err)` on failure | querying the database, writing error JSON itself |
| `service` | business rules, cache, turning sentinels into `AppError` | using `gin.Context` or anything about HTTP |
| `repository` | store and load data from the database | knowing about HTTP or business rules |
| `model` | data structs, inputs, sentinel errors | importing other project packages |
| `apperror` | the `AppError` type | importing other project packages |
| `middleware` | code for many routes: logging, errors, auth, rate limit, timeout | the business rules of one feature |
| `platform` | opening connections: database, Redis, limiter, logger | routes or business rules |
| `server` | building the router and the `http.Server` | handler logic |
| `di` | wiring everything together (Wire) | any logic other than wiring |
| `config` | reading `config.yaml` and env vars | importing other project packages |

The journey of one request through these layers is covered in [Golang Gin: Request Flow & Goroutines](#gin--alur-request), its error path in [Golang Gin: Error Handling](#gin--error-handling), and other structure choices in [Golang Gin: Project Structure](#gin--struktur-proyek).

## Wrap-up: exercise, adding a category feature

How is this structure used when adding a feature? Example: **product categories**, with just two endpoints, `GET /categories` and `POST /categories`.

This is an **extra exercise**, not part of step 30. The code is in `examples/gin-dari-nol/extra-category`: a copy of step 30 plus this feature. The order goes from the bottom up, the same as the dependency direction:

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

@@code extra-category/internal/model/category.go@@

- `uniqueIndex` makes PostgreSQL reject the same category name twice.
- The `binding` rules are like `ProductInput`: the name is required, 2 to 50 characters.

## Wrap-up: categories, repository

@@code extra-category/internal/repository/category.go 12-36@@

Just like the user repository in step 19: GORM's duplicate error is translated into the `model.ErrCategoryExists` sentinel. The repository doesn't know which HTTP status fits.

## Wrap-up: categories, service

@@code extra-category/internal/service/category.go 14-36@@

The service decides the answer for the client: the sentinel becomes a 409 `AppError`, like `email_taken` in step 19. The service doesn't use Gin at all.

## Wrap-up: categories, handler

@@code extra-category/internal/handler/category.go 21-49@@

The shape is the same as `ProductHandler`: read the input, call the service, send JSON. On failure, just `c.Error(err)` and `return`. `ErrorHandler` **doesn't need to change**: it already knows validation errors, 409s, and 500s.

## Wrap-up: categories, router and table

The routes are registered in the router, with the same login middleware for `POST`:

@@diff step30/internal/server/router.go extra-category/internal/server/router.go@@

The `uploads.Register` line only changes its spacing, tidied by `gofmt`. The table is created by `AutoMigrate`:

@@diff step30/internal/platform/platform.go extra-category/internal/platform/platform.go@@

## Wrap-up: categories, Wire

@@diff step30/internal/di/wire.go extra-category/internal/di/wire.go@@

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Wire works out the order by itself. The new `wire_gen.go` has three extra lines, then `categoryHandler` is passed to `server.NewRouter`:

@@code extra-category/internal/di/wire_gen.go 49-52@@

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
| `POST` `{"name":"A"}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"min=2"},"message":"input is not valid"}}` |
| `POST` `{"name":"Minuman"}` again | 409 | `{"error":{"code":"category_exists","message":"category already exists"}}` |

What proves the structure works: without changing a single line of middleware, the new feature gets login (401), validation (400), the same error shape (409), logs with `request_id`, the rate limit, and the timeout. The list is sorted by name, and the spaces in `"  Makanan  "` are removed by the service.

## Wrap-up: from step 1 to step 30

| Topic | Step 1 | Step 30 |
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
| Image files | | upload one or many files, real content check, size limited from the start, served with `r.Static` |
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
- Fuller **uploads, downloads, and static files** (the original name in a download header, `embed.FS`): [Golang Gin: Uploads, Files & Static](#gin--file-static).
- **Health checks** (`/healthz` and `/readyz`), needed when the API is run by a load balancer, Docker, or Kubernetes: [Golang Gin: Server](#gin--server).

Want to see a fuller version? Open [Example Project: Shop API Project (Gin)](#gin-project--readme-md). Its structure is similar to the end result of these slides.
