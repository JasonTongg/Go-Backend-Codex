**Kegunaan:** menulis satu baris log terstruktur (`key=value`, dengan `log/slog`) untuk setiap request, **setelah** request selesai.

| Status | Level log |
|---|---|
| 2xx, 3xx | `INFO` |
| 4xx | `WARN` |
| 5xx | `ERROR` |

- Kode sebelum `c.Next()` berjalan sebelum handler; kode sesudahnya berjalan setelah handler selesai, jadi status dan lama waktunya sudah diketahui.
- `path` adalah alamat asli (`/products/1`), `route` adalah pola route (`/products/:id`). Alamat yang tidak punya route mendapat `route=""`.

Contoh baris asli dari server: `time=2026-12-29T11:45:54.948+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=1.97306ms request_id=edac2a62436de5de`

**Di slide:** dibuat di langkah 12 (middleware pertama), diganti `slog` di langkah 13 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"
)

// Logger menulis satu baris log terstruktur (key=value) untuk setiap request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx dan 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // pola route, contoh /products/:id
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"), // diisi middleware RequestID
		)
	}
}
```
