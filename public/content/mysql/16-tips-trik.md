Kumpulan trik query yang muncul dari latihan soal. Banyak di antaranya adalah **jebakan**: query-nya jalan tanpa error dan hasilnya terlihat benar, padahal salah. Contoh memakai tabel `merchants`, `customers`, `payments`, `products`, `orders`, dan `order_details`.

## 1. "Termasuk yang nol": `LEFT JOIN` + `COUNT(kolom)`

Soal: tampilkan setiap merchant **termasuk yang belum punya payment**, beserta jumlah payment-nya.

```sql
-- SALAH: INNER JOIN membuang merchant tanpa payment
SELECT m.name, COUNT(*) FROM payments p JOIN merchants m ON m.id = p.merchant_id GROUP BY m.name;

-- SALAH: COUNT(*) menghitung baris NULL hasil LEFT JOIN → merchant tanpa payment dapat 1
SELECT m.name, COUNT(*) FROM merchants m LEFT JOIN payments p ON p.merchant_id = m.id GROUP BY m.id, m.name;

-- BENAR: COUNT(p.id) melewati NULL, merchant tanpa payment dapat 0
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- semua merchant tetap muncul
GROUP BY m.id, m.name;
```

Kenapa dua query pertama salah:

- **`INNER JOIN`** (`JOIN` biasa) hanya mengambil merchant yang punya pasangan di `payments`. Merchant tanpa payment hilang dari hasil.
- **`COUNT(*)`** menghitung **baris**. `LEFT JOIN` tetap membuat satu baris untuk merchant tanpa payment (dengan kolom payment berisi NULL), jadi merchant itu terhitung 1, bukan 0.
- **`COUNT(p.id)`** hanya menghitung nilai yang **bukan NULL**, jadi merchant tanpa payment mendapat 0.

Trik: tabel yang semua barisnya harus muncul ditaruh di **kiri** `LEFT JOIN`, lalu hitung kolom dari tabel **kanan**.

## 2. Filter tabel kanan ditaruh di `ON`, bukan `WHERE`

Soal: jumlah order **PAID** per user. User yang tidak punya order PAID tetap tampil dengan angka 0.

```sql
-- jumlah order PAID per user, user tanpa order PAID tetap muncul (0)
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- filter di ON: user tetap muncul
GROUP BY u.id, u.name;
```

Kalau `o.status = 'PAID'` dipindah ke `WHERE`, user tanpa order PAID **hilang** (bab Relasi, Join & Desain Tabel). Alasannya: `WHERE` dijalankan setelah join, dan baris user tanpa order punya `o.status` = NULL, jadi tidak lolos `= 'PAID'`. Kalau syaratnya di `ON`, syarat itu hanya memengaruhi baris mana yang dipasangkan, bukan user mana yang tampil.

Hal yang sama berlaku untuk join berantai (join lebih dari dua tabel):

```sql
-- jumlah terjual per produk, hanya dari order PAID, produk yang belum terjual tetap 0
SELECT pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold
FROM products pr
LEFT JOIN order_details od ON od.product_id = pr.id   -- semua produk tetap muncul
LEFT JOIN orders o ON o.id = od.order_id AND o.status = 'PAID'   -- hanya pasangkan order PAID
GROUP BY pr.id, pr.name;
```

Di query ini ada jebakan tambahan. `od.quantity` dari order yang **bukan** PAID tetap ikut ter-join, karena join ke `order_details` tidak tahu status order-nya. Karena itu quantity hanya dijumlahkan kalau `o.id` ada (artinya order-nya PAID). Cara lain yang lebih rapi: join `orders` dan `order_details` di dalam subquery dulu, lalu `LEFT JOIN` hasilnya ke `products`.

## 3. Conditional aggregation: banyak hitungan dalam satu query

**Conditional aggregation** artinya menghitung dengan syarat di dalam fungsi agregat. Dengan cara ini, satu query bisa menghasilkan banyak angka sekaligus, misalnya jumlah payment sukses dan gagal per merchant.

```sql
-- total, sukses, gagal, nominal, dan rasio sukses per merchant
SELECT
    m.id, m.name,
    COUNT(p.id)                                   AS total,
    COALESCE(SUM(p.status = 'success'), 0)        AS success_count,   -- jumlah payment sukses
    COALESCE(SUM(p.status = 'failed'), 0)         AS failed_count,   -- jumlah payment gagal
    -- total nominal dari payment sukses
    COALESCE(SUM(IF(p.status = 'success', p.amount, 0)), 0) AS success_amount,
    ROUND(AVG(p.status = 'success') * 100, 1)     AS success_rate_pct   -- persen payment sukses
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap muncul
GROUP BY m.id, m.name;
```

Cara kerjanya:

- Di MySQL, perbandingan seperti `p.status = 'success'` bernilai **1** (benar) atau **0** (salah).
- Jadi `SUM(p.status = 'success')` = jumlah baris yang cocok (menjumlahkan angka 1).
- Dan `AVG(p.status = 'success')` = rasionya, angka 0 sampai 1. Dikali 100 supaya jadi persen.
- Merchant tanpa payment menghasilkan `NULL` di `SUM`/`AVG`, karena semua barisnya NULL. Makanya dibungkus `COALESCE` supaya menjadi 0.
- Versi yang jalan di semua database (portable): `COUNT(CASE WHEN p.status = 'success' THEN 1 END)`.

Perhatikan: soal "total **nominal** sukses per merchant" butuh `SUM(p.amount)`, bukan `COUNT(*)`. "Nominal" = jumlah uang, bukan jumlah transaksi.

## 4. Persentase dari total: `SUM(COUNT(*)) OVER ()`

Query ini menghitung jumlah payment per status sekaligus persentasenya dari seluruh payment.

```sql
-- jumlah payment per status dan persentasenya dari total
SELECT status, COUNT(*) AS total,
       -- bagi jumlah status ini dengan total semua status, jadikan persen
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM payments
GROUP BY status;
```

`COUNT(*)` menghitung jumlah per status, lalu `SUM(COUNT(*)) OVER ()` menjumlahkan semua hasil itu menjadi total keseluruhan (penjelasan lengkap di bab Window Function).

Tanpa window function, total keseluruhan harus diambil dengan subquery: `COUNT(*) / (SELECT COUNT(*) FROM payments)`.

## 5. Nilai tertinggi ke-N (misalnya kedua)

Soal: nominal payment **distinct** (tanpa duplikat) tertinggi kedua. Misalnya nominalnya 5000, 5000, 3000, 2000. Jawabannya 3000, bukan 5000.

```sql
-- SALAH: mengembalikan DUA baris teratas, bukan nilai kedua
SELECT DISTINCT * FROM payments ORDER BY amount DESC LIMIT 2;

-- BENAR (cara 1): distinct nilai, lewati 1, ambil 1
SELECT DISTINCT amount FROM payments ORDER BY amount DESC LIMIT 1 OFFSET 1;

-- BENAR (cara 2): DENSE_RANK, sekaligus tampilkan semua payment dengan nilai itu
WITH r AS (SELECT p.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk FROM payments p)
SELECT * FROM r WHERE rnk = 2;

-- BENAR (cara 3): tanpa window function
SELECT MAX(amount) FROM payments WHERE amount < (SELECT MAX(amount) FROM payments);
```

Kenapa cara pertama salah: `DISTINCT *` tidak menghapus apa pun, karena setiap baris sudah unik oleh `id`. `DISTINCT` harus diterapkan ke kolom nilainya saja (`DISTINCT amount`).

## 6. "Yang tertinggi" bisa lebih dari satu: hati-hati `LIMIT 1`

Soal: merchant (satu **atau lebih**) dengan total sukses tertinggi.

```sql
-- kurang tepat: kalau ada dua merchant dengan total sama, satu terpotong
SELECT m.name FROM ... GROUP BY m.id ORDER BY SUM(p.amount) DESC LIMIT 1;

-- BENAR: semua yang seri ikut
WITH totals AS (
    -- total payment sukses per merchant
    SELECT m.id, m.name, SUM(p.amount) AS total
    FROM merchants m JOIN payments p ON p.merchant_id = m.id
    WHERE p.status = 'success'
    GROUP BY m.id, m.name
)
-- ambil semua merchant yang totalnya sama dengan nilai tertinggi
SELECT * FROM totals WHERE total = (SELECT MAX(total) FROM totals);
```

`LIMIT 1` selalu mengambil satu baris saja. Kalau ada dua merchant dengan total yang sama persis, salah satunya terpotong tanpa peringatan. Cara yang benar: hitung dulu nilai tertingginya, lalu ambil **semua** merchant dengan nilai itu.

Cara lain: `RANK() OVER (ORDER BY total DESC) = 1`.

## 7. Top-N per kelompok

Contoh: "2 payment terbesar di setiap merchant" atau "payment terakhir setiap customer".

```sql
-- 2 payment terbesar per merchant
WITH ranked AS (
    -- beri nomor 1, 2, 3... per merchant, mulai dari amount terbesar
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn
    FROM payments p
)
SELECT * FROM ranked WHERE rn <= 2;   -- ambil 2 teratas tiap merchant

-- payment TERAKHIR setiap customer
WITH last AS (
    -- nomor 1 = payment paling baru tiap customer
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn
    FROM payments p
)
SELECT * FROM last WHERE rn = 1;   -- ambil yang paling baru saja
```

Caranya: beri nomor urut di setiap kelompok dengan `ROW_NUMBER`, lalu ambil nomor yang diinginkan. Window function tidak bisa ditaruh di `WHERE`, jadi hasilnya difilter di luar lewat CTE.

`id` ditambahkan di `ORDER BY` supaya urutannya pasti kalau ada nilai yang sama.

## 8. Cari yang tidak punya pasangan: pilih `NOT EXISTS`

Soal: customer yang **belum pernah** bayar.

```sql
-- customer yang belum pernah bayar
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

**Jebakan `NOT IN`:** `NOT IN (SELECT customer_id FROM ...)` menghasilkan **nol baris** kalau ada satu saja NULL di hasil subquery (bab Subquery, Union & CTE). Jadi pakai `NOT EXISTS`. `LEFT JOIN ... WHERE p.id IS NULL` juga aman.

Untuk "minimal satu", `EXISTS` lebih tepat daripada join + `GROUP BY` + `HAVING COUNT(...) >= 1`:

```sql
-- customer yang punya minimal satu payment sukses
SELECT c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');
```

`EXISTS` berhenti mencari begitu menemukan satu baris yang cocok, dan tidak membuat baris customer menjadi dobel seperti join.

## 9. `LIKE` dan `NOT LIKE`

Ingat dulu: `%` artinya "teks apa saja, boleh kosong". Jadi `'%ayam%'` = mengandung kata "ayam" di mana saja.

```sql
-- '%ayam%' sudah mencakup 'ayam%' dan '%ayam'
WHERE name LIKE '%ayam%'   -- nama yang mengandung kata ayam

-- mencari beberapa kata: cukup satu pola per kata
WHERE name LIKE '%Wireless%' OR name LIKE '%Mechanical%'

-- JEBAKAN: NOT LIKE dengan OR hampir selalu true (setiap nama pasti tidak cocok dengan salah satu pola)
WHERE name NOT LIKE 'ayam%' OR name NOT LIKE '%ayam'
-- yang dimaksud "tidak mengandung ayam":
WHERE name NOT LIKE '%ayam%'
```

Jebakan di contoh ketiga, coba dengan nama "ayam goreng":

- `name NOT LIKE 'ayam%'`: salah, karena namanya memang diawali "ayam".
- `name NOT LIKE '%ayam'`: benar, karena namanya tidak diakhiri "ayam".
- Dengan `OR`, cukup satu yang benar, jadi "ayam goreng" **lolos**, padahal mengandung "ayam". Hampir semua nama akan lolos.

Ingat hukum De Morgan: kebalikan dari `A OR B` adalah `NOT A AND NOT B`.

## 10. Running total, selisih, dan pertumbuhan

**Running total** = total yang terus bertambah dari baris ke baris. **Selisih** = nilai baris ini dikurangi nilai baris sebelumnya (`LAG`).

```sql
-- running total dan selisih order PAID per user, urut waktu
SELECT id, user_id, ordered_at, total_amount,
       -- jumlahkan total_amount dari order pertama sampai baris ini
       SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS running_total,
       -- selisih dengan order sebelumnya milik user yang sama
       total_amount - LAG(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS diff_prev
FROM orders
WHERE status = 'PAID';
```

Tambahkan `id` di `ORDER BY` window supaya baris dengan waktu yang sama tidak dijumlahkan bersamaan (bab Window Function).

## 11. Laporan per periode tanpa tanggal bolong

Contoh laporan total payment sukses per bulan:

```sql
-- total per bulan
SELECT DATE_FORMAT(created_at, '%Y-%m') AS bulan, SUM(amount) AS total   -- bulan dengan format 2026-03
FROM payments WHERE status = 'success'
GROUP BY bulan ORDER BY bulan;
```

**Jebakan:** bulan atau hari tanpa transaksi **tidak muncul sama sekali** di hasil, bukan muncul dengan angka 0. Kalau laporan harus lengkap (misalnya untuk grafik), buat deret tanggal dengan `WITH RECURSIVE`, lalu `LEFT JOIN` ke data transaksi (bab Subquery, Union & CTE).

## 12. Filter tanggal yang tetap memakai index

Dua cara menulis filter tanggal yang hasilnya sama, tapi kecepatannya berbeda:

```sql
-- lambat: fungsi di kolom
WHERE DATE(ordered_at) = '2026-03-01'   -- order tanggal 1 Maret 2026
WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 3   -- data bulan Maret 2026

-- cepat: rentang setengah terbuka
WHERE ordered_at >= '2026-03-01' AND ordered_at < '2026-03-02'   -- order tanggal 1 Maret 2026
WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'   -- data bulan Maret 2026
```

Kalau kolom dibungkus fungsi seperti `DATE()` atau `YEAR()`, MySQL tidak bisa memakai index dan harus memeriksa setiap baris. Solusinya: pakai **rentang setengah terbuka**, yaitu `>=` tanggal awal dan `<` tanggal sesudah akhir.

**Hindari** `BETWEEN '2026-03-01' AND '2026-03-31'` untuk kolom `DATETIME`/`TIMESTAMP`. Batas atasnya dibaca sebagai `2026-03-31 00:00:00`, jadi transaksi di tanggal 31 setelah jam 00:00 (misalnya jam 10 pagi) terlewat.

## 13. Group by id, tampilkan nama

Saat mengelompokkan data per merchant, tulis `GROUP BY` seperti ini:

```sql
GROUP BY m.id, m.name   -- kelompokkan per id yang unik, bukan per nama
```

Kalau grouping memakai nama, dua merchant berbeda yang kebetulan namanya sama akan **tergabung** menjadi satu. `id` selalu unik, jadi group by `id`, lalu tampilkan namanya.

## 14. `COALESCE` untuk hasil kosong

Contoh: total stok per kategori, termasuk kategori yang belum punya produk.

```sql
-- total stok per kategori, kategori kosong dapat 0, bukan NULL
SELECT c.name, COALESCE(SUM(p.stock), 0) AS total_stok
FROM categories c LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;
```

`SUM` dari nol baris hasilnya `NULL`, bukan 0. `COALESCE(x, 0)` artinya "pakai x, tapi kalau NULL, pakai 0". Hal yang sama terjadi di aplikasi: `SELECT SUM(...)` yang tidak menemukan baris akan mengembalikan NULL, jadi kode harus siap menerima NULL.

## 15. Composite index harus di tabel yang difilter

Soal: buat composite index (index gabungan beberapa kolom) untuk query payment per merchant, status, dan tanggal.

```sql
-- SALAH: index di tabel merchants, dan kolom id sudah primary key
ALTER TABLE merchants ADD INDEX idx_x (id, status, created_at);

-- BENAR: index di tabel yang dicari
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);

-- cek apakah query ini memakai index yang baru dibuat
EXPLAIN
SELECT * FROM payments
WHERE merchant_id = 1 AND status = 'success' AND created_at >= '2026-01-01';
```

Index harus dibuat di tabel yang ada di `FROM`/`WHERE` query-nya, dalam contoh ini `payments`, bukan `merchants`.

Urutan kolom: yang dibandingkan dengan `=` di depan, yang memakai rentang (`>=`) di belakang.

## 16. Atomic update untuk saldo dan stok

**Atomic** artinya satu langkah yang tidak bisa disela di tengah jalan.

```sql
-- potong saldo 500 hanya jika cukup, dalam satu perintah
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- cek affected rows: 0 berarti saldo tidak cukup
```

Jangan membaca saldo ke aplikasi, menghitung di kode, lalu menulis angka hasilnya (`SET balance = 9500`). Kalau ada dua request di waktu yang sama, keduanya membaca saldo lama yang sama, dan perubahan salah satunya akan tertimpa. Ini disebut **race condition** (dua proses "balapan" mengubah data yang sama). Kalau butuh beberapa langkah, pakai transaksi + `SELECT ... FOR UPDATE` (bab Transaction & Locking).

## 17. Upsert untuk counter

**Upsert** = insert kalau belum ada, update kalau sudah ada. Contoh: menghitung jumlah view produk per hari.

```sql
-- tambah 1 view produk hari ini, buat baris baru kalau belum ada
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURDATE(), 1)
ON DUPLICATE KEY UPDATE views = views + 1;   -- sudah ada: naikkan views saja
```

- Butuh `PRIMARY KEY`/`UNIQUE (product_id, view_date)`, supaya MySQL tahu kapan sebuah baris dianggap "sudah ada".
- Satu query ini menggantikan "cek dulu ada atau tidak, lalu insert atau update". Cara dua langkah itu rawan race condition: dua request bisa sama-sama melihat "belum ada" lalu sama-sama insert.

## 18. Pagination cepat untuk tabel besar (keyset)

**Pagination** = membagi hasil menjadi halaman-halaman (misalnya 20 baris per halaman).

```sql
-- OFFSET besar lambat: MySQL tetap membaca lalu membuang 100.000 baris pertama
SELECT * FROM payments ORDER BY id LIMIT 20 OFFSET 100000;

-- keyset: lanjut dari id terakhir halaman sebelumnya
SELECT * FROM payments WHERE id > 100020 ORDER BY id LIMIT 20;

-- urut berdasarkan kolom yang tidak unik: pakai pasangan (kolom, id) sebagai penentu
SELECT * FROM payments
WHERE created_at < '2026-03-01 10:00:00'   -- lebih lama dari baris terakhir
   OR (created_at = '2026-03-01 10:00:00' AND id < 532)   -- waktu sama: lanjut dari id terakhir
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

- **`OFFSET`** lambat kalau angkanya besar. Untuk halaman ke-5.001, MySQL tetap membaca 100.000 baris pertama lalu membuangnya.
- **Keyset** mengingat posisi terakhir ("id terakhir yang ditampilkan adalah 100020"), lalu langsung lanjut dari situ lewat index.
- Kalau urutannya berdasarkan kolom yang tidak unik (misalnya `created_at`), pakai pasangan (kolom, id) supaya tidak ada baris yang terlewat atau dobel.

Kekurangan keyset: tidak bisa loncat langsung ke halaman tertentu (misalnya halaman 50). Tapi cocok untuk infinite scroll dan API "load more".

## 19. Cek "ada atau tidak" dengan `EXISTS`

Dua cara mengecek apakah user 5 punya order:

```sql
-- membaca semua baris yang cocok hanya untuk tahu > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- berhenti di baris pertama
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;
```

Kalau yang ingin diketahui hanya "ada atau tidak", jangan pakai `COUNT(*)`. `COUNT(*)` menghitung semua baris yang cocok, sedangkan `EXISTS` berhenti begitu menemukan baris pertama.

## 20. Hapus data duplikat, sisakan satu

Contoh membersihkan email ganda di tabel `guestbooks`:

```sql
-- lihat dulu duplikatnya
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- hapus, sisakan id terkecil per email
DELETE g1 FROM guestbooks g1
JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id;   -- g1 = duplikat dengan id lebih besar
```

Cara kerja `DELETE` di atas: tabel di-join dengan dirinya sendiri. Untuk setiap pasangan baris dengan email yang sama, baris dengan `id` yang **lebih besar** dihapus. Hasilnya, hanya baris dengan `id` terkecil per email yang tersisa.

Lihat dulu duplikatnya dengan `SELECT` sebelum menghapus. Setelah bersih, tambahkan `UNIQUE (email)` supaya duplikat tidak muncul lagi.

## 21. Kebiasaan kecil yang menghindari masalah besar

- Selalu tulis daftar kolom di `INSERT` dan di `SELECT` aplikasi (jangan `SELECT *`), supaya kode tidak rusak saat kolom ditambah.
- Uang pakai `DECIMAL`, bukan `FLOAT`. `FLOAT` bisa membuat angka sedikit meleset.
- Simpan harga dan nama produk saat transaksi (`price_at_purchase`), jangan dihitung ulang dari tabel produk. Harga produk bisa berubah, tapi harga di transaksi lama harus tetap.
- Jalankan `SELECT` dengan `WHERE` yang sama sebelum `UPDATE`/`DELETE`, dan pakai transaksi.
- `ORDER BY` di pagination harus unik (tambahkan `id`).
- Kurung kondisi `OR`: `WHERE (a OR b) AND c`.
- Nama tabel huruf kecil `snake_case` supaya aman di Linux (di Linux, nama tabel membedakan huruf besar dan kecil).
- Beri nama constraint dan index sendiri (`fk_orders_users`, `idx_orders_status`), supaya mudah di-drop dan mudah dibaca di pesan error.
