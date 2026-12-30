package main

import (
	"context"
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/handler"
	"toko/internal/migrations"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	// alamat database dari env DATABASE_URL; kalau kosong, pakai default lokal
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM, dipakai goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	// jalankan file migration yang belum pernah dijalankan
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	repo := repository.NewGorm(db) // satu-satunya rakitan yang berganti
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(":8080")
}
