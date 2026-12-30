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
