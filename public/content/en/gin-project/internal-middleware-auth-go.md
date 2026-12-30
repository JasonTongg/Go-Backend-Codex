**What it is for:** three middleware for access: who is logged in, login required, and admin required.

| Middleware | Used on | What it does |
|---|---|---|
| `Authenticate` | every route | no `Authorization` header: go on as a guest. A valid `Bearer <token>` header: the user ID and role are stored with `c.Set`. A wrong header or an expired token: 401 `invalid or expired token` |
| `RequireLogin` | product write routes and uploads | not logged in (no `user_id`): 401 `login required` |
| `RequireAdmin` | after `RequireLogin` | the role isn't `admin`: 403 `admin only` |

- 401 means "we don't know who you are". 403 means "we know who you are, but you're not allowed".
- `Authenticate` runs globally so the rate limit (`ByUser`) knows who the user is, even on `GET` routes open to guests.
- Every refusal goes through `c.Error(apperror...)` then `c.Abort()`: the handler doesn't run, and `ErrorHandler` writes the JSON, in the client's language.
- The role is read from the token, so a user who was just made an admin has to log in again (or refresh) to get a token with the new role.

See [Middleware](#jwt--middleware) in the JWT material.

**In the slides:** created in step 32, `RequireAdmin` added in step 33, then split into `Authenticate` and `RequireLogin` in step 34 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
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
```
