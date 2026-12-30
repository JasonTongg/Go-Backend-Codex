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

// InitializeApp hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Rate", "Auth", "Upload"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		validation.Setup,
		repository.NewGorm,
		repository.NewGormUser,
		repository.NewGormCategory, // fitur baru: kategori
		service.NewUploadService,
		service.NewProductService,
		service.NewAuthService,
		service.NewCategoryService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		handler.NewCategoryHandler,
		server.NewRouter,
		server.NewHTTPServer,
		server.NewHealth,
		server.NewApp,
	)
	return nil, nil, nil
}
