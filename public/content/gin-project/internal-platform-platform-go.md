**Kegunaan:** membuka semua koneksi ke luar aplikasi. Setiap fungsi di sini adalah **provider** untuk Wire.

| Fungsi | Membuat | Cleanup |
|---|---|---|
| `NewDB` | `*gorm.DB` ke PostgreSQL, lalu `AutoMigrate` tabel `products` dan `users` | menutup koneksi database |
| `NewRedis` | `*redis.Client`, langsung dicek dengan `Ping` | menutup Redis |
| `NewLimiter` | `*redis_rate.Limiter` dari client Redis | - |
| `NewLogger` | `*slog.Logger` dengan format `key=value` ke stdout | - |

- Fungsi yang membuka koneksi mengembalikan `(nilai, cleanup, error)`. Wire memakai bentuk ini untuk menutup semuanya dengan urutan terbalik (lihat `di/wire_gen.go`).
- `TranslateError: true`: error "duplicate key" PostgreSQL menjadi `gorm.ErrDuplicatedKey`, dipakai `repository/user.go`.
- `AutoMigrate` cukup untuk belajar. Di production biasanya memakai file migration.

**Di slide:** dibuat di langkah 27 (merakit dengan tangan), isinya dipindah dari `main.go` ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
	"toko/internal/model"
)

// NewDB membuka PostgreSQL. Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // error "duplicate key" PostgreSQL -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	// buat tabel products dan users dari struct-nya (cukup untuk belajar)
	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}

func NewLogger() *slog.Logger {
	return slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
}
```
