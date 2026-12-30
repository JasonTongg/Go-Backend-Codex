**What it is for:** every booking query that must stay correct even when hundreds of buyers arrive in the same second: booking seats, reading bookings, cancelling, and releasing bookings that ran out of time. The `BookingRepository` interface is used by `BookingService`, `PaymentService`, and the `Expirer` worker; `BookingGorm` is its PostgreSQL implementation.

| Method | What it does |
|---|---|
| `Book` | in one transaction: add to `sold`, save the booking, save all its seats |
| `Get` | one booking with its seat numbers (smallest first) |
| `ListByUser` | all bookings owned by one user, newest first (`GET /bookings`) |
| `TakenSeats` | the seat numbers already taken for one event (`GET /events/:id/seats`) |
| `Cancel` | lock the booking, check the state machine, then release its seats |
| `ExpireDue` | release at most 100 `pending` bookings that are past `expires_at` |

- `Book` does not read `sold` and then check it in Go. That way (step 5) made 100 bookings for 10 seats, because another request could read the same number in the gap between reading and writing. Here the check and the add are **one** `UPDATE`: `sold = sold + n WHERE sold + n <= quota AND <largest seat> <= quota`. PostgreSQL locks the event row during that statement, so there is no gap.
- `RowsAffected == 0` means the condition did not hold. `whyNot` reads the event to pick the right error: `ErrNotFound` (404), `ErrInvalidSeat` (400, a seat number above the quota), or `ErrSoldOut` (409).
- All seats are saved in **one** `INSERT` (`tx.Create(&rows)`). If even one seat clashes with the UNIQUE `(event_id, seat_no)`, GORM returns `gorm.ErrDuplicatedKey`, which becomes `ErrSeatTaken` here. Because the transaction function returns an error, everything is rolled back: `sold` and the booking are undone too, so nobody ends up with only some of the seats.
- The lock order is always the same: the event row first, then the seats. Whoever changes the event row first goes on; the others wait at the event row before holding any seat. That is why `[1,2]` and `[2,1]` arriving together never deadlock.
- `slices.Max(seats)` is safe, because the `binding` tag on `BookingInput` already makes sure there is at least 1 seat and every number is above 0.
- `release` is used by `Cancel` (status `cancelled`) and `ExpireDue` (status `expired`): subtract from `sold`, delete the seats, then change the status. It always runs in its caller's transaction (`tx`), in the same order as `Book`.
- `ExpireDue` uses `FOR UPDATE SKIP LOCKED`: rows locked by another worker are **skipped**, not waited for. Two servers that each run a worker never release the same booking, so `sold` is never subtracted twice. `Order("event_id, id")` makes every worker lock in the same order, and `Limit(100)` keeps the transaction short. The released bookings are returned, so the worker can delete their events from the cache.
- `Cancel` locks the booking with `FOR UPDATE` and then checks `model.CanMove`. A booking that is already `paid`, `expired`, or `cancelled` gets `ErrInvalidTransition` (409). `PaymentRepository.Confirm` locks the same row, and the worker skips locked rows, so cancelling, paying, and the worker handle one booking in turn, never at the same time.
- `ListByUser` fetches the seats of all bookings in **one** query (`booking_id IN ?`), not one query per booking. `Seats` starts as `[]int{}`, so a booking whose seats were released shows `"seats":[]` in the JSON, not `null`.

```anim
{
  "title": "Book in one transaction",
  "layout": "sequence",
  "nodes": [
    {"id": "repo", "label": "Book"},
    {"id": "ev", "label": "events", "sub": "event row"},
    {"id": "bk", "label": "bookings"},
    {"id": "st", "label": "seats", "sub": "UNIQUE seat"}
  ],
  "edges": [
    {"from": "repo", "to": "ev", "id": "upd", "label": "sold + n"},
    {"from": "ev", "to": "repo", "id": "zero", "label": "0 rows", "dashed": true},
    {"from": "repo", "to": "bk", "id": "ins", "label": "INSERT"},
    {"from": "repo", "to": "st", "id": "seats", "label": "INSERT seats"},
    {"from": "st", "to": "repo", "id": "dup", "label": "taken", "dashed": true},
    {"from": "repo", "to": "repo", "id": "end", "label": "COMMIT"}
  ],
  "steps": [
    {"nodes": ["repo", "ev"], "edges": ["upd"], "token": {"edge": "upd", "label": "n"}, "text": "`Book` opens a transaction and runs one `UPDATE`: `sold` goes up by `n` only if enough tickets are left and the largest seat is not above `quota`. The event row stays locked until the transaction ends."},
    {"nodes": ["ev", "repo"], "edges": ["zero"], "token": {"edge": "zero", "label": "0"}, "text": "If no row changed, `whyNot` picks `ErrNotFound`, `ErrInvalidSeat`, or `ErrSoldOut`, and the transaction rolls back."},
    {"nodes": ["repo", "bk"], "edges": ["ins"], "token": {"edge": "ins", "label": "b"}, "text": "If it worked, the booking is saved and gets its `ID`."},
    {"nodes": ["repo", "st"], "edges": ["seats"], "token": {"edge": "seats", "label": "seats"}, "text": "All seats are saved in one `INSERT`, each with that `booking_id`."},
    {"nodes": ["st", "repo"], "edges": ["dup"], "token": {"edge": "dup", "label": "23505"}, "text": "If even one seat is already booked, UNIQUE rejects the whole `INSERT`. `ErrSeatTaken` rolls the transaction back, so `sold` and the booking are undone too."},
    {"nodes": ["repo"], "edges": ["end"], "text": "If everything went well, the transaction commits. The event row lock is released, and only now may the next waiting buyer go on."}
  ]
}
```

Real result from the slides, step 11: 200 pairs of requests with opposite seat orders (`[1,2]` and `[2,1]`, `[3,4]` and `[4,3]`, and so on) sent at the same time. The result is `200 201` and `200 409`, without a single deadlock. A trial version that saved the seats before adding to `sold` got `2 500` because of `deadlock detected`. Step 15: two servers, 500 `pending` bookings running out of time together. The result is `A released: 355` and `B released: 145`: every booking is released exactly once, split between the two workers.

The basics are in [Transactions, MVCC & Locking](#postgresql--transaction-lock), [GORM: Transaction](#gorm--transaction), and [GORM: Clause](#gorm--clause). The test where 100 goroutines fight over 10 seats is in [repository/booking_test.go](#booking-project--internal-repository-booking-test-go).

**In the slides:** created in step 5 (saving one booking), a transaction with `SELECT ... FOR UPDATE` in step 6, the conditional `UPDATE` and `whyNot` in step 7, the seats table with UNIQUE and `TakenSeats` in step 10, many seats in one `INSERT` in step 11, `pending` bookings and `Get` in step 12, `ExpireDue` and `release` in step 13, `SKIP LOCKED` in step 15, `SetStatus` added in step 16 and removed in step 17 (the `paid` status moved to the payment repository), `Cancel` in step 22, `ListByUser` in step 26, and `ExpireDue` returning the released bookings in step 29 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package repository

import (
	"context"
	"errors"
	"slices"
	"time"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// BookingRepository: stores ticket bookings
type BookingRepository interface {
	// Book books several seats at once: all succeed, or nothing is saved
	// b already has EventID, Status, and ExpiresAt; Quantity and ID are filled in here
	Book(ctx context.Context, b *model.Booking, seats []int) error
	Get(ctx context.Context, id int64) (model.Booking, error)
	// ListByUser: all bookings owned by one user, newest first
	ListByUser(ctx context.Context, userID int64) ([]model.Booking, error)
	// Cancel cancels a pending booking and releases its seats
	Cancel(ctx context.Context, id int64) (model.Booking, error)
	// ExpireDue releases the seats of pending bookings past expires_at; returns the released bookings
	ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error)
	// TakenSeats: seat numbers already booked for one event
	TakenSeats(ctx context.Context, eventID int64) ([]int, error)
}

// BookingGorm stores bookings in PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Book(ctx context.Context, b *model.Booking, seats []int) error {
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. take n tickets, only if enough are left and the highest seat number does not exceed quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. save the booking
		b.Quantity = n
		if err := tx.Create(b).Error; err != nil {
			return err
		}
		// 3. save all seats in one INSERT; if even one is already booked, everything is canceled
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: no seats, booking, or sold are saved
		}
		b.Seats = seats
		return err
	})
}

// whyNot: why did the UPDATE change no rows?
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64, seat int) error {
	var e model.Event
	err := tx.First(&e, eventID).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.ErrNotFound
	}
	if err != nil {
		return err
	}
	if seat > e.Quota {
		return model.ErrInvalidSeat
	}
	return model.ErrSoldOut
}

// Get: one booking with its seat numbers
func (r *BookingGorm) Get(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).First(&b, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return b, model.ErrNotFound
	}
	if err != nil {
		return b, err
	}
	err = r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("booking_id = ?", id).Order("seat_no").Pluck("seat_no", &b.Seats).Error
	return b, err
}

func (r *BookingGorm) ListByUser(ctx context.Context, userID int64) ([]model.Booking, error) {
	list := []model.Booking{}
	if err := r.db.WithContext(ctx).Where("user_id = ?", userID).Order("id DESC").Find(&list).Error; err != nil {
		return nil, err
	}
	// all seats in one query (not one query per booking)
	var seats []model.Seat
	ids := make([]int64, len(list))
	for i, b := range list {
		ids[i] = b.ID
	}
	if err := r.db.WithContext(ctx).Where("booking_id IN ?", ids).Order("seat_no").Find(&seats).Error; err != nil {
		return nil, err
	}
	for i := range list {
		list[i].Seats = []int{}
		for _, s := range seats {
			if s.BookingID == list[i].ID {
				list[i].Seats = append(list[i].Seats, s.SeatNo)
			}
		}
	}
	return list, nil
}

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
	err := r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("event_id = ?", eventID).Order("seat_no").Pluck("seat_no", &seats).Error
	return seats, err
}

// ExpireDue takes at most 100 overdue bookings, then releases them, in one transaction.
// FOR UPDATE SKIP LOCKED: rows locked by another worker are skipped, so two workers
// never process the same booking, and never wait for each other.
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
			Where("status = ? AND expires_at < ?", model.StatusPending, now).
			Order("event_id, id"). // events are locked in order from the smallest id: two workers never deadlock each other
			Limit(100).Find(&due).Error
		if err != nil {
			return err
		}
		for _, b := range due {
			if err := release(tx, b, model.StatusExpired); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	return due, nil
}

// Cancel: lock the booking, check the state machine, then release its seats
func (r *BookingGorm) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, id).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if !model.CanMove(b.Status, model.StatusCancelled) { // e.g. already paid or expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: return the tickets, delete the seats, then change the status (expired or cancelled).
// Same order as Book: the event row first, then the seats, to avoid deadlock.
func release(tx *gorm.DB, b model.Booking, status string) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", status).Error
}
```
