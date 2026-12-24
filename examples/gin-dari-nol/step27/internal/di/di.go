package di

import (
	"github.com/gin-gonic/gin"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
)

// InitializeRouter merakit semua komponen dengan tangan, dari bawah ke atas.
// Fungsi kedua (cleanup) menutup database dan Redis saat aplikasi berhenti.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	// 1. koneksi keluar: database, Redis, dan yang dibangun di atasnya
	db, closeDB, err := platform.NewDB(cfg.Database)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // database sudah terbuka: tutup lagi sebelum keluar
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)
	logger := platform.NewLogger()

	// 2. repository -> service -> handler, sama seperti langkah 8
	productRepo := repository.NewGorm(db)
	userRepo := repository.NewGormUser(db)
	productSvc := service.NewProductService(productRepo, rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	productH := handler.NewProductHandler(productSvc)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))

	// 3. router Gin dengan semua middleware dan route
	r := server.NewRouter(cfg, logger, limiter, authSvc, productH, authH, uploadH)

	cleanup := func() {
		closeRedis()
		closeDB()
	}
	return r, cleanup, nil
}
