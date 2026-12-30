**Kegunaan:** membatasi satu user paling banyak `rate.book_per_minute` (10) request booking per menit, supaya satu orang dengan skrip tidak bisa menahan ratusan kursi dalam hitungan detik (cara kerja calo dengan bot). Kelebihannya dijawab `429 Too Many Requests`.

| Keadaan | Jawaban |
|---|---|
| masih ada jatah | request lanjut, header `X-RateLimit-Remaining` berisi sisa jatah |
| jatah habis | 429 `rate_limited` lewat `c.Error`, header `Retry-After` berisi berapa detik harus menunggu (dibulatkan ke atas) |
| Redis bermasalah | request tetap dilayani (**fail-open**), error dicatat di log dengan `request_id` |

- Per user, bukan per IP: route booking sudah wajib login, dan pembeli yang memakai satu Wi-Fi tidak saling menghabiskan jatah. Karena butuh `UserID(c)`, middleware ini dipasang **setelah** `RequireLogin`: `r.POST("/events/:id/bookings", auth, limit, h.book)`.
- Key-nya `booking:<name>:user:<id>`, misalnya `booking:book:user:3`. `name` membedakan route kalau nanti ada limit lain. `redis_rate` menambah awalan `rate:` sendiri.
- Hitungannya disimpan di Redis, bukan di memori. Kalau API berjalan di tiga server, jatahnya tetap 10 per menit, bukan 30.
- Fail-open: rate limit melindungi, tapi tidak boleh membuat seluruh booking mati hanya karena Redis bermasalah.

Hasil asli di langkah 30: ani mengirim 100 request booking (10 sekaligus) dan hanya 10 yang berhasil (`10 201`, `90 429`). Request berikutnya dijawab `HTTP/1.1 429 Too Many Requests` dengan header `Retry-After: 6` dan `X-Ratelimit-Remaining: 0`, dan body `{"error":{"code":"rate_limited","message":"too many requests, try again later"}}`.

Budi memesan di saat yang sama dan tidak terpengaruh: `201` dengan `X-Ratelimit-Remaining: 9`. Key di Redis: `rate:booking:book:user:1` dan `rate:booking:book:user:3`. Lihat [Library: redis_rate](#rate-limit--library) dan [Middleware HTTP & Respons 429](#rate-limit--middleware).

**Di slide:** dibuat di langkah 30, lalu memakai `logging.From` di langkah 31 dan `apperror` di langkah 32 ([API Booking Tiket: Dari Nol](#booking--slides)).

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

// RateLimitPerUser: satu user paling banyak perMinute request per menit untuk route ini.
// Dipasang setelah RequireLogin, karena butuh id user. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun API berjalan di beberapa server.
func RateLimitPerUser(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := fmt.Sprintf("booking:%s:user:%d", name, UserID(c)) // redis_rate menambah awalan "rate:"
		res, err := limiter.Allow(c.Request.Context(), key, redis_rate.PerMinute(perMinute))
		if err != nil {
			logging.From(c.Request.Context()).Warn("rate limit skipped", "error", err) // Redis bermasalah: request tetap dilayani
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik lagi boleh mencoba (dibulatkan ke atas)
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			_ = c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", "too many requests, try again later", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}
```
