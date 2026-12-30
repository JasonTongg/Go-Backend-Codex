package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

// RequireLogin: route di belakangnya hanya untuk request dengan header Authorization: Bearer <token> yang valid
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
		c.Set("userID", id) // dibaca handler lewat UserID(c)
		c.Set("role", role)
		c.Next()
	}
}

// RequireAdmin dipasang setelah RequireLogin: user yang bukan admin mendapat 403
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": gin.H{
				"code": "forbidden", "message": "admin only",
			}})
			return
		}
		c.Next()
	}
}

// UserID: id user yang sedang login (diisi RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
