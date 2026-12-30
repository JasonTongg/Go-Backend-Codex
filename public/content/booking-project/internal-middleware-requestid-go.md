**Kegunaan:** memberi setiap request satu ID yang dikirim balik di header `X-Request-ID`. Pembeli yang mendapat error bisa melaporkan ID itu, dan semua baris log request tersebut ditemukan dengan satu `grep`.

- Kalau client (misalnya load balancer) sudah mengirim `X-Request-ID`, ID itu yang dipakai, supaya satu request punya ID yang sama dari load balancer sampai log API.
- `validID`: ID dari client hanya dipakai kalau berisi huruf, angka, `_`, atau `-`, paling panjang 64. ID ini ditulis ke log, jadi isi aneh (spasi, baris baru, teks sangat panjang) tidak boleh masuk dan merusak atau memalsukan baris log.
- Kalau tidak ada atau tidak valid, dibuat baru dengan `rand.Text()` (Go 1.24 ke atas): 26 huruf acak.
- `c.Set("requestID", id)` menitipkan ID untuk middleware `Logger`. Header dipasang **sebelum** `c.Next()`, karena setelah handler menulis body, header tidak bisa ditambah lagi.
- Di router middleware ini dipasang paling awal, supaya semua yang berjalan sesudahnya sudah punya ID.

Hasil asli di langkah 32:

| Request | Header response |
|---|---|
| `GET /events/1` | `X-Request-Id: 4AUVT4SZ7W2ADWOWUN3PJTT3GL` |
| `GET /events/1` dengan `X-Request-ID: dari-load-balancer-42` | `X-Request-Id: dari-load-balancer-42` |
| `GET /events` saat PostgreSQL mati (500) | `X-Request-Id: S26XS5LNZBG2JUFG5XP7FBJY42` |

**Di slide:** dibuat di langkah 31 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package middleware

import (
	"crypto/rand"
	"regexp"

	"github.com/gin-gonic/gin"
)

// validID: ID dari client hanya dipakai kalau pendek dan aman ditulis ke log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID memberi setiap request satu ID. ID dari header X-Request-ID dipakai kalau ada
// (misalnya dari load balancer), kalau tidak dibuat baru. ID ikut dikirim di response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 huruf acak
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```
