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
