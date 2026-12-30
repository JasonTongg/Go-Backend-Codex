**Kegunaan:** satu struct berisi semua yang dibutuhkan `main.go` dari Wire: `http.Server` (untuk `ListenAndServe` dan `Shutdown`) dan `Health` (untuk `Drain` saat server mulai berhenti).

- Injector Wire hanya mengembalikan satu nilai (ditambah fungsi cleanup dan error). Karena `main.go` butuh dua hal, keduanya dibungkus `App`.
- `NewApp` adalah provider biasa, ada di daftar `wire.Build` di `di/wire.go`.

**Di slide:** dibuat di langkah 46. Sebelumnya, di langkah 45, injector hanya mengembalikan `*http.Server` ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package server

import "net/http"

// App: yang dibutuhkan main.go, dirakit oleh Wire
type App struct {
	HTTP   *http.Server
	Health *Health
}

func NewApp(srv *http.Server, health *Health) *App {
	return &App{HTTP: srv, Health: health}
}
```
