package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/middleware"
	"booking/internal/service"
)

type WaitlistHandler struct {
	svc *service.WaitlistService
}

func NewWaitlistHandler(svc *service.WaitlistService) *WaitlistHandler {
	return &WaitlistHandler{svc: svc}
}

// Register: masuk daftar tunggu harus login (middleware auth)
func (h *WaitlistHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/waitlist", auth, h.join)
}

func (h *WaitlistHandler) join(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	w, err := h.svc.Join(c.Request.Context(), middleware.UserID(c), eventID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, w)
}
