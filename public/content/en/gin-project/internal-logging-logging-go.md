**What it is for:** carries a logger through a `context.Context`, so code anywhere (services, middleware) can write logs that automatically carry the `request_id` of the request being served.

| Function | Job |
|---|---|
| `With(ctx, l)` | stores the logger `l` inside the context. Called by the `Logger` middleware with a logger that already holds the `request_id` |
| `From(ctx)` | takes the logger out of the context. If there is none (for example in tests or at start), it uses `slog.Default()` |

- `ctxKey struct{}` is a key type that belongs to this package alone, so it can never clash with another package's key in the same context.
- Example use: `logging.From(ctx).Warn("cache get failed", ...)` in `service/product.go`. The service knows nothing about HTTP, yet the line still carries the `request_id`.

Real result with Redis down: `level=WARN msg="cache get failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp ...: connect: connection refused"`, with the same `request_id` as that request's `msg=request` line. So every log line of one request can be found with one ID.

**In the slides:** created in step 23 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package logging

import (
	"context"
	"log/slog"
)

type ctxKey struct{}

// With stores the logger in the context. Any code that receives this ctx can use it.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From takes the logger out of the context. If there is none, it uses the default logger (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
```
