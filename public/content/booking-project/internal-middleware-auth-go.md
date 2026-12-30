**Kegunaan:** menjaga route yang butuh login (memesan, membayar, melihat booking) dan route khusus admin (membuat dan mengubah event). Handler di belakangnya cukup memanggil `middleware.UserID(c)` untuk tahu siapa yang sedang memesan.

| Fungsi | Tugas | Kalau gagal |
|---|---|---|
| `RequireLogin` | membaca `Authorization: Bearer <token>`, memeriksa token lewat `AuthService.ParseToken`, lalu menitipkan `userID` dan `role` ke context Gin | 401 `unauthorized` |
| `RequireAdmin` | memeriksa `role` yang diisi `RequireLogin` | 403 `forbidden` |
| `UserID` | membaca id user yang dititipkan `RequireLogin` | |

- `strings.CutPrefix`: header tanpa awalan `Bearer ` (atau tanpa header sama sekali) membuat `ok` bernilai false, jadi request ditolak.
- Gagal = `c.Error(apperror.New(...))` lalu `c.Abort()`. `Abort` menghentikan rantai, jadi handler di belakangnya tidak dijalankan. Response-nya ditulis `ErrorHandler`.
- Di router urutannya `login, admin, h.create`. `RequireAdmin` harus di belakang `RequireLogin`, karena `role` baru ada setelah token diperiksa.
- `role` ikut disimpan di dalam token, jadi middleware tidak membaca database di setiap request. Akibatnya: role yang diubah baru terasa setelah user login lagi.
- Middleware ini hanya memeriksa **siapa** user-nya dan apa **role**-nya. Apakah booking nomor 17 milik user ini diperiksa di [service/booking.go](#booking-project--internal-service-booking-go), karena booking-nya harus dibaca dulu.

Hasil asli di langkah 21 (budi dijadikan admin lewat `psql`):

| Request | Status | Response |
|---|---|---|
| `POST /events` tanpa token | 401 | `{"error":{"code":"unauthorized",...}}` |
| `POST /events` token ani | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` token lama budi | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` token budi setelah login lagi | 201 | `{"id":4,"name":"Festival Kopi",...,"quota":200,...}` |

Baris ketiga membuktikan catatan di atas: token lama budi masih membawa role `customer`. Lihat [Golang JWT: Middleware](#jwt--middleware).

**Di slide:** dibuat di langkah 20 (`RequireLogin` dan `UserID`), `RequireAdmin` dan `role` di langkah 21, lalu memakai `apperror` dan `c.Error` di langkah 24 ([API Booking Tiket: Dari Nol](#booking--slides)).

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

// RequireLogin: route di belakangnya hanya untuk request dengan header Authorization: Bearer <token> yang valid
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			_ = c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", "login required: send a valid Bearer token", err))
			c.Abort()
			return
		}
		c.Set("userID", id) // dibaca handler lewat UserID(c)
		c.Set("role", role)
		c.Next()
	}
}

// RequireAdmin dipasang setelah RequireLogin: user yang bukan admin mendapat 403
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

// UserID: id user yang sedang login (diisi RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
```
