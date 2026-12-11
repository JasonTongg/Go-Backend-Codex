Bab ini berisi kumpulan trik praktis. Isinya trik-trik dari bab Tips & Trik MySQL yang ditulis ulang dengan fitur PostgreSQL, ditambah jebakan yang hanya muncul di PostgreSQL. Setiap trik berdiri sendiri, jadi boleh dibaca acak.

Contoh memakai tabel `merchants`, `customers`, `payments`, `products`, `orders`, `order_details`.

Setiap trik dilengkapi contoh **Data** (isi tabel) dan **Hasil** query-nya, dibuat kecil supaya mudah dibayangkan.

## Model GORM

Setiap trik juga punya versi **GORM**. Semua contoh GORM memakai struct di bawah ini, dan `db` adalah `*gorm.DB` yang sudah terhubung ke PostgreSQL (cara koneksinya ada di bab GORM "Koneksi"). Nama tabel ditebak GORM dari nama struct, misalnya `Payment` → `payments`. Contoh yang memakai `clause` butuh import `gorm.io/gorm/clause`.

```go
type Customer struct {
	ID   int64
	Name string
}

type Payment struct {
	ID         int64
	MerchantID int64
	CustomerID *int64 // pointer karena boleh NULL (tamu tanpa akun)
	Amount     int64
	Status     string // success, failed, pending
	CreatedAt  time.Time
}

type User struct {
	ID    int64
	Name  string
	Email string
}

type Order struct {
	ID          int64
	UserID      int64
	Status      string `gorm:"default:PENDING"` // kosong = PENDING
	TotalAmount int64
}

type Product struct {
	ID       int64
	Name     string
	Category string
	Price    *float64 // NUMERIC(12,2); pointer karena boleh NULL
	Stock    int
}

type Category struct {
	ID   int64
	Name string // unique
}

type ProductView struct {
	ProductID int64     `gorm:"primaryKey"`
	ViewDate  time.Time `gorm:"primaryKey;type:date"` // kolom DATE
	Views     int
}

type EmailQueue struct {
	ID      int64
	ToEmail string
}

// nama tabelnya email_queue, bukan email_queues
func (EmailQueue) TableName() string { return "email_queue" }
```

## 1. Merchant termasuk yang belum punya payment

**Masalahnya:** kita ingin daftar **semua** merchant beserta jumlah payment-nya, termasuk merchant yang belum punya payment sama sekali (jumlahnya 0).

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Budi |
| 2 | Kopi Sari |
| 3 | Warung Ani |

`payments`

| id | merchant_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 1 |
| 4 | 2 |
| 5 | 2 |
| 6 | 2 |

Warung Ani belum punya payment.

```sql
-- semua merchant + jumlah payment-nya (0 kalau belum ada)
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap muncul
GROUP BY m.id;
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
	Select("m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id"). // merchant tanpa payment tetap muncul
	Group("m.id").
	Scan(&rows).Error
```

`Scan` dipakai (bukan `Find`) karena hasilnya bukan baris `merchants` utuh, melainkan nama dan hitungan.

**Hasil:**

| name | total_payment |
| --- | --- |
| Toko Budi | 3 |
| Kopi Sari | 3 |
| Warung Ani | 0 |

Warung Ani tetap muncul dengan 0. Kalau memakai `COUNT(*)`, Warung Ani malah tertulis 1, karena baris hasil `LEFT JOIN`-nya (yang kolom payment-nya `NULL`) ikut dihitung.

Caranya sama dengan MySQL:

- Taruh tabel utama (`merchants`) di **kiri** `LEFT JOIN`, supaya semua merchant tetap muncul.
- Hitung kolom dari tabel kanan (`COUNT(p.id)`), bukan `COUNT(*)`. Merchant tanpa payment punya `p.id` bernilai `NULL`, dan `COUNT(p.id)` tidak menghitung `NULL`, jadi hasilnya 0.

Di PostgreSQL, `GROUP BY m.id` sudah cukup walaupun `m.name` ikut di-`SELECT`. Alasannya, `m.id` adalah primary key, jadi untuk setiap `id` pasti hanya ada satu `name`.

## 2. Banyak hitungan sekaligus dengan `FILTER`

**Masalahnya:** dalam satu query, kita ingin tahu total payment, jumlah yang sukses, jumlah yang gagal, nominal sukses, dan persentase sukses per merchant.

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

```sql
-- ringkasan payment per merchant dalam satu query
SELECT m.id, m.name,
       COUNT(p.id)                                              AS total,
       COUNT(*) FILTER (WHERE p.status = 'success')             AS success_count,
       COUNT(*) FILTER (WHERE p.status = 'failed')              AS failed_count,
       COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount,
       -- persentase sukses; NULLIF mencegah error pembagian dengan nol
       round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap muncul
GROUP BY m.id;
```

**Dengan GORM:**

```go
type MerchantSummary struct {
	ID             int64
	Name           string
	Total          int64
	SuccessCount   int64
	FailedCount    int64
	SuccessAmount  int64
	SuccessRatePct *float64 // pointer: NULL untuk merchant tanpa payment
}

var rows []MerchantSummary
err := db.Table("merchants m").
	Select(`m.id, m.name,
		COUNT(p.id) AS total,
		COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,
		COUNT(*) FILTER (WHERE p.status = 'failed') AS failed_count,
		COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount,
		round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct`).
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id").
	Scan(&rows).Error
```

GORM tidak punya method khusus untuk `FILTER`, jadi ekspresinya ditulis langsung di `Select`. `SuccessRatePct` memakai pointer supaya `NULL` (Warung Ani) terbaca sebagai `nil`, bukan 0.

**Hasil:**

| id | name | total | success_count | failed_count | success_amount | success_rate_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Toko Budi | 3 | 2 | 1 | 80000 | 66.7 |
| 2 | Kopi Sari | 3 | 2 | 0 | 80000 | 66.7 |
| 3 | Warung Ani | 0 | 0 | 0 | 0 | NULL |

Warung Ani tidak punya payment, jadi persentasenya `NULL` (berkat `NULLIF`), bukan error pembagian dengan nol.

- `COUNT(*) FILTER (WHERE p.status = 'success')` artinya "hitung baris, tapi hanya yang statusnya `success`".
- Trik MySQL `SUM(status = 'success')` **error** di PostgreSQL, karena PostgreSQL tidak bisa menjumlahkan nilai boolean (tidak ada `sum(boolean)`). `FILTER` lebih jelas dibaca, dan hasilnya 0 untuk merchant tanpa payment.
- `NULLIF(COUNT(p.id), 0)` mengubah 0 menjadi `NULL`. Gunanya mencegah error *division by zero* (pembagian dengan nol). Angka dibagi `NULL` hasilnya `NULL`, bukan error.

## 3. Jebakan pembagian integer

**Masalahnya:** query persentase hasilnya selalu 0 (atau 100), padahal datanya jelas tidak begitu.

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | success |
| 6 | pending |

```sql
SELECT COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) * 100 FROM payments;          -- selalu 0 atau 100
SELECT 100.0 * COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) FROM payments;        -- benar
-- juga benar: ubah ke numeric dulu, lalu bulatkan 2 angka desimal
SELECT round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) FROM payments;
```

**Dengan GORM:**

```go
var pct float64 // float, supaya angka di belakang koma tidak hilang
err := db.Model(&Payment{}).
	Select("round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2)").
	Scan(&pct).Error // pct = 66.67
```

Jebakan yang sama ada di Go: kalau hasilnya ditampung ke `int64`, komanya hilang. Menghitung `success / total * 100` dengan dua `int64` di Go juga menghasilkan 0.

**Hasil:**

| Query | Hasil |
| --- | --- |
| baris 1: `... / COUNT(*) * 100` | `0` |
| baris 2: `100.0 * ... / COUNT(*)` | `66.6666666666666667` |
| baris 3: `round(...::numeric / COUNT(*) * 100, 2)` | `66.67` |

Baris 1 salah karena `4 / 6` dihitung duluan sebagai bilangan bulat, hasilnya `0`, lalu `0 * 100` tetap `0`.

Penyebabnya: di PostgreSQL, **bilangan bulat dibagi bilangan bulat hasilnya bilangan bulat**, sisa komanya dibuang. Jadi 7 sukses dari 10 payment: `7 / 10` = `0`, lalu `0 * 100` = `0`.

Solusinya: kalikan dengan `100.0` **di depan** (supaya angkanya jadi desimal sebelum dibagi), atau ubah ke `numeric` dengan `::numeric`. Urutannya penting. `7 / 10 * 100.0` tetap 0, karena `7 / 10` sudah dihitung duluan.

## 4. Persentase dari total

**Masalahnya:** kita ingin jumlah payment per status, sekaligus persentasenya terhadap semua payment.

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | success |
| 6 | pending |

Sama dengan trik 3.

```sql
-- jumlah payment per status + persentasenya dari semua payment
SELECT status, COUNT(*),
       round(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage   -- bagi dengan total semua
FROM payments
GROUP BY status;
```

**Dengan GORM:**

```go
type StatusShare struct {
	Status     string
	Count      int64
	Percentage float64
}

var rows []StatusShare
err := db.Model(&Payment{}).
	Select("status, COUNT(*) AS count, round(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage").
	Group("status").
	Scan(&rows).Error
```

**Hasil:**

| status | count | percentage |
| --- | --- | --- |
| success | 4 | 66.67 |
| failed | 1 | 16.67 |
| pending | 1 | 16.67 |

Setiap baris dibagi dengan total semua payment, yaitu 6.

`SUM(COUNT(*)) OVER ()` artinya "jumlahkan semua hasil `COUNT(*)` dari semua kelompok". Hasilnya total semua payment, yang ditempelkan ke setiap baris. Ini window function (lihat bab 10).

## 5. Satu baris per kelompok: `DISTINCT ON`

**Masalahnya:** kita ingin payment **terakhir** dari setiap customer, satu baris per customer.

**Data:**

`payments` (kolom lain tidak ditampilkan)

| id | customer_id | created_at |
| --- | --- | --- |
| 1 | 1 | 2026-03-01 09:00 |
| 2 | 2 | 2026-03-01 10:00 |
| 3 | 1 | 2026-03-03 08:00 |
| 4 | 2 | 2026-03-03 11:00 |
| 5 | 1 | 2026-03-04 15:00 |
| 6 | 2 | 2026-03-04 16:00 |

```sql
-- payment terakhir setiap customer
SELECT DISTINCT ON (customer_id) *                -- ambil satu baris per customer
FROM payments
ORDER BY customer_id, created_at DESC, id DESC;   -- terbaru di atas, jadi itu yang diambil
```

**Dengan GORM:**

```go
var last []Payment
err := db.Select("DISTINCT ON (customer_id) *"). // satu baris per customer
	Order("customer_id, created_at DESC, id DESC"). // terbaru di atas
	Find(&last).Error
```

GORM tidak punya method untuk `DISTINCT ON` (`Distinct()` hanya menghasilkan `DISTINCT` biasa), jadi ditulis di `Select`. Hasilnya baris `payments` utuh, jadi bisa pakai `Find`.

**Hasil:** (kolom lain tidak ditampilkan)

| id | customer_id | created_at |
| --- | --- | --- |
| 5 | 1 | 2026-03-04 15:00 |
| 6 | 2 | 2026-03-04 16:00 |

Andi (customer 1) punya 3 payment, yang terbaru id 5. Bela (customer 2) juga 3, yang terbaru id 6. Cici tidak punya payment, jadi tidak muncul.

Cara kerja `DISTINCT ON (customer_id)`: urutkan data dulu dengan `ORDER BY`, lalu untuk setiap `customer_id` ambil **baris pertama saja**. Karena diurutkan `created_at DESC`, baris pertama adalah payment terbaru. `id DESC` ditambahkan supaya hasilnya pasti kalau ada dua payment dengan waktu yang sama.

Ini lebih singkat daripada `ROW_NUMBER()` + CTE. Tapi `DISTINCT ON` hanya bisa ambil 1 baris per kelompok. Untuk top-N (lebih dari 1) per kelompok, pakai `ROW_NUMBER()` atau `LATERAL ... LIMIT N` (bab 16 dan 10).

## 6. Nilai tertinggi ke-N dan yang seri

**Masalahnya:** (a) kita ingin nominal tertinggi **kedua**, dan (b) kita ingin merchant dengan total tertinggi, tapi kalau ada dua merchant yang totalnya sama-sama tertinggi, keduanya harus muncul.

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

```sql
-- nominal distinct tertinggi kedua
SELECT DISTINCT amount FROM payments ORDER BY amount DESC OFFSET 1 LIMIT 1;

-- merchant (bisa lebih dari satu) dengan total sukses tertinggi
SELECT m.name, SUM(p.amount) AS total
FROM merchants m JOIN payments p ON p.merchant_id = m.id
WHERE p.status = 'success'
GROUP BY m.id
ORDER BY total DESC
FETCH FIRST 1 ROWS WITH TIES;   -- ambil yang teratas, plus yang totalnya sama
```

**Dengan GORM:**

```go
// (a) nominal distinct tertinggi kedua
var second int64
err := db.Model(&Payment{}).
	Distinct("amount").
	Order("amount DESC").
	Offset(1).Limit(1). // lewati 1, ambil 1
	Scan(&second).Error // second = 30000

// (b) GORM tidak punya method untuk FETCH ... WITH TIES, jadi pakai Raw
type MerchantTotal struct {
	Name  string
	Total int64
}
var top []MerchantTotal
err = db.Raw(`SELECT m.name, SUM(p.amount) AS total
	FROM merchants m JOIN payments p ON p.merchant_id = m.id
	WHERE p.status = ?
	GROUP BY m.id
	ORDER BY total DESC
	FETCH FIRST 1 ROWS WITH TIES`, "success").Scan(&top).Error
```

`Limit(1)` di GORM sama dengan `LIMIT 1`: merchant yang seri tidak ikut.

Query pertama menghasilkan `30000`. Tanpa `DISTINCT`, hasilnya `50000`, karena 50000 muncul dua kali (id 1 dan 4), jadi baris kedua juga 50000.

**Hasil:** query kedua

| name | total |
| --- | --- |
| Toko Budi | 80000 |
| Kopi Sari | 80000 |

Toko Budi (50000 + 30000) dan Kopi Sari (50000 + 30000) sama-sama 80000. Dengan `LIMIT 1`, hanya satu yang muncul, padahal keduanya sama-sama tertinggi.

- `OFFSET 1 LIMIT 1` artinya "lewati 1 baris, lalu ambil 1 baris". `DISTINCT` dipakai supaya nominal yang sama tidak dihitung dua kali.
- `FETCH FIRST 1 ROWS WITH TIES` (PG 13+) mirip `LIMIT 1`, tapi baris lain yang nilainya **sama** dengan baris terakhir ikut disertakan. Kalau dua merchant sama-sama total 5 juta di posisi teratas, dua-duanya muncul.

Di MySQL, kasus (b) harus memakai subquery `= (SELECT MAX(...))` atau `RANK()`.

## 7. `RETURNING`: hemat satu query

**Masalahnya:** setelah `INSERT`/`UPDATE`/`DELETE`, kita sering butuh data hasilnya (id baru, sisa stok, baris yang dihapus). Di MySQL, itu biasanya butuh query `SELECT` tambahan.

**Data:**

`orders`

| id | user_id | status | total_amount |
| --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 |
| 2 | 1 | PAID | 80000 |
| 3 | 2 | PENDING | 200000 |

`products`

| id | name | stock |
| --- | --- | --- |
| 1 | Keripik | 5 |
| 2 | Mouse | 3 |
| 3 | Teh Botol | 10 |
| 4 | Roti | 0 |

`email_queue`

| id | to_email |
| --- | --- |
| 1 | andi@mail.com |
| 2 | bela@mail.com |
| 3 | cici@mail.com |

Di PostgreSQL, tambahkan `RETURNING` di akhir perintah, dan hasilnya langsung dikembalikan:

```sql
-- buat lalu langsung dapat id-nya
INSERT INTO orders (user_id, total_amount) VALUES (2, 300000) RETURNING id;

-- potong stok, sekaligus tahu sisanya. Tidak ada baris = stok kurang
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2 RETURNING stock;

-- kosongkan antrian sekaligus mengambil isinya
DELETE FROM email_queue WHERE id IN (
    -- ambil 100 id, lewati yang sedang dikunci worker lain
    SELECT id FROM email_queue ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED
) RETURNING *;
```

**Dengan GORM:**

```go
// 1. Create: GORM otomatis menambahkan RETURNING "id" dan mengisi order.ID
order := Order{UserID: 2, TotalAmount: 300000}
if err := db.Create(&order).Error; err != nil {
	// tangani error
}
fmt.Println(order.ID) // 4

// 2. potong stok hanya kalau cukup; sisa stok masuk ke p.Stock
var p Product
res := db.Model(&p).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "stock"}}}).
	Where("id = ? AND stock >= ?", 1, 2).
	Update("stock", gorm.Expr("stock - ?", 2)) // dihitung di database
if res.RowsAffected == 0 {
	// tidak ada baris yang berubah = stok kurang
}
fmt.Println(p.Stock) // 3

// 3. ambil 100 email sekaligus menghapusnya dari antrian
var emails []EmailQueue
sub := db.Model(&EmailQueue{}).Select("id").Order("id").Limit(100).
	Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}) // FOR UPDATE SKIP LOCKED
err := db.Clauses(clause.Returning{}). // RETURNING *: baris yang dihapus masuk ke emails
	Where("id IN (?)", sub).
	Delete(&emails).Error
```

`clause.Returning` hanya berguna di PostgreSQL. Di MySQL, GORM mengabaikannya (bab GORM "MySQL vs PostgreSQL").

**Hasil:**

Contoh 1 mengembalikan id order baru, yaitu `4`.

Contoh 2, kalau dijalankan tiga kali berturut-turut:

| Dijalankan ke- | Hasil `RETURNING stock` |
| --- | --- |
| 1 | 3 |
| 2 | 1 |
| 3 | tidak ada baris: stok tinggal 1, tidak cukup |

Contoh 3 mengembalikan ketiga baris yang dihapus (id 1, 2, 3 beserta email-nya), dan setelah itu `email_queue` kosong.

- Contoh 1: buat order, langsung dapat `id`-nya (tanpa `LAST_INSERT_ID()`).
- Contoh 2: kurangi stok hanya kalau cukup, sekaligus dapat sisanya. Kalau tidak ada baris yang kembali, berarti stok tidak cukup.
- Contoh 3: ambil 100 email dari antrian, sekaligus hapus dari tabel. `SKIP LOCKED` membuat beberapa worker bisa jalan bersamaan tanpa mengambil email yang sama (lihat bab 12).

## 8. Upsert dan "insert kalau belum ada"

**Upsert** artinya "insert, tapi kalau datanya sudah ada, update saja". Contoh: hitung jumlah view produk per hari. Kalau baris hari ini belum ada, buat baru. Kalau sudah ada, tambah 1.

**Data:**

`product_views`

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 4 |

`categories`

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |

Anggap hari ini `2026-03-10`.

```sql
-- tambah 1 view hari ini, atau buat barisnya kalau belum ada
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE SET views = product_views.views + 1;

-- tambah kategori hanya kalau belum ada, tanpa error
INSERT INTO categories (name) VALUES ('Makanan') ON CONFLICT (name) DO NOTHING;
```

**Dengan GORM:**

```go
// tambah 1 view hari ini, atau buat barisnya kalau belum ada
view := ProductView{ProductID: 1, ViewDate: time.Now(), Views: 1} // kolom DATE: jamnya dibuang
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "product_id"}, {Name: "view_date"}}, // kalau bentrok di sini...
	DoUpdates: clause.Assignments(map[string]any{
		"views": gorm.Expr("product_views.views + 1"), // ...tambah 1 ke nilai yang sudah ada
	}),
}).Create(&view).Error

// tambah kategori hanya kalau belum ada, tanpa error
res := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoNothing: true,
}).Create(&Category{Name: "Makanan"})
// res.RowsAffected == 0 artinya kategori sudah ada
```

`time.Now()` memakai tanggal dari jam aplikasi, sedangkan `CURRENT_DATE` memakai jam database. Hasilnya sama selama zona waktunya sama.

**Hasil:**

Setelah query pertama, baris hari ini bertambah 1:

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 5 |

Kalau query yang sama dijalankan besok (`2026-03-11`), belum ada baris untuk tanggal itu, jadi dibuat baris baru `(1, 2026-03-11, 1)`.

Query kedua tidak mengubah apa-apa, karena `Makanan` sudah ada. Tidak ada error, PostgreSQL hanya melaporkan `INSERT 0 0` (0 baris ditambahkan).

- `ON CONFLICT (...) DO UPDATE`: kalau bentrok dengan unique key, jalankan update. `product_views.views` merujuk ke nilai yang sudah ada di tabel.
- `ON CONFLICT (...) DO NOTHING`: kalau sudah ada, lewati saja tanpa error.

**Kenapa ini penting di PostgreSQL:** `INSERT` biasa yang gagal karena duplikat di dalam transaksi membuat **seluruh transaksi rusak**, dan semua perintah berikutnya ditolak (bab 12). `ON CONFLICT` menghindari error itu sejak awal.

## 9. Pencarian tidak peka huruf besar-kecil

**Masalahnya:** di MySQL (dengan collation default), `'mouse'` dan `'Mouse'` dianggap sama. Di PostgreSQL **tidak**. Perbandingan teks membedakan huruf besar dan kecil.

**Data:**

`products`

| id | name |
| --- | --- |
| 1 | Mouse |
| 2 | Mouse Pad |
| 3 | Keyboard |

`users`

| id | email |
| --- | --- |
| 1 | Jason@Mail.com |

```sql
WHERE name = 'mouse'            -- tidak cocok dengan 'Mouse'
WHERE name ILIKE '%mouse%'      -- cocok
WHERE lower(email) = lower($1)  -- dengan index: CREATE INDEX ... ON users (lower(email))
```

**Dengan GORM:**

```go
var products []Product
err := db.Where("name ILIKE ?", "%mouse%").Find(&products).Error // Mouse, Mouse Pad

email := "jason@mail.com" // yang diketik user saat login
var user User
err = db.Where("lower(email) = lower(?)", email).First(&user).Error // user 1
```

**Hasil:**

| Baris | Hasil |
| --- | --- |
| `name = 'mouse'` | tidak ada (0 baris) |
| `name ILIKE '%mouse%'` | Mouse, Mouse Pad |
| `lower(email) = lower($1)`, `$1 = 'jason@mail.com'` | user 1 (`Jason@Mail.com`) |

- `ILIKE` adalah `LIKE` yang tidak membedakan huruf besar-kecil.
- `lower(email) = lower($1)` mengubah kedua sisi ke huruf kecil sebelum dibandingkan. Supaya tetap cepat, buat index pada `lower(email)` (expression index).

**Bug yang sering terjadi setelah pindah dari MySQL:** user mendaftar dengan `Jason@Mail.com`, lalu login dengan `jason@mail.com`, dan login gagal. Solusinya: simpan email selalu dalam huruf kecil, atau pakai unique index pada `lower(email)`.

## 10. Tanda kutip ganda bukan string

**Masalahnya:** di MySQL, `"Makanan"` bisa dipakai sebagai teks. Di PostgreSQL, tanda kutip ganda artinya **nama kolom atau tabel**, bukan teks.

**Data:**

`products`

| id | name | category |
| --- | --- | --- |
| 1 | Keripik | Makanan |
| 2 | Mouse | Elektronik |
| 3 | Teh Botol | Minuman |
| 4 | Roti | Makanan |

```sql
SELECT * FROM products WHERE category = "Makanan";   -- SALAH: dibaca sebagai nama kolom
-- ERROR: column "Makanan" does not exist
SELECT * FROM products WHERE category = 'Makanan';   -- benar
```

**Dengan GORM:**

```go
var products []Product
err := db.Where("category = ?", "Makanan").Find(&products).Error // Keripik, Roti
```

Kirim nilai lewat `?`, jangan ditulis langsung di string. GORM mengirimnya sebagai nilai, jadi masalah tanda kutip ini tidak terjadi. `db.Where("category = \"Makanan\"")` tetap error `column "Makanan" does not exist`.

**Hasil:** query pertama gagal dengan error di atas. Query kedua (kolom lain tidak ditampilkan):

| id | name | category |
| --- | --- | --- |
| 1 | Keripik | Makanan |
| 4 | Roti | Makanan |

PostgreSQL membaca `"Makanan"` sebagai "kolom bernama Makanan", lalu bingung karena kolom itu tidak ada. Teks (string) **selalu** pakai tanda kutip tunggal: `'Makanan'`.

Jebakan terkait: jangan membuat tabel dengan nama berhuruf besar di dalam tanda kutip, misalnya `CREATE TABLE "Categories"`. PostgreSQL mengubah nama tanpa tanda kutip menjadi huruf kecil. Jadi setelah itu `SELECT * FROM Categories` dibaca sebagai `categories` dan tidak ketemu. Setiap query wajib menulis `"Categories"` persis, lengkap dengan tanda kutip.

## 11. `NOT IN` dengan NULL dan `NOT EXISTS`

**Masalahnya:** kita ingin customer yang **belum pernah** punya payment.

**Data:**

`customers`

| id | name |
| --- | --- |
| 1 | Andi |
| 2 | Bela |
| 3 | Cici |

`payments`

| id | customer_id |
| --- | --- |
| 1 | 1 |
| 2 | 2 |
| 3 | 1 |
| 4 | 2 |
| 5 | 1 |
| 6 | 2 |

```sql
-- customer yang belum pernah punya payment
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

**Dengan GORM:**

```go
var customers []Customer
err := db.Where("NOT EXISTS (?)",
	db.Table("payments p").Select("1").Where("p.customer_id = customers.id"), // subquery
).Find(&customers).Error // Cici
```

Query GORM yang dimasukkan ke `?` (tanpa `Find`/`Scan` di ujungnya) menjadi subquery.

**Hasil:**

| id | name |
| --- | --- |
| 3 | Cici |

Sekarang lihat jebakan `NOT IN`. Misalnya ada satu payment tambahan (id 7) dari tamu tanpa akun, jadi `customer_id`-nya `NULL`.

```sql
-- versi NOT IN: kelihatannya sama saja
SELECT c.* FROM customers c
WHERE c.id NOT IN (SELECT customer_id FROM payments);
```

Setelah ada payment id 7, `NOT EXISTS` tetap mengembalikan Cici, tapi `NOT IN` jadi kosong (0 baris) tanpa error. Penyebabnya, PostgreSQL tidak bisa memastikan `3 <> NULL`, jadi tidak ada customer yang lolos.

Sama dengan MySQL: selalu pilih `NOT EXISTS`, jangan `NOT IN (SELECT ...)`. Kalau hasil subquery `NOT IN` mengandung satu saja `NULL`, seluruh hasilnya jadi kosong tanpa error.

## 12. Filter `LEFT JOIN` di `ON`

**Masalahnya:** kita ingin semua user beserta jumlah order `PAID`-nya, termasuk user yang belum punya order `PAID` (jumlahnya 0).

**Data:**

`users`

| id | name |
| --- | --- |
| 1 | Andi |
| 2 | Bela |
| 3 | Cici |

`orders`

| id | user_id | status |
| --- | --- | --- |
| 1 | 1 | PAID |
| 2 | 1 | PAID |
| 3 | 2 | PENDING |

```sql
-- semua user + jumlah order PAID-nya (0 kalau tidak ada)
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- syarat PAID di ON, bukan WHERE
GROUP BY u.id;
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
	Joins("LEFT JOIN orders o ON o.user_id = u.id AND o.status = ?", "PAID"). // syarat PAID di ON
	Group("u.id").
	Scan(&rows).Error
```

Jangan pindahkan syaratnya ke `.Where("o.status = ?", "PAID")`. `Where` di GORM menjadi `WHERE` biasa, jadi Bela dan Cici hilang.

**Hasil:**

| name | paid_orders |
| --- | --- |
| Andi | 2 |
| Bela | 0 |
| Cici | 0 |

Kalau `o.status = 'PAID'` dipindah ke `WHERE`, hasilnya tinggal satu baris, `Andi | 2`. Bela (order-nya `PENDING`) dan Cici (tidak punya order) hilang.

Sama dengan MySQL: syarat untuk tabel kanan (`o.status = 'PAID'`) harus ditulis di `ON`, bukan di `WHERE`. Kalau ditulis di `WHERE`, user tanpa order (yang `o.status`-nya `NULL`) ikut terbuang, sehingga `LEFT JOIN` berubah jadi seperti `INNER JOIN`.

## 13. Laporan tanpa tanggal bolong: `generate_series`

**Masalahnya:** laporan revenue harian. Kalau tanggal 5 tidak ada payment, `GROUP BY` biasa tidak akan menampilkan tanggal 5 sama sekali. Grafik jadi bolong.

Solusinya: buat dulu daftar **semua** tanggal dengan `generate_series`, lalu `LEFT JOIN` ke payment. Tanggal tanpa payment tetap muncul dengan revenue 0.

**Data:**

`payments`

| amount | status | created_at |
| --- | --- | --- |
| 50000 | success | 2026-03-01 09:00 |
| 30000 | failed | 2026-03-01 10:00 |
| 30000 | success | 2026-03-03 08:00 |
| 50000 | success | 2026-03-03 11:00 |
| 30000 | success | 2026-03-04 15:00 |
| 20000 | pending | 2026-03-04 16:00 |

```sql
-- revenue harian Maret 2026, tanggal tanpa payment tetap muncul
SELECT d::date AS tanggal, COALESCE(SUM(p.amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-31', INTERVAL '1 day') d   -- tanggal 1-31
LEFT JOIN payments p
       -- payment sukses yang terjadi di tanggal itu
       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day' AND p.status = 'success'
GROUP BY d ORDER BY d;
```

**Dengan GORM:**

```go
type DailyRevenue struct {
	Tanggal time.Time
	Revenue int64
}

var days []DailyRevenue
err := db.Raw(`SELECT d::date AS tanggal, COALESCE(SUM(p.amount), 0) AS revenue
	FROM generate_series(?::date, ?::date, INTERVAL '1 day') d
	LEFT JOIN payments p
	       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day' AND p.status = 'success'
	GROUP BY d ORDER BY d`, "2026-03-01", "2026-03-31").Scan(&days).Error
```

GORM tidak punya method untuk `generate_series`, jadi pakai `Raw`. Tanggal awal dan akhir tetap dikirim lewat `?`.

**Hasil:** 31 baris, satu per tanggal (dipotong di tengah):

| tanggal | revenue |
| --- | --- |
| 2026-03-01 | 50000 |
| 2026-03-02 | 0 |
| 2026-03-03 | 80000 |
| 2026-03-04 | 30000 |
| 2026-03-05 | 0 |
| … | … |
| 2026-03-31 | 0 |

Tanggal 2 dan 5 tetap muncul dengan 0. Tanggal 4 hanya 30000, karena payment 20000 masih `pending`.

## 14. Group per bulan: `date_trunc`

**Masalahnya:** kita ingin total payment per bulan.

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 100000 | success | 2026-01-15 10:00 |
| 2 | 50000 | success | 2026-01-20 13:30 |
| 3 | 75000 | failed | 2026-02-03 09:00 |
| 4 | 200000 | success | 2026-03-17 14:22 |

```sql
-- total payment sukses per bulan selama 2026
SELECT date_trunc('month', created_at) AS bulan, SUM(amount)   -- tanggal dipotong ke awal bulan
FROM payments
WHERE status = 'success' AND created_at >= '2026-01-01' AND created_at < '2027-01-01'
GROUP BY 1 ORDER BY 1;   -- 1 = kolom pertama (bulan)
```

**Dengan GORM:**

```go
type MonthlyTotal struct {
	Bulan time.Time
	Sum   int64
}

var rows []MonthlyTotal
err := db.Model(&Payment{}).
	Select("date_trunc('month', created_at) AS bulan, SUM(amount) AS sum").
	Where("status = ? AND created_at >= ? AND created_at < ?", "success", "2026-01-01", "2027-01-01").
	Group("bulan").Order("bulan"). // sama dengan GROUP BY 1 ORDER BY 1
	Scan(&rows).Error
```

**Hasil:** (zona waktu sesi `Asia/Jakarta`, jadi tertulis `+07`)

| bulan | sum |
| --- | --- |
| 2026-01-01 00:00:00+07 | 150000 |
| 2026-03-01 00:00:00+07 | 200000 |

Februari tidak muncul, karena satu-satunya payment di bulan itu `failed`. Kalau bulan kosong tetap harus muncul, pakai cara trik 13.

`date_trunc('month', created_at)` "memotong" tanggal ke awal bulan. Contohnya `2026-03-17 14:22` menjadi `2026-03-01 00:00`. Semua payment di bulan Maret jadi punya nilai yang sama, sehingga bisa di-`GROUP BY`.

**Penting untuk performa:** filter rentang tanggal tetap ditulis sebagai `>=` dan `<` di kolom aslinya (`created_at`), supaya index di `created_at` terpakai. `date_trunc` cukup dipakai di `SELECT` dan `GROUP BY`. Kalau ditulis `WHERE date_trunc(...) = ...`, index biasa tidak terpakai.

## 15. `NULLS LAST` saat mengurutkan

**Masalahnya:** saat mengurutkan harga dari yang termahal, produk yang harganya kosong (`NULL`) malah muncul paling atas.

**Data:**

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 15000.00 |
| 2 | Mouse | 120000.00 |
| 3 | Teh Botol | NULL |
| 4 | Roti | 8000.00 |

```sql
SELECT * FROM products ORDER BY price DESC NULLS LAST;   -- termahal dulu, harga NULL paling bawah
```

**Dengan GORM:**

```go
var products []Product
err := db.Order("price DESC NULLS LAST").Find(&products).Error
```

**Hasil:** (kolom lain tidak ditampilkan)

| name | price |
| --- | --- |
| Mouse | 120000.00 |
| Keripik | 15000.00 |
| Roti | 8000.00 |
| Teh Botol | NULL |

Tanpa `NULLS LAST`, Teh Botol (harga `NULL`) ada di baris paling atas.

Di PostgreSQL, `NULL` dianggap **lebih besar** dari semua nilai. Jadi `DESC` menaruh `NULL` di **atas**, dan produk tanpa harga tiba-tiba terlihat sebagai "termahal". (Di MySQL kebalikannya, `NULL` dianggap paling kecil.) `NULLS LAST` memaksa `NULL` ditaruh di bawah.

## 16. Keyset pagination dengan row comparison

**Masalahnya:** pagination dengan `OFFSET 10000` makin lambat di halaman belakang, karena database tetap harus melewati 10.000 baris dulu.

**Keyset pagination** tidak memakai `OFFSET`. Aplikasi mengingat baris terakhir di halaman sebelumnya, lalu meminta "baris setelah baris itu".

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 535 | 2026-03-01 11:00 |
| 534 | 2026-03-01 10:00 |
| 533 | 2026-03-01 10:00 |
| 532 ← terakhir | 2026-03-01 10:00 |
| 531 | 2026-03-01 10:00 |
| 530 | 2026-03-01 09:30 |

Baris terakhir di halaman sebelumnya adalah id 532.

```sql
CREATE INDEX idx_payments_created_id ON payments (created_at DESC, id DESC);  -- urutan halaman

-- ambil 20 payment setelah baris terakhir halaman sebelumnya
SELECT * FROM payments
WHERE (created_at, id) < ('2026-03-01 10:00:00+07', 532)   -- lebih lama dari baris terakhir
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

**Dengan GORM:**

```go
// lastCreatedAt dan lastID diambil dari baris terakhir halaman sebelumnya
var page []Payment
err := db.Where("(created_at, id) < (?, ?)", lastCreatedAt, lastID).
	Order("created_at DESC, id DESC").
	Limit(20).
	Find(&page).Error
// halaman berikutnya: pakai CreatedAt dan ID dari page[len(page)-1]
```

**Hasil:**

| id | created_at |
| --- | --- |
| 531 | 2026-03-01 10:00 |
| 530 | 2026-03-01 09:30 |

533 dan 534 jamnya sama dengan 532, tapi id-nya lebih besar, jadi sudah tampil di halaman sebelumnya. 531 jamnya sama dan id-nya lebih kecil, jadi ikut. Tidak ada baris yang terlewat atau muncul dua kali.

`(created_at, id) < ('2026-03-01 10:00:00+07', 532)` adalah perbandingan dua kolom sekaligus. Artinya: `created_at` lebih kecil, **atau** `created_at` sama tapi `id` lebih kecil. `id` dipakai sebagai penentu kalau ada beberapa payment dengan waktu yang sama.

PostgreSQL bisa memakai composite index untuk perbandingan baris `(a, b) < (x, y)` seperti ini, jadi bentuk ini ringkas sekaligus cepat. Di MySQL, bentuk ini lebih aman ditulis dengan `OR`.

## 17. Index untuk setiap foreign key

**Masalahnya:** PostgreSQL **tidak** otomatis membuat index untuk kolom foreign key (MySQL/InnoDB membuatnya otomatis). Tanpa index, `JOIN` lewat kolom itu jadi lambat. `DELETE` di tabel induk juga lambat, karena PostgreSQL harus mencari baris anak di seluruh tabel anak.

Query di bawah mencari foreign key yang belum punya index:

```sql
-- cari FK yang belum punya index (versi sederhana: kolom pertama FK)
SELECT c.conrelid::regclass AS tabel, a.attname AS kolom_fk
FROM pg_constraint c
JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
WHERE c.contype = 'f'          -- hanya constraint foreign key
  AND NOT EXISTS (              -- yang tidak punya index diawali kolom itu
      SELECT 1 FROM pg_index i
      WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1]
  );
```

**Contoh hasil**, kalau `payments.merchant_id` sudah punya index tapi `payments.customer_id` belum:

| tabel | kolom_fk |
| --- | --- |
| payments | customer_id |

Query ini versi sederhana: hanya mengecek kolom pertama dari foreign key, dan hanya mengecek apakah kolom itu menjadi kolom pertama sebuah index.

## 18. Hapus duplikat, sisakan satu

**Masalahnya:** tabel `guestbooks` punya beberapa baris dengan email yang sama. Kita ingin menyisakan satu baris per email (yang `id`-nya paling kecil) dan menghapus sisanya.

**Data:**

`guestbooks`

| id | email |
| --- | --- |
| 1 | a@mail.com |
| 2 | b@mail.com |
| 3 | a@mail.com |
| 4 | a@mail.com |
| 5 | b@mail.com |

```sql
-- hapus email duplikat, sisakan baris dengan id terkecil
DELETE FROM guestbooks g
USING guestbooks g2                -- pasangkan tabel dengan dirinya sendiri
WHERE g.email = g2.email AND g.id > g2.id;

-- tanpa kolom id: pakai ctid (alamat fisik baris)
DELETE FROM guestbooks a USING guestbooks b
WHERE a.email = b.email AND a.ctid > b.ctid;
```

**Dengan GORM:**

```go
res := db.Exec(`DELETE FROM guestbooks g
	USING guestbooks g2
	WHERE g.email = g2.email AND g.id > g2.id`)
fmt.Println(res.RowsAffected) // 3
```

GORM tidak punya method untuk `DELETE ... USING`, jadi pakai `Exec`. `RowsAffected` berisi jumlah baris yang dihapus.

**Hasil:** isi `guestbooks` setelah query pertama (PostgreSQL melaporkan `DELETE 3`):

| id | email |
| --- | --- |
| 1 | a@mail.com |
| 2 | b@mail.com |

Baris 3 dan 4 punya pasangan `a@mail.com` dengan id lebih kecil (id 1), baris 5 punya pasangan `b@mail.com` (id 2). Jadi ketiganya dihapus.

Cara membacanya: tabel `guestbooks` dipasangkan dengan dirinya sendiri (`g` dan `g2`). Hapus baris `g` kalau ada baris lain `g2` dengan email yang sama dan `id` yang lebih kecil. Baris dengan `id` terkecil tidak punya pasangan yang lebih kecil, jadi selamat.

Kalau tabelnya tidak punya kolom `id`, pakai `ctid`, yaitu alamat fisik baris yang disediakan PostgreSQL untuk setiap baris.

## 19. `COUNT(*)` tabel besar lambat

**Masalahnya:** `SELECT COUNT(*) FROM payments` di tabel jutaan baris terasa lambat.

Penyebabnya MVCC (bab 12): setiap transaksi bisa melihat versi data yang berbeda, jadi PostgreSQL harus memeriksa setiap baris, apakah baris itu terlihat oleh transaksi ini. Tidak ada angka total yang tinggal dibaca.

Kalau cukup angka **perkiraan** (misalnya "sekitar 1,2 juta transaksi" di dashboard), ambil dari statistik:

```sql
-- perkiraan jumlah baris dari statistik, hasilnya instan
SELECT reltuples::bigint AS estimate FROM pg_class WHERE oid = 'payments'::regclass;
```

**Dengan GORM:**

```go
var total int64
db.Model(&Payment{}).Count(&total) // SELECT count(*): tepat, tapi lambat di tabel besar

var estimate int64 // perkiraan dari statistik, instan
db.Raw("SELECT reltuples::bigint FROM pg_class WHERE oid = 'payments'::regclass").Scan(&estimate)

var exists bool // cukup tahu ada atau tidak
db.Raw("SELECT EXISTS (SELECT 1 FROM payments)").Scan(&exists)
```

Kalau yang ingin diketahui hanya "ada datanya atau tidak", pakai `EXISTS`, bukan `COUNT(*) > 0`. `EXISTS` berhenti begitu menemukan satu baris.

## 20. Lihat hasil sebelum commit

**Masalahnya:** kita mau menjalankan `UPDATE` besar dan ingin memastikan hasilnya benar sebelum disimpan permanen.

**Data:**

`products`

| id | name | category | price |
| --- | --- | --- | --- |
| 1 | Keripik | Makanan | 15000.00 |
| 2 | Mouse | Elektronik | 120000.00 |
| 3 | Teh Botol | Minuman | NULL |
| 4 | Roti | Makanan | 8000.00 |

```sql
BEGIN;      -- mulai transaksi
-- naikkan harga 10% dan tampilkan baris yang berubah
UPDATE products SET price = price * 1.1 WHERE category = 'Makanan' RETURNING id, name, price;
-- cek hasilnya
ROLLBACK;   -- batalkan semua (atau COMMIT untuk menyimpan)
```

**Dengan GORM:**

```go
tx := db.Begin() // BEGIN

var changed []Product
tx.Model(&changed).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "id"}, {Name: "name"}, {Name: "price"}}}).
	Where("category = ?", "Makanan").
	Update("price", gorm.Expr("price * ?", 1.1)) // baris yang berubah masuk ke changed

fmt.Println(changed) // cek hasilnya
tx.Rollback()        // batalkan semua (atau tx.Commit() untuk menyimpan)
```

**Hasil:** yang ditampilkan `RETURNING`:

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 16500.00 |
| 4 | Roti | 8800.00 |

Setelah `ROLLBACK`, harganya kembali ke 15000.00 dan 8000.00, seolah `UPDATE` tidak pernah dijalankan.

Jalankan perubahan di dalam `BEGIN`, lihat hasilnya lewat `RETURNING`. Kalau salah, `ROLLBACK` dan tidak ada yang berubah. Kalau benar, `COMMIT`.

Karena di PostgreSQL perubahan struktur (DDL) juga bisa di-rollback, `ALTER TABLE` pun bisa dicoba dengan cara yang sama.

## 21. Kebiasaan kecil di PostgreSQL

- Nama tabel dan kolom pakai huruf kecil `snake_case` (misalnya `order_details`), tanpa tanda kutip.
- Teks (string) selalu pakai tanda kutip tunggal.
- Waktu kejadian pakai `TIMESTAMPTZ` (timestamp dengan zona waktu), uang pakai `NUMERIC`.
- Pakai `GENERATED ... AS IDENTITY` untuk id baru, dan `RETURNING` untuk mengambilnya.
- Buat index untuk setiap foreign key.
- Di production, buat index dengan `CREATE INDEX CONCURRENTLY` (tidak memblokir tulis ke tabel).
- Set `lock_timeout` sebelum menjalankan migration di production.
- Jangan biarkan transaksi terbuka lama (`idle in transaction`).
