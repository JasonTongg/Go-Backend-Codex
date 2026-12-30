package middleware

import (
	"crypto/rand"
	"regexp"

	"github.com/gin-gonic/gin"
)

// validID: an ID from the client is only used if it is short and safe to write to the log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID gives every request an ID. The ID from the X-Request-ID header is used if present
// (e.g. from a load balancer), otherwise a new one is made. The ID is also sent in the response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 random characters
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
