package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"

	"toko/internal/logging"
)

// Logger writes one structured log line (key=value) for every request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		// a logger just for this request: every line carries request_id automatically
		reqLog := log.With("request_id", c.GetString("request_id")) // set by the RequestID middleware
		// store it in the context, so services can use it too (logging.From)
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), reqLog))
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx and 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		reqLog.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // route pattern, e.g. /products/:id
			"status", status,
			"latency", time.Since(start),
		)
	}
}
