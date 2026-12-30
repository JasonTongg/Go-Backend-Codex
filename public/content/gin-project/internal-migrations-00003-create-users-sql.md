**Kegunaan:** membuat tabel `users` untuk akun yang bisa register dan login.

- `email ... UNIQUE`: database menolak dua akun dengan email yang sama. `repository/user.go` mengubah penolakan ini menjadi `model.ErrEmailTaken`, lalu `AuthService` menjawab 409 `email_taken`.
- `password_hash TEXT`: yang disimpan hanya hash bcrypt, tidak pernah password aslinya.
- Kolom `role` belum ada di sini. Kolom itu ditambah file `00004`.

Hasil asli: `migrate: OK    up 00003_create_users.sql (46.74ms)`.

**Di slide:** dibuat di langkah 29 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```
