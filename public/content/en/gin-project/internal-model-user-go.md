**What it is for:** the shape of a user account and its role, and the bodies for register, login, refresh, and logout.

- `PasswordHash` holds the bcrypt hash, not the real password. The `json:"-"` tag means it is never sent to the client.
- `Role`: `RoleCustomer` for every new user. `RoleAdmin` is only given directly in the database (see migration `00004`).
- `AuthInput`: `email` must be a valid email address, `password` 8 to 72 characters. The limit is 72 because bcrypt only reads 72 bytes.
- `Tokens`: the answer to login and refresh. `access_token` (a JWT with a short life) is sent in the header of every request, `refresh_token` is only used for `POST /auth/refresh` and `/auth/logout`, and `expires_in` is the access token's lifetime in seconds.
- `RefreshInput`: the body `{"refresh_token": "..."}` for refresh and logout.
- `ErrEmailTaken` is returned by the repository when the email is already registered. `AuthService` turns it into a 409 `email_taken`.

**In the slides:** created in step 29, `Role` added in step 33, `Tokens` and `RefreshInput` in step 35 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package model

import "errors"

// User: an account that may change data. The password is never stored as is.
type User struct {
	ID           int64  `json:"id"`
	Email        string `json:"email"`
	PasswordHash string `json:"-"` // json:"-": never sent to the client
	Role         string `json:"role"`
}

// User roles. Only admins may change products.
const (
	RoleCustomer = "customer" // buyer: every new user
	RoleAdmin    = "admin"
)

// AuthInput: the body for register and login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt only reads 72 bytes
}

// Tokens: the answer to login and refresh
type Tokens struct {
	AccessToken  string `json:"access_token"`  // JWT, sent with every request
	RefreshToken string `json:"refresh_token"` // only for POST /auth/refresh and /auth/logout
	TokenType    string `json:"token_type"`    // always "Bearer"
	ExpiresIn    int    `json:"expires_in"`    // access token lifetime, in seconds
}

// RefreshInput: the body for refresh and logout
type RefreshInput struct {
	RefreshToken string `json:"refresh_token" binding:"required"`
}

// ErrEmailTaken: returned by the repository when the email is already registered
var ErrEmailTaken = errors.New("email already registered")
```
