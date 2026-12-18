This chapter holds data access: the GORM repository, plus the PostgreSQL and Redis connections and their cleanup.

## `internal/repository/repository.go`

**What it is for:** all queries live here, and the service only knows the **interfaces**. That is what makes `wire.Bind` and tests with a fake repository possible. The repository also translates GORM errors into domain errors: `gorm.ErrRecordNotFound` becomes `model.ErrNotFound`, and `gorm.ErrDuplicatedKey` (duplicate email) becomes `model.ErrEmailTaken`. Every query uses `WithContext(ctx)` so it is cancelled together with the request.

```go
package repository

import (
	"context"
	"errors"

	"example.com/shop/internal/model"
	"gorm.io/gorm"
)

type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	FindByEmail(ctx context.Context, email string) (*model.User, error)
}

type ProductRepository interface {
	List(ctx context.Context, offset, limit int) ([]model.Product, int64, error)
	Get(ctx context.Context, id uint) (*model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id uint) error
}

type userRepository struct{ db *gorm.DB }

func NewUserRepository(db *gorm.DB) UserRepository {
	return &userRepository{db: db}
}

func (r *userRepository) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) {
		return model.ErrEmailTaken
	}
	return err
}

func (r *userRepository) FindByEmail(ctx context.Context, email string) (*model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return nil, model.ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	return &u, nil
}

type productRepository struct{ db *gorm.DB }

func NewProductRepository(db *gorm.DB) ProductRepository {
	return &productRepository{db: db}
}

func (r *productRepository) List(ctx context.Context, offset, limit int) ([]model.Product, int64, error) {
	var (
		items []model.Product
		total int64
	)
	db := r.db.WithContext(ctx)
	if err := db.Model(&model.Product{}).Count(&total).Error; err != nil {
		return nil, 0, err
	}
	err := db.Order("id").Offset(offset).Limit(limit).Find(&items).Error
	return items, total, err
}

func (r *productRepository) Get(ctx context.Context, id uint) (*model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return nil, model.ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	return &p, nil
}

func (r *productRepository) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error
}

func (r *productRepository) Update(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Save(p).Error
}

func (r *productRepository) Delete(ctx context.Context, id uint) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

## `internal/platform/platform.go`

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
