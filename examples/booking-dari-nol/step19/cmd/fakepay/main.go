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
	"strings"

	"booking/internal/payment"
)

func main() {
	url := flag.String("url", "http://localhost:8080/webhooks/payments", "alamat webhook API")
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // secret yang sama dengan API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	answer, _ := io.ReadAll(resp.Body)
	fmt.Printf("sent %s -> %d %s\n", body, resp.StatusCode, answer)
}
