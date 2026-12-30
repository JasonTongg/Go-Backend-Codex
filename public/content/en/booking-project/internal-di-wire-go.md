**What it is for:** the ingredient list for Wire. It only holds `wire.Build(...)` with every provider of the app. The command `go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di` reads this file and writes [wire_gen.go](#booking-project--internal-di-wire-gen-go), which calls them all in the right order.

- `//go:build wireinject`: this file is not compiled into the program. The program uses `wire_gen.go`, which has the opposite tag (`!wireinject`).
- `InitializeApp(cfg)` returns `*server.App`, a cleanup function, and an error. `return nil, nil, nil` is only there to keep this file valid Go code.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: eight parts of `Config` become ingredients of their own, so each provider asks only for the part it needs. Example: `worker.NewExpirer` asks for `config.BookingConfig`, not the whole `Config`.
- `wire.Bind(new(repository.BookingRepository), new(*repository.BookingGorm))`: the service asks for an **interface**, and Wire gives it the GORM struct. Because the service depends on an interface, the test in step 37 can give it a fake repository (see [service/payment_test.go](#booking-project--internal-service-payment-test-go)).
- The order of the providers in this list doesn't matter. Wire looks at each function's parameters and works out by itself what has to be created first.
- If an ingredient is missing or a type doesn't match, the `wire` command fails before the program runs, not while the server is already serving buyers. In the old `main.go` (120 lines), a wrong order only showed up when the program ran.

See [What Wire & Dependency Injection Are](#wire--pengantar), [Binding Interfaces](#wire--binding-interface), and [Struct Providers, Values & FieldsOf](#wire--struct-value).

**In the slides:** created in step 34, then `handler.NewHealthHandler` was added in step 35 for `/healthz` and `/readyz` ([Ticket Booking API: From Zero](#booking--slides)).

```go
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
```
