Gin has two "contexts" that are easy to mix up: `*gin.Context` (the variable `c`) and the request's `context.Context` (`c.Request.Context()`). They have different jobs. This chapter explains when to use which, how to cancel work when the client leaves, how to give each request a time limit, and how to use goroutines without data getting mixed up.

All results were measured with Gin v1.12.0. Tables and output come from `httptest`, except for one experiment with a real server, which is marked.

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

## Work after the response

**What it is for:** answering `202 Accepted` as soon as possible, then doing the heavy work (sending email, resizing an image) in the background.

The problem: the request context is **cancelled as soon as the handler finishes** and the response is sent. If a goroutine uses `c.Request.Context()` directly to call a database or an HTTP client, its work is cut off too. Go 1.21 provides `context.WithoutCancel`: a new context that still carries the values (request ID and so on) but is not cancelled along with the request.

```go
router.POST("/orders", func(c *gin.Context) {
	reqID := c.GetString("request_id")
	parent := context.WithoutCancel(c.Request.Context()) // detach from the request's cancellation

	c.JSON(http.StatusAccepted, gin.H{"status": "accepted"})

	go func() {
		ctx, cancel := context.WithTimeout(parent, 2*time.Second) // still set our own limit
		defer cancel()
		sendEmail(ctx, reqID)
	}()
})
```

Experiment: the client cancels the request after receiving the response.

| What was measured | Result |
| --- | --- |
| Response to the client | `202 {"status":"accepted"}` |
| `ctx.Err()` in the goroutine, after the client cancelled | `nil` (the work carries on) |

Three notes:

- Give the new context **its own time limit** (`WithTimeout`), otherwise the work can hang forever.
- A goroutine like this is not covered by `srv.Shutdown`. When the server is stopped, work in progress can be cut off. For work that must not be lost, send it to a queue (for example through a message broker) and process it in a separate worker. A clean shutdown is covered in the [Server & Graceful Shutdown chapter](#gin--server).
- Catch panics in your own goroutines (`defer recover()`): `gin.Recovery()` only protects the request's goroutine, not goroutines we create.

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
