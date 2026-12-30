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

// NewHTTPServer: http.Server dengan batas waktu, supaya client yang lambat
// atau nakal tidak bisa menahan koneksi selamanya.
func NewHTTPServer(cfg config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // batas membaca header request
		ReadTimeout:       10 * time.Second, // batas membaca seluruh request
		WriteTimeout:      15 * time.Second, // batas menulis response
		IdleTimeout:       60 * time.Second, // koneksi keep-alive yang menganggur
	}
}

// App: semua yang berjalan terus selama aplikasi hidup: server HTTP dan worker
type App struct {
	HTTP    *http.Server
	Expirer *worker.Expirer
}

func NewApp(srv *http.Server, expirer *worker.Expirer) *App {
	return &App{HTTP: srv, Expirer: expirer}
}

// Run menjalankan server dan worker sampai ctx batal (Ctrl+C / SIGTERM), lalu berhenti dengan rapi:
// berhenti menerima request baru, tunggu request yang sedang berjalan, tunggu worker selesai.
func (a *App) Run(ctx context.Context) error {
	ctx, stop := context.WithCancel(ctx) // supaya worker juga bisa dihentikan saat server gagal jalan
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { a.Expirer.Run(ctx) }) // worker berhenti sendiri saat ctx batal

	errc := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", a.HTTP.Addr)
		if err := a.HTTP.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			errc <- err // contoh: port sudah dipakai
		}
	}()

	var err error
	select {
	case <-ctx.Done(): // sinyal berhenti
	case err = <-errc: // server gagal jalan
	}
	slog.Info("shutting down")
	stop() // worker ikut berhenti, apa pun penyebabnya
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if serr := a.HTTP.Shutdown(shutdownCtx); serr != nil {
		slog.Error("shutdown", "error", serr)
	}
	wg.Wait() // tunggu worker
	return err
}
