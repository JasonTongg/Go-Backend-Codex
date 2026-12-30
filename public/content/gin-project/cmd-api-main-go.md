**Kegunaan:** titik masuk program. `main` hanya:

1. memuat `config.yaml` dengan `config.Load`. Kalau gagal, `log.Fatalf`, karena logger belum dibuat;
2. meminta Wire merakit aplikasi (`di.InitializeApp`). Kalau gagal, `slog.Error("init failed", ...)` lalu `os.Exit(1)`: logger sudah dipasang di dalam `di`, jadi log-nya tercatat sebagai `ERROR`;
3. `defer cleanup()`: saat `main` selesai, database lalu Redis ditutup;
4. menjalankan `srv.ListenAndServe()` di goroutine lain, lalu menunggu Ctrl+C (`SIGINT`) atau `SIGTERM`;
5. memanggil `stop()`, supaya Ctrl+C kedua langsung mematikan program;
6. **drain**: `app.Health.Drain()` membuat `/readyz` menjawab 503, lalu menunggu `server.drain_delay` (5 detik di `config.yaml`). Selama itu request yang masih datang tetap dilayani;
7. **graceful shutdown**: `srv.Shutdown` berhenti menerima koneksi baru dan menunggu request yang sedang berjalan, paling lama 10 detik.

```anim
{
  "title": "Berhenti dengan rapi: drain dulu, baru Shutdown",
  "layout": "sequence",
  "nodes": [
    {"id": "sig", "label": "sinyal", "sub": "Ctrl+C / SIGTERM"},
    {"id": "main", "label": "`main`"},
    {"id": "health", "label": "`Health`"},
    {"id": "srv", "label": "server", "sub": "goroutine"},
    {"id": "res", "label": "DB + Redis"}
  ],
  "edges": [
    {"from": "main", "to": "srv", "label": "`go func()`"},
    {"from": "sig", "to": "main", "label": "SIGTERM"},
    {"from": "main", "to": "health", "label": "`Drain()`"},
    {"from": "main", "to": "main", "id": "sleep", "label": "drain_delay"},
    {"from": "main", "to": "srv", "id": "stop", "label": "`Shutdown`"},
    {"from": "main", "to": "res", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["main", "srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "srv"}, "text": "Server mulai melayani request di goroutine terpisah, lalu `main` menunggu di `<-ctx.Done()`."},
    {"nodes": ["sig", "main"], "edges": ["sig>main"], "token": {"edge": "sig>main", "label": "sinyal"}, "text": "Sinyal datang: `ctx` selesai, dan `stop()` membuat Ctrl+C kedua langsung mematikan program."},
    {"nodes": ["health"], "edges": ["main>health"], "token": {"edge": "main>health", "label": "drain"}, "text": "`Drain()`: mulai sekarang `/readyz` menjawab 503, jadi load balancer berhenti mengirim request baru."},
    {"nodes": ["main"], "edges": ["sleep"], "text": "`main` menunggu selama `drain_delay`. Request yang masih datang tetap dilayani."},
    {"nodes": ["srv"], "edges": ["stop"], "token": {"edge": "stop", "label": "Shutdown"}, "text": "`srv.Shutdown`: berhenti menerima koneksi baru, tunggu request yang sedang berjalan, paling lama 10 detik."},
    {"nodes": ["res"], "edges": ["main>res"], "token": {"edge": "main>res", "label": "tutup"}, "text": "`main` selesai, `defer cleanup()` menutup database lalu Redis, dan program keluar."}
  ]
}
```

`ListenAndServe` selalu mengembalikan error. `http.ErrServerClosed` berarti berhenti normal karena `Shutdown`, jadi tidak dianggap gagal. Lihat [Server, Graceful Shutdown & Konfigurasi](#gin--server).

**Di slide:** dibuat di langkah 8 dan berubah di hampir setiap langkah sampai langkah 42. Di langkah 43 isinya pindah ke `platform`, `server`, dan `di`; Wire di langkah 44, graceful shutdown di langkah 45, drain bersama health check di langkah 46 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package main

import (
	"context"
	"errors"
	"log"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err) // logger belum dibuat, jadi pakai log biasa
	}
	app, cleanup, err := di.InitializeApp(cfg) // dibuat oleh Wire
	if err != nil {
		// logger sudah dipasang di dalam di: catat sebagai ERROR, lalu keluar
		slog.Error("init failed", "error", err)
		os.Exit(1)
	}
	defer cleanup() // tutup database lalu Redis (urutan dari wire_gen.go)

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	srv := app.HTTP
	go func() {
		slog.Info("listening", "addr", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			slog.Error("listen failed", "error", err)
			os.Exit(1)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	stop()       // sinyal berikutnya (Ctrl+C kedua) langsung mematikan program

	// /readyz menjawab 503, load balancer berhenti mengirim request baru ke sini.
	// Selama drain_delay, request yang masih datang tetap dilayani.
	app.Health.Drain()
	slog.Info("draining", "delay", cfg.Server.DrainDelay)
	time.Sleep(cfg.Server.DrainDelay)
	slog.Info("shutting down")

	// berhenti menerima request baru, tunggu yang sedang berjalan (maks. 10 detik)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		slog.Error("shutdown failed", "error", err)
	}
	slog.Info("server stopped")
}
```

Hasil asli (langkah 46, dengan `drain_delay` 3 detik) saat server dihentikan dengan `SIGTERM`. Selama 3 detik itu `/readyz` menjawab 503, sedangkan `/products` tetap 200:

```text
time=2026-12-29T15:03:12.887+07:00 level=INFO msg=listening addr=:8080
time=2026-12-29T15:03:12.924+07:00 level=INFO msg=draining delay=3s
time=2026-12-29T15:03:15.930+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:03:15.930+07:00 level=INFO msg="server stopped"
```
