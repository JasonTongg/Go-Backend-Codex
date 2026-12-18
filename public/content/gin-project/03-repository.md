Bab ini berisi akses data: repository dengan GORM, serta koneksi ke PostgreSQL dan Redis beserta cleanup-nya.

## `internal/repository/repository.go`

**Kegunaan:** semua query ada di sini, dan service hanya tahu **interface**-nya. Ini yang membuat `wire.Bind` dan tes dengan repository palsu mungkin. Repository juga menerjemahkan error GORM menjadi error domain: `gorm.ErrRecordNotFound` menjadi `model.ErrNotFound`, dan `gorm.ErrDuplicatedKey` (email kembar) menjadi `model.ErrEmailTaken`. Setiap query memakai `WithContext(ctx)` supaya ikut dibatalkan bersama request.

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
