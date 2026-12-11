Subquery, `UNION`, dan CTE bekerja sama seperti di MySQL. PostgreSQL menambah beberapa hal. Tiga yang pertama dibahas di bab 16 (Fitur Khusus PostgreSQL):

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

## `WITH RECURSIVE`

`WITH RECURSIVE` adalah CTE yang **memanggil dirinya sendiri berulang-ulang**. Gunanya untuk data bertingkat yang kedalamannya tidak diketahui, misalnya pohon kategori (Elektronik → Laptop → Laptop Gaming), struktur atasan-bawahan di kantor, atau balasan komentar.

**Analoginya:** kamu ingin tahu semua keturunan seorang kakek. Kamu mulai dari kakek, lalu tanya "siapa anak-anaknya?". Setelah ketemu, kamu tanya lagi "siapa anak dari anak-anak ini?". Begitu terus per putaran, sampai di satu putaran tidak ada anak baru lagi. Di situ kamu berhenti.

Bentuknya selalu dua bagian yang digabung dengan `UNION ALL`:

```sql
WITH RECURSIVE nama_cte AS (
    -- 1. titik awal: dijalankan SEKALI
    SELECT ...
    UNION ALL
    -- 2. langkah berulang: memakai nama_cte, dijalankan terus sampai tidak ada baris baru
    SELECT ... FROM ... nama_cte ...
)
SELECT * FROM nama_cte;
```

### Contoh paling sederhana: hitung 1 sampai 5

```sql
WITH RECURSIVE angka AS (
    SELECT 1 AS n                         -- titik awal
    UNION ALL
    SELECT n + 1 FROM angka WHERE n < 5   -- langkah berulang
)
SELECT n FROM angka;
```

| putaran | `angka` berisi (dari putaran sebelumnya) | baris baru |
| --- | --- | --- |
| awal | – | 1 |
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 4 |
| 4 | 4 | 5 |
| 5 | 5 | tidak ada, karena `5 < 5` salah, jadi berhenti |

Hasilnya 5 baris: 1, 2, 3, 4, 5. Yang penting dipahami: di langkah berulang, `angka` **hanya berisi baris baru dari putaran sebelumnya**, bukan semua baris yang sudah terkumpul. (Untuk deret angka seperti ini, PostgreSQL sebenarnya punya `generate_series` yang lebih singkat, lihat bab 16. Contoh ini hanya untuk memahami cara kerjanya.)

### Contoh nyata: pohon kategori

**Data:**

`categories` (kolom `name` bertipe `VARCHAR(100)`)

| id | name | parent_id |
| --- | --- | --- |
| 1 | Elektronik | NULL |
| 2 | Laptop | 1 |
| 3 | HP | 1 |
| 4 | Laptop Gaming | 2 |
| 5 | Aksesoris HP | 3 |
| 6 | Pakaian | NULL |

```sql
-- kategori Elektronik beserta semua turunannya, kedalaman, dan jalurnya
WITH RECURSIVE tree AS (
    -- titik awal: kategori id 1, kedalaman 0
    SELECT id, name, parent_id, 0 AS depth, name::text AS path
    FROM categories
    WHERE id = 1
    UNION ALL
    -- langkah berulang: cari anak dari baris yang ketemu di putaran sebelumnya
    SELECT c.id, c.name, c.parent_id, t.depth + 1, t.path || ' > ' || c.name
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, name, depth, path FROM tree ORDER BY depth, id;
```

Putaran demi putaran:

| putaran | `tree` berisi | yang dicari | baris baru |
| --- | --- | --- | --- |
| awal | – | kategori id 1 | Elektronik |
| 1 | Elektronik | anak dari id 1 | Laptop, HP |
| 2 | Laptop, HP | anak dari id 2 dan 3 | Laptop Gaming, Aksesoris HP |
| 3 | Laptop Gaming, Aksesoris HP | anak dari id 4 dan 5 | tidak ada, jadi berhenti |

**Hasil:**

| id | name | depth | path |
| --- | --- | --- | --- |
| 1 | Elektronik | 0 | Elektronik |
| 2 | Laptop | 1 | Elektronik > Laptop |
| 3 | HP | 1 | Elektronik > HP |
| 4 | Laptop Gaming | 2 | Elektronik > Laptop > Laptop Gaming |
| 5 | Aksesoris HP | 2 | Elektronik > HP > Aksesoris HP |

Pakaian tidak muncul, karena bukan turunan Elektronik. `depth` bertambah 1 setiap turun satu tingkat, dan `path` menyambung nama dari atas ke bawah, cocok untuk breadcrumb.

**Arah sebaliknya (cari semua induk):** tukar kondisi join menjadi `c.id = t.parent_id` dan mulai dari `WHERE id = 4`. Hasilnya Laptop Gaming, Laptop, lalu Elektronik, yaitu jalan naik dari anak ke akarnya.

### Aturan yang perlu diingat

1. **Langkah berulang harus suatu saat menghasilkan 0 baris.** Kalau tidak, query berputar terus. Di contoh angka, penghentinya `WHERE n < 5`. Di pohon kategori, rekursi berhenti sendiri saat tidak ada anak lagi.
2. **Hati-hati dengan data yang berputar.** Kalau ada data salah seperti A induknya B dan B induknya A, rekursi tidak pernah berhenti. Pasang pengaman, misalnya `WHERE t.depth < 20` di langkah berulang. PostgreSQL 14+ juga punya klausa `CYCLE id SET is_cycle USING jalur` yang mendeteksi putaran seperti ini.
3. **Tipe kolom di kedua bagian harus sama.** Inilah alasan ada `name::text AS path`. Tanpa cast, titik awal bertipe `VARCHAR(100)`, sedangkan `t.path || ' > ' || c.name` bertipe `text`, dan PostgreSQL menolak dengan error `recursive query "tree" column 5 has type character varying(100) in non-recursive term but type text overall`.
4. **`UNION ALL` atau `UNION`.** `UNION ALL` menyimpan semua baris dan lebih cepat, jadi ini yang biasa dipakai. `UNION` membuang baris yang sama persis, sehingga bisa ikut menghentikan putaran di data yang berputar.
5. **Urutan hasil tidak dijamin.** Tambahkan `ORDER BY` di `SELECT` paling luar, seperti `ORDER BY depth, id` di atas. PostgreSQL 14+ juga punya `SEARCH DEPTH FIRST BY id SET urutan` kalau ingin urutan per cabang (satu cabang ditelusuri sampai habis dulu).

Cara tulis `WITH RECURSIVE` sama dengan MySQL 8. Bedanya ada di aturan 3: MySQL tidak menolak, tapi kolomnya mengikuti ukuran dari titik awal, jadi `path` yang lebih panjang menghasilkan error *Data too long*. Di MySQL, solusinya `CAST(name AS CHAR(500)) AS path`.
