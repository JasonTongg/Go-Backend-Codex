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
