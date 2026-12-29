**What it is for:** writes one structured log line (`key=value`, with `log/slog`) for every request, **after** the request is done.

| Status | Log level |
|---|---|
| 2xx, 3xx | `INFO` |
| 4xx | `WARN` |
| 5xx | `ERROR` |

- Code before `c.Next()` runs before the handler; code after it runs once the handler is done, so the status and the time taken are known.
- `path` is the real address (`/products/1`), `route` is the route pattern (`/products/:id`). An address with no route gets `route=""`.

A real line from the server: `time=2026-12-29T11:45:54.948+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=1.97306ms request_id=edac2a62436de5de`

**In the slides:** created in step 12 (the first middleware), switched to `slog` in step 13 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"
)

// Logger writes one structured log line (key=value) for every request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx and 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // route pattern, e.g. /products/:id
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"), // set by the RequestID middleware
		)
	}
}
```
