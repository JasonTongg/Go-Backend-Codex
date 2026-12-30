**Kegunaan:** dua route pembayaran. `POST /bookings/:id/pay` dipanggil pembeli untuk mulai membayar (dengan header `Idempotency-Key`), dan `POST /webhooks/payments` dipanggil payment gateway untuk memberi tahu hasilnya. Alamat webhook bisa dipanggil siapa saja, jadi tanda tangannya diperiksa sebelum isinya dipercaya.

`pay`:

- Wajib login (`auth`), dan `UserID(c)` diteruskan ke service, jadi booking orang lain dijawab 404.
- `Idempotency-Key` wajib, 1 sampai 100 karakter. Client membuat satu key untuk satu niat membayar; klik ulang dan retry memakai key yang sama, jadi uang hanya ditarik sekali. Tanpa header → `400 idempotency_key_required`.
- `replayed` bernilai true kalau key ini sudah pernah dipakai: jawabannya salinan pembayaran pertama, statusnya tetap 201, dan header `Idempotent-Replayed: true` memberi tahu client.
- Pemeriksaan lain ada di [service/payment.go](#booking-project--internal-service-payment-go): booking harus `pending` dan belum lewat waktu (`409 not_payable`), satu key hanya untuk satu booking (`422 idempotency_key_reused`), dan satu pembayaran aktif per booking (`409 payment_exists`).

`webhook`:

- Tidak memakai `RequireLogin`, karena payment gateway tidak punya token user. Penggantinya tanda tangan HMAC di header `X-Webhook-Signature`, dengan waktu kirim di `X-Webhook-Timestamp`.
- Body dibaca **mentah** dengan `io.ReadAll`, karena tanda tangan dihitung dari byte yang persis. Kalau body diubah dulu menjadi struct, byte aslinya hilang. `io.LimitReader` membatasinya 64 KiB, supaya body raksasa tidak menghabiskan memori.
- `payment.Verify` di [payment/signature.go](#booking-project--internal-payment-signature-go) menolak tanda tangan yang salah dan timestamp yang lebih jauh dari `payment.webhook_tolerance` (5 menit). Ditolak → `401 bad_signature`; alasannya hanya ditulis di log.
- Baru setelah itu body diubah menjadi `WebhookEvent` dengan `binding.JSON.BindBody` (JSON + tag `binding`: `status` hanya boleh `succeeded` atau `failed`).
- Jawabannya 200, termasuk untuk webhook dobel yang hasilnya `"ignored"` (state machine di service). Payment gateway mengirim ulang webhook yang tidak dijawab 2xx, jadi 200 menghentikan pengiriman ulang.

```anim
{
  "title": "Webhook bertanda tangan",
  "layout": "sequence",
  "nodes": [
    {"id": "gw", "label": "payment gateway"},
    {"id": "h", "label": "handler", "sub": "`webhook`"},
    {"id": "v", "label": "`Verify`", "sub": "cek tanda tangan"},
    {"id": "svc", "label": "service", "sub": "`HandleWebhook`"}
  ],
  "edges": [
    {"from": "gw", "to": "h", "id": "send", "label": "body + tanda tangan"},
    {"from": "h", "to": "h", "id": "read", "label": "baca mentah, maks. 64 KiB"},
    {"from": "h", "to": "v", "id": "check", "label": "secret, timestamp, body"},
    {"from": "v", "to": "h", "id": "bad", "label": "salah atau lama", "dashed": true},
    {"from": "h", "to": "gw", "id": "r401", "label": "401 `bad_signature`", "dashed": true},
    {"from": "v", "to": "h", "id": "ok", "label": "cocok", "dashed": true},
    {"from": "h", "to": "svc", "id": "handle", "label": "`WebhookEvent`"},
    {"from": "svc", "to": "h", "id": "res", "label": "updated / ignored", "dashed": true},
    {"from": "h", "to": "gw", "id": "r200", "label": "200", "dashed": true}
  ],
  "steps": [
    {"nodes": ["gw", "h"], "edges": ["send"], "token": {"edge": "send", "label": "POST"}, "text": "Payment gateway mengirim hasil pembayaran, dengan waktu kirim dan tanda tangan di header."},
    {"nodes": ["h"], "edges": ["read"], "text": "Handler membaca body mentah, paling banyak 64 KiB, karena tanda tangan dihitung dari byte yang persis."},
    {"nodes": ["h", "v"], "edges": ["check"], "token": {"edge": "check", "label": "body"}, "text": "`payment.Verify` menghitung ulang HMAC-SHA256 dari timestamp dan body dengan secret, lalu membandingkannya dengan `hmac.Equal`."},
    {"nodes": ["v", "h", "gw"], "edges": ["bad", "r401"], "token": {"edge": "r401", "label": "401"}, "text": "Tanda tangan salah, atau timestamp lebih jauh dari 5 menit: jawabannya 401 `bad_signature`, dan isi body tidak pernah dipakai."},
    {"nodes": ["v", "h"], "edges": ["ok"], "token": {"edge": "ok", "label": "ok"}, "text": "Tanda tangan cocok: baru sekarang body diubah menjadi `WebhookEvent` dan divalidasi."},
    {"nodes": ["h", "svc"], "edges": ["handle", "res"], "token": {"edge": "res", "label": "hasil"}, "text": "`HandleWebhook` mengubah status pembayaran dan booking mengikuti state machine. Webhook dobel atau terlambat dijawab `ignored`."},
    {"nodes": ["h", "gw"], "edges": ["r200"], "token": {"edge": "r200", "label": "200"}, "text": "Handler menjawab 200, jadi payment gateway berhenti mengirim ulang webhook ini."}
  ]
}
```

Hasil asli dari slide:

| Langkah | Percobaan | Hasil |
|---|---|---|
| 16 | dua klik bersamaan dengan key `7f3a9c1e-klik` | keduanya 201 dengan pembayaran yang sama, `{"id":4,"booking_id":3,"amount":150000,"status":"succeeded",...}`; retry berikutnya membawa `Idempotent-Replayed: true` |
| 16 | `POST /bookings/3/pay` tanpa header | 400 `{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}}` |
| 17 | curl dengan `X-Webhook-Signature: 1234abcd` | 401 `{"error":{"code":"bad_signature","message":"invalid webhook signature"}}` |
| 17 | `fakepay -payment 6 -status failed -age 10m` (webhook 10 menit lalu) | 401 `{"error":{"code":"bad_signature",...}}` |
| 18 | webhook `succeeded` yang sama dikirim dua kali | 200 `{"result":"updated",...}`, lalu 200 `{"result":"ignored",...}` |

Webhook dikirim oleh payment gateway palsu di [cmd/fakepay/main.go](#booking-project--cmd-fakepay-main-go).

**Di slide:** dibuat di langkah 16 (`POST /bookings/:id/pay`, pembayaran simulasi), `Idempotency-Key` dan `Idempotent-Replayed` di langkah 17, route webhook di langkah 18, tanda tangan di langkah 19 dan 20, jawaban `updated`/`ignored` di langkah 21, wajib login di langkah 25, id user untuk cek pemilik di langkah 26, lalu `apperror` dan `c.Error` di langkah 32 ([API Booking Tiket: Dari Nol](#booking--slides)).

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
```
