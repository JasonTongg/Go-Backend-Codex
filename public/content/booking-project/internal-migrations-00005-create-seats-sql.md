**Kegunaan:** membuat tabel `seats`: satu baris = satu kursi bernomor yang sudah dipesan. Tabel ini memastikan satu kursi tidak pernah terjual dua kali.

- `UNIQUE (event_id, seat_no)`: PostgreSQL menolak baris kedua dengan pasangan event dan nomor kursi yang sama. Aturan ini dijaga database, jadi tetap benar walaupun puluhan request datang bersamaan.
- GORM mengubah penolakan ini (kode `23505`) menjadi `gorm.ErrDuplicatedKey`, lalu [repository/booking.go](#booking-project--internal-repository-booking-go) menjawabnya `ErrSeatTaken` (409). Semua kursi satu booking disimpan dalam satu `INSERT`, jadi satu kursi bentrok membuat seluruh transaksi ROLLBACK.
- Saat booking `expired` atau `cancelled`, barisnya di sini dihapus, jadi nomor kursi itu bisa dipesan lagi.
- `ON DELETE CASCADE`: kalau booking-nya dihapus, kursinya ikut terhapus.
- Batas nomor kursi (1 sampai `quota`) tidak dicek di sini, tapi di `WHERE ... ? <= quota` saat booking.
- Nama constraint ditulis sendiri (`seats_event_id_seat_no_key`), supaya mudah dikenali di pesan error.

Hasil asli di langkah 10: 50 orang memesan kursi 12 bersamaan, hasilnya `1 201` dan `49 409`, lalu `GET /events/20/seats` menjawab `{"event_id":20,"taken":[7,12]}`.

Lihat [Constraint, Index & Fulltext](#postgresql--constraint-index).

**Di slide:** dibuat di langkah 10 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
-- satu baris = satu kursi yang sudah dipesan
CREATE TABLE seats (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT  NOT NULL REFERENCES events (id),
    seat_no    INTEGER NOT NULL,
    booking_id BIGINT  NOT NULL REFERENCES bookings (id) ON DELETE CASCADE,
    -- satu kursi di satu event hanya boleh muncul sekali
    CONSTRAINT seats_event_id_seat_no_key UNIQUE (event_id, seat_no)
);

-- +goose Down
DROP TABLE seats;
```
