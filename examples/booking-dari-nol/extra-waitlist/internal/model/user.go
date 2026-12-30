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
