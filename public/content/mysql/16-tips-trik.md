Kumpulan trik query yang muncul dari latihan soal. Banyak di antaranya adalah **jebakan**: query-nya jalan tanpa error dan hasilnya terlihat benar, padahal salah. Contoh memakai tabel `merchants`, `customers`, `payments`, `products`, `orders`, dan `order_details`. Setiap trik dilengkapi contoh data kecil dan hasil query-nya.

## Model GORM

Setiap trik juga punya versi **GORM**. Semua contoh GORM memakai struct di bawah ini, dan `db` adalah `*gorm.DB` yang sudah terhubung ke MySQL (cara koneksinya ada di bab GORM "Koneksi"). Nama tabel ditebak GORM dari nama struct, misalnya `Payment` → `payments`. Contoh yang memakai `clause` butuh import `gorm.io/gorm/clause`.

Query yang memakai `JOIN`, `GROUP BY`, atau window function ditulis dengan `Table(...)`, `Select(...)`, `Joins(...)`, lalu hasilnya diambil dengan `Scan` ke struct kecil yang field-nya cocok dengan nama kolom hasil (`total_payment` → `TotalPayment`). Query yang terlalu panjang untuk query builder ditulis dengan `db.Raw`.

```go
type Merchant struct {
	ID      int64
	Name    string
	Balance int64
}

type Customer struct {
	ID   int64
	Name string
}

type Payment struct {
	ID         int64
	MerchantID int64
	CustomerID int64
	Amount     int64
	Status     string // success, failed, pending
	CreatedAt  time.Time
}

type User struct {
	ID   int64
	Name string
}

type Order struct {
	ID          int64
	UserID      int64
	Status      string // PAID, PENDING, ...
	TotalAmount int64
	OrderedAt   time.Time
}

type OrderDetail struct {
	OrderID   int64
	ProductID int64
	Quantity  int
}

type Category struct {
	ID   int64
	Name string
}

type Product struct {
	ID         int64
	Name       string
	CategoryID int64
	Stock      int
}

type Menu struct {
	ID   int64
	Name string
}

type ProductView struct {
	ProductID int64     `gorm:"primaryKey"`
	ViewDate  time.Time `gorm:"primaryKey;type:date"` // kolom DATE
	Views     int
}

type Guestbook struct {
	ID    int64
	Email string
}

// nilai status yang dipakai di contoh, supaya tidak salah ketik di banyak tempat
const (
	PaymentSuccess = "success"
	OrderPaid      = "PAID"
)
```

### Kapan GORM otomatis, kapan menulis potongan SQL

GORM bisa menyusun query sendiri kalau bentuknya bisa ditebak dari struct:

- `db.Find(&merchants)` → `SELECT * FROM merchants`
- `db.First(&m, id)` → `SELECT * FROM merchants WHERE merchants.id = ? ORDER BY merchants.id LIMIT 1`
- `db.Where(&Order{UserID: userID, Status: OrderPaid}).Find(&orders)` → `SELECT * FROM orders WHERE orders.user_id = ? AND orders.status = 'PAID'`. Field yang bernilai nol (`0`, `""`) tidak ikut jadi syarat.
- `db.Create(&p)`, `db.Save(&p)`, `db.Delete(&p)` untuk insert, update, dan delete satu baris.
- `db.Preload("Payments").Find(&merchants)` → dua query: ambil merchant, lalu ambil semua payment milik merchant itu.

Trik di bab ini memakai `COUNT` setelah `LEFT JOIN`, `CASE`, window function, `EXISTS`, dan `ON DUPLICATE KEY UPDATE`. GORM tidak punya method untuk semua itu, jadi bagian tersebut ditulis sebagai string di `Select`, `Joins`, `Where`, atau `Raw`. GORM tetap mengerjakan sisanya: menyusun urutan SQL, mengisi `?` dengan aman, dan memasukkan hasilnya ke struct.

Versi yang otomatis kadang terlihat lebih mudah, tapi lebih lambat. Contohnya untuk trik 1:

```go
type Merchant struct {
	ID       int64
	Name     string
	Balance  int64
	Payments []Payment // relasi has many: payments.merchant_id → merchants.id
}

var merchants []Merchant
err := db.Preload("Payments").Find(&merchants).Error
for _, m := range merchants {
	fmt.Println(m.Name, len(m.Payments)) // jumlah payment dihitung di Go
}
```

Hasilnya benar, tapi semua baris payment ditarik ke aplikasi hanya untuk dihitung. Kalau satu merchant punya 100.000 payment, 100.000 baris itu ikut dibaca. Dengan `COUNT(p.id)`, database hanya mengirim satu angka per merchant.

Contoh yang menerima input (id, jumlah, kata kunci, halaman) ditulis sebagai fungsi, misalnya `ChargeMerchant(db, merchantID, amount)`. Nilainya masuk lewat `?`, dan GORM yang mengisinya dengan aman. Jangan menyambung nilai langsung ke string query, karena rawan SQL injection.

Kalau ingin menulis kolom sebagai field Go (bukan string), ada library `gorm.io/gen` yang membuat kode query dari struct. Library itu perlu langkah generate kode dulu, dan tidak dibahas di sini.

## 1. "Termasuk yang nol": `LEFT JOIN` + `COUNT(kolom)`

Soal: tampilkan setiap merchant **termasuk yang belum punya payment**, beserta jumlah payment-nya.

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

**Dengan GORM:**

```go
// wadah hasil: nama field cocok dengan nama kolom hasil (total_payment → TotalPayment)
type MerchantCount struct {
	Name         string
	TotalPayment int64
}

var rows []MerchantCount
err := db.Table("merchants m").
	Select("m.name, COUNT(p.id) AS total_payment"). // COUNT(p.id), bukan COUNT(*)
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id"). // semua merchant tetap muncul
	Group("m.id, m.name").
	Scan(&rows).Error
```

`Scan` dipakai (bukan `Find`) karena hasilnya bukan baris `merchants` utuh, melainkan nama dan hitungan.

**Hasil** query yang benar:

| name | total_payment |
| --- | --- |
| Toko Andi | 4 |
| Toko Budi | 3 |
| Toko Citra | **0** |

Dengan query pertama (`JOIN`), Toko Citra tidak muncul. Dengan query kedua (`COUNT(*)`), Toko Citra malah tertulis 1.

Kenapa dua query pertama salah:

- **`INNER JOIN`** (`JOIN` biasa) hanya mengambil merchant yang punya pasangan di `payments`. Merchant tanpa payment hilang dari hasil.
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

Trik: tabel yang semua barisnya harus muncul ditaruh di **kiri** `LEFT JOIN`, lalu hitung kolom dari tabel **kanan**.

## 2. Filter tabel kanan ditaruh di `ON`, bukan `WHERE`

Soal: jumlah order **PAID** per user. User yang tidak punya order PAID tetap tampil dengan angka 0.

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

```sql
-- jumlah order PAID per user, user tanpa order PAID tetap muncul (0)
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- filter di ON: user tetap muncul
GROUP BY u.id, u.name;
```

**Dengan GORM:**

```go
type UserPaid struct {
	Name       string
	PaidOrders int64
}

var rows []UserPaid
err := db.Table("users u").
	Select("u.name, COUNT(o.id) AS paid_orders").
	// filter status ikut di string Joins (bagian ON), bukan di Where
	Joins("LEFT JOIN orders o ON o.user_id = u.id AND o.status = ?", OrderPaid).
	Group("u.id, u.name").
	Scan(&rows).Error
```

Jangan pindahkan filter ini ke `.Where("o.status = ?", OrderPaid)`. GORM menaruhnya di `WHERE`, dan user tanpa order PAID hilang dari hasil (alasannya dijelaskan di bawah tabel hasil).

**Hasil:**

| name | paid_orders |
| --- | --- |
| Ani | 3 |
| Beni | 1 |
| Caca | **0** |

Kalau `o.status = 'PAID'` dipindah ke `WHERE`, user tanpa order PAID **hilang** (bab Relasi, Join & Desain Tabel). Alasannya: `WHERE` dijalankan setelah join, dan baris user tanpa order punya `o.status` = NULL, jadi tidak lolos `= 'PAID'`. Kalau syaratnya di `ON`, syarat itu hanya memengaruhi baris mana yang dipasangkan, bukan user mana yang tampil.

Hal yang sama berlaku untuk join berantai (join lebih dari dua tabel):

**Data:** `orders` sama seperti di atas, ditambah:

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

Order 3 masih `PENDING`, order lainnya PAID. Roti belum pernah dibeli.

```sql
-- jumlah terjual per produk, hanya dari order PAID, produk yang belum terjual tetap 0
SELECT pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold
FROM products pr
LEFT JOIN order_details od ON od.product_id = pr.id   -- semua produk tetap muncul
LEFT JOIN orders o ON o.id = od.order_id AND o.status = 'PAID'   -- hanya pasangkan order PAID
GROUP BY pr.id, pr.name;
```

**Dengan GORM:**

```go
type ProductSold struct {
	Name string
	Sold int64
}

var rows []ProductSold
err := db.Table("products pr").
	Select("pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold").
	Joins("LEFT JOIN order_details od ON od.product_id = pr.id"). // semua produk tetap muncul
	Joins("LEFT JOIN orders o ON o.id = od.order_id AND o.status = ?", OrderPaid). // hanya order PAID
	Group("pr.id, pr.name").
	Scan(&rows).Error
```

**Hasil:** Kopi 2, Teh 4, Roti 0. Kalau langsung `SUM(od.quantity)`, Kopi menjadi 7, karena 5 dari order 3 yang masih `PENDING` ikut terhitung.

Di query ini ada jebakan tambahan. `od.quantity` dari order yang **bukan** PAID tetap ikut ter-join, karena join ke `order_details` tidak tahu status order-nya. Karena itu quantity hanya dijumlahkan kalau `o.id` ada (artinya order-nya PAID). Cara lain yang lebih rapi: join `orders` dan `order_details` di dalam subquery dulu, lalu `LEFT JOIN` hasilnya ke `products`.

## 3. Conditional aggregation: banyak hitungan dalam satu query

**Conditional aggregation** artinya menghitung dengan syarat di dalam fungsi agregat. Dengan cara ini, satu query bisa menghasilkan banyak angka sekaligus, misalnya jumlah payment sukses dan gagal per merchant.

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
| 1 | 1 | 5000.00 | success |
| 2 | 1 | 3000.00 | failed |
| 3 | 1 | 2000.00 | success |
| 4 | 2 | 5000.00 | success |
| 5 | 2 | 2000.00 | failed |
| 6 | 2 | 2000.00 | success |
| 7 | 1 | 1000.00 | pending |

Toko Citra (id 3) belum punya payment.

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

**Dengan GORM:**

```go
type MerchantStats struct {
	ID             int64
	Name           string
	Total          int64
	SuccessCount   int64
	FailedCount    int64
	SuccessAmount  int64
	SuccessRatePct *float64 // pointer: NULL kalau merchant belum punya payment
}

var rows []MerchantStats
err := db.Table("merchants m").
	Select(`m.id, m.name,
		COUNT(p.id) AS total,
		COALESCE(SUM(p.status = 'success'), 0) AS success_count,
		COALESCE(SUM(p.status = 'failed'), 0) AS failed_count,
		COALESCE(SUM(IF(p.status = 'success', p.amount, 0)), 0) AS success_amount,
		ROUND(AVG(p.status = 'success') * 100, 1) AS success_rate_pct`).
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id, m.name").
	Scan(&rows).Error
```

Ekspresi yang panjang ditulis apa adanya di `Select`. String dengan backtick (`` ` ``) boleh lebih dari satu baris.

**Hasil** (sebagian kolom):

| name | total | success_count | success_amount | success_rate_pct |
| --- | --- | --- | --- | --- |
| Toko Andi | 4 | 2 | 7000.00 | 50.0 |
| Toko Budi | 3 | 2 | 7000.00 | 66.7 |
| Toko Citra | 0 | 0 | 0.00 | NULL |

Cara kerjanya:

- Di MySQL, perbandingan seperti `p.status = 'success'` bernilai **1** (benar) atau **0** (salah).
- Jadi `SUM(p.status = 'success')` = jumlah baris yang cocok (menjumlahkan angka 1).
- Dan `AVG(p.status = 'success')` = rasionya, angka 0 sampai 1. Dikali 100 supaya jadi persen.
- Merchant tanpa payment menghasilkan `NULL` di `SUM`/`AVG`, karena semua barisnya NULL. Makanya dibungkus `COALESCE` supaya menjadi 0.
- Versi yang jalan di semua database (portable): `COUNT(CASE WHEN p.status = 'success' THEN 1 END)`.

Perhatikan: soal "total **nominal** sukses per merchant" butuh `SUM(p.amount)`, bukan `COUNT(*)`. "Nominal" = jumlah uang, bukan jumlah transaksi.

## 4. Persentase dari total: `SUM(COUNT(*)) OVER ()`

Query ini menghitung jumlah payment per status sekaligus persentasenya dari seluruh payment.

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

Totalnya 7 payment: 4 `success`, 2 `failed`, dan 1 `pending`.

```sql
-- jumlah payment per status dan persentasenya dari total
SELECT status, COUNT(*) AS total,
       -- bagi jumlah status ini dengan total semua status, jadikan persen
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM payments
GROUP BY status;
```

**Dengan GORM:**

```go
type StatusPct struct {
	Status     string
	Total      int64
	Percentage float64
}

var rows []StatusPct
err := db.Model(&Payment{}).
	Select("status, COUNT(*) AS total, ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage").
	Group("status").
	Scan(&rows).Error
```

**Hasil:**

| status | total | percentage |
| --- | --- | --- |
| success | 4 | 57.14 |
| failed | 2 | 28.57 |
| pending | 1 | 14.29 |

Total semua status = 7, jadi `success` = 4 / 7 × 100 = 57.14.

`COUNT(*)` menghitung jumlah per status, lalu `SUM(COUNT(*)) OVER ()` menjumlahkan semua hasil itu menjadi total keseluruhan (penjelasan lengkap di bab Window Function).

Tanpa window function, total keseluruhan harus diambil dengan subquery: `COUNT(*) / (SELECT COUNT(*) FROM payments)`.

## 5. Nilai tertinggi ke-N (misalnya kedua)

Soal: nominal payment **distinct** (tanpa duplikat) tertinggi kedua. Misalnya nominalnya 5000, 5000, 3000, 2000. Jawabannya 3000, bukan 5000.

**Data:**

`payments`

| id | amount |
| --- | --- |
| 1 | 5000.00 |
| 2 | 3000.00 |
| 3 | 2000.00 |
| 4 | 5000.00 |
| 5 | 2000.00 |
| 6 | 2000.00 |
| 7 | 1000.00 |

Nilai distinct-nya 5000, 3000, 2000, 1000, jadi jawabannya **3000**.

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

**Dengan GORM:**

```go
type RankedPayment struct {
	Payment     // semua kolom payments
	Rnk     int // kolom tambahan dari DENSE_RANK
}

// cara 1: nilai tertinggi ke-n saja (n = 2 untuk nilai kedua)
func NthHighestAmount(db *gorm.DB, n int) (amount int64, found bool, err error) {
	var amounts []int64
	err = db.Model(&Payment{}).
		Distinct("amount").
		Order("amount DESC").
		Limit(1).Offset(n - 1). // lewati n-1 nilai teratas
		Pluck("amount", &amounts).Error
	if err != nil || len(amounts) == 0 {
		return 0, false, err // tidak ada nilai ke-n
	}
	return amounts[0], true, nil
}

// cara 2: semua payment yang nilainya tertinggi ke-n
func PaymentsWithNthHighest(db *gorm.DB, n int) ([]RankedPayment, error) {
	var rows []RankedPayment
	ranked := db.Model(&Payment{}).
		Select("payments.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk")
	err := db.Table("(?) AS r", ranked). // subquery dipakai seperti tabel
		Where("rnk = ?", n).
		Scan(&rows).Error
	return rows, err
}

// cara 3: khusus nilai kedua, tanpa window function
func SecondHighestAmount(db *gorm.DB) (*int64, error) {
	var second *int64 // nil kalau tidak ada nilai kedua
	err := db.Model(&Payment{}).
		Select("MAX(amount)").
		Where("amount < (?)", db.Model(&Payment{}).Select("MAX(amount)")).
		Scan(&second).Error
	return second, err
}

// contoh: NthHighestAmount(db, 2) dan PaymentsWithNthHighest(db, 2) sama dengan SQL di atas
```

Kalau sebuah `*gorm.DB` dimasukkan sebagai argumen (`Table("(?) AS r", ranked)` atau `Where("amount < (?)", ...)`), GORM menulisnya sebagai subquery di dalam tanda kurung.

**Hasil:**

- Query SALAH: dua baris dengan nominal 5000.00 (id 1 dan id 4), bukan nilai tertinggi kedua.
- Cara 1 dan cara 3: satu angka, `3000.00`.
- Cara 2: satu baris, yaitu payment id 2 (`3000.00`) dengan `rnk` = 2.

Kenapa cara pertama salah: `DISTINCT *` tidak menghapus apa pun, karena setiap baris sudah unik oleh `id`. `DISTINCT` harus diterapkan ke kolom nilainya saja (`DISTINCT amount`).

## 6. "Yang tertinggi" bisa lebih dari satu: hati-hati `LIMIT 1`

Soal: merchant (satu **atau lebih**) dengan total sukses tertinggi.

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
| 1 | 1 | 5000.00 | success |
| 3 | 1 | 2000.00 | success |
| 4 | 2 | 5000.00 | success |
| 6 | 2 | 2000.00 | success |

Hanya payment `success` yang dihitung. Totalnya seri: Toko Andi 5000 + 2000 = 7000, Toko Budi 5000 + 2000 = 7000.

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

**Dengan GORM:**

```go
type MerchantTotal struct {
	ID    int64
	Name  string
	Total int64
}

// CTE lebih mudah dibaca kalau ditulis langsung dengan Raw
var rows []MerchantTotal
err := db.Raw(`
	WITH totals AS (
		SELECT m.id, m.name, SUM(p.amount) AS total
		FROM merchants m JOIN payments p ON p.merchant_id = m.id
		WHERE p.status = ?
		GROUP BY m.id, m.name
	)
	SELECT * FROM totals WHERE total = (SELECT MAX(total) FROM totals)`, PaymentSuccess).
	Scan(&rows).Error
```

Hindari `.Order("total DESC").Limit(1)` atau `First` di sini: keduanya sama dengan `LIMIT 1`, jadi merchant yang seri ikut terpotong.

**Hasil:** query `LIMIT 1` hanya mengembalikan satu merchant (bisa Toko Andi, bisa Toko Budi, tidak pasti). Query yang benar mengembalikan keduanya:

| id | name | total |
| --- | --- | --- |
| 1 | Toko Andi | 7000.00 |
| 2 | Toko Budi | 7000.00 |

`LIMIT 1` selalu mengambil satu baris saja. Kalau ada dua merchant dengan total yang sama persis, salah satunya terpotong tanpa peringatan. Cara yang benar: hitung dulu nilai tertingginya, lalu ambil **semua** merchant dengan nilai itu.

Cara lain: `RANK() OVER (ORDER BY total DESC) = 1`.

## 7. Top-N per kelompok

Contoh: "2 payment terbesar di setiap merchant" atau "payment terakhir setiap customer".

**Data:**

`payments`

| id | merchant_id | customer_id | amount | created_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 5000.00 | 2026-01-05 09:00:00 |
| 2 | 1 | 2 | 3000.00 | 2026-01-20 14:00:00 |
| 3 | 1 | 1 | 2000.00 | 2026-03-02 10:00:00 |
| 4 | 2 | 2 | 5000.00 | 2026-03-10 08:00:00 |
| 5 | 2 | 4 | 2000.00 | 2026-03-15 11:00:00 |
| 6 | 2 | 1 | 2000.00 | 2026-03-20 16:00:00 |
| 7 | 1 | 2 | 1000.00 | 2026-03-31 10:00:00 |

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

**Dengan GORM:**

```go
type RankedRow struct {
	Payment
	Rn int
}

// n payment terbesar per merchant
func TopPaymentsPerMerchant(db *gorm.DB, n int) ([]RankedRow, error) {
	var rows []RankedRow
	err := db.Table("(?) AS ranked",
		db.Model(&Payment{}).
			Select("payments.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn")).
		Where("rn <= ?", n).
		Scan(&rows).Error
	return rows, err
}

// payment terakhir setiap customer
func LatestPaymentPerCustomer(db *gorm.DB) ([]RankedRow, error) {
	var rows []RankedRow
	err := db.Table("(?) AS last",
		db.Model(&Payment{}).
			Select("payments.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn")).
		Where("rn = ?", 1).
		Scan(&rows).Error
	return rows, err
}

// contoh: TopPaymentsPerMerchant(db, 2) sama dengan SQL di atas
```

GORM menulis subquery ini sebagai derived table (`SELECT * FROM (SELECT ...) AS ranked WHERE rn <= 2`). Hasilnya sama dengan versi `WITH`.

**Hasil** 2 payment terbesar per merchant (kolom ditampilkan sebagian):

| id | merchant_id | amount | rn |
| --- | --- | --- | --- |
| 1 | 1 | 5000.00 | 1 |
| 2 | 1 | 3000.00 | 2 |
| 4 | 2 | 5000.00 | 1 |
| 5 | 2 | 2000.00 | 2 |

Payment 5 dan 6 sama-sama 2000.00. Yang dipilih id 5 karena urutannya ditentukan `id` (yang lebih kecil dulu).

Query kedua (payment terakhir setiap customer) mengembalikan id 6 untuk customer 1, id 7 untuk customer 2, dan id 5 untuk customer 4. Customer 3 tidak muncul karena belum punya payment.

Caranya: beri nomor urut di setiap kelompok dengan `ROW_NUMBER`, lalu ambil nomor yang diinginkan. Window function tidak bisa ditaruh di `WHERE`, jadi hasilnya difilter di luar lewat CTE.

`id` ditambahkan di `ORDER BY` supaya urutannya pasti kalau ada nilai yang sama.

## 8. Cari yang tidak punya pasangan: pilih `NOT EXISTS`

Soal: customer yang **belum pernah** bayar.

**Data:**

`customers`

| id | name |
| --- | --- |
| 1 | Ani |
| 2 | Beni |
| 3 | Caca |
| 4 | Dodi |

`payments`

| id | customer_id | status |
| --- | --- | --- |
| 1 | 1 | success |
| 2 | 2 | failed |
| 3 | 1 | success |
| 4 | 2 | success |
| 5 | 4 | failed |
| 6 | 1 | success |
| 7 | 2 | pending |

Caca (id 3) belum pernah bayar, dan satu-satunya payment Dodi (id 4) gagal.

```sql
-- customer yang belum pernah bayar
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

**Dengan GORM:**

```go
var customers []Customer
err := db.Where("NOT EXISTS (?)",
	db.Table("payments p").
		Select("1").
		Where("p.customer_id = customers.id")). // tabel utama tanpa alias: customers
	Find(&customers).Error
```

`Find(&customers)` membuat `FROM customers` tanpa alias, jadi subquery menyebut `customers.id`, bukan `c.id`.

**Hasil:**

| id | name |
| --- | --- |
| 3 | Caca |

**Jebakan `NOT IN`:** `NOT IN (SELECT customer_id FROM ...)` menghasilkan **nol baris** kalau ada satu saja NULL di hasil subquery (bab Subquery, Union & CTE). Jadi pakai `NOT EXISTS`. `LEFT JOIN ... WHERE p.id IS NULL` juga aman.

Untuk "minimal satu", `EXISTS` lebih tepat daripada join + `GROUP BY` + `HAVING COUNT(...) >= 1`:

```sql
-- customer yang punya minimal satu payment sukses
SELECT c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');
```

**Dengan GORM:**

```go
var names []string
err := db.Model(&Customer{}).
	Where("EXISTS (?)",
		db.Table("payments p").
			Select("1").
			Where("p.customer_id = customers.id AND p.status = ?", PaymentSuccess)).
	Pluck("name", &names).Error
```

**Hasil:** Ani dan Beni. Dodi tidak muncul karena payment-nya gagal, dan Caca belum pernah bayar.

Untuk melihat jebakan `NOT IN`, misalkan ada satu payment lagi dengan `customer_id` NULL (misalnya pembayaran tamu tanpa akun). `WHERE c.id NOT IN (SELECT customer_id FROM payments)` langsung **kosong** (0 baris), sedangkan `NOT EXISTS` tetap mengembalikan Caca.

`EXISTS` berhenti mencari begitu menemukan satu baris yang cocok, dan tidak membuat baris customer menjadi dobel seperti join.

## 9. `LIKE` dan `NOT LIKE`

Ingat dulu: `%` artinya "teks apa saja, boleh kosong". Jadi `'%ayam%'` = mengandung kata "ayam" di mana saja.

**Data:**

`menus`

| name |
| --- |
| ayam goreng |
| nasi ayam |
| soto ayam kampung |
| es teh manis |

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

**Dengan GORM:**

```go
// nama menu yang mengandung keyword
func SearchMenus(db *gorm.DB, keyword string) ([]Menu, error) {
	var menus []Menu
	// tanda % ditaruh di nilai argumen, bukan di string query
	err := db.Where("name LIKE ?", "%"+keyword+"%").Find(&menus).Error
	return menus, err
}

// nama produk yang mengandung salah satu kata
func SearchProducts(db *gorm.DB, words []string) ([]Product, error) {
	if len(words) == 0 {
		return nil, nil // tanpa kata: tidak ada yang dicari
	}
	cond := db.Where("name LIKE ?", "%"+words[0]+"%")
	for _, w := range words[1:] {
		cond = cond.Or("name LIKE ?", "%"+w+"%") // satu pola per kata
	}
	var products []Product
	err := db.Where(cond).Find(&products).Error
	return products, err
}

// nama menu yang tidak mengandung keyword
func MenusWithout(db *gorm.DB, keyword string) ([]Menu, error) {
	var menus []Menu
	err := db.Where("name NOT LIKE ?", "%"+keyword+"%").Find(&menus).Error
	return menus, err
}

// contoh: SearchProducts(db, []string{"Wireless", "Mechanical"})
```

`SearchProducts` membuat satu `LIKE` untuk setiap kata dan menyambungnya dengan `OR`. Untuk `[]string{"Wireless", "Mechanical"}`, SQL-nya sama dengan contoh di atas. Kalau nanti ditambah syarat lain, misalnya `db.Where("stock > ?", 0).Where(cond)`, GORM membungkus `cond` dalam tanda kurung (`WHERE stock > 0 AND (name LIKE ... OR name LIKE ...)`), jadi `OR` tidak mengacaukan syarat lainnya. Jangan menyambung input user langsung ke string query (`"name LIKE '%" + keyword + "%'"`). Pakai `?` supaya aman dari SQL injection.

**Hasil:**

| filter | nama yang lolos |
| --- | --- |
| `LIKE '%ayam%'` | ayam goreng, nasi ayam, soto ayam kampung |
| `NOT LIKE 'ayam%' OR NOT LIKE '%ayam'` | **semuanya** (salah) |
| `NOT LIKE '%ayam%'` | es teh manis |

Jebakan di contoh ketiga, coba dengan nama "ayam goreng":

- `name NOT LIKE 'ayam%'`: salah, karena namanya memang diawali "ayam".
- `name NOT LIKE '%ayam'`: benar, karena namanya tidak diakhiri "ayam".
- Dengan `OR`, cukup satu yang benar, jadi "ayam goreng" **lolos**, padahal mengandung "ayam". Hampir semua nama akan lolos.

Ingat hukum De Morgan: kebalikan dari `A OR B` adalah `NOT A AND NOT B`.

## 10. Running total, selisih, dan pertumbuhan

**Running total** = total yang terus bertambah dari baris ke baris. **Selisih** = nilai baris ini dikurangi nilai baris sebelumnya (`LAG`).

**Data:**

`orders`

| id | user_id | status | total_amount | ordered_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | PAID | 100.00 | 2026-03-01 09:00:00 |
| 2 | 1 | PAID | 50.00 | 2026-03-05 10:00:00 |
| 3 | 2 | PENDING | 75.00 | 2026-03-02 11:00:00 |
| 4 | 1 | PAID | 120.00 | 2026-03-08 13:00:00 |
| 5 | 2 | PAID | 30.00 | 2026-03-09 15:00:00 |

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

**Dengan GORM:**

```go
type OrderRunning struct {
	ID           int64
	UserID       int64
	OrderedAt    time.Time
	TotalAmount  int64
	RunningTotal int64
	DiffPrev     *int64 // pointer: order pertama tiap user tidak punya order sebelumnya (NULL)
}

var rows []OrderRunning
err := db.Model(&Order{}).
	Select(`id, user_id, ordered_at, total_amount,
		SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS running_total,
		total_amount - LAG(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS diff_prev`).
	Where("status = ?", OrderPaid).
	Scan(&rows).Error
```

**Hasil** (order 3 tidak ikut karena masih `PENDING`):

| id | user_id | total_amount | running_total | diff_prev |
| --- | --- | --- | --- | --- |
| 1 | 1 | 100.00 | 100.00 | NULL |
| 2 | 1 | 50.00 | 150.00 | -50.00 |
| 4 | 1 | 120.00 | 270.00 | 70.00 |
| 5 | 2 | 30.00 | 30.00 | NULL |

`diff_prev` NULL di order pertama setiap user, karena belum ada order sebelumnya. Running total juga mulai lagi dari awal untuk user 2 (`PARTITION BY user_id`).

Tambahkan `id` di `ORDER BY` window supaya baris dengan waktu yang sama tidak dijumlahkan bersamaan (bab Window Function).

## 11. Laporan per periode tanpa tanggal bolong

Contoh laporan total payment sukses per bulan:

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 5000.00 | success | 2026-01-05 09:00:00 |
| 2 | 3000.00 | failed | 2026-01-20 14:00:00 |
| 3 | 2000.00 | success | 2026-03-02 10:00:00 |
| 4 | 5000.00 | success | 2026-03-10 08:00:00 |
| 5 | 2000.00 | failed | 2026-03-15 11:00:00 |
| 6 | 2000.00 | success | 2026-03-20 16:00:00 |
| 7 | 1000.00 | pending | 2026-03-31 10:00:00 |

Payment `success` ada di Januari (5000) dan Maret (2000, 5000, 2000). Di Februari tidak ada payment.

```sql
-- total per bulan
SELECT DATE_FORMAT(created_at, '%Y-%m') AS bulan, SUM(amount) AS total   -- bulan dengan format 2026-03
FROM payments WHERE status = 'success'
GROUP BY bulan ORDER BY bulan;
```

**Dengan GORM:**

```go
type MonthTotal struct {
	Bulan string
	Total int64
}

var rows []MonthTotal
err := db.Model(&Payment{}).
	Select("DATE_FORMAT(created_at, '%Y-%m') AS bulan, SUM(amount) AS total").
	Where("status = ?", PaymentSuccess).
	Group("bulan").
	Order("bulan").
	Scan(&rows).Error
```

**Hasil:**

| bulan | total |
| --- | --- |
| 2026-01 | 5000.00 |
| 2026-03 | 9000.00 |

Februari (`2026-02`) tidak ada di hasil, padahal di grafik seharusnya muncul sebagai 0.

**Jebakan:** bulan atau hari tanpa transaksi **tidak muncul sama sekali** di hasil, bukan muncul dengan angka 0. Kalau laporan harus lengkap (misalnya untuk grafik), buat deret tanggal dengan `WITH RECURSIVE`, lalu `LEFT JOIN` ke data transaksi (bab Subquery, Union & CTE).

## 12. Filter tanggal yang tetap memakai index

Dua cara menulis filter tanggal yang hasilnya sama, tapi kecepatannya berbeda:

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

```sql
-- lambat: fungsi di kolom
WHERE DATE(ordered_at) = '2026-03-01'   -- order tanggal 1 Maret 2026
WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 3   -- data bulan Maret 2026

-- cepat: rentang setengah terbuka
WHERE ordered_at >= '2026-03-01' AND ordered_at < '2026-03-02'   -- order tanggal 1 Maret 2026
WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'   -- data bulan Maret 2026
```

**Dengan GORM:**

```go
// semua payment di satu bulan
func PaymentsInMonth(db *gorm.DB, year int, month time.Month) ([]Payment, error) {
	// lambat (fungsi di kolom, index created_at tidak terpakai):
	//   db.Where("YEAR(created_at) = ? AND MONTH(created_at) = ?", year, month)

	// cepat: hitung batas tanggal di Go, kolomnya dibiarkan apa adanya
	start := time.Date(year, month, 1, 0, 0, 0, 0, time.Local)
	end := start.AddDate(0, 1, 0) // tanggal 1 bulan berikutnya
	var payments []Payment
	err := db.Where("created_at >= ? AND created_at < ?", start, end).Find(&payments).Error
	return payments, err
}

// contoh: PaymentsInMonth(db, 2026, time.March)
```

`AddDate(0, 1, 0)` menambah satu bulan, jadi tidak perlu memikirkan bulan itu punya 28, 30, atau 31 hari. Desember juga aman: `AddDate` dari 1 Desember 2026 menghasilkan 1 Januari 2027.

**Hasil:** cara lambat dan cara cepat mengambil baris yang sama, yaitu id 3, 4, 5, 6, 7 untuk bulan Maret. Bedanya hanya di kecepatan. Tapi `created_at BETWEEN '2026-03-01' AND '2026-03-31'` hanya mengambil 3, 4, 5, 6: id 7 **terlewat** (penjelasannya di bawah).

Kalau kolom dibungkus fungsi seperti `DATE()` atau `YEAR()`, MySQL tidak bisa memakai index dan harus memeriksa setiap baris. Solusinya: pakai **rentang setengah terbuka**, yaitu `>=` tanggal awal dan `<` tanggal sesudah akhir.

**Hindari** `BETWEEN '2026-03-01' AND '2026-03-31'` untuk kolom `DATETIME`/`TIMESTAMP`. Batas atasnya dibaca sebagai `2026-03-31 00:00:00`, jadi transaksi di tanggal 31 setelah jam 00:00 (misalnya jam 10 pagi) terlewat.

## 13. Group by id, tampilkan nama

Saat mengelompokkan data per merchant, tulis `GROUP BY` seperti ini:

```sql
GROUP BY m.id, m.name   -- kelompokkan per id yang unik, bukan per nama
```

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

```sql
-- jumlah payment per merchant
SELECT m.id, m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id, m.name;   -- coba ganti dengan GROUP BY m.name (dan hapus m.id dari SELECT)
```

**Dengan GORM:**

```go
type MerchantCount struct {
	ID           int64
	Name         string
	TotalPayment int64
}

var rows []MerchantCount
err := db.Table("merchants m").
	Select("m.id, m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id, m.name"). // id dulu, supaya dua merchant bernama sama tidak tergabung
	Scan(&rows).Error
```

**Hasil** dengan `GROUP BY m.id, m.name` (benar, tiap merchant terpisah):

| id | name | total_payment |
| --- | --- | --- |
| 1 | Toko Maju | 2 |
| 2 | Toko Maju | 1 |
| 3 | Toko Sinar | 1 |

Dengan `GROUP BY m.name`, dua Toko Maju tergabung menjadi satu baris dengan total 3.

Kalau grouping memakai nama, dua merchant berbeda yang kebetulan namanya sama akan **tergabung** menjadi satu. `id` selalu unik, jadi group by `id`, lalu tampilkan namanya.

## 14. `COALESCE` untuk hasil kosong

Contoh: total stok per kategori, termasuk kategori yang belum punya produk.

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

```sql
-- total stok per kategori, kategori kosong dapat 0, bukan NULL
SELECT c.name, COALESCE(SUM(p.stock), 0) AS total_stok
FROM categories c LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;
```

**Dengan GORM:**

```go
type CategoryStock struct {
	Name      string
	TotalStok int64
}

// total stok semua kategori, kategori kosong dapat 0
func CategoryStocks(db *gorm.DB) ([]CategoryStock, error) {
	var rows []CategoryStock
	err := db.Table("categories c").
		Select("c.name, COALESCE(SUM(p.stock), 0) AS total_stok").
		Joins("LEFT JOIN products p ON p.category_id = c.id").
		Group("c.id, c.name").
		Scan(&rows).Error
	return rows, err
}

// total stok satu kategori
func CategoryTotalStock(db *gorm.DB, categoryID int64) (int64, error) {
	var total *int64 // pointer: SUM dari nol baris hasilnya NULL
	err := db.Model(&Product{}).
		Select("SUM(stock)").
		Where("category_id = ?", categoryID).
		Scan(&total).Error
	if err != nil || total == nil {
		return 0, err // kategori belum punya produk
	}
	return *total, nil
}
```

**Hasil:**

| name | total_stok |
| --- | --- |
| Minuman | 30 |
| Makanan | 5 |
| Snack | **0** |

Tanpa `COALESCE`, Snack tertulis NULL.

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

**Dengan GORM:**

```go
// index ditulis di tag struct; kolom dengan priority yang sama nama index-nya digabung jadi satu
type Payment struct {
	ID         int64
	MerchantID int64     `gorm:"index:idx_payments_merchant_status_created,priority:1"`
	Status     string    `gorm:"size:20;index:idx_payments_merchant_status_created,priority:2"`
	CreatedAt  time.Time `gorm:"index:idx_payments_merchant_status_created,priority:3"`
	// ... kolom lain
}

// buat index ini saja (AutoMigrate juga membuatnya)
err := db.Migrator().CreateIndex(&Payment{}, "idx_payments_merchant_status_created")
// CREATE INDEX `idx_payments_merchant_status_created` ON `payments`(`merchant_id`,`status`,`created_at`)
```

`priority` menentukan urutan kolom di index (1 = kolom pertama). `size:20` membuat kolom `status` menjadi `VARCHAR(20)`. Tanpa `size`, GORM membuat kolom `string` sebagai `longtext`, yang tidak bisa dijadikan index biasa. Khusus kolom yang punya tag `index`, GORM otomatis memakai `VARCHAR(191)`.

Index harus dibuat di tabel yang ada di `FROM`/`WHERE` query-nya, dalam contoh ini `payments`, bukan `merchants`.

Urutan kolom: yang dibandingkan dengan `=` di depan, yang memakai rentang (`>=`) di belakang.

## 16. Atomic update untuk saldo dan stok

**Atomic** artinya satu langkah yang tidak bisa disela di tengah jalan.

**Data:**

`merchants`

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | 1200 |
| 2 | Toko Budi | 300 |
| 3 | Toko Citra | 0 |

```sql
-- potong saldo 500 hanya jika cukup, dalam satu perintah
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- cek affected rows: 0 berarti saldo tidak cukup
```

**Dengan GORM:**

```go
var ErrInsufficientBalance = errors.New("saldo tidak cukup")

// potong saldo merchant hanya jika cukup, dalam satu perintah
func ChargeMerchant(db *gorm.DB, merchantID, amount int64) error {
	res := db.Model(&Merchant{}).
		Where("id = ? AND balance >= ?", merchantID, amount).
		Update("balance", gorm.Expr("balance - ?", amount)) // dihitung di database, bukan di Go
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return ErrInsufficientBalance // tidak ada baris yang berubah
	}
	return nil
}

// contoh: ChargeMerchant(db, 1, 500) sama dengan SQL di atas
```

`gorm.Expr` membuat GORM menulis `SET balance = balance - 500`. Kalau ditulis `Update("balance", m.Balance-amount)`, GORM mengirim angka hasil hitungan Go, dan race condition di atas bisa terjadi.

**Hasil:** `1 row affected`, saldo Toko Andi turun dari 1200 menjadi 700.

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | **700** |
| 2 | Toko Budi | 300 |

Kalau perintah yang sama dijalankan untuk Toko Budi (`WHERE id = 2 AND balance >= 500`), hasilnya `0 rows affected` karena saldonya hanya 300. Saldonya tetap 300, tidak menjadi minus.

Jangan membaca saldo ke aplikasi, menghitung di kode, lalu menulis angka hasilnya (`SET balance = 9500`). Kalau ada dua request di waktu yang sama, keduanya membaca saldo lama yang sama, dan perubahan salah satunya akan tertimpa. Ini disebut **race condition** (dua proses "balapan" mengubah data yang sama). Kalau butuh beberapa langkah, pakai transaksi + `SELECT ... FOR UPDATE` (bab Transaction & Locking).

## 17. Upsert untuk counter

**Upsert** = insert kalau belum ada, update kalau sudah ada. Contoh: menghitung jumlah view produk per hari.

**Data:** misalkan hari ini `2026-03-10`.

`product_views`

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 4 |

```sql
-- tambah 1 view produk hari ini, buat baris baru kalau belum ada
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURDATE(), 1)
ON DUPLICATE KEY UPDATE views = views + 1;   -- sudah ada: naikkan views saja
```

**Dengan GORM:**

```go
// tambah 1 view produk hari ini, buat baris baru kalau belum ada
func AddProductView(db *gorm.DB, productID int64) error {
	return db.Clauses(clause.OnConflict{
		// sudah ada: naikkan views saja
		DoUpdates: clause.Assignments(map[string]interface{}{"views": gorm.Expr("views + 1")}),
	}).Create(&ProductView{
		ProductID: productID,
		ViewDate:  time.Now(), // kolom DATE, MySQL hanya menyimpan tanggalnya
		Views:     1,
	}).Error
}

// contoh: AddProductView(db, 1) sama dengan SQL di atas
```

Di MySQL, GORM menulis `clause.OnConflict` sebagai `ON DUPLICATE KEY UPDATE views = views + 1`. Kolom konflik (`Columns`) tidak perlu ditulis, karena MySQL sendiri memeriksa semua `PRIMARY KEY`/`UNIQUE`.

**Hasil:** baris produk 1 hari ini sudah ada, jadi `views` naik dari 4 menjadi 5. Kalau query yang sama dijalankan untuk produk 2 (`VALUES (2, CURDATE(), 1)`), barisnya belum ada, jadi dibuat baru:

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | **5** |
| 2 | 2026-03-10 | **1** |

MySQL melaporkan `2 rows affected` kalau baris di-update, dan `1 row affected` kalau baris baru dibuat.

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

**Dengan GORM:**

```go
// halaman berikutnya, urut id: lanjut dari id terakhir halaman sebelumnya
func PaymentsAfterID(db *gorm.DB, lastID int64, limit int) ([]Payment, error) {
	var page []Payment
	err := db.Where("id > ?", lastID).Order("id").Limit(limit).Find(&page).Error
	return page, err
}

// halaman berikutnya, urut created_at terbaru: pasangan (created_at, id)
func PaymentsBefore(db *gorm.DB, lastAt time.Time, lastID int64, limit int) ([]Payment, error) {
	var page []Payment
	err := db.Where("created_at < ? OR (created_at = ? AND id < ?)", lastAt, lastAt, lastID).
		Order("created_at DESC, id DESC").
		Limit(limit).
		Find(&page).Error
	return page, err
}

// contoh: PaymentsAfterID(db, 100020, 20) sama dengan SQL di atas
```

`lastID` dan `lastAt` diambil dari baris terakhir halaman sebelumnya. Biasanya nilainya dikirim ke client sebagai "cursor", lalu client mengirimkannya kembali untuk meminta halaman berikutnya.

**Contoh kecil:** `payments` berisi id 1 sampai 7, dengan 3 baris per halaman. Halaman 1 (`ORDER BY id LIMIT 3`) berisi 1, 2, 3. Halaman 2 (`WHERE id > 3 ...`) berisi 4, 5, 6. Halaman 3 (`WHERE id > 6 ...`) berisi 7. Angka setelah `id >` adalah id terakhir dari halaman sebelumnya.

Untuk query ketiga (urut `created_at`), misalkan datanya seperti ini. Tiga baris punya waktu yang sama persis (10:00):

`payments`

| id | created_at |
| --- | --- |
| 529 | 2026-03-01 09:00:00 |
| 530 | 2026-03-01 11:00:00 |
| 531 | 2026-03-01 10:00:00 |
| 532 | 2026-03-01 10:00:00 |
| 533 | 2026-03-01 10:00:00 |

Dengan `ORDER BY created_at DESC, id DESC` dan 3 baris per halaman, halaman 1 berisi 530, 533, 532. Baris terakhirnya `(10:00, 532)`, dan itulah angka yang dipakai di query. Halaman 2 berisi 531, lalu 529.

Kalau hanya memakai `created_at < '2026-03-01 10:00:00'`, baris 531 akan **terlewat**, karena waktunya sama dengan baris terakhir halaman 1.

- **`OFFSET`** lambat kalau angkanya besar. Untuk halaman ke-5.001, MySQL tetap membaca 100.000 baris pertama lalu membuangnya.
- **Keyset** mengingat posisi terakhir ("id terakhir yang ditampilkan adalah 100020"), lalu langsung lanjut dari situ lewat index.
- Kalau urutannya berdasarkan kolom yang tidak unik (misalnya `created_at`), pakai pasangan (kolom, id) supaya tidak ada baris yang terlewat atau dobel.

Kekurangan keyset: tidak bisa loncat langsung ke halaman tertentu (misalnya halaman 50). Tapi cocok untuk infinite scroll dan API "load more".

## 19. Cek "ada atau tidak" dengan `EXISTS`

Dua cara mengecek apakah user 5 punya order:

**Data:**

`orders`

| id | user_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 1 |
| 5 | 2 |

User 1 punya 3 order, user 2 punya 2 order, dan user 5 tidak punya order.

```sql
-- membaca semua baris yang cocok hanya untuk tahu > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- berhenti di baris pertama
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;
```

**Dengan GORM:**

```go
// apakah user sudah pernah order?
func UserHasOrder(db *gorm.DB, userID int64) (bool, error) {
	var has bool
	err := db.Raw("SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = ?)", userID).Scan(&has).Error
	return has, err
}
```

Hindari `db.Model(&Order{}).Where("user_id = ?", userID).Count(&n)` hanya untuk cek ada atau tidak, karena `Count` menjalankan `SELECT count(*)` yang membaca semua baris yang cocok.

**Hasil** (user 5 tidak punya order, user 1 punya tiga):

| query | user 5 | user 1 |
| --- | --- | --- |
| `COUNT(*)` | 0 | 3 |
| `EXISTS (...)` | 0 | 1 |

`EXISTS` hanya menjawab 1 (ada) atau 0 (tidak ada). Untuk user 1, `EXISTS` sudah berhenti di order pertama.

Kalau yang ingin diketahui hanya "ada atau tidak", jangan pakai `COUNT(*)`. `COUNT(*)` menghitung semua baris yang cocok, sedangkan `EXISTS` berhenti begitu menemukan baris pertama.

## 20. Hapus data duplikat, sisakan satu

Contoh membersihkan email ganda di tabel `guestbooks`:

**Data:**

`guestbooks`

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |
| 3 | ani@mail.com |
| 4 | ani@mail.com |
| 5 | beni@mail.com |

```sql
-- lihat dulu duplikatnya
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- hapus, sisakan id terkecil per email
DELETE g1 FROM guestbooks g1
JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id;   -- g1 = duplikat dengan id lebih besar
```

**Dengan GORM:**

```go
// lihat dulu duplikatnya
type Dup struct {
	Email string
	Total int64
}

var dups []Dup
err := db.Model(&Guestbook{}).
	Select("email, COUNT(*) AS total").
	Group("email").
	Having("COUNT(*) > ?", 1).
	Scan(&dups).Error

// hapus, sisakan id terkecil per email (DELETE dengan JOIN ditulis lewat Exec)
res := db.Exec(`DELETE g1 FROM guestbooks g1
	JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id`)
// res.RowsAffected = jumlah baris yang dihapus
```

Versi `db.Where("id NOT IN (?)", db.Model(&Guestbook{}).Select("MIN(id)").Group("email")).Delete(&Guestbook{})` terlihat lebih rapi, tapi di MySQL gagal dengan error 1093, karena MySQL tidak mengizinkan subquery membaca tabel yang sedang dihapus.

`SELECT` duplikat menunjukkan ani@mail.com 3 kali dan beni@mail.com 2 kali.

**Hasil** sesudah `DELETE` (`3 rows affected`: id 3, 4, dan 5 dihapus):

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |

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
