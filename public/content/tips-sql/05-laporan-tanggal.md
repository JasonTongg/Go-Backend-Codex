Laporan biasanya dikelompokkan per hari atau per bulan. Halaman ini membahas cara membuat total per bulan, laporan yang tidak bolong walaupun ada tanggal tanpa transaksi, dan cara menulis filter tanggal supaya index tetap terpakai.

## 18. Total per bulan

**Masalahnya:** kita ingin total payment sukses per bulan selama tahun 2026, misalnya untuk grafik penjualan.

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 5000 | success | 2026-01-05 09:00:00 |
| 2 | 3000 | failed | 2026-01-20 14:00:00 |
| 3 | 2000 | success | 2026-03-02 10:00:00 |
| 4 | 5000 | success | 2026-03-10 08:00:00 |
| 5 | 2000 | failed | 2026-03-15 11:00:00 |
| 6 | 2000 | success | 2026-03-20 16:00:00 |
| 7 | 1000 | pending | 2026-03-31 10:00:00 |

Payment `success` ada di Januari (5000) dan Maret (2000, 5000, 2000). Di Februari tidak ada payment sama sekali.

**MySQL:**

```sql
-- total payment sukses per bulan selama 2026
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month,   -- bulan dengan format 2026-03
       SUM(amount) AS total
FROM payments
WHERE status = 'success'
  AND created_at >= '2026-01-01' AND created_at < '2027-01-01'   -- rentang di kolom asli (trik 20)
GROUP BY month
ORDER BY month;
```

**PostgreSQL:**

```sql
-- total payment sukses per bulan selama 2026
SELECT date_trunc('month', created_at) AS month,   -- tanggal dipotong ke awal bulan
       SUM(amount) AS total
FROM payments
WHERE status = 'success'
  AND created_at >= '2026-01-01' AND created_at < '2027-01-01'   -- rentang di kolom asli (trik 20)
GROUP BY month
ORDER BY month;
```

**GORM (PostgreSQL):**

```go
// input: year = tahun laporan (2026 untuk SQL di atas)
start := time.Date(year, 1, 1, 0, 0, 0, 0, time.Local)
end := start.AddDate(1, 0, 0) // 1 Januari tahun berikutnya

// total payment sukses per bulan dalam satu tahun
var rows []MonthTotal
err := db.Model(&Payment{}).
	Select("date_trunc('month', created_at) AS month, SUM(amount) AS total").
	Where("status = ? AND created_at >= ? AND created_at < ?", PaymentSuccess, start, end). // PaymentSuccess = "success"
	Group("month").
	Order("month").
	Scan(&rows).Error
```

**Hasil:**

| month | total |
| --- | --- |
| 2026-01 | 5000 |
| 2026-03 | 9000 |

Payment yang `failed` (3000 dan 2000) dan `pending` (1000) tidak ikut dihitung.

**Jebakan:** Februari (`2026-02`) tidak muncul di hasil, padahal di grafik seharusnya tampil sebagai 0. Bulan atau hari tanpa transaksi **tidak muncul sama sekali**, bukan muncul dengan angka 0. Penyebabnya, `GROUP BY` hanya membuat kelompok dari baris yang ada. Kalau laporan harus lengkap, pakai cara di trik 19.

Cara kerja pengelompokannya: setiap tanggal diubah menjadi "bulannya". `date_trunc('month', created_at)` **memotong** tanggal ke awal bulan, misalnya `2026-03-20 16:00:00` menjadi `2026-03-01 00:00:00`. `DATE_FORMAT(created_at, '%Y-%m')` di MySQL mengubahnya menjadi teks `'2026-03'`. Setelah itu semua payment di bulan Maret punya nilai yang sama, sehingga bisa di-`GROUP BY`.

**Penting untuk performa:** filter rentang tanggal tetap ditulis sebagai `>=` dan `<` di kolom aslinya (`created_at`), supaya index di `created_at` terpakai. Fungsi seperti `date_trunc` dan `DATE_FORMAT` cukup dipakai di `SELECT` dan `GROUP BY`. Kalau ditulis `WHERE date_trunc('month', created_at) = '2026-03-01'` atau `WHERE DATE_FORMAT(created_at, '%Y-%m') = '2026-03'`, index biasa tidak terpakai (alasannya di trik 20).

Bedanya MySQL dan PostgreSQL:

- MySQL memakai `DATE_FORMAT`, hasilnya teks seperti `2026-03`. PostgreSQL memakai `date_trunc`, hasilnya timestamp awal bulan, misalnya `2026-01-01 00:00:00+07` kalau zona waktu sesi `Asia/Jakarta`. Di GORM, kolom ini masuk ke field `time.Time`.
- Untuk kolom `timestamptz` (tipe yang dibuat GORM untuk `time.Time` di PostgreSQL), `date_trunc` memotong tanggal menurut zona waktu sesi. Jadi batas bulannya mengikuti zona waktu koneksi.
- Kalau ingin teks seperti MySQL, PostgreSQL punya `to_char(created_at, 'YYYY-MM')`.

## 19. Laporan tanpa tanggal bolong

**Masalahnya:** kita ingin laporan revenue harian bulan Maret 2026. Kalau tanggal 2 tidak ada payment, `GROUP BY` biasa tidak akan menampilkan tanggal 2 sama sekali, sama seperti Februari di trik 18. Grafiknya jadi bolong.

Solusinya: buat dulu daftar **semua** tanggal, lalu `LEFT JOIN` ke `payments`. Tanggal tanpa payment tetap muncul dengan revenue 0.

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 50000 | success | 2026-03-01 09:00:00 |
| 2 | 30000 | failed | 2026-03-01 10:00:00 |
| 3 | 30000 | success | 2026-03-03 08:00:00 |
| 4 | 50000 | success | 2026-03-03 11:00:00 |
| 5 | 30000 | success | 2026-03-04 15:00:00 |
| 6 | 20000 | pending | 2026-03-04 16:00:00 |

**MySQL:**

```sql
-- 1) deret tanggal 1 sampai 31 Maret
WITH RECURSIVE dates AS (
    SELECT DATE('2026-03-01') AS d                                -- titik awal: 1 Maret
    UNION ALL
    SELECT d + INTERVAL 1 DAY FROM dates WHERE d < '2026-03-31'   -- tambah 1 hari sampai 31 Maret
)
-- 2) revenue per tanggal, 0 kalau hari itu tidak ada payment sukses
SELECT dates.d AS day, COALESCE(SUM(p.amount), 0) AS revenue
FROM dates
LEFT JOIN payments p
       ON p.created_at >= dates.d AND p.created_at < dates.d + INTERVAL 1 DAY   -- payment di tanggal itu
      AND p.status = 'success'
GROUP BY dates.d
ORDER BY dates.d;
```

**PostgreSQL:**

```sql
-- revenue harian Maret 2026, tanggal tanpa payment tetap muncul
SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-31'::date, INTERVAL '1 day') d   -- tanggal 1 sampai 31
LEFT JOIN payments p
       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day'   -- payment di tanggal itu
      AND p.status = 'success'
GROUP BY d
ORDER BY d;
```

**GORM (PostgreSQL):**

```go
// input: from, to = tanggal awal dan akhir, format "2006-01-02" ("2026-03-01" dan "2026-03-31" untuk SQL di atas)

// revenue harian dari from sampai to, tanggal tanpa payment tetap muncul
var days []DayRevenue
err := db.Raw(`SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
	FROM generate_series(?::date, ?::date, INTERVAL '1 day') d
	LEFT JOIN payments p
	       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day'
	      AND p.status = ?
	GROUP BY d
	ORDER BY d`, from, to, PaymentSuccess).Scan(&days).Error // PaymentSuccess = "success"
```

GORM tidak punya method untuk `generate_series`, jadi query-nya ditulis dengan `Raw`. Tanggal awal, tanggal akhir, dan status tetap dikirim lewat `?`.

**Hasil:** 31 baris, satu per tanggal (dipotong di tengah):

| day | revenue |
| --- | --- |
| 2026-03-01 | 50000 |
| 2026-03-02 | 0 |
| 2026-03-03 | 80000 |
| 2026-03-04 | 30000 |
| 2026-03-05 | 0 |
| … | … |
| 2026-03-31 | 0 |

Tanggal 2 dan 5 tetap muncul dengan 0. Tanggal 1 hanya 50000, karena payment 30000 `failed`. Tanggal 4 hanya 30000, karena payment 20000 masih `pending`.

Cara kerjanya:

1. Daftar tanggal menjadi tabel kiri. Isinya 31 baris, dari 1 sampai 31 Maret.
2. `LEFT JOIN` mempertahankan semua tanggal. Tanggal yang tidak punya payment cocok tetap ada, dengan kolom `p.amount` bernilai `NULL`.
3. `SUM` dari `NULL` saja hasilnya `NULL`, lalu `COALESCE(..., 0)` mengubahnya menjadi 0.

```anim
{
  "title": "Kenapa tanggal tanpa payment tetap muncul dengan 0",
  "layout": "flow",
  "nodes": [
    {"id": "dates", "label": "31 tanggal", "sub": "tabel kiri"},
    {"id": "lj", "label": "LEFT JOIN", "sub": "`payments`"},
    {"id": "sum", "label": "`SUM`"},
    {"id": "co", "label": "`COALESCE(..., 0)`"},
    {"id": "out", "label": "hasil"}
  ],
  "edges": [
    {"from": "dates", "to": "lj"},
    {"from": "lj", "to": "sum"},
    {"from": "sum", "to": "co"},
    {"from": "co", "to": "out"}
  ],
  "steps": [
    {"nodes": ["dates"], "text": "Daftar tanggal menjadi tabel kiri: 31 baris, dari 1 sampai 31 Maret."},
    {"nodes": ["lj"], "edges": ["dates>lj"], "token": {"edge": "dates>lj", "label": "2 Maret"}, "text": "`LEFT JOIN` mempertahankan semua tanggal; 2 Maret tidak punya payment cocok, jadi `p.amount` bernilai `NULL`."},
    {"nodes": ["sum"], "edges": ["lj>sum"], "token": {"edge": "lj>sum", "label": "NULL"}, "text": "`SUM` dari `NULL` saja hasilnya `NULL`."},
    {"nodes": ["co"], "edges": ["sum>co"], "token": {"edge": "sum>co", "label": "NULL"}, "text": "`COALESCE(..., 0)` mengubahnya menjadi 0."},
    {"nodes": ["out"], "edges": ["co>out"], "token": {"edge": "co>out", "label": "0"}, "text": "2 Maret tetap muncul dengan 0, jadi laporannya tidak bolong."}
  ]
}
```

Dua hal kecil yang penting:

- Filter `p.status = 'success'` ditaruh di `ON`, bukan di `WHERE`. Kalau ditaruh di `WHERE`, tanggal tanpa payment (yang `p.status`-nya `NULL`) ikut dibuang, dan laporannya bolong lagi (lihat trik 2).
- Syarat join memakai rentang `p.created_at >= d AND p.created_at < d + 1 hari`, bukan `DATE(p.created_at) = d`. Dengan rentang, index di `created_at` tetap bisa dipakai (trik 20).

Di MySQL, `WITH RECURSIVE` membuat daftar tanggal sedikit demi sedikit: mulai dari 1 Maret, lalu setiap putaran menambah satu hari sampai 31 Maret. Cara kerja CTE rekursif dijelaskan di [bab Subquery, Union & CTE MySQL](#mysql--subquery-union-cte). Satu bulan hanya butuh sekitar 31 putaran, jauh di bawah batas `cte_max_recursion_depth` (bawaannya 1000). Kalau deretnya lebih dari 1000 hari, naikkan dulu batasnya, misalnya `SET SESSION cte_max_recursion_depth = 5000;`.

Untuk laporan per bulan seperti trik 18, caranya sama. Deretnya dibuat per bulan (`INTERVAL 1 MONTH` di MySQL, `INTERVAL '1 month'` di PostgreSQL), dan syarat join-nya menjadi rentang satu bulan. Februari pun muncul dengan total 0.

Bedanya MySQL dan PostgreSQL:

- MySQL tidak punya `generate_series`, jadi daftar tanggalnya dibuat dengan `WITH RECURSIVE`. PostgreSQL juga bisa memakai `WITH RECURSIVE`, tapi `generate_series` jauh lebih ringkas.
- `generate_series` dengan input tanggal menghasilkan timestamp (`timestamptz`), bukan `date`. Karena itu ditulis `d::date` supaya yang tampil hanya tanggalnya.
- Penulisan interval berbeda: `INTERVAL 1 DAY` di MySQL, `INTERVAL '1 day'` di PostgreSQL.

## 20. Filter tanggal yang tetap memakai index

**Masalahnya:** kita ingin mengambil semua payment bulan Maret 2026 (atau payment di satu tanggal). Ada beberapa cara menulis filter tanggal. Hasilnya sama, tapi kecepatannya berbeda, dan satu cara yang sering dipakai malah melewatkan data.

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 1 | 2026-01-05 09:00:00 |
| 2 | 2026-01-20 14:00:00 |
| 3 | 2026-03-02 10:00:00 |
| 4 | 2026-03-10 08:00:00 |
| 5 | 2026-03-15 11:00:00 |
| 6 | 2026-03-20 16:00:00 |
| 7 | 2026-03-31 10:00:00 |

Payment bulan Maret adalah id 3 sampai 7. Id 7 terjadi tanggal 31 Maret jam 10:00.

**MySQL:**

```sql
-- lambat: kolom dibungkus fungsi, index di created_at tidak terpakai
SELECT * FROM payments WHERE DATE(created_at) = '2026-03-02';                     -- payment tanggal 2 Maret
SELECT * FROM payments WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 3;   -- payment bulan Maret

-- cepat: rentang setengah terbuka, kolomnya dibiarkan apa adanya
SELECT * FROM payments WHERE created_at >= '2026-03-02' AND created_at < '2026-03-03';   -- tanggal 2 Maret
SELECT * FROM payments WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01';   -- bulan Maret

-- SALAH: id 7 (31 Maret jam 10:00) terlewat
SELECT * FROM payments WHERE created_at BETWEEN '2026-03-01' AND '2026-03-31';
```

**PostgreSQL:**

```sql
-- lambat: kolom dibungkus fungsi atau cast, index di created_at tidak terpakai
SELECT * FROM payments WHERE created_at::date = '2026-03-02';                                          -- payment tanggal 2 Maret
SELECT * FROM payments WHERE EXTRACT(YEAR FROM created_at) = 2026 AND EXTRACT(MONTH FROM created_at) = 3;   -- payment bulan Maret

-- cepat: rentang setengah terbuka, kolomnya dibiarkan apa adanya
SELECT * FROM payments WHERE created_at >= '2026-03-02' AND created_at < '2026-03-03';   -- tanggal 2 Maret
SELECT * FROM payments WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01';   -- bulan Maret

-- SALAH: id 7 (31 Maret jam 10:00) terlewat
SELECT * FROM payments WHERE created_at BETWEEN '2026-03-01' AND '2026-03-31';
```

**GORM (PostgreSQL):**

```go
// input: year, month = bulan yang dicari (2026 dan time.March untuk SQL "bulan Maret" yang cepat di atas)

// semua payment di satu bulan
// lambat (fungsi di kolom, index created_at tidak terpakai):
//   db.Where("EXTRACT(YEAR FROM created_at) = ? AND EXTRACT(MONTH FROM created_at) = ?", year, int(month))

// cepat: hitung batas tanggal di Go, kolomnya dibiarkan apa adanya
start := time.Date(year, month, 1, 0, 0, 0, 0, time.Local)
end := start.AddDate(0, 1, 0) // tanggal 1 bulan berikutnya
var payments []Payment
err := db.Where("created_at >= ? AND created_at < ?", start, end).Find(&payments).Error
```

`AddDate(0, 1, 0)` menambah satu bulan, jadi tidak perlu memikirkan bulan itu punya 28, 30, atau 31 hari. Desember juga aman: `AddDate` dari 1 Desember 2026 menghasilkan 1 Januari 2027.

**Hasil** (query bulan Maret, kolom lain tidak ditampilkan):

| id | created_at |
| --- | --- |
| 3 | 2026-03-02 10:00:00 |
| 4 | 2026-03-10 08:00:00 |
| 5 | 2026-03-15 11:00:00 |
| 6 | 2026-03-20 16:00:00 |
| 7 | 2026-03-31 10:00:00 |

Cara lambat dan cara cepat mengambil baris yang sama: id 3 sampai 7 untuk bulan Maret, dan hanya id 3 untuk tanggal 2 Maret. Bedanya hanya di kecepatan. Sedangkan `BETWEEN '2026-03-01' AND '2026-03-31'` hanya mengambil id 3, 4, 5, 6. Id 7 **terlewat**.

**Kenapa cara lambat itu lambat?** Index di `created_at` menyimpan nilai `created_at` yang sudah diurutkan. Bayangkan buku telepon yang diurutkan berdasarkan nama lengkap. Mencari "nama yang diawali Budi" mudah, tinggal buka bagian B. Tapi mencari "nama yang huruf ketiganya d" tidak terbantu urutan itu, jadi semua halaman harus dibaca. `YEAR(created_at)` sama seperti itu: index tidak menyimpan hasil `YEAR(...)`, jadi database harus menghitung fungsi itu untuk setiap baris, lalu memeriksanya satu per satu.

**Solusinya:** pakai **rentang setengah terbuka**, yaitu `>=` tanggal awal dan `<` tanggal sesudah akhir. Kolomnya dibiarkan apa adanya, jadi database bisa langsung lompat ke `2026-03-01` di index dan berhenti sebelum `2026-04-01`. Kita juga tidak perlu menulis jam `23:59:59` atau memikirkan jumlah hari dalam sebulan.

**Hindari** `BETWEEN '2026-03-01' AND '2026-03-31'` untuk kolom yang berisi tanggal dan jam (`DATETIME`/`TIMESTAMP` di MySQL, `timestamp`/`timestamptz` di PostgreSQL). Batas atasnya dibaca sebagai `2026-03-31 00:00:00`, jadi transaksi di tanggal 31 setelah jam 00:00 (misalnya jam 10 pagi) terlewat.

Bedanya MySQL dan PostgreSQL:

- PostgreSQL tidak punya fungsi `DATE()`, `YEAR()`, dan `MONTH()`. Penggantinya cast `created_at::date` dan `EXTRACT(YEAR FROM created_at)`. Keduanya sama lambatnya, karena alasannya sama: kolomnya dibungkus.
- Bentuk cepat (rentang setengah terbuka) dan jebakan `BETWEEN` sama persis di kedua database.
