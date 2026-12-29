**Kegunaan:** bentuk data akun user, dan body untuk register dan login.

- `PasswordHash` menyimpan hash bcrypt, bukan password asli. Tag `json:"-"` membuatnya tidak pernah ikut terkirim ke client.
- `Email` punya `uniqueIndex`: database menolak dua akun dengan email yang sama.
- `AuthInput`: `email` harus alamat email yang valid, `password` 8 sampai 72 karakter. Batas 72 karena bcrypt hanya membaca 72 byte.
- `ErrEmailTaken` dikembalikan repository kalau email sudah terdaftar. `AuthService` mengubahnya menjadi 409.

**Di slide:** dibuat di langkah 19 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package model

import "errors"

// User: akun yang boleh mengubah data. Password tidak pernah disimpan apa adanya.
type User struct {
	ID           int64  `json:"id" gorm:"primaryKey"`
	Email        string `json:"email" gorm:"size:255;uniqueIndex;not null"`
	PasswordHash string `json:"-" gorm:"not null"` // json:"-": tidak pernah dikirim ke client
}

// AuthInput: body untuk register dan login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt hanya membaca 72 byte
}

// ErrEmailTaken: dikembalikan repository kalau email sudah terdaftar
var ErrEmailTaken = errors.New("email already registered")
```
