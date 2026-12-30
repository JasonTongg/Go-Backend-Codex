**What it is for:** saving a new user at register, and finding a user by email at login. It holds the `UserRepository` interface (`Create`, `ByEmail`) and its GORM implementation, `UserGorm`. Only `AuthService` uses it.

- `Create`: an email that is already registered is rejected by PostgreSQL because of the `UNIQUE` on the `email` column (migration `00011`). With `TranslateError: true` (in `platform/platform.go`), GORM turns that into `gorm.ErrDuplicatedKey`, which becomes `model.ErrEmailTaken` here (409 `email_taken`). No `SELECT` is needed first to check the email, which could also lose the race against another register in the same second.
- `ByEmail`: "not there" becomes `model.ErrNotFound`. `AuthService.Login` turns it into the same answer as a wrong password, so outsiders can't guess which emails are registered.
- Emails are stored and looked up in lower case. `AuthService` does the lowercasing, not the repository.

Real result from the slides, step 25: budi registers twice, and the second one gets 409 `{"error":{"code":"email_taken","message":"email is already registered"}}`. The next user (ani) gets id 3, not 2: the `INSERT` rejected by UNIQUE still used up one number from `BIGSERIAL`.

**In the slides:** created in step 24 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"booking/internal/model"
)

type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	ByEmail(ctx context.Context, email string) (model.User, error)
}

type UserGorm struct {
	db *gorm.DB
}

func NewUserGorm(db *gorm.DB) *UserGorm {
	return &UserGorm{db: db}
}

func (r *UserGorm) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // UNIQUE (email)
		return model.ErrEmailTaken
	}
	return err
}

func (r *UserGorm) ByEmail(ctx context.Context, email string) (model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return u, model.ErrNotFound
	}
	return u, err
}
```
