**Kegunaan:** membuat tabel `products`. Ini file migration pertama: goose menjalankannya sekali saat server start pertama kali, lalu mencatatnya di tabel `goose_db_version` supaya tidak dijalankan lagi.

- `-- +goose Up`: SQL untuk menjalankan perubahan. `-- +goose Down`: SQL untuk membatalkannya lagi.
- `BIGSERIAL PRIMARY KEY`: id diisi otomatis 1, 2, 3, dan seterusnya.
- `CHECK (price > 0)`: database sendiri ikut menolak harga nol atau minus, walaupun ada kode yang lupa mengecek.
- File yang sudah pernah jalan tidak diubah lagi. Perubahan berikutnya selalu file baru dengan nomor lebih besar, seperti `00002` dan `00005` untuk tabel ini.

Hasil asli saat server pertama kali start dengan database kosong: `migrate: OK    up 00001_create_products.sql (6.2ms)`. Saat restart, tidak ada baris `migrate:` lagi, karena file ini sudah tercatat.

**Di slide:** dibuat di langkah 10, menggantikan `AutoMigrate` dari langkah 9 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```sql
-- +goose Up
CREATE TABLE products (
    id    BIGSERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    price BIGINT NOT NULL CHECK (price > 0)
);

-- +goose Down
DROP TABLE products;
```
