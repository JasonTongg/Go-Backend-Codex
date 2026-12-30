package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"booking/internal/apperror"
	"booking/internal/model"
	"booking/internal/service"
)

// RequireLogin: routes behind it are only for requests with a valid Authorization: Bearer <token> header
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			_ = c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", "login required: send a valid Bearer token", err))
			c.Abort()
			return
		}
		c.Set("userID", id) // read by handlers via UserID(c)
		c.Set("role", role)
		c.Next()
	}
}

// RequireAdmin goes after RequireLogin: users who are not admins get 403
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			_ = c.Error(apperror.New(http.StatusForbidden, "forbidden", "admin only", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}

// UserID: the id of the logged-in user (set by RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
