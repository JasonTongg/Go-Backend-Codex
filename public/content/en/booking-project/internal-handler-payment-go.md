**What it is for:** two payment routes. `POST /bookings/:id/pay` is called by the buyer to start paying (with an `Idempotency-Key` header), and `POST /webhooks/payments` is called by the payment gateway to report the result. Anyone can call the webhook address, so its signature is checked before its content is trusted.

`pay`:

- Login required (`auth`), and `UserID(c)` is passed to the service, so someone else's booking is answered 404.
- `Idempotency-Key` is required, 1 to 100 characters. The client makes one key for one intent to pay; repeated clicks and retries use the same key, so the money is taken only once. No header → `400 idempotency_key_required`.
- `replayed` is true when this key was already used: the answer is a copy of the first payment, the status is still 201, and the `Idempotent-Replayed: true` header tells the client.
- The other checks are in [service/payment.go](#booking-project--internal-service-payment-go): the booking must be `pending` and not past its deadline (`409 not_payable`), one key is for one booking only (`422 idempotency_key_reused`), and one active payment per booking (`409 payment_exists`).

`webhook`:

- It doesn't use `RequireLogin`, because the payment gateway has no user token. In its place is an HMAC signature in the `X-Webhook-Signature` header, with the send time in `X-Webhook-Timestamp`.
- The body is read **raw** with `io.ReadAll`, because the signature is computed from the exact bytes. If the body were turned into a struct first, the original bytes would be lost. `io.LimitReader` caps it at 64 KiB, so a giant body can't eat the memory.
- `payment.Verify` in [payment/signature.go](#booking-project--internal-payment-signature-go) rejects a wrong signature and a timestamp further away than `payment.webhook_tolerance` (5 minutes). Rejected → `401 bad_signature`; the reason is only written to the log.
- Only then is the body turned into a `WebhookEvent` with `binding.JSON.BindBody` (JSON + `binding` tags: `status` may only be `succeeded` or `failed`).
- The answer is 200, including for a duplicate webhook whose result is `"ignored"` (the state machine in the service). The payment gateway resends any webhook that isn't answered 2xx, so 200 stops the resending.

```anim
{
  "title": "A signed webhook",
  "layout": "sequence",
  "nodes": [
    {"id": "gw", "label": "payment gateway"},
    {"id": "h", "label": "handler", "sub": "`webhook`"},
    {"id": "v", "label": "`Verify`", "sub": "checks signature"},
    {"id": "svc", "label": "service", "sub": "`HandleWebhook`"}
  ],
  "edges": [
    {"from": "gw", "to": "h", "id": "send", "label": "body + signature"},
    {"from": "h", "to": "h", "id": "read", "label": "read raw, max 64 KiB"},
    {"from": "h", "to": "v", "id": "check", "label": "secret, timestamp, body"},
    {"from": "v", "to": "h", "id": "bad", "label": "wrong or old", "dashed": true},
    {"from": "h", "to": "gw", "id": "r401", "label": "401 `bad_signature`", "dashed": true},
    {"from": "v", "to": "h", "id": "ok", "label": "matches", "dashed": true},
    {"from": "h", "to": "svc", "id": "handle", "label": "`WebhookEvent`"},
    {"from": "svc", "to": "h", "id": "res", "label": "updated / ignored", "dashed": true},
    {"from": "h", "to": "gw", "id": "r200", "label": "200", "dashed": true}
  ],
  "steps": [
    {"nodes": ["gw", "h"], "edges": ["send"], "token": {"edge": "send", "label": "POST"}, "text": "The payment gateway sends the payment result, with the send time and the signature in the headers."},
    {"nodes": ["h"], "edges": ["read"], "text": "The handler reads the raw body, at most 64 KiB, because the signature is computed from the exact bytes."},
    {"nodes": ["h", "v"], "edges": ["check"], "token": {"edge": "check", "label": "body"}, "text": "`payment.Verify` recomputes the HMAC-SHA256 of the timestamp and body with the secret, then compares it with `hmac.Equal`."},
    {"nodes": ["v", "h", "gw"], "edges": ["bad", "r401"], "token": {"edge": "r401", "label": "401"}, "text": "A wrong signature, or a timestamp more than 5 minutes away: the answer is 401 `bad_signature`, and the body content is never used."},
    {"nodes": ["v", "h"], "edges": ["ok"], "token": {"edge": "ok", "label": "ok"}, "text": "The signature matches: only now is the body turned into a `WebhookEvent` and validated."},
    {"nodes": ["h", "svc"], "edges": ["handle", "res"], "token": {"edge": "res", "label": "result"}, "text": "`HandleWebhook` changes the payment and booking status following the state machine. A duplicate or late webhook is answered `ignored`."},
    {"nodes": ["h", "gw"], "edges": ["r200"], "token": {"edge": "r200", "label": "200"}, "text": "The handler answers 200, so the payment gateway stops resending this webhook."}
  ]
}
```

Real results from the slides:

| Step | Attempt | Result |
|---|---|---|
| 16 | two simultaneous clicks with the key `7f3a9c1e-klik` | both 201 with the same payment, `{"id":4,"booking_id":3,"amount":150000,"status":"succeeded",...}`; the next retry carries `Idempotent-Replayed: true` |
| 16 | `POST /bookings/3/pay` without the header | 400 `{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}}` |
| 17 | curl with `X-Webhook-Signature: 1234abcd` | 401 `{"error":{"code":"bad_signature","message":"invalid webhook signature"}}` |
| 17 | `fakepay -payment 6 -status failed -age 10m` (a webhook from 10 minutes ago) | 401 `{"error":{"code":"bad_signature",...}}` |
| 18 | the same `succeeded` webhook sent twice | 200 `{"result":"updated",...}`, then 200 `{"result":"ignored",...}` |

The webhooks are sent by the fake payment gateway in [cmd/fakepay/main.go](#booking-project--cmd-fakepay-main-go).

**In the slides:** created in step 16 (`POST /bookings/:id/pay`, a simulated payment), `Idempotency-Key` and `Idempotent-Replayed` in step 17, the webhook route in step 18, its signature in steps 19 and 20, the `updated`/`ignored` answer in step 21, login required in step 25, the user id for the owner check in step 26, then `apperror` and `c.Error` in step 32 ([Ticket Booking API: From Zero](#booking--slides)).

```go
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
```
