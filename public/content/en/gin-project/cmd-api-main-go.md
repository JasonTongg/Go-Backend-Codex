**What it is for:** a thin entry point. `main` only loads the config, asks Wire to assemble `App`, runs the server, and handles **graceful shutdown**: on `SIGINT` or `SIGTERM` the server stops accepting new requests and waits for running ones to finish (at most `shutdown_timeout`). `defer cleanup()` runs only after that, so the database and Redis are closed **after** the server is done using them. See [Server](#gin--server).

```anim
{
  "title": "Graceful shutdown: SIGTERM, Shutdown, then defer cleanup()",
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
    {"from": "srv", "to": "srv", "label": "wait for requests"},
    {"from": "srv", "to": "run", "label": "done", "dashed": true},
    {"from": "run", "to": "deps", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["srv"], "edges": ["run>srv"], "token": {"edge": "run>srv", "label": "start"}, "text": "`run()` starts `ListenAndServe` in another goroutine, then waits in `select`."},
    {"nodes": ["run"], "edges": ["os>run"], "token": {"edge": "os>run", "label": "signal"}, "text": "When `SIGINT` or `SIGTERM` arrives, `<-ctx.Done()` is ready and `select` stops waiting."},
    {"nodes": ["srv"], "edges": ["shut"], "token": {"edge": "shut", "label": "ctx"}, "text": "`run()` calls `Shutdown` with a time limit of `shutdown_timeout`."},
    {"nodes": ["srv"], "edges": ["srv>srv"], "text": "The server stops accepting new requests and waits for the running ones to finish."},
    {"nodes": ["run"], "edges": ["srv>run"], "token": {"edge": "srv>run", "label": "return"}, "text": "`Shutdown` returns, and `run()` returns its result."},
    {"nodes": ["deps"], "edges": ["run>deps"], "token": {"edge": "run>deps", "label": "defer"}, "text": "Only then does `defer cleanup()` run and close the database and Redis."}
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
