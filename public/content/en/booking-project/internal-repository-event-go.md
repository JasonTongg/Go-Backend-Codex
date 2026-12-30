**What it is for:** storing and reading events in PostgreSQL: the event list, one event, creating a new event, and an admin editing an event. The `EventRepository` interface is used by `EventService` (and by `PaymentService` to read the price); `EventGorm` is its GORM implementation.

- The service only knows the `EventRepository` interface and does not care whether the data is in memory or in a database. That is why step 3 could swap in-memory storage for PostgreSQL without changing the service, and why the service test in step 37 can use a fake repository.
- `Get`: `gorm.ErrRecordNotFound` becomes `model.ErrNotFound`, so the layers above don't need to know GORM. The error middleware answers it with `404 not_found`.
- `Update` uses **optimistic locking**: `WHERE version = ?` with the version the client read, and `version = version + 1` on every change. If two admins edit from the same data, the second one no longer silently overwrites the first one's change (a **lost update**); it is rejected.
- `clause.Returning{}` adds `RETURNING *`, so `e` immediately holds the latest row from the database, including the new `sold` and `version`.
- `RowsAffected == 0` has two possible causes. `Get` is called to tell them apart:

| Situation | Error | Response |
|---|---|---|
| the id does not exist | `model.ErrNotFound` | 404 `not_found` |
| the version has changed | `model.ErrConflict` | 409 `version_conflict` |
| `quota` below `sold` | `model.ErrQuotaBelowSold` | 409 `quota_below_sold` |

- The last row comes from the database, not from Go code: the CHECK `events_sold_check` (migration `00004`) rejects a row with `sold > quota`. Because of `TranslateError: true` in `platform/platform.go`, GORM turns that PostgreSQL error into `gorm.ErrCheckConstraintViolated`, which becomes `ErrQuotaBelowSold` here.
- Why don't bookings use `version` too? Step 8 of the slides tried it: 100 requests for 50 seats, and only 10 succeeded, because every successful booking changed the version and got the others rejected. Optimistic locking suits data that is rarely changed at the same time, like editing an event. Bookings use the conditional `UPDATE` in [repository/booking.go](#booking-project--internal-repository-booking-go).

Real result from the slides:

| Step | Request | Response |
|---|---|---|
| 8 | admin B saves with `"version":1`, after admin A raised it to 2 | 409 `{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}` |
| 9 | an admin lowers the quota of an event that already sold 10 to 5 | `{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}` |

See also [Transactions, MVCC & Locking](#postgresql--transaction-lock) and [GORM: Clause](#gorm--clause).

**In the slides:** created in step 2 as an interface (the data was still in memory), the GORM implementation in step 3, `SetSold` added in step 5 and removed in step 6 (`sold` is written inside the booking transaction), `Update` with `version` in step 8, and `ErrQuotaBelowSold` from the CHECK in step 9 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// EventRepository: every way to save and read events.
// The service only knows this interface; it does not care if the data is in memory or in a database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}

// EventGorm stores events in PostgreSQL through GORM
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

// Update only succeeds if the version is still the same as the one the client read.
// UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *
func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(e).Clauses(clause.Returning{}).
		Where("version = ?", e.Version).
		Updates(map[string]any{
			"name": e.Name, "starts_at": e.StartsAt, "price": e.Price, "quota": e.Quota,
			"version": gorm.Expr("version + 1"),
		})
	if errors.Is(res.Error, gorm.ErrCheckConstraintViolated) { // PostgreSQL rejects it: CHECK events_sold_check
		return model.ErrQuotaBelowSold
	}
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // the id does not exist, or the version has already changed
		if _, err := r.Get(ctx, e.ID); err != nil {
			return err // model.ErrNotFound
		}
		return model.ErrConflict
	}
	return nil
}
```
