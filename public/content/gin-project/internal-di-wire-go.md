**Kegunaan:** daftar bahan untuk Wire. Isinya hanya `wire.Build(...)` dengan semua provider. Perintah `wire ./internal/di` membaca file ini lalu menulis `wire_gen.go`.

- `//go:build wireinject`: file ini tidak ikut di-compile ke program. Yang dipakai program adalah `wire_gen.go`.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: setiap field `Config` yang disebut menjadi bahan sendiri, jadi `NewDB` cukup meminta `config.DatabaseConfig`. `NewRouter` meminta seluruh `*config.Config`, jadi `CORS` dan `Rate` tidak perlu disebut.
- Urutan provider di sini tidak penting. Wire mencari sendiri siapa butuh apa, lalu menyusun urutannya.
- `return nil, nil, nil` hanya supaya file ini tetap kode Go yang valid.
- Kalau ada bahan yang kurang, `wire` gagal dengan pesan yang menyebut tipe yang tidak ada.

Lihat [Apa itu Wire & Dependency Injection](#wire--pengantar) dan [Struct Provider, Value & FieldsOf](#wire--struct-value).

**Di slide:** dibuat di langkah 28, `NewHTTPServer` ditambah di langkah 29, `validation.Setup` di langkah 32 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
```
