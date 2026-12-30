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
