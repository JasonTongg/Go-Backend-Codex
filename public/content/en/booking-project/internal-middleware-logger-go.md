**What it is for:** writes one `slog` log line for every request (method, path, status, how long it took), and puts a logger carrying the `request_id` into the request context, so every other log line of that request can be found with the same ID.

- Code before `c.Next()` runs before the handler: it builds a logger `l` with the `request_id`, then stores it with `logging.With`. `c.Request.WithContext` makes a request with that new context, so a service that receives `c.Request.Context()` gets the logger too.
- Code after `c.Next()` runs once the handler (and `ErrorHandler`) has finished, so `status` and `latency` are known.
- `c.GetString("requestID")` is filled in by the `RequestID` middleware. That is why the router installs `RequestID` before `Logger`.
- Every request is logged at `INFO` level, including 500s. The cause of an error is on a separate `ERROR` line from `ErrorHandler`, with the same `request_id`.
- The log format (`key=value` or JSON) comes from `base`, the logger built by [platform/platform.go](#booking-project--internal-platform-platform-go) according to `server.mode`.

Real result in step 24, `GET /events` with PostgreSQL stopped:

- `time=2026-12-29T15:50:08.358+07:00 level=ERROR msg="request failed" request_id=S26XS5LNZBG2JUFG5XP7FBJY42 error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"`
- `time=2026-12-29T15:50:08.358+07:00 level=INFO msg=request request_id=S26XS5LNZBG2JUFG5XP7FBJY42 method=GET path=/events status=500 latency=323.568µs`

The first line is written by `ErrorHandler`, the second by this middleware. The buyer reports the ID from the `X-Request-Id` header, and `grep S26XS5LNZBG2JUFG5XP7FBJY42` finds both. See [Golang Gin: Middleware](#gin--middleware).

**In the slides:** created in step 24, replacing the built-in log of `gin.Default()`, which had no request marker ([Ticket Booking API: From Zero](#booking--slides)).

```go
package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/logging"
)

// Logger records one line per request. A logger that carries request_id is stored
// in the request context, so logs from services and repositories carry the same request_id.
func Logger(base *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		l := base.With("request_id", c.GetString("requestID"))
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), l))

		c.Next()

		l.Info("request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"status", c.Writer.Status(),
			"latency", time.Since(start),
		)
	}
}
```
