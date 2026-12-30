**What it is for:** two endpoints for the load balancer and the orchestrator (for example Kubernetes): `/healthz` answers "is this process still alive?", and `/readyz` answers "may buyers be sent here right now?".

| Endpoint | What is checked | On failure |
|---|---|---|
| `/healthz` (liveness) | nothing, being able to answer is enough | the process is restarted |
| `/readyz` (readiness) | PostgreSQL and Redis, at most 1 second | no requests are sent for now, but no restart |

- `/healthz` deliberately does not check the database. If the database is down, restarting every API server doesn't help; it only makes them all restart at once.
- The database is **required**: without it almost every request fails, so `503 unavailable`. Redis is **not required**: the cache and the rate limit are already fail-open, the server can still serve (only slower), so it stays `200` with status `degraded`.
- `context.WithTimeout(..., time.Second)`: a database that hangs doesn't make the check hang too.
- `h.db.DB()` takes the `*sql.DB` behind GORM, then `PingContext` sends one ping to PostgreSQL.
- Error details are only written to the log (through `logging.From`, with the `request_id`). The response only says `ok` or `down`, so the database address doesn't leak to the public.

Real result in step 35:

| Situation | `/healthz` | `/readyz` |
|---|---|---|
| everything up | 200 `{"status":"ok"}` | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |
| Redis down | | 200 `{"checks":{"database":"ok","redis":"down"},"status":"degraded"}` |
| PostgreSQL down | 200 `{"status":"ok"}` | 503 `{"checks":{"database":"down","redis":"ok"},"status":"unavailable"}` |
| PostgreSQL back up | | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |

With PostgreSQL down, the process still counts as alive (not restarted) but not ready (no buyers sent to it). See [Golang Gin: Server, Graceful Shutdown & Config](#gin--server).

**In the slides:** created in step 35 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package handler

import (
	"context"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/redis/go-redis/v9"
	"gorm.io/gorm"

	"booking/internal/logging"
)

// HealthHandler answers the load balancer / orchestrator's questions:
// "is this process alive?" (/healthz) and "can it receive requests?" (/readyz)
type HealthHandler struct {
	db  *gorm.DB
	rdb *redis.Client
}

func NewHealthHandler(db *gorm.DB, rdb *redis.Client) *HealthHandler {
	return &HealthHandler{db: db, rdb: rdb}
}

func (h *HealthHandler) Register(r gin.IRouter) {
	r.GET("/healthz", h.live)
	r.GET("/readyz", h.ready)
}

// live: just "the process still answers". It deliberately does NOT check the database:
// if the database is down, restarting the app does not help.
func (h *HealthHandler) live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}

// ready: check dependencies with a short timeout.
// Database is required (without it every request fails) -> 503.
// Redis is optional (cache and rate limit already fail open) -> still 200, status "degraded".
func (h *HealthHandler) ready(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), time.Second)
	defer cancel()
	log := logging.From(ctx)

	checks := gin.H{"database": "ok", "redis": "ok"}
	status, code := "ok", http.StatusOK

	sqlDB, err := h.db.DB()
	if err == nil {
		err = sqlDB.PingContext(ctx)
	}
	if err != nil {
		log.Error("readiness: database", "error", err) // details only in the log, not in the response
		checks["database"] = "down"
		status, code = "unavailable", http.StatusServiceUnavailable
	}
	if err := h.rdb.Ping(ctx).Err(); err != nil {
		log.Warn("readiness: redis", "error", err)
		checks["redis"] = "down"
		if code == http.StatusOK {
			status = "degraded"
		}
	}
	c.JSON(code, gin.H{"status": status, "checks": checks})
}
```
