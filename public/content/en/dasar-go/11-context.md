Imagine a user opens a product page, then closes the browser before the data finishes loading. Without context, the server keeps waiting for the database until it's done, even though nobody needs the result anymore. `context.Context` is Go's way of carrying a **"stop"** signal and a **time limit** from one function to the next, all the way down to the database query.

## `context.Background()`: an empty context

**What it is for:** the starting point of every context, used in `main`, in tests, and in work that doesn't come from a request.

```go
ctx := context.Background()
fmt.Println(ctx)
fmt.Println(ctx.Err())
_, ada := ctx.Deadline()
fmt.Println(ada)
```

Output:

```
context.Background
<nil>
false
```

`context.Background()` is never canceled and has no time limit. Other contexts are made **from** an existing context, forming something like a tree: if the parent is canceled, all its children are canceled too.

The most-used methods:

| Method | Result |
| --- | --- |
| `ctx.Done()` | a channel that is **closed** when the context is canceled or its time runs out |
| `ctx.Err()` | `nil` while still active; `context.Canceled` or `context.DeadlineExceeded` after it stops |
| `ctx.Deadline()` | its time limit, and `true` if there is one |
| `ctx.Value(key)` | a value attached to the context (see below) |

## `WithCancel`: canceling work

**What it is for:** stopping a goroutine that is working: a worker when the server shuts down, a search when the user already got a result from another source.

```go
func worker(ctx context.Context) {
	for i := 1; ; i++ {
		select {
		case <-ctx.Done():
			fmt.Println("worker: berhenti,", ctx.Err())
			return
		case <-time.After(30 * time.Millisecond):
			fmt.Println("worker: kerja ke", i)
		}
	}
}

func main() {
	ctx, cancel := context.WithCancel(context.Background())
	go worker(ctx)

	time.Sleep(100 * time.Millisecond)
	fmt.Println("main: cancel()")
	cancel()
	time.Sleep(20 * time.Millisecond)
	fmt.Println(ctx.Err())
}
```

Output:

```
worker: kerja ke 1
worker: kerja ke 2
worker: kerja ke 3
main: cancel()
worker: berhenti, context canceled
context canceled
```

- `context.WithCancel(parent)` returns a new context and a `cancel` function.
- Calling `cancel()` closes the `ctx.Done()` channel.
- The worker checks `ctx.Done()` inside a `select` (see [Goroutines & Channels](#dasar-go--goroutine-channel)). As soon as it's closed, that `case` is ready and the worker stops.
- A context does not force a goroutine to stop. The goroutine must **check** `ctx.Done()` itself.

```anim
{
  "title": "cancel() closes ctx.Done(), then the worker stops on its own",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "ctx", "label": "`ctx`"},
    {"id": "w", "label": "worker"}
  ],
  "edges": [
    {"from": "main", "to": "w", "label": "`go worker(ctx)`"},
    {"from": "w", "to": "w", "label": "work 1, 2, 3"},
    {"from": "main", "to": "ctx", "label": "`cancel()`"},
    {"from": "ctx", "to": "w", "label": "`Done()` closed", "dashed": true},
    {"id": "stop", "from": "w", "to": "w", "label": "return"}
  ],
  "steps": [
    {"nodes": ["w"], "edges": ["main>w"], "token": {"edge": "main>w", "label": "ctx"}, "text": "`main` creates a context that can be canceled and sends it to the worker."},
    {"nodes": ["w"], "edges": ["w>w"], "text": "The worker works every 30 ms while it keeps watching `ctx.Done()` in a `select`."},
    {"nodes": ["main", "ctx"], "edges": ["main>ctx"], "token": {"edge": "main>ctx", "label": "cancel"}, "text": "After 100 ms, `main` calls `cancel()`."},
    {"nodes": ["ctx", "w"], "edges": ["ctx>w"], "token": {"edge": "ctx>w", "label": "Done"}, "text": "The `ctx.Done()` channel is closed, so `case <-ctx.Done()` in the worker is ready."},
    {"nodes": ["w"], "edges": ["stop"], "text": "The worker prints worker: berhenti, context canceled, then does `return`."}
  ]
}
```

## `WithTimeout`: a time limit

**What it is for:** a database query or API call must not hang forever. With a time limit, a slow request gets an error back, instead of making the user wait endlessly.

```go
func ambilData(ctx context.Context, lama time.Duration) (string, error) {
	select {
	case <-time.After(lama):
		return "data siap", nil
	case <-ctx.Done():
		return "", ctx.Err()
	}
}

func main() {
	for _, lama := range []time.Duration{50 * time.Millisecond, 300 * time.Millisecond} {
		ctx, cancel := context.WithTimeout(context.Background(), 200*time.Millisecond)
		mulai := time.Now()
		hasil, err := ambilData(ctx, lama)
		cancel()
		dur := time.Since(mulai).Round(50 * time.Millisecond)
		fmt.Printf("lama=%v hasil=%q err=%v selesai≈%v\n", lama, hasil, err, dur)
		fmt.Println("  timeout?", errors.Is(err, context.DeadlineExceeded))
	}
}
```

Output:

```
lama=50ms hasil="data siap" err=<nil> selesai≈50ms
  timeout? false
lama=300ms hasil="" err=context deadline exceeded selesai≈200ms
  timeout? true
```

- `context.WithTimeout(parent, 200*time.Millisecond)` creates a context that cancels itself after 200 ms.
- The 300 ms job is stopped at 200 ms, and its error is `context.DeadlineExceeded`.
- Recognize a timeout with `errors.Is(err, context.DeadlineExceeded)`, because the error is usually already wrapped (see [Errors](#dasar-go--error)).
- `context.WithDeadline(parent, clockTime)` is the same, but uses a specific clock time instead of a duration.

### Always call `cancel()`

`WithCancel`, `WithTimeout`, and `WithDeadline` always return `cancel`. Call it even if the work is already done, so the timer and its resources are released. The safest way: `defer cancel()` right below it. `go vet` warns you if `cancel` is thrown away:

```go
ctx, _ := context.WithTimeout(context.Background(), time.Second)
```

Output of `go vet`:

```
main.go:10:7: the cancel function returned by context.WithTimeout should be called, not discarded, to avoid a context leak
```

### `time.Sleep` ignores context

```go
ctx, cancel := context.WithTimeout(context.Background(), 100*time.Millisecond)
defer cancel()

mulai := time.Now()
time.Sleep(300 * time.Millisecond)
fmt.Println("time.Sleep tidak peduli ctx:", time.Since(mulai).Round(100*time.Millisecond))
fmt.Println(ctx.Err())
```

Output:

```
time.Sleep tidak peduli ctx: 300ms
context deadline exceeded
```

A context is only useful if the code **checks** `ctx`. To wait in a way that can be canceled, use `select` with `time.After` and `ctx.Done()`, like in `ambilData`. Libraries like GORM (`db.WithContext(ctx)`) and go-redis (`rdb.Get(ctx, key)`) already check it for you.

## `ctx` is always the first parameter

**What it is for:** carrying a time limit from the handler down to the database without global variables. Each layer just passes on the `ctx` it received.

A habit across the whole Go ecosystem: a function that may take long or touches the network takes `ctx context.Context` as its **first parameter**, named `ctx`.

```go
func repoFind(ctx context.Context, id int) (string, error) {
	select {
	case <-time.After(500 * time.Millisecond):
		return "Kopi", nil
	case <-ctx.Done():
		return "", fmt.Errorf("repo find %d: %w", id, ctx.Err())
	}
}

func serviceGet(ctx context.Context, id int) (string, error) {
	name, err := repoFind(ctx, id)
	if err != nil {
		return "", fmt.Errorf("service get: %w", err)
	}
	return name, nil
}

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 100*time.Millisecond)
	defer cancel()

	name, err := serviceGet(ctx, 1)
	fmt.Printf("%q %v\n", name, err)
}
```

Output:

```
"" service get: repo find 1: context deadline exceeded
```

```anim
{
  "title": "One ctx with a 100 ms limit is passed down to the repository, and its error comes back up",
  "layout": "flow",
  "nodes": [
    {"id": "main", "label": "`main`", "sub": "`WithTimeout` 100 ms"},
    {"id": "svc", "label": "`serviceGet`", "sub": "passes `ctx`"},
    {"id": "repo", "label": "`repoFind`", "sub": "works 500 ms"}
  ],
  "edges": [
    {"from": "main", "to": "svc", "label": "ctx"},
    {"from": "svc", "to": "repo", "label": "ctx"},
    {"from": "repo", "to": "svc", "label": "err", "dashed": true},
    {"from": "svc", "to": "main", "label": "err", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main"], "text": "`main` creates a `ctx` that cancels itself after 100 ms."},
    {"nodes": ["svc"], "edges": ["main>svc"], "token": {"edge": "main>svc", "label": "ctx"}, "text": "`serviceGet(ctx, 1)`: `ctx` is sent as the first parameter."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "ctx"}, "text": "The service passes the same `ctx` on to the repository, which needs 500 ms."},
    {"nodes": ["repo"], "text": "At 100 ms, `ctx.Done()` is closed. The repository stops waiting and wraps `ctx.Err()`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "The error goes up to the service and is wrapped again: service get: …"},
    {"nodes": ["main"], "edges": ["svc>main"], "token": {"edge": "svc>main", "label": "err"}, "text": "`main` gets an error that still wraps `context.DeadlineExceeded`, after 100 ms, not 500 ms."}
  ]
}
```

The rules:

- First parameter, named `ctx`: `func FindByID(ctx context.Context, id int) (Product, error)`.
- Pass on the `ctx` you received. Don't create a new `context.Background()` halfway down, because that cuts off the cancel signal from above.
- Don't store `ctx` in a struct field. Send it as a parameter on every call.
- Don't send `nil` as a context. If you don't have one yet, use `context.Background()`.

In Gin, you get the request context with `c.Request.Context()`, then pass it to the service and repository exactly like this. A timeout middleware creates a `WithTimeout` at the start of the request: [Gin: Context, Goroutines & Timeouts](#gin--context).

## `WithValue`: carrying small pieces of data

**What it is for:** carrying data that belongs to the request, like a request ID for logs or the logged-in user's ID, through many layers without adding a parameter to every function.

```go
type ctxKey string

const requestIDKey ctxKey = "request_id"

func logInfo(ctx context.Context, msg string) {
	id, _ := ctx.Value(requestIDKey).(string)
	fmt.Printf("[%s] %s\n", id, msg)
}

func main() {
	ctx := context.WithValue(context.Background(), requestIDKey, "req-42")
	logInfo(ctx, "mencari produk")
	logInfo(context.Background(), "tanpa request id")
}
```

Output:

```
[req-42] mencari produk
[] tanpa request id
```

- `ctx.Value(key)` returns `any`, so you need a type assertion with `, ok` (see [Interfaces](#dasar-go--interface)). If the key isn't there, the result is `nil` and the assertion returns `""`.
- The key uses its own type (`ctxKey`), not a plain `string`, so it doesn't clash with keys from other packages.
- Only for data that **belongs to the request**. Dependencies like a database connection are passed through a struct or a parameter, not through the context.

## Summary

| Want to | Write |
| --- | --- |
| starting context | `ctx := context.Background()` |
| can be canceled | `ctx, cancel := context.WithCancel(ctx); defer cancel()` |
| time limit | `ctx, cancel := context.WithTimeout(ctx, 2*time.Second); defer cancel()` |
| wait while checking for cancel | `select { case <-ctx.Done(): return ctx.Err(); case v := <-ch: ... }` |
| check for timeout | `errors.Is(err, context.DeadlineExceeded)` |
| check for canceled | `errors.Is(err, context.Canceled)` |
| function signature | `func F(ctx context.Context, ...) (..., error)` |
| carry request data | `context.WithValue(ctx, key, v)`, then `ctx.Value(key).(T)` |

Next page: turning a struct into JSON and back with [JSON](#dasar-go--json).
