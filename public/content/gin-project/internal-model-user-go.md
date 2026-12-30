**Kegunaan:** bentuk data akun user dan role-nya, serta body untuk register, login, refresh, dan logout.

- `PasswordHash` menyimpan hash bcrypt, bukan password asli. Tag `json:"-"` membuatnya tidak pernah ikut terkirim ke client.
- `Role`: `RoleCustomer` untuk semua user baru. `RoleAdmin` hanya diberikan langsung di database (lihat migration `00004`).
- `AuthInput`: `email` harus alamat email yang valid, `password` 8 sampai 72 karakter. Batas 72 karena bcrypt hanya membaca 72 byte.
- `Tokens`: jawaban login dan refresh. `access_token` (JWT, umurnya pendek) dikirim di header setiap request, `refresh_token` hanya dipakai untuk `POST /auth/refresh` dan `/auth/logout`, dan `expires_in` adalah umur access token dalam detik.
- `RefreshInput`: body `{"refresh_token": "..."}` untuk refresh dan logout.
- `ErrEmailTaken` dikembalikan repository kalau email sudah terdaftar. `AuthService` mengubahnya menjadi 409 `email_taken`.

**Di slide:** dibuat di langkah 29, `Role` ditambah di langkah 33, `Tokens` dan `RefreshInput` di langkah 35 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package model

import "errors"

// User: akun yang boleh mengubah data. Password tidak pernah disimpan apa adanya.
type User struct {
	ID           int64  `json:"id"`
	Email        string `json:"email"`
	PasswordHash string `json:"-"` // json:"-": tidak pernah dikirim ke client
	Role         string `json:"role"`
}

// Role user. Hanya admin yang boleh mengubah produk.
const (
	RoleCustomer = "customer" // pembeli: semua user baru
	RoleAdmin    = "admin"
)

// AuthInput: body untuk register dan login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt hanya membaca 72 byte
}

// Tokens: jawaban login dan refresh
type Tokens struct {
	AccessToken  string `json:"access_token"`  // JWT, dikirim di setiap request
	RefreshToken string `json:"refresh_token"` // hanya untuk POST /auth/refresh dan /auth/logout
	TokenType    string `json:"token_type"`    // selalu "Bearer"
	ExpiresIn    int    `json:"expires_in"`    // umur access token, dalam detik
}

// RefreshInput: body untuk refresh dan logout
type RefreshInput struct {
	RefreshToken string `json:"refresh_token" binding:"required"`
}

// ErrEmailTaken: dikembalikan repository kalau email sudah terdaftar
var ErrEmailTaken = errors.New("email already registered")
```
