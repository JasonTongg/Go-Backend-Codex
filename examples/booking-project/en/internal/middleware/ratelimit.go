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
