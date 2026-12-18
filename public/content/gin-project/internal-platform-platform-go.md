**Kegunaan:** membuka koneksi ke PostgreSQL dan Redis, dan mengembalikan **fungsi cleanup** yang menutupnya. Wire memanggil cleanup itu saat aplikasi berhenti, atau saat ada langkah perakitan yang gagal (lihat [Error & Cleanup](#wire--error-cleanup)). Beberapa keputusan kecil:

- `TranslateError: true` membuat GORM mengubah error unique PostgreSQL menjadi `gorm.ErrDuplicatedKey`. Tanpa ini, repository tidak bisa mengenali email kembar.
- `AutoMigrate` dipakai supaya contoh ini bisa langsung jalan. Project sungguhan memakai migration (lihat [PostgreSQL: Tabel](#postgresql--tabel)).
- `NewRedis` memanggil `Ping` saat start, jadi Redis yang mati ketahuan di awal.
- `NewLimiter` ditulis sendiri karena `redis_rate.NewLimiter` menerima interface yang tidak diekspor, jadi Wire tidak bisa memakainya langsung.

Lihat [Koneksi GORM](#gorm--koneksi).

```go
package platform

import (
	"context"
	"fmt"
	"time"

	"example.com/shop/internal/config"
	"example.com/shop/internal/model"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/logger"
)

// NewDB membuka PostgreSQL. Fungsi kedua dipanggil Wire saat aplikasi berhenti.
func NewDB(cfg config.Database) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // unique violation menjadi gorm.ErrDuplicatedKey
		// Error sudah dikembalikan ke atas dan dicatat sekali di ErrorHandler.
		// Tanpa ini, "record not found" (404 biasa) ikut tercetak sebagai error.
		Logger: logger.Default.LogMode(logger.Silent),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { _ = sqlDB.Close() }

	// Cukup untuk belajar. Project sungguhan memakai migration.
	if err := db.AutoMigrate(&model.User{}, &model.Product{}); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

func NewRedis(cfg config.Redis) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr, Password: cfg.Password, DB: cfg.DB})
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()
	if err := rdb.Ping(ctx).Err(); err != nil {
		_ = rdb.Close()
		return nil, nil, fmt.Errorf("ping redis: %w", err)
	}
	return rdb, func() { _ = rdb.Close() }, nil
}

// NewLimiter dibuat sendiri karena redis_rate.NewLimiter menerima interface
// yang tidak diekspor, sehingga Wire tidak bisa memakainya langsung.
func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}
```
