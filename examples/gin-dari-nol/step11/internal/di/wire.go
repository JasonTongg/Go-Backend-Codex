//go:build wireinject

package di

import (
	"github.com/gin-gonic/gin"
	"github.com/google/wire"

	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/platform"
	"toko/internal/repository"
	"toko/internal/server"
	"toko/internal/service"
)

// InitializeRouter hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Rate"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		repository.NewGorm,
		service.NewProductService,
		handler.NewProductHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
