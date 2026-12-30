**Kegunaan:** aturan bisnis memesan tiket: booking baru milik siapa dan sampai kapan kursinya ditahan, siapa yang boleh melihat dan membatalkan, dan kapan cache event harus dibuang. Bagian yang berurusan dengan race condition (transaksi, kunci, UNIQUE) ada di [repository/booking.go](#booking-project--internal-repository-booking-go), bukan di sini.

| Method | Route | Yang dilakukan |
|---|---|---|
| `Book` | `POST /events/:id/bookings` | buat booking `pending` milik `userID`, kursi ditahan sampai `ExpiresAt`, lalu buang cache event |
| `Get` | `GET /bookings/:id` | satu booking, hanya untuk pemiliknya |
| `ListMine` | `GET /bookings` | semua booking milik user yang login |
| `Cancel` | `POST /bookings/:id/cancel` | cek pemilik lewat `Get`, batalkan, lalu buang cache event |
| `TakenSeats` | `GET /events/:id/seats` | nomor kursi yang sudah terisi (terbuka, tanpa login) |

- Service yang menentukan aturan "kursi ditahan selama `holdTTL`" (`booking.hold_ttl`, 10 menit di `config.yaml`): ia mengisi `Status`, `UserID`, dan `ExpiresAt`. Repository hanya menyimpan, lalu melengkapi `ID` dan `Quantity`.
- Service tidak membaca event dan mengecek sisa tiket sendiri. Di langkah 5 cara itu membuat 100 booking untuk 10 kursi. Pengecekan dan penyimpanan harus terjadi di transaksi yang sama, dan transaksi ada di repository.
- Booking milik orang lain dijawab `model.ErrNotFound` (**404**), bukan 403. Dengan 403, penyerang tahu bahwa booking nomor itu ada. Booking lama tanpa pemilik (`UserID == nil`, dibuat sebelum ada login) juga dijawab 404.
- `Cancel` memanggil `Get` dulu, jadi aturan kepemilikan hanya ditulis sekali. Aturan status (hanya `pending` yang boleh dibatalkan) diperiksa repository di dalam transaksi, dengan `model.CanMove`.
- `cache.Forget` dipanggil setelah `Book` dan `Cancel` **berhasil**, karena `sold` event berubah. Request `GET /events/:id` berikutnya membaca angka baru dari database, bukan salinan lama di Redis.

Hasil asli di slide langkah 21: ani memesan kursi 5 dan 6 (booking 17), lalu budi mencoba membukanya.

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings` token ani | 200 | `[{"id":17,"event_id":1,"user_id":3,"quantity":2,"seats":[5,6],...}]` |
| `GET /bookings/17` token budi | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/17/cancel` token budi | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/17` token ani | 200 | `{"id":17,...,"seats":[5,6],"status":"pending",...}` |

**Di slide:** dibuat di langkah 5 (baca event, cek sisa tiket, simpan: versi yang kena race condition), menjadi pendek di langkah 6 karena `Book` pindah ke transaksi di repository, nomor kursi dan `TakenSeats` di langkah 10, banyak kursi di langkah 11, status `pending` dan `ExpiresAt` dari `holdTTL` serta `Get` di langkah 12, `Cancel` di langkah 18, `userID` di langkah 20, aturan pemilik di `Get` dan `Cancel` serta `ListMine` di langkah 21, lalu `cache.Forget` di langkah 22 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package service

import (
	"context"
	"time"

	"booking/internal/config"
	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
	cache    *EventCache
	holdTTL  time.Duration // berapa lama kursi ditahan sebelum dibayar
}

func NewBookingService(bookings repository.BookingRepository, cache *EventCache, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, cache: cache, holdTTL: cfg.HoldTTL}
}

// Book: booking baru milik userID, berstatus pending, dan kursinya ditahan sampai ExpiresAt
func (s *BookingService) Book(ctx context.Context, userID, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
		return model.Booking{}, err
	}
	s.cache.Forget(ctx, eventID) // sold berubah
	return b, nil
}

// Get: booking milik orang lain dijawab "tidak ada" (404), supaya tidak bocor apakah id itu dipakai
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

// Cancel: hanya booking pending yang boleh dibatalkan (lihat model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
	if _, err := s.Get(ctx, userID, id); err != nil { // hanya pemiliknya
		return model.Booking{}, err
	}
	b, err := s.bookings.Cancel(ctx, id)
	if err == nil {
		s.cache.Forget(ctx, b.EventID) // sold berubah
	}
	return b, err
}

func (s *BookingService) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	return s.bookings.TakenSeats(ctx, eventID)
}
```
