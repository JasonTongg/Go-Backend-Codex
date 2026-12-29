**What it is for:** opens every connection to the outside of the app. Each function here is a **provider** for Wire.

| Function | Creates | Cleanup |
|---|---|---|
| `NewDB` | a `*gorm.DB` to PostgreSQL, then runs `AutoMigrate` for the `products` and `users` tables | closes the database connection |
| `NewRedis` | a `*redis.Client`, checked right away with `Ping` | closes Redis |
| `NewLimiter` | a `*redis_rate.Limiter` from the Redis client | - |
| `NewLogger` | a `*slog.Logger` writing `key=value` to stdout | - |

- Functions that open a connection return `(value, cleanup, error)`. Wire uses this shape to close everything in reverse order (see `di/wire_gen.go`).
- `TranslateError: true`: PostgreSQL's "duplicate key" error becomes `gorm.ErrDuplicatedKey`, used by `repository/user.go`.
- `AutoMigrate` is enough for learning. Production usually uses migration files.

**In the slides:** created in step 27 (wiring by hand), its contents moved out of `main.go` ([Online Shop API: From Zero](#dari-nol--slides)).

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

// NewDB opens PostgreSQL. The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL "duplicate key" error -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	// create the products and users tables from their structs (enough for learning)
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
	return slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format
}
```
