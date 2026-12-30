**What it is for:** carries a logger through a `context.Context`, so code that knows nothing about HTTP (the cache in the service, the health handler, `ErrorHandler`) still writes logs that carry the `request_id` of the request being served.

| Function | Job |
|---|---|
| `With(ctx, l)` | stores the logger `l` in the context. Called by the `Logger` middleware with a logger that already holds the `request_id` |
| `From(ctx)` | takes that logger back out. If there is none (in the worker, in tests, at start), it uses `slog.Default()` |

- `ctxKey struct{}` is a key type that belongs to this package alone, so it can never clash with another package's key in the same context.
- `From` is used in `service/cache.go` (Redis trouble), `handler/health.go`, `handler/payment.go` (a rejected webhook), `middleware/ratelimit.go`, and `middleware/errors.go` (500 errors and panics).
- When `Expirer` calls `cache.Forget`, its context does not belong to a request, so `From` returns `slog.Default()` and the line has no `request_id`. No error, just no ID.

Real result in step 26, with Redis stopped and then `/readyz` called:

- `time=2026-12-29T15:54:52.039+07:00 level=WARN msg="readiness: redis" request_id=PNGTAY7D4I2FJVKCEYPSNJO22F error="dial tcp 127.0.0.1:16391: connect: connection refused"`
- `time=2026-12-29T15:54:52.039+07:00 level=INFO msg=request request_id=PNGTAY7D4I2FJVKCEYPSNJO22F method=GET path=/readyz status=200 latency=422.786611ms`

The first line is written by `handler/health.go` through `logging.From(ctx)`, the second by the `Logger` middleware. Both carry the same `request_id`, so they can be found together. See [Go Basics: Context](#dasar-go--context).

**In the slides:** created in step 24 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package logging

import (
	"context"
	"log/slog"
)

type ctxKey struct{}

// With stores the logger in the context. All code that receives this ctx can use it.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From gets the logger from the context. If there is none, it uses the default logger (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
```
