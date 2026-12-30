**Kegunaan:** membuka semua koneksi ke luar aplikasi. Setiap fungsi di sini adalah **provider** untuk Wire.

| Fungsi | Membuat | Cleanup |
|---|---|---|
| `NewLogger` | `*slog.Logger`: `key=value` saat mode `debug`, JSON saat `release`. Juga dipasang sebagai logger bawaan (`slog.SetDefault`) | - |
| `NewDB` | `*gorm.DB` ke PostgreSQL, connection pool dari config, lalu `migrations.Up` | menutup koneksi database |
| `NewRedis` | `*redis.Client` dengan batas waktu pendek, langsung dicek dengan `Ping` | menutup Redis |
| `NewLimiter` | `*redis_rate.Limiter`, dipakai rate limit umum dan batas login | - |

- Fungsi yang membuka koneksi mengembalikan `(nilai, cleanup, error)`. Wire memakai bentuk ini untuk menutup semuanya saat aplikasi berhenti (lihat `di/wire_gen.go`).
- Connection pool: hasil asli tanpa batas, 150 request bersamaan membuka 96 koneksi dan 54 request gagal 500 karena PostgreSQL kehabisan slot. Dengan `max_open_conns: 20`, koneksi tetap 20 dan semua 150 request dijawab 200.
- Batas waktu Redis (`read_timeout: 200ms` dan lainnya): Redis yang macet tidak menahan request. Service cepat menyerah, lalu mengambil dari database.
- `TranslateError: true`: error "duplicate key" PostgreSQL menjadi `gorm.ErrDuplicatedKey`, dipakai `repository/user.go`.
- Kalau database atau Redis tidak bisa dibuka saat start, error-nya naik ke `main.go`, yang mencatatnya sebagai `ERROR` lalu keluar.

**Di slide:** dibuat di langkah 43 (merakit dengan tangan), dari isi `main.go` yang dibangun di langkah 10 (migration), 12 (connection pool), 17 (batas waktu Redis), dan 23 (logger JSON di release) ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package platform

import (
	"context"
	"fmt"
	"log/slog"
	"os"

	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/config"
	"toko/internal/migrations"
)

// NewLogger: key=value saat development, JSON di release. Juga dipasang
// sebagai logger bawaan, jadi log.Printf ikut ditulis lewat logger ini.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil) // key=value, enak dibaca manusia
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // JSON, mudah diolah program pengumpul log
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB membuka PostgreSQL, mengatur connection pool, lalu menjalankan migration.
// Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // error "duplicate key" PostgreSQL -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM, dipakai goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	sqlDB.SetMaxIdleConns(cfg.MaxIdleConns)
	sqlDB.SetConnMaxLifetime(cfg.ConnMaxLifetime)
	// jalankan file migration yang belum pernah dijalankan
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

// NewRedis membuka Redis dengan batas waktu pendek, lalu memastikan Redis menjawab.
func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Addr,
		// cache hanya mempercepat: lebih baik cepat menyerah lalu ke database
		DialTimeout:  cfg.DialTimeout,
		ReadTimeout:  cfg.ReadTimeout,
		WriteTimeout: cfg.WriteTimeout,
	})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb) // satu limiter, dipakai beberapa batas
}
```
