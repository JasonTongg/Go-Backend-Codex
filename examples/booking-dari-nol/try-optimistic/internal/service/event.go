package service

import (
	"context"
	"strings"

	"booking/internal/model"
	"booking/internal/repository"
)

// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo repository.EventRepository
}

func NewEventService(repo repository.EventRepository) *EventService {
	return &EventService{repo: repo}
}

func (s *EventService) List(ctx context.Context) ([]model.Event, error) {
	return s.repo.List(ctx)
}

func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
	return s.repo.Get(ctx, id)
}

func (s *EventService) Create(ctx context.Context, in model.EventInput) (model.Event, error) {
	e := model.Event{Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Create(ctx, &e)
	return e, err
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	err := s.repo.Update(ctx, &e)
	return e, err
}
