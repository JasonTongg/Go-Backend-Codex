package service

import (
	"context"
	"strings"

	"booking/internal/model"
	"booking/internal/repository"
)

// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo  repository.EventRepository
	cache *EventCache
}

func NewEventService(repo repository.EventRepository, cache *EventCache) *EventService {
	return &EventService{repo: repo, cache: cache}
}

func (s *EventService) List(ctx context.Context) ([]model.Event, error) {
	return s.repo.List(ctx)
}

// Get: cek Redis dulu (hit = true), kalau tidak ada baru ke database lalu disimpan ke Redis
func (s *EventService) Get(ctx context.Context, id int64) (e model.Event, hit bool, err error) {
	if cached, ok := s.cache.Get(ctx, id); ok {
		return cached, true, nil
	}
	e, err = s.repo.Get(ctx, id)
	if err != nil {
		return e, false, err
	}
	s.cache.Set(ctx, e)
	return e, false, nil
}

func (s *EventService) Create(ctx context.Context, in model.EventInput) (model.Event, error) {
	e := model.Event{Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Create(ctx, &e)
	return e, err
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	if err := s.repo.Update(ctx, &e); err != nil {
		return e, err
	}
	s.cache.Forget(ctx, id) // isi event berubah: salinan lama dibuang
	return e, nil
}
