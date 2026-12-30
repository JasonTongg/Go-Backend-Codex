package main

import (
	"context"
	"log"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/config"
	"toko/internal/handler"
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

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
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

	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(cfg.Server.Addr)
}
