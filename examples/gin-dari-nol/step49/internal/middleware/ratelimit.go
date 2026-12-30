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

// RateLimit membatasi jumlah request. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun server dijalankan lebih dari satu.
// name memisahkan hitungan: "api" untuk semua request, "login" khusus login.
// by menjawab "hitungan ini milik siapa?": ByIP atau ByUser.
func RateLimit(limiter *redis_rate.Limiter, name string, perMinute int, by func(*gin.Context) string) gin.HandlerFunc {
	limit := redis_rate.PerMinute(perMinute)
	return func(c *gin.Context) {
		// key "<name>:<by>"; redis_rate menambah awalan "rate:", contoh di Redis: rate:api:user:1
		res, err := limiter.Allow(c.Request.Context(), name+":"+by(c), limit)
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

// ByIP: hitungan per IP client
func ByIP(c *gin.Context) string {
	return "ip:" + c.ClientIP()
}

// ByUser: hitungan per user kalau sudah login (diisi Authenticate), per IP kalau tamu.
// User yang memakai IP yang sama (satu kantor, satu Wi-Fi) tidak saling menghabiskan jatah.
func ByUser(c *gin.Context) string {
	if id, ok := c.Get("user_id"); ok {
		return fmt.Sprintf("user:%d", id)
	}
	return ByIP(c)
}
