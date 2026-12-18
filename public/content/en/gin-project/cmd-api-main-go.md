**What it is for:** a thin entry point. `main` only loads the config, asks Wire to assemble `App`, runs the server, and handles **graceful shutdown**: on `SIGINT` or `SIGTERM` the server stops accepting new requests and waits for running ones to finish (at most `shutdown_timeout`). `defer cleanup()` runs only after that, so the database and Redis are closed **after** the server is done using them. See [Server](#gin--server).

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
	defer cleanup() // closes Redis and the database after the server stops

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
