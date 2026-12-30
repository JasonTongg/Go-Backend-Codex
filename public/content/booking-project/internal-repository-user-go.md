**Kegunaan:** menyimpan user baru saat register, dan mencari user berdasarkan email saat login. Isinya interface `UserRepository` (`Create`, `ByEmail`) dan implementasinya dengan GORM, `UserGorm`. Yang memakainya hanya `AuthService`.

- `Create`: email yang sudah terdaftar ditolak PostgreSQL karena `UNIQUE` di kolom `email` (migration `00011`). Dengan `TranslateError: true` (di `platform/platform.go`), GORM mengubahnya menjadi `gorm.ErrDuplicatedKey`, lalu di sini menjadi `model.ErrEmailTaken` (409 `email_taken`). Tidak perlu `SELECT` dulu untuk mengecek email, yang juga bisa kalah cepat dari register lain di detik yang sama.
- `ByEmail`: "tidak ada" menjadi `model.ErrNotFound`. `AuthService.Login` mengubahnya menjadi jawaban yang sama dengan password salah, supaya orang luar tidak bisa menebak email mana yang terdaftar.
- Email disimpan dan dicari dalam huruf kecil. Yang mengecilkannya `AuthService`, bukan repository.

Hasil asli di slide langkah 20: budi mendaftar dua kali, dan yang kedua dijawab 409 `{"error":{"code":"email_taken","message":"email is already registered"}}`. User berikutnya (ani) mendapat id 3, bukan 2: `INSERT` yang ditolak UNIQUE tetap memakai satu nomor dari `BIGSERIAL`.

**Di slide:** dibuat di langkah 20 ([API Booking Tiket: Dari Nol](#booking--slides)).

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
