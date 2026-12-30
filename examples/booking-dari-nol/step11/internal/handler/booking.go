package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type BookingHandler struct {
	svc *service.BookingService
}

func NewBookingHandler(svc *service.BookingService) *BookingHandler {
	return &BookingHandler{svc: svc}
}

func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
	r.GET("/events/:id/seats", h.seats)
}

func (h *BookingHandler) book(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	var in model.BookingInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	b, err := h.svc.Book(c.Request.Context(), eventID, in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, b)
}

// seats: kursi yang sudah dipesan, supaya client bisa memilih yang masih kosong
func (h *BookingHandler) seats(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	taken, err := h.svc.TakenSeats(c.Request.Context(), eventID)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"event_id": eventID, "taken": taken})
}
