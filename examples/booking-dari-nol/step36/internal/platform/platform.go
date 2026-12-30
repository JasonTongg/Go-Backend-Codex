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
