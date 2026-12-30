**What it is for:** sets up Gin for the whole API: the middleware every route uses, the answer for routes that don't exist, and then asks each handler to register its routes. `NewRouter` is called by Wire (see [di/wire_gen.go](#booking-project--internal-di-wire-gen-go)).

Global middleware runs in the order it is added:

| No | Middleware | Job |
|---|---|---|
| 1 | `RequestID` | an ID per request, sent back in the `X-Request-Id` header |
| 2 | `Logger(logger)` | one log line per request, carrying `request_id` |
| 3 | `ErrorHandler` | turns `c.Errors` from handlers into a JSON response |
| 4 | `Recovery` | a panic becomes `500 internal`, not a dropped connection |

- The order matters: `RequestID` first, because `Logger` needs its ID. `Logger` sits outside `ErrorHandler` and `Recovery`, so the status it logs is the final one, including a 500 caused by a panic.
- `ErrorHandler` before `Recovery`: a panic is already answered by `Recovery` inside, so `ErrorHandler` sees the response has been written (`c.Writer.Written()`) and does not write twice.
- `gin.New()`: an empty Gin, without the built-in Logger and Recovery of `gin.Default()` (used up to step 30). Both are replaced by ours, which log through `slog` and answer in JSON.
- `r.NoRoute(middleware.NotFound)`: a route that doesn't exist gets the same error shape as every other error. Real result from step 32: `GET /tidak-ada` → 404 `{"error":{"code":"not_found","message":"route not found"}}`.
- `handler.JSONFieldNames()`: validation messages use the JSON field name (`email`), not the Go field name (`Email`).
- The guards are built once here, then handed to the handlers: `requireLogin` (a JWT token is required), `RequireAdmin()` (admin role), and `bookLimit` (rate limit `"book"`, `rate.book_per_minute` per user per minute). Each handler decides which route uses which guard:

| Handler | Route | Guard |
|---|---|---|
| `health` | `GET /healthz`, `GET /readyz` | - |
| `auth` | `POST /auth/register`, `POST /auth/login` | - |
| `events` | `GET /events`, `GET /events/:id` | - |
| `events` | `POST /events`, `PUT /events/:id` | `requireLogin` + `RequireAdmin` |
| `bookings` | `POST /events/:id/bookings` | `requireLogin` + `bookLimit` |
| `bookings` | `GET /events/:id/seats` | - |
| `bookings` | `GET /bookings`, `GET /bookings/:id`, `POST /bookings/:id/cancel` | `requireLogin` |
| `payments` | `POST /bookings/:id/pay` | `requireLogin` |
| `payments` | `POST /webhooks/payments` | - (guarded by the HMAC signature in the handler) |

- `bookLimit` comes after `requireLogin`, because it counts per user (`UserID(c)`), and the user is only known once the token has been checked.
- The health checks are registered after `r.Use`, so they still get a `request_id` and a log line (the `readiness: redis` log in step 35 carries a `request_id`), but they need no token and are not rate limited.

See [Middleware](#gin--middleware) and [HTTP Middleware & 429 Responses](#rate-limit--middleware).

**In the slides:** created in step 33 (moved out of `main.go`, with the middleware from steps 31 and 32, the login and admin guards from steps 25 and 27, and the rate limit from step 30), then `health.Register(r)` was added in step 35 ([Ticket Booking API: From Zero](#booking--slides)).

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

// NewRouter installs the global middleware and then each handler's routes
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
	// order matters: RequestID first (Logger needs its ID), ErrorHandler before Recovery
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
