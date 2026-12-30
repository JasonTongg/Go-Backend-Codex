**What it is for:** the shape of a user account and its role, and the bodies for register and login.

- `PasswordHash` holds the bcrypt hash, not the real password. The tag `json:"-"` makes sure it is never sent to the client.
- `Role`: `RoleCustomer` for every new user; `RoleAdmin` is only given directly in the database. `middleware.RequireAdmin` compares the role in the token with `RoleAdmin`.
- `gorm:"default:customer"` on `Role`: without it, GORM sends an empty string on register, and the CHECK `users_role_check` from migration `00012` rejects it.
- `RegisterInput`: `email` must be a valid email address, `password` 8 to 72 characters. The limit is 72 because bcrypt only reads the first 72 bytes.
- `LoginInput` only requires both to be filled in. The password length rule is enough at register; at login, every mistake gets the same answer, `401 bad_login`.

| Error | HTTP answer | When |
|---|---|---|
| `ErrEmailTaken` | 409 `email_taken` | the email is already registered (UNIQUE in the `users` table) |
| `ErrBadLogin` | 401 `bad_login` | the email isn't registered, or the password is wrong; deliberately not told apart |

Real result in step 20: registering with the password `pendek` gets `400` with `"fields":{"password":"min=8"}`, and logging in with a wrong password gets `{"error":{"code":"bad_login","message":"wrong email or password"}}`.

See [What Is a JWT](#jwt--pengantar).

**In the slides:** created in step 20 (`User`, `RegisterInput`, `LoginInput`, and both errors), `Role`, `RoleCustomer`, and `RoleAdmin` in step 21 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package model

import (
	"errors"
	"time"
)

// User role
const (
	RoleCustomer = "customer" // buyer: only manages their own bookings
	RoleAdmin    = "admin"    // manager: may create and update events
)

// User: a buyer or admin account
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	Role         string    `json:"role" gorm:"default:customer"`
	PasswordHash string    `json:"-"` // bcrypt hash; never sent to the client
	CreatedAt    time.Time `json:"created_at"`
}

// RegisterInput: bcrypt only reads the first 72 bytes, so the password is limited to 72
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
