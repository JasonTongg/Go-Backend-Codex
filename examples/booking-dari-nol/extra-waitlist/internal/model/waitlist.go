package model

import (
	"errors"
	"time"
)

// WaitlistEntry: satu user di daftar tunggu satu event
type WaitlistEntry struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	UserID    int64     `json:"user_id"`
	Position  int64     `json:"position" gorm:"-"` // urutan di daftar tunggu, dihitung saat dibaca
	CreatedAt time.Time `json:"created_at"`
}

// TableName: nama tabel dari migration 00014 (GORM menebak "waitlist_entries")
func (WaitlistEntry) TableName() string { return "waitlist" }

var (
	ErrAlreadyWaiting = errors.New("already on the waiting list")
	ErrTicketsLeft    = errors.New("event still has tickets left")
)
