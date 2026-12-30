package main

import (
	"net/http"
	"strconv"
	"sync"
	"time"

	"github.com/gin-gonic/gin"
)

// Event: satu acara, misalnya konser, dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
}

var (
	mu     sync.Mutex // menjaga events dan nextID
	nextID int64      = 3
	events            = []Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	}
)

func main() {
	r := gin.Default()

	r.GET("/events", func(c *gin.Context) {
		mu.Lock()
		defer mu.Unlock()
		c.JSON(http.StatusOK, events)
	})

	r.GET("/events/:id", func(c *gin.Context) {
		id, _ := strconv.ParseInt(c.Param("id"), 10, 64)
		mu.Lock()
		defer mu.Unlock()
		for _, e := range events {
			if e.ID == id {
				c.JSON(http.StatusOK, e)
				return
			}
		}
		c.JSON(http.StatusNotFound, gin.H{"error": "event not found"})
	})

	r.POST("/events", func(c *gin.Context) {
		var e Event
		if err := c.ShouldBindJSON(&e); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON"})
			return
		}
		mu.Lock()
		defer mu.Unlock()
		e.ID = nextID
		nextID++
		events = append(events, e)
		c.JSON(http.StatusCreated, e)
	})

	r.Run(":8080")
}
