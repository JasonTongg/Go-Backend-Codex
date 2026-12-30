**What it is for:** writes one structured log line (`log/slog`) for every request, **after** the request is done, and prepares a logger for the rest of the code that runs in that request.

| Status | Log level |
|---|---|
| 2xx, 3xx | `INFO` |
| 4xx | `WARN` |
| 5xx | `ERROR` |

- `log.With("request_id", ...)` makes a logger just for this request. Every line written through it carries the `request_id` automatically.
- `logging.With` puts that logger into the request's context. The services, the rate limit, and `ErrorHandler` take it back with `logging.From(ctx)`, so every log from one request can be found with one ID.
- Code before `c.Next()` runs before the handler; code after it runs once the handler is done, so the status and the duration are known.
- `path` is the real address (`/products/3`), `route` is the route pattern (`/products/:id`). An address with no route gets `route=""`.
- The format is `key=value` when `server.mode` is `debug`, and JSON in `release` (set in `platform.NewLogger`).

A real example from the slides (step 23, Redis switched off on purpose): two lines from the service and one line from this middleware share the same `request_id`:

- `level=WARN msg="cache get failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp 127.0.0.1:16390: connect: connection refused"`
- `level=INFO msg=request request_id=0aab733d85afdc01 method=GET path=/products/3 route=/products/:id status=200 latency=843.679177ms`

See [Middleware](#gin--middleware).

**In the slides:** created in step 21 (the first middleware), switched to `slog` with a `request_id` in step 22, the logger put into the context in step 23 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"

	"toko/internal/logging"
)

// Logger writes one structured log line (key=value) for every request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		// a logger just for this request: every line carries request_id automatically
		reqLog := log.With("request_id", c.GetString("request_id")) // set by the RequestID middleware
		// store it in the context, so services can use it too (logging.From)
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), reqLog))
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx and 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		reqLog.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // route pattern, e.g. /products/:id
			"status", status,
			"latency", time.Since(start),
		)
	}
}
```
