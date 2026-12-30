**Kegunaan:** menjawab dua pertanyaan dari load balancer (atau Docker dan Kubernetes): "proses ini masih hidup?" dan "siap menerima request?".

| Route | Method | 200 | 503 |
|---|---|---|---|
| `GET /healthz` | `Live` | selama proses bisa menjawab: `{"status":"ok"}` | tidak pernah |
| `GET /readyz` | `Ready` | database dan Redis menjawab: `{"database":"ok","redis":"ok","status":"ok"}` | salah satunya mati (`"down"`, status `"unavailable"`), atau server sedang berhenti: `{"status":"shutting_down"}` |

- **Liveness** (`/healthz`) dan **readiness** (`/readyz`) sengaja dipisah. Kalau PostgreSQL mati, prosesnya tidak perlu di-restart (`/healthz` tetap 200), tapi jangan kirim request ke sini dulu (`/readyz` 503).
- Ping memakai context dengan batas waktu 1 detik, jadi pengecekan tidak pernah menggantung.
- Setiap kegagalan dicatat dengan `slog.Warn("readiness check failed", ...)`.
- `draining` adalah `atomic.Bool`: ditulis sekali oleh `main` lewat `Drain`, dibaca oleh banyak request bersamaan, tanpa mutex.
- `NewHealth` mengambil `*sql.DB` di balik GORM (`db.DB()`), karena untuk ping cukup `database/sql`.

Hasil asli saat PostgreSQL dimatikan: `/readyz` menjawab `{"database":"down","redis":"ok","status":"unavailable"}` (503), `/healthz` tetap `{"status":"ok"}` (200), dan log menulis `level=WARN msg="readiness check failed" check=database error="driver: bad connection"`.

```anim
{
  "title": "/healthz dan /readyz saat PostgreSQL mati",
  "layout": "flow",
  "nodes": [
    {"id": "lb", "label": "load balancer"},
    {"id": "live", "label": "/healthz", "sub": "`Live`"},
    {"id": "ready", "label": "/readyz", "sub": "`Ready`"},
    {"id": "pg", "label": "PostgreSQL", "sub": "mati"}
  ],
  "edges": [
    {"from": "lb", "to": "live"},
    {"from": "live", "to": "ready"},
    {"from": "ready", "to": "pg", "label": "ping 1 dtk"}
  ],
  "steps": [
    {"nodes": ["lb", "live"], "edges": ["lb>live"], "token": {"edge": "lb>live", "label": "GET"}, "text": "`/healthz` hanya bertanya \"proses hidup?\": jawabannya 200, jadi proses tidak di-restart."},
    {"nodes": ["ready"], "edges": ["live>ready"], "token": {"edge": "live>ready", "label": "GET"}, "text": "`/readyz` bertanya \"siap menerima request?\"."},
    {"nodes": ["pg"], "edges": ["ready>pg"], "token": {"edge": "ready>pg", "label": "ping"}, "text": "Ping ke PostgreSQL gagal: `/readyz` menjawab 503 dan load balancer berhenti mengirim request ke server ini sampai database kembali."}
  ]
}
```

Lihat [Server, Graceful Shutdown & Konfigurasi](#gin--server).

**Di slide:** dibuat di langkah 46 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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

// Health menjawab pertanyaan load balancer: "server ini hidup? siap menerima request?"
type Health struct {
	db       *sql.DB
	rdb      *redis.Client
	draining atomic.Bool // true sejak server mulai berhenti
}

func NewHealth(db *gorm.DB, rdb *redis.Client) (*Health, error) {
	sqlDB, err := db.DB()
	if err != nil {
		return nil, err
	}
	return &Health{db: sqlDB, rdb: rdb}, nil
}

// Live: GET /healthz. Selama proses bisa menjawab, jawabannya 200.
func (h *Health) Live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}

// Ready: GET /readyz. 200 hanya kalau database dan Redis menjawab,
// dan server tidak sedang berhenti. Selain itu 503: jangan kirim request ke sini dulu.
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

// Drain dipanggil saat sinyal berhenti datang: /readyz mulai menjawab 503,
// tapi request biasa tetap dilayani sampai Shutdown.
func (h *Health) Drain() {
	h.draining.Store(true)
}
```
