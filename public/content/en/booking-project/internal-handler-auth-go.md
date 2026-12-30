**What it is for:** two account routes: `POST /auth/register` creates a new user, and `POST /auth/login` trades an email and password for a JWT. The client sends that token in the `Authorization: Bearer <token>` header to book and pay.

- The handler only reads the JSON, calls `AuthService`, and writes the answer. The bcrypt hash, the password check, and building the token live in [service/auth.go](#booking-project--internal-service-auth-go).
- `ShouldBindJSON` checks the `binding` tags: in `RegisterInput` the email must be valid and the password 8 to 72 characters (72 is the bcrypt limit). Failure → `badInput`, answered 400 by `ErrorHandler`.
- Errors from the service are passed on with `c.Error(err)`: `ErrEmailTaken` becomes `409 email_taken`, `ErrBadLogin` becomes `401 bad_login`. A login with an unregistered email is also `bad_login`, so nobody can guess which emails are registered.
- `register` answers with the user without the password hash, because that field has the `json:"-"` tag in the model.
- These routes don't use `RequireLogin`: people must be able to register and log in before they have a token.

Real result in step 25:

| Request | Status | Response |
|---|---|---|
| `POST /auth/register` budi, `rahasia123` | 201 | `{"id":1,"email":"budi@example.com","created_at":"..."}` |
| `POST /auth/register` budi again | 409 | `{"error":{"code":"email_taken","message":"email is already registered"}}` |
| `POST /auth/register` ani, `pendek` | 400 | `{"error":{"code":"validation_failed","fields":{"password":"min=8"},...}}` |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxI...` |

See [Golang JWT: What Is a JWT](#jwt--pengantar).

**In the slides:** created in step 24, then `failBind` and `fail` replaced by `badInput` and `c.Error` in step 32 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type AuthHandler struct {
	svc *service.AuthService
}

func NewAuthHandler(svc *service.AuthService) *AuthHandler {
	return &AuthHandler{svc: svc}
}

func (h *AuthHandler) Register(r *gin.Engine) {
	r.POST("/auth/register", h.register)
	r.POST("/auth/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.RegisterInput
	if err := c.ShouldBindJSON(&in); err != nil {
		badInput(c, err)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, u)
}

func (h *AuthHandler) login(c *gin.Context) {
	var in model.LoginInput
	if err := c.ShouldBindJSON(&in); err != nil {
		badInput(c, err)
		return
	}
	token, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"token": token}) // the client sends this token in the Authorization header
}
```
