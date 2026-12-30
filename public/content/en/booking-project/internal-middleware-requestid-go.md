**What it is for:** gives every request one ID, sent back in the `X-Request-ID` header. A buyer who gets an error can report that ID, and every log line of that request is found with one `grep`.

- If the client (for example a load balancer) already sends `X-Request-ID`, that ID is used, so one request has the same ID from the load balancer all the way to the API log.
- `validID`: an ID from the client is only used if it holds letters, digits, `_`, or `-`, at most 64 of them. This ID is written to the log, so odd content (spaces, newlines, very long text) must not get in and break or fake log lines.
- If there is none, or it is not valid, a new one is made with `rand.Text()` (Go 1.24 and up): 26 random letters.
- `c.Set("requestID", id)` stores the ID for the `Logger` middleware. The header is set **before** `c.Next()`, because once the handler has written the body, headers can't be added any more.
- The router installs this middleware first, so everything that runs after it already has an ID.

Real result in step 24:

| Request | Response header |
|---|---|
| `GET /events/1` | `X-Request-Id: 4AUVT4SZ7W2ADWOWUN3PJTT3GL` |
| `GET /events/1` with `X-Request-ID: dari-load-balancer-42` | `X-Request-Id: dari-load-balancer-42` |
| `GET /events` with PostgreSQL down (500) | `X-Request-Id: S26XS5LNZBG2JUFG5XP7FBJY42` |

**In the slides:** created in step 24 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package middleware

import (
	"crypto/rand"
	"regexp"

	"github.com/gin-gonic/gin"
)

// validID: an ID from the client is only used if it is short and safe to write to the log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID gives every request an ID. The ID from the X-Request-ID header is used if present
// (e.g. from a load balancer), otherwise a new one is made. The ID is also sent in the response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 random characters
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```
