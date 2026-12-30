package model

import (
	"errors"
	"time"
)

// Event: one event with a limited number of tickets (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"`                    // price of one ticket, in rupiah
	Quota    int       `json:"quota"`                    // number of tickets for sale
	Sold     int       `json:"sold"`                     // number of tickets already booked
	Version  int       `json:"version" gorm:"default:1"` // goes up by 1 every time the event changes; a new event starts at 1
}

// EventInput: the fields the client may send, with their rules
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

// EventUpdate: for PUT. Version = the event version the client last read.
type EventUpdate struct {
	EventInput
	Version int `json:"version" binding:"required,gt=0"`
}

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("changed by someone else")
	// ErrQuotaBelowSold: the new quota is less than the tickets already sold
	ErrQuotaBelowSold = errors.New("quota is below tickets sold")
)
