Subquery, `UNION`, dan CTE bekerja sama seperti di MySQL. PostgreSQL menambah beberapa hal:

- `generate_series`: membuat deret angka atau tanggal dengan mudah
- **writable CTE**: CTE yang bisa mengubah data (insert/update/delete)
- pengaturan apakah hasil CTE disimpan dulu atau tidak (`MATERIALIZED`)
- subquery boleh membaca tabel yang sedang di-update (di MySQL ini error)

## Subquery

**Subquery** adalah query di dalam query. Cara tulisnya sama dengan MySQL:

```sql
-- scalar subquery: produk yang harganya di atas rata-rata
SELECT * FROM products WHERE price > (SELECT AVG(price) FROM products);

-- IN / EXISTS / NOT EXISTS: sama dengan MySQL
-- customer yang punya minimal satu payment sukses
SELECT c.* FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');

-- customer yang belum pernah membayar
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);

-- tamu yang email-nya juga ada di customers (= ANY sama dengan IN)
SELECT * FROM guestbooks WHERE email = ANY (SELECT email FROM customers);
```

- **Scalar subquery:** subquery yang hasilnya satu nilai. Contohnya produk yang harganya di atas rata-rata.
- **`EXISTS`:** customer yang **punya** minimal satu payment sukses.
- **`NOT EXISTS`:** customer yang **belum pernah** membayar.
- **`= ANY (subquery)`:** sama dengan `IN (subquery)`.

**Jebakan `NOT IN` dengan NULL** (sama seperti di MySQL): kalau hasil subquery berisi satu NULL saja, `NOT IN` mengembalikan hasil kosong. Alasannya, database tidak bisa memastikan suatu nilai "tidak sama" dengan NULL. Pakai `NOT EXISTS` supaya aman.

### Kenapa `SELECT 1`?

`EXISTS` hanya bertanya: "subquery ini menghasilkan **minimal satu baris** atau tidak?" Jawabannya TRUE atau FALSE. Isi kolom yang dipilih subquery langsung dibuang, tidak pernah dipakai.

Misalnya datanya seperti ini, untuk query `EXISTS` di atas:

| c.id | name | Hasil subquery (payment sukses miliknya) | `EXISTS` |
| --- | --- | --- | --- |
| 1 | Budi | 2 baris, isinya `1` dan `1` | TRUE, Budi ikut di hasil |
| 2 | Ani | 0 baris (payment-nya gagal) | FALSE, Ani tidak ikut |
| 3 | Citra | 0 baris (belum pernah bayar) | FALSE, Citra tidak ikut |

Untuk Budi, subquery menghasilkan angka `1` di setiap baris. Angka itu tidak dipakai. Yang penting hanya "ada barisnya". Karena itu keempat query ini hasilnya sama persis:

```sql
-- SELECT 1: kebiasaan umum, artinya "isinya tidak penting"
SELECT c.* FROM customers c WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
-- SELECT *: hasilnya sama, kolomnya tidak dibaca
SELECT c.* FROM customers c WHERE EXISTS (SELECT * FROM payments p WHERE p.customer_id = c.id);
-- SELECT p.id: hasilnya juga sama
SELECT c.* FROM customers c WHERE EXISTS (SELECT p.id FROM payments p WHERE p.customer_id = c.id);
-- bahkan SELECT NULL tetap TRUE kalau barisnya ada: barisnya ada, walau isinya NULL
SELECT c.* FROM customers c WHERE EXISTS (SELECT NULL FROM payments p WHERE p.customer_id = c.id);
```

Orang memilih `SELECT 1` karena paling pendek dan langsung memberi tahu pembaca bahwa isi kolomnya tidak dibutuhkan. Dari sisi kecepatan tidak ada bedanya, karena PostgreSQL mengabaikan daftar kolom di dalam `EXISTS`. MySQL juga sama.

**Jangan tertukar:** `1` di `SELECT 1` hanya angka satu, bukan "kolom pertama" atau "baris pertama". Ini berbeda dengan `ORDER BY 1`, yang memang berarti "urutkan berdasarkan kolom pertama".

## Derived table

**Derived table** adalah subquery di bagian `FROM`, yang dipakai seperti tabel biasa. Contoh: gabungkan email dari dua tabel, lalu hitung berapa kali setiap email muncul.

```sql
-- hitung berapa kali tiap email muncul di dua tabel
SELECT ue.email, COUNT(*)
FROM (
    SELECT email FROM guestbooks
    UNION ALL   -- gabung email dari dua tabel, duplikat tetap ada
    SELECT email FROM customers
) AS ue
GROUP BY ue.email;
```

Sejak PostgreSQL 16, alias derived table (`AS ue`) boleh tidak ditulis. Tapi tetap biasakan menulisnya, supaya query juga jalan di versi lama dan di database lain.

## Subquery membaca tabel yang sedang di-update

- **Di MySQL**, query seperti "hapus produk yang harganya di bawah rata-rata harga **produk**" ditolak dengan error 1093 (*You can't specify target table ... for update in FROM clause*). Alasannya, subquery membaca tabel yang sama dengan yang sedang diubah. Harus diakali dengan derived table.
- **Di PostgreSQL**, error ini **tidak ada**. Query langsung jalan:

```sql
-- hapus produk yang harganya di bawah rata-rata
DELETE FROM products WHERE price < (SELECT AVG(price) FROM products);   -- langsung jalan
-- naikkan harga 10% untuk produk yang stoknya di atas 100
UPDATE products SET price = price * 1.1
WHERE id IN (SELECT id FROM products WHERE stock > 100);
```

## `UNION`, `INTERSECT`, `EXCEPT`

Ketiganya menggabungkan hasil dua `SELECT`, seperti operasi himpunan:

```sql
SELECT email FROM guestbooks UNION SELECT email FROM customers;       -- tanpa duplikat
SELECT name FROM customers UNION ALL SELECT name FROM merchants;      -- apa adanya
SELECT email FROM guestbooks INTERSECT SELECT email FROM customers;   -- ada di keduanya
SELECT email FROM guestbooks EXCEPT SELECT email FROM customers;      -- ada di guestbooks, tidak di customers
```

| Operator | Hasilnya |
| --- | --- |
| `UNION` | gabungan keduanya, duplikat dibuang |
| `UNION ALL` | gabungan keduanya apa adanya (lebih cepat karena tidak mengecek duplikat) |
| `INTERSECT` | yang ada di **kedua** hasil |
| `EXCEPT` | yang ada di hasil pertama, tapi **tidak** ada di hasil kedua |

**Jebakan:** tipe kolom di setiap `SELECT` harus cocok. Menggabungkan kolom `integer` dengan `text` butuh cast (misalnya `id::text`). Di MySQL, ini biasanya diubah otomatis.

## CTE

**CTE** (Common Table Expression) adalah query yang diberi nama dengan `WITH`, lalu dipakai di query utama seperti tabel. Gunanya supaya query panjang lebih mudah dibaca: hitung dulu bagian A, beri nama, lalu pakai.

```sql
-- total payment sukses per merchant, lalu ambil yang di atas 3000
WITH merchant_success AS (
    SELECT m.id, m.name, SUM(p.amount) AS total
    FROM merchants m
    JOIN payments p ON p.merchant_id = m.id
    WHERE p.status = 'success'
    GROUP BY m.id
)
SELECT * FROM merchant_success WHERE total > 3000 ORDER BY total DESC;
```

Cara bacanya: pertama hitung total pembayaran sukses per merchant dan beri nama `merchant_success`. Setelah itu, ambil yang totalnya di atas 3000.

Bedanya CTE dengan **view** dan **materialized view** dibahas di bab 13, bagian *View vs CTE*.

### `MATERIALIZED` / `NOT MATERIALIZED` (lanjutan, boleh dilewati dulu)

Ada dua cara database menjalankan CTE:

- **Disimpan dulu (materialized):** CTE dihitung sekali, hasilnya disimpan sementara, lalu dipakai query utama.
- **Dileburkan (inlined):** CTE "ditempel" langsung ke query utama, seolah ditulis sebagai subquery. Keuntungannya, filter dari query utama dan index tetap bisa dipakai untuk mempercepat.

Sejak PostgreSQL 12, CTE yang hanya dipakai **sekali** otomatis dileburkan. Kalau perlu, bisa diatur sendiri:

```sql
WITH totals AS MATERIALIZED (...)      -- hitung sekali, simpan hasilnya (seperti PG ≤ 11)
WITH totals AS NOT MATERIALIZED (...)  -- paksa dileburkan ke query utama
```

`MATERIALIZED` berguna dalam dua kasus:

- CTE-nya berat dihitung dan dipakai berkali-kali di query utama, jadi lebih baik dihitung sekali saja.
- Untuk "memagari" optimizer, yaitu mencegah database mengubah cara menjalankan bagian itu.

## Writable CTE: mengubah data di dalam `WITH`

Ini fitur khas PostgreSQL. `INSERT`/`UPDATE`/`DELETE` yang memakai `RETURNING` bisa dijadikan CTE. Baris yang dikembalikan lalu dipakai di query berikutnya. Semuanya terjadi dalam **satu perintah atomik**, artinya berhasil semua atau gagal semua.

```sql
-- pindahkan log lama ke arsip dalam satu perintah
WITH moved AS (
    DELETE FROM user_logs
    WHERE created_at < now() - INTERVAL '90 days'
    RETURNING *   -- kembalikan baris yang baru dihapus
)
INSERT INTO user_logs_archive SELECT * FROM moved;

-- buat order lalu detailnya, memakai id order yang baru dibuat
WITH new_order AS (
    INSERT INTO orders (user_id, total_amount, status)
    VALUES (2, 300000, 'PENDING')
    RETURNING id   -- kembalikan id order baru
)
INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
SELECT id, 5, 150000, 2 FROM new_order;   -- pakai id order baru itu
```

**Contoh 1: memindahkan log lama ke arsip.**

1. `DELETE` menghapus log yang lebih tua dari 90 hari, dan `RETURNING *` mengembalikan baris yang dihapus.
2. `INSERT` memasukkan baris-baris itu ke `user_logs_archive`.

Karena satu perintah, tidak mungkin terjadi "sudah dihapus tapi belum masuk arsip".

**Contoh 2: membuat order lalu detailnya.**

1. `INSERT` membuat order baru, dan `RETURNING id` mengembalikan id-nya.
2. `INSERT` kedua memakai id itu untuk membuat detail order.

Di MySQL, ini butuh dua query terpisah dan `LAST_INSERT_ID()` di antaranya.

## `WITH RECURSIVE`

`WITH RECURSIVE` dipakai untuk data bertingkat seperti pohon kategori (kategori → sub-kategori → sub-sub-kategori). Cara tulisnya sama dengan MySQL:

```sql
-- ambil kategori 1 beserta semua turunannya dan kedalamannya
WITH RECURSIVE tree AS (
    -- titik awal: kategori id 1, kedalaman 0
    SELECT id, name, parent_id, 0 AS depth FROM categories WHERE id = 1
    UNION ALL
    SELECT c.id, c.name, c.parent_id, t.depth + 1
    FROM categories c JOIN tree t ON c.parent_id = t.id   -- cari anak dari baris yang sudah ketemu
)
SELECT * FROM tree;
```

Cara kerjanya:

1. Bagian pertama (sebelum `UNION ALL`) adalah titik awal: kategori dengan `id = 1`, kedalaman 0.
2. Bagian kedua mencari anak dari baris yang sudah ditemukan, dan kedalamannya ditambah 1.
3. Langkah 2 diulang terus sampai tidak ada anak lagi.

PostgreSQL 14+ menambah dua klausa (jarang dipakai):

- `SEARCH DEPTH FIRST BY ...`: mengatur urutan hasil (telusuri satu cabang sampai habis dulu).
- `CYCLE ... SET ...`: mendeteksi loop di data graf, misalnya A → B → A, supaya rekursinya tidak berputar terus.

## `generate_series`: deret tanpa rekursi

`generate_series` membuat deret angka atau tanggal. Di MySQL, hal yang sama butuh `WITH RECURSIVE` yang lebih panjang.

```sql
SELECT generate_series(1, 5);                                            -- buat deret angka 1 sampai 5
-- buat daftar tanggal 1 sampai 7 Maret 2026
SELECT generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day')::date AS d;

-- revenue harian tanpa tanggal bolong
SELECT d::date AS tanggal, COALESCE(SUM(o.total_amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day') AS d
LEFT JOIN orders o   -- hari tanpa order tetap muncul
       ON o.ordered_at >= d AND o.ordered_at < d + INTERVAL '1 day'   -- ambil order di hari itu saja
      AND o.status = 'PAID'
GROUP BY d
ORDER BY d;

-- data dummy 100 ribu baris untuk testing
INSERT INTO products (name, price, stock)
SELECT 'Produk ' || i, (random() * 100000)::int + 1000, (random() * 500)::int
FROM generate_series(1, 100000) AS i;
```

Tiga pemakaian yang sering:

1. **Deret angka atau tanggal:** `1..5`, atau setiap hari dari 1 sampai 7 Maret.
2. **Laporan harian tanpa tanggal bolong.** Masalahnya, kalau hari tertentu tidak ada order, `GROUP BY` biasa tidak menampilkan hari itu sama sekali. Grafik jadi bolong. Solusinya, buat dulu daftar semua tanggal dengan `generate_series`, lalu `LEFT JOIN` ke `orders`. Hari tanpa order tetap muncul dengan revenue 0.
3. **Data dummy untuk testing:** membuat 100 ribu produk dengan nama, harga, dan stok acak dalam satu query.

## Subquery `ARRAY(...)` dan `VALUES`

Dua trik singkat lagi: mengubah hasil subquery jadi array, dan membuat tabel kecil dengan `VALUES`.

```sql
-- tiap order beserta daftar product_id-nya dalam satu array
SELECT o.id, ARRAY(SELECT product_id FROM order_details od WHERE od.order_id = o.id) AS products
FROM orders o;

-- tabel kecil berisi status + nomor urut, tanpa CREATE TABLE
SELECT * FROM (VALUES ('pending', 1), ('success', 2), ('failed', 3)) AS s(status, urutan);
```

- **`ARRAY(subquery)`:** hasil subquery langsung dijadikan satu array. Contohnya, untuk setiap order, daftar `product_id`-nya dalam satu kolom, misalnya `{1,2,5}`.
- **`VALUES` sebagai tabel kecil:** membuat tabel sementara langsung di query, tanpa `CREATE TABLE`. Contohnya, daftar status dengan nomor urutnya, yang bisa di-join untuk mengurutkan status.
