**Kegunaan:** menambah kolom `role` ke tabel `users`: `customer` (pembeli biasa) atau `admin`. Hanya admin yang boleh menambah, mengubah, dan menghapus produk, serta mengunggah gambar.

- `DEFAULT 'customer'`: user lama dan semua user baru otomatis menjadi pembeli biasa. Tidak ada cara menjadi admin lewat API.
- `CHECK (role IN ('customer', 'admin'))`: nilai lain ditolak database. Hasil asli saat mencoba `superadmin`: `new row for relation "users" violates check constraint "users_role_check"`.
- Admin pertama dibuat langsung di database, misalnya `UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';`. Setelah itu user tersebut login lagi, supaya token barunya membawa role `admin`.

**Di slide:** dibuat di langkah 33 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```sql
-- +goose Up
ALTER TABLE users
    ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'customer'
    CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```
