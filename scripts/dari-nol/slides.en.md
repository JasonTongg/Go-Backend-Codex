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

@@code step01/main.go@@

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

**Now our API can** do the same with shorter code, plus logging and protection from panics.

## Step 3: product CRUD in memory (1/4)

**Problem:** `/ping` is useless for a shop. We need a product list that can be read, added to, changed, and deleted (CRUD).

For now the data lives in a **slice** in memory. The database comes in step 7.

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

@@diff step03/main.go step04/main.go n=1@@

- `RLock`/`RUnlock` for handlers that only read (`list`, `get`).
- `Lock`/`Unlock` for handlers that change data (`create`, `update`, `delete`).
- `defer` makes sure the lock is released even if the function stops halfway (for example a `return` after a 404).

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

@@code step06/internal/model/product.go@@

`ErrNotFound` is how the repository says "no such product" without knowing about HTTP. The handler later turns it into a 404.

## Step 6: the repository as an interface

@@code step06/internal/repository/product.go@@

This is the key to all of step 6. **The service only knows this interface.** In step 7 we just write a new implementation for PostgreSQL, without changing the service or the handler.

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

## Step 6: service (1/2)

@@code step06/internal/service/product.go 1-26@@

The service gets the repository through the `NewProductService` parameter instead of creating it. This pattern is called **dependency injection**, and Wire uses it in step 11.

## Step 6: service (2/2)

@@code step06/internal/service/product.go 28-46@@

The service is still thin for now: it only tidies the name and passes the call to the repository. That is fine. In step 9, the Redis cache logic goes here.

## Step 6: handler (1/4)

@@code step06/internal/handler/product.go 1-30@@

`r.Group("/products")` creates a shared prefix, so the routes inside are just `""` and `"/:id"`.

## Step 6: handler (2/4)

@@code step06/internal/handler/product.go 32-57@@

Every handler follows the same pattern: read the input, call the service, then turn the result into a response.

## Step 6: handler (3/4)

@@code step06/internal/handler/product.go 59-89@@

## Step 6: handler (4/4)

@@code step06/internal/handler/product.go 91-101@@

## Step 6: response.go

@@code step06/internal/handler/response.go 40-58@@

`fail` and `failBind` are exactly the same as in step 5. The new `failErr` is the only place that turns an error into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500. The details of a 500 only go to the log through `c.Error`, because they can contain internal information.

## Step 6: main.go and the result

@@code step06/cmd/api/main.go@@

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

@@diff step06/internal/model/product.go step07/internal/model/product.go@@

## Step 7: the GORM repository (1/3)

A new file `internal/repository/gorm.go`, a second implementation of the same interface:

@@code step07/internal/repository/gorm.go 1-30@@

`Where("name ILIKE ?", ...)`: GORM fills the `?` safely, so there is no SQL injection. `ILIKE` is PostgreSQL's case-insensitive `LIKE`.

## Step 7: the GORM repository (2/3)

@@code step07/internal/repository/gorm.go 32-43@@

`First(&p, id)` returns `gorm.ErrRecordNotFound` when nothing is found. We translate that into `model.ErrNotFound`, so the handler can still answer 404.

## Step 7: the GORM repository (3/3)

@@code step07/internal/repository/gorm.go 45-65@@

`RowsAffected == 0` means no row has that id, so we return `ErrNotFound`.

## Step 7: main.go and what didn't change

@@diff step06/cmd/api/main.go step07/cmd/api/main.go@@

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

@@code step08/config.yaml@@

## Step 8: the config package (1/2)

@@code step08/internal/config/config.go 1-24@@

The structs follow the shape of `config.yaml`: `server.addr` becomes `cfg.Server.Addr`.

## Step 8: the config package (2/2)

@@code step08/internal/config/config.go 26-42@@

`SetEnvKeyReplacer` turns dots into underscores, so the key `database.dsn` can be overridden by the env var `APP_DATABASE_DSN`.

## Step 8: main.go

@@diff step07/cmd/api/main.go step08/cmd/api/main.go n=1@@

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

@@diff step08/config.yaml step09/config.yaml@@

The full explanation of cache patterns is in [Caching Concepts](#caching--pengantar).

## Step 9: config and service (1/3)

`config.go` gets two new structs:

@@diff step08/internal/config/config.go step09/internal/config/config.go@@

The service now holds a Redis client:

@@code step09/internal/service/product.go 18-31@@

## Step 9: service (2/3)

@@code step09/internal/service/product.go 37-61@@

- `redis.Nil` is not a real error, it means "the key isn't there yet".
- If Redis is down or slow, we only log it and still fetch from the database. **A cache must never take the API down with it.**
- `Get` now also returns `hit`, so the handler can tell the client.

## Step 9: service (3/3)

@@code step09/internal/service/product.go 63-93@@

After an update or delete succeeds in the database, the cache key is deleted. The next GET is a MISS and reads the fresh data.

## Step 9: handler and main.go

The `get` handler adds an `X-Cache` header:

@@diff step08/internal/handler/product.go step09/internal/handler/product.go@@

In `main.go`, the Redis client is created and passed to the service:

@@diff step08/cmd/api/main.go step09/cmd/api/main.go@@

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

@@code step10/internal/middleware/ratelimit.go 15-38@@

Middleware is a function that runs **before** the handler. `c.Next()` passes the request on to the handler, while `c.AbortWithStatusJSON` stops it here. See also [Golang Gin: Middleware](#gin--middleware).

## Step 10: adding the middleware

`config.yaml` gets `rate.per_minute: 60`, and `config.go` gets `RateConfig`. In `main.go`:

@@diff step09/cmd/api/main.go step10/cmd/api/main.go@@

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

@@code step11/internal/platform/platform.go 16-46@@

A function that returns a second `func()` gives a **cleanup**. Wire calls every cleanup in reverse order when the app stops.

## Step 11: router

Setting up Gin moves to `internal/server/router.go`:

@@code step11/internal/server/router.go@@

It is the same as the end of step 10's `main.go`. The difference is that everything it needs now comes in through parameters.

## Step 11: wire.go

Then `internal/di/wire.go`, the list of ingredients:

@@code step11/internal/di/wire.go@@

The `//go:build wireinject` line keeps this file **out of** normal builds. Only the `wire` command reads it.

## Step 11: what wire generates

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

@@code step11/internal/di/wire_gen.go 21-47@@

Wire works out the order itself from each provider's parameter and result types. If an ingredient is missing, `wire` fails before the program ever runs. For example, if `platform.NewRedis` is left out:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:44:6)
```

## Step 11: the new main.go

@@code step11/cmd/api/main.go@@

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

@@code step12/internal/server/http.go 12-23@@

This provider is added to `wire.go`, and `InitializeRouter` is replaced by `InitializeServer`, which returns an `*http.Server`:

@@diff step11/internal/di/wire.go step12/internal/di/wire.go@@

## Step 12: graceful shutdown

@@code step12/cmd/api/main.go 17-49@@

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
