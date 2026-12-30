**Kegunaan:** menulis satu baris log `slog` untuk setiap request (method, path, status, lama waktunya), dan menitipkan logger yang membawa `request_id` ke context request, supaya semua log lain dari request itu bisa dicari dengan ID yang sama.

- Kode sebelum `c.Next()` berjalan sebelum handler: membuat logger `l` dengan `request_id`, lalu menitipkannya lewat `logging.With`. `c.Request.WithContext` membuat request dengan context baru itu, jadi service yang menerima `c.Request.Context()` ikut mendapat logger-nya.
- Kode sesudah `c.Next()` berjalan setelah handler (dan `ErrorHandler`) selesai, jadi `status` dan `latency` sudah diketahui.
- `c.GetString("requestID")` diisi middleware `RequestID`. Karena itu di router `RequestID` dipasang sebelum `Logger`.
- Semua request dicatat dengan level `INFO`, termasuk yang 500. Penyebab error-nya ada di baris `ERROR` terpisah dari `ErrorHandler`, dengan `request_id` yang sama.
- Bentuk log (`key=value` atau JSON) ditentukan oleh `base`, logger yang dibuat [platform/platform.go](#booking-project--internal-platform-platform-go) sesuai `server.mode`.

Hasil asli di langkah 24, `GET /events` saat PostgreSQL dimatikan:

- `time=2026-12-29T15:50:08.358+07:00 level=ERROR msg="request failed" request_id=S26XS5LNZBG2JUFG5XP7FBJY42 error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"`
- `time=2026-12-29T15:50:08.358+07:00 level=INFO msg=request request_id=S26XS5LNZBG2JUFG5XP7FBJY42 method=GET path=/events status=500 latency=323.568µs`

Baris pertama ditulis `ErrorHandler`, baris kedua oleh middleware ini. Pembeli melaporkan ID dari header `X-Request-Id`, dan `grep S26XS5LNZBG2JUFG5XP7FBJY42` menemukan keduanya. Lihat [Golang Gin: Middleware](#gin--middleware).

**Di slide:** dibuat di langkah 24, menggantikan log bawaan `gin.Default()` yang tidak punya penanda request ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/logging"
)

// Logger mencatat satu baris per request. Logger yang sudah membawa request_id dititipkan
// ke context request, jadi log dari service dan repository ikut membawa request_id yang sama.
func Logger(base *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		l := base.With("request_id", c.GetString("requestID"))
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), l))

		c.Next()

		l.Info("request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"status", c.Writer.Status(),
			"latency", time.Since(start),
		)
	}
}
```
