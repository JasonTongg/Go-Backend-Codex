**Kegunaan:** memberi setiap request sebuah ID, supaya satu request bisa dicari di log.

- Kalau client mengirim header `X-Request-ID` (paling panjang 64 karakter), ID itu yang dipakai. Kalau tidak, dibuat 16 karakter hex acak.
- ID disimpan dengan `c.Set("request_id", id)` (dibaca `Logger` dan `ErrorHandler`), lalu dikirim balik di header response `X-Request-ID`.
- Header dipasang **sebelum** `c.Next()`, karena setelah handler menulis body, header tidak bisa ditambah lagi.

Hasil asli: request dengan `X-Request-ID: coba-123` mendapat response dengan header `X-Request-Id: coba-123`, dan log server mencatat `request_id=coba-123` ([docs/curl.md](#gin-project--docs-curl-md)).

**Di slide:** dibuat di langkah 13 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"crypto/rand"
	"encoding/hex"

	"github.com/gin-gonic/gin"
)

// RequestID memberi setiap request sebuah ID. Kalau client sudah mengirim
// header X-Request-ID, ID itu yang dipakai; kalau tidak, dibuat ID acak.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 { // ID dari client tidak dipercaya: batasi panjangnya
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b) // 16 karakter hex
		}
		c.Set("request_id", id)      // untuk logger dan handler
		c.Header("X-Request-ID", id) // untuk client, dipasang SEBELUM c.Next()
		c.Next()
	}
}
```
