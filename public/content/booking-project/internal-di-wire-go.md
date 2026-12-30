**Kegunaan:** daftar bahan untuk Wire. Isinya hanya `wire.Build(...)` dengan semua provider aplikasi. Perintah `go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di` membaca file ini lalu menulis [wire_gen.go](#booking-project--internal-di-wire-gen-go), yang berisi pemanggilan semuanya dengan urutan yang benar.

- `//go:build wireinject`: file ini tidak ikut di-compile ke program. Yang dipakai program adalah `wire_gen.go`, yang punya tanda kebalikannya (`!wireinject`).
- `InitializeApp(cfg)` mengembalikan `*server.App`, fungsi cleanup, dan error. `return nil, nil, nil` hanya supaya file ini tetap kode Go yang valid.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: delapan bagian `Config` menjadi bahan sendiri, jadi setiap provider cukup meminta bagian yang ia perlukan. Contoh: `worker.NewExpirer` meminta `config.BookingConfig`, bukan seluruh `Config`.
- `wire.Bind(new(repository.BookingRepository), new(*repository.BookingGorm))`: service meminta **interface**, Wire memberinya struct GORM. Karena service bergantung pada interface, test di langkah 37 bisa memberinya repository palsu (lihat [service/payment_test.go](#booking-project--internal-service-payment-test-go)).
- Urutan provider di daftar ini tidak penting. Wire melihat parameter setiap fungsi, lalu menyusun sendiri siapa dibuat lebih dulu.
- Kalau ada bahan yang kurang atau tipe yang tidak cocok, perintah `wire` gagal sebelum program dijalankan, bukan saat server sudah melayani pembeli. Di `main.go` lama (120 baris), salah urutan baru ketahuan saat program jalan.

Lihat [Apa itu Wire & Dependency Injection](#wire--pengantar), [Binding Interface](#wire--binding-interface), dan [Struct Provider, Value & FieldsOf](#wire--struct-value).

**Di slide:** dibuat di langkah 34, lalu `handler.NewHealthHandler` ditambah di langkah 35 untuk `/healthz` dan `/readyz` ([API Booking Tiket: Dari Nol](#booking--slides)).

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

// InitializeApp hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Booking", "Payment", "Auth", "Redis", "Cache", "Rate"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		// repository: struct GORM dipakai sebagai interface-nya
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
