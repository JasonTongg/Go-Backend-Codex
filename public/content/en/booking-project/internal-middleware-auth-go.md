**What it is for:** guards the routes that need a login (booking, paying, viewing bookings) and the admin-only routes (creating and editing events). The handler behind it just calls `middleware.UserID(c)` to know who is booking.

| Function | Job | On failure |
|---|---|---|
| `RequireLogin` | reads `Authorization: Bearer <token>`, checks the token with `AuthService.ParseToken`, then stores `userID` and `role` in the Gin context | 401 `unauthorized` |
| `RequireAdmin` | checks the `role` filled in by `RequireLogin` | 403 `forbidden` |
| `UserID` | reads the user id stored by `RequireLogin` | |

- `strings.CutPrefix`: a header without the `Bearer ` prefix (or no header at all) makes `ok` false, so the request is rejected.
- Failure = `c.Error(apperror.New(...))` then `c.Abort()`. `Abort` stops the chain, so the handler behind it does not run. The response is written by `ErrorHandler`.
- In the router the order is `login, admin, h.create`. `RequireAdmin` must come after `RequireLogin`, because `role` only exists once the token has been checked.
- `role` is stored inside the token, so the middleware doesn't read the database on every request. The cost: a changed role only takes effect after the user logs in again.
- This middleware only checks **who** the user is and what their **role** is. Whether booking 17 belongs to this user is checked in [service/booking.go](#booking-project--internal-service-booking-go), because the booking has to be read first.

Real result in step 27 (budi made admin through `psql`):

| Request | Status | Response |
|---|---|---|
| `POST /events` without a token | 401 | `{"error":{"code":"unauthorized",...}}` |
| `POST /events` with ani's token | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` with budi's old token | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` with budi's token after logging in again | 201 | `{"id":4,"name":"Festival Kopi",...,"quota":200,...}` |

The third row proves the note above: budi's old token still carries the `customer` role. See [Golang JWT: Middleware](#jwt--middleware).

**In the slides:** created in step 25 (`RequireLogin` and `UserID`), `RequireAdmin` and `role` in step 27, then switched to `apperror` and `c.Error` in step 32 ([Ticket Booking API: From Zero](#booking--slides)).

```go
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
```
