package repository

import (
	"context"
	"sync"

	"booking/internal/model"
)

// Memory menyimpan event di slice. Datanya hilang saat server mati.
type Memory struct {
	mu     sync.Mutex
	nextID int64
	events []model.Event
}

func NewMemory(seed []model.Event) *Memory {
	return &Memory{nextID: int64(len(seed)) + 1, events: seed}
}

func (m *Memory) List(ctx context.Context) ([]model.Event, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	return append([]model.Event(nil), m.events...), nil // salinan, supaya slice asli tidak diubah dari luar
}

func (m *Memory) Get(ctx context.Context, id int64) (model.Event, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, e := range m.events {
		if e.ID == id {
			return e, nil
		}
	}
	return model.Event{}, model.ErrNotFound
}

func (m *Memory) Create(ctx context.Context, e *model.Event) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	e.ID = m.nextID
	m.nextID++
	m.events = append(m.events, *e)
	return nil
}

func (m *Memory) Update(ctx context.Context, e *model.Event) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	for i := range m.events {
		if m.events[i].ID == e.ID {
			m.events[i] = *e
			return nil
		}
	}
	return model.ErrNotFound
}
