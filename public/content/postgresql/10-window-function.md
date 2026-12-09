**Window function** adalah fungsi yang menghitung sesuatu dari sekelompok baris, tapi **tanpa menggabungkan baris-barisnya**. Bandingkan dengan `GROUP BY`: `GROUP BY` mengubah 10 baris produk menjadi 1 baris per kategori. Window function tetap mengembalikan 10 baris, dan setiap baris diberi kolom tambahan, misalnya "rata-rata harga di kategorinya" atau "peringkat di kategorinya".

Kabar baiknya: di PostgreSQL (sudah ada sejak versi 8.4), cara menulisnya **sama** dengan MySQL 8, yaitu `OVER (PARTITION BY ... ORDER BY ... frame)`. Semua contoh di bab window MySQL juga jalan di sini. Bab ini merangkumnya, lalu membahas fitur tambahan yang hanya ada di PostgreSQL.

## Window function dari nol: contoh siswa

Bagian ini menjelaskan window function pelan-pelan dengan data yang sangat kecil: 5 siswa di 2 kelas. Kalau sudah paham bagian ini, sisa bab akan jauh lebih mudah dibaca.

### Data contoh

```sql
-- tabel kecil untuk latihan: 5 siswa, 2 kelas
CREATE TABLE siswa (
    id    INT PRIMARY KEY,   -- nomor unik siswa
    nama  VARCHAR(50),       -- nama siswa
    kelas CHAR(1),           -- kelas A atau B
    nilai INT                -- nilai ujian
);

-- isi data contoh
INSERT INTO siswa (id, nama, kelas, nilai) VALUES
    (1, 'Andi', 'A', 80),
    (2, 'Budi', 'A', 60),
    (3, 'Caca', 'A', 70),
    (4, 'Dodi', 'B', 90),
    (5, 'Eka',  'B', 50);
```

| nama | kelas | nilai |
| --- | --- | --- |
| Andi | A | 80 |
| Budi | A | 60 |
| Caca | A | 70 |
| Dodi | B | 90 |
| Eka | B | 50 |

### Kardus vs stiker: bedanya dengan `GROUP BY`

**`GROUP BY` = masukkan siswa ke kardus per kelas.** Yang dilaporkan hanya label kardus dan totalnya. Siswanya tidak kelihatan lagi.

```sql
-- total nilai per kelas: 5 baris diringkas jadi 2 baris
SELECT kelas, SUM(nilai) AS total
FROM siswa
GROUP BY kelas;
```

| kelas | total |
| --- | --- |
| A | 210 |
| B | 140 |

Dari 5 baris jadi 2 baris, dan nama siswa hilang. Kita juga tidak bisa menulis `SELECT nama` di query ini, karena satu kardus berisi banyak nama, jadi database tidak tahu nama mana yang harus ditampilkan.

**Window function = siswa tetap berdiri di barisan, masing-masing ditempeli stiker berisi angka.**

```sql
-- total nilai kelas, ditempel ke setiap siswa: tetap 5 baris
SELECT nama, kelas, nilai,
       SUM(nilai) OVER (PARTITION BY kelas) AS total_kelas
FROM siswa
ORDER BY kelas, nama;   -- urutan tampilan saja, supaya mudah dibaca
```

| nama | kelas | nilai | total_kelas (stiker) |
| --- | --- | --- | --- |
| Andi | A | 80 | 210 |
| Budi | A | 60 | 210 |
| Caca | A | 70 | 210 |
| Dodi | B | 90 | 140 |
| Eka | B | 50 | 140 |

Tetap 5 baris, nama tetap ada, dan hanya bertambah satu kolom.

| | `GROUP BY` | Window function |
| --- | --- | --- |
| Jumlah baris | menyusut (1 per kelompok) | tetap sama |
| Kolom detail (nama) | hilang | tetap ada |
| Hasil hitungan | jadi baris sendiri | ditempel ke setiap baris |

### Dua tombol di dalam `OVER (...)`

Di dalam `OVER (...)` ada dua tombol yang boleh dipasang atau tidak:

- **`PARTITION BY` = bagi jadi tim.** Artinya: "siapa saja temanku yang ikut dihitung?" Kalau tidak dipasang, semua baris dianggap satu tim besar.
- **`ORDER BY` = suruh setiap tim baris berurutan, seperti antrean.** Artinya: "aku ada di urutan ke berapa?"

Dua tombol berarti ada 4 kombinasi. Efek setiap kombinasi tergantung jenis fungsinya: fungsi hitung, ranking, atau `LAG`/`LEAD`.

### Di fungsi hitung (`SUM`, `AVG`, `COUNT`, `MIN`, `MAX`)

Aturannya hanya dua:

- **Tanpa `ORDER BY`**: hitung **seluruh tim**. Semua anggota tim dapat angka yang **sama**.
- **Dengan `ORDER BY`**: hitung **dari orang paling depan antrean sampai aku**. Angkanya **bertambah terus** (total berjalan).

```sql
-- a) satu tim besar, tanpa antrean: jumlah nilai semua siswa
SELECT nama, nilai, SUM(nilai) OVER () AS hasil
FROM siswa;

-- b) dibagi per kelas, tanpa antrean: jumlah nilai teman sekelas
SELECT nama, kelas, nilai, SUM(nilai) OVER (PARTITION BY kelas) AS hasil
FROM siswa;

-- c) satu tim besar, antre dari nilai terkecil: jumlah dari depan sampai aku
SELECT nama, nilai, SUM(nilai) OVER (ORDER BY nilai) AS hasil
FROM siswa;

-- d) per kelas, tiap kelas antre sendiri: jumlah dari teman sekelas terdepan sampai aku
SELECT nama, kelas, nilai, SUM(nilai) OVER (PARTITION BY kelas ORDER BY nilai) AS hasil
FROM siswa;
```

**a) `OVER ()`**: "jumlah nilai semua orang". Semua baris dapat 350.

| nama | nilai | hasil |
| --- | --- | --- |
| Andi | 80 | 350 |
| Budi | 60 | 350 |
| Caca | 70 | 350 |
| Dodi | 90 | 350 |
| Eka | 50 | 350 |

**b) `OVER (PARTITION BY kelas)`**: "jumlah nilai teman sekelasku".

| nama | kelas | nilai | hasil |
| --- | --- | --- | --- |
| Andi | A | 80 | 210 |
| Budi | A | 60 | 210 |
| Caca | A | 70 | 210 |
| Dodi | B | 90 | 140 |
| Eka | B | 50 | 140 |

**c) `OVER (ORDER BY nilai)`**: "jumlah nilai dari orang paling depan sampai aku".

| urutan antre | nama | nilai | hasil |
| --- | --- | --- | --- |
| 1 | Eka | 50 | 50 |
| 2 | Budi | 60 | 50 + 60 = 110 |
| 3 | Caca | 70 | 110 + 70 = 180 |
| 4 | Andi | 80 | 180 + 80 = 260 |
| 5 | Dodi | 90 | 260 + 90 = 350 |

**d) `OVER (PARTITION BY kelas ORDER BY nilai)`**: sama seperti (c), tapi setiap kelas antre sendiri dan mulai dari nol lagi.

| kelas | urutan antre | nama | nilai | hasil |
| --- | --- | --- | --- | --- |
| A | 1 | Budi | 60 | 60 |
| A | 2 | Caca | 70 | 60 + 70 = 130 |
| A | 3 | Andi | 80 | 130 + 80 = 210 |
| B | 1 | Eka | 50 | 50 (mulai dari nol lagi) |
| B | 2 | Dodi | 90 | 50 + 90 = 140 |

Orang terakhir di setiap tim selalu mendapat total timnya (210 dan 140), sama dengan hasil (b).

Kapan dipakai di aplikasi:

- **(b)** untuk total atau rata-rata kelompok di setiap baris, misalnya "total transaksi merchant ini" di setiap transaksi.
- **(c) dan (d)** untuk total berjalan, misalnya saldo yang bertambah per tanggal, untuk setiap user.

### Di ranking (`ROW_NUMBER`, `RANK`, `DENSE_RANK`)

Ranking memberi nomor antrean. **Tanpa `ORDER BY` tidak ada antrean, jadi nomornya tidak ada artinya.** Untuk ranking, `ORDER BY` praktis wajib.

```sql
-- a) juara ke berapa di seluruh sekolah (antre dari nilai tertinggi)
SELECT nama, nilai, ROW_NUMBER() OVER (ORDER BY nilai DESC) AS juara
FROM siswa;

-- b) juara ke berapa di kelasnya: nomor mulai dari 1 lagi di setiap kelas
SELECT nama, kelas, nilai, ROW_NUMBER() OVER (PARTITION BY kelas ORDER BY nilai DESC) AS juara_kelas
FROM siswa;

-- c) tanpa ORDER BY: tidak berguna untuk ranking
SELECT nama, ROW_NUMBER() OVER () AS nomor_acak,   -- nomor 1-5, tapi siapa dapat berapa acak
       RANK() OVER () AS semua_satu                 -- semua dapat 1, karena tidak ada antrean
FROM siswa;
```

**a) `ROW_NUMBER() OVER (ORDER BY nilai DESC)`**: "aku juara ke berapa di seluruh sekolah?"

| nama | nilai | juara |
| --- | --- | --- |
| Dodi | 90 | 1 |
| Andi | 80 | 2 |
| Caca | 70 | 3 |
| Budi | 60 | 4 |
| Eka | 50 | 5 |

**b) `ROW_NUMBER() OVER (PARTITION BY kelas ORDER BY nilai DESC)`**: "aku juara ke berapa di kelasku?"

| nama | kelas | nilai | juara_kelas |
| --- | --- | --- | --- |
| Andi | A | 80 | 1 |
| Caca | A | 70 | 2 |
| Budi | A | 60 | 3 |
| Dodi | B | 90 | 1 |
| Eka | B | 50 | 2 |

**c) Tanpa `ORDER BY`**: `ROW_NUMBER()` tetap memberi nomor 1, 2, 3, dan seterusnya, tapi urutannya acak. `RANK()` dan `DENSE_RANK()` memberi semua orang nomor 1. Hal yang sama berlaku walaupun `PARTITION BY` dipasang.

Bedanya `ROW_NUMBER`, `RANK`, dan `DENSE_RANK` saat ada nilai yang sama dibahas di bagian bawah bab ini. Contoh pemakaian di aplikasi: "3 produk termahal di **setiap** kategori" memakai bentuk (b), lalu ambil yang nomornya ≤ 3.

### Di `LAG` dan `LEAD`: lihat teman di depan atau belakangku

- `LAG(nilai)` = nilai orang **tepat di depanku** dalam antrean.
- `LEAD(nilai)` = nilai orang **tepat di belakangku** dalam antrean.

Keduanya juga butuh `ORDER BY`, karena tanpa antrean tidak ada "depan" atau "belakang". `PARTITION BY` menjaga supaya kita tidak mengintip ke tim lain.

```sql
-- nilai teman sekelas yang tepat di atasku (antre dari nilai tertinggi)
SELECT nama, kelas, nilai,
       LAG(nilai) OVER (PARTITION BY kelas ORDER BY nilai DESC) AS nilai_di_depanku
FROM siswa;
```

| nama | kelas | nilai | nilai_di_depanku |
| --- | --- | --- | --- |
| Andi | A | 80 | NULL (paling depan, tidak ada orang di depannya) |
| Caca | A | 70 | 80 |
| Budi | A | 60 | 70 |
| Dodi | B | 90 | NULL (kelas baru, mulai lagi) |
| Eka | B | 50 | 90 |

Contoh pemakaian di aplikasi: "penjualan hari ini naik atau turun dibanding kemarin?" ditulis `penjualan - LAG(penjualan) OVER (ORDER BY tanggal)`.

### Contekan

| Yang dipasang | Fungsi hitung (`SUM`, `AVG`, ...) | Ranking (`ROW_NUMBER`, `RANK`, ...) | `LAG` / `LEAD` |
| --- | --- | --- | --- |
| tidak ada: `OVER ()` | total semua, sama di setiap baris | tidak berguna (acak / semua 1) | tidak berguna |
| `PARTITION BY` saja | total per tim, sama di setiap anggota | tidak berguna | tidak berguna |
| `ORDER BY` saja | total berjalan semua orang | juara di seluruh data | tetangga di seluruh data |
| `PARTITION BY` + `ORDER BY` | total berjalan per tim | juara per tim | tetangga di dalam tim |

Kalimat bantunya:

- **`PARTITION BY`** = siapa timku.
- **`ORDER BY`** = urutan antreanku.
- **Fungsi hitung + `ORDER BY`** = hitung dari depan sampai aku.

Dua hal yang perlu diingat:

- **Nilai kembar di `ORDER BY`.** Total berjalan menghitung baris yang nilainya sama persis sekaligus. Misalnya ada dua siswa bernilai 70: keduanya langsung mendapat total yang sudah termasuk mereka berdua. Supaya benar-benar satu per satu, tambahkan kolom unik: `ORDER BY nilai, id`.
- **Tidak bisa di `WHERE`.** Window function dihitung setelah `WHERE`. Untuk "ambil juara 1 saja", bungkus dulu query-nya dengan subquery atau CTE, lalu filter `WHERE juara = 1` di luar. Contohnya ada di bagian Top-N.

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
