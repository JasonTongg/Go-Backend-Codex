**Kegunaan:** route `/auth`: register, login, refresh, dan logout. Semuanya membaca body JSON, lalu memanggil `AuthService`.

| Route | Body | Berhasil |
|---|---|---|
| `POST /auth/register` | `email`, `password` | 201 + user, tanpa hash password |
| `POST /auth/login` | `email`, `password` | 200 + `access_token`, `refresh_token`, `token_type`, `expires_in` |
| `POST /auth/refresh` | `refresh_token` | 200 + pasangan token baru; refresh token lama tidak berlaku lagi |
| `POST /auth/logout` | `refresh_token` | 204 tanpa body; refresh token dihapus |

- Hanya `/auth/login` yang memakai `loginLimit`: rate limit per IP yang lebih ketat dari batas umum, dipasang oleh router. Batas per email ada di `AuthService`.
- Response register tidak berisi hash password karena tag `json:"-"` di `model.User`.
- Client mengirim access token di header `Authorization: Bearer <token>`. Refresh token hanya dikirim ke `/auth/refresh` dan `/auth/logout`.

Lihat [Access Token & Refresh Token](#jwt--refresh-token) dan [Logout & Mencabut Token](#jwt--logout-revoke).

**Di slide:** dibuat di langkah 29 (register dan login), rate limit login di langkah 31, token JWT di langkah 32, refresh dan logout di langkah 35 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// AuthHandler: route /auth untuk register dan login
type AuthHandler struct {
	svc *service.AuthService
}

func NewAuthHandler(svc *service.AuthService) *AuthHandler {
	return &AuthHandler{svc: svc}
}

// Register mendaftarkan route /auth. loginLimit: rate limit khusus login.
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
	c.JSON(http.StatusOK, tokens) // client menyimpan kedua token ini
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
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
```
