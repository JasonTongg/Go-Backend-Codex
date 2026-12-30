**Kegunaan:** memberi setiap booking `status` dan `expires_at` (batas waktu bayar). Booking baru mulai sebagai `pending`: kursinya ditahan sampai `expires_at`, lalu dilepas worker kalau tidak dibayar.

- Trik dua baris pertama: kolom baru diisi `'paid'` untuk semua booking yang **sudah ada** (dibuat sebelum ada fitur bayar, jadi dianggap lunas). Baru setelah itu nilai bawaannya diganti `'pending'` untuk booking **baru**.
- `expires_at` boleh `NULL`, untuk booking lama yang tidak punya batas waktu. Karena itu `ExpiresAt` di [model/booking.go](#booking-project--internal-model-booking-go) berupa pointer (`*time.Time`).
- Isi `status` belum dibatasi di sini. Daftar status yang boleh baru dijaga database di `00009`.
- `Down` menghapus kedua kolom dengan urutan terbalik.

Hasil asli di langkah 12: database lama berisi 825 booking. Setelah migration, semuanya `paid` dan tidak ada satu pun yang punya `expires_at` (`paid | 825 | 0`).

**Di slide:** dibuat di langkah 12 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
-- booking lama (dibuat sebelum ada hold) dianggap sudah lunas
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- booking baru mulai sebagai pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- batas waktu bayar; NULL untuk booking lama
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
```
