**What it is for:** gives every request an ID, so one request can be found in the log.

- If the client sends an `X-Request-ID` header (64 characters at most), that ID is used. Otherwise 16 random hex characters are made.
- The ID is stored with `c.Set("request_id", id)` (read by `Logger` and `ErrorHandler`), then sent back in the `X-Request-ID` response header.
- The header is set **before** `c.Next()`, because once the handler writes the body, no more headers can be added.

Real result: a request with `X-Request-ID: coba-123` got a response with the header `X-Request-Id: coba-123`, and the server log recorded `request_id=coba-123` ([docs/curl.md](#gin-project--docs-curl-md)).

**In the slides:** created in step 13 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"crypto/rand"
	"encoding/hex"

	"github.com/gin-gonic/gin"
)

// RequestID gives every request an ID. If the client already sent an
// X-Request-ID header, that ID is used; otherwise a random ID is made.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 { // don't trust the client's ID: limit its length
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b) // 16 hex characters
		}
		c.Set("request_id", id)      // for the logger and handlers
		c.Header("X-Request-ID", id) // for the client, set BEFORE c.Next()
		c.Next()
	}
}
```
