package main

import (
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/handler"
	"booking/internal/model"
	"booking/internal/repository"
	"booking/internal/service"
)

func main() {
	repo := repository.NewMemory([]model.Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	})
	events := handler.NewEventHandler(service.NewEventService(repo))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
