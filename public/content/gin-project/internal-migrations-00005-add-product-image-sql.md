**Kegunaan:** menambah kolom `image_url` ke tabel `products`: alamat gambar produk, misalnya `/uploads/ca52c431b0b14400.png`. Kolom ini diisi lewat `POST /products/:id/image`.

- `NOT NULL DEFAULT ''`: produk tanpa gambar berisi teks kosong, bukan `NULL`, jadi struct Go cukup memakai `string`. Field `ImageURL` di `model/product.go` punya `omitempty`, jadi produk tanpa gambar tidak mengirim `image_url` sama sekali.
- Bentuk data `Product` berubah, karena itu key cache di `service/product.go` naik dari `v1` ke `toko:product:v2:<id>`: isi cache lama (tanpa `image_url`) tidak dibaca lagi.

Hasil asli: `migrate: OK    up 00005_add_product_image.sql (15.46ms)`.

**Di slide:** dibuat di langkah 42 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```sql
-- +goose Up
ALTER TABLE products ADD COLUMN image_url TEXT NOT NULL DEFAULT '';

-- +goose Down
ALTER TABLE products DROP COLUMN image_url;
```
