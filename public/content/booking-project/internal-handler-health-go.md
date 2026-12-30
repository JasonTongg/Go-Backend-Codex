**Kegunaan:** dua endpoint untuk load balancer dan orchestrator (misalnya Kubernetes): `/healthz` menjawab "apakah proses ini masih hidup?", dan `/readyz` menjawab "boleh dikirimi pembeli sekarang?".

| Endpoint | Yang dicek | Kalau gagal |
|---|---|---|
| `/healthz` (liveness) | tidak ada, cukup bisa menjawab | proses di-restart |
| `/readyz` (readiness) | PostgreSQL dan Redis, paling lama 1 detik | tidak dikirimi request dulu, tapi tidak di-restart |

- `/healthz` sengaja tidak mengecek database. Kalau database mati, me-restart semua server API tidak menolong, malah membuat semuanya restart bersamaan.
- Database **wajib**: tanpa database hampir semua request gagal, jadi `503 unavailable`. Redis **tidak wajib**: cache dan rate limit sudah fail-open, server tetap bisa melayani (hanya lebih lambat), jadi tetap `200` dengan status `degraded`.
- `context.WithTimeout(..., time.Second)`: database yang menggantung tidak membuat pemeriksaan ikut menggantung.
- `h.db.DB()` mengambil `*sql.DB` di balik GORM, lalu `PingContext` mengirim satu ping ke PostgreSQL.
- Detail error hanya ditulis ke log (lewat `logging.From`, dengan `request_id`). Response hanya berisi `ok` atau `down`, supaya alamat database tidak bocor ke publik.

Hasil asli di langkah 35:

| Keadaan | `/healthz` | `/readyz` |
|---|---|---|
| semua hidup | 200 `{"status":"ok"}` | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |
| Redis mati | | 200 `{"checks":{"database":"ok","redis":"down"},"status":"degraded"}` |
| PostgreSQL mati | 200 `{"status":"ok"}` | 503 `{"checks":{"database":"down","redis":"ok"},"status":"unavailable"}` |
| PostgreSQL hidup lagi | | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |

Saat PostgreSQL mati, proses tetap dianggap hidup (tidak di-restart) tapi tidak siap (tidak dikirimi pembeli). Lihat [Golang Gin: Server, Graceful Shutdown & Konfigurasi](#gin--server).

**Di slide:** dibuat di langkah 35 ([API Booking Tiket: Dari Nol](#booking--slides)).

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

// HealthHandler menjawab pertanyaan load balancer / orchestrator:
// "apakah proses ini hidup?" (/healthz) dan "boleh dikirimi request?" (/readyz)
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

// live: cukup "proses masih menjawab". Sengaja TIDAK mengecek database:
// kalau database mati, me-restart aplikasi tidak menolong.
func (h *HealthHandler) live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}

// ready: cek ketergantungan dengan batas waktu pendek.
// Database wajib (tanpa itu semua request gagal) -> 503.
// Redis tidak wajib (cache dan rate limit sudah fail-open) -> tetap 200, status "degraded".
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
		log.Error("readiness: database", "error", err) // detail hanya di log, bukan di response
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
