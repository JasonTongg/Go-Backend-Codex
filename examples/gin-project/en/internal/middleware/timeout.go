package middleware

import (
	"context"
	"time"

	"github.com/gin-gonic/gin"
)

// Timeout gives every request a time limit. Database and Redis calls that use
// c.Request.Context() stop automatically when the time runs out.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // required: release the timer when the request ends
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
