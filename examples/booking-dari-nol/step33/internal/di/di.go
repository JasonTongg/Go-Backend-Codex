package di

import (
	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/platform"
	"booking/internal/repository"
	"booking/internal/server"
	"booking/internal/service"
	"booking/internal/worker"
)

// InitializeApp merakit seluruh aplikasi dengan tangan: panggil setiap provider berurutan,
// teruskan hasilnya ke provider berikutnya. cleanup menutup koneksi yang sudah dibuka.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	logger := platform.NewLogger(cfg.Server)
	db, closeDB, err := platform.NewDB(cfg.Database, logger)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // database sudah terbuka: tutup dulu sebelum menyerah
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)

	// repository
	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	paymentRepo := repository.NewPaymentGorm(db)
	userRepo := repository.NewUserGorm(db)

	// service
	cache := service.NewEventCache(rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	eventSvc := service.NewEventService(eventRepo, cache)
	bookingSvc := service.NewBookingService(bookingRepo, cache, cfg.Booking)
	paymentSvc := service.NewPaymentService(bookingRepo, eventRepo, paymentRepo)

	// handler, router, server, worker
	r := server.NewRouter(logger, authSvc, limiter, cfg.Rate,
		handler.NewAuthHandler(authSvc),
		handler.NewEventHandler(eventSvc),
		handler.NewBookingHandler(bookingSvc),
		handler.NewPaymentHandler(paymentSvc, cfg.Payment),
	)
	srv := server.NewHTTPServer(cfg.Server, r)
	expirer := worker.NewExpirer(bookingRepo, cache, cfg.Booking)
	app := server.NewApp(srv, expirer)

	cleanup := func() {
		closeRedis() // urutan terbalik dari saat dibuka
		closeDB()
	}
	return app, cleanup, nil
}
