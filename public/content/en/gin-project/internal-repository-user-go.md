**What it is for:** storing and finding users. It holds the `UserRepository` interface (`Create`, `ByEmail`) and its GORM implementation.

- `Create`: if the email already exists, PostgreSQL refuses it because of the `uniqueIndex`. With `TranslateError: true` (in `platform/platform.go`), GORM turns that into `gorm.ErrDuplicatedKey`, and here it becomes `model.ErrEmailTaken`.
- `ByEmail`: "not there" becomes `model.ErrNotFound`.

**In the slides:** created in step 19 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// UserRepository: how users are stored
type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	ByEmail(ctx context.Context, email string) (model.User, error)
}

type gormUserRepo struct {
	db *gorm.DB
}

func NewGormUser(db *gorm.DB) UserRepository {
	return &gormUserRepo{db: db}
}

func (r *gormUserRepo) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // the email already exists (uniqueIndex)
		return model.ErrEmailTaken
	}
	return err
}

func (r *gormUserRepo) ByEmail(ctx context.Context, email string) (model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.User{}, model.ErrNotFound
	}
	return u, err
}
```
