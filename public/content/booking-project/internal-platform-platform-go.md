```go
package platform

import (
	"context"
	"fmt"
	"log/slog"
	"os"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	gormlogger "gorm.io/gorm/logger"

	"booking/internal/config"
	"booking/internal/migrations"
)

// NewLogger: key=value saat debug, JSON saat release. Juga dipasang sebagai logger bawaan,
// jadi log.Printf ikut ditulis lewat logger ini.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // mudah diolah program pengumpul log
		gin.SetMode(gin.ReleaseMode)
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB membuka PostgreSQL, mengatur pool, lalu menjalankan migration.
// Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig, logger *slog.Logger) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
		// log GORM lewat slog juga: hanya query error dan query yang lebih lambat dari 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

// NewRedis membuka Redis dengan batas waktu pendek, lalu memastikan Redis menjawab
func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Addr,
		// cache hanya mempercepat: lebih baik cepat menyerah lalu ke database
		DialTimeout: time.Second, ReadTimeout: 200 * time.Millisecond, WriteTimeout: 200 * time.Millisecond,
	})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}
```

**Kegunaan:** membuka semua yang ada di luar kode kita: logger, PostgreSQL (sekaligus menjalankan migration), Redis, dan rate limiter. Setiap fungsi di sini adalah **provider** untuk Wire.

| Fungsi | Membuat | Cleanup |
|---|---|---|
| `NewLogger` | `*slog.Logger`: `key=value` saat `server.mode: debug`, JSON saat `release` (Gin juga masuk `ReleaseMode`) | - |
| `NewDB` | `*gorm.DB` dengan pool `database.max_open_conns`, lalu `migrations.Up` | menutup pool koneksi |
| `NewRedis` | `*redis.Client` dengan batas waktu pendek, langsung dicek dengan `Ping` | menutup Redis |
| `NewLimiter` | `*redis_rate.Limiter` di atas client Redis yang sama | - |

- Bentuk `(nilai, func(), error)`: fungsi kedua adalah **cleanup**. Wire memanggilnya saat aplikasi berhenti, dan juga saat provider berikutnya gagal (lihat [di/wire_gen.go](#booking-project--internal-di-wire-gen-go)).
- `NewDB` menutup koneksinya sendiri kalau migration gagal (`cleanup()` sebelum `return`), karena Wire hanya memanggil cleanup dari provider yang **berhasil**.
- `slog.SetDefault`: `slog.Info` di tempat lain (`App.Run`, worker) dan `log.Printf` lama ikut ditulis dalam bentuk yang sama. JSON di `release` mudah diolah program pengumpul log.
- `TranslateError: true`: error PostgreSQL menjadi error GORM yang bisa dicek dengan `errors.Is`. Contoh: `gorm.ErrDuplicatedKey` saat kursi yang sama dipesan dua kali (`UNIQUE` di langkah 10).
- Log GORM lewat `slog` (`NewSlogLogger`): hanya query yang error dan query yang lebih lambat dari 200 ms. `IgnoreRecordNotFoundError`: "data tidak ada" bukan masalah, jadi tidak dicatat.
- `SetMaxOpenConns`: paling banyak 20 koneksi (dari `config.yaml`). Saat 100 request booking datang bersamaan, sisanya menunggu giliran, bukan membuka 100 koneksi dan menghabiskan slot PostgreSQL.
- Redis dengan `ReadTimeout` dan `WriteTimeout` 200 ms: cache hanya mempercepat. Kalau Redis macet, lebih baik cepat menyerah lalu membaca database (cache dan rate limit dibuat fail-open di langkah 22 dan 23). Tapi saat start, `Ping` yang gagal membuat server menolak jalan.

Hasil asli di slide (langkah 25), baris log yang sama dalam dua mode. Dengan `server.mode: debug`:

```text
time=2026-12-29T15:53:13.089+07:00 level=INFO msg=listening addr=:18080
```

Dengan `APP_SERVER_MODE=release`:

```text
{"time":"2026-12-29T15:53:24.750679674+07:00","level":"INFO","msg":"listening","addr":":18080"}
```

Lihat [Koneksi](#gorm--koneksi) dan [Error, Cleanup & Parameter Injector](#wire--error-cleanup).

**Di slide:** dibuat di langkah 25 dari isi `main.go` sebelumnya: koneksi PostgreSQL dan migration (langkah 3), pool dari config (langkah 4), Redis dengan batas waktu dan `Ping` (langkah 22), rate limiter (langkah 23), logger `slog` dan log GORM (langkah 24); mode `release` dengan log JSON baru ditambah di langkah 25 ([API Booking Tiket: Dari Nol](#booking--slides)).
