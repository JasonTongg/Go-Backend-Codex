package server

import (
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/middleware"
)

// NewRouter menyusun Gin: mode, middleware, lalu semua route
func NewRouter(srv config.ServerConfig, rate config.RateConfig, limiter *redis_rate.Limiter, h *handler.ProductHandler) *gin.Engine {
	gin.SetMode(srv.Mode)
	r := gin.Default()
	r.SetTrustedProxies(nil) // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	r.Use(middleware.RateLimit(limiter, rate))
	h.Register(r)
	return r
}
