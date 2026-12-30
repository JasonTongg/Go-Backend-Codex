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
	// 1. logger dulu (log migration ikut memakai formatnya), lalu database dan Redis
	logger := platform.NewLogger(cfg.Server)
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

	// 2. repository -> service -> handler, sama seperti langkah 8
	productRepo := repository.NewGorm(db)
	userRepo := repository.NewGormUser(db)
	uploadSvc := service.NewUploadService(cfg.Upload)
	productSvc := service.NewProductService(productRepo, rdb, cfg.Cache, uploadSvc)
	authSvc := service.NewAuthService(userRepo, rdb, limiter, cfg.Rate, cfg.Auth)
	productH := handler.NewProductHandler(productSvc, uploadSvc)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(uploadSvc)

	// 3. router Gin dengan semua middleware dan route
	r := server.NewRouter(cfg, logger, limiter, authSvc, productH, authH, uploadH)

	cleanup := func() {
		closeRedis()
		closeDB()
	}
	return r, cleanup, nil
}
