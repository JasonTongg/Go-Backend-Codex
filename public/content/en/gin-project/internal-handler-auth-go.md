**What it is for:** the `/auth/register` and `/auth/login` routes. Both read a `model.AuthInput` body, then call `AuthService`.

| Route | On success | Real response |
|---|---|---|
| `POST /auth/register` | 201 | `{"id":1,"email":"budi@example.com"}` |
| `POST /auth/login` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIs..."}` (shortened) |

- The register response holds no password hash, because of the `json:"-"` tag in `model.User`.
- The client keeps the token and sends it in the `Authorization: Bearer <token>` header for routes that require login.

**In the slides:** created in step 19, login returns a token since step 20 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// AuthHandler: the /auth routes for register and login
type AuthHandler struct {
	svc *service.AuthService
}

func NewAuthHandler(svc *service.AuthService) *AuthHandler {
	return &AuthHandler{svc: svc}
}

func (h *AuthHandler) Register(r gin.IRouter) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, u)
}

func (h *AuthHandler) login(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	token, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"token": token}) // the client keeps this token
}
```
