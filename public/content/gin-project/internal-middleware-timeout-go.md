**Kegunaan:** memberi setiap request batas waktu (`server.request_timeout`, 5 detik). Context request diganti dengan context yang punya batas waktu. Database (lewat `WithContext`) dan Redis memakai context itu, jadi pekerjaan mereka otomatis berhenti saat waktunya habis.

- `defer cancel()` wajib, supaya timer dilepas saat request selesai lebih cepat.
- Kalau waktunya habis, query mengembalikan `context.DeadlineExceeded`, dan `ErrorHandler` menjawab 504 `timeout`.
- Middleware ini tidak menghentikan handler secara paksa. Yang berhenti adalah pekerjaan yang memakai context.
- Dipasang paling akhir di router, jadi batas waktunya berlaku untuk handler, service, dan repository.

Hasil asli di slide: dengan tabel produk sengaja dikunci, request dijawab 504 `timeout` setelah batas waktunya habis, bukan menunggu terus (langkah 36). Lihat [Context, Goroutine & Timeout](#gin--context).

**Di slide:** dibuat di langkah 36 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package middleware

import (
	"context"
	"time"

	"github.com/gin-gonic/gin"
)

// Timeout memberi setiap request batas waktu. Database dan Redis yang memakai
// c.Request.Context() otomatis berhenti saat batas waktunya habis.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // wajib: lepaskan timer saat request selesai
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
```
