```go
package model

import "testing"

// Tabel berisi semua kasus penting; satu baris = satu kasus
func TestCanMove(t *testing.T) {
	tests := []struct {
		from, to string
		want     bool
	}{
		{StatusPending, StatusPaid, true},
		{StatusPending, StatusExpired, true},
		{StatusPending, StatusCancelled, true},
		{StatusPaid, StatusCancelled, false}, // sudah lunas tidak bisa dibatalkan
		{StatusExpired, StatusPaid, false},   // pembayaran terlambat
		{StatusCancelled, StatusPending, false},
	}
	for _, tt := range tests {
		if got := CanMove(tt.from, tt.to); got != tt.want {
			t.Errorf("CanMove(%q, %q) = %v, want %v", tt.from, tt.to, got, tt.want)
		}
	}
}
```

**Kegunaan:** unit test untuk `CanMove`, aturan perpindahan status booking di [model/booking.go](#booking-project--internal-model-booking-go). Kalau suatu hari ada yang mengubah `bookingFlow` dan tanpa sadar mengizinkan booking `expired` menjadi `paid`, test ini langsung gagal.

Pola **table-driven test**: setiap baris di `tests` adalah satu kasus, lalu satu `for` memeriksa semuanya. Menambah kasus cukup menambah satu baris.

| Dari | Ke | Hasil | Kenapa |
|---|---|---|---|
| `pending` | `paid` | boleh | pembayaran berhasil tepat waktu |
| `pending` | `expired` | boleh | worker melepas kursi yang tidak dibayar |
| `pending` | `cancelled` | boleh | pembeli membatalkan |
| `paid` | `cancelled` | tidak | sudah lunas tidak bisa dibatalkan |
| `expired` | `paid` | tidak | uang datang terlambat, kursinya mungkin sudah milik orang lain |
| `cancelled` | `pending` | tidak | booking yang sudah selesai tidak hidup lagi |

- Baris `expired` → `paid` menjaga bug dari langkah 20: booking menjadi `paid` **tanpa kursi** karena webhook datang setelah batas waktu.
- `t.Errorf`, bukan `t.Fatalf`: kalau satu baris salah, baris lain tetap diperiksa, jadi semua kasus yang rusak terlihat sekaligus.
- Pesan gagal memakai format `CanMove(%q, %q) = %v, want %v`, jadi langsung terlihat kasus mana yang rusak.
- Test ini tidak butuh database atau apa pun selain Go, jadi selesai dalam milidetik.

Hasil asli di slide (langkah 37), `go test ./... -count=1` tanpa database:

```text
ok  	booking/internal/model	0.003s
```

Lihat [Testing Dasar](#dasar-go--testing).

**Di slide:** dibuat di langkah 37, untuk state machine dari langkah 21 dan 22 ([API Booking Tiket: Dari Nol](#booking--slides)).
