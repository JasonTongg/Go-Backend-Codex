package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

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

// Update hanya berhasil kalau versinya masih sama dengan yang dibaca client.
// UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *
func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(e).Clauses(clause.Returning{}).
		Where("version = ?", e.Version).
		Updates(map[string]any{
			"name": e.Name, "starts_at": e.StartsAt, "price": e.Price, "quota": e.Quota,
			"version": gorm.Expr("version + 1"),
		})
	if errors.Is(res.Error, gorm.ErrCheckConstraintViolated) { // PostgreSQL menolak: CHECK events_sold_check
		return model.ErrQuotaBelowSold
	}
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // id tidak ada, atau versinya sudah berubah
		if _, err := r.Get(ctx, e.ID); err != nil {
			return err // model.ErrNotFound
		}
		return model.ErrConflict
	}
	return nil
}
