**What it is for:** the list of all providers in one place. Only the `wire` command reads this file (build tag `wireinject`); it is not compiled into the program. Things it uses:

- `wire.FieldsOf` takes the parts of `*config.Config` (`Server`, `Database`, ...) as providers, so `NewDB` asks only for `config.Database`, not the whole config.
- `wire.Bind` tells Wire that `*service.AuthService` satisfies `middleware.TokenVerifier`.
- `wire.Struct(new(App), "*")` fills every field of `App`.
- The repositories return **interfaces** (`UserRepository`), so no extra `Bind` is needed for them.

See [Provider Set](#wire--provider-set) and [Binding Interface](#wire--binding-interface).

```go
//go:build wireinject

package di

import (
	"example.com/shop/internal/config"
	"example.com/shop/internal/handler"
	"example.com/shop/internal/middleware"
	"example.com/shop/internal/platform"
	"example.com/shop/internal/repository"
	"example.com/shop/internal/server"
	"example.com/shop/internal/service"
	"github.com/google/wire"
)

var providers = wire.NewSet(
	// each part of the config becomes its own provider
	wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "JWT", "Cache", "RateLimit"),

	platform.NewDB,
	platform.NewRedis,
	platform.NewLimiter,

	repository.NewUserRepository,
	repository.NewProductRepository,

	service.NewAuthService,
	service.NewProductService,
	wire.Bind(new(middleware.TokenVerifier), new(*service.AuthService)),

	handler.NewAuthHandler,
	handler.NewProductHandler,
	handler.NewHealthHandler,

	server.NewRouter,
	server.NewHTTPServer,

	wire.Struct(new(App), "*"),
)

func InitializeApp(cfg *config.Config) (*App, func(), error) {
	wire.Build(providers)
	return nil, nil, nil
}
```
