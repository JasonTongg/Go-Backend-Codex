**Kegunaan:** menulis satu baris log terstruktur (`log/slog`) untuk setiap request, **setelah** request selesai, dan menyiapkan logger untuk kode lain yang berjalan di request itu.

| Status | Level log |
|---|---|
| 2xx, 3xx | `INFO` |
| 4xx | `WARN` |
| 5xx | `ERROR` |

- `log.With("request_id", ...)` membuat logger khusus request ini. Setiap baris yang ditulis lewat logger itu otomatis membawa `request_id`.
- `logging.With` menitipkan logger itu ke context request. Service, rate limit, dan `ErrorHandler` mengambilnya lagi dengan `logging.From(ctx)`, jadi semua log dari satu request bisa dicari dengan satu ID.
- Kode sebelum `c.Next()` berjalan sebelum handler; kode sesudahnya berjalan setelah handler selesai, jadi status dan lama waktunya sudah diketahui.
- `path` adalah alamat asli (`/products/3`), `route` adalah pola route (`/products/:id`). Alamat yang tidak punya route mendapat `route=""`.
- Formatnya `key=value` saat `server.mode` = `debug`, dan JSON saat `release` (diatur di `platform.NewLogger`).

Contoh asli dari slide (langkah 23, Redis sengaja dimatikan): dua baris dari service dan satu baris dari middleware ini punya `request_id` yang sama:

- `level=WARN msg="cache get failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp 127.0.0.1:16390: connect: connection refused"`
- `level=INFO msg=request request_id=0aab733d85afdc01 method=GET path=/products/3 route=/products/:id status=200 latency=843.679177ms`

Lihat [Middleware](#gin--middleware).

**Di slide:** dibuat di langkah 21 (middleware pertama), diganti `slog` dengan `request_id` di langkah 22, logger dititipkan ke context di langkah 23 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"

	"toko/internal/logging"
)

// Logger menulis satu baris log terstruktur (key=value) untuk setiap request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		// logger khusus request ini: setiap barisnya otomatis membawa request_id
		reqLog := log.With("request_id", c.GetString("request_id")) // diisi middleware RequestID
		// titipkan ke context, supaya service juga bisa memakainya (logging.From)
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), reqLog))
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx dan 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		reqLog.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // pola route, contoh /products/:id
			"status", status,
			"latency", time.Since(start),
		)
	}
}
```
