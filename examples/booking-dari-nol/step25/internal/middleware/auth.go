package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"booking/internal/service"
)

// RequireLogin: route di belakangnya hanya untuk request dengan header Authorization: Bearer <token> yang valid
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
		c.Set("userID", id) // dibaca handler lewat UserID(c)
		c.Next()
	}
}

// UserID: id user yang sedang login (diisi RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
