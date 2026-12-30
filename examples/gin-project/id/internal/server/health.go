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
