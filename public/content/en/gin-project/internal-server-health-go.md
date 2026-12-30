**What it is for:** answers two questions from a load balancer (or Docker and Kubernetes): "is this process still alive?" and "is it ready for requests?".

| Route | Method | 200 | 503 |
|---|---|---|---|
| `GET /healthz` | `Live` | as long as the process can answer: `{"status":"ok"}` | never |
| `GET /readyz` | `Ready` | the database and Redis answer: `{"database":"ok","redis":"ok","status":"ok"}` | one of them is down (`"down"`, status `"unavailable"`), or the server is stopping: `{"status":"shutting_down"}` |

- **Liveness** (`/healthz`) and **readiness** (`/readyz`) are kept apart on purpose. If PostgreSQL is down, the process doesn't need a restart (`/healthz` stays 200), but requests shouldn't be sent here for now (`/readyz` 503).
- The pings use a context with a 1-second limit, so a check never hangs.
- Every failure is logged with `slog.Warn("readiness check failed", ...)`.
- `draining` is an `atomic.Bool`: written once by `main` through `Drain`, read by many requests at the same time, without a mutex.
- `NewHealth` takes the `*sql.DB` behind GORM (`db.DB()`), because `database/sql` is enough for a ping.

Real result with PostgreSQL stopped: `/readyz` answered `{"database":"down","redis":"ok","status":"unavailable"}` (503), `/healthz` stayed `{"status":"ok"}` (200), and the log said `level=WARN msg="readiness check failed" check=database error="driver: bad connection"`.

```anim
{
  "title": "/healthz and /readyz while PostgreSQL is down",
  "layout": "flow",
  "nodes": [
    {"id": "lb", "label": "load balancer"},
    {"id": "live", "label": "/healthz", "sub": "`Live`"},
    {"id": "ready", "label": "/readyz", "sub": "`Ready`"},
    {"id": "pg", "label": "PostgreSQL", "sub": "down"}
  ],
  "edges": [
    {"from": "lb", "to": "live"},
    {"from": "live", "to": "ready"},
    {"from": "ready", "to": "pg", "label": "ping 1 s"}
  ],
  "steps": [
    {"nodes": ["lb", "live"], "edges": ["lb>live"], "token": {"edge": "lb>live", "label": "GET"}, "text": "`/healthz` only asks \"is the process alive?\": the answer is 200, so the process is not restarted."},
    {"nodes": ["ready"], "edges": ["live>ready"], "token": {"edge": "live>ready", "label": "GET"}, "text": "`/readyz` asks \"ready for requests?\"."},
    {"nodes": ["pg"], "edges": ["ready>pg"], "token": {"edge": "ready>pg", "label": "ping"}, "text": "The ping to PostgreSQL fails: `/readyz` answers 503 and the load balancer stops sending requests to this server until the database is back."}
  ]
}
```

See [Server, Graceful Shutdown & Configuration](#gin--server).

**In the slides:** created in step 46 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package server

import (
	"context"
	"database/sql"
	"log/slog"
	"net/http"
	"sync/atomic"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/redis/go-redis/v9"
	"gorm.io/gorm"
)

// Health answers the load balancer's questions: "is this server alive? ready for requests?"
type Health struct {
	db       *sql.DB
	rdb      *redis.Client
	draining atomic.Bool // true once the server starts stopping
}

func NewHealth(db *gorm.DB, rdb *redis.Client) (*Health, error) {
	sqlDB, err := db.DB()
	if err != nil {
		return nil, err
	}
	return &Health{db: sqlDB, rdb: rdb}, nil
}

// Live: GET /healthz. As long as the process can answer, the answer is 200.
func (h *Health) Live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}

// Ready: GET /readyz. 200 only when the database and Redis answer,
// and the server is not stopping. Otherwise 503: do not send requests here for now.
func (h *Health) Ready(c *gin.Context) {
	if h.draining.Load() {
		c.JSON(http.StatusServiceUnavailable, gin.H{"status": "shutting_down"})
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), time.Second)
	defer cancel()
	res := gin.H{"status": "ok", "database": "ok", "redis": "ok"}
	status := http.StatusOK
	if err := h.db.PingContext(ctx); err != nil {
		slog.Warn("readiness check failed", "check", "database", "error", err)
		res["database"], res["status"], status = "down", "unavailable", http.StatusServiceUnavailable
	}
	if err := h.rdb.Ping(ctx).Err(); err != nil {
		slog.Warn("readiness check failed", "check", "redis", "error", err)
		res["redis"], res["status"], status = "down", "unavailable", http.StatusServiceUnavailable
	}
	c.JSON(status, res)
}

// Drain is called when the stop signal arrives: /readyz starts answering 503,
// but normal requests are still served until Shutdown.
func (h *Health) Drain() {
	h.draining.Store(true)
}
```
