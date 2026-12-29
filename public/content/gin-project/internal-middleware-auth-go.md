**Kegunaan:** mewajibkan login. Request harus membawa header `Authorization: Bearer <token>`.

| Keadaan | Jawaban |
|---|---|
| tidak ada header, atau tidak diawali `Bearer ` | 401 `login required` |
| token salah, rusak, atau kedaluwarsa (`ParseToken` gagal) | 401 `invalid or expired token` |
| token sah | ID user disimpan dengan `c.Set("user_id", ...)`, lalu lanjut ke handler |

- Middleware ini hanya dipasang di route tulis (`POST`, `PUT`, `DELETE` produk, dan upload). `GET` boleh tanpa login.
- `AbortWithStatusJSON` langsung menulis response dan menghentikan rantai, jadi handler tidak dijalankan.

Lihat [Middleware](#jwt--middleware) di materi JWT.

**Di slide:** dibuat di langkah 20 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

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

func unauthorized(c *gin.Context, message string) {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
		"code": "unauthorized", "message": message,
	}})
}
```
