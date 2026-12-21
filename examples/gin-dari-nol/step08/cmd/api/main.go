package main

import (
	"log"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/config"
	"toko/internal/handler"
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

	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(cfg.Server.Addr)
}
