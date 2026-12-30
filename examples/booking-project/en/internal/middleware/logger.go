package middleware

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/logging"
)

// Logger records one line per request. A logger that carries request_id is stored
// in the request context, so logs from services and repositories carry the same request_id.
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
