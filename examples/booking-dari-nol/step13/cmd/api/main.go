package main

import (
	"context"
	"log"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"booking/internal/config"
	"booking/internal/handler"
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
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)
	go expirer.Run(context.Background()) // worker jalan sendiri di goroutine, di samping server

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	bookings.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // contoh: port sudah dipakai program lain
	}
}
