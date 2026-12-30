**What it is for:** the list of ingredients for Wire. It only holds `wire.Build(...)` with every provider. The `wire ./internal/di` command reads this file and writes `wire_gen.go`.

- `//go:build wireinject`: this file is not compiled into the program. The program uses `wire_gen.go`.
- `InitializeApp` returns a `*server.App` (the HTTP server + health checks), a cleanup function, and an error.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: each `Config` field named becomes an ingredient of its own, so `NewDB` only has to ask for `config.DatabaseConfig`. `NewRouter` asks for the whole `*config.Config`, so `CORS` doesn't need to be named.
- The order of the providers here doesn't matter. Wire works out who needs what, then puts them in order.
- `return nil, nil, nil` is only there so the file stays valid Go.
- If an ingredient is missing, `wire` fails with a message naming the missing type.

See [What Wire & Dependency Injection Are](#wire--pengantar) and [Struct Providers, Values & FieldsOf](#wire--struct-value).

**In the slides:** created in step 44 (`InitializeRouter`), became `InitializeServer` with `NewHTTPServer` in step 45, `InitializeApp` with `NewHealth` and `NewApp` in step 46, `validation.Setup` in step 50 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
//go:build wireinject

package di

import (
	"github.com/google/wire"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
	"toko/internal/validation"
)

// InitializeApp is only a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Rate", "Auth", "Upload"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		validation.Setup,
		repository.NewGorm,
		repository.NewGormUser,
		service.NewUploadService,
		service.NewProductService,
		service.NewAuthService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		server.NewRouter,
		server.NewHTTPServer,
		server.NewHealth,
		server.NewApp,
	)
	return nil, nil, nil
}
```
