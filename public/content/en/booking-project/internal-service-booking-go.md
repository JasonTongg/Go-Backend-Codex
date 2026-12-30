**What it is for:** the business rules for booking tickets: who owns a new booking and how long its seats are held, who may see and cancel it, and when the event cache must be dropped. The part that deals with race conditions (transactions, locks, UNIQUE) lives in [repository/booking.go](#booking-project--internal-repository-booking-go), not here.

| Method | Route | What it does |
|---|---|---|
| `Book` | `POST /events/:id/bookings` | make a `pending` booking owned by `userID`, seats held until `ExpiresAt`, then drop the event cache |
| `Get` | `GET /bookings/:id` | one booking, only for its owner |
| `ListMine` | `GET /bookings` | all bookings owned by the logged-in user |
| `Cancel` | `POST /bookings/:id/cancel` | check the owner through `Get`, cancel, then drop the event cache |
| `TakenSeats` | `GET /events/:id/seats` | the seat numbers already taken (open, no login) |

- The service decides the rule "seats are held for `holdTTL`" (`booking.hold_ttl`, 10 minutes in `config.yaml`): it fills in `Status`, `UserID`, and `ExpiresAt`. The repository only saves, then fills in `ID` and `Quantity`.
- The service does not read the event and check the remaining tickets itself. In step 5 that way made 100 bookings for 10 seats. The check and the save must happen in the same transaction, and the transaction lives in the repository.
- Someone else's booking gets `model.ErrNotFound` (**404**), not 403. With 403, an attacker learns that a booking with that number exists. Old bookings without an owner (`UserID == nil`, made before there was a login) also get 404.
- `Cancel` calls `Get` first, so the ownership rule is written only once. The status rule (only `pending` may be cancelled) is checked by the repository inside the transaction, with `model.CanMove`.
- `cache.Forget` is called after `Book` and `Cancel` **succeed**, because the event's `sold` changed. The next `GET /events/:id` reads the new number from the database, not an old copy in Redis.

Real result from the slides, step 21: ani books seats 5 and 6 (booking 17), then budi tries to open it.

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings` ani's token | 200 | `[{"id":17,"event_id":1,"user_id":3,"quantity":2,"seats":[5,6],...}]` |
| `GET /bookings/17` budi's token | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/17/cancel` budi's token | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/17` ani's token | 200 | `{"id":17,...,"seats":[5,6],"status":"pending",...}` |

**In the slides:** created in step 5 (read the event, check the remaining tickets, save: the version hit by the race condition), made short in step 6 because `Book` moved into a transaction in the repository, seat numbers and `TakenSeats` in step 10, many seats in step 11, the `pending` status and `ExpiresAt` from `holdTTL` plus `Get` in step 12, `Cancel` in step 18, `userID` in step 20, the owner rule in `Get` and `Cancel` plus `ListMine` in step 21, then `cache.Forget` in step 22 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package service

import (
	"context"
	"time"

	"booking/internal/config"
	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: rules for booking tickets
type BookingService struct {
	bookings repository.BookingRepository
	cache    *EventCache
	holdTTL  time.Duration // how long seats are held before payment
}

func NewBookingService(bookings repository.BookingRepository, cache *EventCache, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, cache: cache, holdTTL: cfg.HoldTTL}
}

// Book: a new booking owned by userID, with status pending, and its seats held until ExpiresAt
func (s *BookingService) Book(ctx context.Context, userID, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
		return model.Booking{}, err
	}
	s.cache.Forget(ctx, eventID) // sold changed
	return b, nil
}

// Get: someone else's booking gets "not found" (404), so we do not leak whether that id is in use
func (s *BookingService) Get(ctx context.Context, userID, id int64) (model.Booking, error) {
	b, err := s.bookings.Get(ctx, id)
	if err != nil {
		return model.Booking{}, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

func (s *BookingService) ListMine(ctx context.Context, userID int64) ([]model.Booking, error) {
	return s.bookings.ListByUser(ctx, userID)
}

// Cancel: only pending bookings may be canceled (see model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
	if _, err := s.Get(ctx, userID, id); err != nil { // owner only
		return model.Booking{}, err
	}
	b, err := s.bookings.Cancel(ctx, id)
	if err == nil {
		s.cache.Forget(ctx, b.EventID) // sold changed
	}
	return b, err
}

func (s *BookingService) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	return s.bookings.TakenSeats(ctx, eventID)
}
```
