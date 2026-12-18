**What it is for:** the shape of the data and the **domain errors**. `gorm` tags define columns and indexes (`uniqueIndex` on email), `json` tags define what is sent to the client. `PasswordHash` uses `json:"-"` so the hash is never sent. Errors such as `ErrNotFound` are returned by the repository and the service, and turned into status codes in one place only (`ErrorHandler`). See [Model & Tags](#gorm--model-tag).

```go
package model

import (
	"errors"
	"time"
)

// Domain errors. Lower layers return them, the error middleware
// maps them to status codes.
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
