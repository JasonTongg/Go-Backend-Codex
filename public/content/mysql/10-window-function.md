**Window function** adalah cara menghitung sesuatu dari sekelompok baris (misalnya rata-rata atau total), **tanpa menggabungkan barisnya**. Setiap baris tetap muncul, lalu dapat satu kolom tambahan berisi hasil hitungan itu. Fitur ini ada sejak **MySQL 8.0**.

Contohnya: kita ingin melihat **semua produk**, dan di samping setiap produk ada rata-rata harga kategorinya. `GROUP BY` tidak bisa melakukan ini, karena `GROUP BY` meringkas banyak baris menjadi satu baris per kelompok.

## `GROUP BY` vs window function

Dua query di bawah menghitung rata-rata harga yang sama, dengan dua cara berbeda:

```sql
-- GROUP BY: satu baris per kategori
SELECT category_id, AVG(price) FROM products GROUP BY category_id;

-- window: semua produk tetap tampil, plus rata-rata kategorinya
SELECT id, name, category_id, price,
       AVG(price) OVER (PARTITION BY category_id) AS avg_category_price
FROM products;
```

Bedanya kelihatan dari hasilnya:

```text
GROUP BY                         window function
category_id | AVG(price)         id | name   | category_id | price | avg_category_price
1           | 15000              1  | Pensil | 1           | 10000 | 15000
2           | 50000              2  | Pulpen | 1           | 20000 | 15000
                                 3  | Tas    | 2           | 50000 | 50000
```

- `GROUP BY`: satu baris per kategori. Detail produknya hilang.
- Window function: semua produk tetap tampil, plus kolom rata-rata kategorinya.

## Bentuk umum

Window function selalu ditulis dengan `OVER (...)`. Isi kurung `OVER` menentukan baris mana saja yang ikut dihitung.

```sql
fungsi() OVER (                   -- fungsi window-nya, misalnya SUM() atau RANK()
    PARTITION BY kolom_kelompok   -- opsional: hitung terpisah per kelompok
    ORDER BY kolom_urutan         -- opsional: urutan di dalam kelompok
    ROWS BETWEEN ... AND ...      -- opsional: rentang baris (frame)
)
```

Tiga bagian di dalam `OVER`, semuanya opsional:

- **`PARTITION BY`**: membagi baris menjadi kelompok. Hitungan dilakukan terpisah untuk setiap kelompok. Mirip `GROUP BY`, tapi barisnya tidak digabung.
- **`ORDER BY`**: urutan baris di dalam setiap kelompok. Penting untuk ranking dan total berjalan.
- **`ROWS BETWEEN ...`**: disebut **frame**, yaitu rentang baris yang ikut dihitung (misalnya "baris ini dan 2 baris sebelumnya"). Dibahas di bagian Frame di bawah.

Catatan:

- Tanpa `PARTITION BY`, seluruh hasil query dianggap satu kelompok.
- `OVER ()` kosong artinya seluruh hasil, tanpa urutan.
- Window function dihitung **setelah** `WHERE`, `GROUP BY`, dan `HAVING`. Akibatnya, window function **tidak bisa dipakai di `WHERE`**. Kalau ingin memfilter berdasarkan hasilnya, bungkus dulu query-nya dengan CTE atau derived table (subquery di `FROM`), lalu filter di luar. Contohnya ada di bagian Top-N di bawah.

### Cara kerja `PARTITION BY`

`PARTITION BY` menjawab pertanyaan: "angka ini dihitung dari baris yang mana saja?" Contohnya dengan tiga produk dari tabel di atas:

```sql
-- tanpa PARTITION BY: semua produk dianggap satu kelompok
SELECT name, category_id, price,
       -- rata-rata harga semua produk
       AVG(price) OVER () AS avg_semua,
       -- peringkat harga di antara semua produk
       RANK() OVER (ORDER BY price DESC) AS ranking_semua
FROM products;

-- dengan PARTITION BY: dihitung terpisah untuk setiap kategori
SELECT name, category_id, price,
       -- rata-rata harga di kategori produk itu saja
       AVG(price) OVER (PARTITION BY category_id) AS avg_kategori,
       -- peringkat harga di dalam kategorinya, mulai dari 1 lagi tiap kategori
       RANK() OVER (PARTITION BY category_id ORDER BY price DESC) AS ranking_kategori
FROM products;
```

Hasil kedua query, ditaruh berdampingan:

| name | category_id | price | avg_semua | ranking_semua | avg_kategori | ranking_kategori |
| --- | --- | --- | --- | --- | --- | --- |
| Pensil | 1 | 10000 | 26666.67 | 3 | 15000 | 2 |
| Pulpen | 1 | 20000 | 26666.67 | 2 | 15000 | 1 |
| Tas | 2 | 50000 | 26666.67 | 1 | 50000 | 1 |

Langkah yang dilakukan MySQL untuk `PARTITION BY category_id`:

1. **Bagi baris jadi kelompok** berdasarkan `category_id`. Kelompok 1 berisi Pensil dan Pulpen, kelompok 2 berisi Tas.
2. **Hitung di dalam tiap kelompok saja.** Rata-rata kelompok 1 = (10000 + 20000) / 2 = 15000. Rata-rata kelompok 2 = 50000. Ranking juga dihitung per kelompok, jadi Pulpen peringkat 1 di kategori 1, dan Tas peringkat 1 di kategori 2.
3. **Tempel hasilnya ke setiap baris** di kelompok itu. Jumlah baris tetap 3, tidak ada yang digabung.

Tanpa `PARTITION BY`, ketiga produk dihitung bersama. Rata-ratanya jadi 80000 / 3 ≈ 26666.67, dan peringkatnya 1 sampai 3 untuk semua produk.

Bedanya dengan `GROUP BY`:

| | `GROUP BY category_id` | `PARTITION BY category_id` |
| --- | --- | --- |
| Jumlah baris hasil | satu per kategori (2 baris) | tetap satu per produk (3 baris) |
| Kolom produk (`name`, `price`) | hilang | tetap ada |
| Cocok untuk | ringkasan per kelompok | detail tiap baris + angka kelompoknya |

## Ranking: `ROW_NUMBER`, `RANK`, `DENSE_RANK`

Ketiganya memberi nomor urut (peringkat) ke setiap baris. Bedanya ada di cara menangani **nilai yang sama** (seri).

```sql
-- beri peringkat payment dari amount terbesar, dengan tiga cara
SELECT id, amount,
       ROW_NUMBER() OVER (ORDER BY amount DESC) AS row_num,    -- selalu 1, 2, 3, 4
       RANK()       OVER (ORDER BY amount DESC) AS rnk,        -- seri nomor sama, lalu loncat
       DENSE_RANK() OVER (ORDER BY amount DESC) AS dense_rnk   -- seri nomor sama, tidak loncat
FROM payments;
```

| amount | `ROW_NUMBER` | `RANK` | `DENSE_RANK` |
| --- | --- | --- | --- |
| 4500 | 1 | 1 | 1 |
| 3000 | 2 | 2 | 2 |
| 3000 | 3 | 2 | 2 |
| 2500 | 4 | **4** | **3** |

| Fungsi | Kalau nilainya sama | Nomor setelah yang seri |
| --- | --- | --- |
| `ROW_NUMBER()` | tetap beda nomor (urutan di antara yang sama acak) | lanjut |
| `RANK()` | nomornya sama | **loncat** (1, 2, 2, 4) |
| `DENSE_RANK()` | nomornya sama | tidak loncat (1, 2, 2, 3) |

Gampangnya, bayangkan lomba lari. Dua orang finis bersamaan di posisi 2. Dengan `RANK`, orang berikutnya posisi 4 (karena sudah ada 3 orang di depannya). Dengan `DENSE_RANK`, orang berikutnya posisi 3.

Ranking juga bisa dihitung **per kelompok** dengan `PARTITION BY`. Nomornya mulai dari 1 lagi di setiap kelompok:

```sql
-- peringkat harga di setiap kategori
SELECT category_id, name, price,
       RANK() OVER (PARTITION BY category_id ORDER BY price DESC) AS ranking_harga
FROM products;

-- urutan order setiap user (order ke-1, ke-2, ...)
SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ordered_at) AS order_ke
FROM orders
WHERE status = 'PAID';
```

### Top-N per kelompok

Ini pola yang sangat sering dipakai, misalnya "2 produk termahal di setiap kategori".

Caranya dua langkah:

1. Beri nomor urut di setiap kategori (termahal = 1).
2. Ambil yang nomornya 1 dan 2.

Karena window function tidak bisa dipakai di `WHERE`, langkah 1 dibungkus dulu dengan CTE (`WITH ranked AS ...`), lalu langkah 2 memfilter hasilnya:

```sql
-- 2 produk termahal di setiap kategori
WITH ranked AS (
    -- langkah 1: beri nomor per kategori, termahal = 1
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC) AS rn
    FROM products p
)
SELECT * FROM ranked WHERE rn <= 2;  -- langkah 2: ambil nomor 1 dan 2
```

Ganti `ROW_NUMBER` dengan `DENSE_RANK` kalau produk dengan harga sama harus ikut semua. Dengan `ROW_NUMBER`, kalau ada 3 produk seharga sama di posisi teratas, hanya 2 yang diambil.

## Agregat sebagai window

Fungsi agregat biasa (`SUM`, `AVG`, `MIN`, `MAX`, `COUNT`) juga bisa dipakai dengan `OVER`. Hasilnya: nilai agregat kelompok muncul di setiap baris, dan barisnya tidak digabung.

### Total per kelompok di setiap baris

Setiap payment tetap tampil, ditambah total semua payment milik merchant yang sama:

```sql
-- setiap payment, plus total semua payment merchant-nya
SELECT p.id, m.name, p.amount,
       SUM(p.amount) OVER (PARTITION BY p.merchant_id) AS merchant_total
FROM payments p
JOIN merchants m ON m.id = p.merchant_id;  -- ambil nama merchant
```

### Selisih dengan rata-rata kelompok

Contoh: seberapa jauh harga setiap produk dari rata-rata kategorinya. Rata-rata dihitung dulu di subquery, lalu dikurangkan di luar:

```sql
-- selisih harga setiap produk dengan rata-rata kategorinya
SELECT *, price - avg_category_price AS difference
FROM (
    -- hitung dulu rata-rata kategori di setiap baris
    SELECT *, AVG(price) OVER (PARTITION BY category_id) AS avg_category_price
    FROM products
) AS p;
```

### Min dan max kelompok

Harga tertinggi dan terendah kategori juga bisa ditempel di setiap produk:

```sql
-- harga termahal dan termurah kategori di samping setiap produk
SELECT *,
       MAX(price) OVER (PARTITION BY category_id) AS max_category_price,
       MIN(price) OVER (PARTITION BY category_id) AS min_category_price
FROM products;
```

### Running total (total berjalan)

**Running total** adalah total yang terus bertambah dari baris ke baris, seperti saldo di buku tabungan. Contoh: total belanja setiap user sampai order ke-sekian.

```sql
-- total belanja berjalan setiap user, urut tanggal order
SELECT id, user_id, ordered_at, total_amount,
       SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at) AS user_running_total
FROM orders
WHERE status = 'PAID';
```

Begitu ada `ORDER BY` di dalam `OVER`, `SUM` berubah menjadi kumulatif: menjumlahkan dari baris pertama sampai baris saat ini.

Contoh hasil untuk satu user:

```text
ordered_at | total_amount | user_running_total
1 Jan      | 100          | 100
5 Jan      | 50           | 150
9 Jan      | 30           | 180
```

> **Jebakan running total.** Kalau ada `ORDER BY`, frame bawaannya adalah `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. Artinya, baris dengan nilai `ORDER BY` yang **sama** (misalnya dua order di detik yang sama) dianggap satu kelompok, jadi running total-nya langsung melompat bersamaan, bukan bertambah satu per satu. Supaya bertambah per baris, tambahkan kolom unik ke urutan (`ORDER BY ordered_at, id`) atau tulis frame secara eksplisit: `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

### Persentase terhadap total

Untuk menghitung "berapa persen bagian ini dari totalnya", bagi nilai baris dengan total kelompok (dari window), lalu kali 100:

```sql
-- kontribusi setiap item terhadap total order-nya
SELECT order_id, product_id,
       quantity * price_at_purchase AS subtotal,
       ROUND(quantity * price_at_purchase
             / SUM(quantity * price_at_purchase) OVER (PARTITION BY order_id) * 100, 2) AS contribution_pct
FROM order_details;

-- persentase per status dari seluruh payment (window di atas hasil GROUP BY)
SELECT status, COUNT(*) AS total,
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM payments
GROUP BY status;
```

`SUM(COUNT(*)) OVER ()` terlihat aneh, tapi valid. Urutannya:

1. `GROUP BY status` menghitung `COUNT(*)` untuk setiap status dulu, misalnya success = 80, failed = 20.
2. Window `SUM(...) OVER ()` lalu menjumlahkan semua hasil itu (80 + 20 = 100), dan menaruh angka 100 di setiap baris.
3. Setiap `COUNT(*)` dibagi 100 dan dikali 100, jadi persen.

## `LAG` dan `LEAD`: baris sebelum dan sesudah

- `LAG` mengambil nilai dari **baris sebelumnya**.
- `LEAD` mengambil nilai dari **baris sesudahnya**.

Gunanya untuk membandingkan satu baris dengan baris di dekatnya, misalnya "berapa selisih payment ini dengan payment sebelumnya dari merchant yang sama".

```sql
-- bandingkan setiap payment dengan payment sebelum dan sesudahnya
SELECT id, merchant_id, amount, created_at,
       LAG(amount)  OVER (PARTITION BY merchant_id ORDER BY created_at) AS previous_amount,
       LEAD(amount) OVER (PARTITION BY merchant_id ORDER BY created_at) AS next_amount,
       amount - LAG(amount) OVER (PARTITION BY merchant_id ORDER BY created_at) AS diff
FROM payments;
```

- `LAG(kolom, n, default)`: nilai dari `n` baris sebelumnya (kalau `n` tidak diisi, berarti 1). Baris pertama tidak punya baris sebelumnya, jadi hasilnya NULL, atau `default` kalau diisi, misalnya `LAG(amount, 1, 0)` memberi 0.
- Cocok untuk menghitung pertumbuhan bulan ke bulan, jeda antar order, atau mendeteksi perubahan status.

Contoh: pertumbuhan revenue per bulan. Revenue bulan ini dikurangi revenue bulan lalu (`LAG`), lalu dibagi revenue bulan lalu:

```sql
-- pertumbuhan revenue per bulan dalam persen
WITH monthly AS (    -- total revenue sukses per bulan
    SELECT DATE_FORMAT(created_at, '%Y-%m') AS bulan, SUM(amount) AS revenue
    FROM payments WHERE status = 'success'
    GROUP BY bulan
)
-- (revenue bulan ini - bulan lalu) / bulan lalu * 100
SELECT bulan, revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY bulan))
             / LAG(revenue) OVER (ORDER BY bulan) * 100, 2) AS growth_pct
FROM monthly;
```

## Fungsi window lain

| Fungsi | Hasil |
| --- | --- |
| `FIRST_VALUE(x)` | nilai `x` di baris pertama window |
| `LAST_VALUE(x)` | nilai di baris terakhir **frame**. Butuh `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` supaya benar-benar baris terakhir kelompok |
| `NTH_VALUE(x, n)` | nilai di baris ke-n |
| `NTILE(n)` | bagi baris menjadi n kelompok sama besar (kuartil: `NTILE(4)`) |
| `PERCENT_RANK()`, `CUME_DIST()` | posisi relatif, angka 0 sampai 1 |

Contoh pemakaian dari tabel di atas:

```sql
-- amount payment pertama, terakhir, dan ke-2 per merchant
SELECT id, merchant_id, amount, created_at,
       FIRST_VALUE(amount) OVER (PARTITION BY merchant_id ORDER BY created_at
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS first_amount,
       LAST_VALUE(amount) OVER (PARTITION BY merchant_id ORDER BY created_at
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS last_amount,
       NTH_VALUE(amount, 2) OVER (PARTITION BY merchant_id ORDER BY created_at
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS second_amount
FROM payments;

-- kuartil (1-4) dan posisi relatif amount (0 sampai 1)
SELECT id, amount,
       NTILE(4)       OVER (ORDER BY amount) AS quartile,
       PERCENT_RANK() OVER (ORDER BY amount) AS pct_rank,
       CUME_DIST()    OVER (ORDER BY amount) AS cume_dist
FROM payments;
```

**Jebakan `LAST_VALUE`:** dengan `ORDER BY`, frame bawaannya hanya sampai baris saat ini. Jadi tanpa frame eksplisit, "baris terakhir" yang dilihat adalah baris itu sendiri, bukan baris terakhir kelompok.

## Frame: rentang baris (lanjutan)

**Frame** menentukan baris mana saja yang ikut dihitung, relatif terhadap baris saat ini. Contoh paling umum adalah **rata-rata bergerak** (moving average): rata-rata dari baris ini dan beberapa baris sebelumnya. Ini sering dipakai untuk melihat tren yang lebih halus, misalnya revenue harian.

```sql
-- rata-rata bergerak 3 baris (baris ini + 2 sebelumnya)
SELECT d, revenue,
       AVG(revenue) OVER (ORDER BY d ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg_3
FROM daily_revenue;

-- batas frame lain
SELECT d, revenue,
       -- total berjalan: dari baris pertama sampai baris ini
       SUM(revenue) OVER (ORDER BY d ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
       -- rata-rata 1 baris sebelum, baris ini, dan 1 baris sesudah
       AVG(revenue) OVER (ORDER BY d ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) AS centered_avg_3,
       -- sisa total: dari baris ini sampai baris terakhir
       SUM(revenue) OVER (ORDER BY d ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING) AS remaining_total
FROM daily_revenue;
```

| Batas | Arti |
| --- | --- |
| `UNBOUNDED PRECEDING` | dari baris pertama kelompok |
| `n PRECEDING` | n baris sebelum |
| `CURRENT ROW` | baris ini |
| `n FOLLOWING` | n baris sesudah |
| `UNBOUNDED FOLLOWING` | sampai baris terakhir kelompok |

Jadi `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` artinya "2 baris sebelum sampai baris ini", total 3 baris.

## Named window

Kalau definisi `OVER (...)` yang sama dipakai berkali-kali, tulis sekali saja di bagian `WINDOW`, beri nama, lalu pakai namanya:

```sql
-- dua peringkat yang memakai definisi window yang sama
SELECT id, amount,
       ROW_NUMBER() OVER w AS rn,
       RANK()       OVER w AS rnk
FROM payments
WINDOW w AS (PARTITION BY merchant_id ORDER BY amount DESC);  -- definisi window bernama w
```

Hasilnya sama dengan menulis `OVER (PARTITION BY merchant_id ORDER BY amount DESC)` dua kali, hanya lebih rapi.

## Ringkasan

| Kebutuhan | Pakai |
| --- | --- |
| nomor urut / peringkat | `ROW_NUMBER`, `RANK`, `DENSE_RANK` |
| N teratas di setiap kelompok | ranking + CTE, lalu filter `rn <= N` |
| total atau rata-rata kelompok di setiap baris | `SUM`/`AVG ... OVER (PARTITION BY ...)` |
| total berjalan | `SUM ... OVER (ORDER BY ...)` |
| bandingkan dengan baris sebelum/sesudah | `LAG`, `LEAD` |
| rata-rata bergerak | frame `ROWS BETWEEN n PRECEDING AND CURRENT ROW` |
