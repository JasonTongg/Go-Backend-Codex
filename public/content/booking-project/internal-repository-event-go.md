**Kegunaan:** menyimpan dan membaca event di PostgreSQL: daftar event, satu event, membuat event baru, dan mengedit event oleh admin. Interface `EventRepository` dipakai `EventService` (dan `PaymentService` untuk membaca harga); `EventGorm` adalah implementasinya dengan GORM.

- Service hanya kenal interface `EventRepository`, tidak peduli datanya di memori atau di database. Karena itu langkah 3 bisa mengganti penyimpanan di memori dengan PostgreSQL tanpa mengubah service, dan test service di langkah 28 bisa memakai repository palsu.
- `Get`: `gorm.ErrRecordNotFound` diubah menjadi `model.ErrNotFound`, jadi lapisan di atas tidak perlu tahu GORM. Middleware error menjawabnya `404 not_found`.
- `Update` memakai **optimistic locking**: `WHERE version = ?` dengan versi yang dibaca client, dan `version = version + 1` di setiap perubahan. Kalau dua admin mengedit dari data yang sama, yang kedua tidak lagi menimpa perubahan yang pertama tanpa jejak (**lost update**), tapi ditolak.
- `clause.Returning{}` menambahkan `RETURNING *`, jadi `e` langsung berisi baris terbaru dari database, termasuk `sold` dan `version` yang baru.
- `RowsAffected == 0` punya dua kemungkinan. `Get` dipanggil untuk membedakannya:

| Keadaan | Error | Jawaban |
|---|---|---|
| id tidak ada | `model.ErrNotFound` | 404 `not_found` |
| versi sudah berubah | `model.ErrConflict` | 409 `version_conflict` |
| `quota` di bawah `sold` | `model.ErrQuotaBelowSold` | 409 `quota_below_sold` |

- Baris terakhir datang dari database, bukan dari kode Go: CHECK `events_sold_check` (migration `00004`) menolak baris dengan `sold > quota`. Karena `TranslateError: true` di `platform/platform.go`, GORM mengubah error PostgreSQL itu menjadi `gorm.ErrCheckConstraintViolated`, lalu di sini menjadi `ErrQuotaBelowSold`.
- Kenapa booking tidak memakai `version` juga? Di slide langkah 8 dicoba: 100 request untuk 50 kursi, hanya 10 yang berhasil, karena setiap booking yang berhasil mengubah versi dan membuat yang lain ditolak. Optimistic locking cocok untuk data yang jarang diubah bersamaan, seperti mengedit event. Booking memakai `UPDATE` bersyarat di [repository/booking.go](#booking-project--internal-repository-booking-go).

Hasil asli di slide:

| Langkah | Request | Response |
|---|---|---|
| 8 | admin B menyimpan dengan `"version":1`, setelah admin A menaikkannya menjadi 2 | 409 `{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}` |
| 9 | admin menurunkan kuota event yang sudah terjual 10 menjadi 5 | `{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}` |

Lihat juga [Transaction, MVCC & Locking](#postgresql--transaction-lock) dan [GORM: Clause](#gorm--clause).

**Di slide:** dibuat di langkah 2 sebagai interface (datanya masih di memori), implementasi GORM di langkah 3, `SetSold` ditambah di langkah 5 lalu dihapus di langkah 6 (`sold` ditulis di dalam transaksi booking), `Update` dengan `version` di langkah 8, dan `ErrQuotaBelowSold` dari CHECK di langkah 9 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// EventRepository: semua cara menyimpan dan membaca event.
// Service hanya kenal interface ini, tidak peduli datanya di memori atau di database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}

// EventGorm menyimpan event di PostgreSQL lewat GORM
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

// Update hanya berhasil kalau versinya masih sama dengan yang dibaca client.
// UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *
func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(e).Clauses(clause.Returning{}).
		Where("version = ?", e.Version).
		Updates(map[string]any{
			"name": e.Name, "starts_at": e.StartsAt, "price": e.Price, "quota": e.Quota,
			"version": gorm.Expr("version + 1"),
		})
	if errors.Is(res.Error, gorm.ErrCheckConstraintViolated) { // PostgreSQL menolak: CHECK events_sold_check
		return model.ErrQuotaBelowSold
	}
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // id tidak ada, atau versinya sudah berubah
		if _, err := r.Get(ctx, e.ID); err != nil {
			return err // model.ErrNotFound
		}
		return model.ErrConflict
	}
	return nil
}
```
