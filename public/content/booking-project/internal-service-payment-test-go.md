```go
package service

import (
	"context"
	"errors"
	"testing"
	"time"

	"booking/internal/model"
	"booking/internal/repository"
)

// Repository palsu di memori: tes service jadi cepat dan tidak butuh database.
// Interface-nya di-embed, jadi kita cukup menulis method yang dipakai Pay;
// method lain yang tidak ditulis akan panic kalau terpanggil (tanda tesnya salah).
type fakeBookings struct {
	repository.BookingRepository
	rows map[int64]model.Booking
}

func (f *fakeBookings) Get(_ context.Context, id int64) (model.Booking, error) {
	b, ok := f.rows[id]
	if !ok {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

type fakeEvents struct {
	repository.EventRepository
}

func (f *fakeEvents) Get(_ context.Context, id int64) (model.Event, error) {
	return model.Event{ID: id, Price: 150000}, nil
}

type fakePayments struct {
	repository.PaymentRepository
	byKey map[string]model.Payment
}

func (f *fakePayments) FindByKey(_ context.Context, key string) (model.Payment, bool, error) {
	p, ok := f.byKey[key]
	return p, ok, nil
}

func (f *fakePayments) CreateWithKey(_ context.Context, key string, p *model.Payment) (bool, error) {
	p.ID = int64(len(f.byKey) + 1)
	f.byKey[key] = *p
	return false, nil
}

func TestPay(t *testing.T) {
	ani, budi := int64(1), int64(2)
	later, earlier := time.Now().Add(5*time.Minute), time.Now().Add(-time.Minute)
	bookings := &fakeBookings{rows: map[int64]model.Booking{
		10: {ID: 10, EventID: 1, UserID: &ani, Quantity: 2, Status: model.StatusPending, ExpiresAt: &later},
		11: {ID: 11, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPending, ExpiresAt: &earlier},
		12: {ID: 12, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPaid, ExpiresAt: &later},
	}}
	svc := NewPaymentService(bookings, &fakeEvents{}, &fakePayments{byKey: map[string]model.Payment{}})
	ctx := context.Background()

	// urutan baris penting: baris "same key again" memakai key dari baris pertama
	tests := []struct {
		name         string
		user         int64
		key          string
		booking      int64
		wantErr      error
		wantReplayed bool
	}{
		{"owner pays", ani, "key-1", 10, nil, false},
		{"same key again", ani, "key-1", 10, nil, true},
		{"same key, other booking", ani, "key-1", 12, model.ErrKeyReused, false},
		{"not the owner", budi, "key-2", 10, model.ErrNotFound, false},
		{"hold expired", ani, "key-3", 11, model.ErrNotPayable, false},
		{"already paid", ani, "key-4", 12, model.ErrNotPayable, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			p, replayed, err := svc.Pay(ctx, tt.user, tt.key, tt.booking)
			if !errors.Is(err, tt.wantErr) {
				t.Fatalf("err = %v, want %v", err, tt.wantErr)
			}
			if replayed != tt.wantReplayed {
				t.Errorf("replayed = %v, want %v", replayed, tt.wantReplayed)
			}
			if err == nil && p.Amount != 300000 { // 2 kursi x 150000
				t.Errorf("amount = %d, want 300000", p.Amount)
			}
		})
	}
}
```

**Kegunaan:** unit test untuk `PaymentService.Pay` di [service/payment.go](#booking-project--internal-service-payment-go), **tanpa database**: aturan pemilik, batas waktu, status, dan `Idempotency-Key` dicek dalam milidetik dengan repository palsu di memori.

Repository palsu memakai **embedding interface**: `fakeBookings` berisi `repository.BookingRepository` (bernilai nil), jadi otomatis memenuhi interface itu. Cukup tulis method yang benar-benar dipakai `Pay`:

| Palsu | Method yang ditulis | Isinya |
|---|---|---|
| `fakeBookings` | `Get` | booking dari map `rows`, atau `ErrNotFound` |
| `fakeEvents` | `Get` | event apa pun dengan harga 150000 |
| `fakePayments` | `FindByKey`, `CreateWithKey` | map `byKey`; pembayaran baru mendapat id berurutan |

- Method lain yang tidak ditulis akan panic kalau terpanggil, karena interface di dalamnya nil. Itu tanda test perlu diperbarui karena `Pay` berubah.
- Trik ini bisa dipakai karena `NewPaymentService` meminta **interface** repository, bukan struct GORM.

Datanya: booking 10 masih bisa dibayar (2 kursi, batas waktu 5 menit lagi), booking 11 sudah lewat batas waktu, booking 12 sudah `paid`. Ketiganya milik `ani` (user 1).

| Kasus | User | Key | Booking | Harus |
|---|---|---|---|---|
| `owner pays` | `ani` | `key-1` | 10 | berhasil, `amount` 300000 (2 kursi x 150000) |
| `same key again` | `ani` | `key-1` | 10 | hasil pertama dikirim ulang, `replayed = true` |
| `same key, other booking` | `ani` | `key-1` | 12 | `ErrKeyReused` |
| `not the owner` | `budi` | `key-2` | 10 | `ErrNotFound`, bukan 403, supaya orang lain tidak tahu booking itu ada |
| `hold expired` | `ani` | `key-3` | 11 | `ErrNotPayable` |
| `already paid` | `ani` | `key-4` | 12 | `ErrNotPayable` |

- Urutan baris penting: `same key again` dan `same key, other booking` memakai key yang disimpan baris pertama (tertulis di komentar).
- `t.Fatalf` kalau error-nya salah: pemeriksaan `replayed` dan `amount` setelahnya tidak ada artinya lagi. `amount` hanya dicek kalau tidak ada error.
- Yang **tidak** dibuktikan test ini: dua klik bersamaan dengan key yang sama tetap menghasilkan satu pembayaran. Itu dijaga database (tabel `idempotency_keys`), dan `fakePayments` tidak meniru perilaku itu.

Hasil asli di slide (langkah 28):

```text
=== RUN   TestPay
--- PASS: TestPay (0.00s)
    --- PASS: TestPay/owner_pays (0.00s)
    --- PASS: TestPay/same_key_again (0.00s)
    --- PASS: TestPay/same_key,_other_booking (0.00s)
    --- PASS: TestPay/not_the_owner (0.00s)
    --- PASS: TestPay/hold_expired (0.00s)
    --- PASS: TestPay/already_paid (0.00s)
PASS
```

Lalu pemeriksaan batas waktu di `Pay` dihapus. Integration test di langkah 27 tetap lulus, tapi test ini langsung menangkapnya, dengan nama kasus yang menjelaskan apa yang rusak:

```text
--- FAIL: TestPay (0.00s)
    --- FAIL: TestPay/hold_expired (0.00s)
        payment_test.go:84: err = <nil>, want booking cannot be paid
FAIL
```

Lihat [Binding Interface](#wire--binding-interface) dan [Testing Dasar](#dasar-go--testing).

**Di slide:** dibuat di langkah 28 ([API Booking Tiket: Dari Nol](#booking--slides)).
