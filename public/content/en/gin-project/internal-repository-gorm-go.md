**What it is for:** a `ProductRepository` that stores products in PostgreSQL through GORM. This is the one the app uses.

| Method | GORM query | Note |
|---|---|---|
| `List` | `Where("name ILIKE ?", ...).Where("id > ?", afterID).Order("id").Limit(limit).Find` | `ILIKE`: match names regardless of case. `id > afterID`: the next page starts after the last id already seen |
| `Get` | `First(&p, id)` | `gorm.ErrRecordNotFound` is turned into `model.ErrNotFound` |
| `Create` | `Clauses(clause.Returning{}).Create(p)` | `RETURNING`: `id`, `created_at`, and `updated_at` from the database are filled straight into `p` |
| `Update` | `Model(p).Clauses(clause.Returning{}).Select("name", "price").Updates(p)` | `updated_at` changes too. `RowsAffected == 0` means that id doesn't exist |
| `Delete` | `Delete(&model.Product{}, id)` | the same: 0 rows means `ErrNotFound` |
| `UpdateImage` | `Model(&p).Clauses(clause.Returning{}).Update("image_url", url)` | only the image column, then `p` holds the latest row |

- Why `id > afterID` and not `OFFSET`: an offset counts row positions, so it shifts when a row is deleted. Real result with 3 products per page: after product 2 was deleted, `OFFSET 3` gave 5, 6, 7 (product 4 skipped), while `id > 3` gave 4, 5, 6.
- `WithContext(ctx)` on every query: the query is canceled too when the request is canceled or the `Timeout` limit runs out.
- GORM errors don't leave this file. Every "not there" becomes `model.ErrNotFound`, so the service doesn't need to know about GORM.
- GORM fills the `?` in `Where` as a parameter, so the `q` from the client can't become SQL injection.

See [Connecting](#gorm--koneksi), [Clause](#gorm--clause), and [Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks).

**In the slides:** created in step 9, `RETURNING` for `created_at` and `updated_at` in step 11, `afterID` in step 13, `UpdateImage` in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"toko/internal/model"
)

// gormRepo: a ProductRepository that stores in PostgreSQL through GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Where("id > ?", afterID). // keyset: continue after the last id already seen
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
	// RETURNING: p is filled again from the database (id, created_at, updated_at)
	return r.db.WithContext(ctx).Clauses(clause.Returning{}).Create(p).Error
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	// GORM also changes updated_at; RETURNING fills p with the latest row
	res := r.db.WithContext(ctx).Model(p).Clauses(clause.Returning{}).Select("name", "price").Updates(p)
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

func (r *gormRepo) UpdateImage(ctx context.Context, id int64, url string) (model.Product, error) {
	p := model.Product{ID: id}
	// only the image_url column (and updated_at); RETURNING fills p with the latest row
	res := r.db.WithContext(ctx).Model(&p).Clauses(clause.Returning{}).Update("image_url", url)
	if res.Error != nil {
		return model.Product{}, res.Error
	}
	if res.RowsAffected == 0 {
		return model.Product{}, model.ErrNotFound
	}
	return p, nil
}
```
