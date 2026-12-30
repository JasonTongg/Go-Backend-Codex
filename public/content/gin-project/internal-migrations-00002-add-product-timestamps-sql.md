**Kegunaan:** menambah kolom `created_at` dan `updated_at` ke tabel `products` yang sudah ada, tanpa menghapus datanya. Dengan dua kolom ini kita tahu kapan sebuah produk dibuat dan terakhir diubah.

- File baru, bukan mengubah `00001`: database yang sudah menjalankan `00001` tidak akan menjalankannya lagi, jadi perubahan di sana tidak pernah sampai.
- `DEFAULT now()`: baris lama langsung terisi waktu saat migration ini jalan, baris baru terisi waktu saat dibuat.
- `TIMESTAMPTZ`: waktu lengkap dengan zona waktunya.
- Saat `Update`, GORM ikut mengubah `updated_at`, dan `RETURNING` di `repository/gorm.go` membawa nilai terbarunya kembali ke struct.

Hasil asli: `migrate: OK    up 00002_add_product_timestamps.sql (4.23ms)`. Hanya file `00002` yang jalan, karena `00001` sudah tercatat.

**Di slide:** dibuat di langkah 11 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```sql
-- +goose Up
ALTER TABLE products
    ADD COLUMN created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT now();

-- +goose Down
ALTER TABLE products
    DROP COLUMN created_at,
    DROP COLUMN updated_at;
```
