Gin has two "contexts" that are easy to mix up: `*gin.Context` (the variable `c`) and the request's `context.Context` (`c.Request.Context()`). They have different jobs. This chapter explains when to use which, how to cancel work when the client leaves, how to give each request a time limit, and how to use goroutines without data getting mixed up.

All results were measured with Gin v1.12.0. Tables and output come from `httptest`, except for experiments with a real server or database, which are marked.

> **Before you start:** some examples in this chapter use GORM, a Go library for running database queries. You do not need to know GORM yet. It is enough to know one thing: `db.WithContext(ctx)` passes `ctx` to the query, so the query also stops when time runs out. Redis is also mentioned as another call that can be slow. GORM is covered in stage 3 ([GORM](#gorm--ringkasan)), Redis in stage 4 ([Redis](#redis--setup)).

## `c` and `c.Request.Context()`

**What it is for:** calling a database, an HTTP client, or Redis so the query also stops when the client has closed the connection or time is up, instead of running on for nothing.

| | `c` (`*gin.Context`) | `c.Request.Context()` (`context.Context`) |
| --- | --- | --- |
| Owned by | Gin; one object per request that is **reused** for the next request | standard Go (package `context`); created by `net/http` for each request |
| Job | the handler's toolkit: read input, send the response, control the middleware flow, keep values between middleware | the signal "this request is still wanted, or already cancelled", plus a time limit |
| Typical use | `c.Param`, `c.Query`, `c.ShouldBindJSON`, `c.JSON`, `c.Set`/`c.Get`, `c.Next`, `c.Abort` | passed to services, the DB, Redis, HTTP calls: `db.WithContext(ctx)`, `rdb.Get(ctx, key)`, `http.NewRequestWithContext(ctx, ...)` |
| Used in layer | only handlers and middleware | passed down to the lower layers (service, repository, client) |
| When it is cancelled | never, with the default settings (`c.Done()` is always `nil`, see below) | automatically when the client disconnects or the handler returns, or when a timeout you set runs out |
| Safe in a goroutine | no, the object is reused by another request (use `c.Copy()`) | yes, but it is cancelled as soon as the request ends |
| How to get it | the handler parameter: `func(c *gin.Context)` | `ctx := c.Request.Context()` |

The rule: **functions in the lower layers (repository, service, client) take a `context.Context`, not a `*gin.Context`.** The handler that calls them:

```go
func (h *Handler) Get(c *gin.Context) {
	user, err := h.service.Find(c.Request.Context(), c.Param("id"))
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, user)
}
```

This way the service does not depend on Gin and is easy to test.

**Client leaves = context cancelled.** Experiment with a real server: a client calls `/slow` (the handler waits 2 seconds) and cancels the request after 100 ms.

| Side | What happens |
| --- | --- |
| Client | `context deadline exceeded` |
| Server (handler) | `c.Request.Context().Done()` closes, `Err()` = `context canceled` |

A handler that uses `select` on `ctx.Done()` (or calls a function that does) stops right away.

**`c.Done()` and `c.Err()` are useless by default.** `*gin.Context` does satisfy the `context.Context` interface, but as long as `ContextWithFallback` is `false` (the default), `c.Done()` returns `nil` and `c.Err()` is always `nil`, even when the request context has been cancelled:

| Expression | `ContextWithFallback = false` (default) | `ContextWithFallback = true` |
| --- | --- | --- |
| `c.Done() == nil` | `true` | `false` |
| `c.Err()` (context already cancelled) | `nil` | `context canceled` |
| `c.Request.Context().Err()` | `context canceled` | `context canceled` |

This means `db.QueryContext(c, ...)` with `c` passed directly **will never be cancelled** with the default settings. There are two safe ways: always pass `c.Request.Context()`, or enable the fallback at program start with `router.ContextWithFallback = true`. The first is clearer to read and does not depend on a setting.

## A time limit per request

**What it is for:** stopping one slow query from holding a goroutine and a database connection forever. It is better to answer `504` after 3 seconds than to make the client wait a minute.

### How it works: a stopwatch passed along

As soon as a request comes in, the middleware gives it a **stopwatch** that counts down, for example 2 seconds. In Go, this stopwatch is a `context.Context` with a time limit. The stopwatch is **passed from hand to hand** until it reaches the part that waits:

```anim
{
  "title": "The stopwatch (a ctx with a time limit) is passed from the Timeout middleware to the database",
  "layout": "flow",
  "nodes": [
    {"id": "mw", "label": "middleware Timeout", "sub": "starts stopwatch"},
    {"id": "h", "label": "handler", "sub": "passes"},
    {"id": "svc", "label": "service", "sub": "passes"},
    {"id": "repo", "label": "repository", "sub": "passes"},
    {"id": "db", "label": "database (GORM)", "sub": "waits while watching the stopwatch"}
  ],
  "edges": [
    {"from": "mw", "to": "h"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "db"}
  ],
  "steps": [
    {"nodes": ["mw"], "text": "The request comes in; the Timeout middleware creates a stopwatch, a `ctx` with a time limit (for example 2 seconds)."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "The middleware attaches the stopwatch to the request and calls `c.Next()`; the handler gets it from `c.Request.Context()`."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "ctx"}, "text": "The handler passes the same stopwatch to the service."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "ctx"}, "text": "The service passes it on to the repository."},
    {"nodes": ["db"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "ctx"}, "text": "The repository hands it to GORM with `WithContext(ctx)`."},
    {"nodes": ["db"], "text": "GORM waits for the database while it keeps watching the stopwatch."},
    {"nodes": ["db"], "text": "As soon as time runs out, GORM stops waiting and returns an error that wraps `context.DeadlineExceeded`."}
  ]
}
```

The part that waits the longest is usually the database. While waiting, GORM keeps watching the stopwatch. As soon as time runs out, GORM **stops waiting** and returns an error that wraps `context.DeadlineExceeded` ("time ran out").

"Per request" means every request has its own stopwatch. A slow request A does not affect request B's stopwatch.

| Line in the middleware | Meaning |
| --- | --- |
| `ctx, cancel := context.WithTimeout(c.Request.Context(), d)` | create a new stopwatch that runs out after `d`. It returns two things: `ctx` (the stopwatch) and `cancel` (the button that turns it off) |
| `defer cancel()` | when the request is done, turn the stopwatch off. If you forget, the timer stays alive until it runs out and wastes memory |
| `c.Request = c.Request.WithContext(ctx)` | attach the stopwatch to the request. From now on `c.Request.Context()` returns this stopwatch |
| `c.Next()` | continue to the handler, which runs carrying the stopwatch |

An example with a 2-second limit and a query that needs 5 seconds:

| Time | What happens |
| --- | --- |
| 0 s | the `GET /products` request arrives, the middleware creates a 2-second stopwatch |
| 0 s | handler → service → repository, the stopwatch keeps being passed along |
| 0 s | GORM sends the query, then waits for the answer while watching the stopwatch |
| 2 s | the stopwatch runs out, GORM stops waiting and returns a `DeadlineExceeded` error |
| 2 s | the error goes up to the handler and is answered with **504 Gateway Timeout** |
| 2 s | the request ends, `defer cancel()` turns the stopwatch off |

The user gets an answer at second 2, not at second 5 or never.

### Full example

The correct way is to put a deadline on the request context, and then **let the slow code check it**:

```go
package main

import (
	"context"
	"errors"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
)

func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // required: release the timer
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}

// slowQuery imitates work that respects the context (like db.QueryContext).
func slowQuery(ctx context.Context, d time.Duration) (string, error) {
	select {
	case <-time.After(d):
		return "selesai", nil
	case <-ctx.Done():
		return "", ctx.Err()
	}
}

func main() {
	router := gin.New()
	router.Use(Timeout(50 * time.Millisecond))

	router.GET("/slow", func(c *gin.Context) {
		v, err := slowQuery(c.Request.Context(), 500*time.Millisecond)
		switch {
		case errors.Is(err, context.DeadlineExceeded):
			c.JSON(http.StatusGatewayTimeout, gin.H{"error": "timeout"})
			return
		case errors.Is(err, context.Canceled):
			c.Abort() // the client is gone, nobody reads the response
			return
		case err != nil:
			c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
			return
		}
		c.JSON(http.StatusOK, gin.H{"result": v})
	})
	router.Run(":8080")
}
```

Results (`slowQuery` with different durations):

| Request | Work time | Status | Body | Total time |
| --- | --- | --- | --- | --- |
| `GET /fast` (10 ms) | 10 ms | 200 | `{"result":"selesai"}` | about 10 ms |
| `GET /slow` (500 ms) | 500 ms | 504 | `{"error":"timeout"}` | about 50 ms |
| `GET /slow`, client leaves after 20 ms | | (nobody receives it) | | about 20 ms |

The slow request stops at 50 ms, not 500 ms, because `slowQuery` also stops when `ctx.Done()` closes. Tell the two errors apart: `DeadlineExceeded` means time ran out (answer `504`), `Canceled` means the client left (just stop).

**A time limit only cuts off work that listens.** A handler that does not check the context will not be stopped. Experiment: a 20 ms timeout, and a handler that uses `time.Sleep(100 * time.Millisecond)` without checking the context.

| What was measured | Result |
| --- | --- |
| Total time | about 100 ms |
| Status | 200, body `{"ok":true}` |
| `c.Request.Context().Err()` at the end of the handler | `context deadline exceeded` |

So a timeout middleware cannot "kill" a handler. It only marks the context. Every slow call (database, HTTP, Redis) must use the `...Context` version and pass `c.Request.Context()`.

**Why not wrap the handler in a goroutine and a `select`?** A common recipe found online runs the handler in another goroutine and answers `504` from the main goroutine when time runs out. That is dangerous in Gin: the `*gin.Context` is used from two goroutines at once, the handler keeps running and writes to a response that is already finished, and the `Context` is returned to the pool while the other goroutine is still using it. The pattern above (deadline on the context, slow code that respects it) has none of these problems.

If only some routes need a different time limit (for example uploads need longer), attach `Timeout(...)` to that group or route, not globally.

### Handling the timeout error in a layered project

The example above answers `504` directly in the handler. In a project with handler, service, and repository layers (like step 21 in the [Building an Online Shop API](#dari-nol--slides) slides), the error **travels up** to the one place that answers:

```anim
{
  "title": "The timeout error travels up from GORM to the ErrorHandler, which answers 504",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "gorm", "label": "GORM", "sub": "stopwatch runs out → error"},
    {"id": "repo", "label": "repository", "sub": "just return err"},
    {"id": "svc", "label": "service", "sub": "just return err"},
    {"id": "h", "label": "handler", "sub": "`c.Error(err); return`"},
    {"id": "eh", "label": "ErrorHandler", "sub": "`errors.Is(err, context.DeadlineExceeded)`"},
    {"id": "client", "label": "client", "sub": "gets 504"}
  ],
  "edges": [
    {"from": "gorm", "to": "repo", "label": "`return err`"},
    {"from": "repo", "to": "svc", "label": "`return err`"},
    {"from": "svc", "to": "h", "label": "`return err`"},
    {"from": "h", "to": "eh", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "client", "label": "504"}
  ],
  "steps": [
    {"nodes": ["gorm"], "text": "The stopwatch runs out: GORM stops waiting and creates an error that wraps `context.DeadlineExceeded`."},
    {"nodes": ["repo"], "edges": ["gorm>repo"], "token": {"edge": "gorm>repo", "label": "err"}, "text": "GORM returns that error to the repository."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "The repository checks nothing and just does `return err` to the service."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "err"}, "text": "The service also just does `return err` to the handler."},
    {"nodes": ["h"], "edges": ["h>eh"], "token": {"edge": "h>eh", "label": "err"}, "text": "The handler does not write the 504 itself; it records the error with `c.Error(err)` and returns."},
    {"nodes": ["eh"], "text": "The ErrorHandler spots the timeout with `errors.Is(err, context.DeadlineExceeded)`, because GORM wraps the error."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "504"}, "text": "The ErrorHandler answers `504 Gateway Timeout`, so the user gets an answer as soon as the time limit is up."}
  ]
}
```

**1. The repository and service only pass it on.** `WithContext(ctx)` makes GORM watch the stopwatch too. When time runs out, `err` already holds the timeout error, so there is nothing to check here:

```go
func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}
```

**2. The handler records it, then `return`s.** The handler does not write `504` itself. That way every error has the same shape and no handler can forget:

```go
out, err := h.svc.List(c.Request.Context(), q)
if err != nil {
	c.Error(err) // ErrorHandler answers
	return
}
c.JSON(http.StatusOK, out)
```

**3. ErrorHandler picks the answer.** One branch in the error middleware's `switch` (see [Error Handling](#gin--error-handling)) recognizes the timeout:

```go
case errors.Is(last.Err, model.ErrNotFound):
	writeError(c, http.StatusNotFound, "not_found", "product not found")
case errors.Is(last.Err, context.DeadlineExceeded): // time limit ran out
	writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
default:
	log.Error("request failed", "error", last.Err) // details only go to the log
	writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
```

**Why `errors.Is` and not `==`?** GORM does not return `context.DeadlineExceeded` as it is; it wraps it with extra information.

| Check | Result for a wrapped error |
| --- | --- |
| `err == context.DeadlineExceeded` | `false`, it only looks at the outer wrapper |
| `errors.Is(err, context.DeadlineExceeded)` | `true`, it opens the wrappers one by one until it finds it |

Results with a real PostgreSQL (2-second limit, the `products` table locked from `psql`):

| Event | Status | Time | Body |
| --- | --- | --- | --- |
| `GET /products` while the table is locked | 504 | 2.00 s | `{"error":{"code":"timeout","message":"server took too long to respond"}}` |
| `GET /products` after the lock is released | 200 | 4.7 ms | the product list |

Without the Timeout middleware, the same request gets no answer at all: curl gives up after 6 seconds with status `000`.

How to test it without a database: create an error wrapped with `%w`, just like GORM does, and check that the answer is `504`. One row in the `ErrorHandler` test table:

```go
{"timeout",
	fmt.Errorf("query: %w", context.DeadlineExceeded), 504,
	`{"error":{"code":"timeout","message":"server took too long to respond"}}`},
```

The result is `--- PASS: TestErrorHandler/timeout`.

## Passing values through the context

**What it is for:** carrying request data (the logged-in user, the request ID) down to lower layers that only accept a `context.Context`, for example to log it in a repository.

There are two places to store a value, and they differ:

| | `c.Set(key, v)` | `context.WithValue` on `c.Request` |
| --- | --- | --- |
| Read with | `c.Get`, `c.GetString`, `c.MustGet` | `c.Request.Context().Value(key)` |
| Visible to a service that only receives a `context.Context` | no | yes |
| Key type | usually `string` | your own type (recommended) |

```go
type ctxKey string

const userKey ctxKey = "user"

func WithUser() gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx := context.WithValue(c.Request.Context(), userKey, "jason")
		c.Request = c.Request.WithContext(ctx)
		c.Set("user", "jason") // for code that holds the *gin.Context
		c.Next()
	}
}
```

Results of reading in the handler:

| Expression | Result (default) | Result with `ContextWithFallback = true` |
| --- | --- | --- |
| `c.Request.Context().Value(userKey)` | `jason` | `jason` |
| `c.Value("user")` (string key, from `c.Set`) | `jason` | `jason` |
| `c.Value(userKey)` (key from `WithValue`) | `nil` | `jason` |

Use your own key type (`ctxKey`), not a plain `string`, so it does not collide with other packages. Store only per-request data in the context; do not store dependencies (database, logger) there.

## Goroutines: `c.Copy()` is required

**What it is for:** side jobs inside a handler, for example writing an audit log or sending a notification, without making the client wait.

Gin **reuses** the `*gin.Context` object for the next request (through a `sync.Pool`). As soon as the handler finishes, `c` goes back to the pool and is filled with another request's data. A goroutine still holding `c` will read data that belongs to the wrong request.

```go
router.GET("/bad", func(c *gin.Context) {
	go func() {
		time.Sleep(50 * time.Millisecond)
		log.Println("id =", c.Query("id"), "path =", c.Request.URL.Path) // WRONG: c is already used by another request
	}()
	c.String(200, "ok")
})
```

Experiment: `GET /bad?id=1` and then right away `GET /other?id=2` (the `/other` handler takes longer). The goroutine of the first request prints:

```text
[bad] goroutine membaca id = 2 path = /other
```

The first request read `id=2` and the path `/other`, even though it was called with `id=1` on `/bad`. This bug appears randomly: it depends on timing and on the contents of the pool, so it can look correct in a test (the same experiment with `-race` printed `id = 1`, because that mode often drops objects from the pool) and then be wrong in production. The fix:

```go
router.GET("/good", func(c *gin.Context) {
	cp := c.Copy() // a copy that is safe to use outside the request
	go func() {
		time.Sleep(50 * time.Millisecond)
		log.Println("id =", cp.Query("id"), "path =", cp.Request.URL.Path, "route =", cp.FullPath())
	}()
	c.String(200, "ok")
})
```

```text
[good] goroutine membaca id = 1 path = /good fullpath = /good
```

Things to know about `c.Copy()`:

- The copy carries the request, params, and the contents of `c.Keys` **at the moment it is called**. A later `c.Set` is not included (experiment: the copy reads `v`, the original is already `baru`).
- The copy is **read-only** in practice. Writing a response through the copy (`cp.JSON(...)`) fails with a nil pointer panic, because the original response writer is not carried over.
- `cp.IsAborted()` is always `true`, so a copy never runs the next handlers.
- The cleaner way: do not carry `c` at all. Take the values you need into plain variables before `go`:

```go
router.POST("/orders", func(c *gin.Context) {
	reqID := c.GetString("request_id")
	email := c.PostForm("email")
	go sendReceipt(reqID, email) // only strings, no *gin.Context
	c.Status(http.StatusAccepted)
})
```

`func sendReceipt(reqID, email string)` is easy to test and does not depend on Gin. Use `c.Copy()` only when the code in the goroutine really needs a `*gin.Context` (for example it calls a function that takes one).

### Why is `c.String` in the handler safe, but `c` in a goroutine is not?

The problem is not a particular method (`Query`, `String`, `JSON`, and so on). The problem is **when** the line runs. In the `/bad` example:

| Line | When it runs | Does `c` still belong to this request? |
| --- | --- | --- |
| `c.String(200, "ok")` | now, before the handler finishes | yes |
| `c.Query("id")` inside `go func()` | 50 ms later, after the handler has finished | not necessarily, another request may already be using it |

The timeline:

```anim
{
  "title": "Why c inside go func() reads another request's data",
  "layout": "sequence",
  "nodes": [
    {"id": "r1", "label": "request 1", "sub": "`/bad?id=1`"},
    {"id": "c", "label": "`c`", "sub": "object from the pool"},
    {"id": "g", "label": "goroutine"},
    {"id": "r2", "label": "request 2", "sub": "`?id=2`"}
  ],
  "edges": [
    {"from": "c", "to": "r1", "label": "Gin hands out c"},
    {"from": "r1", "to": "g", "label": "`go func()`"},
    {"from": "r1", "to": "c", "label": "`c.String(200, \"ok\")`"},
    {"id": "back", "from": "r1", "to": "c", "label": "done: c back to the pool", "dashed": true},
    {"id": "reuse", "from": "c", "to": "r2", "label": "the same c object"},
    {"from": "g", "to": "c", "label": "`c.Query(\"id\")`"},
    {"id": "read", "from": "c", "to": "g", "label": "`\"2\"`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1", "c"], "edges": ["c>r1"], "token": {"edge": "c>r1", "label": "c"}, "text": "0 ms: request `/bad?id=1` arrives, Gin hands out `c`."},
    {"nodes": ["g"], "edges": ["r1>g"], "token": {"edge": "r1>g", "label": "go"}, "text": "0 ms: the goroutine is created, but its body has not run yet (it sleeps 50 ms)."},
    {"nodes": ["r1"], "edges": ["r1>c"], "text": "0 ms: `c.String(200, \"ok\")` runs; `c` still belongs to this request."},
    {"nodes": ["c"], "edges": ["back"], "token": {"edge": "back", "label": "c"}, "text": "0 ms: the handler finishes, Gin takes `c` back into the pool."},
    {"nodes": ["r2"], "edges": ["reuse"], "token": {"edge": "reuse", "label": "c"}, "text": "10 ms: another request `?id=2` arrives, Gin hands out the same `c` object with new contents."},
    {"nodes": ["g"], "edges": ["g>c"], "token": {"edge": "g>c", "label": "Query"}, "text": "50 ms: the goroutine wakes up and calls `c.Query(\"id\")`."},
    {"nodes": ["g"], "edges": ["read"], "token": {"edge": "read", "label": "2"}, "text": "The result is `2`, from the other request; `c.Copy()` is like taking a photo of `c` before it is taken back."}
  ]
}
```

Think of `c` as a tray in a restaurant. As soon as you are done, the tray is used for the next customer. A friend who looks at the tray later sees someone else's order. `c.Copy()` is like taking a photo of the tray before it is taken away.

The rule applies to **every** method of `c`. The reverse of the example above is also true: `c.Query` directly in the handler is safe, and `c.String` inside `go func()` is the problem.

> While you are still inside the handler (before `return`), use `c` freely. Inside `go func()`, do not use `c`.

### If not `c`, then what?

| The goroutine needs | Use |
| --- | --- |
| request data (id, email, user ID) | **plain variables** taken before `go`, the recommended way |
| a function whose parameter is `*gin.Context` | `cp := c.Copy()`, read-only |
| a `ctx` for the database, Redis, or an HTTP client | a new context: `context.WithoutCancel(c.Request.Context())` or `context.Background()`, plus `context.WithTimeout`. Do not use `c.Request.Context()` directly, because it is canceled as soon as the request ends (see the next section) |
| sending a response to the client | **not possible**. The response must be sent in the handler, not in the goroutine |

An example that combines all of them: data is taken into variables, the response is sent in the handler, and the goroutine uses a new context to store a cache entry in Redis:

```go
router.GET("/products/:id", func(c *gin.Context) {
	id := c.Param("id")            // 1. take the data while still in the handler
	product := findProduct(id)
	data, _ := json.Marshal(product) // stored as JSON

	c.JSON(http.StatusOK, product) // 2. the response is sent in the handler

	go func() {                    // 3. the goroutine only uses plain variables
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		defer cancel()
		rdb.Set(ctx, "product:"+id, data, 10*time.Minute)
	}()
})
```

## Work after the response

**What it is for:** answering the client as soon as possible, then doing the heavy work in the background. For example, a user checks out: the order is saved, and then the server has to send a confirmation email that takes about 2 seconds.

| Approach | What the user feels |
| --- | --- |
| send the email first, then reply | waits 2 seconds |
| reply first, send the email in a goroutine | gets an answer right away |

For the second approach, the handler replies `202 Accepted` ("request received, being processed"), and the heavy work runs in a goroutine.

### The problem: the request context dies too

`sendEmail` needs a `ctx` to call an email API or a database. If the goroutine uses `c.Request.Context()`, the work fails:

```go
router.POST("/bad", func(c *gin.Context) {
	ctx := c.Request.Context()
	c.JSON(http.StatusAccepted, gin.H{"status": "accepted"})
	go func() {
		time.Sleep(5 * time.Millisecond)
		sendEmail(ctx, "...") // ❌ ctx is already canceled
	}()
})
```

The request context is **canceled as soon as the handler finishes**, even if the client cancels nothing:

```anim
{
  "title": "The request context dies as soon as the handler finishes",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler", "sub": "`/bad`"},
    {"id": "g", "label": "goroutine"}
  ],
  "edges": [
    {"from": "h", "to": "client", "label": "`202`"},
    {"from": "h", "to": "g", "label": "`go func()` + request ctx"},
    {"from": "h", "to": "h", "label": "done: ctx canceled"},
    {"from": "g", "to": "g", "label": "`ctx.Err(): context canceled`"}
  ],
  "steps": [
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "202"}, "text": "0 ms: the handler replies `202`."},
    {"nodes": ["g"], "edges": ["h>g"], "token": {"edge": "h>g", "label": "ctx"}, "text": "The goroutine starts with `ctx := c.Request.Context()`; its body only runs 5 ms later."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "0 ms: the handler finishes, and the request context is canceled, even though the client canceled nothing."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "5 ms: the goroutine starts working, but `ctx.Err()` is already `context canceled`, so a database or HTTP call fails right away."}
  ]
}
```

An experiment with a real server (`httptest.NewServer`) printed `ctx.Err() = context canceled` in the goroutine 5 ms after the client received the response.

### The fix: `context.WithoutCancel` + your own time limit

Go 1.21 provides `context.WithoutCancel`: a new context that is **not canceled** when the request ends.

```go
router.POST("/orders", func(c *gin.Context) {
	reqID := c.GetString("request_id")                   // 1. take the data
	parent := context.WithoutCancel(c.Request.Context()) // 2. a ctx that is not canceled

	c.JSON(http.StatusAccepted, gin.H{"status": "accepted"}) // 3. reply to the client

	go func() {
		ctx, cancel := context.WithTimeout(parent, 2*time.Second) // 4. our own time limit
		defer cancel()
		sendEmail(ctx, reqID)
	}()
})
```

| Step | Why |
| --- | --- |
| 1. `reqID` is taken in the handler | do not use `c` inside `go func()` (see the goroutine section above) |
| 2. `WithoutCancel` is created in the handler | same reason, since `c.Request` lives inside `c`. This new context is not canceled |
| 3. reply to the client | the user gets an answer right away |
| 4. `WithTimeout` in the goroutine | so the work does not hang forever if the email server is slow |

```anim
{
  "title": "Work after the response with WithoutCancel and its own time limit",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler", "sub": "`/orders`"},
    {"id": "g", "label": "goroutine"},
    {"id": "api", "label": "email API"}
  ],
  "edges": [
    {"from": "h", "to": "h", "label": "`WithoutCancel(...)`"},
    {"from": "h", "to": "client", "label": "`202`"},
    {"from": "h", "to": "g", "label": "`go func()` + parent"},
    {"id": "done", "from": "h", "to": "h", "label": "done: request ctx canceled"},
    {"from": "g", "to": "g", "label": "`WithTimeout(parent, ...)`"},
    {"from": "g", "to": "api", "label": "`sendEmail(ctx, reqID)`"}
  ],
  "steps": [
    {"nodes": ["h"], "edges": ["h>h"], "text": "1-2. In the handler: take `reqID`, then make `parent := context.WithoutCancel(c.Request.Context())`, a context that is not canceled with the request."},
    {"nodes": ["client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "202"}, "text": "3. The handler replies `202`, so the user gets an answer right away."},
    {"nodes": ["g"], "edges": ["h>g"], "token": {"edge": "h>g", "label": "parent"}, "text": "The goroutine only carries `parent` and `reqID`, not `c`."},
    {"nodes": ["h"], "edges": ["done"], "text": "The handler finishes and the request context is canceled, but `parent` is not."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "4. The goroutine sets its own time limit with `context.WithTimeout`, so the work does not hang forever if the email server is slow."},
    {"nodes": ["api"], "edges": ["g>api"], "token": {"edge": "g>api", "label": "ctx"}, "text": "`sendEmail(ctx, reqID)` runs with `ctx.Err()` = `nil`, so the work carries on."}
  ]
}
```

Experiment results:

| What was measured | Result |
| --- | --- |
| Response to the client | `202 {"status":"accepted"}` |
| `ctx.Err()` in the `/bad` goroutine (using `c.Request.Context()`) | `context canceled` |
| `ctx.Err()` in the `/orders` goroutine (using `WithoutCancel`) | `nil`, the work carries on |
| `ctx.Err()` in the `/orders` goroutine, after the client cancelled the connection | `nil` |

### `context.Background()` or `context.WithoutCancel`?

Neither is canceled with the request. The difference is the values they carry:

| | `context.Background()` | `context.WithoutCancel(c.Request.Context())` |
| --- | --- | --- |
| Canceled when the request ends? | no | no |
| Carries values stored in the request context (through `context.WithValue`, such as a request ID or a trace)? | no, empty | yes |

Values stored with `c.Set` are **not** in `c.Request.Context()`, so `WithoutCancel` does not carry them either. That is why `reqID` in the example is read with `c.GetString` and passed as a parameter. If nothing is stored in the request context, the two are the same.

### Three things you must watch

1. **Always use `WithTimeout`.** Without a time limit, the goroutine can hang forever.
2. **The goroutine can be lost when the server stops.** A goroutine like this is not waited for by `srv.Shutdown`. If the server restarts before the email is sent, the work is lost. For work that **must not be lost** (payments, invoices), do not use a goroutine. Put it in a queue (for example Kafka or a Redis queue) and process it in a separate worker. A clean shutdown is covered in the [Server & Graceful Shutdown chapter](#gin--server).
3. **Add your own `recover` in the goroutine.** `gin.Recovery()` only protects the request's goroutine. If your own goroutine panics without `recover`, **the whole server dies**:

```go
go func() {
	defer func() {
		if r := recover(); r != nil {
			log.Println("panic in goroutine:", r)
		}
	}()
	ctx, cancel := context.WithTimeout(parent, 2*time.Second)
	defer cancel()
	sendEmail(ctx, reqID)
}()
```

## Summary

| Need | Use |
| --- | --- |
| Calling a database, HTTP, Redis | `c.Request.Context()` |
| A time limit per request | `context.WithTimeout` + `c.Request = c.Request.WithContext(ctx)` |
| Carrying values to a service | `context.WithValue` with your own key type |
| A goroutine needs request data | take the values first, or `c.Copy()` |
| Work after the response | `context.WithoutCancel` + a new `WithTimeout` |
| `c` directly as a `context.Context` | avoid, unless `ContextWithFallback = true` |

Next: [Error Handling](#gin--error-handling) explains how to turn errors (including `DeadlineExceeded`) into a consistent response.
