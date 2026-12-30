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
