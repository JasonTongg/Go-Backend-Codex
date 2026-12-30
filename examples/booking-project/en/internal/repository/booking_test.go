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
