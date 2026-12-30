//go:build wireinject

package di

import (
	"github.com/google/wire"

	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/platform"
	"booking/internal/repository"
	"booking/internal/server"
	"booking/internal/service"
	"booking/internal/worker"
)

// InitializeApp is only a list of ingredients. The `wire` command reads this file
// and then writes wire_gen.go: the assembly code that calls everything in order.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Booking", "Payment", "Auth", "Redis", "Cache", "Rate"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		// repository: GORM structs are used as their interfaces
		repository.NewEventGorm, wire.Bind(new(repository.EventRepository), new(*repository.EventGorm)),
		repository.NewBookingGorm, wire.Bind(new(repository.BookingRepository), new(*repository.BookingGorm)),
		repository.NewPaymentGorm, wire.Bind(new(repository.PaymentRepository), new(*repository.PaymentGorm)),
		repository.NewUserGorm, wire.Bind(new(repository.UserRepository), new(*repository.UserGorm)),
		service.NewEventCache,
		service.NewEventService,
		service.NewBookingService,
		service.NewPaymentService,
		service.NewAuthService,
		handler.NewHealthHandler,
		handler.NewEventHandler,
		handler.NewBookingHandler,
		handler.NewPaymentHandler,
		handler.NewAuthHandler,
		worker.NewExpirer,
		server.NewRouter,
		server.NewHTTPServer,
		server.NewApp,
	)
	return nil, nil, nil
}
