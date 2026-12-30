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
	r.POST("/webhooks/payments", h.webhook) // called by the payment gateway, not by the buyer
}

func (h *PaymentHandler) pay(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	// a unique key made by the client (e.g. a UUID); a second click or a retry uses the same key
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
		c.Header("Idempotent-Replayed", "true") // this response is a copy of the first request's
	}
	c.JSON(http.StatusCreated, p)
}

// webhook: check the signature first, only then trust the content
func (h *PaymentHandler) webhook(c *gin.Context) {
	// the signature is computed from the exact body bytes, so the body is read raw first (max. 64 KiB)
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
	if err := binding.JSON.BindBody(body, &ev); err != nil { // JSON + binding tag validation
		badInput(c, err)
		return
	}
	res, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, res) // 200: the payment gateway does not need to resend

}
