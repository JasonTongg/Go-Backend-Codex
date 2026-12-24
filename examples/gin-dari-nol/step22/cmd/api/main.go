package main

import (
	"log"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	r, cleanup, err := di.InitializeRouter(cfg) // rakit semua komponen
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // tutup Redis lalu database

	r.Run(cfg.Server.Addr)
}
