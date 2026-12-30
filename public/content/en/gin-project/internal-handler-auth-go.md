**What it is for:** the `/auth` routes: register, login, refresh, and logout. They all read a JSON body, then call `AuthService`.

| Route | Body | On success |
|---|---|---|
| `POST /auth/register` | `email`, `password` | 201 + the user, without the password hash |
| `POST /auth/login` | `email`, `password` | 200 + `access_token`, `refresh_token`, `token_type`, `expires_in` |
| `POST /auth/refresh` | `refresh_token` | 200 + a new pair of tokens; the old refresh token stops working |
| `POST /auth/logout` | `refresh_token` | 204 with no body; the refresh token is deleted |

- Only `/auth/login` uses `loginLimit`: a per-IP rate limit stricter than the general one, put there by the router. The per-email limit lives in `AuthService`.
- The register response holds no password hash, because of the `json:"-"` tag in `model.User`.
- The client sends the access token in the `Authorization: Bearer <token>` header. The refresh token is only sent to `/auth/refresh` and `/auth/logout`.

See [Access Tokens & Refresh Tokens](#jwt--refresh-token) and [Logout & Revoking Tokens](#jwt--logout-revoke).

**In the slides:** created in step 29 (register and login), the login rate limit in step 31, the JWT in step 32, refresh and logout in step 35 ([Online Shop API: From Zero](#dari-nol--slides)).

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

// Register adds the /auth routes. loginLimit: a rate limit just for login.
func (h *AuthHandler) Register(r gin.IRouter, loginLimit gin.HandlerFunc) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", loginLimit, h.login)
	g.POST("/refresh", h.refresh)
	g.POST("/logout", h.logout)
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
	tokens, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, tokens) // the client stores both tokens
}

func (h *AuthHandler) refresh(c *gin.Context) {
	var in model.RefreshInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	tokens, err := h.svc.Refresh(c.Request.Context(), in.RefreshToken)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, tokens)
}

func (h *AuthHandler) logout(c *gin.Context) {
	var in model.RefreshInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	if err := h.svc.Logout(c.Request.Context(), in.RefreshToken); err != nil {
		c.Error(err)
		return
	}
	c.Status(http.StatusNoContent) // 204: success, no body
}
```
