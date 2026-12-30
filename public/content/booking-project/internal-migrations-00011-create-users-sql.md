**Kegunaan:** membuat tabel `users` untuk akun yang bisa register dan login.

- `email ... UNIQUE`: database menolak dua akun dengan email yang sama. [repository/user.go](#booking-project--internal-repository-user-go) mengubah penolakan ini menjadi `model.ErrEmailTaken`, dijawab `409 email_taken`.
- `password_hash`: yang disimpan hanya hash bcrypt, tidak pernah password aslinya.
- Booking belum punya pemilik di sini. Kolom `bookings.user_id` ditambah `00012`, dan kolom `role` ditambah `00013`.

Hasil asli di langkah 24: register `Budi@Example.com` (email budi dengan huruf besar) dijawab `409` `{"error":{"code":"email_taken","message":"email is already registered"}}`, dan user berikutnya (ani) mendapat id 3, bukan 2: `INSERT` yang ditolak UNIQUE tetap memakai satu nomor dari `BIGSERIAL`.

**Di slide:** dibuat di langkah 24 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```
