Bagian dasar bab ini **sama persis** dengan MySQL (lihat bab MySQL 8):

- konsep relasi: one-to-one, one-to-many, many-to-many
- jenis-jenis join
- jebakan menaruh syarat di `ON` vs `WHERE` saat memakai `LEFT JOIN`

Jadi bab ini hanya merangkum cara tulisnya, plus pola desain tabel dari studi kasus. Fitur tambahan PostgreSQL untuk relasi dan join dibahas di bab 16 (Fitur Khusus PostgreSQL):

- `FULL OUTER JOIN`: ambil semua baris dari dua tabel
- `LATERAL`: jalankan subquery untuk setiap baris
- array sebagai pengganti tabel penghubung untuk data sederhana

## Relasi

Dasarnya sama dengan MySQL. Baca di [MySQL bab 8, Relasi, Join & Desain Tabel](#mysql--relasi-join), bagian *Jenis relasi*.

Yang berbeda di PostgreSQL:

- **Cara tulis tabelnya:** id memakai `GENERATED ALWAYS AS IDENTITY` (bukan `AUTO_INCREMENT`), dan FK bisa ditulis langsung di baris kolom dengan `REFERENCES`.
- **PostgreSQL tidak membuat index untuk foreign key secara otomatis.** Di MySQL, index ini dibuat otomatis. Di PostgreSQL, kita **wajib membuatnya sendiri**, seperti `idx_products_category` di bawah.
- **Index kolom kedua di tabel penghubung.** Primary key `(user_id, product_id)` sudah otomatis punya index. Index itu bisa dipakai untuk mencari berdasarkan `user_id` (kolom pertama), tapi tidak untuk `product_id` (kolom kedua). Jadi buat index sendiri untuk `product_id`, yaitu `idx_ulp_product`.

```sql
-- one-to-many: satu kategori punya banyak produk
CREATE TABLE products (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES categories (id),   -- tiap produk menunjuk ke satu kategori
    name        TEXT NOT NULL
);
CREATE INDEX idx_products_category ON products (category_id);   -- index FK, WAJIB dibuat sendiri

-- many-to-many: user bisa suka banyak produk, dan sebaliknya
CREATE TABLE user_like_product (
    user_id    BIGINT NOT NULL REFERENCES users (id),
    product_id BIGINT NOT NULL REFERENCES products (id),
    PRIMARY KEY (user_id, product_id)   -- pasangan user + produk tidak boleh dobel
);
CREATE INDEX idx_ulp_product ON user_like_product (product_id);  -- PK sudah meng-index user_id di depan
```

## Join

Sama dengan MySQL. Baca di [MySQL bab 8, Relasi, Join & Desain Tabel](#mysql--relasi-join), bagian *Jenis `JOIN`*.

## Pola desain dari studi kasus

Dasarnya sama dengan MySQL. Baca di [MySQL bab 8, Relasi, Join & Desain Tabel](#mysql--relasi-join), bagian *Pola desain tabel dari studi kasus*.

Yang berbeda di PostgreSQL:

- **Nama tanpa tanda kutip otomatis jadi huruf kecil.** Nama tabel `CategoriesTranslations` berubah jadi `categoriestranslations`, yang susah dibaca. Biasakan memakai `snake_case`: `category_translations`.
- **Perbandingan teks peka huruf besar-kecil.** `t.language = 'id_id'` **tidak** cocok dengan data `'id_ID'`.
- **Foreign key juga peka huruf besar-kecil.** Kalau tabel induk berisi `'food'`, insert dengan nilai `'FOOD'` ditolak oleh FK.
