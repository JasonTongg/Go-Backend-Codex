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

// NewLogger: key=value in debug, JSON in release. Also set as the default logger,
// so log.Printf is written through this logger too.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // easy for log collector programs to process
		gin.SetMode(gin.ReleaseMode)
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB opens PostgreSQL, sets up the pool, then runs the migrations.
// The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig, logger *slog.Logger) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
		// GORM logs go through slog too: only failed queries and queries slower than 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM: the connection pool, also used by goose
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

// NewRedis opens Redis with a short timeout, then makes sure Redis answers
func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Addr,
		// the cache only speeds things up: better to give up fast and go to the database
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

**What it is for:** opens everything that lives outside our code: the logger, PostgreSQL (running the migrations at the same time), Redis, and the rate limiter. Every function here is a **provider** for Wire.

| Function | Creates | Cleanup |
|---|---|---|
| `NewLogger` | `*slog.Logger`: `key=value` with `server.mode: debug`, JSON with `release` (Gin also switches to `ReleaseMode`) | - |
| `NewDB` | `*gorm.DB` with a pool of `database.max_open_conns`, then `migrations.Up` | closes the connection pool |
| `NewRedis` | `*redis.Client` with short time limits, checked right away with `Ping` | closes Redis |
| `NewLimiter` | `*redis_rate.Limiter` on top of the same Redis client | - |

- The shape `(value, func(), error)`: the second function is the **cleanup**. Wire calls it when the app stops, and also when a later provider fails (see [di/wire_gen.go](#booking-project--internal-di-wire-gen-go)).
- `NewDB` closes its own connection when the migration fails (`cleanup()` before `return`), because Wire only calls the cleanup of providers that **succeeded**.
- `slog.SetDefault`: `slog.Info` elsewhere (`App.Run`, the worker) and old `log.Printf` calls are written in the same shape. JSON in `release` is easy to process for log collectors.
- `TranslateError: true`: PostgreSQL errors become GORM errors you can check with `errors.Is`. Example: `gorm.ErrDuplicatedKey` when the same seat is booked twice (the `UNIQUE` from step 10).
- GORM logs through `slog` (`NewSlogLogger`): only queries that fail and queries slower than 200 ms. `IgnoreRecordNotFoundError`: "no such row" is not a problem, so it isn't logged.
- `SetMaxOpenConns`: at most 20 connections (from `config.yaml`). When 100 booking requests arrive at once, the rest wait their turn instead of opening 100 connections and using up PostgreSQL's slots.
- Redis with a 200 ms `ReadTimeout` and `WriteTimeout`: the cache only speeds things up. If Redis hangs, it is better to give up quickly and read the database (cache and rate limit were made fail-open in steps 29 and 30). At start, though, a failed `Ping` makes the server refuse to run.

Real result in the slides (step 34), the same log line in both modes. With `server.mode: debug`:

```text
time=2026-12-29T15:53:13.089+07:00 level=INFO msg=listening addr=:18080
```

With `APP_SERVER_MODE=release`:

```text
{"time":"2026-12-29T15:53:24.750679674+07:00","level":"INFO","msg":"listening","addr":":18080"}
```

See [Connecting](#gorm--koneksi) and [Errors, Cleanup & Injector Parameters](#wire--error-cleanup).

**In the slides:** created in step 33 from the earlier contents of `main.go`: the PostgreSQL connection and migrations (step 3), the pool from the config (step 4), Redis with time limits and `Ping` (step 28), the rate limiter (step 30), the `slog` logger and GORM logs (step 31); `release` mode with JSON logs was added in step 33 ([Ticket Booking API: From Zero](#booking--slides)).
