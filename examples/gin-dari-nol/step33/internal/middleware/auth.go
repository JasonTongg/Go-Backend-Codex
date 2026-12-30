package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
	"toko/internal/model"
	"toko/internal/service"
)

// Auth mewajibkan header "Authorization: Bearer <token>".
// Kalau token sah, ID dan role user dititipkan lewat c.Set.
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, role, err := auth.ParseToken(token)
		if err != nil { // tanda tangan salah, sudah kedaluwarsa, atau rusak
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Set("role", role)
		c.Next()
	}
}

// RequireAdmin: hanya admin yang boleh lewat. Dipasang sesudah Auth.
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			// 403: kami tahu siapa kamu (sudah login), tapi kamu tidak boleh
			c.Error(apperror.New(http.StatusForbidden, "forbidden", "admin only", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}

// unauthorized: catat AppError 401 lalu hentikan rantai. ErrorHandler yang menulis JSON-nya.
func unauthorized(c *gin.Context, message string) {
	c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", message, nil))
	c.Abort()
}
