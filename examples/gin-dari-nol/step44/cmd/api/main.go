package main

import (
	"log"
	"log/slog"
	"os"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err) // logger belum dibuat, jadi pakai log biasa
	}
	r, cleanup, err := di.InitializeRouter(cfg) // rakit semua komponen
	if err != nil {
		// logger sudah dipasang di dalam di: catat sebagai ERROR, lalu keluar
		slog.Error("init failed", "error", err)
		os.Exit(1)
	}
	defer cleanup() // tutup database lalu Redis (urutan dari wire_gen.go)

	r.Run(cfg.Server.Addr)
}
