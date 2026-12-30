**Kegunaan:** bentuk data akun user dan role-nya, serta body untuk register dan login.

- `PasswordHash` menyimpan hash bcrypt, bukan password asli. Tag `json:"-"` membuatnya tidak pernah ikut terkirim ke client.
- `Role`: `RoleCustomer` untuk semua user baru; `RoleAdmin` hanya diberikan langsung di database. `middleware.RequireAdmin` membandingkan role di token dengan `RoleAdmin`.
- `gorm:"default:customer"` di `Role`: tanpa ini, GORM mengirim teks kosong saat register, dan CHECK `users_role_check` di migration `00013` menolaknya.
- `RegisterInput`: `email` harus alamat email yang valid, `password` 8 sampai 72 karakter. Batas 72 karena bcrypt hanya membaca 72 byte pertama.
- `LoginInput` hanya mewajibkan keduanya diisi. Aturan panjang password cukup saat register; saat login, semua kesalahan dijawab sama, `401 bad_login`.

| Error | Jawaban HTTP | Kapan |
|---|---|---|
| `ErrEmailTaken` | 409 `email_taken` | email sudah terdaftar (UNIQUE di tabel `users`) |
| `ErrBadLogin` | 401 `bad_login` | email tidak terdaftar, atau password salah; sengaja tidak dibedakan |

Hasil asli di langkah 25: register dengan password `pendek` dijawab `400` dengan `"fields":{"password":"min=8"}`, dan login dengan password salah dijawab `{"error":{"code":"bad_login","message":"wrong email or password"}}`.

Lihat [Apa itu JWT](#jwt--pengantar).

**Di slide:** dibuat di langkah 24 (`User`, `RegisterInput`, `LoginInput`, dan kedua error), `Role`, `RoleCustomer`, dan `RoleAdmin` di langkah 27 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package model

import (
	"errors"
	"time"
)

// Role user
const (
	RoleCustomer = "customer" // pembeli: hanya mengurus booking miliknya sendiri
	RoleAdmin    = "admin"    // pengelola: boleh membuat dan mengubah event
)

// User: akun pembeli atau admin
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	Role         string    `json:"role" gorm:"default:customer"`
	PasswordHash string    `json:"-"` // hash bcrypt; tidak pernah dikirim ke client
	CreatedAt    time.Time `json:"created_at"`
}

// RegisterInput: bcrypt hanya membaca 72 byte pertama, jadi password dibatasi 72
type RegisterInput struct {
	Email    string `json:"email" binding:"required,email,max=254"`
	Password string `json:"password" binding:"required,min=8,max=72"`
}

type LoginInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required"`
}

var (
	ErrEmailTaken = errors.New("email already registered")
	ErrBadLogin   = errors.New("wrong email or password")
)
```
