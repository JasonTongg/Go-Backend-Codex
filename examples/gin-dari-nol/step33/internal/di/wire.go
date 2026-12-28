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

// InitializeServer hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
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
