package main

import (
	"context"
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"booking/internal/handler"
	"booking/internal/migrations"
	"booking/internal/repository"
	"booking/internal/service"
)

func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(20) // paling banyak 20 koneksi ke PostgreSQL sekaligus
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	events := handler.NewEventHandler(service.NewEventService(repository.NewEventGorm(db)))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
