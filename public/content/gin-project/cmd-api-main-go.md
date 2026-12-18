**Kegunaan:** titik masuk yang tipis. `main` hanya memuat config, meminta Wire merakit `App`, menjalankan server, dan menangani **graceful shutdown**: saat menerima `SIGINT` atau `SIGTERM`, server berhenti menerima request baru dan menunggu request yang sedang jalan selesai (maksimal `shutdown_timeout`). `defer cleanup()` baru berjalan setelah itu, jadi database dan Redis ditutup **setelah** server selesai memakainya. Lihat [Server](#gin--server).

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
