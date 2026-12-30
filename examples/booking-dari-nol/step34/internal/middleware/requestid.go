package middleware

import (
	"crypto/rand"
	"regexp"

	"github.com/gin-gonic/gin"
)

// validID: ID dari client hanya dipakai kalau pendek dan aman ditulis ke log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID memberi setiap request satu ID. ID dari header X-Request-ID dipakai kalau ada
// (misalnya dari load balancer), kalau tidak dibuat baru. ID ikut dikirim di response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 huruf acak
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
