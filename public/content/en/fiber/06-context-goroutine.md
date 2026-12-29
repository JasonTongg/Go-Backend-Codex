Fiber has several "contexts" that are easy to mix up: `*fiber.Ctx` (the variable `c`), `*fasthttp.RequestCtx` (`c.Context()`), and Go's standard `context.Context` (`c.UserContext()`). Each has a different job. This chapter explains when to use which, why Fiber does **not** cancel the context when the client leaves, how to give each request a time limit, and how to use goroutines without mixed-up data or a dead server.

All results were measured with Fiber v2.52.9 (fasthttp v1.51.0). Tables and output come from `app.Test(...)`, except for the experiments marked as using a real server and `curl`.

## Three contexts in Fiber

**What it is for:** calling the database, an HTTP client, or Redis with the right `context.Context`, and knowing which context must not be passed down to the lower layers.

| | `c` (`*fiber.Ctx`) | `c.Context()` | `c.UserContext()` |
| --- | --- | --- | --- |
| Type | Fiber's own, reused between requests | `*fasthttp.RequestCtx` | standard `context.Context` |
| Satisfies `context.Context` | no | yes, but useless (see below) | yes |
| Default | | | `context.Background()` |
| Can be cancelled or given a deadline | no | no | yes, through `c.SetUserContext(ctx)` |
| Used for | params, query, body, `c.JSON`, `c.Locals` | fasthttp-specific functions (streaming, `SetBodyStreamWriter`) | `db.QueryContext`, `http.NewRequestWithContext`, `redis.Get(ctx, ...)` |

Results of an experiment in a handler that reads `c.UserContext()` without any middleware:

| Expression | Result |
| --- | --- |
| `fmt.Sprintf("%T", c.Context())` | `*fasthttp.RequestCtx` |
| `fmt.Sprintf("%T", c.UserContext())` | `context.backgroundCtx` |
| `c.UserContext().Done() == nil` | `true` (never cancelled) |
| `c.UserContext().Err()` | `nil` |
| Does `*fiber.Ctx` satisfy `context.Context`? | no (`false`) |

`*fiber.Ctx` cannot be used directly as a `context.Context`, so the mistake of "passing `c` to `db.QueryContext`" is rejected by the compiler. The rule: **functions in the lower layers (repository, service, client) accept a `context.Context`, not a `*fiber.Ctx`.** A handler that calls them:

```go
func (h *Handler) Get(c *fiber.Ctx) error {
	user, err := h.service.Find(c.UserContext(), c.Params("id"))
	if err != nil {
		return err
	}
	return c.JSON(user)
}
```

That way the service does not depend on Fiber and is easy to test.

**Do not pass `c.Context()` as a `context.Context`.** Although the type satisfies the interface, its `Done()` only closes when the **server is shut down** (in the fasthttp documentation's words: creating a new channel per request is too expensive). Values read through `Value(key)` are the same as `c.Locals(key)`.

## The client leaves: not detected

**What it is for:** knowing that a heavy query does not stop automatically when the client closes the connection, so a time limit has to be set up yourself.

In `net/http`, the request context is cancelled when the client leaves. **Fiber has no such thing.** Experiment with a real server: the handler `/slow` loops for 2 seconds while checking `c.UserContext().Done()` and `c.Context().Done()`, and `curl -m 0.1` cuts the connection after 100 ms.

| Side | What happened |
| --- | --- |
| Client (`curl`) | exited with code 28 (timeout) after 0.1 seconds |
| Server | the handler ran the full 2 seconds, then wrote the response to a connection that was already closed |
| `c.UserContext().Done()` | never closed (`false`) |
| `c.Context().Done()` | never closed (`false`) |

Server log: `handler finished after 2s userDone=false fasthttpDone=false`. The consequence: without a time limit, a request the client abandoned still consumes a goroutine, a database connection, and CPU until it finishes. The remedy is a deadline on the context, in the next section.

## A time limit per request

**What it is for:** stopping one slow query from holding a goroutine and a database connection forever. It is better to answer `504` after 3 seconds than to make the client wait a minute.

The right way: put a deadline on the `UserContext`, then let the **slow code check it**.

```go
package main

import (
	"context"
	"errors"
	"log"
	"time"

	"github.com/gofiber/fiber/v2"
)

func Timeout(d time.Duration) fiber.Handler {
	return func(c *fiber.Ctx) error {
		ctx, cancel := context.WithTimeout(c.UserContext(), d)
		defer cancel() // required: release the timer
		c.SetUserContext(ctx)
		return c.Next()
	}
}

// slowQuery imitates work that respects the context (like db.QueryContext).
func slowQuery(ctx context.Context, d time.Duration) (string, error) {
	select {
	case <-time.After(d):
		return "done", nil
	case <-ctx.Done():
		return "", ctx.Err()
	}
}

func query(d time.Duration) fiber.Handler {
	return func(c *fiber.Ctx) error {
		v, err := slowQuery(c.UserContext(), d)
		switch {
		case errors.Is(err, context.DeadlineExceeded):
			return c.Status(fiber.StatusGatewayTimeout).JSON(fiber.Map{"error": "timeout"})
		case errors.Is(err, context.Canceled):
			return nil // cancelled from inside the app, nothing to answer
		case err != nil:
			return err
		}
		return c.JSON(fiber.Map{"result": v})
	}
}

func main() {
	app := fiber.New()
	app.Use(Timeout(50 * time.Millisecond))
	app.Get("/fast", query(10*time.Millisecond))
	app.Get("/slow", query(500*time.Millisecond))
	log.Fatal(app.Listen(":8080"))
}
```

Experiment results:

| Request | Work duration | Status | Body | Total time |
| --- | --- | --- | --- | --- |
| `GET /fast` | 10 ms | 200 | `{"result":"done"}` | about 10 ms |
| `GET /slow` | 500 ms | 504 | `{"error":"timeout"}` | about 50 ms |

The slow request stops at 50 ms, not 500 ms, because `slowQuery` stops when `ctx.Done()` closes. Since Fiber has no signal for a departed client, `context.Canceled` in practice only appears when we call `cancel()` ourselves. What shows up often is `DeadlineExceeded` (answer `504`).

**A time limit only cuts off work that listens.** A handler that does not check the context will not be stopped. Experiment: a 50 ms timeout, and a handler that uses `time.Sleep(100 * time.Millisecond)` without checking the context.

| What was measured | Result |
| --- | --- |
| Total time | about 100 ms |
| Status | 200, body `{"ctxErr":"context deadline exceeded","ok":true}` |

A timeout middleware cannot "kill" a handler. It only marks the context. Every slow call (database, HTTP, Redis) must use the `...Context` version and pass `c.UserContext()`.

**Fiber's own `timeout.NewWithContext`.** The `middleware/timeout` package has a version that works the same way (a deadline on the `UserContext`), with no extra goroutine. Unlike `Use`, it wraps a single handler:

```go
app.Get("/slow", timeout.NewWithContext(func(c *fiber.Ctx) error {
	_, err := slowQuery(c.UserContext(), 500*time.Millisecond)
	return err
}, 50*time.Millisecond))
```

| Handler | Result |
| --- | --- |
| `slowQuery` 500 ms, limit 50 ms | `408 Request Timeout` after about 50 ms |
| a fast handler (`c.SendString("fast")`) | 200 `fast` |
| the handler returns `errDB`, and `errDB` is registered as the third argument | `408 Request Timeout` |
| the handler sleeps 100 ms without checking the context, limit 20 ms | 200 `done` after 100 ms |

Two notes: the status is `408` (not `504` like our own version above), and the last row shows the same thing as the previous experiment, namely that a handler that does not listen to the context will not be cut off. The third argument (`tErrs ...error`) registers extra errors, for example a database driver error, that are also treated as a timeout. If you need `504` or a JSON body, use the hand-written middleware above, or map `context.DeadlineExceeded` in the `ErrorHandler` ([Error Handling chapter](#fiber--error-handling)).

**Do not use `timeout.New`** (the version without `WithContext`) that runs the handler in another goroutine: Fiber itself logs a data race warning, and a handler that is still running touches a `c` that has already gone back to the pool (see the [Middleware chapter](#fiber--middleware)).

If only some routes need a different time limit (for example a longer one for uploads), attach `Timeout(...)` to that group or route, not globally.

## Passing values through the context

**What it is for:** carrying request data (the logged-in user, the request ID) down to lower layers that only accept a `context.Context`, for example to be recorded in the repository's log.

There are two places to store values, and they are separate:

| | `c.Locals(key, v)` | `context.WithValue` on the `UserContext` |
| --- | --- | --- |
| Read through | `c.Locals(key)` | `c.UserContext().Value(key)` |
| Visible to a service that only accepts `context.Context` | no | yes |
| Key type | usually `string` | its own type (recommended) |

```go
type ctxKey string

const userKey ctxKey = "user"

func WithUser() fiber.Handler {
	return func(c *fiber.Ctx) error {
		c.Locals("user", "jason") // for code that holds a *fiber.Ctx
		ctx := context.WithValue(c.UserContext(), userKey, "jason")
		c.SetUserContext(ctx) // for code that only accepts context.Context
		return c.Next()
	}
}
```

Results of reading in the handler:

| Expression | Result |
| --- | --- |
| `c.Locals("user")` | `jason` |
| `c.UserContext().Value(userKey)` | `jason` |
| `c.UserContext().Value("user")` (a plain `string` key) | `nil` |

A plain `string` key is not the same as `ctxKey("user")`, so use your own key type so as not to clash with other packages. Store in the context only data that applies per request; do not store dependencies (database, logger) there.

## Goroutines: do not hold `c`

**What it is for:** side jobs inside a handler, for example writing an audit log or sending a notification, without making the client wait.

Fiber **reuses** the `*fiber.Ctx` and `fasthttp.RequestCtx` objects for the next request (through a `sync.Pool`). As soon as the handler finishes, `c` goes back to the pool. There are two measured consequences, and Fiber **has no `c.Copy()`**.

**Consequence 1: the server dies.** A goroutine that reads `c` after the handler has finished can run into a pointer that is already `nil`:

```go
app.Get("/bad", func(c *fiber.Ctx) error {
	go func() {
		time.Sleep(50 * time.Millisecond)
		log.Println("id =", c.Query("id"), "path =", c.Path()) // WRONG: c has already been returned to the pool
	}()
	return c.SendString("ok")
})
```

Experiment with a real server, with the goroutine wrapped in `recover` so the message is visible:

| Request | What the goroutine printed |
| --- | --- |
| `GET /bad?id=1` on its own | panic: `invalid memory address or nil pointer dereference` |
| `GET /bad?id=1` followed right away by `GET /other?id=2` | `id = 2 path = /other` (another request's data) |

Without `recover`, a panic in a goroutine **kills the whole program**, and `recover.New()` cannot help because that middleware only protects the request's goroutine. Experiment: a handler with `go func() { panic("goroutine exploded") }()` and `recover.New()` attached.

| Step | Result |
| --- | --- |
| `GET /panic` | 200 `ok` (the response is sent first) |
| the next request | connection refused (`curl` exit 7) |
| log | `panic: goroutine exploded` and a stack trace, the process stops |

**Consequence 2: strings that silently change.** This is a subtler fasthttp trap. `c.Query`, `c.Params`, `c.Get`, `c.Body()` and friends return strings/slices that **point into fasthttp's buffer**, not copies. That buffer is overwritten by the next request. Experiment: a handler stores `id := c.Query("id")` in an ordinary variable, and a goroutine reads `id` 30 ms later. 400 sequential requests over one connection:

| How the value was stored | The goroutine read the wrong value |
| --- | --- |
| `id := c.Query("id")` | 399 of 400 |
| `id := utils.CopyString(c.Query("id"))` | 0 of 400 |
| `id := c.Query("id")` with `fiber.Config{Immutable: true}` | 0 of 400 |

Examples of wrongly read values, from the same experiment with 10 sequential requests (expected versus what the goroutine read):

```text
expected=user-1-abcdefghij read=user-10-abcdefghi
expected=user-3-abcdefghij read=user-10-abcdefghi
```

The goroutine read the contents of the **last** request (the 10th), cut to the length of its original string. No panic, no message, only wrong data, and this bug only shows up when there are many requests. The safe rules:

- **Take every value you need out of `c` into ordinary variables before `go`, and copy the strings.** Do not send `c` into a goroutine.
- For strings, use `utils.CopyString` (`github.com/gofiber/fiber/v2/utils`) or `strings.Clone`. For `[]byte`, use `append([]byte(nil), b...)`.
- Or set `Immutable: true` in `fiber.Config` so that all values from `c` are copied automatically. The price is a little extra memory allocation per request. Details are in the [Reading the Request chapter](#fiber--request).

```go
app.Post("/orders", func(c *fiber.Ctx) error {
	reqID := utils.CopyString(c.Get("X-Request-ID"))
	email := utils.CopyString(c.FormValue("email"))
	go sendReceipt(reqID, email) // only strings, no *fiber.Ctx
	return c.SendStatus(fiber.StatusAccepted)
})
```

`func sendReceipt(reqID, email string)` is easy to test and does not depend on Fiber. Values in `c.Locals` that we put there ourselves (not the results of `c.Query` and the like) are safe to read in a goroutine as long as they are taken **before** `go`.

## Work after the response

**What it is for:** answering `202 Accepted` as quickly as possible, then doing the heavy work (sending an email, resizing an image) in the background.

The problem: if there is a timeout middleware like the one above, its context is **cancelled as soon as the handler finishes** (`defer cancel()`). A goroutine that uses `c.UserContext()` directly is cut off with it. Go 1.21 provides `context.WithoutCancel`: a new context that still carries the values but is not cancelled along with its parent.

```go
g.Post("/benar", func(c *fiber.Ctx) error {
	reqID := "benar"
	parent := context.WithoutCancel(c.UserContext()) // detached from the request's cancellation
	go func() {
		ctx, cancel := context.WithTimeout(parent, 2*time.Second) // still give it its own limit
		defer cancel()
		sendEmail(ctx, reqID)
	}()
	return c.SendStatus(fiber.StatusAccepted)
})
```

Experiment with a real server, where `sendEmail` waits 100 ms and then records `ctx.Err()`. `/t` is a group with the `Timeout(2 * time.Second)` middleware.

| Route | The goroutine uses | `ctx.Err()` in the goroutine |
| --- | --- | --- |
| `POST /orders` (no timeout middleware) | `c.UserContext()` | `nil` |
| `POST /t/naif` | `c.UserContext()` | `context canceled` |
| `POST /t/benar` | `WithoutCancel` + a new `WithTimeout` | `nil` |

```anim
{
  "title": "Work after the response in the /t group: the request context is cancelled, WithoutCancel is not",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "Timeout middleware"},
    {"id": "h", "label": "handler"},
    {"id": "g", "label": "goroutine"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "h", "label": "`WithoutCancel(...)`"},
    {"from": "h", "to": "g", "label": "`go func()` + parent"},
    {"from": "h", "to": "mw", "label": "`202`", "dashed": true},
    {"from": "mw", "to": "mw", "label": "`defer cancel()`"},
    {"from": "g", "to": "g", "label": "naive: `context canceled`"},
    {"id": "ok", "from": "g", "to": "g", "label": "correct: `nil`"}
  ],
  "steps": [
    {"nodes": ["mw", "h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "The `Timeout` middleware sets a context with a time limit through `c.SetUserContext(ctx)`, then calls `c.Next()`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "The handler makes `parent := context.WithoutCancel(c.UserContext())`: it still carries the values but is not cancelled along with its parent."},
    {"nodes": ["g"], "edges": ["h>g"], "token": {"edge": "h>g", "label": "parent"}, "text": "The goroutine starts with `parent`, then sets its own limit with `context.WithTimeout(parent, 2*time.Second)`."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "202"}, "text": "The handler replies `202` and finishes, and control returns to the middleware."},
    {"nodes": ["mw"], "edges": ["mw>mw"], "text": "`defer cancel()` in the middleware cancels the request context as soon as the handler finishes."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "A goroutine that uses `c.UserContext()` directly (`/t/naif`) is cut off with it: `ctx.Err()` = `context canceled`."},
    {"nodes": ["g"], "edges": ["ok"], "text": "The goroutine with `WithoutCancel` + a new `WithTimeout` (`/t/benar`) keeps running: `ctx.Err()` = `nil`."}
  ]
}
```

So without a timeout middleware the `UserContext` is indeed never cancelled, but as soon as someone adds a timeout middleware, the "naive" code starts to fail. The `WithoutCancel` pattern is safe in both situations. Three notes:

- Give the new context **its own time limit** (`WithTimeout`), otherwise the work can hang forever.
- A goroutine like this does not take part in `app.Shutdown`. When the server is stopped, work in progress can be cut off. For work that must not be lost, send it to a queue (for example through a message broker) and process it in a separate worker. A clean shutdown is covered in the [Server & Graceful Shutdown chapter](#fiber--server).
- **Catch panics in your own goroutines** (`defer recover()`), as proven above: `recover.New()` only protects the request's goroutine, not the goroutines we create.

## Summary

| Need | Use |
| --- | --- |
| Calling a database, HTTP, Redis | `c.UserContext()` |
| A time limit per request | `context.WithTimeout` + `c.SetUserContext(ctx)` |
| Detecting that the client left | not available, use a deadline |
| Carrying values to a service | `context.WithValue` with your own key type |
| A goroutine needs request data | take and copy the values first (`utils.CopyString`) |
| Work after the response | `context.WithoutCancel` + a new `WithTimeout`, and your own `recover` |
| `c.Context()` as a `context.Context` | avoid, `Done()` only closes when the server stops |

Next: [Error Handling](#fiber--error-handling) explains how to turn errors (including `DeadlineExceeded`) into a consistent response.
