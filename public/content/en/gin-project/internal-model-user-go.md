**What it is for:** the shape of a user account, and the body for register and login.

- `PasswordHash` holds a bcrypt hash, not the real password. The `json:"-"` tag keeps it from ever being sent to a client.
- `Email` has a `uniqueIndex`: the database refuses two accounts with the same email.
- `AuthInput`: `email` must be a valid email address, `password` 8 to 72 characters. The limit is 72 because bcrypt only reads 72 bytes.
- `ErrEmailTaken` is returned by the repository when the email is already registered. `AuthService` turns it into a 409.

**In the slides:** created in step 19 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package model

import "errors"

// User: an account that may change data. The password is never stored as is.
type User struct {
	ID           int64  `json:"id" gorm:"primaryKey"`
	Email        string `json:"email" gorm:"size:255;uniqueIndex;not null"`
	PasswordHash string `json:"-" gorm:"not null"` // json:"-": never sent to the client
}

// AuthInput: the body for register and login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt only reads 72 bytes
}

// ErrEmailTaken: returned by the repository when the email is already registered
var ErrEmailTaken = errors.New("email already registered")
```
