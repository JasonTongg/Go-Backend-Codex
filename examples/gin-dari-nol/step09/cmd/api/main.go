package main

import (
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/handler"
	"toko/internal/model"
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
	// buat tabel products dari struct Product (cukup untuk belajar)
	if err := db.AutoMigrate(&model.Product{}); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	repo := repository.NewGorm(db) // satu-satunya rakitan yang berganti
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(":8080")
}
