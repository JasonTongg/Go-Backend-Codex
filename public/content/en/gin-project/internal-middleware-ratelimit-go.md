**What it is for:** limits the number of requests per minute. The counts live in Redis through `redis_rate`, so they stay right even when more than one server runs.

| Situation | Answer |
|---|---|
| allowance left | the request goes on. The `X-RateLimit-Limit` header holds the allowance per minute, `X-RateLimit-Remaining` what is left |
| allowance used up | 429 `rate_limited` through `c.Error` (its message follows the client's language); the `Retry-After` header holds how many seconds to wait |
| Redis has a problem | the request is still served; the error is only logged (with the `request_id`) |

The router uses this middleware twice:

| Name | Allowance | Counted per | Key in Redis |
|---|---|---|---|
| `api` (every route) | `rate.per_minute` (60) | user when logged in (`ByUser`), IP for guests | `rate:api:user:1`, `rate:api:ip:127.0.0.1` |
| `login` (`POST /auth/login`) | `rate.login_per_minute` (10) | IP (`ByIP`) | `rate:login:ip:127.0.0.1` |

- Per user: users on the same IP (one office, one Wi-Fi) don't use up each other's allowance. `ByUser` reads the `user_id` set by `Authenticate`, so `RateLimit` runs after it.
- The router calls `SetTrustedProxies(nil)`, so the client IP can't be faked with an `X-Forwarded-For` header.
- Besides these two limits, `AuthService` has a third one: login attempts per email.

Real result in the slides: the keys `rate:api:ip:127.0.0.1`, `rate:api:user:1`, and `rate:api:user:3` showed up in Redis for a guest, budi, and ani (step 34). See [Library: redis_rate](#rate-limit--library) and [HTTP Middleware & 429 Responses](#rate-limit--middleware).

**In the slides:** created in step 28, given names (`api`, `login`) in step 31, then counted per user with `ByIP` and `ByUser` in step 34 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"fmt"
	"math"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
)

// RateLimit limits the number of requests. The count is kept in Redis,
// so it stays right even with more than one server running.
// name keeps counts apart: "api" for every request, "login" just for logins.
// by answers "whose count is this?": ByIP or ByUser.
func RateLimit(limiter *redis_rate.Limiter, name string, perMinute int, by func(*gin.Context) string) gin.HandlerFunc {
	limit := redis_rate.PerMinute(perMinute)
	return func(c *gin.Context) {
		// key "<name>:<by>"; redis_rate adds the prefix "rate:", e.g. in Redis: rate:api:user:1
		res, err := limiter.Allow(c.Request.Context(), name+":"+by(c), limit)
		if err != nil {
			// Redis has a problem: log it, then still serve the request
			logging.From(c.Request.Context()).Warn("rate limit failed", "error", err)
			c.Next()
			return
		}
		c.Header("X-RateLimit-Limit", strconv.Itoa(perMinute)) // allowance per minute
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: how many seconds the client must wait
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			// same as a handler: record the error, ErrorHandler writes the JSON
			c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", "too many requests", nil))
			c.Abort() // stop the chain: the handler does not run
			return
		}
		c.Next()
	}
}

// ByIP: a count per client IP
func ByIP(c *gin.Context) string {
	return "ip:" + c.ClientIP()
}

// ByUser: a count per user when logged in (set by Authenticate), per IP for guests.
// Users on the same IP (one office, one Wi-Fi) do not use up each other's allowance.
func ByUser(c *gin.Context) string {
	if id, ok := c.Get("user_id"); ok {
		return fmt.Sprintf("user:%d", id)
	}
	return ByIP(c)
}
```
