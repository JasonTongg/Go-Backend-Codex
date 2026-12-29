This chapter answers one question: **when a user calls the API, what happens from the handler down to the repository, and where do goroutines come in?** It goes slowly, and every result comes from an experiment that was actually run.

All results were measured with Fiber v2.52.9 (fasthttp v1.51.0) and Go 1.26, using a real server on `:8080` called with `curl`. The database and Redis are faked with `time.Sleep` and `select`, so the numbers are easy to read. All code snippets come from the same program.

> **Before you start:** this chapter mentions a database and Redis, but both are only faked with `time.Sleep`. You do not need to know how to use them yet. It is enough to know that a database stores data permanently, and Redis stores temporary data that is fast to read (a cache). How to use them is covered in stage 3 ([MySQL](#mysql--pengantar)) and stage 4 ([Redis](#redis--setup)).

## Why the flow matters

**What it is for:**

- writing safe handlers, without worrying that one user's data gets mixed up with another's.
- understanding why one slow query does not freeze the API for everyone.
- understanding why the usecase and the repository always take `ctx` as their first parameter, and why in Fiber we have to set its time limit ourselves.
- understanding why `c` must not be used inside `go func()`.

A **goroutine** is a lightweight "worker" in Go. One program can run many goroutines at the same time. To keep it simple, picture the API server as a restaurant:

| In the restaurant | In the API server |
| --- | --- |
| a customer comes in and orders | a user calls the API (one request) |
| one waiter serves one customer from start to finish | one goroutine serves one request from start to finish |
| the waiter waits for the food from the kitchen | the goroutine waits for the database or Redis to answer |
| while one waiter waits, the other waiters keep working | while one goroutine waits, other goroutines keep running |
| calling an extra waiter for a side job | `go func()` inside the handler |
| the order ticket that can be cancelled | `ctx` (`c.UserContext()`) |

## One request = one goroutine

**What it is for:** knowing that we **do not need to write `go`** for the API to serve many users at once. The server already does it for us.

Fiber runs on top of fasthttp. fasthttp keeps a **pool of worker goroutines**. When a connection comes in, an idle worker picks it up and runs the Fiber router. If no worker is idle, a new one is created. When it is done, the worker goes back to the pool and is reused for the next connection, like a waiter who returns to the line after serving a table.

To see this, we need the goroutine number. Go deliberately has no function for it, so we read it from the text of `runtime.Stack`:

```go
// gid reads the goroutine number. ONLY for learning, never use it in production code.
func gid() int {
	buf := make([]byte, 64)
	buf = buf[:runtime.Stack(buf, false)] // contains: "goroutine 21 [running]: ..."
	buf = bytes.TrimPrefix(buf, []byte("goroutine "))
	n, _ := strconv.Atoi(string(buf[:bytes.IndexByte(buf, ' ')]))
	return n
}
```

> `gid()` is only a learning aid. Do not use it in production code, and never write program logic that depends on goroutine numbers.

The test handler:

```go
app.Get("/hello", func(c *fiber.Ctx) error {
	fmt.Printf("user %s dilayani goroutine #%d\n", c.Query("user"), gid())
	time.Sleep(50 * time.Millisecond) // pretend to work
	return c.SendString("halo " + c.Query("user"))
})
```

Three users call at the same time:

```bash
curl "localhost:8080/hello?user=A" & curl "localhost:8080/hello?user=B" & curl "localhost:8080/hello?user=C" & wait
```

| User | Served by goroutine |
| --- | --- |
| A | #34 |
| B | #5 |
| C | #6 |

Three users, three goroutines. The numbers are not in order; what matters is that they are **different**. Two more experiments:

| Experiment | Goroutine |
| --- | --- |
| 3 more users (D, E, F), each on a new connection | #6, #5, #34 (the **same** workers reused) |
| 3 requests in a row over **one** connection (`curl` with 3 URLs at once, G, H, I) | #34, #34, #34 |

The first row shows workers being reused: users D, E, and F are served by the goroutines that served A, B, and C. The second row: one (keep-alive) connection is served by one worker, and the requests on it are handled one at a time (G finishes first, then H). So one goroutine still works on only one request at a time.

## Inside one goroutine, everything runs in order

**What it is for:** reading code from top to bottom with confidence. Middleware, handler, usecase, and repository are **not** separate goroutines. They are just ordinary functions calling each other, like one waiter who takes the order, walks to the kitchen, and then brings the food.

The test program (`gid()` is the same as above; the printed text stays in Indonesian so it matches the output):

```go
type Repository struct{}

func (Repository) Find(ctx context.Context, id string) (string, error) {
	fmt.Printf("repository  #%d  query DB id=%s\n", gid(), id)
	start := time.Now()
	select {
	case <-time.After(200 * time.Millisecond): // pretend the DB query takes 200 ms
		fmt.Printf("repository  #%d  DB selesai setelah %v\n", gid(), time.Since(start).Round(time.Millisecond))
		return "produk-" + id, nil
	case <-ctx.Done(): // request cancelled or time is up
		fmt.Printf("repository  #%d  berhenti setelah %v: %v\n", gid(), time.Since(start).Round(time.Millisecond), ctx.Err())
		return "", ctx.Err()
	}
}

type Usecase struct{ repo Repository }

func (u Usecase) Get(ctx context.Context, id string) (string, error) {
	fmt.Printf("usecase     #%d  cek Redis id=%s\n", gid(), id)
	time.Sleep(2 * time.Millisecond) // pretend Redis takes 2 ms
	if id == "2" {
		return "produk-2 (cache)", nil // cache hit, no need to go to the DB
	}
	return u.repo.Find(ctx, id)
}

func main() {
	uc := Usecase{}
	app := fiber.New()

	app.Use(func(c *fiber.Ctx) error {
		fmt.Printf("middleware  #%d  %s\n", gid(), c.Path())
		return c.Next()
	})

	getProduct := func(c *fiber.Ctx) error {
		fmt.Printf("handler     #%d  id=%s\n", gid(), c.Params("id"))
		p, err := uc.Get(c.UserContext(), c.Params("id"))
		if err != nil {
			return c.Status(504).JSON(fiber.Map{"error": err.Error()})
		}
		fmt.Printf("handler     #%d  kirim JSON id=%s\n", gid(), c.Params("id"))
		return c.JSON(fiber.Map{"product": p})
	}
	app.Get("/products/:id", getProduct)

	log.Fatal(app.Listen(":8080"))
}
```

Result of `curl localhost:8080/products/1`, server log:

```text
middleware  #34  /products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
repository  #34  DB selesai setelah 209ms
handler     #34  kirim JSON id=1
```

Every layer prints the same number: **#34**. The flow:

```anim
{
  "title": "One request in goroutine #34: from the client to the database and back",
  "layout": "flow",
  "dir": "col",
  "frame": {"label": "goroutine #34 (User A, GET /products/1)", "from": "mw", "to": "repo"},
  "nodes": [
    {"id": "client", "label": "client", "sub": "User A"},
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler"},
    {"id": "uc", "label": "usecase", "sub": "check Redis"},
    {"id": "repo", "label": "repository"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "`GET /products/1`"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "uc", "label": "`uc.Get(ctx, \"1\")`"},
    {"from": "uc", "to": "repo", "label": "`u.repo.Find(ctx, \"1\")`"},
    {"from": "repo", "to": "db", "label": "query"},
    {"from": "db", "to": "repo", "dashed": true},
    {"from": "repo", "to": "uc", "label": "`return`", "dashed": true},
    {"from": "uc", "to": "h", "label": "`return`", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "User A calls `GET /products/1`; an idle fasthttp worker goroutine, #34, picks it up and runs the Fiber router."},
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "The middleware prints the path, then `c.Next()` runs the handler."},
    {"nodes": ["h"], "edges": ["h>uc"], "token": {"edge": "h>uc", "label": "ctx"}, "text": "The handler calls `uc.Get(ctx, \"1\")` and waits for the result, just like calling an ordinary function."},
    {"nodes": ["uc"], "text": "The usecase checks Redis first (a short wait); product 1 is not in the cache, so it has to go to the database."},
    {"nodes": ["uc"], "edges": ["uc>repo"], "token": {"edge": "uc>repo", "label": "ctx"}, "text": "The usecase calls `u.repo.Find(ctx, \"1\")`, still in the same goroutine #34."},
    {"nodes": ["repo"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "query"}, "text": "The repository sends the query to the database and waits about 200 ms."},
    {"nodes": ["db"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "result"}, "text": "The database is done (in the log: `DB selesai setelah 209ms`) and the result goes back to the repository."},
    {"nodes": ["repo"], "edges": ["repo>uc"], "token": {"edge": "repo>uc", "label": "result"}, "text": "The repository returns the result to the usecase with `return`."},
    {"nodes": ["uc"], "edges": ["uc>h"], "token": {"edge": "uc>h", "label": "result"}, "text": "The usecase returns the result to the handler with `return`."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "The handler sends JSON to User A; every step above ran in the same goroutine, #34."}
  ]
}
```

| Question | Answer |
| --- | --- |
| Does the usecase have its own goroutine? | no, the handler calls it in the same goroutine |
| Does the handler wait for the repository to finish? | yes, just like calling an ordinary function |
| How does the DB result reach the handler? | through `return`: repository to usecase, usecase to handler |

## While one request waits for the database, other users are still served

**What it is for:** understanding why one slow query does not freeze the whole API. While goroutine A waits for the database, Go runs other goroutines.

Experiment: user A asks for product 1 (not in the cache, must go to the DB for 200 ms). About 5 ms later, user B asks for product 2 (in the cache).

```bash
curl localhost:8080/products/1 & sleep 0.005; curl localhost:8080/products/2 & wait
```

Server log:

```text
middleware  #34  /products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
middleware  #5  /products/2
handler     #5  id=2
usecase     #5  cek Redis id=2
handler     #5  kirim JSON id=2
repository  #34  DB selesai setelah 203ms
handler     #34  kirim JSON id=1
```

The timeline:

| Time | Goroutine #34 (User A) | Goroutine #5 (User B) |
| --- | --- | --- |
| 0 ms | comes in, checks Redis: not there | |
| about 2 ms | starts the DB query, **waiting** | |
| about 5 ms | still waiting for the DB | comes in, checks Redis: found |
| about 8 ms | still waiting for the DB | sends JSON, **done** |
| about 205 ms | DB answers, sends JSON, done | |

```anim
{
  "title": "Goroutine #34 waits for the database, goroutine #5 is still served and finishes first",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "goroutine #34", "sub": "User A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "goroutine #5", "sub": "User B"}
  ],
  "edges": [
    {"from": "a", "to": "a", "label": "check Redis: not there"},
    {"from": "a", "to": "db", "label": "query"},
    {"from": "b", "to": "b", "label": "check Redis: found"},
    {"id": "bdone", "from": "b", "to": "b", "label": "send JSON, done"},
    {"from": "db", "to": "a", "label": "result", "dashed": true},
    {"id": "adone", "from": "a", "to": "a", "label": "send JSON, done"}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["a>a"], "text": "0 ms: User A comes in on goroutine #34 and checks Redis; product 1 is not there."},
    {"nodes": ["a", "db"], "edges": ["a>db"], "token": {"edge": "a>db", "label": "query"}, "text": "About 2 ms: #34 starts the DB query, then waits."},
    {"nodes": ["b"], "edges": ["b>b"], "text": "About 5 ms: #34 is still waiting for the DB; User B comes in on goroutine #5 and checks Redis: product 2 is found."},
    {"nodes": ["b"], "edges": ["bdone"], "text": "About 8 ms: #5 sends JSON and is done, even though #34 is still waiting for the DB."},
    {"nodes": ["db", "a"], "edges": ["db>a"], "token": {"edge": "db>a", "label": "result"}, "text": "About 205 ms: the DB answers #34."},
    {"nodes": ["a"], "edges": ["adone"], "text": "#34 sends JSON and is done; B did not wait for A."}
  ]
}
```

The time each client sees (`curl -w '%{time_total}'`):

| User | Data from | Total time |
| --- | --- | --- |
| A | database | about 200 ms |
| B | cache | about 3 ms |

B does not wait for A. Second experiment: three users ask for product 1 at the same time, so all three must go to the DB.

| User | Total time |
| --- | --- |
| A | about 200 ms |
| B | about 200 ms |
| C | about 200 ms |

The server log shows three goroutines (#34, #5, #6) waiting for the DB at the same time. If the server served them one by one, the third user would wait 600 ms. Because each user has their own goroutine, all of them finish in about 200 ms.

This is no excuse to leave a query slow. A waiting goroutine stays busy until the query is done. How to stop it is covered in the `ctx` section below.

## `go func()` = calling an extra waiter

**What it is for:** side jobs the user does not need to wait for, such as sending a confirmation email or writing an audit log.

The request goroutine is provided by the server. `go func()` is an **extra** goroutine we create ourselves:

```go
app.Get("/checkout", func(c *fiber.Ctx) error {
	email := utils.CopyString(c.Query("email")) // take and copy it while still in the handler
	fmt.Printf("handler     #%d  simpan order\n", gid())

	go func() { // extra goroutine
		fmt.Printf("go func()   #%d  mulai kirim email\n", gid())
		time.Sleep(100 * time.Millisecond) // pretend to send an email
		fmt.Printf("go func()   #%d  email terkirim ke %s\n", gid(), email)
	}()

	fmt.Printf("handler     #%d  selesai (return)\n", gid())
	return c.Status(202).JSON(fiber.Map{"status": "diterima"})
})
```

Result of `curl "localhost:8080/checkout?email=a@x.com"`, server log:

```text
handler     #34  simpan order
handler     #34  selesai (return)
go func()   #36  mulai kirim email
go func()   #36  email terkirim ke a@x.com
```

| Measured | Result |
| --- | --- |
| client receives `202 {"status":"diterima"}` | about 1 ms |
| goroutine number of `go func()` | #36, different from the request goroutine (#34) |
| email sent | about 100 ms later, **after** the handler has finished and the client already has its answer |

The extra waiter keeps working even though the main waiter is done. The main waiter (#34) has already gone back to the pool and can serve other requests. That is why, inside `go func()`:

| Do not use | Use |
| --- | --- |
| `c`, because once the handler finishes `c` is used by another request | a plain variable taken before `go` |
| strings from `c.Query`, `c.Params`, `c.Get` as they are, because the next request can overwrite them | a copy: `utils.CopyString(...)` (like `email`) |
| a `c.UserContext()` that a timeout middleware set up, because it is cancelled as soon as the handler finishes | `context.WithoutCancel(...)` then `context.WithTimeout` |
| `recover.New()` as protection, because it only guards the request goroutine | your own `defer recover()` |

Details and experiments are in [Context, Goroutines & Timeouts](#fiber--context).

## Why `ctx` is passed through every layer

**What it is for:** stopping work that no longer has a purpose. If a query takes too long, the database query stops too and the worker goroutine is quickly free for other users.

In the restaurant, the waiter carries the order ticket all the way to the kitchen. If the order is crossed out, the kitchen stops cooking. If the ticket never reaches the kitchen, the kitchen does not know and keeps cooking.

In code, `ctx` is taken in the handler (`c.UserContext()`), passed to the usecase, then to the repository. The repository checks it through `ctx.Done()`:

```go
select {
case <-time.After(200 * time.Millisecond): // pretend the DB query takes 200 ms
	return "produk-" + id, nil
case <-ctx.Done(): // request cancelled or time is up
	return "", ctx.Err()
}
```

In real code, the library does this check for you, as long as you pass `ctx`: `db.WithContext(ctx)` in GORM, `rdb.Get(ctx, key)` in go-redis.

### In Fiber, a client leaving cancels nothing

By default `c.UserContext()` is `context.Background()`, which is never cancelled. Experiment: `curl -m 0.05 localhost:8080/products/1`, so the client gives up after 50 ms. Server log:

```text
middleware  #34  /products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
repository  #34  DB selesai setelah 202ms
handler     #34  kirim JSON id=1
```

| Side | Result |
| --- | --- |
| client (`curl`) | exits with code 28 (timeout) after 50 ms |
| repository | keeps waiting for the DB until it is done (202 ms) |
| handler | still sends JSON, though nobody is there to receive it |

So in Fiber, we have to create the "cancelled" signal ourselves, with a **time limit**.

### Setting your own time limit

This middleware creates a context with a time limit and installs it with `c.SetUserContext`. The handler, usecase, and repository do not change, because they already pass `c.UserContext()` along:

```go
func Timeout(d time.Duration) fiber.Handler {
	return func(c *fiber.Ctx) error {
		ctx, cancel := context.WithTimeout(c.UserContext(), d)
		defer cancel()
		c.SetUserContext(ctx)
		return c.Next()
	}
}

app.Get("/t/products/:id", Timeout(100*time.Millisecond), getProduct)
```

The same experiment against `/t/products/1` (the client gives up after 50 ms). Server log:

```text
middleware  #34  /t/products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
repository  #34  berhenti setelah 98ms: context deadline exceeded
```

| Experiment | Result |
| --- | --- |
| `/products/1`, client leaves after 50 ms | the repository runs fully, 202 ms |
| `/t/products/1`, client leaves after 50 ms | the repository stops after 98 ms, `context deadline exceeded` |
| `/t/products/1`, client waits | `504 {"error":"context deadline exceeded"}` after about 100 ms |

The repository stops at 98 ms, not 100 ms, because the clock starts in the middleware and 2 ms were already spent checking Redis. Note the second row too: the repository stops because **its time limit ran out**, not because the client left.

The cancellation flow:

```anim
{
  "title": "The time-limit flow: a 100 ms ctx from the middleware to the repository, then 504",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "mw", "label": "Timeout middleware", "sub": "100 ms limit"},
    {"id": "h", "label": "handler"},
    {"id": "uc", "label": "usecase"},
    {"id": "repo", "label": "repository"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.SetUserContext(ctx)`"},
    {"from": "h", "to": "uc", "label": "the same ctx"},
    {"from": "uc", "to": "repo", "label": "the same ctx"},
    {"from": "repo", "to": "uc", "label": "err", "dashed": true},
    {"from": "uc", "to": "h", "label": "err", "dashed": true}
  ],
  "steps": [
    {"nodes": ["mw"], "text": "The `Timeout` middleware creates a `ctx` with a 100 ms limit and sets it with `c.SetUserContext(ctx)`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "The handler takes it through `c.UserContext()`; the handler, usecase, and repository need no changes."},
    {"nodes": ["uc"], "edges": ["h>uc"], "token": {"edge": "h>uc", "label": "ctx"}, "text": "The handler passes the same `ctx` to the usecase."},
    {"nodes": ["repo"], "edges": ["uc>repo"], "token": {"edge": "uc>repo", "label": "ctx"}, "text": "The usecase passes it to the repository, which waits for the DB while checking `ctx.Done()`."},
    {"nodes": ["repo"], "text": "100 ms pass: `ctx.Done()` is closed, and the repository stops after 98 ms with `context deadline exceeded`."},
    {"nodes": ["uc"], "edges": ["repo>uc"], "token": {"edge": "repo>uc", "label": "err"}, "text": "The repository returns that error to the usecase."},
    {"nodes": ["h"], "edges": ["uc>h"], "token": {"edge": "uc>h", "label": "err"}, "text": "The usecase returns it to the handler."},
    {"nodes": ["h"], "text": "The handler replies `504 {\"error\":\"context deadline exceeded\"}`, about 100 ms after the request came in."}
  ]
}
```

There are two conditions: every layer passes on **the same `ctx`**, and the slow calls actually use it. A function that uses `time.Sleep` or a query without a context does not stop. Details are in [Context, Goroutines & Timeouts](#fiber--context).

## Summary

| Question | Answer |
| --- | --- |
| Who provides the goroutine for a request? | fasthttp (underneath Fiber), automatically, from a pool of reused worker goroutines |
| How many goroutines for one request? | one, from the middleware until the response is sent |
| Are handler, usecase, and repository separate goroutines? | no, they are ordinary functions called in the same goroutine |
| Does a slow DB make other users wait? | no, other goroutines keep running (B finished in about 3 ms while A waited 200 ms for the DB) |
| What is `go func()` for? | side jobs the client does not wait for; it keeps running after the request ends |
| What is `ctx` for? | carrying the time limit down to the repository so the query stops too |
| Does a client leaving cancel `ctx`? | not in Fiber; set your own time limit with `context.WithTimeout` + `c.SetUserContext` |

Next: [Context, Goroutines & Timeouts](#fiber--context) covers the three kinds of context in Fiber, per-request time limits, and how to use `go func()` safely.
