**What it is for:** opens the PostgreSQL and Redis connections and returns a **cleanup function** that closes them. Wire calls that cleanup when the app stops, or when a later assembly step fails (see [Error & Cleanup](#wire--error-cleanup)). A few small decisions:

- `TranslateError: true` makes GORM turn the PostgreSQL unique error into `gorm.ErrDuplicatedKey`. Without it, the repository cannot recognise a duplicate email.
- `AutoMigrate` is used so this example runs right away. A real project uses migrations (see [PostgreSQL: Tables](#postgresql--tabel)).
- `NewRedis` calls `Ping` at startup, so a dead Redis is noticed immediately.
- `NewLimiter` is written by hand because `redis_rate.NewLimiter` takes an unexported interface, so Wire cannot use it directly.

See [GORM Connection](#gorm--koneksi).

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

// NewDB opens PostgreSQL. Wire calls the second function when the app stops.
func NewDB(cfg config.Database) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // a unique violation becomes gorm.ErrDuplicatedKey
		// Errors are already returned upward and logged once in ErrorHandler.
		// Without this, "record not found" (a normal 404) is also printed as an error.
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

	// Fine for learning. A real project uses migrations.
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

// NewLimiter is written by hand because redis_rate.NewLimiter takes an
// unexported interface, so Wire cannot use it directly.
func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}
```
