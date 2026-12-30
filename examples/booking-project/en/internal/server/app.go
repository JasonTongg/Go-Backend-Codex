package server

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"sync"
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/config"
	"booking/internal/worker"
)

// NewHTTPServer: an http.Server with timeouts, so slow
// or malicious clients cannot hold a connection forever.
func NewHTTPServer(cfg config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // limit for reading the request headers
		ReadTimeout:       10 * time.Second, // limit for reading the whole request
		WriteTimeout:      15 * time.Second, // limit for writing the response
		IdleTimeout:       60 * time.Second, // idle keep-alive connections
	}
}

// App: everything that keeps running while the app is alive: the HTTP server and the worker
type App struct {
	HTTP    *http.Server
	Expirer *worker.Expirer
}

func NewApp(srv *http.Server, expirer *worker.Expirer) *App {
	return &App{HTTP: srv, Expirer: expirer}
}

// Run runs the server and worker until ctx is canceled (Ctrl+C / SIGTERM), then shuts down cleanly:
// stop accepting new requests, wait for running requests, wait for the worker to finish.
func (a *App) Run(ctx context.Context) error {
	ctx, stop := context.WithCancel(ctx) // so the worker can also be stopped when the server fails to run
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { a.Expirer.Run(ctx) }) // the worker stops by itself when ctx is canceled

	errc := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", a.HTTP.Addr)
		if err := a.HTTP.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			errc <- err // example: the port is already in use
		}
	}()

	var err error
	select {
	case <-ctx.Done(): // stop signal
	case err = <-errc: // server failed to start
	}
	slog.Info("shutting down")
	stop() // the worker stops too, whatever the reason
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if serr := a.HTTP.Shutdown(shutdownCtx); serr != nil {
		slog.Error("shutdown", "error", serr)
	}
	wg.Wait() // wait for the worker
	return err
}
