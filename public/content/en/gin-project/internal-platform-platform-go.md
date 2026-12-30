**What it is for:** opens every connection to the world outside the app. Each function here is a **provider** for Wire.

| Function | Makes | Cleanup |
|---|---|---|
| `NewLogger` | a `*slog.Logger`: `key=value` in `debug` mode, JSON in `release`. Also set as the default logger (`slog.SetDefault`) | - |
| `NewDB` | a `*gorm.DB` to PostgreSQL, the connection pool from config, then `migrations.Up` | closes the database connection |
| `NewRedis` | a `*redis.Client` with short time limits, checked right away with `Ping` | closes Redis |
| `NewLimiter` | a `*redis_rate.Limiter`, used by the general rate limit and the login limits | - |

- Functions that open a connection return `(value, cleanup, error)`. Wire uses this shape to close everything when the app stops (see `di/wire_gen.go`).
- Connection pool: real result without a limit, 150 simultaneous requests opened 96 connections and 54 requests failed with 500 because PostgreSQL ran out of slots. With `max_open_conns: 20`, the connections stayed at 20 and all 150 requests got 200.
- Redis time limits (`read_timeout: 200ms` and the others): a stuck Redis doesn't hold requests. The service gives up quickly, then reads from the database.
- `TranslateError: true`: PostgreSQL's "duplicate key" error becomes `gorm.ErrDuplicatedKey`, used by `repository/user.go`.
- If the database or Redis can't be opened at start, the error goes up to `main.go`, which logs it as `ERROR` and exits.

**In the slides:** created in step 43 (wiring by hand), from the `main.go` built up in steps 10 (migrations), 12 (connection pool), 17 (Redis time limits), and 23 (JSON logs in release) ([Online Shop API: From Zero](#dari-nol--slides)).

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

// NewLogger: key=value in development, JSON in release. It is also set
// as the default logger, so log.Printf goes through this logger too.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil) // key=value, easy for humans to read
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // JSON, easy for log collectors to process
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB opens PostgreSQL, sets the connection pool, then runs the migrations.
// The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL "duplicate key" error -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM, used by goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	sqlDB.SetMaxIdleConns(cfg.MaxIdleConns)
	sqlDB.SetConnMaxLifetime(cfg.ConnMaxLifetime)
	// run the migration files that have not run yet
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

// NewRedis opens Redis with short time limits, then makes sure Redis answers.
func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Addr,
		// the cache only speeds things up: better to give up fast and go to the database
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
	return redis_rate.NewLimiter(rdb) // one limiter, used by several limits
}
```
