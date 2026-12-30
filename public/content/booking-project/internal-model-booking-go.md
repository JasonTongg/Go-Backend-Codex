**Kegunaan:** bentuk data booking dan kursinya, aturan input saat memesan, dan aturan perpindahan status booking (**state machine**).

| Struct | Dipakai untuk |
|---|---|
| `Booking` | baris tabel `bookings`, dan yang dikirim ke client |
| `Seat` | baris tabel `seats` (satu kursi yang dipesan); hanya dipakai di repository, tidak punya tag `json` |
| `BookingInput` | body `POST /events/:id/bookings`, misalnya `{"seats":[30,31]}` |

- `Seats []int` dengan `gorm:"-"`: ikut dikirim di JSON, tapi GORM tidak mencari kolom `seats` di tabel `bookings`. Nomor kursinya disimpan di tabel `seats`.
- `UserID` dan `ExpiresAt` berupa pointer, karena booking lama boleh `NULL` di database (`null` di JSON).
- `Quantity` tidak dikirim client: repository mengisinya dengan jumlah kursi.

Aturan di tag `binding` `BookingInput`, dibaca dari kiri ke kanan:

| Aturan | Artinya |
|---|---|
| `required,min=1,max=10` | wajib ada, 1 sampai 10 kursi |
| `unique` | tidak boleh ada nomor yang sama, misalnya `[5,5]` |
| `dive,gt=0` | `dive` = periksa setiap isi slice; setiap nomor harus lebih dari 0 |

`bookingFlow` hanya punya satu baris: dari `pending` boleh ke `paid`, `expired`, atau `cancelled`. Status lain tidak ada di map, jadi `bookingFlow[from]` kosong dan `CanMove` selalu `false`. Dengan begitu `paid`, `expired`, dan `cancelled` menjadi status akhir tanpa perlu menuliskannya satu per satu.

| Error | Jawaban HTTP | Kapan |
|---|---|---|
| `ErrSoldOut` | 409 `sold_out` | sisa tiket kurang dari jumlah kursi |
| `ErrSeatTaken` | 409 `seat_taken` | salah satu kursi sudah dipesan (UNIQUE di tabel `seats`) |
| `ErrInvalidSeat` | 400 `invalid_seat` | nomor kursi lebih besar dari `quota` |
| `ErrInvalidTransition` | 409 `invalid_transition` | perpindahan yang tidak ada di `bookingFlow`, misalnya membatalkan booking `paid` |

```anim
{
  "title": "State machine booking di bookingFlow",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "kursi ditahan"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"},
    {"id": "cancelled", "label": "cancelled", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "id": "toPaid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "id": "toExpired", "label": "worker"},
    {"from": "pending", "to": "cancelled", "id": "toCancelled", "label": "pembeli batal"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "Service selalu membuat booking baru dengan `StatusPending`, dan kursinya ditahan sampai `ExpiresAt`."},
    {"nodes": ["pending", "paid"], "edges": ["toPaid"], "text": "Saat webhook `succeeded` datang, `CanMove(pending, paid)` bernilai true, jadi booking menjadi `paid`."},
    {"nodes": ["pending", "expired"], "edges": ["toExpired"], "text": "Kalau `ExpiresAt` sudah lewat, worker mengubahnya menjadi `expired` dan melepas kursinya."},
    {"nodes": ["pending", "cancelled"], "edges": ["toCancelled"], "text": "Selama masih `pending`, pemiliknya boleh membatalkan, dan kursinya juga dilepas."},
    {"nodes": ["paid", "expired", "cancelled"], "text": "Ketiga status ini tidak ada di `bookingFlow`, jadi `CanMove` selalu false: membatalkan booking `paid` dijawab `ErrInvalidTransition`."},
    {"nodes": ["expired"], "text": "Uang yang datang setelah booking `expired` tidak membuatnya `paid`: pembayarannya ditandai `refund_needed`."}
  ]
}
```

Hasil asli: `{"seats":[5,5]}` dijawab `400` dengan `"fields":{"seats":"unique"}`, dan `{"seats":[]}` dengan `"fields":{"seats":"min=1"}` (langkah 11). Membatalkan booking 12 untuk kedua kalinya dijawab `409` `{"error":{"code":"invalid_transition",...}}` (langkah 22). `CanMove` diuji dengan test tabel di [model/booking_test.go](#booking-project--internal-model-booking-test-go).

**Di slide:** dibuat di langkah 5 (`Booking` dengan `Quantity`, `ErrSoldOut`), `Seat`, `Seats`, `ErrSeatTaken`, dan `ErrInvalidSeat` di langkah 10, `BookingInput` dengan banyak kursi di langkah 11, `Status` dan `ExpiresAt` di langkah 12, `StatusExpired` di langkah 13, `bookingFlow` dan `CanMove` di langkah 21, `StatusCancelled` dan `ErrInvalidTransition` di langkah 22, `UserID` di langkah 25 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package model

import (
	"errors"
	"slices"
	"time"
)

// Status booking
const (
	StatusPending   = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
	StatusPaid      = "paid"
	StatusExpired   = "expired"   // tidak dibayar tepat waktu; kursinya sudah dilepas
	StatusCancelled = "cancelled" // dibatalkan pembeli; kursinya sudah dilepas
)

// bookingFlow: ke status mana booking boleh pindah dari setiap status (state machine).
// paid, expired, dan cancelled adalah status akhir: tidak bisa pindah ke mana pun.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
}

// CanMove: bolehkah booking pindah dari status from ke status to?
func CanMove(from, to string) bool {
	return slices.Contains(bookingFlow[from], to)
}

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	UserID    *int64     `json:"user_id"`        // pemilik booking; nil untuk booking lama
	Quantity  int        `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int      `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
	Status    string     `json:"status"`
	ExpiresAt *time.Time `json:"expires_at"` // batas waktu bayar; nil untuk booking lama
	CreatedAt time.Time  `json:"created_at"`
}

// Seat: satu kursi yang sudah dipesan
type Seat struct {
	ID        int64
	EventID   int64
	SeatNo    int
	BookingID int64
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	// 1 sampai 10 kursi, tidak boleh ada nomor yang sama, setiap nomor > 0
	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
	// ErrInvalidTransition: perpindahan status yang tidak ada di bookingFlow, misalnya paid -> cancelled
	ErrInvalidTransition = errors.New("status change not allowed")
)
```
