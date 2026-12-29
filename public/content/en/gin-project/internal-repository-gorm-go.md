**What it is for:** a `ProductRepository` that stores products in PostgreSQL through GORM. This is the one the app uses.

| Method | GORM query | Notes |
|---|---|---|
| `List` | `Where("name ILIKE ?", ...).Order("id").Limit(limit).Find` | `ILIKE`: search names ignoring upper/lower case |
| `Get` | `First(&p, id)` | `gorm.ErrRecordNotFound` becomes `model.ErrNotFound` |
| `Create` | `Create(p)` | GORM fills `p.ID` from the database |
| `Update` | `Model(p).Select("name", "price").Updates(p)` | `RowsAffected == 0` means that id does not exist |
| `Delete` | `Delete(&model.Product{}, id)` | the same: 0 rows means `ErrNotFound` |

- `WithContext(ctx)` on every query: the query is cancelled when the request is cancelled or the `Timeout` limit runs out.
- GORM errors never leave this file. Every "not there" becomes `model.ErrNotFound`, so the service doesn't need to know about GORM.
- GORM fills the `?` in `Where` as a parameter, so the client's `q` can't become an SQL injection.

See [Connection](#gorm--koneksi) and [Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks).

**In the slides:** created in step 9 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: a ProductRepository that stores in PostgreSQL through GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}

func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // translate GORM's error into ours
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM fills p.ID from the database
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // no row with that id
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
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
