**Kegunaan:** route `/auth/register` dan `/auth/login`. Keduanya membaca body `model.AuthInput`, lalu memanggil `AuthService`.

| Route | Berhasil | Response asli |
|---|---|---|
| `POST /auth/register` | 201 | `{"id":1,"email":"budi@example.com"}` |
| `POST /auth/login` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIs..."}` (dipendekkan) |

- Response register tidak berisi hash password karena tag `json:"-"` di `model.User`.
- Client menyimpan token, lalu mengirimnya di header `Authorization: Bearer <token>` untuk route yang wajib login.

**Di slide:** dibuat di langkah 19, login mengembalikan token sejak langkah 20 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
	c.JSON(http.StatusOK, gin.H{"token": token}) // client menyimpan token ini
}
```
