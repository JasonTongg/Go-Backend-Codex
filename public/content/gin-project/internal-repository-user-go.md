**Kegunaan:** menyimpan dan mencari user. Isinya interface `UserRepository` (`Create`, `ByEmail`, `ByID`) dan implementasinya dengan GORM.

- `Create`: kalau email sudah ada, PostgreSQL menolak karena `UNIQUE` (migration `00003`). Dengan `TranslateError: true` (di `platform/platform.go`), GORM mengubahnya menjadi `gorm.ErrDuplicatedKey`, lalu di sini menjadi `model.ErrEmailTaken`.
- `ByEmail`: dipakai saat login. "Tidak ada" menjadi `model.ErrNotFound`.
- `ByID`: dipakai saat refresh token. User dibaca ulang dari database, jadi role terbaru (misalnya baru dijadikan admin) ikut masuk ke access token baru, dan user yang sudah dihapus tidak bisa refresh lagi.

**Di slide:** dibuat di langkah 29, `ByID` ditambah di langkah 35 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// UserRepository: cara menyimpan user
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
	if errors.Is(err, gorm.ErrDuplicatedKey) { // email sudah ada (UNIQUE di migration)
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
