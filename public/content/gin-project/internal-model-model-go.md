**Kegunaan:** bentuk data dan **error domain**. Tag `gorm` menentukan kolom dan index (`uniqueIndex` pada email), tag `json` menentukan apa yang dikirim ke client. `PasswordHash` memakai `json:"-"` supaya hash tidak pernah ikut terkirim. Error seperti `ErrNotFound` dikembalikan oleh repository dan service, lalu diubah menjadi status code di satu tempat saja (`ErrorHandler`). Lihat [Model & Tag](#gorm--model-tag).

```go
package model

import (
	"errors"
	"time"
)

// Error domain. Layer bawah mengembalikannya, middleware error
// memetakannya ke status code.
var (
	ErrNotFound           = errors.New("not found")
	ErrEmailTaken         = errors.New("email already registered")
	ErrInvalidCredentials = errors.New("invalid email or password")
	ErrUnauthorized       = errors.New("unauthorized")
	ErrTooManyRequests    = errors.New("too many requests")
)

type User struct {
	ID           uint      `gorm:"primaryKey" json:"id"`
	Email        string    `gorm:"size:254;uniqueIndex;not null" json:"email"`
	PasswordHash string    `gorm:"size:60;not null" json:"-"`
	CreatedAt    time.Time `json:"created_at"`
}

type Product struct {
	ID        uint      `gorm:"primaryKey" json:"id"`
	Name      string    `gorm:"size:100;not null" json:"name"`
	Price     int64     `gorm:"not null" json:"price"`
	Stock     int       `gorm:"not null;default:0" json:"stock"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}
```
