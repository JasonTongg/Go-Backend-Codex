**What it is for:** requires login. The request must carry the header `Authorization: Bearer <token>`.

| Situation | Answer |
|---|---|
| no header, or it doesn't start with `Bearer ` | 401 `login required` |
| a wrong, broken, or expired token (`ParseToken` fails) | 401 `invalid or expired token` |
| a valid token | the user ID is stored with `c.Set("user_id", ...)`, then the handler runs |

- This middleware is only attached to write routes (product `POST`, `PUT`, `DELETE`, and uploads). `GET` works without login.
- `AbortWithStatusJSON` writes the response right away and stops the chain, so the handler doesn't run.

See [Middleware](#jwt--middleware) in the JWT material.

**In the slides:** created in step 20 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"toko/internal/service"
)

// Auth requires the header "Authorization: Bearer <token>".
// If the token is valid, the user ID is stored with c.Set("user_id", ...).
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, err := auth.ParseToken(token)
		if err != nil { // wrong signature, expired, or broken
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
