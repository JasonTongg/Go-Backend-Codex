**What it is for:** the ingredient list for Wire. It holds only `wire.Build(...)` with every provider. The `wire ./internal/di` command reads this file and writes `wire_gen.go`.

- `//go:build wireinject`: this file is not compiled into the program. The program uses `wire_gen.go`.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: each named field of `Config` becomes its own ingredient, so `NewDB` only asks for a `config.DatabaseConfig`. `NewRouter` asks for the whole `*config.Config`, so `CORS` and `Rate` don't need to be named.
- The order of the providers here doesn't matter. Wire works out who needs what and puts them in order itself.
- `return nil, nil, nil` is only there to keep this file valid Go code.
- If an ingredient is missing, `wire` fails with a message naming the missing type.

See [What Is Wire & Dependency Injection](#wire--pengantar) and [Struct Providers, Values & FieldsOf](#wire--struct-value).

**In the slides:** created in step 28, `NewHTTPServer` added in step 29, `validation.Setup` in step 32 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
//go:build wireinject

package di

import (
	"net/http"

	"github.com/google/wire"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
	"toko/internal/validation"
)

// InitializeServer is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Auth", "Upload"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		platform.NewLogger,
		validation.Setup,
		repository.NewGorm,
		repository.NewGormUser,
		service.NewProductService,
		service.NewAuthService,
		service.NewUploadService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		server.NewRouter,
		server.NewHTTPServer,
	)
	return nil, nil, nil
}
```
