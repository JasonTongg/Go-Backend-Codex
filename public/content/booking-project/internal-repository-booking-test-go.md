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

// testDB membuka database KHUSUS tes (jangan database development/production).
// Tanpa APP_TEST_DATABASE_DSN, tes dilewati (SKIP), jadi `go test ./...` tetap jalan di mana saja.
func testDB(t *testing.T) *gorm.DB {
	t.Helper()
	dsn := os.Getenv("APP_TEST_DATABASE_DSN")
	if dsn == "" {
		t.Skip("APP_TEST_DATABASE_DSN is not set")
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true,
		Logger:         gormlogger.Discard, // error yang sengaja dipancing tidak perlu dicetak
	})
	if err != nil {
		t.Fatal(err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		t.Fatal(err)
	}
	sqlDB.SetMaxOpenConns(20) // seperti database.max_open_conns: 100 goroutine berbagi 20 koneksi
	t.Cleanup(func() { sqlDB.Close() })
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		t.Fatal(err)
	}
	return db
}

// newEvent: setiap tes membuat event sendiri, jadi tes tidak saling mengganggu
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

// 100 request bersamaan memperebutkan 10 kursi (setiap kursi diincar 10 orang).
// Yang boleh terjadi: tepat 10 berhasil, sisanya ErrSeatTaken atau ErrSoldOut, dan sold = 10.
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

// Satu kursi saja yang sudah dipesan -> seluruh pesanan batal, tidak ada yang tersimpan setengah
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

**Kegunaan:** integration test untuk `BookingGorm.Book` terhadap PostgreSQL sungguhan: 100 goroutine memperebutkan 10 kursi, dan pesanan beberapa kursi harus semua-atau-tidak-sama-sekali. Race condition, `UNIQUE`, `CHECK`, dan transaksi adalah perilaku **database**, jadi repository palsu tidak bisa membuktikannya.

Helper di bagian atas:

- `testDB`: membuka database **khusus test** dari env `APP_TEST_DATABASE_DSN` (jangan pernah database development atau production), lalu menjalankan `migrations.Up` supaya tabelnya selalu terbaru. `t.Cleanup` menutup koneksinya setelah test selesai.
- Tanpa env itu, `t.Skip`: test ditandai dilewati, bukan gagal, jadi `go test ./...` tetap jalan di laptop siapa pun.
- `gormlogger.Discard`: error yang memang sengaja dipancing (kursi bentrok) tidak memenuhi layar.
- `SetMaxOpenConns(20)`: 100 goroutine berbagi paling banyak 20 koneksi, seperti `database.max_open_conns` di aplikasi. Tanpa batas ini test kadang gagal dengan `remaining connection slots are reserved for roles with the SUPERUSER attribute`, karena PostgreSQL hanya menerima 100 koneksi (hasil asli).
- `newEvent`: setiap test membuat event sendiri (namanya `t.Name()`), jadi test tidak saling mengganggu dan data tidak perlu dihapus.
- `pending`: booking `pending` dengan batas waktu 10 menit, seperti yang dibuat service.
- `t.Helper()`: kalau gagal, Go menunjuk baris di test yang memanggil, bukan baris di dalam helper.

| Test | Skenario | Yang dicek |
|---|---|---|
| `TestBookConcurrent` | kuota 10, 100 goroutine bersamaan, goroutine `i` memesan kursi `i%10 + 1` (setiap kursi diincar 10 goroutine) | tepat 10 berhasil, 90 ditolak dengan `ErrSeatTaken` atau `ErrSoldOut`, `sold` = 10, baris kursi = 10 |
| `TestBookAllOrNothing` | pesan kursi `[1,2]`, lalu `[2,3]` | pesanan kedua `ErrSeatTaken`, kursi terisi tetap 2, `sold` = 2, kursi 3 tetap kosong |

- `wg.Go` (Go 1.25 ke atas) menjalankan goroutine dan mencatatnya di `WaitGroup`. `mu` menjaga hitungan `ok` dan `rejected`, karena 100 goroutine menulisnya bersamaan.
- Error yang **tidak dikenal** masuk `default` dan membuat test gagal. Jadi test ini juga menangkap error selain "kursi sudah dipesan" atau "tiket habis".
- Isi database ikut dicek, bukan hanya error yang dikembalikan. Tulisan yang saling menimpa (lost update) tidak mengembalikan error apa pun; yang terlihat hanya angka `sold` yang salah.

Hasil asli di slide (langkah 36):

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

Lalu `UPDATE` bersyarat di `Book` diganti cara langkah 5 (baca event, cek di Go, tulis `sold` baru). Test langsung gagal:

```text
--- FAIL: TestBookConcurrent (0.18s)
    booking_test.go:96: sold=1 seats=10, want 10 and 10
FAIL
```

`UNIQUE` masih menjaga kursi (10 kursi terisi), tapi `sold` hanya 1 karena tulisan saling menimpa. Lihat [repository/booking.go](#booking-project--internal-repository-booking-go), [Transaction, MVCC & Locking](#postgresql--transaction-lock), dan [Testing Dasar](#dasar-go--testing).

**Di slide:** dibuat di langkah 36 ([API Booking Tiket: Dari Nol](#booking--slides)).
