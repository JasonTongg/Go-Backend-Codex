package handler

import (
	"io"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"

	"booking/internal/apperror"
	"booking/internal/config"
	"booking/internal/logging"
	"booking/internal/middleware"
	"booking/internal/model"
	"booking/internal/payment"
	"booking/internal/service"
)

type PaymentHandler struct {
	svc *service.PaymentService
	cfg config.PaymentConfig
}

func NewPaymentHandler(svc *service.PaymentService, cfg config.PaymentConfig) *PaymentHandler {
	return &PaymentHandler{svc: svc, cfg: cfg}
}

func (h *PaymentHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/bookings/:id/pay", auth, h.pay)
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
		_ = c.Error(apperror.New(http.StatusBadRequest, "idempotency_key_required", "header Idempotency-Key (1-100 characters) is required", nil))
		return
	}
	p, replayed, err := h.svc.Pay(c.Request.Context(), middleware.UserID(c), key, id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	if replayed {
		c.Header("Idempotent-Replayed", "true") // jawaban ini salinan dari request pertama
	}
	c.JSON(http.StatusCreated, p)
}

// webhook: cek tanda tangan dulu, baru percaya isinya
func (h *PaymentHandler) webhook(c *gin.Context) {
	// tanda tangan dihitung dari byte body yang persis, jadi body dibaca mentah dulu (maks. 64 KiB)
	body, err := io.ReadAll(io.LimitReader(c.Request.Body, 64<<10))
	if err != nil {
		_ = c.Error(apperror.New(http.StatusBadRequest, "bad_request", "cannot read body", err))
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Timestamp"),
		c.GetHeader("X-Webhook-Signature"), body, time.Now(), h.cfg.WebhookTolerance)
	if err != nil {
		logging.From(c.Request.Context()).Warn("webhook rejected", "error", err)
		_ = c.Error(apperror.New(http.StatusUnauthorized, "bad_signature", "invalid webhook signature", err))
		return
	}
	var ev model.WebhookEvent
	if err := binding.JSON.BindBody(body, &ev); err != nil { // JSON + validasi tag binding
		badInput(c, err)
		return
	}
	res, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, res) // 200: payment gateway tidak perlu mengirim ulang

}
