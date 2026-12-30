**Kegunaan:** dua route untuk akun: `POST /auth/register` membuat user baru, dan `POST /auth/login` menukar email dan password dengan token JWT. Token itu dikirim client di header `Authorization: Bearer <token>` untuk memesan dan membayar.

- Handler hanya membaca JSON, memanggil `AuthService`, dan menulis jawaban. Hash bcrypt, pemeriksaan password, dan pembuatan token ada di [service/auth.go](#booking-project--internal-service-auth-go).
- `ShouldBindJSON` memeriksa tag `binding`: di `RegisterInput` email harus valid dan password 8 sampai 72 karakter (72 adalah batas bcrypt). Gagal → `badInput`, dijawab 400 oleh `ErrorHandler`.
- Error dari service diteruskan dengan `c.Error(err)`: `ErrEmailTaken` menjadi `409 email_taken`, `ErrBadLogin` menjadi `401 bad_login`. Login dengan email yang tidak terdaftar juga `bad_login`, jadi orang tidak bisa menebak email mana yang terdaftar.
- `register` menjawab user tanpa hash password, karena field itu bertag `json:"-"` di model.
- Route ini tidak memakai `RequireLogin`: orang harus bisa mendaftar dan login sebelum punya token.

Hasil asli di langkah 20:

| Request | Status | Response |
|---|---|---|
| `POST /auth/register` budi, `rahasia123` | 201 | `{"id":1,"email":"budi@example.com","created_at":"..."}` |
| `POST /auth/register` budi lagi | 409 | `{"error":{"code":"email_taken","message":"email is already registered"}}` |
| `POST /auth/register` ani, `pendek` | 400 | `{"error":{"code":"validation_failed","fields":{"password":"min=8"},...}}` |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxI...` |

Lihat [Golang JWT: Apa itu JWT](#jwt--pengantar).

**Di slide:** dibuat di langkah 20, lalu `failBind` dan `fail` diganti `badInput` dan `c.Error` di langkah 24 ([API Booking Tiket: Dari Nol](#booking--slides)).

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
	c.JSON(http.StatusOK, gin.H{"token": token}) // client mengirim token ini di header Authorization
}
```
