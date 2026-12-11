**Fungsi agregat** meringkas banyak baris menjadi **satu nilai**. Contohnya: ada berapa pembayaran, berapa totalnya, berapa rata-ratanya, mana yang terkecil dan terbesar.

Dengan `GROUP BY`, ringkasan itu dihitung **per kelompok**. Contohnya bukan "total semua pembayaran", tapi "total pembayaran untuk setiap merchant".

## Fungsi agregat

Tanpa `GROUP BY`, fungsi agregat meringkas seluruh tabel menjadi satu baris hasil.

```sql
-- ringkas seluruh tabel payments jadi satu baris
SELECT
    COUNT(*)     AS total_payment,   -- jumlah baris
    COUNT(customer_id) AS with_customer,          -- baris yang customer_id-nya tidak NULL
    COUNT(DISTINCT customer_id) AS unique_customer, -- jumlah customer unik
    SUM(amount)  AS sum_amount,      -- total nominal
    AVG(amount)  AS avg_amount,      -- rata-rata nominal
    MAX(amount)  AS highest_amount,  -- nominal terbesar
    MIN(amount)  AS lowest_amount    -- nominal terkecil
FROM payments;

-- semua status unik jadi satu teks, mis. 'failed,pending,success'
SELECT GROUP_CONCAT(DISTINCT status ORDER BY status) AS statuses FROM payments;
```

| Fungsi | Menghitung |
| --- | --- |
| `COUNT(*)` | semua baris, termasuk yang berisi NULL |
| `COUNT(kolom)` | baris yang kolomnya **bukan NULL** |
| `COUNT(DISTINCT kolom)` | jumlah nilai unik yang bukan NULL |
| `SUM(kolom)` | total. Hasilnya **NULL** kalau tidak ada baris sama sekali |
| `AVG(kolom)` | rata-rata, NULL diabaikan (tidak dihitung) |
| `MIN(kolom)`, `MAX(kolom)` | terkecil / terbesar, berlaku juga untuk tanggal dan teks |
| `GROUP_CONCAT(kolom)` | gabung nilai jadi satu teks |

Perbedaan `COUNT(*)` dan `COUNT(kolom)` terlihat sepele, tapi sangat menentukan hasil saat memakai `LEFT JOIN` (lihat bagian conditional aggregation di bawah, dan bab 16). Contoh singkatnya: merchant yang belum punya pembayaran tetap muncul satu baris di `LEFT JOIN`, dengan kolom `p.id` berisi NULL. `COUNT(*)` menghitung baris itu (hasil 1), sedangkan `COUNT(p.id)` tidak (hasil 0, yang benar).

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

## `GROUP BY`

`GROUP BY` mengumpulkan baris yang nilainya sama ke dalam satu kelompok, lalu fungsi agregat dihitung untuk setiap kelompok. Hasilnya satu baris per kelompok.

Ilustrasi dengan tabel `payments` kecil:

Isi tabel `payments`:

| id | merchant_id | amount |
| --- | --- | --- |
| 1 | 1 | 1000 |
| 2 | 1 | 2000 |
| 3 | 2 | 1500 |

Hasil `GROUP BY merchant_id`:

| merchant_id | `COUNT(*)` | `SUM(amount)` |
| --- | --- | --- |
| 1 | 2 | 3000 |
| 2 | 1 | 1500 |

Baris id 1 dan 2 punya `merchant_id` yang sama, jadi digabung menjadi satu kelompok.

Berikut `GROUP BY` dalam query SQL:

```sql
-- jumlah produk dan total stok per kategori
SELECT category_id, COUNT(*) AS total_product, SUM(stock) AS total_stock
FROM products
GROUP BY category_id;

-- jumlah dan total pembayaran per merchant per status
SELECT merchant_id, status, COUNT(*), SUM(amount)
FROM payments
GROUP BY merchant_id, status;
```

Kalau `GROUP BY` berisi beberapa kolom, satu kelompok = satu **kombinasi** nilai. Contohnya (merchant 1, success) dan (merchant 1, failed) adalah dua kelompok berbeda.

**Aturan penting:** setiap kolom di `SELECT` harus ada di `GROUP BY`, atau dibungkus fungsi agregat. MySQL 8 menegakkan aturan ini lewat mode `ONLY_FULL_GROUP_BY`:

```sql
-- ERROR: name tidak di GROUP BY dan tidak diagregasi
SELECT category_id, name, COUNT(*) FROM products GROUP BY category_id;
```

Alasannya masuk akal. Satu kategori berisi banyak produk dengan nama berbeda-beda. Kalau hasilnya hanya satu baris per kategori, nama produk mana yang harus ditampilkan? MySQL tidak bisa memilih, jadi query ditolak.

Pengecualian: kolom yang pasti hanya punya satu nilai per kelompok. Kalau `GROUP BY m.id` (primary key), maka setiap kelompok pasti hanya berisi satu merchant, jadi `m.name` boleh ditampilkan.

**Group by id, bukan nama.** Dua merchant bisa saja punya nama yang sama. `GROUP BY m.name` akan menggabungkan keduanya jadi satu baris, dan totalnya tercampur. Tulis `GROUP BY m.id, m.name`.

## `HAVING`: filter setelah dikelompokkan

`WHERE` tidak bisa menyaring berdasarkan hasil agregat, karena `WHERE` jalan **sebelum** pengelompokan (lihat urutan eksekusi di bab 4). Saat `WHERE` jalan, `COUNT(*)` belum dihitung. Untuk menyaring kelompok berdasarkan hasil agregat, pakai `HAVING`.

```sql
-- user dengan lebih dari 1 transaksi
SELECT user_id, COUNT(*) AS total_transaksi
FROM orders
GROUP BY user_id
HAVING COUNT(*) > 1;

-- merchant dengan total sukses di atas 3000
SELECT m.id, m.name, SUM(p.amount) AS total
FROM payments p
JOIN merchants m ON m.id = p.merchant_id    -- sambungkan pembayaran ke merchant-nya
WHERE p.status = 'success'          -- filter BARIS sebelum grouping
GROUP BY m.id, m.name
HAVING SUM(p.amount) > 3000;        -- filter KELOMPOK setelah grouping
```

Pada contoh kedua, urutannya:

1. `WHERE p.status = 'success'`: buang dulu pembayaran yang tidak sukses.
2. `GROUP BY m.id, m.name`: kelompokkan per merchant, lalu hitung `SUM`.
3. `HAVING SUM(p.amount) > 3000`: buang merchant yang totalnya 3000 ke bawah.

| | `WHERE` | `HAVING` |
| --- | --- | --- |
| Kapan | sebelum `GROUP BY` | sesudah `GROUP BY` |
| Menyaring | baris | kelompok |
| Boleh pakai agregat (`SUM`, `COUNT`) | tidak | ya |

Kondisi yang tidak butuh agregat sebaiknya ditaruh di `WHERE`. Dengan begitu baris yang tidak perlu sudah dibuang sebelum dihitung, jadi lebih cepat.

Gampangnya: `WHERE` menyaring **baris**, `HAVING` menyaring **hasil hitungan per kelompok**.

## Conditional aggregation

Teknik ini menghitung beberapa kondisi sekaligus dalam satu query. Contohnya: untuk setiap merchant, berapa pembayaran total, berapa yang sukses, berapa yang gagal. Tanpa teknik ini, kita perlu satu query terpisah untuk setiap status.

Caranya: taruh `CASE` di dalam fungsi agregat, sehingga hanya baris yang cocok yang ikut dihitung.

```sql
-- per merchant: jumlah pembayaran, yang sukses, yang gagal, nominal sukses
SELECT
    m.id,
    m.name,
    COUNT(p.id)                                         AS total_payment,
    -- CASE tanpa ELSE: baris yang tidak cocok jadi NULL, tidak ikut dihitung
    COUNT(CASE WHEN p.status = 'success' THEN 1 END)    AS total_success,
    COUNT(CASE WHEN p.status = 'failed'  THEN 1 END)    AS total_failed,
    SUM(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END) AS success_amount
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id    -- merchant tanpa pembayaran tetap muncul
GROUP BY m.id, m.name;
```

Versi singkat khas MySQL. Di MySQL, perbandingan seperti `p.status = 'success'` menghasilkan angka 1 (benar) atau 0 (salah), jadi bisa langsung dijumlahkan:

```sql
SUM(p.status = 'success')                       -- jumlah sukses
SUM(IF(p.status = 'success', p.amount, 0))       -- nominal sukses
AVG(p.status = 'success') * 100                  -- persentase sukses
```

`AVG` dari deretan 1 dan 0 sama dengan persentase yang bernilai 1. Contohnya 1, 0, 1, 1 → rata-rata 0,75 → 75% sukses.

Jebakan yang perlu diingat:

- `COUNT(CASE WHEN ... THEN 1 END)`: tanpa `ELSE`, baris yang tidak cocok menjadi NULL dan tidak dihitung. **Jangan** tulis `ELSE 0` di `COUNT`, karena 0 bukan NULL dan tetap ikut dihitung. Hasilnya jadi sama dengan jumlah semua baris.
- Di `SUM`, pakai `ELSE 0` supaya hasilnya 0, bukan NULL.

## `COALESCE` untuk hasil agregat yang kosong

Kategori yang belum punya produk menghasilkan `SUM(...) = NULL`, bukan 0. Supaya tampil 0, bungkus dengan `COALESCE` (bab 5):

```sql
-- jumlah produk dan total stok per kategori, 0 kalau belum ada produk
SELECT c.name, COUNT(p.id) AS jumlah_produk, COALESCE(SUM(p.stock), 0) AS total_stok
FROM categories c
LEFT JOIN products p ON p.category_id = c.id    -- kategori tanpa produk tetap muncul
GROUP BY c.id, c.name;
```

## `GROUP_CONCAT`

`GROUP_CONCAT` menggabungkan nilai dari banyak baris dalam satu kelompok menjadi satu teks. Contohnya daftar nama produk dalam satu order.

```sql
-- daftar nama produk di tiap order, digabung jadi satu teks
SELECT o.id, GROUP_CONCAT(p.name ORDER BY p.name SEPARATOR ', ') AS produk
FROM orders o
JOIN order_details od ON od.order_id = o.id    -- ambil item-item tiap order
JOIN products p ON p.id = od.product_id        -- ambil nama produk tiap item
GROUP BY o.id;
-- contoh hasil: 1 | Keyboard Mechanical, Mouse Wireless
```

Cara kerjanya, langkah demi langkah:

**1. JOIN menghasilkan satu baris per item.** Satu order bisa punya beberapa item, jadi id order yang sama muncul berkali-kali:

| o.id | p.name |
| --- | --- |
| 1 | Mouse Wireless |
| 1 | Keyboard Mechanical |
| 2 | Mouse Wireless |

**2. `GROUP BY o.id` mengelompokkan baris per order.** Order 1 punya kelompok berisi 2 baris, order 2 berisi 1 baris. Hasil akhirnya nanti satu baris per kelompok.

**3. `GROUP_CONCAT` menggabungkan nama produk di tiap kelompok jadi satu teks:**

| id | produk |
| --- | --- |
| 1 | Keyboard Mechanical, Mouse Wireless |
| 2 | Mouse Wireless |

Arti tiap bagian di dalam `GROUP_CONCAT(...)`:

| Bagian | Fungsinya |
| --- | --- |
| `p.name` | nilai yang digabung |
| `ORDER BY p.name` | urutan nilai di dalam teks (di sini A-Z, jadi Keyboard sebelum Mouse). Ini bukan urutan baris hasil |
| `SEPARATOR ', '` | pemisah antar nilai. Tanpa `SEPARATOR`, pemisahnya koma tanpa spasi: `Keyboard Mechanical,Mouse Wireless` |

Tanpa `GROUP_CONCAT`, kita harus memilih: dapat beberapa baris per order (satu per item), atau hanya satu nama produk per order. `GROUP_CONCAT` memberi satu baris per order **dan** semua nama produknya. Ini cocok untuk tampilan daftar, misalnya kolom "Produk" di halaman riwayat order.

Variasi lain yang sering dipakai:

```sql
-- tanpa ORDER BY dan SEPARATOR: urutan tidak dijamin, pemisah koma tanpa spasi
SELECT o.id, GROUP_CONCAT(p.name) AS produk
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- DISTINCT: nama yang sama hanya ditulis sekali
SELECT o.id, GROUP_CONCAT(DISTINCT p.name ORDER BY p.name SEPARATOR ', ') AS produk
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- tanpa GROUP BY: semua baris jadi satu kelompok, hasilnya satu teks saja
SELECT GROUP_CONCAT(name ORDER BY name SEPARATOR ', ') AS semua_produk FROM products;
```

Panjang hasilnya dibatasi `group_concat_max_len` (default 1024 byte). Kalau lebih panjang, hasilnya **terpotong diam-diam** tanpa error. Naikkan batasnya kalau perlu: `SET SESSION group_concat_max_len = 100000;`.

## `WITH ROLLUP`: subtotal dan grand total (jarang dipakai)

`WITH ROLLUP` menambahkan baris subtotal dan total keseluruhan ke hasil `GROUP BY`, mirip laporan di Excel.

```sql
-- total per merchant per status, plus subtotal dan total keseluruhan
SELECT merchant_id, status, SUM(amount)
FROM payments
GROUP BY merchant_id, status WITH ROLLUP;
```

MySQL menambah baris subtotal untuk setiap `merchant_id` dan satu baris total keseluruhan di akhir. Di baris tambahan itu, kolom yang dirangkum berisi `NULL` (misalnya `status` bernilai `NULL` di baris subtotal merchant). Fungsi `GROUPING(kolom)` mengembalikan 1 untuk baris subtotal seperti itu, berguna untuk memberi label "TOTAL".
