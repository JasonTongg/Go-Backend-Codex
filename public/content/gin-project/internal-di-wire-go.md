**Kegunaan:** daftar semua provider di satu tempat. File ini hanya dibaca oleh perintah `wire` (build tag `wireinject`) dan tidak ikut dikompilasi ke program. Beberapa hal yang dipakai:

- `wire.FieldsOf` mengambil bagian-bagian `*config.Config` (`Server`, `Database`, ...) sebagai provider, jadi `NewDB` cukup meminta `config.Database`, bukan seluruh config.
- `wire.Bind` memberi tahu Wire bahwa `*service.AuthService` memenuhi `middleware.TokenVerifier`.
- `wire.Struct(new(App), "*")` mengisi semua field `App`.
- Repository mengembalikan **interface** (`UserRepository`), jadi tidak perlu `Bind` tambahan untuk itu.

Lihat [Provider Set](#wire--provider-set) dan [Binding Interface](#wire--binding-interface).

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
	// bagian config menjadi provider masing-masing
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
