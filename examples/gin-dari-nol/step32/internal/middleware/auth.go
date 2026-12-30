package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
	"toko/internal/service"
)

// Auth mewajibkan header "Authorization: Bearer <token>".
// Kalau token sah, ID user dititipkan lewat c.Set("user_id", ...).
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, err := auth.ParseToken(token)
		if err != nil { // tanda tangan salah, sudah kedaluwarsa, atau rusak
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Next()
	}
}

// unauthorized: catat AppError 401 lalu hentikan rantai. ErrorHandler yang menulis JSON-nya.
func unauthorized(c *gin.Context, message string) {
	c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", message, nil))
	c.Abort()
}
