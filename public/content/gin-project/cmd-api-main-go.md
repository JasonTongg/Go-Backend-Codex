**Kegunaan:** titik masuk yang tipis. `main` hanya memuat config, meminta Wire merakit `App`, menjalankan server, dan menangani **graceful shutdown**: saat menerima `SIGINT` atau `SIGTERM`, server berhenti menerima request baru dan menunggu request yang sedang jalan selesai (maksimal `shutdown_timeout`). `defer cleanup()` baru berjalan setelah itu, jadi database dan Redis ditutup **setelah** server selesai memakainya. Lihat [Server](#gin--server).

```anim
{
  "title": "Graceful shutdown: SIGTERM, Shutdown, lalu defer cleanup()",
  "layout": "sequence",
  "nodes": [
    {"id": "os", "label": "OS"},
    {"id": "run", "label": "`run()`"},
    {"id": "srv", "label": "server"},
    {"id": "deps", "label": "DB + Redis"}
  ],
  "edges": [
    {"from": "run", "to": "srv", "label": "`ListenAndServe`"},
    {"from": "os", "to": "run", "label": "`SIGTERM`"},
    {"id": "shut", "from": "run", "to": "srv", "label": "`Shutdown`"},
    {"from": "srv", "to": "srv", "label": "tunggu request"},
    {"from": "srv", "to": "run", "label": "selesai", "dashed": true},
    {"from": "run", "to": "deps", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["srv"], "edges": ["run>srv"], "token": {"edge": "run>srv", "label": "start"}, "text": "`run()` menjalankan `ListenAndServe` di goroutine lain, lalu menunggu di `select`."},
    {"nodes": ["run"], "edges": ["os>run"], "token": {"edge": "os>run", "label": "sinyal"}, "text": "Saat `SIGINT` atau `SIGTERM` datang, `<-ctx.Done()` terpenuhi dan `select` berhenti menunggu."},
    {"nodes": ["srv"], "edges": ["shut"], "token": {"edge": "shut", "label": "ctx"}, "text": "`run()` memanggil `Shutdown` dengan batas waktu `shutdown_timeout`."},
    {"nodes": ["srv"], "edges": ["srv>srv"], "text": "Server berhenti menerima request baru dan menunggu request yang sedang jalan selesai."},
    {"nodes": ["run"], "edges": ["srv>run"], "token": {"edge": "srv>run", "label": "return"}, "text": "`Shutdown` selesai, dan `run()` mengembalikan hasilnya."},
    {"nodes": ["deps"], "edges": ["run>deps"], "token": {"edge": "run>deps", "label": "defer"}, "text": "Baru setelah itu `defer cleanup()` berjalan dan menutup database dan Redis."}
  ]
}
```

```go
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"

	"example.com/shop/internal/config"
	"example.com/shop/internal/di"
)

func main() {
	if err := run(); err != nil {
		slog.Error("fatal", "err", err)
		os.Exit(1)
	}
}

func run() error {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		return err
	}
	app, cleanup, err := di.InitializeApp(cfg)
	if err != nil {
		return err
	}
	defer cleanup() // menutup Redis dan database setelah server berhenti

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	errCh := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", app.Server.Addr)
		if err := app.Server.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
			errCh <- err
		}
	}()

	select {
	case err := <-errCh:
		return err
	case <-ctx.Done():
	}

	slog.Info("shutting down")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), cfg.Server.ShutdownTimeout)
	defer cancel()
	return app.Server.Shutdown(shutdownCtx)
}
```
