**Kegunaan:** tiga middleware untuk akses: siapa yang login, wajib login, dan wajib admin.

| Middleware | Dipasang di | Yang dilakukan |
|---|---|---|
| `Authenticate` | semua route | tanpa header `Authorization`: lanjut sebagai tamu. Header `Bearer <token>` yang sah: ID dan role user disimpan dengan `c.Set`. Header salah atau token kedaluwarsa: 401 `invalid or expired token` |
| `RequireLogin` | route tulis produk dan upload | belum login (tidak ada `user_id`): 401 `login required` |
| `RequireAdmin` | sesudah `RequireLogin` | role bukan `admin`: 403 `admin only` |

- 401 artinya "kami tidak tahu siapa kamu". 403 artinya "kami tahu siapa kamu, tapi kamu tidak boleh".
- `Authenticate` dipasang global supaya rate limit (`ByUser`) tahu siapa user-nya, termasuk di route `GET` yang boleh untuk tamu.
- Semua penolakan lewat `c.Error(apperror...)` lalu `c.Abort()`: handler tidak dijalankan, dan `ErrorHandler` yang menulis JSON-nya, dalam bahasa client.
- Role dibaca dari token, jadi user yang baru dijadikan admin harus login lagi (atau refresh) untuk mendapat token dengan role baru.

Lihat [Middleware](#jwt--middleware) di materi JWT.

**Di slide:** dibuat di langkah 32, `RequireAdmin` ditambah di langkah 33, lalu dipecah menjadi `Authenticate` dan `RequireLogin` di langkah 34 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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

// Authenticate dipasang untuk semua route: kalau ada header
// "Authorization: Bearer <token>" yang sah, ID dan role user dititipkan lewat c.Set.
// Tanpa header, request jalan terus sebagai tamu.
func Authenticate(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		header := c.GetHeader("Authorization")
		if header == "" {
			c.Next() // tamu
			return
		}
		token, ok := strings.CutPrefix(header, "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "invalid or expired token")
			return
		}
		userID, role, err := auth.ParseToken(token)
		if err != nil { // tanda tangan salah, sudah kedaluwarsa, atau rusak
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Set("role", role)
		c.Next()
	}
}

// RequireLogin: hanya user yang sudah login (diisi Authenticate) yang boleh lewat
func RequireLogin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if _, ok := c.Get("user_id"); !ok {
			unauthorized(c, "login required")
			return
		}
		c.Next()
	}
}

// RequireAdmin: hanya admin yang boleh lewat. Dipasang sesudah RequireLogin.
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			// 403: kami tahu siapa kamu (sudah login), tapi kamu tidak boleh
			c.Error(apperror.New(http.StatusForbidden, "forbidden", "admin only", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}

// unauthorized: catat AppError 401 lalu hentikan rantai. ErrorHandler yang menulis JSON-nya.
func unauthorized(c *gin.Context, message string) {
	c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", message, nil))
	c.Abort()
}
```
