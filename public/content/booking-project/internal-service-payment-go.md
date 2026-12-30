**Kegunaan:** aturan membayar booking: siapa yang boleh membayar, booking mana yang masih bisa dibayar, berapa totalnya, dan memastikan klik ganda atau retry dengan `Idempotency-Key` yang sama tidak membuat pembayaran kedua. Hasil pembayarannya datang belakangan dari payment gateway lewat webhook (`HandleWebhook`).

`Pay(ctx, userID, key, bookingID)`, urutannya:

1. Baca booking. Kalau bukan milik `userID` (atau booking lama tanpa pemilik), jawab `model.ErrNotFound` (404), sama seperti `BookingService.Get`: orang lain tidak boleh tahu booking itu ada.
2. Key pernah dipakai (`FindByKey`)? Kirim ulang pembayaran yang pertama, dengan `replayed = true`. Ini dicek **sebelum** status booking: retry yang datang setelah webhook mengubah booking menjadi `paid` tetap mendapat salinan jawaban pertama, bukan `409 not_payable`.
3. Booking harus masih bisa menjadi `paid` (`model.CanMove`) dan belum lewat `ExpiresAt`. Kalau tidak, `model.ErrNotPayable` (409).
4. Total = harga event × jumlah kursi. Harga **selalu** diambil dari database, tidak pernah dari request, karena client bisa saja mengirim harga palsu.
5. Simpan pembayaran berstatus `pending` bersama key-nya (`CreateWithKey`, satu transaksi). Kalau request lain dengan key yang sama menang lebih dulu, repository mengembalikan pembayaran milik request itu (`replayed = true`).

- `sameBooking`: satu key hanya untuk satu booking. Key yang sudah dipakai untuk booking lain dijawab `model.ErrKeyReused` (422 `idempotency_key_reused`), baik di nomor 2 maupun di nomor 5.
- Nomor 2 hanya jalan cepat. Yang benar-benar menjaga request yang datang **bersamaan** adalah `PRIMARY KEY` di tabel `idempotency_keys` dan index satu-pembayaran-aktif per booking, di [repository/payment.go](#booking-project--internal-repository-payment-go).
- `Pay` tidak mengubah booking menjadi `paid`. API kita tidak tahu apakah uangnya masuk; yang tahu payment gateway. `HandleWebhook` meneruskan isi webhook (yang tanda tangannya sudah dicek handler) ke `Confirm`, yang memilih `updated` atau `ignored` sesuai state machine.
- Service hanya bergantung pada tiga interface repository, jadi bisa dites tanpa database dengan repository palsu di memori: [service/payment_test.go](#booking-project--internal-service-payment-test-go).

Hasil asli di slide langkah 37, `go test` dengan `-v` tanpa database: keenam kasus lulus (`--- PASS: TestPay/owner_pays`, `same_key_again`, `same_key,_other_booking`, `not_the_owner`, `hold_expired`, `already_paid`). Kalau pemeriksaan `ExpiresAt` di nomor 3 dihapus, test-nya langsung gagal dengan `--- FAIL: TestPay/hold_expired` dan `payment_test.go:84: err = <nil>, want booking cannot be paid`.

Contoh dengan curl ada di [docs/curl.md](#booking-project--docs-curl-md).

**Di slide:** dibuat di langkah 16 (simulasi: uang dianggap langsung masuk, booking langsung `paid`), `Idempotency-Key` dengan `FindByKey`, `CreateWithKey`, dan `sameBooking` di langkah 17, pembayaran `pending` dan `HandleWebhook` di langkah 18, `model.CanMove` dan `WebhookResult` di langkah 21, lalu pemeriksaan pemilik di awal `Pay` di langkah 26 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package service

import (
	"context"
	"time"

	"booking/internal/model"
	"booking/internal/repository"
)

// PaymentService: membayar booking
type PaymentService struct {
	bookings repository.BookingRepository
	events   repository.EventRepository
	payments repository.PaymentRepository
}

func NewPaymentService(bookings repository.BookingRepository, events repository.EventRepository, payments repository.PaymentRepository) *PaymentService {
	return &PaymentService{bookings: bookings, events: events, payments: payments}
}

// Pay membuat pembayaran (status pending) satu kali untuk satu key. Request ulang dengan key yang sama
// mendapat pembayaran yang sama (replayed = true). Hasilnya datang nanti lewat webhook.
func (s *PaymentService) Pay(ctx context.Context, userID int64, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. hanya pemilik booking yang boleh membayarnya
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Payment{}, false, model.ErrNotFound
	}
	// 2. key ini pernah dipakai? kirim ulang hasil pertama
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 3. booking harus masih bisa menjadi paid, dan belum lewat batas waktu
	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 4. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 5. pembayaran menunggu kabar dari payment gateway; key dan pembayaran disimpan bersama
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentPending}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: satu key hanya untuk satu booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}

// HandleWebhook mencatat hasil pembayaran yang dikirim payment gateway
func (s *PaymentService) HandleWebhook(ctx context.Context, ev model.WebhookEvent) (model.WebhookResult, error) {
	return s.payments.Confirm(ctx, ev.PaymentID, ev.Status)
}
```
