**Kegunaan:** memberi setiap user `role`: `customer` (pembeli) atau `admin` (boleh membuat dan mengubah event).

- `NOT NULL DEFAULT 'customer'`: semua user yang sudah ada, dan semua user baru, menjadi `customer`. Tidak ada cara menjadi admin lewat API; admin dibuat langsung di database.
- `CONSTRAINT users_role_check CHECK (...)` ditulis di perintah `ADD COLUMN` yang sama: role selain `customer` dan `admin` ditolak database.
- `Down` cukup menghapus kolomnya; constraint-nya ikut terhapus.

Hasil asli di langkah 27: setelah migration semua user menjadi `customer`. `UPDATE users SET role = 'superadmin' ...` dari `psql` ditolak dengan `violates check constraint "users_role_check"`. Budi dijadikan admin lewat `psql`, tapi `POST /events` dengan token lamanya tetap `403`: role disimpan di token, jadi baru berlaku setelah ia login lagi.

**Di slide:** dibuat di langkah 27 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
    CONSTRAINT users_role_check CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```
