Bab ini membahas tiga cara menyusun query yang lebih kompleks:

- **Subquery**: query di dalam query. Hasil query dalam dipakai oleh query luar.
- **`UNION`**: menumpuk hasil beberapa query menjadi satu daftar.
- **CTE** (`WITH`): memberi nama pada subquery, supaya query panjang lebih mudah dibaca dari atas ke bawah.

## Scalar subquery: satu nilai

Kadang syarat sebuah query bergantung pada hasil query lain. Contohnya "produk yang harganya di atas rata-rata". Kita tidak tahu rata-ratanya berapa, jadi rata-rata itu dihitung dulu oleh query di dalam kurung, lalu hasilnya dipakai query luar.

**Scalar** artinya hasilnya hanya **satu nilai** (satu kolom, satu baris), jadi bisa dipakai di mana pun satu nilai biasa bisa dipakai.

```sql
-- produk dengan harga di atas rata-rata
SELECT * FROM products
WHERE price > (SELECT AVG(price) FROM products);

-- tampilkan rata-rata di setiap baris
SELECT id, price, (SELECT AVG(price) FROM products) AS avg_price FROM products;
```

Cara membaca query pertama: MySQL menghitung `SELECT AVG(price) FROM products` dulu, misalnya hasilnya 18000. Lalu query luar menjadi `WHERE price > 18000`.

Aturannya: scalar subquery harus menghasilkan satu kolom dan paling banyak satu baris.

- Kalau nol baris, hasilnya `NULL`.
- Kalau lebih dari satu baris, error `Subquery returns more than 1 row`.

## Subquery dengan `IN` / `NOT IN`

Kalau subquery menghasilkan **daftar** nilai (satu kolom, banyak baris), pakai `IN` untuk mengecek "apakah nilai ini ada di daftar itu".

```sql
-- email guestbook yang juga terdaftar sebagai customer
SELECT DISTINCT email FROM guestbooks
WHERE email IN (SELECT email FROM customers);

-- email guestbook yang BUKAN customer
SELECT DISTINCT email FROM guestbooks
WHERE email NOT IN (SELECT email FROM customers);
```

> **Jebakan `NOT IN` dengan NULL.** Kalau subquery menghasilkan satu saja NULL, `NOT IN` mengembalikan **nol baris**.
>
> Contohnya, kolom `email` di `customers` berisi `'a@x.com'` dan satu baris `NULL`. Kita cek email guestbook `'b@x.com'`:
>
> `'b@x.com' NOT IN ('a@x.com', NULL)` artinya `'b@x.com' <> 'a@x.com' AND 'b@x.com' <> NULL`. Bagian pertama benar. Tapi `x <> NULL` selalu NULL ("tidak tahu", bukan benar, lihat bab 4). Benar AND tidak tahu = tidak tahu, jadi barisnya tidak lolos. Ini terjadi untuk **semua** email, sehingga hasilnya kosong.
>
> Solusinya: pakai `NOT EXISTS`, atau tambahkan `WHERE kolom IS NOT NULL` di subquery.

## `EXISTS` / `NOT EXISTS`

`EXISTS` mengecek "ada minimal satu baris yang cocok atau tidak?". Begitu menemukan baris pertama, pengecekan langsung berhenti. Kita tidak peduli isinya, hanya ada atau tidaknya.

```sql
-- customer yang pernah bayar sukses
SELECT c.*
FROM customers c
WHERE EXISTS (
    SELECT 1 FROM payments p
    WHERE p.customer_id = c.id AND p.status = 'success'  -- bayar sukses milik customer ini
);

-- customer yang belum pernah bayar
SELECT c.*
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);

-- hasil yang sama dengan LEFT JOIN ... IS NULL
SELECT c.*
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;  -- tidak ada pasangan di payments
```

Cara membaca query pertama: untuk setiap customer `c`, cek apakah ada pembayaran sukses yang `customer_id`-nya sama dengan `c.id`. Kalau ada, customer itu ikut di hasil.

- Ini disebut **correlated subquery**: subquery memakai kolom dari query luar (`c.id`), jadi secara logika dijalankan sekali untuk setiap baris luar. MySQL biasanya mengoptimalkannya menjadi semi-join, jadi tidak selambat kedengarannya.
- Isi `SELECT` di dalam `EXISTS` tidak penting, karena yang dicek hanya ada barisnya atau tidak. Penjelasannya ada di bawah.
- `NOT EXISTS` aman terhadap NULL, jadi lebih disarankan daripada `NOT IN`.

Tiga cara mencari data yang **tidak punya pasangan** (misalnya customer yang belum pernah bayar):

| Cara | Aman terhadap NULL | Catatan |
| --- | --- | --- |
| `LEFT JOIN ... WHERE kanan.id IS NULL` | ya | cocok kalau juga butuh kolom lain dari join (bab 8) |
| `NOT EXISTS (...)` | ya | paling jelas maksudnya |
| `NOT IN (subquery)` | **tidak** | hanya aman kalau kolom subquery `NOT NULL` |

### Kenapa `SELECT 1`?

`EXISTS` hanya bertanya: "subquery ini menghasilkan **minimal satu baris** atau tidak?" Jawabannya TRUE atau FALSE. Isi kolom yang dipilih subquery langsung dibuang, tidak pernah dipakai.

Misalnya datanya seperti ini, untuk query pertama di atas:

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

Orang memilih `SELECT 1` karena paling pendek dan langsung memberi tahu pembaca bahwa isi kolomnya tidak dibutuhkan. Dari sisi kecepatan tidak ada bedanya, karena MySQL mengabaikan daftar kolom di dalam `EXISTS`. PostgreSQL juga sama.

**Jangan tertukar:** `1` di `SELECT 1` hanya angka satu, bukan "kolom pertama" atau "baris pertama". Ini berbeda dengan `ORDER BY 1`, yang memang berarti "urutkan berdasarkan kolom pertama".

## Derived table: subquery di `FROM`

Hasil sebuah query juga bisa dipakai seolah-olah **tabel**, lalu di-query lagi. Subquery seperti ini ditaruh di `FROM` dan disebut **derived table** (tabel turunan). Tabel ini hanya ada selama query berjalan.

Contoh di bawah: gabungkan dulu semua email dari dua tabel, lalu hitung berapa kali setiap email muncul.

```sql
-- hitung berapa kali setiap email muncul di kedua tabel
SELECT ue.email, COUNT(*) AS total
FROM (
    SELECT email FROM guestbooks
    UNION ALL
    SELECT email FROM customers
) AS ue                 -- alias WAJIB
GROUP BY ue.email;
```

Derived table **wajib** diberi alias (di sini `ue`), supaya query luar bisa menyebut namanya.

Derived table berguna untuk memakai hasil window function atau agregat sebagai tabel. Contohnya memfilter hasil `ROW_NUMBER()` (bab 10), yang tidak bisa difilter langsung di `WHERE`.

## Subquery di `UPDATE` dan `DELETE`

Ada satu batasan khas MySQL: saat meng-update atau menghapus sebuah tabel, subquery di dalamnya **tidak boleh** membaca tabel yang sama secara langsung.

```sql
-- hapus produk di bawah rata-rata: DITOLAK, subquery membaca tabel yang sama
DELETE FROM products WHERE price < (SELECT AVG(price) FROM products);
-- Error 1093: You can't specify target table 'products' for update in FROM clause

-- solusi: bungkus dalam derived table, atau hitung dulu ke variabel
DELETE FROM products
WHERE price < (SELECT avg_price FROM (SELECT AVG(price) AS avg_price FROM products) AS t);
```

Trik bungkus derived table berhasil karena MySQL menghitung derived table itu lebih dulu dan menyimpan hasilnya sementara. Jadi saat `DELETE` jalan, yang dibaca adalah hasil simpanan itu, bukan tabel `products` yang sedang diubah.

## `UNION` dan `UNION ALL`

`UNION` menumpuk hasil beberapa `SELECT` menjadi satu daftar, **ke bawah**. (Bandingkan dengan `JOIN`, yang menempelkan kolom **ke samping**.)

```sql
SELECT email FROM guestbooks
UNION
SELECT email FROM customers;      -- hasil digabung, duplikat DIHAPUS

SELECT name FROM customers
UNION ALL
SELECT name FROM merchants;       -- hasil digabung apa adanya, duplikat tetap ada
```

| | `UNION` | `UNION ALL` |
| --- | --- | --- |
| Baris dobel | dihapus | tetap ada |
| Kecepatan | lebih lambat (harus mencari dobel) | lebih cepat |

Contoh: `jason@mail.com` ada di `guestbooks` dan di `customers`. Dengan `UNION` dia muncul sekali, dengan `UNION ALL` muncul dua kali.

Aturan:

- Jumlah dan urutan kolom setiap `SELECT` harus sama. Nama kolom hasil diambil dari `SELECT` pertama.
- Pakai `UNION` hanya kalau memang perlu menghapus duplikat. Kalau tidak, `UNION ALL`.
- `ORDER BY` dan `LIMIT` yang ditulis di akhir berlaku untuk **hasil gabungan**, bukan hanya `SELECT` terakhir.

Tips: tambahkan kolom penanda supaya kelihatan setiap baris berasal dari tabel mana.

```sql
-- tambahkan kolom penanda asal data
SELECT name, 'customer' AS type FROM customers
UNION ALL
SELECT name, 'merchant' FROM merchants
ORDER BY name;
```

MySQL 8.0.31+ juga mendukung `INTERSECT` (hanya baris yang ada di kedua hasil, irisan) dan `EXCEPT` (baris di hasil pertama yang tidak ada di hasil kedua, selisih).

## CTE: `WITH`

Kalau query punya subquery bertumpuk, membacanya jadi susah: harus dari dalam ke luar. **CTE** (*Common Table Expression*) menyelesaikan ini. Subquery diberi nama dan ditulis di **awal** query dengan `WITH`, lalu query utama cukup menyebut namanya, seperti tabel biasa.

Analoginya seperti resep masakan: "siapkan bumbu dulu (langkah 1), lalu masak dengan bumbu tadi (langkah 2)". Dibaca berurutan dari atas ke bawah.

```sql
-- merchant dengan total pembayaran sukses di atas 3000
WITH merchant_success AS (           -- langkah 1: rekap bayar sukses per merchant
    SELECT m.id, m.name, COUNT(p.id) AS success_count, SUM(p.amount) AS success_amount
    FROM merchants m
    JOIN payments p ON p.merchant_id = m.id  -- pasangkan pembayaran dengan merchant-nya
    WHERE p.status = 'success'
    GROUP BY m.id, m.name
)
-- langkah 2: ambil merchant yang totalnya di atas 3000
SELECT *
FROM merchant_success
WHERE success_amount > 3000
ORDER BY success_amount DESC;
```

Cara membacanya: langkah 1, hitung jumlah dan total pembayaran sukses per merchant, beri nama `merchant_success`. Langkah 2, ambil dari `merchant_success` yang totalnya di atas 3000.

Bisa juga beberapa CTE sekaligus, dipisah koma. CTE berikutnya boleh memakai CTE sebelumnya:

```sql
-- 3 user dengan total belanja terbesar
WITH
paid AS (                -- total belanja yang sudah dibayar per user
    SELECT user_id, SUM(total_amount) AS spent FROM orders WHERE status = 'PAID' GROUP BY user_id
),
ranked AS (              -- beri peringkat, belanja terbesar = 1
    SELECT user_id, spent, RANK() OVER (ORDER BY spent DESC) AS rnk FROM paid
)
-- ambil 3 teratas dan tampilkan nama user-nya
SELECT u.name, r.spent
FROM ranked r
JOIN users u ON u.id = r.user_id  -- ambil nama dari tabel users
WHERE r.rnk <= 3;
```

Urutannya: `paid` (total belanja per user) → `ranked` (beri peringkat dari `paid`) → query utama (ambil 3 teratas dan tampilkan namanya).

### Subquery (derived table) vs CTE

Hasilnya sama saja. Bedanya ada di cara menulis dan membaca:

| | Derived table | CTE |
| --- | --- | --- |
| Letak | di dalam `FROM` | di awal, sebelum `SELECT` |
| Dipakai berkali-kali dalam satu query | tulis ulang | cukup sebut namanya |
| Keterbacaan query panjang | menumpuk ke dalam | berurutan dari atas ke bawah |
| Rekursif | tidak | bisa (`WITH RECURSIVE`) |

Gampangnya: subquery pendek boleh langsung ditulis di tempat. Kalau query mulai panjang atau bertingkat-tingkat, pindahkan ke CTE.

Bedanya CTE dengan **view** dibahas di bab 13, bagian *View vs CTE*.

## `WITH RECURSIVE` (lanjutan)

`WITH RECURSIVE` adalah CTE yang **memanggil dirinya sendiri berulang-ulang**. Gunanya untuk data bertingkat yang kedalamannya tidak diketahui, misalnya pohon kategori (Elektronik → Laptop → Laptop Gaming), struktur atasan-bawahan di kantor, atau balasan komentar. Bisa juga untuk membuat deret, misalnya daftar tanggal.

**Analoginya:** kamu ingin tahu semua keturunan seorang kakek. Kamu mulai dari kakek, lalu tanya "siapa anak-anaknya?". Setelah ketemu, kamu tanya lagi "siapa anak dari anak-anak ini?". Begitu terus per putaran, sampai di satu putaran tidak ada anak baru lagi. Di situ kamu berhenti.

Bentuknya selalu dua bagian yang digabung dengan `UNION ALL`:

```sql
WITH RECURSIVE nama_cte AS (
    -- 1. titik awal (anchor): dijalankan SEKALI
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

Hasilnya 5 baris: 1, 2, 3, 4, 5. Yang penting dipahami: di langkah berulang, `angka` **hanya berisi baris baru dari putaran sebelumnya**, bukan semua baris yang sudah terkumpul.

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
    SELECT id, name, parent_id, 0 AS depth, CAST(name AS CHAR(500)) AS path
    FROM categories
    WHERE id = 1
    UNION ALL
    -- langkah berulang: cari anak dari baris yang ketemu di putaran sebelumnya
    SELECT c.id, c.name, c.parent_id, t.depth + 1, CONCAT(t.path, ' > ', c.name)
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, name, depth, path FROM tree ORDER BY depth, id;
```

Putaran demi putaran:

```anim
{
  "title": "Pohon kategori, putaran demi putaran",
  "layout": "flow",
  "nodes": [
    {"id": "s0", "label": "awal", "sub": "Elektronik"},
    {"id": "r1", "label": "putaran 1", "sub": "Laptop, HP"},
    {"id": "r2", "label": "putaran 2", "sub": "Laptop Gaming, Aksesoris HP"},
    {"id": "r3", "label": "putaran 3", "sub": "tidak ada"}
  ],
  "edges": [
    {"from": "s0", "to": "r1", "label": "anak dari id 1"},
    {"from": "r1", "to": "r2", "label": "anak dari id 2, 3"},
    {"from": "r2", "to": "r3", "label": "anak dari id 4, 5"}
  ],
  "steps": [
    {"nodes": ["s0"], "text": "Titik awal dijalankan sekali: kategori id 1, yaitu Elektronik."},
    {"nodes": ["r1"], "edges": ["s0>r1"], "token": {"edge": "s0>r1", "label": "Elektronik"}, "text": "Putaran 1: `tree` berisi Elektronik; cari anak dari id 1, ketemu Laptop dan HP."},
    {"nodes": ["r2"], "edges": ["r1>r2"], "token": {"edge": "r1>r2", "label": "Laptop, HP"}, "text": "Putaran 2: `tree` hanya berisi baris baru dari putaran sebelumnya (Laptop, HP); ketemu Laptop Gaming dan Aksesoris HP."},
    {"nodes": ["r3"], "edges": ["r2>r3"], "token": {"edge": "r2>r3", "label": "id 4, 5"}, "text": "Putaran 3: cari anak dari id 4 dan 5, tidak ada baris baru."},
    {"nodes": ["r3"], "text": "Tidak ada baris baru, jadi berhenti; Pakaian tidak muncul karena bukan turunan Elektronik."}
  ]
}
```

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

### Deret tanggal untuk laporan harian

```sql
-- deret tanggal 1–7 Maret (berguna untuk laporan harian yang tidak boleh bolong)
WITH RECURSIVE dates AS (
    SELECT DATE('2026-03-01') AS d                           -- titik awal: 1 Maret
    UNION ALL
    SELECT d + INTERVAL 1 DAY FROM dates WHERE d < '2026-03-07'  -- tambah 1 hari s.d. 7 Maret
)
-- revenue per tanggal, 0 kalau hari itu tidak ada order
SELECT dates.d, COALESCE(SUM(o.total_amount), 0) AS revenue
FROM dates
-- LEFT JOIN supaya tanggal tanpa order tetap muncul
LEFT JOIN orders o ON DATE(o.ordered_at) = dates.d AND o.status = 'PAID'
GROUP BY dates.d
ORDER BY dates.d;
```

Baris yang dihasilkan di setiap putaran:

| Putaran | Baris baru | Keterangan |
| --- | --- | --- |
| anchor | 2026-03-01 | titik awal |
| 1 | 2026-03-02 | 03-01 < 03-07, lanjut |
| 2 | 2026-03-03 | |
| … | … | |
| 6 | 2026-03-07 | |
| 7 | (tidak ada) | 03-07 tidak < 03-07, berhenti |

Lalu deret tanggal itu di-`LEFT JOIN` ke `orders`, supaya hari tanpa order tetap muncul dengan revenue 0 (laporan tidak bolong).

### Aturan yang perlu diingat

1. **Langkah berulang harus suatu saat menghasilkan 0 baris.** Di contoh angka, penghentinya `WHERE n < 5`. Di pohon kategori, rekursi berhenti sendiri saat tidak ada anak lagi. Kalau lupa, MySQL menghentikan query setelah 1000 putaran (diatur oleh `cte_max_recursion_depth`) dan memberi error.
2. **Hati-hati dengan data yang berputar.** Kalau ada data salah seperti A induknya B dan B induknya A, rekursi tidak pernah berhenti sendiri. Pasang pengaman, misalnya `WHERE t.depth < 20` di langkah berulang.
3. **Ukuran kolom diambil dari titik awal.** Inilah alasan ada `CAST(name AS CHAR(500)) AS path`. Tanpa cast, kolom `path` mengikuti ukuran `name` di titik awal, sehingga jalur yang lebih panjang ditolak dengan error *Data too long for column 'path'*.
4. **`UNION ALL` atau `UNION`.** `UNION ALL` menyimpan semua baris dan lebih cepat, jadi ini yang biasa dipakai. `UNION` membuang baris yang sama persis.
5. **Urutan hasil tidak dijamin.** Tambahkan `ORDER BY` di `SELECT` paling luar, seperti `ORDER BY depth, id` di atas.
