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
