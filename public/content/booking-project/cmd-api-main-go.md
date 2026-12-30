```go
package main

import (
	"context"
	"log/slog"
	"os"
	"os/signal"
	"syscall"

	"booking/internal/config"
	"booking/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		slog.Error("config", "error", err)
		os.Exit(1)
	}
	app, cleanup, err := di.InitializeApp(cfg) // dibuat oleh Wire
	if err != nil {
		slog.Error("init", "error", err)
		os.Exit(1)
	}
	defer cleanup() // tutup koneksi (urutannya diatur wire_gen.go)

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	if err := app.Run(ctx); err != nil {
		slog.Error("server", "error", err)
		cleanup()
		os.Exit(1)
	}
	slog.Info("stopped")
}
```

**Kegunaan:** titik masuk program API (`go run ./cmd/api`). Isinya tinggal 37 baris: memuat config, meminta Wire merakit aplikasi, lalu menjalankan `App` sampai dihentikan.

1. `config.Load("config.yaml")`: kalau config salah, `slog.Error` lalu `os.Exit(1)`. Logger kita belum dibuat, jadi baris ini ditulis logger bawaan Go (bentuknya `2026/12/29 ... ERROR ...`).
2. `di.InitializeApp(cfg)` (kode buatan Wire di [wire_gen.go](#booking-project--internal-di-wire-gen-go)): membuat logger, membuka PostgreSQL dan Redis, menjalankan migration, lalu membuat semua repository, service, handler, dan worker. Kalau gagal (misalnya database mati), `slog.Error("init", ...)` lalu exit 1.
3. `defer cleanup()`: saat `main` selesai, Redis lalu database ditutup.
4. `signal.NotifyContext`: `ctx` batal saat Ctrl+C (SIGINT) atau SIGTERM, sinyal yang dikirim platform (misalnya Docker atau Kubernetes) saat mematikan aplikasi.
5. `app.Run(ctx)` menjalankan server dan worker, dan baru kembali setelah keduanya berhenti dengan rapi (lihat [server/app.go](#booking-project--internal-server-app-go)).

- Setiap kegagalan keluar dengan exit code 1, jadi skrip deploy tahu server tidak jalan. Di langkah 3, server yang gagal listen (port terpakai) malah keluar dengan exit code 0.
- `cleanup()` dipanggil manual sebelum `os.Exit(1)`, karena `os.Exit` langsung mematikan program **tanpa** menjalankan `defer`.
- Semua yang dulu ada di sini (120 baris di langkah 24) pindah ke [platform/platform.go](#booking-project--internal-platform-platform-go), [server/router.go](#booking-project--internal-server-router-go), dan `server/app.go`.

Hasil asli di slide (langkah 25), server dijalankan dengan `APP_SERVER_MODE=prod` (salah ketik) dan menolak jalan:

```text
2026/12/29 15:53:29 ERROR config error="invalid config:\nserver.mode must be debug or release (got \"prod\")"
```

**Di slide:** dibuat di langkah 2 (merakit lapisan event), PostgreSQL dan migration di langkah 3, config Viper dan cek error `r.Run` di langkah 4, booking di langkah 5 dan 6, `cfg.Booking` di langkah 12, worker dan graceful shutdown di langkah 13, pembayaran di langkah 15, secret webhook di langkah 17, login di langkah 20, admin di langkah 21, Redis di langkah 22, rate limit di langkah 23, `slog` dan `gin.New()` di langkah 24, lalu dipangkas menjadi 37 baris dengan Wire dan `App` di langkah 25 ([API Booking Tiket: Dari Nol](#booking--slides)).
