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
