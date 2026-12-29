**Kegunaan:** titik masuk program. `main` hanya:

1. memuat `config.yaml` dengan `config.Load`;
2. meminta Wire merakit server (`di.InitializeServer`), lalu `defer cleanup()`;
3. menjalankan `srv.ListenAndServe()` di goroutine lain;
4. menunggu Ctrl+C (`SIGINT`) atau `SIGTERM`;
5. **graceful shutdown**: `srv.Shutdown` berhenti menerima request baru dan menunggu request yang sedang berjalan, paling lama 10 detik;
6. setelah `main` selesai, `defer cleanup()` menutup database dan Redis.

```anim
{
  "title": "Graceful shutdown: request baru ditolak, request lama selesai",
  "layout": "sequence",
  "nodes": [
    {"id": "sig", "label": "sinyal", "sub": "Ctrl+C / SIGTERM"},
    {"id": "main", "label": "`main`"},
    {"id": "srv", "label": "server", "sub": "goroutine"},
    {"id": "res", "label": "Redis + DB"}
  ],
  "edges": [
    {"from": "main", "to": "srv", "label": "`go func()`"},
    {"from": "main", "to": "main", "id": "wait", "label": "`<-ctx.Done()`"},
    {"from": "sig", "to": "main", "label": "SIGTERM"},
    {"from": "main", "to": "srv", "id": "stop", "label": "`Shutdown`"},
    {"from": "srv", "to": "srv", "id": "drain", "label": "maks 10 dtk"},
    {"from": "main", "to": "res", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["main", "srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "srv"}, "text": "Server mulai melayani request di goroutine terpisah."},
    {"nodes": ["main"], "edges": ["wait"], "text": "`main` menunggu Ctrl+C atau SIGTERM."},
    {"nodes": ["sig", "main"], "edges": ["sig>main"], "token": {"edge": "sig>main", "label": "sinyal"}, "text": "Sinyal datang: `ctx` dari `signal.NotifyContext` selesai, dan log menulis `shutting down...`."},
    {"nodes": ["main", "srv"], "edges": ["stop"], "token": {"edge": "stop", "label": "Shutdown"}, "text": "`srv.Shutdown` membuat server berhenti menerima request baru."},
    {"nodes": ["srv"], "edges": ["drain"], "text": "Server menunggu request yang sedang berjalan, paling lama 10 detik. Lalu log menulis `server stopped`."},
    {"nodes": ["main", "res"], "edges": ["main>res"], "token": {"edge": "main>res", "label": "tutup"}, "text": "`main` selesai, `defer cleanup()` menutup database dan Redis, lalu program keluar."}
  ]
}
```

`ListenAndServe` selalu mengembalikan error. `http.ErrServerClosed` berarti berhenti normal karena `Shutdown`, jadi tidak dianggap gagal. Lihat [Server, Graceful Shutdown & Konfigurasi](#gin--server).

**Di slide:** dibuat di langkah 8 dan berubah di banyak langkah. Sejak langkah 28 isinya tinggal config dan Wire, dan graceful shutdown ditambah di langkah 29 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package main

import (
	"context"
	"errors"
	"log"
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
		log.Fatalf("config: %v", err)
	}
	srv, cleanup, err := di.InitializeServer(cfg) // dibuat oleh Wire
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // tutup Redis lalu database

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		log.Printf("listening on %s", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	log.Println("shutting down...")

	// berhenti menerima request baru, tunggu yang sedang berjalan (maks. 10 detik)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		log.Printf("shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

Hasil asli saat server dihentikan dengan `kill -TERM <pid>`:

```text
2026/12/29 11:46:23 shutting down...
2026/12/29 11:46:23 server stopped
```
