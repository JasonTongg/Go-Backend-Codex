**Kegunaan:** semua query booking yang harus tetap benar walaupun ratusan pembeli datang di detik yang sama: memesan kursi, membaca booking, membatalkan, dan melepas booking yang lewat waktu. Interface `BookingRepository` dipakai `BookingService`, `PaymentService`, dan worker `Expirer`; `BookingGorm` adalah implementasinya dengan PostgreSQL.

| Method | Yang dilakukan |
|---|---|
| `Book` | dalam satu transaksi: tambah `sold`, simpan booking, simpan semua kursinya |
| `Get` | satu booking beserta nomor kursinya (urut dari kecil) |
| `ListByUser` | semua booking milik satu user, yang terbaru dulu (`GET /bookings`) |
| `TakenSeats` | nomor kursi yang sudah terisi di satu event (`GET /events/:id/seats`) |
| `Cancel` | kunci booking, cek state machine, lalu lepas kursinya |
| `ExpireDue` | lepas paling banyak 100 booking `pending` yang sudah lewat `expires_at` |

- `Book` tidak membaca `sold` lalu mengecek di Go. Cara itu (langkah 5) membuat 100 booking untuk 10 kursi, karena request lain bisa membaca angka yang sama di celah antara baca dan tulis. Di sini cek dan tambah ada di **satu** `UPDATE`: `sold = sold + n WHERE sold + n <= quota AND <kursi terbesar> <= quota`. PostgreSQL mengunci baris event selama perintah itu, jadi tidak ada celah.
- `RowsAffected == 0` artinya syaratnya tidak terpenuhi. `whyNot` membaca event untuk memilih error yang tepat: `ErrNotFound` (404), `ErrInvalidSeat` (400, nomor kursi melebihi kuota), atau `ErrSoldOut` (409).
- Semua kursi disimpan dalam **satu** `INSERT` (`tx.Create(&rows)`). Satu kursi saja bentrok dengan UNIQUE `(event_id, seat_no)`, GORM mengembalikan `gorm.ErrDuplicatedKey`, dan di sini menjadi `ErrSeatTaken`. Karena fungsi transaksi mengembalikan error, semuanya ROLLBACK: `sold` dan booking ikut batal, jadi tidak ada kursi yang didapat sebagian.
- Urutan kunci selalu sama: baris event dulu, baru kursi. Yang pertama mengubah baris event, dia yang lanjut; yang lain menunggu di baris event sebelum memegang kursi apa pun. Karena itu `[1,2]` dan `[2,1]` yang datang bersamaan tidak pernah deadlock.
- `slices.Max(seats)` aman, karena tag `binding` di `BookingInput` sudah memastikan minimal 1 kursi dan setiap nomor lebih dari 0.
- `release` dipakai `Cancel` (status `cancelled`) dan `ExpireDue` (status `expired`): kurangi `sold`, hapus kursinya, lalu ganti status. Ia selalu berjalan di transaksi pemanggilnya (`tx`), dengan urutan yang sama seperti `Book`.
- `ExpireDue` memakai `FOR UPDATE SKIP LOCKED`: baris yang sedang dikunci worker lain **dilewati**, bukan ditunggu. Dua server yang masing-masing menjalankan worker tidak pernah melepas booking yang sama, jadi `sold` tidak dikurangi dua kali. `Order("event_id, id")` membuat semua worker mengunci dengan urutan yang sama, dan `Limit(100)` menjaga transaksinya tetap pendek. Booking yang dilepas dikembalikan, supaya worker bisa menghapus cache event-nya.
- `Cancel` mengunci booking dengan `FOR UPDATE` lalu memeriksa `model.CanMove`. Booking yang sudah `paid`, `expired`, atau `cancelled` dijawab `ErrInvalidTransition` (409). `PaymentRepository.Confirm` mengunci baris yang sama, dan worker melewati baris yang sedang dikunci, jadi pembatalan, pembayaran, dan worker memproses satu booking bergantian, tidak bersamaan.
- `ListByUser` mengambil kursi semua booking dalam **satu** query (`booking_id IN ?`), bukan satu query per booking. `Seats` diisi `[]int{}` dulu, supaya booking yang kursinya sudah dilepas tampil `"seats":[]` di JSON, bukan `null`.

```anim
{
  "title": "Book dalam satu transaksi",
  "layout": "sequence",
  "nodes": [
    {"id": "repo", "label": "Book"},
    {"id": "ev", "label": "events", "sub": "baris event"},
    {"id": "bk", "label": "bookings"},
    {"id": "st", "label": "seats", "sub": "UNIQUE kursi"}
  ],
  "edges": [
    {"from": "repo", "to": "ev", "id": "upd", "label": "sold + n"},
    {"from": "ev", "to": "repo", "id": "zero", "label": "0 baris", "dashed": true},
    {"from": "repo", "to": "bk", "id": "ins", "label": "INSERT"},
    {"from": "repo", "to": "st", "id": "seats", "label": "INSERT kursi"},
    {"from": "st", "to": "repo", "id": "dup", "label": "dobel", "dashed": true},
    {"from": "repo", "to": "repo", "id": "end", "label": "COMMIT"}
  ],
  "steps": [
    {"nodes": ["repo", "ev"], "edges": ["upd"], "token": {"edge": "upd", "label": "n"}, "text": "`Book` membuka transaksi dan menjalankan satu `UPDATE`: `sold` naik `n` hanya kalau sisa tiket cukup dan kursi terbesar tidak melebihi `quota`. Baris event terkunci sampai transaksi selesai."},
    {"nodes": ["ev", "repo"], "edges": ["zero"], "token": {"edge": "zero", "label": "0"}, "text": "Kalau tidak ada baris yang berubah, `whyNot` memilih `ErrNotFound`, `ErrInvalidSeat`, atau `ErrSoldOut`, lalu transaksi ROLLBACK."},
    {"nodes": ["repo", "bk"], "edges": ["ins"], "token": {"edge": "ins", "label": "b"}, "text": "Kalau berhasil, booking disimpan dan mendapat `ID`."},
    {"nodes": ["repo", "st"], "edges": ["seats"], "token": {"edge": "seats", "label": "seats"}, "text": "Semua kursi disimpan dalam satu `INSERT`, masing-masing dengan `booking_id` tadi."},
    {"nodes": ["st", "repo"], "edges": ["dup"], "token": {"edge": "dup", "label": "23505"}, "text": "Kalau satu kursi saja sudah dipesan, UNIQUE menolak seluruh `INSERT`. `ErrSeatTaken` membuat transaksi ROLLBACK, jadi `sold` dan booking ikut batal."},
    {"nodes": ["repo"], "edges": ["end"], "text": "Kalau semua lancar, transaksi COMMIT. Kunci baris event dilepas, dan pembeli berikutnya yang menunggu baru boleh lanjut."}
  ]
}
```

Hasil asli di slide langkah 11: 200 pasang request dengan urutan kursi berlawanan (`[1,2]` dan `[2,1]`, `[3,4]` dan `[4,3]`, dan seterusnya) dikirim bersamaan. Hasilnya `200 201` dan `200 409`, tanpa satu pun deadlock. Versi percobaan yang menyimpan kursi dulu sebelum menambah `sold` mendapat `2 500` karena `deadlock detected`. Langkah 15: dua server, 500 booking `pending` yang lewat waktu bersamaan. Hasilnya `A released: 355` dan `B released: 145`: setiap booking dilepas tepat sekali, dibagi dua worker.

Penjelasan dasarnya ada di [Transaction, MVCC & Locking](#postgresql--transaction-lock), [GORM: Transaction](#gorm--transaction), dan [GORM: Clause](#gorm--clause). Test 100 goroutine yang memperebutkan 10 kursi ada di [repository/booking_test.go](#booking-project--internal-repository-booking-test-go).

**Di slide:** dibuat di langkah 5 (menyimpan satu booking), transaksi dengan `SELECT ... FOR UPDATE` di langkah 6, `UPDATE` bersyarat dan `whyNot` di langkah 7, tabel kursi dengan UNIQUE dan `TakenSeats` di langkah 10, banyak kursi dalam satu `INSERT` di langkah 11, booking `pending` dan `Get` di langkah 12, `ExpireDue` dan `release` di langkah 13, `SKIP LOCKED` di langkah 15, `SetStatus` ditambah di langkah 16 lalu dihapus di langkah 17 (status `paid` pindah ke repository pembayaran), `Cancel` di langkah 22, `ListByUser` di langkah 26, dan `ExpireDue` mengembalikan booking yang dilepas di langkah 29 ([API Booking Tiket: Dari Nol](#booking--slides)).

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

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan beberapa kursi sekaligus: semuanya berhasil, atau tidak ada yang tersimpan
	// b sudah berisi EventID, Status, dan ExpiresAt; Quantity dan ID diisi di sini
	Book(ctx context.Context, b *model.Booking, seats []int) error
	Get(ctx context.Context, id int64) (model.Booking, error)
	// ListByUser: semua booking milik satu user, yang terbaru dulu
	ListByUser(ctx context.Context, userID int64) ([]model.Booking, error)
	// Cancel membatalkan booking pending dan melepas kursinya
	Cancel(ctx context.Context, id int64) (model.Booking, error)
	// ExpireDue melepas kursi dari booking pending yang sudah lewat expires_at; hasilnya booking yang dilepas
	ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error)
	// TakenSeats: nomor kursi yang sudah dipesan di satu event
	TakenSeats(ctx context.Context, eventID int64) ([]int, error)
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Book(ctx context.Context, b *model.Booking, seats []int) error {
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. simpan booking
		b.Quantity = n
		if err := tx.Create(b).Error; err != nil {
			return err
		}
		// 3. simpan semua kursi dalam satu INSERT; satu saja yang sudah dipesan = semuanya batal
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: tidak ada kursi, booking, atau sold yang tersimpan
		}
		b.Seats = seats
		return err
	})
}

// whyNot: kenapa UPDATE tidak mengubah baris apa pun?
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

// Get: satu booking beserta nomor kursinya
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
	// semua kursi dalam satu query (bukan satu query per booking)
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

// ExpireDue mengambil paling banyak 100 booking yang lewat waktu, lalu melepasnya, dalam satu transaksi.
// FOR UPDATE SKIP LOCKED: baris yang sedang dikunci worker lain dilewati, jadi dua worker
// tidak pernah memproses booking yang sama, dan tidak saling menunggu.
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
			Where("status = ? AND expires_at < ?", model.StatusPending, now).
			Order("event_id, id"). // event dikunci urut dari id kecil: dua worker tidak saling deadlock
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

// Cancel: kunci booking, cek state machine, lalu lepas kursinya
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
		if !model.CanMove(b.Status, model.StatusCancelled) { // misalnya sudah paid atau expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: kembalikan tiket, hapus kursi, lalu ganti status (expired atau cancelled).
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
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
