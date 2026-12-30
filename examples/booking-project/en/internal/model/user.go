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
