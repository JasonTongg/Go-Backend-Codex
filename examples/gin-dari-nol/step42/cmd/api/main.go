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
	"toko/internal/migrations"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	gin.SetMode(cfg.Server.Mode)

	var lh slog.Handler = slog.NewTextHandler(os.Stdout, nil) // key=value, enak dibaca manusia
	if cfg.Server.Mode == "release" {
		lh = slog.NewJSONHandler(os.Stdout, nil) // JSON, mudah diolah program pengumpul log
	}
	logger := slog.New(lh)
	slog.SetDefault(logger) // log.Printf dan log.Fatalf ikut ditulis lewat logger ini

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error "duplicate key" PostgreSQL -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM, dipakai goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	// connection pool: nilainya sekarang dari config.yaml
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	sqlDB.SetMaxIdleConns(cfg.Database.MaxIdleConns)
	sqlDB.SetConnMaxLifetime(cfg.Database.ConnMaxLifetime)
	// jalankan file migration yang belum pernah dijalankan
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Redis.Addr,
		// cache hanya mempercepat: lebih baik cepat menyerah lalu ke database
		DialTimeout:  cfg.Redis.DialTimeout,
		ReadTimeout:  cfg.Redis.ReadTimeout,
		WriteTimeout: cfg.Redis.WriteTimeout,
	})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
	}

	repo := repository.NewGorm(db)
	uploads := service.NewUploadService(cfg.Upload)
	svc := service.NewProductService(repo, rdb, cfg.Cache, uploads)
	h := handler.NewProductHandler(svc, uploads)
	limiter := redis_rate.NewLimiter(rdb) // satu limiter, dipakai beberapa batas
	authSvc := service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(uploads)

	r := gin.New()                  // kosong, tanpa middleware bawaan
	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	r.Use(
		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
		middleware.Logger(logger),         // 2. satu baris log per request
		middleware.ErrorHandler(),         // 3. c.Errors -> response JSON
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
			AllowOrigins: cfg.CORS.Origins, // dari config.yaml
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{ // header yang boleh dibaca JavaScript
				"X-Request-ID",
				"X-RateLimit-Limit", "X-RateLimit-Remaining", "Retry-After", // dari RateLimit
			},
			MaxAge: 10 * time.Minute, // browser menyimpan hasil preflight
		}),
		middleware.Authenticate(authSvc),                                            // 6. siapa yang login (kalau ada token)
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute, middleware.ByUser), // 7. batas per user, atau per IP untuk tamu
		middleware.Timeout(cfg.Server.RequestTimeout),                               // 8. batas waktu per request
	)
	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
	// route tulis produk (POST, PUT, DELETE) wajib login, dan harus admin
	h.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// login: rate limit per IP yang lebih ketat dari batas umum
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	// upload gambar produk juga wajib login, dan harus admin
	uploadH.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	r.Run(cfg.Server.Addr)
}
