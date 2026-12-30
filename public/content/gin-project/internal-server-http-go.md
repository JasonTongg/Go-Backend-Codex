**Kegunaan:** membuat `http.Server` dengan batas waktu, supaya client yang lambat atau nakal tidak bisa menahan koneksi selamanya.

| Field | Nilai | Batas untuk |
|---|---|---|
| `ReadHeaderTimeout` | 5 detik | membaca header request |
| `ReadTimeout` | 10 detik | membaca seluruh request |
| `WriteTimeout` | 15 detik | menulis response |
| `IdleTimeout` | 60 detik | koneksi keep-alive yang menganggur |

- `r.Run()` milik Gin memakai server tanpa batas waktu ini. Karena itu server dibuat sendiri.
- Hasil asli: client yang mengirim header sangat pelan diputus oleh server setelah `ReadHeaderTimeout`.
- Server ini dibungkus `App` (`server/app.go`), lalu Wire mengembalikannya ke `main.go`, yang menjalankan `ListenAndServe` dan `Shutdown`.

Lihat [Server, Graceful Shutdown & Konfigurasi](#gin--server).

**Di slide:** dibuat di langkah 45 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package server

import (
	"net/http"
	"time"

	"github.com/gin-gonic/gin"

	"toko/internal/config"
)

// NewHTTPServer: http.Server dengan batas waktu, supaya client yang lambat
// atau nakal tidak bisa menahan koneksi selamanya.
func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              srv.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // batas membaca header request
		ReadTimeout:       10 * time.Second, // batas membaca seluruh request
		WriteTimeout:      15 * time.Second, // batas menulis response
		IdleTimeout:       60 * time.Second, // koneksi keep-alive yang menganggur
	}
}
```
