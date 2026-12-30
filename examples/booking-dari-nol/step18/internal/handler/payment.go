package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type PaymentHandler struct {
	svc *service.PaymentService
}

func NewPaymentHandler(svc *service.PaymentService) *PaymentHandler {
	return &PaymentHandler{svc: svc}
}

func (h *PaymentHandler) Register(r *gin.Engine) {
	r.POST("/bookings/:id/pay", h.pay)
	r.POST("/webhooks/payments", h.webhook) // dipanggil payment gateway, bukan oleh pembeli
}

func (h *PaymentHandler) pay(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	// key unik buatan client (misalnya UUID); klik ulang atau retry memakai key yang sama
	key := c.GetHeader("Idempotency-Key")
	if key == "" || len(key) > 100 {
		writeError(c, http.StatusBadRequest, "idempotency_key_required", "header Idempotency-Key (1-100 characters) is required")
		return
	}
	p, replayed, err := h.svc.Pay(c.Request.Context(), key, id)
	if err != nil {
		fail(c, err)
		return
	}
	if replayed {
		c.Header("Idempotent-Replayed", "true") // jawaban ini salinan dari request pertama
	}
	c.JSON(http.StatusCreated, p)
}

// webhook: dipanggil payment gateway saat pembayaran berhasil atau gagal
func (h *PaymentHandler) webhook(c *gin.Context) {
	var ev model.WebhookEvent
	if err := c.ShouldBindJSON(&ev); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
