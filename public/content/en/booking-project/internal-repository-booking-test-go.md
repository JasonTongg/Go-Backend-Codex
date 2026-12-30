```go
package repository

import (
	"context"
	"errors"
	"os"
	"sync"
	"testing"
	"time"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	gormlogger "gorm.io/gorm/logger"

	"booking/internal/migrations"
	"booking/internal/model"
)

// testDB opens a TEST-ONLY database (never the development/production database).
// Without APP_TEST_DATABASE_DSN, the tests are skipped (SKIP), so `go test ./...` still runs anywhere.
func testDB(t *testing.T) *gorm.DB {
	t.Helper()
	dsn := os.Getenv("APP_TEST_DATABASE_DSN")
	if dsn == "" {
		t.Skip("APP_TEST_DATABASE_DSN is not set")
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true,
		Logger:         gormlogger.Discard, // errors we trigger on purpose do not need to be printed
	})
	if err != nil {
		t.Fatal(err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		t.Fatal(err)
	}
	sqlDB.SetMaxOpenConns(20) // like database.max_open_conns: 100 goroutines share 20 connections
	t.Cleanup(func() { sqlDB.Close() })
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		t.Fatal(err)
	}
	return db
}

// newEvent: every test creates its own event, so tests do not interfere with each other
func newEvent(t *testing.T, db *gorm.DB, quota int) model.Event {
	t.Helper()
	e := model.Event{Name: t.Name(), StartsAt: time.Now().Add(24 * time.Hour), Price: 50000, Quota: quota}
	if err := NewEventGorm(db).Create(context.Background(), &e); err != nil {
		t.Fatal(err)
	}
	return e
}

func pending(eventID int64) *model.Booking {
	expires := time.Now().Add(10 * time.Minute)
	return &model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
}

// 100 concurrent requests fight over 10 seats (10 people want each seat).
// What may happen: exactly 10 succeed, the rest get ErrSeatTaken or ErrSoldOut, and sold = 10.
func TestBookConcurrent(t *testing.T) {
	db := testDB(t)
	repo := NewBookingGorm(db)
	e := newEvent(t, db, 10)

	var wg sync.WaitGroup
	var mu sync.Mutex
	ok, rejected := 0, 0
	for i := range 100 {
		wg.Go(func() {
			err := repo.Book(context.Background(), pending(e.ID), []int{i%10 + 1})
			mu.Lock()
			defer mu.Unlock()
			switch {
			case err == nil:
				ok++
			case errors.Is(err, model.ErrSeatTaken), errors.Is(err, model.ErrSoldOut):
				rejected++
			default:
				t.Errorf("unexpected error: %v", err)
			}
		})
	}
	wg.Wait()

	if ok != 10 || rejected != 90 {
		t.Errorf("ok=%d rejected=%d, want ok=10 rejected=90", ok, rejected)
	}
	var got model.Event
	db.First(&got, e.ID)
	var seats int64
	db.Model(&model.Seat{}).Where("event_id = ?", e.ID).Count(&seats)
	if got.Sold != 10 || seats != 10 {
		t.Errorf("sold=%d seats=%d, want 10 and 10", got.Sold, seats)
	}
}

// Just one seat already booked -> the whole booking fails, nothing is half-saved
func TestBookAllOrNothing(t *testing.T) {
	db := testDB(t)
	repo := NewBookingGorm(db)
	e := newEvent(t, db, 10)
	ctx := context.Background()

	if err := repo.Book(ctx, pending(e.ID), []int{1, 2}); err != nil {
		t.Fatal(err)
	}
	if err := repo.Book(ctx, pending(e.ID), []int{2, 3}); !errors.Is(err, model.ErrSeatTaken) {
		t.Fatalf("err = %v, want ErrSeatTaken", err)
	}
	taken, err := repo.TakenSeats(ctx, e.ID)
	if err != nil {
		t.Fatal(err)
	}
	var got model.Event
	db.First(&got, e.ID)
	if len(taken) != 2 || got.Sold != 2 {
		t.Errorf("taken=%v sold=%d, want [1 2] and 2 (kursi 3 harus tetap kosong)", taken, got.Sold)
	}
}
```

**What it is for:** an integration test for `BookingGorm.Book` against a real PostgreSQL: 100 goroutines fight over 10 seats, and an order for several seats must be all or nothing. Race conditions, `UNIQUE`, `CHECK`, and transactions are **database** behaviour, so a fake repository can't prove them.

Helpers at the top:

- `testDB`: opens a **test-only** database from the env `APP_TEST_DATABASE_DSN` (never the development or production database), then runs `migrations.Up` so the tables are always up to date. `t.Cleanup` closes the connection once the test is done.
- Without that env, `t.Skip`: the test is marked as skipped, not failed, so `go test ./...` still runs on anyone's laptop.
- `gormlogger.Discard`: errors we cause on purpose (seat clashes) don't fill the screen.
- `SetMaxOpenConns(20)`: the 100 goroutines share at most 20 connections, like `database.max_open_conns` in the app. Without this limit the test sometimes fails with `remaining connection slots are reserved for roles with the SUPERUSER attribute`, because PostgreSQL only accepts 100 connections (a real result).
- `newEvent`: every test creates its own event (named `t.Name()`), so tests don't disturb each other and no data needs to be deleted.
- `pending`: a `pending` booking with a 10-minute deadline, like the one the service creates.
- `t.Helper()`: on a failure, Go points to the line in the test that called it, not a line inside the helper.

| Test | Scenario | What is checked |
|---|---|---|
| `TestBookConcurrent` | quota 10, 100 goroutines at once, goroutine `i` books seat `i%10 + 1` (each seat targeted by 10 goroutines) | exactly 10 succeed, 90 rejected with `ErrSeatTaken` or `ErrSoldOut`, `sold` = 10, seat rows = 10 |
| `TestBookAllOrNothing` | book seats `[1,2]`, then `[2,3]` | the second order gets `ErrSeatTaken`, still 2 seats taken, `sold` = 2, seat 3 stays free |

- `wg.Go` (Go 1.25 and newer) runs a goroutine and records it in the `WaitGroup`. `mu` guards the `ok` and `rejected` counts, because 100 goroutines write them at the same time.
- An **unknown** error goes to `default` and fails the test. So this test also catches errors other than "seat already taken" or "sold out".
- The database content is checked too, not just the returned errors. Writes that overwrite each other (a lost update) return no error at all; the only sign is a wrong `sold` number.

Real result in the slides (step 36):

```bash
createdb booking_test
export APP_TEST_DATABASE_DSN="postgres://booking:booking@127.0.0.1:15434/booking_test?sslmode=disable"
go test ./internal/repository/ -v -count=1
```

```text
--- PASS: TestBookConcurrent (0.22s)
=== RUN   TestBookAllOrNothing
--- PASS: TestBookAllOrNothing (0.01s)
PASS
ok  	booking/internal/repository	0.242s
```

Then the conditional `UPDATE` in `Book` was replaced with the step 5 way (read the event, check in Go, write the new `sold`). The test fails right away:

```text
--- FAIL: TestBookConcurrent (0.18s)
    booking_test.go:96: sold=1 seats=10, want 10 and 10
FAIL
```

`UNIQUE` still guards the seats (10 seats taken), but `sold` is only 1 because the writes overwrote each other. See [repository/booking.go](#booking-project--internal-repository-booking-go), [Transaction, MVCC & Locking](#postgresql--transaction-lock), and [Testing Basics](#dasar-go--testing).

**In the slides:** created in step 36 ([Ticket Booking API: From Zero](#booking--slides)).
