package main

import (
	"context"
	"errors"
	"log"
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

	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/middleware"
	"booking/internal/migrations"
	"booking/internal/repository"
	"booking/internal/service"
	"booking/internal/worker"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	defer sqlDB.Close()
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Redis.Addr,
		// cache hanya mempercepat: lebih baik cepat menyerah lalu ke database
		DialTimeout: time.Second, ReadTimeout: 200 * time.Millisecond, WriteTimeout: 200 * time.Millisecond,
	})
	defer rdb.Close()
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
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
	r := gin.Default()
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
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	log.Println("shutting down...")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil { // tunggu request yang sedang berjalan
		log.Printf("shutdown: %v", err)
	}
	wg.Wait() // tunggu worker selesai
	log.Println("stopped")
}
