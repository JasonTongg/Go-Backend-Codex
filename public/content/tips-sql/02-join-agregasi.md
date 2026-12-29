Halaman ini berisi trik untuk `JOIN` dan agregasi. **Agregasi** adalah fungsi yang meringkas banyak baris menjadi satu angka, misalnya `COUNT`, `SUM`, dan `AVG`. Kebanyakan jebakannya ada di tiga tempat: baris yang isinya NULL, baris yang hilang dari hasil, dan pembagian angka.

## 1. "Termasuk yang nol": `LEFT JOIN` + `COUNT(kolom)`

**Masalahnya:** tampilkan **semua** merchant beserta jumlah payment-nya, termasuk merchant yang belum punya payment sama sekali (jumlahnya 0).

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Andi |
| 2 | Toko Budi |
| 3 | Toko Citra |

`payments`

| id | merchant_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 1 |
| 4 | 2 |
| 5 | 2 |
| 6 | 2 |
| 7 | 1 |

Toko Citra (id 3) belum punya payment sama sekali.

**MySQL:**

```sql
-- SALAH: INNER JOIN membuang merchant tanpa payment
SELECT m.name, COUNT(*) AS total_payment
FROM payments p
JOIN merchants m ON m.id = p.merchant_id
GROUP BY m.id, m.name;

-- SALAH: COUNT(*) menghitung baris NULL hasil LEFT JOIN → merchant tanpa payment dapat 1
SELECT m.name, COUNT(*) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id, m.name;

-- BENAR: COUNT(p.id) melewati NULL, merchant tanpa payment dapat 0
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- semua merchant tetap muncul
GROUP BY m.id, m.name
ORDER BY m.id;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
var rows []MerchantCount
err := db.Table("merchants m").
	// COUNT(p.id), bukan COUNT(*)
	Select("m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id"). // semua merchant tetap muncul
	Group("m.id, m.name").
	Order("m.id").
	Scan(&rows).Error
```

`Scan` dipakai (bukan `Find`) karena hasilnya bukan baris `merchants` utuh, melainkan nama dan hitungan.

**Hasil:**

| name | total_payment |
| --- | --- |
| Toko Andi | 4 |
| Toko Budi | 3 |
| Toko Citra | **0** |

Dengan query SALAH pertama (`JOIN`), Toko Citra tidak muncul. Dengan query SALAH kedua (`COUNT(*)`), Toko Citra malah tertulis 1.

Kenapa dua query pertama salah:

- **`INNER JOIN`** (`JOIN` biasa) hanya mengambil merchant yang punya pasangan di `payments`. Merchant tanpa payment hilang dari hasil.
- **`LEFT JOIN`** mengambil **semua** baris dari tabel kiri (`merchants`), walaupun tidak punya pasangan di tabel kanan (`payments`).
- **`COUNT(*)`** menghitung **baris**. `LEFT JOIN` tetap membuat satu baris untuk merchant tanpa payment (dengan kolom payment berisi NULL), jadi merchant itu terhitung 1, bukan 0.
- **`COUNT(p.id)`** hanya menghitung nilai yang **bukan NULL**, jadi merchant tanpa payment mendapat 0.

Supaya kelihatan, ini isi tabel setelah `LEFT JOIN`, **sebelum** dihitung per merchant:

| m.name | p.id | dihitung `COUNT(*)`? | dihitung `COUNT(p.id)`? |
| --- | --- | --- | --- |
| Toko Andi | 1 | ✅ | ✅ |
| Toko Andi | 2 | ✅ | ✅ |
| Toko Andi | 3 | ✅ | ✅ |
| Toko Andi | 7 | ✅ | ✅ |
| Toko Budi | 4 | ✅ | ✅ |
| Toko Budi | 5 | ✅ | ✅ |
| Toko Budi | 6 | ✅ | ✅ |
| Toko Citra | NULL | ✅ | ❌ |

Toko Citra tidak punya payment, tapi `LEFT JOIN` tetap menulis **satu baris** untuknya, supaya Toko Citra muncul di hasil. Karena tidak ada pasangannya, kolom dari `payments` di baris itu diisi NULL.

- `COUNT(*)` bertanya "ada berapa **baris**?". Toko Citra punya satu baris, jadi hasilnya 1, padahal payment-nya 0.
- `COUNT(p.id)` bertanya "ada berapa **`p.id` yang bukan NULL**?". Di baris Toko Citra, `p.id` NULL, jadi tidak dihitung. Hasilnya 0, dan ini yang benar.

Analoginya seperti daftar belanja per orang. Citra tidak beli apa-apa, tapi namanya tetap ditulis di daftar dengan kolom barang kosong. Menghitung baris berarti menghitung nama, jadi Citra terhitung 1. Menghitung barang yang benar-benar ada membuat Citra terhitung 0.

Trik: tabel yang semua barisnya harus muncul ditaruh di **kiri** `LEFT JOIN`, lalu hitung kolom dari tabel **kanan**. Kenapa `GROUP BY`-nya memakai `m.id` dan bukan hanya `m.name` dibahas di trik 6.

## 2. Filter tabel kanan di `ON`, bukan `WHERE`

**Masalahnya:** hitung jumlah order **PAID** per user. User yang tidak punya order PAID tetap tampil dengan angka 0. Setelah itu, dengan aturan yang sama, hitung jumlah barang terjual per produk, hanya dari order PAID.

**Data:**

`users`

| id | name |
| --- | --- |
| 1 | Ani |
| 2 | Beni |
| 3 | Caca |

`orders`

| id | user_id | status |
| --- | --- | --- |
| 1 | 1 | PAID |
| 2 | 1 | PAID |
| 3 | 2 | PENDING |
| 4 | 1 | PAID |
| 5 | 2 | PAID |

`products`

| id | name |
| --- | --- |
| 1 | Kopi |
| 2 | Teh |
| 3 | Roti |

`order_details`

| order_id | product_id | quantity |
| --- | --- | --- |
| 1 | 1 | 2 |
| 3 | 1 | 5 |
| 2 | 2 | 1 |
| 5 | 2 | 3 |

Caca belum punya order. Order 3 masih `PENDING`, order lainnya PAID. Roti belum pernah dibeli.

**MySQL:**

```sql
-- 1) jumlah order PAID per user, user tanpa order PAID tetap muncul (0)
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- filter di ON: user tetap muncul
GROUP BY u.id, u.name
ORDER BY u.id;

-- 2) join berantai: jumlah terjual per produk, hanya dari order PAID, produk yang belum terjual tetap 0
SELECT pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold
FROM products pr
LEFT JOIN order_details od ON od.product_id = pr.id   -- semua produk tetap muncul
LEFT JOIN orders o ON o.id = od.order_id AND o.status = 'PAID'   -- hanya pasangkan order PAID
GROUP BY pr.id, pr.name
ORDER BY pr.id;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
var users []UserPaid
err := db.Table("users u").
	Select("u.name, COUNT(o.id) AS paid_orders").
	// filter status ikut di string Joins (bagian ON), bukan di Where
	Joins("LEFT JOIN orders o ON o.user_id = u.id AND o.status = ?", OrderPaid). // OrderPaid = "PAID"
	Group("u.id, u.name").
	Order("u.id").
	Scan(&users).Error

var products []ProductSold
err = db.Table("products pr").
	Select("pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold").
	Joins("LEFT JOIN order_details od ON od.product_id = pr.id"). // semua produk tetap muncul
	// hanya pasangkan order PAID
	Joins("LEFT JOIN orders o ON o.id = od.order_id AND o.status = ?", OrderPaid). // OrderPaid = "PAID"
	Group("pr.id, pr.name").
	Order("pr.id").
	Scan(&products).Error
```

`OrderPaid` adalah konstanta berisi teks `"PAID"`, dibuat di [bab Pengantar](#tips-sql--pengantar) supaya tidak salah ketik di banyak tempat. Jadi `o.status = ?` dengan nilai `OrderPaid` sama dengan `o.status = 'PAID'` di SQL.

Jangan pindahkan filter ini ke `.Where("o.status = ?", OrderPaid)`. GORM menaruhnya di `WHERE`, dan user tanpa order PAID hilang dari hasil (alasannya dijelaskan di bawah tabel hasil).

**Hasil:**

| name | paid_orders |
| --- | --- |
| Ani | 3 |
| Beni | 1 |
| Caca | **0** |

Query kedua (join berantai) menghasilkan Kopi 2, Teh 4, Roti 0.

Kalau `o.status = 'PAID'` dipindah ke `WHERE`, Caca **hilang** dari hasil, tinggal Ani 3 dan Beni 1 (lihat juga [bab Relasi, Join & Desain Tabel MySQL](#mysql--relasi-join)). Alasannya:

- `WHERE` dijalankan **setelah** join.
- Baris Caca (tidak punya order) punya `o.status` = NULL, jadi tidak lolos `= 'PAID'` dan ikut terbuang.
- Akibatnya `LEFT JOIN` berubah jadi seperti `INNER JOIN`.

Kalau syaratnya di `ON`, syarat itu hanya memengaruhi baris mana yang **dipasangkan**, bukan user mana yang **tampil**. Order 3 (`PENDING`) tidak dipasangkan ke Beni, tapi Beni tetap muncul dengan order PAID-nya.

Hal yang sama berlaku untuk join berantai (join lebih dari dua tabel), seperti query kedua. Di sana ada jebakan tambahan:

- `od.quantity` dari order yang **bukan** PAID tetap ikut ter-join, karena join ke `order_details` tidak tahu status order-nya.
- Karena itu quantity hanya dijumlahkan kalau `o.id` ada (artinya order-nya PAID).
- Kalau langsung `SUM(od.quantity)`, Kopi menjadi 7, karena 5 dari order 3 yang masih `PENDING` ikut terhitung.

Cara lain yang lebih rapi: join `orders` dan `order_details` di dalam subquery dulu (hanya order PAID), lalu `LEFT JOIN` hasilnya ke `products`.

**Bedanya MySQL dan PostgreSQL:**

- Query-nya sama dan hasilnya sama.
- Di PostgreSQL, `SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END)` boleh juga ditulis `SUM(od.quantity) FILTER (WHERE o.id IS NOT NULL)` (lihat trik 3). MySQL tidak punya `FILTER`.

## 3. Banyak hitungan dalam satu query (conditional aggregation)

**Masalahnya:** dalam satu query, kita ingin tahu per merchant: total payment, jumlah yang sukses, jumlah yang gagal, nominal sukses, dan persentase sukses. Merchant yang belum punya payment tetap tampil.

Caranya disebut **conditional aggregation**: syaratnya ditaruh di dalam fungsi agregat, jadi satu query bisa menghasilkan banyak angka sekaligus.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Andi |
| 2 | Toko Budi |
| 3 | Toko Citra |

`payments`

| id | merchant_id | amount | status |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | success |
| 2 | 1 | 30000 | failed |
| 3 | 1 | 20000 | success |
| 4 | 2 | 50000 | success |
| 5 | 2 | 20000 | failed |
| 6 | 2 | 20000 | success |
| 7 | 1 | 10000 | pending |

Toko Citra (id 3) belum punya payment.

**MySQL:**

```sql
-- total, sukses, gagal, nominal, dan rasio sukses per merchant
SELECT
    m.id, m.name,
    COUNT(p.id)                                   AS total,
    COALESCE(SUM(p.status = 'success'), 0)        AS success_count,   -- jumlah payment sukses
    COALESCE(SUM(p.status = 'failed'), 0)         AS failed_count,    -- jumlah payment gagal
    -- total nominal dari payment sukses
    COALESCE(SUM(IF(p.status = 'success', p.amount, 0)), 0) AS success_amount,
    ROUND(AVG(p.status = 'success') * 100, 1)     AS success_rate_pct   -- persen payment sukses
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap muncul
GROUP BY m.id, m.name
ORDER BY m.id;
```

**PostgreSQL:**

```sql
-- ringkasan payment per merchant dalam satu query
SELECT
    m.id, m.name,
    COUNT(p.id)                                                     AS total,
    COUNT(*) FILTER (WHERE p.status = 'success')                    AS success_count,
    COUNT(*) FILTER (WHERE p.status = 'failed')                     AS failed_count,
    COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0)  AS success_amount,
    -- persentase sukses; NULLIF mencegah error pembagian dengan nol
    round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap muncul
GROUP BY m.id, m.name
ORDER BY m.id;
```

**GORM (PostgreSQL):**

```go
var rows []MerchantSummary
err := db.Table("merchants m").
	Select(`m.id, m.name,
		COUNT(p.id) AS total,
		COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,
		COUNT(*) FILTER (WHERE p.status = 'failed') AS failed_count,
		COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount,
		round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct`).
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id, m.name").
	Order("m.id").
	Scan(&rows).Error
```

GORM tidak punya method khusus untuk `FILTER`, jadi ekspresinya ditulis langsung di `Select`. String dengan backtick (`` ` ``) boleh lebih dari satu baris. Field `SuccessRatePct` di `MerchantSummary` memakai pointer supaya NULL (Toko Citra) terbaca sebagai `nil`, bukan 0.

**Hasil:**

| id | name | total | success_count | failed_count | success_amount | success_rate_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Toko Andi | 4 | 2 | 1 | 70000 | 50.0 |
| 2 | Toko Budi | 3 | 2 | 1 | 70000 | 66.7 |
| 3 | Toko Citra | 0 | 0 | 0 | 0 | NULL |

Toko Citra tidak punya payment, jadi persentasenya NULL, bukan 0 dan bukan error.

Cara kerja versi MySQL:

- Di MySQL, perbandingan seperti `p.status = 'success'` bernilai **1** (benar) atau **0** (salah).
- Jadi `SUM(p.status = 'success')` = jumlah baris yang cocok (menjumlahkan angka 1).
- `AVG(p.status = 'success')` = rasionya, angka 0 sampai 1. Dikali 100 supaya jadi persen.
- `IF(syarat, a, b)` artinya "kalau syarat benar pakai `a`, kalau tidak pakai `b`". Jadi `SUM(IF(p.status = 'success', p.amount, 0))` hanya menjumlahkan nominal payment yang sukses.
- Merchant tanpa payment menghasilkan NULL di `SUM` dan `AVG`, karena semua barisnya NULL. Makanya `SUM` dibungkus `COALESCE` supaya menjadi 0 (lihat trik 7).

Cara kerja versi PostgreSQL:

- `COUNT(*) FILTER (WHERE p.status = 'success')` artinya "hitung baris, tapi hanya yang statusnya `success`". Untuk merchant tanpa payment, hasilnya 0, jadi tidak perlu `COALESCE`.
- `SUM(p.amount) FILTER (...)` tetap NULL kalau tidak ada baris yang cocok, jadi tetap dibungkus `COALESCE`.
- `NULLIF(COUNT(p.id), 0)` mengubah 0 menjadi NULL. Gunanya mencegah error *division by zero* (pembagian dengan nol). Angka dibagi NULL hasilnya NULL, bukan error.
- `100.0` ditulis di depan supaya pembagiannya desimal, bukan bilangan bulat (lihat trik 4).

Versi yang jalan di kedua database: `COUNT(CASE WHEN p.status = 'success' THEN 1 END)`. `CASE` tanpa `ELSE` menghasilkan NULL kalau syaratnya tidak cocok, dan `COUNT` tidak menghitung NULL.

Perhatikan: soal "total **nominal** sukses per merchant" butuh `SUM(p.amount)`, bukan `COUNT(*)`. "Nominal" = jumlah uang, bukan jumlah transaksi.

**Bedanya MySQL dan PostgreSQL:**

- Di PostgreSQL, hasil perbandingan adalah boolean (`true`/`false`), bukan 1/0. Trik MySQL `SUM(p.status = 'success')` **error** di PostgreSQL, karena tidak ada `sum(boolean)`. Kalau tetap ingin gaya ini, ubah dulu ke angka: `SUM((p.status = 'success')::int)`.
- `IF()` hanya ada di MySQL. Di PostgreSQL, pakai `FILTER` atau `CASE WHEN ... THEN ... ELSE ... END`.
- `FILTER` hanya ada di PostgreSQL. MySQL 8 tidak punya `FILTER`.
- Pembagian dengan nol: di MySQL, `SELECT` menghasilkan NULL (dengan warning), sedangkan di PostgreSQL langsung error. Karena itu versi PostgreSQL memakai `NULLIF`.

## 4. Jebakan pembagian integer

**Masalahnya:** query persentase hasilnya selalu 0 (atau 100), padahal datanya jelas tidak begitu. Contohnya: berapa persen payment yang sukses?

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | failed |
| 6 | success |
| 7 | pending |

Ada 4 payment sukses dari 7 payment.

**MySQL:**

```sql
-- BENAR: di MySQL, / selalu menghasilkan desimal
SELECT ROUND(SUM(status = 'success') / COUNT(*) * 100, 2) AS success_pct FROM payments;

-- SALAH: DIV adalah pembagian bilangan bulat, 4 DIV 7 = 0, lalu 0 * 100 = 0
SELECT SUM(status = 'success') DIV COUNT(*) * 100 AS success_pct FROM payments;
```

**PostgreSQL:**

```sql
-- SALAH: 4 / 7 dihitung sebagai bilangan bulat = 0, lalu 0 * 100 = 0
SELECT COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) * 100 AS success_pct FROM payments;

-- BENAR: kalikan 100.0 di depan, supaya angkanya desimal sebelum dibagi
SELECT 100.0 * COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) AS success_pct FROM payments;

-- BENAR juga: ubah ke numeric dulu, lalu bulatkan 2 angka di belakang koma
SELECT round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) AS success_pct FROM payments;
```

**GORM (PostgreSQL):**

```go
var pct float64 // float, supaya angka di belakang koma tidak hilang
err := db.Model(&Payment{}).
	Select("round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) AS success_pct").
	Scan(&pct).Error // pct = 57.14
```

**Kenapa pakai `db.Model(&Payment{})`, padahal yang diambil cuma satu angka?**

`Model` di sini **bukan** untuk menampung hasil, tetapi untuk memberi tahu GORM **tabel mana** yang dibaca. GORM mengambil nama tabelnya dari struct `Payment`, yaitu `payments`, lalu menulisnya sebagai `FROM "payments"`. `COUNT(*)` di dalam `Select` butuh tabel ini, karena yang dihitung adalah baris di `payments`. Hasilnya sendiri ditampung oleh `Scan(&pct)`.

- `db.Model(&Payment{}).Select(...).Scan(&pct)` dan `db.Table("payments").Select(...).Scan(&pct)` sama-sama menghasilkan `SELECT ... FROM "payments"`.
- `db.Select(...).Scan(&pct)` menghasilkan `SELECT ... FROM` tanpa nama tabel, dan gagal dengan error `unsupported data type`. `pct` cuma `float64` biasa, bukan struct model, jadi GORM tidak bisa menebak nama tabel dari situ.

Untuk query ini `Model` dan `Table` sama saja, karena `Payment` tidak punya soft delete. Bedanya baru terasa di update, delete, dan tabel dengan `DeletedAt`. Lihat [`Model` vs `Table`](#gorm--model-tag) di bab GORM Model & Tag.

Jebakan yang sama ada di Go: kalau hasilnya ditampung ke `int64`, komanya hilang. Menghitung `success / total * 100` dengan dua `int64` di Go juga menghasilkan 0.

**Hasil:**

| success_pct |
| --- |
| 57.14 |

Ini hasil query BENAR di MySQL, query ketiga di PostgreSQL, dan GORM. Query lainnya:

- Query `DIV` di MySQL dan query pertama di PostgreSQL menghasilkan `0`.
- Query kedua di PostgreSQL menghasilkan `57.1428...` dengan banyak angka di belakang koma, karena tidak dibulatkan.

Query pertama di PostgreSQL salah karena `4 / 7` dihitung duluan sebagai bilangan bulat, hasilnya `0`, lalu `0 * 100` tetap `0`.

Penyebabnya: di PostgreSQL, **bilangan bulat dibagi bilangan bulat hasilnya bilangan bulat**, sisa komanya dibuang. `COUNT(*)` menghasilkan bilangan bulat, jadi pembagian dua `COUNT` kena jebakan ini.

Solusinya: kalikan dengan `100.0` **di depan** (supaya angkanya jadi desimal sebelum dibagi), atau ubah ke `numeric` dengan `::numeric`. Urutannya penting. `4 / 7 * 100.0` tetap 0, karena `4 / 7` sudah dihitung duluan.

**Kenapa `::numeric` aman, dan kenapa letaknya penting?**

Aturannya: **tipe hasil pembagian ditentukan oleh tipe angka yang dibagi.**

- `integer / integer` hasilnya `integer`. Angka di belakang koma **dibuang**, bukan dibulatkan. Jadi `4 / 7` = `0`, dan `6 / 7` juga `0`.
- `numeric / integer` hasilnya `numeric`. PostgreSQL ikut mengubah angka integer-nya menjadi `numeric` dulu, jadi angka di belakang koma tetap ada.

Jadi cukup **salah satu** angka yang bertipe `numeric`, asalkan cast-nya terjadi **sebelum** pembagian. `::` dikerjakan lebih dulu daripada `/`, sehingga `COUNT(*) FILTER (...)::numeric / COUNT(*)` artinya "ubah hasil COUNT ke `numeric`, baru dibagi". Langkah demi langkah dengan data di atas:

| Langkah | Yang dihitung | Tipe | Hasil |
| --- | --- | --- | --- |
| 1 | `COUNT(*) FILTER (WHERE status = 'success')` | integer | 4 |
| 2 | `4::numeric` | numeric | 4 |
| 3 | `4 / 7` (`COUNT(*)` = 7) | numeric | 0.571428… |
| 4 | `× 100` | numeric | 57.142857… |
| 5 | `round(..., 2)` | numeric | 57.14 |

Cast ini aman karena mengubah integer ke `numeric` tidak mengubah nilainya sama sekali: `4` tetap tepat `4`, karena `numeric` bisa menyimpan bilangan bulat apa pun dengan pasti. Beda dengan cast ke `double precision`, yang hasilnya angka perkiraan, dan `round(x, 2)` juga tidak menerima double.

Kalau cast-nya diletakkan **setelah** pembagian, misalnya `(COUNT(*) FILTER (...) / COUNT(*))::numeric`, hasilnya tetap `0`. Pembagian integer sudah terjadi duluan dan angka di belakang koma sudah terbuang, jadi yang diubah ke `numeric` adalah angka `0`.

Di MySQL jebakan ini tidak ada. Operator `/` selalu menghasilkan desimal, misalnya `SELECT 4 / 7` menghasilkan `0.5714`. Kalau memang ingin pembagian bilangan bulat, MySQL memakai operator `DIV`: `SELECT 4 DIV 7` menghasilkan `0`.

**Bedanya MySQL dan PostgreSQL:**

- MySQL: `4 / 7` = `0.5714`, dan `4 DIV 7` = `0`.
- PostgreSQL: `4 / 7` = `0`. Supaya desimal, tulis `4.0 / 7` atau `4::numeric / 7`.
- Query persentase yang benar di MySQL bisa diam-diam menjadi 0 setelah dipindah ke PostgreSQL, tanpa error. Biasakan menulis `100.0 *` di depan pembagian. Cara ini benar di kedua database.

## 5. Persentase dari total: `SUM(COUNT(*)) OVER ()`

**Masalahnya:** kita ingin jumlah payment per status, sekaligus persentasenya terhadap semua payment.

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | failed |
| 6 | success |
| 7 | pending |

Sama dengan trik 4. Totalnya 7 payment: 4 `success`, 2 `failed`, dan 1 `pending`.

**MySQL:**

```sql
-- jumlah payment per status dan persentasenya dari total
SELECT status, COUNT(*) AS total,
       -- bagi jumlah status ini dengan total semua status, jadikan persen
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM payments
GROUP BY status
ORDER BY total DESC;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
var rows []StatusShare
err := db.Model(&Payment{}).
	Select("status, COUNT(*) AS total, ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage").
	Group("status").
	Order("total DESC").
	Scan(&rows).Error
```

**Hasil:**

| status | total | percentage |
| --- | --- | --- |
| success | 4 | 57.14 |
| failed | 2 | 28.57 |
| pending | 1 | 14.29 |

Total semua status = 7, jadi `success` = 4 / 7 × 100 = 57.14.

**Untuk apa `SUM(COUNT(*)) OVER ()`?**

Untuk mendapatkan **total semua payment (7)** di setiap baris, padahal barisnya sudah dikelompokkan per status. Persen butuh dua angka: jumlah status itu (misalnya 4) dan total semuanya (7). Setelah `GROUP BY`, setiap baris hanya tahu jumlahnya sendiri. Baris `success` tahu angka 4, tapi tidak tahu bahwa totalnya 7. `SUM(COUNT(*)) OVER ()` yang memberi tahu angka 7 itu.

Bacanya dari dalam ke luar:

1. `GROUP BY status` dan `COUNT(*)` mengelompokkan payment per status: `success` 4, `failed` 2, `pending` 1. Hasilnya tinggal 3 baris.
2. `SUM(COUNT(*)) OVER ()` menjumlahkan kolom `COUNT(*)` dari ketiga baris itu, 4 + 2 + 1 = 7, lalu menempelkan angka 7 ke setiap baris.
3. `100.0 * COUNT(*) / 7` menghitung persen tiap baris.

```anim
{
  "title": "Dari 7 payment ke persentase per status",
  "layout": "flow",
  "nodes": [
    {"id": "pay", "label": "`payments`", "sub": "7 baris"},
    {"id": "grp", "label": "`GROUP BY status`", "sub": "3 baris"},
    {"id": "win", "label": "`SUM(COUNT(*)) OVER ()`"},
    {"id": "pct", "label": "persen"}
  ],
  "edges": [
    {"from": "pay", "to": "grp"},
    {"from": "grp", "to": "win"},
    {"from": "win", "to": "pct"}
  ],
  "steps": [
    {"nodes": ["pay"], "text": "Tabel `payments` berisi 7 payment."},
    {"nodes": ["grp"], "edges": ["pay>grp"], "token": {"edge": "pay>grp", "label": "7 baris"}, "text": "`GROUP BY status` dan `COUNT(*)`: `success` 4, `failed` 2, `pending` 1; tinggal 3 baris."},
    {"nodes": ["win"], "edges": ["grp>win"], "token": {"edge": "grp>win", "label": "4, 2, 1"}, "text": "Window function jalan setelah `GROUP BY`: `SUM(COUNT(*)) OVER ()` menjumlahkan 4 + 2 + 1 = 7."},
    {"nodes": ["pct"], "edges": ["win>pct"], "token": {"edge": "win>pct", "label": "7"}, "text": "Angka 7 ditempel ke setiap baris, lalu `100.0 * COUNT(*) / 7` menghitung persen: `success` = 57.14."}
  ]
}
```

Kalau langkah 2 ditampilkan sebagai kolom sendiri, `SUM(COUNT(*)) OVER () AS grand_total`, hasilnya seperti ini:

| status | total | grand_total |
| --- | --- | --- |
| success | 4 | 7 |
| failed | 2 | 7 |
| pending | 1 | 7 |

Kenapa `COUNT` boleh ada di dalam `SUM`? Karena ada `OVER`. `OVER` menandai **window function**: fungsi yang menghitung dari banyak baris, tapi tidak menggabungkan barisnya, jadi setiap baris tetap muncul. `OVER ()` yang kosong artinya "dari semua baris hasil". Window function dijalankan **setelah** `GROUP BY`, jadi `SUM` di sini menjumlahkan hasil `COUNT(*)` yang sudah jadi (4, 2, 1), bukan baris asli `payments`.

Dua bentuk yang mirip tapi salah:

- `SUM(COUNT(*))` tanpa `OVER` ditolak, karena dua fungsi agregat biasa tidak boleh bertumpuk. MySQL memberi error `Invalid use of group function`, PostgreSQL memberi error `aggregate function calls cannot be nested`.
- `COUNT(*) OVER ()` menghasilkan 3 di setiap baris, bukan 7. Yang dihitung adalah jumlah baris setelah `GROUP BY` (3 status), bukan jumlah payment.

Penjelasan lengkapnya ada di [bab Window Function MySQL](#mysql--window-function) dan [bab Window Function PostgreSQL](#postgresql--window-function).

Tanpa window function, total keseluruhan harus diambil dengan subquery: `100.0 * COUNT(*) / (SELECT COUNT(*) FROM payments)`.

**Bedanya MySQL dan PostgreSQL:**

- Query yang sama jalan di keduanya. MySQL 8 sudah punya window function.
- Di MySQL, `COUNT(*) / SUM(COUNT(*)) OVER () * 100` (tanpa `100.0` di depan) juga benar, karena `/` selalu desimal.
- Di PostgreSQL, bentuk itu kebetulan juga benar, karena `SUM` dari bilangan bulat menghasilkan `numeric`. Tapi versi subquery `COUNT(*) / (SELECT COUNT(*) FROM payments) * 100` menjadi 0, karena kedua sisinya bilangan bulat (trik 4). Dengan `100.0` di depan, kedua bentuk aman.

## 6. Group by id, tampilkan nama

**Masalahnya:** hitung jumlah payment per merchant. Ada dua merchant berbeda yang kebetulan namanya sama.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Maju |
| 2 | Toko Maju |
| 3 | Toko Sinar |

`payments`

| id | merchant_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 3 |

Merchant 1 dan 2 adalah dua toko berbeda yang kebetulan namanya sama.

**MySQL:**

```sql
-- jumlah payment per merchant
SELECT m.id, m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id   -- per id yang unik, bukan per nama; id primary key, jadi m.name boleh tidak ditulis
ORDER BY m.id;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
var rows []MerchantPaymentCount
err := db.Table("merchants m").
	Select("m.id, m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id"). // per id, supaya dua merchant bernama sama tidak tergabung
	Order("m.id").
	Scan(&rows).Error
```

**Hasil:**

| id | name | total_payment |
| --- | --- | --- |
| 1 | Toko Maju | 2 |
| 2 | Toko Maju | 1 |
| 3 | Toko Sinar | 1 |

Dengan `GROUP BY m.name` (dan `m.id` dihapus dari `SELECT`), dua Toko Maju tergabung menjadi satu baris dengan total 3. Query itu jalan tanpa error di kedua database, jadi kesalahannya tidak ketahuan.

Kalau grouping memakai nama, dua merchant berbeda yang kebetulan namanya sama akan **tergabung** menjadi satu. `id` selalu unik, jadi group by `id`, lalu tampilkan namanya.

Kenapa `GROUP BY m.id` saja sudah cukup walaupun `m.name` ikut di-`SELECT`? Karena `m.id` adalah primary key, setiap `id` pasti hanya punya satu `name`. Database bisa menyimpulkan bahwa `name` "ikut" `id`. Hubungan ini disebut **functional dependency** (ketergantungan fungsional). Menulis `GROUP BY m.id, m.name` juga tidak salah, dan bentuk ini jalan di database mana pun.

Jadi `m.name` boleh ditulis atau tidak, di MySQL maupun PostgreSQL. Tulis `GROUP BY m.id, m.name` kalau:

- `id` bukan primary key, misalnya kolom dari subquery, view, atau CTE. Database tidak bisa menyimpulkan functional dependency di sana, jadi `GROUP BY m.id` saja ditolak.
- `id` hanya `UNIQUE`, bukan `PRIMARY KEY`. MySQL 8 menerima `UNIQUE NOT NULL` sebagai dasar functional dependency, tapi PostgreSQL hanya menerima primary key.
- Query yang sama juga dipakai di database lain, misalnya SQL Server atau Oracle. Keduanya selalu meminta setiap kolom non-agregat ditulis di `GROUP BY`.

**Bedanya MySQL dan PostgreSQL:**

- Kedua bentuk (`GROUP BY m.id` dan `GROUP BY m.id, m.name`) jalan di MySQL 8 maupun PostgreSQL, asalkan `m.id` adalah primary key. MySQL 8 juga mengenali functional dependency dari primary key.
- `SELECT m.id, m.name, COUNT(p.id) ... GROUP BY m.name` (group per nama, tapi `m.id` tetap di-`SELECT`) ditolak PostgreSQL dengan error. MySQL 8 juga menolaknya, karena mode `ONLY_FULL_GROUP_BY` aktif secara default.
- Kalau `ONLY_FULL_GROUP_BY` dimatikan di server MySQL, query tadi tetap jalan, dan MySQL memilih salah satu `id` sembarang untuk baris Toko Maju. Hasilnya salah tanpa error. PostgreSQL tidak punya mode seperti ini.

## 7. `COALESCE` untuk hasil kosong

**Masalahnya:** tampilkan total stok per kategori, termasuk kategori yang belum punya produk (stoknya 0, bukan kosong). Kita juga ingin total stok untuk satu kategori saja.

**Data:**

`categories`

| id | name |
| --- | --- |
| 1 | Minuman |
| 2 | Makanan |
| 3 | Snack |

`products`

| id | name | category_id | stock |
| --- | --- | --- | --- |
| 1 | Kopi | 1 | 10 |
| 2 | Teh | 1 | 20 |
| 3 | Roti | 2 | 5 |

Snack (id 3) belum punya produk.

**MySQL:**

```sql
-- total stok per kategori, kategori kosong dapat 0, bukan NULL
SELECT c.name, COALESCE(SUM(p.stock), 0) AS total_stock
FROM categories c
LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name
ORDER BY c.id;

-- total stok satu kategori: NULL kalau kategori itu belum punya produk
SELECT SUM(stock) FROM products WHERE category_id = 3;
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
// input: categoryID = id kategori untuk query kedua (3 sama dengan SQL kedua di atas)
var rows []CategoryStock
err := db.Table("categories c").
	Select("c.name, COALESCE(SUM(p.stock), 0) AS total_stock").
	Joins("LEFT JOIN products p ON p.category_id = c.id").
	Group("c.id, c.name").
	Order("c.id").
	Scan(&rows).Error

// total stok satu kategori
var total *int64 // pointer: SUM dari nol baris hasilnya NULL
err = db.Model(&Product{}).
	Select("SUM(stock)").
	Where("category_id = ?", categoryID).
	Scan(&total).Error // nil kalau kategori belum punya produk
```

`total` memakai pointer supaya NULL dari database terbaca sebagai `nil`. Kalau kategori belum punya produk, `total` bernilai `nil`, artinya stoknya 0.

**Hasil:**

| name | total_stock |
| --- | --- |
| Minuman | 30 |
| Makanan | 5 |
| Snack | **0** |

Tanpa `COALESCE`, Snack tertulis NULL. Query kedua (`category_id = 3`) menghasilkan NULL, jadi `total` di GORM bernilai `nil`.

`SUM` dari nol baris hasilnya NULL, bukan 0. `COALESCE(x, 0)` artinya "pakai x, tapi kalau NULL, pakai 0". Hal yang sama terjadi di aplikasi: `SELECT SUM(...)` yang tidak menemukan baris akan mengembalikan NULL, jadi kode harus siap menerima NULL.

`COUNT` berbeda: `COUNT` dari nol baris hasilnya 0, jadi tidak perlu `COALESCE`. Yang perlu dijaga adalah `SUM`, `AVG`, `MIN`, dan `MAX`.

**Bedanya MySQL dan PostgreSQL:**

- `COALESCE` sama di keduanya.
- MySQL juga punya `IFNULL(x, 0)` dengan arti yang sama. PostgreSQL tidak punya `IFNULL`, jadi biasakan memakai `COALESCE` yang jalan di keduanya.
