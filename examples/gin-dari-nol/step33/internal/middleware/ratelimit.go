package middleware

import (
	"math"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
)

// RateLimit membatasi jumlah request per IP. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun server dijalankan lebih dari satu.
// name memisahkan hitungan: "api" untuk semua request, "login" khusus login.
func RateLimit(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	limit := redis_rate.PerMinute(perMinute)
	return func(c *gin.Context) {
		// key "<name>:<IP>"; redis_rate menambah awalan "rate:", contoh di Redis: rate:api:<IP>
		res, err := limiter.Allow(c.Request.Context(), name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis bermasalah: catat, lalu request tetap dilayani
			logging.From(c.Request.Context()).Warn("rate limit failed", "error", err)
			c.Next()
			return
		}
		c.Header("X-RateLimit-Limit", strconv.Itoa(perMinute)) // jatah per menit
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik client harus menunggu
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			// sama seperti handler: catat error, ErrorHandler yang menulis JSON-nya
			c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", "too many requests", nil))
			c.Abort() // hentikan rantai: handler tidak dijalankan
			return
		}
		c.Next()
	}
}
