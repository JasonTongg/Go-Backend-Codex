**What it is for:** limits the number of requests per IP: `rate.per_minute` (60) per minute. The counts live in Redis through `redis_rate`, so they stay right even when more than one server runs.

| Situation | Answer |
|---|---|
| budget left | the request goes on; the `X-RateLimit-Remaining` header holds what is left |
| budget used up | 429 `rate_limited`; the `Retry-After` header holds how many seconds to wait |
| Redis has a problem | the request is still served; the error is only logged |

- The key is the client IP (`c.ClientIP()`), which becomes `rate:<ip>` in Redis. When tried from the same machine, the key was `rate:::1` (`::1` is IPv6 localhost).
- The router calls `SetTrustedProxies(nil)`, so this IP can't be faked with an `X-Forwarded-For` header.
- Real result: once the budget was used up, the response became 429 with `Retry-After: 1`, because 60 per minute means one new request allowed every second ([docs/curl.md](#gin-project--docs-curl-md)).

See [Library: redis_rate](#rate-limit--library) and [HTTP Middleware & 429 Responses](#rate-limit--middleware).

**In the slides:** created in step 18 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"log"
	"math"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/config"
)

// RateLimit caps the number of requests per IP. The count lives in Redis,
// so it stays right even with more than one server running.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key = client IP; redis_rate itself adds the "rate:" prefix in Redis
		res, err := limiter.Allow(c.Request.Context(), c.ClientIP(), limit)
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis is in trouble: still serve the request
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: how many seconds the client must wait
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests",
			}})
			return
		}
		c.Next()
	}
}
```
