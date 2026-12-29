Halaman ini berisi trik untuk mencari peringkat: nilai tertinggi ke-N, data yang seri, N teratas per kelompok, satu baris per kelompok, dan running total. Hampir semuanya memakai **window function**, yaitu fungsi yang menghitung sesuatu dari sekumpulan baris tanpa menggabungkan baris-baris itu menjadi satu (penjelasan lengkapnya ada di [bab Window Function MySQL](#mysql--window-function)).

## 8. Nilai tertinggi ke-N (misalnya kedua)

**Masalahnya:** kita ingin nominal payment tertinggi **kedua**, dihitung dari nilai yang **distinct** (tanpa duplikat). Kalau nominalnya 5000, 5000, 3000, jawabannya 3000, bukan 5000.

**Data:**

`payments` (kolom lain tidak ditampilkan)

| id | amount |
| --- | --- |
| 1 | 5000 |
| 2 | 3000 |
| 3 | 2000 |
| 4 | 5000 |
| 5 | 2000 |
| 6 | 2000 |
| 7 | 1000 |

Nilai distinct-nya 5000, 3000, 2000, 1000, jadi jawabannya **3000**.

**MySQL:**

```sql
-- SALAH: mengembalikan DUA baris teratas, bukan nilai kedua
SELECT DISTINCT * FROM payments ORDER BY amount DESC LIMIT 2;

-- BENAR (cara 1): ambil nilai distinct, lewati 1, ambil 1
SELECT DISTINCT amount FROM payments ORDER BY amount DESC LIMIT 1 OFFSET 1;

-- BENAR (cara 2): DENSE_RANK, sekaligus tampilkan semua payment dengan nilai itu
WITH r AS (
    -- beri peringkat: nominal yang sama dapat nomor yang sama
    SELECT p.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk
    FROM payments p
)
SELECT * FROM r WHERE rnk = 2;

-- BENAR (cara 3): tanpa window function, khusus nilai kedua
SELECT MAX(amount) FROM payments
WHERE amount < (SELECT MAX(amount) FROM payments);
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
// input: n = peringkat yang dicari (2 untuk nilai kedua)

// cara 1: nilai tertinggi ke-n saja
var amounts []int64
err := db.Model(&Payment{}).
	Distinct("amount").
	Order("amount DESC").
	Limit(1).Offset(n - 1). // lewati n-1 nilai teratas
	Pluck("amount", &amounts).Error

// cara 2: semua payment yang nilainya tertinggi ke-n
var rows []RankedPayment
ranked := db.Model(&Payment{}).
	Select("payments.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk")
err = db.Table("(?) AS r", ranked). // subquery dipakai seperti tabel
	Where("rnk = ?", n).
	Scan(&rows).Error

// cara 3: khusus nilai kedua, tanpa window function
var second *int64 // nil kalau tidak ada nilai kedua
err = db.Model(&Payment{}).
	Select("MAX(amount)").
	Where("amount < (?)", db.Model(&Payment{}).Select("MAX(amount)")).
	Scan(&second).Error
```

`Pluck("amount", &amounts)` mengambil satu kolom saja, `amount`, langsung ke slice `[]int64` tanpa struct. SQL-nya: `SELECT DISTINCT "amount" FROM "payments" ORDER BY amount DESC LIMIT 1 OFFSET 1` (untuk `n = 2`). Penjelasan `Pluck` ada di [GORM: Query](#gorm--query). `Pluck` mengisi slice, jadi kalau nilai ke-n tidak ada, `amounts` kosong. Cara 3 memakai `*int64` karena `MAX` dari data kosong menghasilkan `NULL`, jadi `second` tetap `nil`.

Kalau sebuah `*gorm.DB` dimasukkan sebagai argumen (`Table("(?) AS r", ranked)` atau `Where("amount < (?)", ...)`), GORM menulisnya sebagai subquery di dalam tanda kurung. Jadi CTE `WITH r AS (...)` di SQL ditulis GORM sebagai subquery di `FROM`. Hasilnya sama.

Kenapa cara 2 di GORM ditulis dua langkah (`ranked` dulu, baru query luar), tidak satu query saja? Karena `rnk` belum ada saat `WHERE` dijalankan. Urutan kerja database: `FROM` → `WHERE` → window function (`DENSE_RANK`) → hasil. Jadi `rnk` baru dihitung **setelah** `WHERE` selesai.

Kalau digabung jadi satu, `db.Model(&Payment{}).Select("payments.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk").Where("rnk = ?", n)`, GORM membuat `SELECT payments.*, DENSE_RANK() ... AS rnk FROM "payments" WHERE rnk = $1`. Query ini ditolak PostgreSQL dengan error `column "rnk" does not exist`. Menulis `DENSE_RANK() OVER (...)` langsung di `WHERE` juga ditolak, dengan error `window functions are not allowed in WHERE`. MySQL menolak keduanya juga.

Jadi peringkat harus dihitung dulu di query dalam, baru difilter di query luar. Variabel `ranked` hanya supaya mudah dibaca. Query dalam boleh ditulis langsung di dalam `Table("(?) AS r", db.Model(&Payment{}).Select(...))`, dan SQL-nya sama persis. Kalau ingin bentuk `WITH` seperti SQL di atas, pakai `db.Raw("WITH r AS (...) SELECT * FROM r WHERE rnk = ?", n).Scan(&rows)`.

**Hasil:** cara 2

| id | amount | rnk |
| --- | --- | --- |
| 2 | 3000 | 2 |

Kalau ada dua payment dengan nominal 3000, keduanya muncul dengan `rnk` = 2.

Cara 1 dan cara 3 menghasilkan satu angka saja, yaitu `3000`. Query SALAH menghasilkan dua baris dengan nominal 5000 (id 1 dan id 4), bukan nilai tertinggi kedua.

Kenapa query SALAH itu salah: `DISTINCT *` tidak menghapus apa pun, karena setiap baris sudah unik oleh `id`. `DISTINCT` harus diterapkan ke kolom nilainya saja (`DISTINCT amount`). Kalau `DISTINCT` dihilangkan sama sekali (`SELECT amount ... LIMIT 1 OFFSET 1`), hasilnya 5000, karena 5000 muncul dua kali, jadi baris kedua juga 5000.

Cara kerja tiap cara:

- **Cara 1:** `LIMIT 1 OFFSET 1` artinya "lewati 1 baris, lalu ambil 1 baris". `DISTINCT` dipakai supaya nominal yang sama tidak dihitung dua kali. Untuk nilai ke-N, ganti `OFFSET 1` dengan `OFFSET N-1`.
- **Cara 2:** `DENSE_RANK` memberi nomor peringkat. Nominal yang sama dapat nomor yang sama, dan nomor berikutnya tidak melompat. Di data ini: 5000 (id 1 dan 4) dapat 1, 3000 dapat 2, 2000 (tiga baris) dapat 3, 1000 dapat 4. Kalau memakai `RANK`, 3000 dapat nomor 3, karena `RANK` melompati nomor setelah dua baris yang seri. Jadi untuk "nilai ke-N", pakai `DENSE_RANK`.
- **Cara 3:** cari nilai terbesar yang masih lebih kecil dari nilai terbesar. Mudah dibaca, tapi hanya untuk nilai kedua. Untuk nilai ketiga, subquery-nya harus bertumpuk, jadi lebih baik pakai cara 1 atau 2.

**Bedanya MySQL dan PostgreSQL:**

- PostgreSQL juga menerima urutan terbalik `OFFSET 1 LIMIT 1` dan bentuk standar SQL `OFFSET 1 ROWS FETCH FIRST 1 ROWS ONLY`.
- MySQL hanya menerima `LIMIT 1 OFFSET 1` atau bentuk singkatnya `LIMIT 1, 1` (angka pertama adalah offset).

## 9. "Yang tertinggi" bisa lebih dari satu: hati-hati `LIMIT 1`

**Masalahnya:** kita ingin merchant dengan total payment sukses tertinggi. Kalau ada dua merchant yang totalnya sama-sama tertinggi, **keduanya** harus muncul.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Budi |
| 2 | Kopi Sari |
| 3 | Warung Ani |

`payments`

| id | merchant_id | amount | status |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | success |
| 2 | 1 | 30000 | failed |
| 3 | 1 | 30000 | success |
| 4 | 2 | 50000 | success |
| 5 | 2 | 30000 | success |
| 6 | 2 | 20000 | pending |

Hanya payment `success` yang dihitung. Toko Budi 50000 + 30000 = 80000 (payment 2 gagal, tidak ikut). Kopi Sari 50000 + 30000 = 80000 (payment 6 masih pending, tidak ikut). Totalnya seri.

**MySQL:**

```sql
-- KURANG TEPAT: kalau ada dua merchant dengan total sama, satu terpotong
SELECT m.id, m.name, SUM(p.amount) AS total
FROM merchants m JOIN payments p ON p.merchant_id = m.id
WHERE p.status = 'success'
GROUP BY m.id, m.name
ORDER BY total DESC
LIMIT 1;

-- BENAR: semua yang seri ikut
WITH totals AS (
    -- total payment sukses per merchant
    SELECT m.id, m.name, SUM(p.amount) AS total
    FROM merchants m JOIN payments p ON p.merchant_id = m.id
    WHERE p.status = 'success'
    GROUP BY m.id, m.name
)
-- ambil semua merchant yang totalnya sama dengan nilai tertinggi
SELECT * FROM totals
WHERE total = (SELECT MAX(total) FROM totals)
ORDER BY id;
```

**PostgreSQL:**

```sql
-- merchant (bisa lebih dari satu) dengan total sukses tertinggi
SELECT m.id, m.name, SUM(p.amount) AS total
FROM merchants m JOIN payments p ON p.merchant_id = m.id
WHERE p.status = 'success'
GROUP BY m.id, m.name
ORDER BY total DESC
FETCH FIRST 1 ROWS WITH TIES;   -- ambil yang teratas, plus yang totalnya sama
```

Query CTE versi MySQL juga jalan di PostgreSQL.

**GORM (PostgreSQL):**

```go
// GORM tidak punya method untuk FETCH ... WITH TIES, jadi pakai Raw
var top []MerchantTotal
err := db.Raw(`SELECT m.id, m.name, SUM(p.amount) AS total
	FROM merchants m JOIN payments p ON p.merchant_id = m.id
	WHERE p.status = ?
	GROUP BY m.id, m.name
	ORDER BY total DESC
	FETCH FIRST 1 ROWS WITH TIES`, PaymentSuccess).Scan(&top).Error // PaymentSuccess = "success"
```

Hindari `.Order("total DESC").Limit(1)` atau `First` di sini. Keduanya menghasilkan `LIMIT 1`, jadi merchant yang seri ikut terpotong.

**Hasil:**

| id | name | total |
| --- | --- | --- |
| 1 | Toko Budi | 80000 |
| 2 | Kopi Sari | 80000 |

Query `LIMIT 1` hanya mengembalikan satu merchant, bisa Toko Budi, bisa Kopi Sari, tidak pasti. `LIMIT 1` selalu mengambil satu baris saja. Kalau ada dua merchant dengan total yang sama persis, salah satunya terpotong tanpa peringatan.

Warung Ani tidak muncul karena belum punya payment, jadi tidak lolos `JOIN`.

Cara yang benar:

- **CTE + `MAX`:** hitung dulu total setiap merchant di CTE `totals`, cari nilai tertingginya dengan `MAX`, lalu ambil **semua** merchant dengan nilai itu.
- **`FETCH FIRST 1 ROWS WITH TIES`:** mirip `LIMIT 1`, tapi baris lain yang nilai `ORDER BY`-nya **sama** dengan baris terakhir ikut disertakan. Urutan di antara baris yang seri tidak dijamin, jadi Kopi Sari bisa muncul di atas Toko Budi.
- **`RANK()`:** cara lain yang jalan di MySQL dan PostgreSQL adalah `RANK() OVER (ORDER BY total DESC)` lalu ambil yang nomornya 1. `RANK` memberi nomor yang sama untuk nilai yang sama, jadi semua merchant yang seri di posisi teratas dapat nomor 1.

**Cara kerja `FETCH FIRST n ROWS WITH TIES`, langkah demi langkah:**

1. Urutkan baris sesuai `ORDER BY`.
2. Ambil `n` baris pertama, sama seperti `LIMIT n`.
3. Lihat nilai `ORDER BY` di baris ke-`n`, baris terakhir yang terambil.
4. Baris berikutnya yang nilai `ORDER BY`-nya **sama** dengan baris ke-`n` ikut diambil. Berhenti di baris pertama yang nilainya berbeda.

Contohnya dengan tabel `payments` di atas (semua status), diurutkan dari `amount` terbesar:

```sql
SELECT id, amount FROM payments
ORDER BY amount DESC
FETCH FIRST 3 ROWS WITH TIES;
```

Setelah diurutkan, `amount`-nya 50000, 50000, 30000, 30000, 30000, 20000. Tiga baris pertama adalah 50000, 50000, 30000, jadi baris ke-3 bernilai 30000. Dua baris berikutnya juga 30000, jadi ikut diambil. Baris 20000 berbeda, jadi berhenti di situ. Hasilnya 5 baris, bukan 3:

```anim
{
  "title": "FETCH FIRST 3 ROWS WITH TIES, langkah demi langkah",
  "layout": "flow",
  "nodes": [
    {"id": "r1", "label": "50000", "sub": "baris 1"},
    {"id": "r2", "label": "50000", "sub": "baris 2"},
    {"id": "r3", "label": "30000", "sub": "baris 3"},
    {"id": "r4", "label": "30000", "sub": "baris 4"},
    {"id": "r5", "label": "30000", "sub": "baris 5"},
    {"id": "r6", "label": "20000", "sub": "baris 6"}
  ],
  "edges": [
    {"from": "r1", "to": "r2"},
    {"from": "r2", "to": "r3"},
    {"from": "r3", "to": "r4"},
    {"from": "r4", "to": "r5"},
    {"from": "r5", "to": "r6"}
  ],
  "steps": [
    {"nodes": ["r1", "r2", "r3", "r4", "r5", "r6"], "text": "Urutkan baris sesuai `ORDER BY amount DESC`."},
    {"nodes": ["r1", "r2", "r3"], "edges": ["r1>r2", "r2>r3"], "text": "Ambil 3 baris pertama, sama seperti `LIMIT 3`."},
    {"nodes": ["r3"], "text": "Lihat nilai `ORDER BY` di baris ke-3: 30000."},
    {"nodes": ["r4"], "edges": ["r3>r4"], "token": {"edge": "r3>r4", "label": "30000"}, "text": "Baris berikutnya juga 30000, jadi ikut diambil."},
    {"nodes": ["r5"], "edges": ["r4>r5"], "token": {"edge": "r4>r5", "label": "30000"}, "text": "Baris ke-5 juga 30000, ikut diambil."},
    {"nodes": ["r6"], "edges": ["r5>r6"], "text": "Baris 20000 berbeda, jadi berhenti di situ; hasilnya 5 baris, bukan 3."}
  ]
}
```

| id | amount |
| --- | --- |
| 1 | 50000 |
| 4 | 50000 |
| 2 | 30000 |
| 3 | 30000 |
| 5 | 30000 |

Dengan `FETCH FIRST 3 ROWS ONLY` (sama dengan `LIMIT 3`), hasilnya tepat 3 baris, dan payment 30000 mana yang terambil tidak pasti. Dengan `FETCH FIRST 1 ROWS WITH TIES`, hasilnya 2 baris (id 1 dan 4), karena keduanya sama-sama 50000.

Hal yang perlu diingat:

- Yang dibandingkan adalah **semua kolom di `ORDER BY`**. Kalau ditulis `ORDER BY amount DESC, id`, tidak ada dua baris yang seri karena `id` selalu unik, jadi `WITH TIES` bekerja persis seperti `LIMIT`.
- Hasilnya sama dengan memfilter `RANK() OVER (ORDER BY amount DESC) <= n`: semua baris dengan peringkat `n` atau lebih baik.
- `FIRST`/`NEXT` dan `ROW`/`ROWS` boleh ditukar, artinya sama: `FETCH FIRST 1 ROW WITH TIES` = `FETCH NEXT 1 ROWS WITH TIES`.

**Bedanya MySQL dan PostgreSQL:**

- MySQL tidak punya `FETCH FIRST ... WITH TIES`. Pakai CTE + `MAX` atau `RANK()`.
- PostgreSQL punya `WITH TIES` sejak versi 13. `WITH TIES` wajib memakai `ORDER BY`, karena dari situ PostgreSQL tahu baris mana yang dianggap seri.

## 10. Top-N per kelompok

**Masalahnya:** kita ingin 2 payment terbesar di **setiap** merchant. `ORDER BY amount DESC LIMIT 2` tidak cukup, karena itu mengambil 2 teratas dari seluruh tabel, bukan per merchant.

**Data:**

`payments` (kolom lain tidak ditampilkan)

| id | merchant_id | amount |
| --- | --- | --- |
| 1 | 1 | 5000 |
| 2 | 1 | 3000 |
| 3 | 1 | 2000 |
| 4 | 2 | 5000 |
| 5 | 2 | 2000 |
| 6 | 2 | 2000 |
| 7 | 1 | 1000 |

**MySQL:**

```sql
-- 2 payment terbesar per merchant
WITH ranked AS (
    -- beri nomor 1, 2, 3... per merchant, mulai dari amount terbesar
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn
    FROM payments p
)
SELECT * FROM ranked
WHERE rn <= 2   -- ambil 2 teratas tiap merchant
ORDER BY merchant_id, rn;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
// input: n = jumlah payment teratas per merchant (2 di contoh ini)

// n payment terbesar per merchant
var rows []RankedRow
ranked := db.Model(&Payment{}).
	Select("payments.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn")
err := db.Table("(?) AS ranked", ranked). // subquery dipakai seperti tabel
	Where("rn <= ?", n).
	Order("merchant_id, rn").
	Scan(&rows).Error
```

Sama seperti trik 8, CTE `ranked` ditulis GORM sebagai subquery di `FROM`. Hasilnya sama.

**Hasil:** (kolom lain tidak ditampilkan)

| id | merchant_id | amount | rn |
| --- | --- | --- | --- |
| 1 | 1 | 5000 | 1 |
| 2 | 1 | 3000 | 2 |
| 4 | 2 | 5000 | 1 |
| 5 | 2 | 2000 | 2 |

Caranya: beri nomor urut di setiap kelompok dengan `ROW_NUMBER`, lalu ambil nomor yang diinginkan.

- `PARTITION BY merchant_id` membuat nomornya mulai lagi dari 1 untuk setiap merchant.
- `ORDER BY amount DESC` membuat nomor 1 jatuh ke amount terbesar.
- Window function tidak bisa ditaruh di `WHERE`, karena `WHERE` dijalankan sebelum window function dihitung. Jadi nomornya dibuat dulu di CTE, lalu difilter di luar.

Payment 5 dan 6 sama-sama 2000. Yang dipilih id 5 karena `id` ikut di `ORDER BY` window, jadi yang lebih kecil dapat nomor lebih dulu. Tanpa `id`, database bebas memilih salah satunya, dan hasilnya bisa berubah-ubah.

Kalau yang seri di batas harus ikut semua, ganti `ROW_NUMBER` dengan `RANK` atau `DENSE_RANK` (lihat trik 9). Dengan `RANK`, merchant 2 mendapat tiga baris: payment 4, 5, dan 6, karena payment 5 dan 6 sama-sama dapat nomor 2.

Cara lain adalah `JOIN LATERAL` dengan `LIMIT 2` per merchant, yang ada di PostgreSQL dan MySQL (sejak 8.0.14). Cara ini cepat kalau ada index yang cocok. Contohnya ada di [bab Fitur Khusus PostgreSQL](#postgresql--fitur-khusus).

## 11. Satu baris per kelompok (data terakhir per customer)

**Masalahnya:** kita ingin payment **terakhir** dari setiap customer, satu baris per customer.

**Data:**

`payments` (kolom lain tidak ditampilkan)

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 1 | 1 | 5000 | 2026-01-05 09:00:00 |
| 2 | 2 | 3000 | 2026-01-20 14:00:00 |
| 3 | 1 | 2000 | 2026-03-02 10:00:00 |
| 4 | 2 | 5000 | 2026-03-10 08:00:00 |
| 5 | 4 | 2000 | 2026-03-15 11:00:00 |
| 6 | 1 | 2000 | 2026-03-20 16:00:00 |
| 7 | 2 | 1000 | 2026-03-31 10:00:00 |

**MySQL:**

```sql
-- payment terakhir setiap customer
WITH latest AS (
    -- nomor 1 = payment paling baru tiap customer
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn
    FROM payments p
)
SELECT * FROM latest
WHERE rn = 1   -- ambil yang paling baru saja
ORDER BY customer_id;
```

**PostgreSQL:**

```sql
-- payment terakhir setiap customer
SELECT DISTINCT ON (customer_id) *                -- ambil satu baris per customer
FROM payments
ORDER BY customer_id, created_at DESC, id DESC;   -- terbaru di atas, jadi itu yang diambil
```

Query `ROW_NUMBER` versi MySQL juga jalan di PostgreSQL.

**GORM (PostgreSQL):**

```go
var latest []Payment
err := db.Select("DISTINCT ON (customer_id) *"). // satu baris per customer
	Order("customer_id, created_at DESC, id DESC"). // terbaru di atas
	Find(&latest).Error
```

GORM tidak punya method untuk `DISTINCT ON` (`Distinct()` hanya menghasilkan `DISTINCT` biasa), jadi ditulis di `Select`. Hasilnya baris `payments` utuh, jadi bisa pakai `Find`.

**Hasil:** (kolom lain tidak ditampilkan)

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 6 | 1 | 2000 | 2026-03-20 16:00:00 |
| 7 | 2 | 1000 | 2026-03-31 10:00:00 |
| 5 | 4 | 2000 | 2026-03-15 11:00:00 |

Versi MySQL punya satu kolom tambahan, `rn`, yang isinya 1 di setiap baris.

Customer 1 punya 3 payment (id 1, 3, 6), yang terbaru id 6. Customer 2 juga punya 3 (id 2, 4, 7), yang terbaru id 7. Customer 4 hanya punya id 5. Customer yang belum punya payment (misalnya customer 3) tidak muncul.

- **`ROW_NUMBER`:** sama seperti trik 10, tapi diurutkan `created_at DESC`, jadi nomor 1 adalah payment terbaru. Lalu ambil `rn = 1`.
- **`DISTINCT ON (customer_id)`:** urutkan data dulu dengan `ORDER BY`, lalu untuk setiap `customer_id` ambil **baris pertama saja**. Karena diurutkan `created_at DESC`, baris pertama adalah payment terbaru. `ORDER BY` harus diawali kolom yang sama dengan isi `DISTINCT ON` (di sini `customer_id`).

`id DESC` ditambahkan supaya hasilnya pasti kalau ada dua payment dengan waktu yang sama.

`DISTINCT ON` lebih singkat daripada `ROW_NUMBER` + CTE. Tapi `DISTINCT ON` hanya bisa mengambil 1 baris per kelompok. Untuk lebih dari 1 baris per kelompok, pakai cara trik 10.

Kalau ada payment tamu (`customer_id` NULL), semua payment tamu dianggap satu kelompok, jadi ikut muncul satu baris dengan `customer_id` NULL. Tambahkan `WHERE customer_id IS NOT NULL` kalau baris itu tidak diinginkan.

**Bedanya MySQL dan PostgreSQL:**

- MySQL tidak punya `DISTINCT ON`. Pakai `ROW_NUMBER()` lalu ambil `rn = 1`.
- PostgreSQL bisa memakai keduanya. `DISTINCT ON` lebih singkat ditulis.

## 12. Running total, selisih, dan pertumbuhan (`SUM OVER`, `LAG`)

**Masalahnya:** untuk setiap user, kita ingin melihat order `PAID` urut waktu, lengkap dengan tiga angka tambahan:

- **Running total**: total yang terus bertambah dari baris ke baris.
- **Selisih**: nilai baris ini dikurangi nilai baris sebelumnya. Nilai baris sebelumnya diambil dengan `LAG`.
- **Pertumbuhan**: selisih itu dalam persen dari nilai sebelumnya.

**Data:**

`orders`

| id | user_id | status | total_amount | ordered_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | PAID | 100 | 2026-03-01 09:00:00 |
| 2 | 1 | PAID | 50 | 2026-03-05 10:00:00 |
| 3 | 2 | PENDING | 75 | 2026-03-02 11:00:00 |
| 4 | 1 | PAID | 120 | 2026-03-08 13:00:00 |
| 5 | 2 | PAID | 30 | 2026-03-09 15:00:00 |

**MySQL:**

```sql
-- running total, selisih, dan pertumbuhan order PAID per user, urut waktu
SELECT id, user_id, ordered_at, total_amount,
       -- jumlahkan total_amount dari order pertama sampai baris ini
       SUM(total_amount) OVER w AS running_total,
       -- selisih dengan order sebelumnya milik user yang sama
       total_amount - LAG(total_amount) OVER w AS diff_prev,
       -- selisih dalam persen; NULLIF supaya tidak membagi dengan 0
       ROUND(100.0 * (total_amount - LAG(total_amount) OVER w)
             / NULLIF(LAG(total_amount) OVER w, 0), 1) AS growth_pct
FROM orders
WHERE status = 'PAID'
WINDOW w AS (PARTITION BY user_id ORDER BY ordered_at, id)   -- window bernama w, dipakai ulang di atas
ORDER BY user_id, ordered_at, id;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
// query builder GORM tidak punya tempat untuk klausa WINDOW, jadi pakai Raw
var rows []OrderRunning
err := db.Raw(`SELECT id, user_id, ordered_at, total_amount,
		SUM(total_amount) OVER w AS running_total,
		total_amount - LAG(total_amount) OVER w AS diff_prev,
		ROUND(100.0 * (total_amount - LAG(total_amount) OVER w)
			/ NULLIF(LAG(total_amount) OVER w, 0), 1) AS growth_pct
	FROM orders
	WHERE status = ?
	WINDOW w AS (PARTITION BY user_id ORDER BY ordered_at, id)
	ORDER BY user_id, ordered_at, id`, OrderPaid).Scan(&rows).Error // OrderPaid = "PAID"
```

**Hasil:** (order 3 tidak ikut karena masih `PENDING`; kolom `ordered_at` tidak ditampilkan)

| id | user_id | total_amount | running_total | diff_prev | growth_pct |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 100 | 100 | NULL | NULL |
| 2 | 1 | 50 | 150 | -50 | -50.0 |
| 4 | 1 | 120 | 270 | 70 | 140.0 |
| 5 | 2 | 30 | 30 | NULL | NULL |

Cara membaca hasilnya:

- `running_total` user 1: 100, lalu 100 + 50 = 150, lalu 150 + 120 = 270. Untuk user 2, hitungannya mulai lagi dari awal karena `PARTITION BY user_id`.
- `diff_prev` dan `growth_pct` NULL di order pertama setiap user, karena belum ada order sebelumnya.
- `growth_pct` order 2: turun 50 dari 100, jadi -50.0%. Order 4: naik 70 dari 50, jadi 140.0%.

Beberapa detail di query:

- `WINDOW w AS (...)` memberi nama pada definisi window, supaya `PARTITION BY user_id ORDER BY ordered_at, id` tidak ditulis empat kali.
- Pakai `100.0`, bukan `100`, supaya pembagiannya tidak menjadi pembagian bilangan bulat (lihat trik 4).
- `NULLIF(x, 0)` mengubah 0 menjadi NULL. Kalau order sebelumnya bernilai 0, hasilnya NULL, bukan error.
- `id` ditambahkan di `ORDER BY` window. Tanpa `id`, dua order dengan `ordered_at` yang sama dianggap "seri" dan dijumlahkan bersamaan, jadi keduanya dapat running total yang sama (penjelasannya ada di [bab Window Function MySQL](#mysql--window-function), bagian Frame).

**Bedanya MySQL dan PostgreSQL:**

- Kalau `NULLIF` tidak dipakai dan nilai sebelumnya 0, MySQL mengembalikan NULL (dengan warning), sedangkan PostgreSQL langsung error `division by zero`. Dengan `NULLIF`, keduanya mengembalikan NULL.
