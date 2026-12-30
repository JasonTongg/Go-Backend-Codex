package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
	"toko/internal/model"
	"toko/internal/service"
)

// Authenticate runs for every route: if there is a valid header
// "Authorization: Bearer <token>", the user ID and role are stored with c.Set.
// Without the header, the request goes on as a guest.
func Authenticate(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		header := c.GetHeader("Authorization")
		if header == "" {
			c.Next() // guest
			return
		}
		token, ok := strings.CutPrefix(header, "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "invalid or expired token")
			return
		}
		userID, role, err := auth.ParseToken(token)
		if err != nil { // wrong signature, expired, or broken
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Set("role", role)
		c.Next()
	}
}

// RequireLogin: only users who are logged in (set by Authenticate) may pass
func RequireLogin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if _, ok := c.Get("user_id"); !ok {
			unauthorized(c, "login required")
			return
		}
		c.Next()
	}
}

// RequireAdmin: only admins may pass. Placed after RequireLogin.
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			// 403: we know who you are (logged in), but you are not allowed
			c.Error(apperror.New(http.StatusForbidden, "forbidden", "admin only", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}

// unauthorized: record a 401 AppError, then stop the chain. ErrorHandler writes the JSON.
func unauthorized(c *gin.Context, message string) {
	c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", message, nil))
	c.Abort()
}
