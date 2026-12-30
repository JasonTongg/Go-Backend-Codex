package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/middleware"
	"booking/internal/model"
	"booking/internal/service"
)

type BookingHandler struct {
	svc *service.BookingService
}

func NewBookingHandler(svc *service.BookingService) *BookingHandler {
	return &BookingHandler{svc: svc}
}

// Register: booking, viewing, and canceling bookings require login (auth middleware).
// Booking is also limited per user (limit middleware).
func (h *BookingHandler) Register(r *gin.Engine, auth, limit gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, limit, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings", auth, h.listMine)
	r.GET("/bookings/:id", auth, h.get)
	r.POST("/bookings/:id/cancel", auth, h.cancel)
}

func (h *BookingHandler) book(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	var in model.BookingInput
	if err := c.ShouldBindJSON(&in); err != nil {
		badInput(c, err)
		return
	}
	b, err := h.svc.Book(c.Request.Context(), middleware.UserID(c), eventID, in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, b)
}

func (h *BookingHandler) get(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	b, err := h.svc.Get(c.Request.Context(), middleware.UserID(c), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, b)
}

// listMine: bookings owned by the logged-in user
func (h *BookingHandler) listMine(c *gin.Context) {
	list, err := h.svc.ListMine(c.Request.Context(), middleware.UserID(c))
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, list)
}

func (h *BookingHandler) cancel(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	b, err := h.svc.Cancel(c.Request.Context(), middleware.UserID(c), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, b)
}

// seats: seats already booked, so the client can pick ones still free
func (h *BookingHandler) seats(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	taken, err := h.svc.TakenSeats(c.Request.Context(), eventID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"event_id": eventID, "taken": taken})
}
