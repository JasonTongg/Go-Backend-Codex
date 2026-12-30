**Kegunaan:** membatasi isi kolom `status` di `bookings` dan `payments` dengan **CHECK constraint**. Status salah ketik atau status yang tidak dikenal ditolak database, dari mana pun datangnya.

- Daftarnya harus sama dengan konstanta di [model/booking.go](#booking-project--internal-model-booking-go) (`StatusPending`, ...) dan [model/payment.go](#booking-project--internal-model-payment-go) (`PaymentPending`, ...).
- Menambah status baru nanti berarti dua perubahan: konstanta di Go, dan migration baru yang mengganti constraint ini.
- CHECK hanya menjaga **nama** status. Perpindahan yang boleh (misalnya `paid` tidak boleh menjadi `cancelled`) dijaga `CanMove` dan `CanMovePayment` di Go.
- `Down` menghapus kedua constraint dengan urutan terbalik.

Hasil asli di langkah 18: dari `psql`, `UPDATE bookings SET status = 'refunded' WHERE id = 10;` ditolak dengan `violates check constraint "bookings_status_check"`.

**Di slide:** dibuat di langkah 18 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
-- penjaga terakhir: status hanya boleh salah satu dari daftar ini
ALTER TABLE bookings
    ADD CONSTRAINT bookings_status_check CHECK (status IN ('pending', 'paid', 'expired', 'cancelled'));
ALTER TABLE payments
    ADD CONSTRAINT payments_status_check CHECK (status IN ('pending', 'succeeded', 'failed', 'refund_needed'));

-- +goose Down
ALTER TABLE payments DROP CONSTRAINT payments_status_check;
ALTER TABLE bookings DROP CONSTRAINT bookings_status_check;
```
