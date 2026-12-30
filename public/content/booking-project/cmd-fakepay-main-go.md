```go
// fakepay berpura-pura menjadi payment gateway: mengirim webhook bertanda tangan ke API kita.
//
//	go run ./cmd/fakepay -payment 1 -status succeeded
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
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // secret yang sama dengan API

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

**Kegunaan:** program kecil yang berpura-pura menjadi payment gateway: mengirim webhook bertanda tangan ke `POST /webhooks/payments`, supaya alur bayar bisa dicoba tanpa payment gateway sungguhan. Contoh: `go run ./cmd/fakepay -payment 6 -status succeeded`.

| Flag | Default | Gunanya |
|---|---|---|
| `-url` | `http://localhost:8080/webhooks/payments` | alamat webhook API |
| `-payment` | `0` | id pembayaran (dari `POST /bookings/:id/pay`) |
| `-status` | `succeeded` | `succeeded` atau `failed` |
| `-age` | `0` | webhook dibuat seolah-olah dikirim selama ini yang lalu, misalnya `10m` |

- Secret dibaca dari env `APP_PAYMENT_WEBHOOK_SECRET`, env yang sama dengan server. Isi env itu dengan nilai yang sama di terminal server dan terminal fakepay; kalau berbeda, tanda tangannya tidak cocok dan server menjawab `401`.
- Tanda tangan dibuat dengan `payment.Sign`, fungsi yang sama yang dipakai server untuk `Verify` ([payment/signature.go](#booking-project--internal-payment-signature-go)). Jadi cara menandatangani (`timestamp + "." + body`) tidak mungkin berbeda antara pengirim dan penerima.
- Header yang dikirim: `X-Webhook-Timestamp` (detik Unix) dan `X-Webhook-Signature` (HMAC-SHA256 dalam hex).
- `-age 10m` memundurkan timestamp 10 menit. Server hanya menerima webhook yang umurnya masih di dalam `payment.webhook_tolerance` (5 menit), jadi webhook lama yang disadap tidak bisa dikirim ulang (**replay attack**).
- Error dari `json.Marshal` dan `http.NewRequest` sengaja diabaikan (`_`), karena ini alat bantu untuk mencoba, bukan bagian dari API. Di aplikasi sungguhan, program ini diganti webhook dari payment gateway asli.

Hasil asli di slide (langkah 20): webhook yang benar diterima, webhook yang terlalu lama ditolak:

| Perintah | Hasil |
|---|---|
| `go run ./cmd/fakepay -payment 6 -status succeeded` | `sent {"payment_id":6,"status":"succeeded"} -> 200 {"id":6,...,"status":"succeeded",...}` |
| `fakepay -payment 6 -status failed -age 10m` | `sent {"payment_id":6,"status":"failed"} -> 401 {"error":{"code":"bad_signature",...}}` |

Langkah 22: webhook yang sama dikirim dua kali, lalu `failed` yang terlambat. Hanya yang pertama mengubah data:

```text
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
```

**Di slide:** dibuat di langkah 19, bersama tanda tangan HMAC (handler webhook sudah ada sejak langkah 18), lalu `-age` dan timestamp di langkah 20 ([API Booking Tiket: Dari Nol](#booking--slides)).
