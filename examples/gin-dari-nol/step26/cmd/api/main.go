package main

import (
	"context"
	"log"
	"log/slog"
	"os"
	"time"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/middleware"
	"toko/internal/model"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	gin.SetMode(cfg.Server.Mode)

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error "duplicate key" PostgreSQL -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	// buat tabel products dan users dari struct-nya (cukup untuk belajar)
	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
	}

	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)
	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))

	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value

	r := gin.New()                  // kosong, tanpa middleware bawaan
	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	r.Use(
		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
		middleware.Logger(logger),         // 2. satu baris log per request
		middleware.ErrorHandler(logger),   // 3. c.Errors -> response JSON
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
			AllowOrigins:  cfg.CORS.Origins, // dari config.yaml
			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders:  []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{"X-Request-ID"}, // header yang boleh dibaca JavaScript
			MaxAge:        10 * time.Minute,         // browser menyimpan hasil preflight
		}),
		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. batas request per IP
		middleware.Timeout(cfg.Server.RequestTimeout),              // 7. batas waktu per request
	)
	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
	requireLogin := middleware.Auth(authSvc)
	h.Register(r, requireLogin) // auth untuk route tulis
	authH.Register(r)
	uploadH.Register(r, requireLogin) // upload juga wajib login
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	r.Run(cfg.Server.Addr)
}
