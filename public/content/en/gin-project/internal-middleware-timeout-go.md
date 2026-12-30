**What it is for:** gives every request a time limit (`server.request_timeout`, 5 seconds). The request's context is replaced with a context that has a deadline. The database (through `WithContext`) and Redis use that context, so their work stops by itself when the time runs out.

- `defer cancel()` is required, so the timer is released when the request finishes early.
- When the time runs out, the query returns `context.DeadlineExceeded`, and `ErrorHandler` answers 504 `timeout`.
- This middleware doesn't stop the handler by force. What stops is the work that uses the context.
- It runs last in the router, so the time limit covers the handler, the service, and the repository.

Real result in the slides: with the products table locked on purpose, the request was answered with 504 `timeout` once the time limit ran out, instead of waiting forever (step 36). See [Context, Goroutines & Timeouts](#gin--context).

**In the slides:** created in step 36 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"context"
	"time"

	"github.com/gin-gonic/gin"
)

// Timeout gives every request a time limit. Database and Redis calls that use
// c.Request.Context() stop automatically when the time runs out.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // required: release the timer when the request ends
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
```
