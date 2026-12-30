package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"booking/internal/model"
)

// EventRepository: semua cara menyimpan dan membaca event.
// Service hanya kenal interface ini, tidak peduli datanya di memori atau di database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
	SetSold(ctx context.Context, id int64, sold int) error
}

// EventGorm menyimpan event di PostgreSQL lewat GORM
type EventGorm struct {
	db *gorm.DB
}

func NewEventGorm(db *gorm.DB) *EventGorm {
	return &EventGorm{db: db}
}

func (r *EventGorm) List(ctx context.Context) ([]model.Event, error) {
	var events []model.Event
	err := r.db.WithContext(ctx).Order("id").Find(&events).Error
	return events, err
}

func (r *EventGorm) Get(ctx context.Context, id int64) (model.Event, error) {
	var e model.Event
	err := r.db.WithContext(ctx).First(&e, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return e, model.ErrNotFound
	}
	return e, err
}

func (r *EventGorm) Create(ctx context.Context, e *model.Event) error {
	return r.db.WithContext(ctx).Create(e).Error
}

func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(&model.Event{ID: e.ID}).
		Select("name", "starts_at", "price", "quota").Updates(e)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}

// SetSold menulis jumlah tiket terjual yang baru
func (r *EventGorm) SetSold(ctx context.Context, id int64, sold int) error {
	return r.db.WithContext(ctx).Model(&model.Event{ID: id}).Update("sold", sold).Error
}
