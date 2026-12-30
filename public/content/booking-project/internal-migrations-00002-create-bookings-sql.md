**Kegunaan:** menambah kolom `sold` (tiket yang sudah dipesan) di tabel `events`, dan membuat tabel `bookings`: satu baris = satu pesanan.

- `sold ... DEFAULT 0`: event yang sudah ada otomatis mulai dari 0. Kolom `NOT NULL` tanpa `DEFAULT` tidak bisa ditambahkan ke tabel yang sudah berisi.
- `REFERENCES events (id)` adalah **foreign key**: booking hanya bisa menunjuk event yang benar-benar ada.
- `created_at ... DEFAULT now()`: waktunya diisi database.
- Kolom `sold` inilah yang diperebutkan saat banyak orang memesan bersamaan. Sekarang [repository/booking.go](#booking-project--internal-repository-booking-go) menambahnya dengan satu `UPDATE ... WHERE sold + ? <= quota`, jadi mengecek dan menambah terjadi dalam satu perintah.
- `Down` berjalan terbalik: tabel `bookings` dihapus dulu, baru kolom `sold`.

Hasil asli di langkah 5, sebelum ada transaksi: 100 request bersamaan untuk event berkuota 10 semuanya mendapat `201`, dan database berisi 100 booking dengan `sold` hanya `2`. Tabel ini benar; kode yang membaca lalu menulis `sold` yang salah, dan itu diperbaiki di langkah 6 dan 7.

**Di slide:** dibuat di langkah 5 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0;

CREATE TABLE bookings (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT      NOT NULL REFERENCES events (id),
    quantity   INTEGER     NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE bookings;
ALTER TABLE events DROP COLUMN sold;
```
