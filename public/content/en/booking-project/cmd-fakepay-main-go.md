```go
// fakepay pretends to be a payment gateway: it sends signed webhooks to our API.
//
// go run ./cmd/fakepay -payment 1 -status succeeded
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"

	"booking/internal/payment"
)

func main() {
	url := flag.String("url", "http://localhost:8080/webhooks/payments", "alamat webhook API")
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	age := flag.Duration("age", 0, "buat webhook seolah-olah dikirim selama ini yang lalu, contoh 10m")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // the same secret as the API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})
	ts := strconv.FormatInt(time.Now().Add(-*age).Unix(), 10)

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Timestamp", ts)
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, ts, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	answer, _ := io.ReadAll(resp.Body)
	fmt.Printf("sent %s -> %d %s\n", body, resp.StatusCode, answer)
}
```

**What it is for:** a small program that pretends to be a payment gateway: it sends a signed webhook to `POST /webhooks/payments`, so the payment flow can be tried without a real payment gateway. Example: `go run ./cmd/fakepay -payment 6 -status succeeded`.

| Flag | Default | Purpose |
|---|---|---|
| `-url` | `http://localhost:8080/webhooks/payments` | the API's webhook address |
| `-payment` | `0` | payment id (from `POST /bookings/:id/pay`) |
| `-status` | `succeeded` | `succeeded` or `failed` |
| `-age` | `0` | makes the webhook look as if it was sent this long ago, for example `10m` |

- The secret is read from the env `APP_PAYMENT_WEBHOOK_SECRET`, the same env as the server. Give it the same value in the server terminal and the fakepay terminal; if they differ, the signature doesn't match and the server answers `401`.
- The signature is made with `payment.Sign`, the same function the server uses for `Verify` ([payment/signature.go](#booking-project--internal-payment-signature-go)). So the way of signing (`timestamp + "." + body`) can't differ between sender and receiver.
- Headers sent: `X-Webhook-Timestamp` (Unix seconds) and `X-Webhook-Signature` (HMAC-SHA256 in hex).
- `-age 10m` moves the timestamp back 10 minutes. The server only accepts webhooks whose age is within `payment.webhook_tolerance` (5 minutes), so an old intercepted webhook can't be sent again (a **replay attack**).
- Errors from `json.Marshal` and `http.NewRequest` are ignored on purpose (`_`), because this is a helper for trying things out, not part of the API. In a real app, this program is replaced by webhooks from the real payment gateway.

Real result in the slides (step 20): a correct webhook is accepted, a webhook that is too old is rejected:

| Command | Result |
|---|---|
| `go run ./cmd/fakepay -payment 6 -status succeeded` | `sent {"payment_id":6,"status":"succeeded"} -> 200 {"id":6,...,"status":"succeeded",...}` |
| `fakepay -payment 6 -status failed -age 10m` | `sent {"payment_id":6,"status":"failed"} -> 401 {"error":{"code":"bad_signature",...}}` |

Step 22: the same webhook sent twice, then a late `failed`. Only the first one changes the data:

```text
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
```

**In the slides:** created in step 19, together with the HMAC signature (the webhook handler exists since step 18), then `-age` and the timestamp in step 20 ([Ticket Booking API: From Zero](#booking--slides)).
