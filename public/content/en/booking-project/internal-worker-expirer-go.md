**What it is for:** a background worker that every `booking.expire_every` (30 seconds) releases the seats of `pending` bookings past their `expires_at`, that is, buyers who didn't pay within `booking.hold_ttl` (10 minutes). Without this worker the seats stay held forever, because `expires_at` is only data: nothing acts when the time runs out.

- `time.NewTicker(x.every)` sends a signal on `ticker.C` every `every`. `defer ticker.Stop()` releases the ticker when `Run` ends.
- `select` waits for one of two things: a ticker signal (time to work) or `ctx.Done()` (the server is stopping, leave the loop). `App.Run` in [server/app.go](#booking-project--internal-server-app-go) runs `Run` in a goroutine with `wg.Go`, then `wg.Wait()` waits for the worker to leave, so the worker is never cut off in the middle of a transaction.
- An error doesn't stop the worker: it is logged, then `continue`, and tried again on the next round.
- The real work is in `ExpireDue` ([repository/booking.go](#booking-project--internal-repository-booking-go)): at most 100 bookings per round, locked with `FOR UPDATE SKIP LOCKED`, and released in one transaction. If the API runs on two servers, both workers share the work and never release the same booking twice.
- Once a booking is released, its event's `sold` has changed, so `x.cache.Forget` deletes that event's copy in Redis. Without this, the event page shows the old `sold` until the cache TTL (5 seconds) runs out.
- The log uses `slog` directly, not `logging.From`: the worker doesn't run inside a request, so there is no `request_id`. `platform.NewLogger` installs the app logger as `slog.Default()`, so the log format stays the same.

```anim
{
  "title": "One round of the Expirer",
  "layout": "sequence",
  "nodes": [
    {"id": "tick", "label": "`ticker.C`", "sub": "every 30 s"},
    {"id": "w", "label": "worker", "sub": "`Expirer.Run`"},
    {"id": "db", "label": "database"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"from": "tick", "to": "w", "id": "t1", "label": "time to work"},
    {"from": "w", "to": "db", "id": "lock", "label": "100 bookings, SKIP LOCKED"},
    {"from": "w", "to": "db", "id": "rel", "label": "release seats, COMMIT"},
    {"from": "db", "to": "w", "id": "back", "label": "released bookings", "dashed": true},
    {"from": "w", "to": "redis", "id": "forget", "label": "`Forget(event_id)`"},
    {"from": "w", "to": "w", "id": "stop", "label": "`ctx.Done()`: leave"}
  ],
  "steps": [
    {"nodes": ["tick", "w"], "edges": ["t1"], "token": {"edge": "t1", "label": "tick"}, "text": "Every `every` (30 seconds), the ticker sends a signal on `ticker.C`, and `select` picks the work branch."},
    {"nodes": ["w", "db"], "edges": ["lock"], "token": {"edge": "lock", "label": "FOR UPDATE"}, "text": "`ExpireDue` takes at most 100 `pending` bookings past `expires_at` and locks them. Rows held by another server's worker are skipped, not waited for."},
    {"nodes": ["w", "db"], "edges": ["rel"], "token": {"edge": "rel", "label": "tx"}, "text": "In the same transaction, each booking is released: `sold` goes down, its seats are deleted, its status becomes `expired`, then COMMIT."},
    {"nodes": ["db", "w"], "edges": ["back"], "token": {"edge": "back", "label": "released"}, "text": "`ExpireDue` returns the released bookings, and the worker logs how many there were."},
    {"nodes": ["w", "redis"], "edges": ["forget"], "token": {"edge": "forget", "label": "DEL"}, "text": "For each booking, `cache.Forget` deletes its event's copy in Redis, because `sold` has changed."},
    {"nodes": ["w"], "edges": ["stop"], "text": "When the server stops, `ctx.Done()` is picked: the worker writes `expirer stopped` and leaves, and `App.Run` is done waiting."}
  ]
}
```

Real results from the slides:

- Step 14 (seats held for 10 seconds, the worker every 2 seconds): after waiting 14 seconds, `GET /bookings/1` answered `{"id":1,"event_id":1,"quantity":2,"seats":[],"status":"expired",...}` and `GET /events/1/seats` answered `{"event_id":1,"taken":[]}`.
- Step 15, two servers with 500 bookings expiring at the same time: `A released: 355` and `B released: 145`. 355 + 145 = 500, every booking released exactly once.
- Step 34, Ctrl+C: the server stops taking requests, the worker leaves, and only then does the program end. All three log lines were written at the same `15:53:14.160`: `msg="shutting down"`, `msg="expirer stopped"`, then `msg=stopped`.

See [PostgreSQL: Transactions, MVCC & Locking](#postgresql--transaction-lock) and [Go Basics: Goroutines & Channels](#dasar-go--goroutine-channel).

**In the slides:** created in step 13 (ticker, `select`, stopping through `ctx`), deleting the event cache with `cache.Forget` in step 29, then `slog` logging in step 31; the `SKIP LOCKED` of step 15 lives in the repository, this file didn't change in that step ([Ticket Booking API: From Zero](#booking--slides)).

```go
package worker

import (
	"context"
	"log/slog"
	"time"

	"booking/internal/config"
	"booking/internal/repository"
	"booking/internal/service"
)

// Expirer: a background worker that releases the seats of unpaid bookings
type Expirer struct {
	bookings repository.BookingRepository
	cache    *service.EventCache
	every    time.Duration
}

func NewExpirer(bookings repository.BookingRepository, cache *service.EventCache, cfg config.BookingConfig) *Expirer {
	return &Expirer{bookings: bookings, cache: cache, every: cfg.ExpireEvery}
}

// Run works every x.every, until ctx is canceled (when the server stops)
func (x *Expirer) Run(ctx context.Context) {
	ticker := time.NewTicker(x.every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done(): // server stopping: leave the loop
			slog.Info("expirer stopped")
			return
		case <-ticker.C: // time to work
			released, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				slog.Error("expire failed", "error", err)
				continue
			}
			if len(released) > 0 {
				slog.Info("expired bookings released", "count", len(released))
				for _, b := range released {
					x.cache.Forget(ctx, b.EventID) // this event's sold changed
				}
			}
		}
	}
}
```
