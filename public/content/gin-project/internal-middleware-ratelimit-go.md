**Kegunaan:** membatasi jumlah request per IP: `rate.per_minute` (60) per menit. Hitungannya disimpan di Redis lewat `redis_rate`, jadi tetap benar walaupun server dijalankan lebih dari satu.

| Keadaan | Jawaban |
|---|---|
| masih ada jatah | request lanjut, header `X-RateLimit-Remaining` berisi sisa jatah |
| jatah habis | 429 `rate_limited`, header `Retry-After` berisi berapa detik harus menunggu |
| Redis bermasalah | request tetap dilayani, error hanya dicatat di log |

- Key-nya IP client (`c.ClientIP()`), dan di Redis menjadi `rate:<ip>`. Saat dicoba dari mesin yang sama, key-nya `rate:::1` (`::1` adalah localhost IPv6).
- Router memanggil `SetTrustedProxies(nil)`, jadi IP ini tidak bisa dipalsukan lewat header `X-Forwarded-For`.
- Hasil asli: setelah jatah habis, response menjadi 429 dengan `Retry-After: 1`, karena 60 per menit berarti satu jatah baru setiap detik ([docs/curl.md](#gin-project--docs-curl-md)).

Lihat [Library: redis_rate](#rate-limit--library) dan [Middleware HTTP & Respons 429](#rate-limit--middleware).

**Di slide:** dibuat di langkah 18 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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

// RateLimit membatasi jumlah request per IP. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun server dijalankan lebih dari satu.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key = IP client; redis_rate sendiri menambah awalan "rate:" di Redis
		res, err := limiter.Allow(c.Request.Context(), c.ClientIP(), limit)
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis bermasalah: request tetap dilayani
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik client harus menunggu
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
