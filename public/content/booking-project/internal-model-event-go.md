**Kegunaan:** bentuk data event, dan aturan untuk input dari client saat admin membuat atau mengubah event.

| Struct | Dipakai untuk | Tag penting |
|---|---|---|
| `Event` | baris tabel `events`, dan yang dikirim ke client | `json`, plus `gorm:"default:1"` di `Version` |
| `EventInput` | body `POST /events` | `binding:"required,max=100"`, `gte=0`, `gt=0,lte=100000` |
| `EventUpdate` | body `PUT /events/:id` | `EventInput` + `version` dengan `required,gt=0` |

- `EventInput` sengaja tidak punya `ID`, `Sold`, atau `Version`: client tidak boleh mengisinya sendiri. `sold` hanya diubah oleh booking.
- `Price` memakai `gte=0`, bukan `required`: untuk validator, angka 0 sama dengan "tidak diisi", jadi `required` akan menolak event gratis.
- `gorm:"default:1"` di `Version`: tanpa ini, GORM mengirim `0` (nilai kosong `int`) saat membuat event baru, bukan memakai `DEFAULT 1` dari tabel.
- `EventUpdate` berisi `EventInput` (**embedding**): field-nya ikut menjadi field `EventUpdate`, jadi JSON-nya tetap datar, ditambah `version` yang terakhir dibaca client.

| Error | Jawaban HTTP | Kapan |
|---|---|---|
| `ErrNotFound` | 404 `not_found` | event (atau booking, user) tidak ada; dipakai di semua lapisan |
| `ErrConflict` | 409 `version_conflict` | `version` yang dikirim sudah bukan versi terbaru |
| `ErrQuotaBelowSold` | 409 `quota_below_sold` | `quota` baru lebih kecil dari `sold` (CHECK `events_sold_check`) |

Hasil asli: `PUT` tanpa `version` dijawab `400` dengan `"fields":{"version":"required"}` (langkah 8). Menurunkan kuota event 18 di bawah tiket terjual dijawab `{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}` (langkah 9).

Lihat [Aturan Bawaan](#gin-validation--tag-bawaan) dan [Model & Tag](#gorm--model-tag).

**Di slide:** dibuat di langkah 2 (`Event`, `EventInput`, `ErrNotFound`), `Sold` ditambah di langkah 5, `Version`, `EventUpdate`, dan `ErrConflict` di langkah 8, `ErrQuotaBelowSold` di langkah 9 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package model

import (
	"errors"
	"time"
)

// Event: satu acara dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"`                    // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"`                    // jumlah tiket yang dijual
	Sold     int       `json:"sold"`                     // jumlah tiket yang sudah dipesan
	Version  int       `json:"version" gorm:"default:1"` // naik 1 setiap kali event diubah; event baru mulai dari 1
}

// EventInput: field yang boleh dikirim client, lengkap dengan aturannya
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

// EventUpdate: untuk PUT. Version = versi event yang terakhir dibaca client.
type EventUpdate struct {
	EventInput
	Version int `json:"version" binding:"required,gt=0"`
}

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("changed by someone else")
	// ErrQuotaBelowSold: quota baru lebih kecil dari tiket yang sudah terjual
	ErrQuotaBelowSold = errors.New("quota is below tickets sold")
)
```
