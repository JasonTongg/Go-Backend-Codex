package repository

import (
	"context"

	"booking/internal/model"
)

// EventRepository: semua cara menyimpan dan membaca event.
// Service hanya kenal interface ini, tidak peduli datanya di memori atau di database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}
