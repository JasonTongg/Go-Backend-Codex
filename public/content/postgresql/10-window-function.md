**Window function** adalah fungsi yang menghitung sesuatu dari sekelompok baris, tapi **tanpa menggabungkan baris-barisnya**. Bandingkan dengan `GROUP BY`: `GROUP BY` mengubah 10 baris produk menjadi 1 baris per kategori. Window function tetap mengembalikan 10 baris, dan setiap baris diberi kolom tambahan, misalnya "rata-rata harga di kategorinya" atau "peringkat di kategorinya".

Kabar baiknya: di PostgreSQL (sudah ada sejak versi 8.4), cara menulisnya **sama** dengan MySQL 8, yaitu `OVER (PARTITION BY ... ORDER BY ... frame)`. Semua contoh di bab window MySQL juga jalan di sini. Bab ini merangkumnya, lalu membahas fitur tambahan yang hanya ada di PostgreSQL.

Fitur khusus PostgreSQL yang berkaitan dengan bab ini, yaitu `FILTER` di window, dibahas di bab 16 (Fitur Khusus PostgreSQL).

## Window function dari nol: contoh siswa

Sama dengan MySQL. Baca di [MySQL bab 10, Window Function](#mysql--window-function), bagian *Window function dari nol: contoh siswa*.

## Ringkasan syntax

Sama dengan MySQL. Baca di [MySQL bab 10, Window Function](#mysql--window-function), bagian *Bentuk umum*. Fungsi ranking, `LAG`/`LEAD`, fungsi window lain, dan named window juga ada di bab yang sama.

## Pola yang sering dipakai

Dasarnya sama dengan MySQL. Baca di [MySQL bab 10, Window Function](#mysql--window-function), bagian *Running total (total berjalan)*, *Persentase terhadap total*, dan *`LAG` dan `LEAD`: baris sebelum dan sesudah*.

Yang berbeda di PostgreSQL:

- **Bilangan bulat dibagi bilangan bulat hasilnya juga bulat.** Sisa komanya dibuang. Jadi `3 / 10` hasilnya `0`, bukan `0.3`.
- **`COUNT(*)` hasilnya bertipe `bigint`** (bilangan bulat). Jadi pembagian dengan `COUNT(*)` bisa kena masalah di atas.
- **Kalikan dengan `100.0` lebih dulu, bukan `* 100`.** Di contoh di bawah, pembaginya `SUM(COUNT(*))` bertipe `numeric` (bilangan desimal), jadi sebenarnya sudah aman. Tapi biasakan cara ini, supaya hasilnya pasti desimal di semua kasus.

```sql
-- persentase per status (window di atas GROUP BY)
SELECT status, COUNT(*) AS total,
       round(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM payments
GROUP BY status;
```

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

Sama dengan MySQL. Baca di [MySQL bab 10, Window Function](#mysql--window-function), bagian *Bentuk umum*. Lihat catatan di bagian itu: window function tidak boleh ditulis di `WHERE`, jadi bungkus dulu dengan subquery atau CTE.
