**What it is for:** stores and finds users. It holds the `UserRepository` interface (`Create`, `ByEmail`, `ByID`) and its GORM implementation.

- `Create`: if the email already exists, PostgreSQL refuses because of `UNIQUE` (migration `00003`). With `TranslateError: true` (in `platform/platform.go`), GORM turns this into `gorm.ErrDuplicatedKey`, and here it becomes `model.ErrEmailTaken`.
- `ByEmail`: used at login. "Not there" becomes `model.ErrNotFound`.
- `ByID`: used when refreshing a token. The user is read again from the database, so the latest role (for example one just made admin) goes into the new access token, and a deleted user can't refresh any more.

**In the slides:** created in step 29, `ByID` added in step 35 ([Online Shop API: From Zero](#dari-nol--slides)).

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
	ByID(ctx context.Context, id int64) (model.User, error)
}

type gormUserRepo struct {
	db *gorm.DB
}

func NewGormUser(db *gorm.DB) UserRepository {
	return &gormUserRepo{db: db}
}

func (r *gormUserRepo) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // the email already exists (UNIQUE in the migration)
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

func (r *gormUserRepo) ByID(ctx context.Context, id int64) (model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).First(&u, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.User{}, model.ErrNotFound
	}
	return u, err
}
```
