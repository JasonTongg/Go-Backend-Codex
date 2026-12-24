package middleware

import (
	"context"
	"time"

	"github.com/gin-gonic/gin"
)

// Timeout memberi setiap request batas waktu. Database dan Redis yang memakai
// c.Request.Context() otomatis berhenti saat batas waktunya habis.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // wajib: lepaskan timer saat request selesai
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
