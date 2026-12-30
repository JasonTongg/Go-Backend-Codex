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
