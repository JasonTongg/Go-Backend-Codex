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
