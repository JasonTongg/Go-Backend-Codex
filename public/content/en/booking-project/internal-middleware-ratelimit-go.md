**What it is for:** limits one user to at most `rate.book_per_minute` (10) booking requests per minute, so one person with a script can't hold hundreds of seats within seconds (how ticket scalpers work with bots). Anything over the limit is answered `429 Too Many Requests`.

| Situation | Answer |
|---|---|
| quota left | the request goes on, the `X-RateLimit-Remaining` header holds what is left |
| quota used up | 429 `rate_limited` through `c.Error`, the `Retry-After` header holds how many seconds to wait (rounded up) |
| Redis in trouble | the request is still served (**fail-open**), the error is logged with the `request_id` |

- Per user, not per IP: the booking route already requires a login, and buyers sharing one Wi-Fi don't use up each other's quota. Because it needs `UserID(c)`, this middleware is installed **after** `RequireLogin`: `r.POST("/events/:id/bookings", auth, limit, h.book)`.
- The key is `booking:<name>:user:<id>`, for example `booking:book:user:3`. `name` tells routes apart if another limit is added later. `redis_rate` adds its own `rate:` prefix.
- The count is kept in Redis, not in memory. If the API runs on three servers, the quota is still 10 per minute, not 30.
- Fail-open: the rate limit protects, but it must not take down all bookings just because Redis is in trouble.

Real result in step 30: ani sent 100 booking requests (10 at a time) and only 10 succeeded (`10 201`, `90 429`). The next request got `HTTP/1.1 429 Too Many Requests` with the headers `Retry-After: 6` and `X-Ratelimit-Remaining: 0`, and the body `{"error":{"code":"rate_limited","message":"too many requests, try again later"}}`.

Budi booked at the same time and was not affected: `201` with `X-Ratelimit-Remaining: 9`. The keys in Redis: `rate:booking:book:user:1` and `rate:booking:book:user:3`. See [Library: redis_rate](#rate-limit--library) and [HTTP Middleware & 429 Responses](#rate-limit--middleware).

**In the slides:** created in step 30, then switched to `logging.From` in step 31 and `apperror` in step 32 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package middleware

import (
	"fmt"
	"math"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"booking/internal/apperror"
	"booking/internal/logging"
)

// RateLimitPerUser: one user gets at most perMinute requests per minute for this route.
// Added after RequireLogin, because it needs the user id. The counts are stored in Redis,
// so they stay correct even when the API runs on several servers.
func RateLimitPerUser(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := fmt.Sprintf("booking:%s:user:%d", name, UserID(c)) // redis_rate adds the prefix "rate:"
		res, err := limiter.Allow(c.Request.Context(), key, redis_rate.PerMinute(perMinute))
		if err != nil {
			logging.From(c.Request.Context()).Warn("rate limit skipped", "error", err) // Redis problem: the request is still served
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: how many seconds until you may try again (rounded up)
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			_ = c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", "too many requests, try again later", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}
```
