Bagian dasar bab ini **sama persis** dengan MySQL (lihat bab MySQL 8):

- konsep relasi: one-to-one, one-to-many, many-to-many
- jenis-jenis join
- jebakan menaruh syarat di `ON` vs `WHERE` saat memakai `LEFT JOIN`

Jadi bab ini hanya merangkum cara tulisnya, lalu fokus ke fitur tambahan PostgreSQL:

- `FULL OUTER JOIN`: ambil semua baris dari dua tabel
- `LATERAL`: jalankan subquery untuk setiap baris
- array sebagai pengganti tabel penghubung untuk data sederhana

## Relasi

Tiga jenis relasi, dengan contoh tabelnya:

```sql
-- one-to-many: satu kategori punya banyak produk
CREATE TABLE products (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES categories (id),   -- tiap produk menunjuk ke satu kategori
    name        TEXT NOT NULL
);
CREATE INDEX idx_products_category ON products (category_id);   -- index FK, WAJIB dibuat sendiri

-- one-to-one: satu customer punya satu wallet
CREATE TABLE wallets (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- UNIQUE: satu customer tidak boleh punya dua wallet
    customer_id BIGINT NOT NULL UNIQUE REFERENCES customers (id),
    balance     NUMERIC(15,2) NOT NULL DEFAULT 0 CHECK (balance >= 0)
);

-- many-to-many: user bisa suka banyak produk, dan sebaliknya
CREATE TABLE user_like_product (
    user_id    BIGINT NOT NULL REFERENCES users (id),
    product_id BIGINT NOT NULL REFERENCES products (id),
    PRIMARY KEY (user_id, product_id)   -- pasangan user + produk tidak boleh dobel
);
CREATE INDEX idx_ulp_product ON user_like_product (product_id);  -- PK sudah meng-index user_id di depan
```

- **One-to-many:** satu kategori punya banyak produk. Produk menyimpan `category_id`.
- **One-to-one:** satu customer punya satu wallet. `UNIQUE` di `customer_id` memastikan satu customer tidak punya dua wallet.
- **Many-to-many:** satu user bisa menyukai banyak produk, dan satu produk bisa disukai banyak user. Hubungannya disimpan di tabel penghubung `user_like_product`.

**Jebakan (beda dengan MySQL):** PostgreSQL tidak membuat index untuk foreign key secara otomatis. Karena itu `idx_products_category` di contoh **wajib dibuat sendiri**.

Di tabel penghubung, primary key `(user_id, product_id)` sudah otomatis punya index. Index itu bisa dipakai untuk mencari berdasarkan `user_id` (kolom pertama). Tapi untuk mencari berdasarkan `product_id` (kolom kedua), perlu index sendiri, yaitu `idx_ulp_product`.

## Join

Cara menulis join sama seperti MySQL. Ringkasan pola yang sering dipakai:

```sql
-- tampilkan payment beserta nama merchant-nya
SELECT p.reference, p.amount, m.name AS merchant
FROM payments p
JOIN merchants m ON m.id = p.merchant_id;

-- semua merchant termasuk yang belum punya payment
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id;

-- filter tabel kanan di ON supaya LEFT JOIN tidak berubah jadi INNER JOIN
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'
GROUP BY u.id;

-- anti-join: customer yang belum pernah membayar
SELECT c.* FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;   -- sisakan yang tidak punya pasangan payment

-- USING, CROSS JOIN, self join: sama dengan MySQL
SELECT * FROM order_details JOIN order_items_log USING (order_id);  -- kedua tabel punya kolom order_id
SELECT s.name, c.name FROM sizes s CROSS JOIN colors c;   -- semua kombinasi ukuran x warna
-- self join: tiap karyawan beserta nama manajernya
SELECT e.name, m.name AS manager FROM employees e LEFT JOIN employees m ON m.id = e.manager_id;
```

Penjelasan setiap pola:

- **`JOIN`** (inner join): hanya baris yang punya pasangan di kedua tabel.
- **`LEFT JOIN`**: semua baris dari tabel kiri, walaupun tidak punya pasangan. Contohnya merchant yang belum punya payment tetap muncul dengan total 0.
- **Syarat tabel kanan di `ON`:** kalau `o.status = 'PAID'` ditaruh di `WHERE`, user yang tidak punya order PAID akan hilang dari hasil, dan `LEFT JOIN` jadi sama saja dengan `INNER JOIN`. Taruh di `ON` supaya semua user tetap muncul.
- **Anti-join:** cari yang **tidak** punya pasangan. Contohnya customer yang belum pernah membayar: `LEFT JOIN`, lalu ambil yang sisi kanannya NULL.
- **`USING (order_id)`**: singkatan untuk `ON a.order_id = b.order_id`, kalau nama kolomnya sama di kedua tabel.
- **`CROSS JOIN`**: semua kombinasi. Contoh: 3 ukuran × 4 warna = 12 baris.
- **Self join:** tabel di-join dengan dirinya sendiri. Contoh: karyawan dan manajernya ada di tabel yang sama.

## `FULL OUTER JOIN`

`FULL OUTER JOIN` menampilkan semua baris dari **kedua** tabel. Kalau sebuah baris tidak punya pasangan, kolom dari tabel satunya diisi NULL.

- **Di MySQL**, fitur ini tidak ada. Hasil yang sama harus dibuat dengan `LEFT JOIN UNION RIGHT JOIN`.
- **Di PostgreSQL**, tinggal tulis `FULL OUTER JOIN`.

Contoh nyata: membandingkan stok di sistem dengan hasil stock opname (hitung fisik di gudang). Ada produk yang hanya ada di sistem, ada yang hanya ditemukan saat opname, dan ada yang ada di keduanya tapi jumlahnya beda.

```sql
-- bandingkan stok sistem dengan hasil stock opname
SELECT COALESCE(s.product_id, o.product_id) AS product_id,
       s.stock AS stok_sistem,
       o.counted AS stok_fisik
FROM system_stock s
FULL OUTER JOIN opname o ON o.product_id = s.product_id   -- ambil produk dari kedua sisi, ada pasangan atau tidak
WHERE s.stock IS DISTINCT FROM o.counted;   -- hanya yang selisih (termasuk yang hanya ada di satu sisi)
```

- `COALESCE(s.product_id, o.product_id)`: ambil id produk dari sisi mana pun yang tidak NULL.
- `WHERE s.stock IS DISTINCT FROM o.counted`: tampilkan hanya yang selisih. Ini juga menangkap produk yang hanya ada di satu sisi, karena NULL dibanding angka dianggap "berbeda" (kalau pakai `<>` biasa, baris itu malah terlewat).

## `LATERAL`: subquery per baris

Masalah yang sering muncul: "ambil 3 payment terbesar untuk **setiap** merchant". `GROUP BY` tidak bisa melakukan ini, karena `GROUP BY` hanya memberi satu baris per kelompok.

`LATERAL` menyelesaikannya. Biasanya subquery di `FROM` tidak boleh memakai kolom dari tabel lain di query yang sama. Dengan `LATERAL`, subquery boleh memakai kolom dari tabel di sebelah kirinya. Cara kerjanya seperti loop: "untuk setiap merchant, jalankan query ini".

```sql
-- 3 payment terbesar untuk SETIAP merchant
SELECT m.name, top.reference, top.amount
FROM merchants m
CROSS JOIN LATERAL (   -- jalankan subquery ini untuk setiap merchant
    SELECT p.reference, p.amount
    FROM payments p
    WHERE p.merchant_id = m.id   -- pakai merchant dari baris luar
    ORDER BY p.amount DESC
    LIMIT 3   -- ambil 3 teratas saja
) AS top;

-- LEFT JOIN LATERAL ... ON true: merchant tanpa payment tetap tampil
SELECT m.name, last_p.created_at AS last_payment
FROM merchants m
LEFT JOIN LATERAL (   -- ambil waktu payment terakhir tiap merchant
    SELECT created_at FROM payments p
    WHERE p.merchant_id = m.id
    ORDER BY created_at DESC LIMIT 1
) last_p ON true;   -- tanpa syarat join tambahan
```

Cara baca contoh pertama:

1. Ambil setiap merchant `m`.
2. Untuk merchant itu, jalankan subquery: payment milik `m.id`, urut dari terbesar, ambil 3.
3. Gabungkan hasilnya.

Dua versi:

- **`CROSS JOIN LATERAL`**: merchant yang tidak punya payment **tidak muncul**.
- **`LEFT JOIN LATERAL ... ON true`**: merchant yang tidak punya payment **tetap muncul**, dengan nilai NULL. `ON true` artinya tidak ada syarat join tambahan, karena syaratnya sudah ada di dalam subquery.

Kalau ada index `payments (merchant_id, amount DESC)`, pola `LATERAL` + `LIMIT` ini sangat cepat untuk "top-N per kelompok". Untuk setiap merchant, database hanya membaca beberapa baris pertama di index.

MySQL 8.0.14+ juga mendukung `LATERAL`, tapi di PostgreSQL pola ini jauh lebih umum dipakai.

## Array sebagai alternatif tabel penghubung

Untuk data sederhana seperti tag produk ("promo", "pedas", "baru"), membuat tabel penghubung terasa berlebihan. PostgreSQL bisa menyimpan **array** (daftar nilai) langsung di satu kolom:

```sql
ALTER TABLE products ADD COLUMN tags TEXT[] NOT NULL DEFAULT '{}';   -- tambah kolom daftar tag, awalnya kosong

UPDATE products SET tags = ARRAY['promo', 'pedas'] WHERE id = 5;       -- isi tag produk 5
UPDATE products SET tags = array_append(tags, 'baru') WHERE id = 5;    -- tambah tag 'baru'
UPDATE products SET tags = array_remove(tags, 'promo') WHERE id = 5;   -- hapus tag 'promo'

SELECT * FROM products WHERE 'promo' = ANY(tags);        -- punya tag promo
SELECT * FROM products WHERE tags @> ARRAY['promo','pedas'];  -- punya SEMUA tag ini
SELECT * FROM products WHERE tags && ARRAY['promo','baru'];   -- punya SALAH SATU

CREATE INDEX idx_products_tags ON products USING gin (tags);  -- percepat pencarian @> dan &&

-- pecah array jadi baris
SELECT id, unnest(tags) AS tag FROM products;   -- satu baris per tag
-- hitung jumlah produk per tag
SELECT tag, COUNT(*) FROM products, unnest(tags) AS tag GROUP BY tag;
```

Penjelasan:

- `TEXT[]`: kolom berisi daftar teks. `'{}'` adalah array kosong.
- `array_append` / `array_remove`: tambah / hapus satu tag.
- `'promo' = ANY(tags)`: produk yang punya tag `promo`.
- `tags @> ARRAY[...]`: produk yang punya **semua** tag yang disebut (`@>` artinya "berisi").
- `tags && ARRAY[...]`: produk yang punya **salah satu** tag yang disebut (`&&` artinya "ada yang sama").
- Index GIN membuat pencarian dengan `@>` dan `&&` cepat.
- `unnest(tags)`: pecah array jadi baris, satu baris per tag. Berguna untuk menghitung berapa produk per tag.

**Kapan pakai array, kapan pakai tabel penghubung:**

| Pakai array | Pakai tabel penghubung |
| --- | --- |
| nilainya sederhana, tanpa data tambahan (tag, role) | relasinya punya data sendiri (`price_at_purchase`, `created_at`) |
| tidak butuh foreign key | butuh FK ke tabel lain |
| selalu dibaca bersama baris induknya | sering dicari dari arah sebaliknya |

**Jebakan:**

- Isi array tidak bisa diberi foreign key. Jadi database tidak bisa memastikan tag-nya valid.
- Nomor urut array di PostgreSQL dimulai dari **1**, bukan 0. Elemen pertama adalah `tags[1]`.

## Pola desain dari studi kasus

Pola-pola dari studi kasus di catatan MySQL berlaku sama di PostgreSQL:

- **Notifikasi:** untuk user tertentu, atau `user_id IS NULL` untuk semua user.
- **Tabel terjemahan:** untuk teks multi bahasa.
- **Snapshot harga:** harga saat beli disimpan di riwayat order, supaya tidak berubah kalau harga produk berubah.

Ada sedikit perbedaan cara tulis:

```sql
-- notifikasi yang belum dibaca eko, dengan NOT EXISTS
SELECT n.*
FROM notification n
WHERE (n.user_id = 'eko' OR n.user_id IS NULL)   -- notifikasi untuk eko atau untuk semua user
  AND NOT EXISTS (   -- yang belum tercatat sudah dibaca eko
      SELECT 1 FROM notification_read r
      WHERE r.notification_id = n.id AND r.user_id = 'eko'
  )
ORDER BY n.created_at DESC;

-- terjemahan: nama tabel CategoriesTranslations tanpa kutip otomatis menjadi categoriestranslations.
-- Biasakan snake_case: category_translations
-- nama kategori dalam bahasa id_ID, urut posisi
SELECT c.id, t.name
FROM categories c
JOIN category_translations t ON t.category_id = c.id AND t.language = 'id_ID'
ORDER BY c.position;
```

- **Notifikasi yang belum dibaca:** pakai `NOT EXISTS`, artinya "ambil notifikasi yang **tidak** punya catatan sudah dibaca oleh `eko`".
- **Nama tabel:** `CategoriesTranslations` tanpa tanda kutip otomatis menjadi `categoriestranslations` (huruf kecil semua, susah dibaca). Biasakan memakai `snake_case`: `category_translations`.

**Jebakan:** perbandingan teks di PostgreSQL peka huruf besar-kecil.

- `t.language = 'id_id'` **tidak** cocok dengan data `'id_ID'`.
- Foreign key juga begitu. Kalau tabel induk berisi `'food'`, insert dengan nilai `'FOOD'` akan ditolak oleh FK.
