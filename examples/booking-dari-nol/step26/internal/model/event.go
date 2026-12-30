package model

import (
	"errors"
	"time"
)

// Event: satu acara dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"`                    // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"`                    // jumlah tiket yang dijual
	Sold     int       `json:"sold"`                     // jumlah tiket yang sudah dipesan
	Version  int       `json:"version" gorm:"default:1"` // naik 1 setiap kali event diubah; event baru mulai dari 1
}

// EventInput: field yang boleh dikirim client, lengkap dengan aturannya
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

// EventUpdate: untuk PUT. Version = versi event yang terakhir dibaca client.
type EventUpdate struct {
	EventInput
	Version int `json:"version" binding:"required,gt=0"`
}

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("changed by someone else")
	// ErrQuotaBelowSold: quota baru lebih kecil dari tiket yang sudah terjual
	ErrQuotaBelowSold = errors.New("quota is below tickets sold")
)
