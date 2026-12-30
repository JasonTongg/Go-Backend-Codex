**Kegunaan:** membuat tabel `users` untuk akun yang bisa register dan login, lalu memberi setiap booking pemilik (`bookings.user_id`).

- `email ... UNIQUE`: database menolak dua akun dengan email yang sama. [repository/user.go](#booking-project--internal-repository-user-go) mengubah penolakan ini menjadi `model.ErrEmailTaken`, dijawab `409 email_taken`.
- `password_hash`: yang disimpan hanya hash bcrypt, tidak pernah password aslinya.
- `bookings.user_id` boleh `NULL`, untuk booking lama yang dibuat sebelum ada login. Karena itu `UserID` di [model/booking.go](#booking-project--internal-model-booking-go) berupa pointer.
- `Down` berjalan terbalik: kolom `user_id` dihapus dulu (kolom itu menunjuk ke `users`), baru tabel `users`.
- Kolom `role` belum ada di sini. Kolom itu ditambah `00012`.

Hasil asli di langkah 20: register `budi@example.com` kedua kali dijawab `409` `{"error":{"code":"email_taken",...}}`, dan user berikutnya mendapat id 3, bukan 2: `INSERT` yang ditolak UNIQUE tetap memakai satu nomor dari `BIGSERIAL`.

**Di slide:** dibuat di langkah 20 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- pemilik booking; NULL untuk booking lama yang dibuat sebelum ada login
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
DROP TABLE users;
```
