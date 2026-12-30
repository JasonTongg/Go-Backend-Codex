**What it is for:** the business rules for events: the event list, one event's details (through the Redis cache), creating an event, and editing an event. The service knows nothing about HTTP or Gin; it only calls `EventRepository` and `EventCache`.

| Method | Route | What it does |
|---|---|---|
| `List` | `GET /events` | straight to the repository, no cache |
| `Get` | `GET /events/:id` | cache-aside: Redis first, on a MISS read the database then save to Redis |
| `Create` | `POST /events` (admin) | tidy the name with `strings.TrimSpace`, then save |
| `Update` | `PUT /events/:id` (admin) | save with the `version` check, then drop the cache |

- `Get` returns a second value, `hit`: `true` if the data came from Redis. The handler uses it for the header `X-Cache: HIT` or `MISS`, so you can see from outside where the answer came from.
- An event that doesn't exist is not cached: its error (`model.ErrNotFound`) is returned right away. That is why `Create` doesn't need to delete anything.
- `Update` passes the client's `Version` to the repository. If another admin saved first, the repository answers `model.ErrConflict` (409 `version_conflict`), and the cache is **not** deleted because nothing changed.
- The cache is deleted **after** the database change succeeds. The other way round, another request could read the old data from the database and save it to Redis again before the change finished.
- Whether the user is an admin is checked by the `RequireAdmin` middleware attached to the admin routes, not in the service.

Real result from the slides, step 29 (`curl -s -D - localhost:8080/events/1`):

| Order | `X-Cache` | `sold` |
| --- | --- | --- |
| `GET /events/1` | MISS | 12 |
| `GET /events/1` | HIT | 12 |
| ani books seat 7 (201) | | |
| `GET /events/1` | MISS | 13 |
| `GET /events/1` | HIT | 13 |

After the booking, `BookingService` calls `cache.Forget`, so the next request is a MISS and reads the new `sold`. See also [service/cache.go](#booking-project--internal-service-cache-go) and [Cache-Aside in Go](#caching--cache-aside).

**In the slides:** created in step 2 (every method straight to the repository), `Update` with `EventUpdate` and `version` in step 8, then the Redis cache in `Get` in step 28, and `Forget` in `Update` in step 29 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package service

import (
	"context"
	"strings"

	"booking/internal/model"
	"booking/internal/repository"
)

// EventService: business rules for events. Knows nothing about HTTP.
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

// Get: check Redis first (hit = true); if it is not there, go to the database and then save to Redis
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
	s.cache.Forget(ctx, id) // event content changed: drop the old copy
	return e, nil
}
```
