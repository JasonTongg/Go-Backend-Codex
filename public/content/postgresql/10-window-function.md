**Window function** adalah fungsi yang menghitung sesuatu dari sekelompok baris, tapi **tanpa menggabungkan baris-barisnya**. Bandingkan dengan `GROUP BY`: `GROUP BY` mengubah 10 baris produk menjadi 1 baris per kategori. Window function tetap mengembalikan 10 baris, dan setiap baris diberi kolom tambahan, misalnya "rata-rata harga di kategorinya" atau "peringkat di kategorinya".

Kabar baiknya: di PostgreSQL (sudah ada sejak versi 8.4), cara menulisnya **sama** dengan MySQL 8, yaitu `OVER (PARTITION BY ... ORDER BY ... frame)`. Semua contoh di bab window MySQL juga jalan di sini. Bab ini merangkumnya, lalu membahas fitur tambahan yang hanya ada di PostgreSQL.

## Ringkasan syntax

Bagian di dalam `OVER (...)` menentukan "kelompok baris" yang dilihat oleh fungsi:

- `PARTITION BY category_id`: kelompokkan per kategori (mirip `GROUP BY`, tapi baris tidak digabung).
- `ORDER BY price DESC`: urutan baris di dalam kelompok, penting untuk peringkat dan nomor urut.
- `WINDOW w AS (...)`: memberi nama pada `OVER (...)` supaya tidak ditulis berulang-ulang.

Contoh di bawah memberi peringkat produk di tiap kategori dan membandingkan harganya dengan rata-rata kategori:

```sql
-- peringkat harga tiap produk di kategorinya + rata-rata kategori
SELECT id, category_id, price,
       ROW_NUMBER() OVER w                              AS row_num,
       RANK()       OVER w                              AS rnk,
       DENSE_RANK() OVER w                              AS dense_rnk,
       AVG(price)   OVER (PARTITION BY category_id)     AS avg_category,
       price - AVG(price) OVER (PARTITION BY category_id) AS diff_from_avg
FROM products
WINDOW w AS (PARTITION BY category_id ORDER BY price DESC);   -- w = per kategori, urut dari termahal

-- fungsi window lain dari tabel di bawah
-- LAST_VALUE dan NTH_VALUE butuh frame sampai akhir kategori (w_all)
SELECT id, category_id, price,
       SUM(price)   OVER (PARTITION BY category_id)     AS sum_category,   -- total harga per kategori
       MIN(price)   OVER (PARTITION BY category_id)     AS min_category,   -- harga termurah di kategori
       MAX(price)   OVER (PARTITION BY category_id)     AS max_category,   -- harga termahal di kategori
       COUNT(*)     OVER (PARTITION BY category_id)     AS count_category, -- jumlah produk di kategori
       LAG(price, 1, 0)    OVER w                       AS prev_price,     -- harga 1 baris sebelumnya, 0 kalau tidak ada
       LEAD(price)         OVER w                       AS next_price,     -- harga baris sesudahnya, NULL kalau tidak ada
       FIRST_VALUE(price)  OVER w                       AS first_price,    -- harga baris pertama = termahal
       LAST_VALUE(price)   OVER w_all                   AS last_price,     -- harga baris terakhir = termurah
       NTH_VALUE(price, 2) OVER w_all                   AS second_price,   -- harga ke-2 termahal di kategori
       NTILE(4)            OVER w                       AS quartile,       -- bagi jadi 4 kelompok: 1 = paling mahal
       PERCENT_RANK()      OVER w                       AS pct_rank,       -- 0 = termahal, makin murah makin dekat 1
       CUME_DIST()         OVER w                       AS cume_dist       -- porsi baris yang harganya >= baris ini
FROM products
WINDOW w     AS (PARTITION BY category_id ORDER BY price DESC),
       w_all AS (w ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING);   -- frame = seluruh kategori
```

| Fungsi | Hasil |
| --- | --- |
| `ROW_NUMBER()` | nomor urut unik (1, 2, 3, 4), walaupun nilainya sama |
| `RANK()` | peringkat, ada nomor yang dilewati setelah nilai seri (1, 2, 2, 4) |
| `DENSE_RANK()` | peringkat tanpa nomor yang dilewati (1, 2, 2, 3) |
| `SUM/AVG/MIN/MAX/COUNT() OVER` | total, rata-rata, dll. per kelompok, tapi baris tetap utuh |
| `LAG(x, n, default)`, `LEAD(...)` | ambil nilai dari baris sebelumnya / sesudahnya |
| `FIRST_VALUE`, `LAST_VALUE`, `NTH_VALUE` | ambil nilai di posisi pertama / terakhir / ke-n dalam frame |
| `NTILE(n)` | bagi baris menjadi n kelompok yang kira-kira sama besar |
| `PERCENT_RANK()`, `CUME_DIST()` | posisi relatif baris, berupa angka 0–1 |

## Pola yang sering dipakai

Empat contoh di bawah adalah kebutuhan yang sering muncul di aplikasi:

- **Running total**: total berjalan, misalnya total belanja user dari order pertama sampai order ini.
- **Selisih dengan baris sebelumnya**: misalnya beda nominal payment ini dengan payment sebelumnya.
- **Persentase per status**: misalnya 70% payment sukses, 30% gagal.
- **Kontribusi item**: berapa persen satu item terhadap total order-nya.

```sql
-- running total per user (tambahkan id supaya baris dengan waktu sama tidak melompat)
SELECT id, user_id, ordered_at, total_amount,
       SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS running_total
FROM orders WHERE status = 'PAID';

-- selisih dengan payment sebelumnya di merchant yang sama
SELECT id, merchant_id, amount,
       amount - LAG(amount) OVER (PARTITION BY merchant_id ORDER BY created_at) AS diff_prev
FROM payments;

-- persentase per status (window di atas GROUP BY)
SELECT status, COUNT(*) AS total,
       round(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM payments
GROUP BY status;

-- kontribusi item terhadap total order
SELECT order_id, product_id, quantity * price_at_purchase AS subtotal,
       round(quantity * price_at_purchase * 100.0
             / SUM(quantity * price_at_purchase) OVER (PARTITION BY order_id), 2) AS pct
FROM order_details;
```

**Kenapa `* 100.0`, bukan `* 100`?** `COUNT(*)` hasilnya bertipe `bigint` (bilangan bulat). Di PostgreSQL, bilangan bulat dibagi bilangan bulat hasilnya juga bulat, sisa komanya dibuang. Jadi `3 / 10` hasilnya `0`, bukan `0.3`.

Di contoh persentase di atas, pembaginya `SUM(...)` yang bertipe `numeric` (bilangan desimal), jadi sebenarnya sudah aman. Tapi biasakan mengalikan dengan `100.0` lebih dulu. Dengan begitu hasilnya pasti desimal di semua kasus.

## Top-N per kelompok

Masalahnya: kita ingin "2 produk termahal **di setiap kategori**", bukan 2 produk termahal secara keseluruhan. `LIMIT 2` biasa tidak bisa, karena berlaku untuk seluruh hasil.

PostgreSQL punya tiga cara:

```sql
-- 1. ROW_NUMBER + CTE (sama dengan MySQL)
WITH ranked AS (
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC) AS rn
    FROM products p
)
SELECT * FROM ranked WHERE rn <= 2;   -- ambil 2 teratas per kategori

-- 2. DISTINCT ON (khusus top-1)
SELECT DISTINCT ON (category_id) * FROM products ORDER BY category_id, price DESC;

-- 3. LATERAL + LIMIT (cepat kalau ada index (category_id, price DESC))
SELECT c.name, top.*
FROM categories c
CROSS JOIN LATERAL (   -- jalankan subquery ini untuk tiap kategori
    SELECT name, price FROM products p
    WHERE p.category_id = c.id ORDER BY price DESC LIMIT 2
) top;
```

| Cara | Kapan dipakai |
| --- | --- |
| `ROW_NUMBER` + CTE | cara umum, sama persis dengan MySQL, untuk N berapa pun |
| `DISTINCT ON` | hanya butuh **1** baris per kelompok (misalnya produk termahal per kategori). Paling singkat ditulis |
| `LATERAL` + `LIMIT` | data besar dan ada index `(category_id, price DESC)`. Untuk setiap kategori, PostgreSQL cukup mengambil 2 baris teratas dari index |

## `FILTER` di window

`FILTER (WHERE ...)` artinya "hanya hitung baris yang memenuhi syarat ini". Fitur ini tidak ada di MySQL. Contoh di bawah menampilkan setiap payment, plus berapa payment `failed` yang dimiliki merchant-nya:

```sql
-- tiap payment + jumlah payment gagal di merchant yang sama
SELECT id, merchant_id, status, amount,
       COUNT(*) FILTER (WHERE status = 'failed') OVER (PARTITION BY merchant_id) AS merchant_failed_count
FROM payments;
```

## Frame

**Frame** adalah "jendela" baris yang dipakai untuk menghitung nilai di baris sekarang. Misalnya "6 hari sebelumnya sampai hari ini" untuk rata-rata bergerak 7 hari.

Cara menulis frame sama dengan MySQL:

- `ROWS`: dihitung berdasarkan **jumlah baris** (misalnya 6 baris sebelumnya).
- `RANGE`: dihitung berdasarkan **nilai** kolom urutan, termasuk `RANGE` dengan jarak waktu (`INTERVAL`).

Yang ada di PostgreSQL tapi **tidak ada di MySQL**:

- `GROUPS`: dihitung berdasarkan **kelompok nilai yang sama**. Baris-baris dengan nilai sama dianggap satu langkah.
- `EXCLUDE`: mengeluarkan baris tertentu dari frame, misalnya baris itu sendiri.

Contoh pemakaian `RANGE`, `GROUPS`, dan `EXCLUDE`:

```sql
-- rata-rata bergerak 7 hari berdasarkan NILAI tanggal (bukan jumlah baris), cocok kalau ada hari yang bolong
SELECT d, revenue,
       AVG(revenue) OVER (ORDER BY d RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW) AS ma7
FROM daily_revenue;

-- GROUPS: hitung per kelompok nilai yang sama
SUM(x) OVER (ORDER BY score GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW)

-- EXCLUDE: kecualikan baris sendiri dari frame
AVG(price) OVER (PARTITION BY category_id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
                 EXCLUDE CURRENT ROW) AS avg_produk_lain
```

Kenapa `RANGE` lebih cocok di contoh pertama? Misalnya tanggal 3 tidak ada datanya. `ROWS BETWEEN 6 PRECEDING` akan mengambil 6 **baris** sebelumnya, jadi jendelanya ikut melebar ke tanggal yang lebih lama. `RANGE BETWEEN INTERVAL '6 days' PRECEDING` tetap mengambil 6 **hari** sebelumnya, berapa pun jumlah barisnya.

Catatan:

- `RANGE` dengan jarak `INTERVAL` butuh PostgreSQL 11 ke atas. Sangat berguna untuk data deret waktu (data per tanggal/jam).
- `LAST_VALUE` tetap butuh frame sampai `UNBOUNDED FOLLOWING` (sampai baris terakhir kelompok), sama seperti di MySQL. Kalau tidak, frame-nya hanya sampai baris sekarang, jadi hasilnya biasanya nilai baris itu sendiri.

## Window function tidak bisa di `WHERE`

Window function dihitung **setelah** `WHERE` selesai menyaring baris. Jadi `WHERE rn <= 2` langsung di query yang sama tidak bisa.

Solusinya sama dengan MySQL: bungkus dulu dengan CTE atau subquery, lalu filter di query luar (seperti contoh `ROW_NUMBER` + CTE di atas). PostgreSQL juga tidak mengizinkan window function di `GROUP BY` atau `HAVING`.
