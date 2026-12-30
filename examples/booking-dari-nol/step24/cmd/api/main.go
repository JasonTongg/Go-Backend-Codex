package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"sync"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	gormlogger "gorm.io/gorm/logger"

	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/middleware"
	"booking/internal/migrations"
	"booking/internal/repository"
	"booking/internal/service"
	"booking/internal/worker"
)

// fatal: catat error lalu berhenti (dipakai saat start, sebelum server jalan)
func fatal(msg string, err error) {
	slog.Error(msg, "error", err)
	os.Exit(1)
}

func main() {
	// log key=value; juga dipasang sebagai logger bawaan, jadi log.Printf ikut lewat sini
	logger := slog.New(slog.NewTextHandler(os.Stdout, nil))
	slog.SetDefault(logger)

	cfg, err := config.Load("config.yaml")
	if err != nil {
		fatal("config", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
		// log GORM lewat slog juga: hanya query error dan query yang lebih lambat dari 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		fatal("open database", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		fatal("database", err)
	}
	defer sqlDB.Close()
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		fatal("migrate", err)
	}

	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Redis.Addr,
		// cache hanya mempercepat: lebih baik cepat menyerah lalu ke database
		DialTimeout: time.Second, ReadTimeout: 200 * time.Millisecond, WriteTimeout: 200 * time.Millisecond,
	})
	defer rdb.Close()
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		fatal("redis", err)
	}
	cache := service.NewEventCache(rdb, cfg.Cache)

	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo, cache))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cache, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
	authSvc := service.NewAuthService(repository.NewUserGorm(db), cfg.Auth)
	auth := handler.NewAuthHandler(authSvc)
	expirer := worker.NewExpirer(bookingRepo, cache, cfg.Booking)

	handler.JSONFieldNames()
	r := gin.New()
	// urutan penting: RequestID dulu (Logger butuh ID-nya), ErrorHandler sebelum Recovery
	r.Use(middleware.RequestID(), middleware.Logger(logger), middleware.ErrorHandler(), middleware.Recovery())
	r.NoRoute(middleware.NotFound)
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
	bookLimit := middleware.RateLimitPerUser(redis_rate.NewLimiter(rdb), "book", cfg.Rate.BookPerMinute)
	bookings.Register(r, requireLogin, bookLimit)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { expirer.Run(ctx) }) // worker berhenti sendiri saat ctx batal

	go func() {
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			fatal("listen", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	slog.Info("shutting down")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil { // tunggu request yang sedang berjalan
		slog.Error("shutdown", "error", err)
	}
	wg.Wait() // tunggu worker selesai
	slog.Info("stopped")
}
