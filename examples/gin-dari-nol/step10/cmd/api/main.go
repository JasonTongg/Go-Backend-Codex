package main

import (
	"context"
	"log"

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

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	// buat tabel products dari struct Product (cukup untuk belajar)
	if err := db.AutoMigrate(&model.Product{}); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
	}

	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	r.SetTrustedProxies(nil) // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
	r.Use(middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate))
	h.Register(r)
	r.Run(cfg.Server.Addr)
}
