**Fungsi agregat** adalah fungsi yang meringkas banyak baris jadi satu nilai, misalnya `COUNT` (jumlah baris) atau `SUM` (total). `GROUP BY` membuat ringkasan itu per kelompok, misalnya total penjualan per merchant.

Cara kerjanya sama seperti di MySQL. Perbedaan utamanya:

- PostgreSQL punya **`FILTER`** untuk menghitung dengan syarat (misalnya "hitung yang sukses saja").
- Ada `string_agg` dan `array_agg` untuk menggabungkan banyak nilai.
- Aturan `GROUP BY` **selalu ketat** dan tidak bisa dimatikan.

## Fungsi agregat

Contoh fungsi agregat yang paling sering dipakai, semuanya dihitung dari tabel `payments`:

```sql
-- hitung jumlah baris, total, rata-rata, terkecil, dan terbesar payment
SELECT COUNT(*), COUNT(phone), COUNT(DISTINCT customer_id),
       SUM(amount), AVG(amount), MIN(amount), MAX(amount)
FROM payments;

-- agregat boolean, gabungan, JSON, median, dan modus
SELECT bool_and(amount > 0)              AS semua_positif,  -- true kalau SEMUA amount > 0
       bool_or(status = 'failed')        AS ada_gagal,      -- true kalau ADA yang gagal
       string_agg(status::text, ', ')    AS daftar_status,  -- gabung teks dengan pemisah koma
       array_agg(amount)                 AS daftar_amount,  -- kumpulkan amount jadi array
       jsonb_agg(id)                     AS daftar_id,      -- kumpulkan id jadi array JSON
       jsonb_object_agg(id, status)      AS status_per_id,  -- objek JSON {"id": "status"}
       percentile_cont(0.5) WITHIN GROUP (ORDER BY amount) AS median_amount,  -- nilai tengah
       mode() WITHIN GROUP (ORDER BY status)              AS status_terbanyak  -- paling sering
FROM payments;
```

| Fungsi | Catatan |
| --- | --- |
| `COUNT(*)` vs `COUNT(kolom)` | sama dengan MySQL: `COUNT(*)` menghitung semua baris, `COUNT(kolom)` tidak menghitung yang NULL |
| `SUM(int)` | hasilnya `bigint`. `SUM(bigint)` dan `SUM(numeric)` hasilnya `numeric` |
| `AVG(int)` | hasilnya `numeric` dengan banyak angka di belakang koma, jadi bungkus dengan `round(..., 2)` |
| `bool_and(x)`, `bool_or(x)` | apakah **semua** true / apakah **ada** yang true |
| `string_agg(teks, sep)` | gabung banyak teks jadi satu (MySQL: `GROUP_CONCAT`) |
| `array_agg(x)` | kumpulkan banyak nilai jadi satu array |
| `jsonb_agg(x)`, `jsonb_object_agg(k, v)` | kumpulkan jadi JSON |
| `percentile_cont(0.5) WITHIN GROUP (ORDER BY x)` | median (nilai tengah) |
| `mode() WITHIN GROUP (ORDER BY x)` | nilai yang paling sering muncul |

### `COUNT(DISTINCT ...)`: hitung yang berbeda saja

Bayangkan buku tamu di sebuah toko. Hari ini ada 5 tanda tangan, tapi Budi datang 3 kali. Kalau ditanya "berapa **kali** ada yang datang?", jawabannya 5. Kalau ditanya "berapa **orang** yang datang?", Budi cukup dihitung sekali.

`DISTINCT` di dalam `COUNT` artinya: **buang dulu nilai yang dobel, baru hitung**. Jadi `COUNT(DISTINCT customer_id)` menjawab "ada berapa customer yang berbeda", bukan "ada berapa payment".

**Data:**

`payments`

| id | customer_id | amount |
| --- | --- | --- |
| 1 | 1 | 50000 |
| 2 | 2 | 30000 |
| 3 | 1 | 50000 |
| 4 | 1 | 40000 |
| 5 | NULL | 10000 |

```sql
SELECT COUNT(*)                    AS jumlah_payment,
       COUNT(customer_id)          AS payment_dengan_customer,
       COUNT(DISTINCT customer_id) AS jumlah_customer
FROM payments;
```

**Hasil:**

| jumlah_payment | payment_dengan_customer | jumlah_customer |
| --- | --- | --- |
| 5 | 4 | 2 |

- `COUNT(*)` menghitung semua baris, jadi hasilnya 5.
- `COUNT(customer_id)` melewati baris yang `customer_id`-nya NULL (id 5), lalu menghitung nilai 1, 2, 1, 1. Customer 1 terhitung tiga kali, jadi hasilnya 4.
- `COUNT(DISTINCT customer_id)` membuang yang dobel dulu sehingga tersisa 1 dan 2, lalu menghitungnya. NULL juga tidak ikut dihitung. Hasilnya 2.

Ini bisa juga dihitung per kelompok. Misalnya `SELECT merchant_id, COUNT(DISTINCT customer_id) FROM payments GROUP BY merchant_id` menjawab "setiap merchant punya berapa customer".

**Hati-hati dengan `SUM(DISTINCT ...)`.** `DISTINCT` juga bisa dipakai di `SUM` dan `AVG`, tapi hampir selalu salah. Di data di atas, `SUM(amount)` = 180000, sedangkan `SUM(DISTINCT amount)` = 130000, karena id 1 dan id 3 kebetulan sama-sama 50000 dan salah satunya dibuang. Padahal itu dua payment yang berbeda. Pakai `DISTINCT` hanya di `COUNT`, untuk menghitung "ada berapa yang berbeda".

## `GROUP BY` dan `HAVING`

`GROUP BY` mengelompokkan baris, lalu fungsi agregat dihitung per kelompok. `HAVING` menyaring kelompoknya **setelah** dihitung (kalau `WHERE` menyaring baris **sebelum** dikelompokkan).

Contoh: total pembayaran sukses per merchant, hanya yang totalnya di atas 3000.

```sql
-- total payment sukses per merchant, hanya yang totalnya di atas 3000
SELECT m.id, m.name, SUM(p.amount) AS total
FROM merchants m
JOIN payments p ON p.merchant_id = m.id   -- pasangkan tiap payment dengan merchant-nya
WHERE p.status = 'success'                -- buang payment yang tidak sukses dulu
GROUP BY m.id                      -- m.name boleh karena m.id primary key
HAVING SUM(p.amount) > 3000;       -- alias "total" TIDAK boleh dipakai di HAVING
```

Aturan yang perlu diingat:

- **Setiap kolom di `SELECT` harus ada di `GROUP BY`, atau dibungkus fungsi agregat.**
  - Di MySQL, aturan ini (`ONLY_FULL_GROUP_BY`) bisa dimatikan.
  - Di PostgreSQL, aturan ini **selalu berlaku** dan tidak bisa dimatikan.
- **Pengecualian:** kalau primary key tabel ada di `GROUP BY`, kolom lain dari tabel itu boleh di `SELECT`. Di contoh, `m.name` boleh karena `m.id` adalah primary key. Satu `id` pasti punya satu `name`, jadi tidak ada keraguan.
- **`GROUP BY 1, 2`** artinya kelompokkan berdasarkan kolom ke-1 dan ke-2 di `SELECT`. Praktis untuk query cepat.
- **Di `HAVING`, tulis ulang rumusnya** (`SUM(p.amount)`). Alias seperti `total` tidak dikenali di sana.

## `FILTER`: agregasi bersyarat

Masalah yang sering muncul: dalam satu query, kita ingin menghitung beberapa hal sekaligus. Misalnya per merchant: jumlah semua payment, jumlah yang sukses, jumlah yang gagal, dan total uang yang sukses.

- **Di MySQL**, caranya dengan `CASE` di dalam agregat, misalnya `SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)`. Panjang dan susah dibaca.
- **Di PostgreSQL**, ada `FILTER (WHERE ...)`. Ini fitur standar SQL yang tidak ada di MySQL, dan jauh lebih rapi.

```sql
-- per merchant: jumlah semua payment, yang sukses, yang gagal, dan uang sukses
SELECT
    m.id, m.name,
    COUNT(p.id)                                          AS total,
    COUNT(*) FILTER (WHERE p.status = 'success')         AS success_count,
    COUNT(*) FILTER (WHERE p.status = 'failed')          AS failed_count,
    COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap ikut muncul
GROUP BY m.id, m.name;
```

Cara bacanya: `COUNT(*) FILTER (WHERE p.status = 'success')` artinya "hitung baris, tapi **hanya** yang statusnya `success`".

`FILTER (WHERE ...)` bisa dipasang di agregat apa pun: `COUNT`, `SUM`, `AVG`, `string_agg`, `array_agg`. Juga bisa di agregat yang dipakai sebagai window, misalnya `SUM(...) FILTER (WHERE ...) OVER (...)`. Tapi window function murni seperti `row_number()` atau `lag()` **tidak** menerima `FILTER`.

### Trik MySQL `SUM(status = 'success')` tidak jalan

Di MySQL, orang sering menulis `SUM(status = 'success')` untuk menghitung yang sukses. Ini jalan karena di MySQL hasil perbandingan adalah angka 1 atau 0.

Di PostgreSQL, hasil perbandingan adalah `boolean` (true/false), bukan angka. Jadi `SUM` tidak bisa menjumlahkannya:

```sql
SUM(status = 'success')                 -- ERROR: function sum(boolean) does not exist
SUM((status = 'success')::int)          -- jalan: true/false diubah jadi 1/0 dulu
COUNT(*) FILTER (WHERE status = 'success')   -- paling jelas: hitung baris sukses saja
AVG((status = 'success')::int)          -- rasio sukses 0–1
```

- Cara 1: ubah boolean jadi angka dengan `::int` (true = 1, false = 0).
- Cara 2 (paling jelas): pakai `FILTER`.
- `AVG((status = 'success')::int)` memberi rasio sukses antara 0 dan 1. Contohnya 0.75 artinya 75% sukses.

**Aman dipakai dengan `LEFT JOIN`:** merchant yang belum punya payment tetap muncul dengan baris berisi NULL. Baris NULL itu tidak memenuhi syarat `WHERE` di filter, jadi `COUNT(*) FILTER (...)` untuk merchant itu hasilnya 0, bukan 1.

## `string_agg` dan `array_agg`

Dipakai untuk menggabungkan banyak nilai dari satu kelompok jadi satu. Contoh: untuk setiap order, tampilkan daftar nama produknya dalam satu baris.

```sql
-- untuk tiap order, gabungkan nama dan id produknya jadi satu baris
SELECT o.id,
       string_agg(p.name, ', ' ORDER BY p.name)  AS produk,
       array_agg(p.id ORDER BY p.id)            AS product_ids
FROM orders o
JOIN order_details od ON od.order_id = o.id   -- ambil item-item tiap order
JOIN products p ON p.id = od.product_id       -- ambil nama produk tiap item
GROUP BY o.id;
-- 1 | Keyboard Mechanical, Mouse Wireless | {1,2}
```

- `string_agg(p.name, ', ' ORDER BY p.name)`: gabungkan nama produk dengan pemisah koma, urut berdasarkan nama.
- `array_agg(p.id ORDER BY p.id)`: kumpulkan id produk jadi array `{1,2}`.

Perbedaan dengan `GROUP_CONCAT` di MySQL:

- **Tidak ada batas panjang.** Di MySQL, hasil `GROUP_CONCAT` dipotong kalau melebihi `group_concat_max_len`.
- **Argumennya harus `text`.** Kalau mau menggabungkan angka, cast dulu: `string_agg(id::text, ',')`.

Cara kerja query di atas, langkah demi langkah:

**1. JOIN menghasilkan satu baris per item.** Satu order bisa punya beberapa item, jadi id order yang sama muncul berkali-kali:

| o.id | p.name |
| --- | --- |
| 1 | Mouse Wireless |
| 1 | Keyboard Mechanical |
| 2 | Mouse Wireless |

**2. `GROUP BY o.id` mengelompokkan baris per order.** Order 1 punya kelompok berisi 2 baris, order 2 berisi 1 baris. Hasil akhirnya nanti satu baris per kelompok.

**3. `string_agg` menggabungkan nama produk di tiap kelompok jadi satu teks:**

| id | produk |
| --- | --- |
| 1 | Keyboard Mechanical, Mouse Wireless |
| 2 | Mouse Wireless |

Arti tiap bagian di dalam `string_agg(...)`:

| Bagian | Fungsinya |
| --- | --- |
| `p.name` | nilai yang digabung (harus teks) |
| `', '` | pemisah antar nilai. **Wajib ditulis**: `string_agg(p.name)` tanpa pemisah langsung error, karena fungsinya butuh dua argumen |
| `ORDER BY p.name` | urutan nilai di dalam teks (di sini A-Z, jadi Keyboard sebelum Mouse). Ditulis di dalam kurung, tanpa koma sebelumnya. Ini bukan urutan baris hasil |

Tanpa `string_agg`, kita harus memilih: dapat beberapa baris per order (satu per item), atau hanya satu nama produk per order. `string_agg` memberi satu baris per order **dan** semua nama produknya. Ini cocok untuk tampilan daftar, misalnya kolom "Produk" di halaman riwayat order.

Variasi lain yang sering dipakai:

```sql
-- tanpa ORDER BY: urutan nama di dalam teks tidak dijamin
SELECT o.id, string_agg(p.name, ', ') AS produk
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- DISTINCT: nama yang sama hanya ditulis sekali
SELECT o.id, string_agg(DISTINCT p.name, ', ' ORDER BY p.name) AS produk
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- tanpa GROUP BY: semua baris jadi satu kelompok, hasilnya satu teks saja
SELECT string_agg(name, ', ' ORDER BY name) AS semua_produk FROM products;
```

## `COALESCE` untuk hasil kosong

Sama dengan MySQL: `SUM` dari nol baris hasilnya NULL, bukan 0. Contohnya kategori yang belum punya produk sama sekali. Bungkus dengan `COALESCE(..., 0)` supaya hasilnya 0:

```sql
-- jumlah produk dan total stok per kategori, 0 kalau belum ada produk
SELECT c.name, COUNT(p.id) AS jumlah_produk, COALESCE(SUM(p.stock), 0) AS total_stok
FROM categories c
LEFT JOIN products p ON p.category_id = c.id   -- kategori tanpa produk tetap muncul
GROUP BY c.id, c.name;
```

`COUNT(p.id)` tidak perlu `COALESCE`, karena `COUNT` memang sudah memberi 0 kalau tidak ada data.

## `ROLLUP`, `CUBE`, `GROUPING SETS` (lanjutan, boleh dilewati dulu)

Fitur ini dipakai untuk laporan yang butuh **subtotal dan total** dalam satu query, seperti tabel di Excel yang punya baris "Total" di bawahnya.

```sql
-- subtotal per merchant + grand total (MySQL: WITH ROLLUP)
SELECT merchant_id, status, SUM(amount)
FROM payments
GROUP BY ROLLUP (merchant_id, status);

-- semua kombinasi subtotal
GROUP BY CUBE (merchant_id, status);

-- pilih sendiri kombinasi yang diinginkan dalam satu query
GROUP BY GROUPING SETS ((merchant_id), (status), ());
```

- **`ROLLUP (merchant_id, status)`**: total per merchant per status, lalu subtotal per merchant, lalu grand total. Di MySQL namanya `WITH ROLLUP`.
- **`CUBE (merchant_id, status)`**: semua kombinasi subtotal: per merchant, per status, per keduanya, dan grand total.
- **`GROUPING SETS (...)`**: pilih sendiri kombinasi yang diinginkan. Contoh di atas: subtotal per merchant, subtotal per status, dan grand total (`()`).

Di baris subtotal, kolom yang "dirangkum" berisi NULL. Untuk memberi label yang jelas, pakai `GROUPING(kolom)`. Nilainya 1 kalau baris itu adalah baris subtotal untuk kolom tersebut:

```sql
-- total per merchant, lalu baris grand total diberi label 'TOTAL'
SELECT CASE WHEN GROUPING(merchant_id) = 1 THEN 'TOTAL' ELSE merchant_id::text END AS merchant,
       SUM(amount)
FROM payments
GROUP BY ROLLUP (merchant_id);
```

Hasilnya, baris grand total diberi label `TOTAL`, bukan NULL.
