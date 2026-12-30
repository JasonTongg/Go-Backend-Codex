**Kegunaan:** menyusun Gin untuk seluruh API: middleware yang dipakai semua route, jawaban untuk route yang tidak ada, lalu meminta setiap handler mendaftarkan route-nya. `NewRouter` dipanggil oleh Wire (lihat [di/wire_gen.go](#booking-project--internal-di-wire-gen-go)).

Middleware global berjalan sesuai urutan dipasang:

| No | Middleware | Tugas |
|---|---|---|
| 1 | `RequestID` | ID per request, dikirim balik di header `X-Request-Id` |
| 2 | `Logger(logger)` | satu baris log per request, membawa `request_id` |
| 3 | `ErrorHandler` | `c.Errors` dari handler menjadi response JSON |
| 4 | `Recovery` | panic menjadi `500 internal`, bukan koneksi yang putus |

- Urutan penting: `RequestID` dulu, karena `Logger` butuh ID-nya. `Logger` di luar `ErrorHandler` dan `Recovery`, jadi status yang dicatat adalah status akhir, termasuk 500 karena panic.
- `ErrorHandler` sebelum `Recovery`: panic sudah dijawab `Recovery` di dalam, jadi `ErrorHandler` melihat response sudah ditulis (`c.Writer.Written()`) dan tidak menulis dua kali.
- `gin.New()`: Gin kosong, tanpa Logger dan Recovery bawaan `gin.Default()` (dipakai sampai langkah 30). Keduanya diganti milik kita yang menulis lewat `slog` dan menjawab JSON.
- `r.NoRoute(middleware.NotFound)`: route yang tidak ada dijawab dengan bentuk error yang sama seperti error lain. Hasil asli langkah 32: `GET /tidak-ada` → 404 `{"error":{"code":"not_found","message":"route not found"}}`.
- `handler.JSONFieldNames()`: pesan validasi memakai nama field JSON (`email`), bukan nama field Go (`Email`).
- Penjaga dibuat sekali di sini, lalu diberikan ke handler: `requireLogin` (token JWT wajib), `RequireAdmin()` (role admin), dan `bookLimit` (rate limit `"book"`, `rate.book_per_minute` per user per menit). Setiap handler memilih sendiri route mana yang memakai penjaga apa:

| Handler | Route | Penjaga |
|---|---|---|
| `health` | `GET /healthz`, `GET /readyz` | - |
| `auth` | `POST /auth/register`, `POST /auth/login` | - |
| `events` | `GET /events`, `GET /events/:id` | - |
| `events` | `POST /events`, `PUT /events/:id` | `requireLogin` + `RequireAdmin` |
| `bookings` | `POST /events/:id/bookings` | `requireLogin` + `bookLimit` |
| `bookings` | `GET /events/:id/seats` | - |
| `bookings` | `GET /bookings`, `GET /bookings/:id`, `POST /bookings/:id/cancel` | `requireLogin` |
| `payments` | `POST /bookings/:id/pay` | `requireLogin` |
| `payments` | `POST /webhooks/payments` | - (dijaga tanda tangan HMAC di handler) |

- `bookLimit` dipasang setelah `requireLogin`, karena hitungannya per user (`UserID(c)`), dan user baru diketahui setelah token dicek.
- Health check didaftarkan setelah `r.Use`, jadi tetap mendapat `request_id` dan baris log (log `readiness: redis` di langkah 35 membawa `request_id`), tapi tidak butuh token dan tidak kena rate limit.

Lihat [Middleware](#gin--middleware) dan [Middleware HTTP & Respons 429](#rate-limit--middleware).

**Di slide:** dibuat di langkah 33 (dipindah dari `main.go`, dengan middleware dari langkah 31 dan 32, penjaga login dan admin dari langkah 25 dan 27, dan rate limit dari langkah 30), lalu `health.Register(r)` ditambah di langkah 35 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package server

import (
	"log/slog"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/middleware"
	"booking/internal/service"
)

// NewRouter memasang middleware global lalu route setiap handler
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
	// urutan penting: RequestID dulu (Logger butuh ID-nya), ErrorHandler sebelum Recovery
	r.Use(middleware.RequestID(), middleware.Logger(logger), middleware.ErrorHandler(), middleware.Recovery())
	r.NoRoute(middleware.NotFound)

	requireLogin := middleware.RequireLogin(authSvc)
	bookLimit := middleware.RateLimitPerUser(limiter, "book", rate.BookPerMinute)
	health.Register(r)
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
	bookings.Register(r, requireLogin, bookLimit)
	payments.Register(r, requireLogin)
	return r
}
```
