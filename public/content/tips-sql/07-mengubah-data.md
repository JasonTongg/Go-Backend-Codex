Bab ini berisi trik untuk `INSERT`, `UPDATE`, dan `DELETE`. Tujuannya sama: data tetap benar walaupun banyak request datang bersamaan, dan kesalahan bisa dibatalkan sebelum tersimpan.

## 25. Atomic update untuk saldo dan stok

**Masalahnya:** kita ingin memotong saldo merchant atau stok produk, tapi hanya kalau jumlahnya cukup. Saldo dan stok tidak boleh menjadi minus, walaupun ada dua request yang datang di waktu yang sama.

**Atomic** artinya satu langkah yang tidak bisa disela di tengah jalan.

**Data:**

`merchants`

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | 1200 |
| 2 | Toko Budi | 300 |
| 3 | Toko Citra | 0 |

`products`

| id | name | stock |
| --- | --- | --- |
| 1 | Keripik | 5 |
| 2 | Mouse | 3 |

**MySQL:**

```sql
-- potong saldo 500 hanya jika cukup, dalam satu perintah
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- cek affected rows: 0 berarti saldo tidak cukup

-- potong stok 2 hanya jika cukup, lalu baca sisanya
START TRANSACTION;
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2;
SELECT stock FROM products WHERE id = 1;   -- baris ini masih dikunci oleh UPDATE di atas
COMMIT;
```

**PostgreSQL:**

```sql
-- potong saldo 500 hanya jika cukup, dalam satu perintah
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- cek affected rows: 0 berarti saldo tidak cukup

-- potong stok 2 hanya jika cukup, sekaligus tahu sisanya. Tidak ada baris = stok kurang
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2 RETURNING stock;
```

**GORM (PostgreSQL):**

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

var ErrInsufficientStock = errors.New("stok tidak cukup")

// potong stok hanya jika cukup, lalu kembalikan sisanya
func ReduceStock(db *gorm.DB, productID int64, qty int) (int, error) {
	var p Product
	res := db.Model(&p).
		Clauses(clause.Returning{Columns: []clause.Column{{Name: "stock"}}}). // sisa stok masuk ke p.Stock
		Where("id = ? AND stock >= ?", productID, qty).
		Update("stock", gorm.Expr("stock - ?", qty))
	if res.Error != nil {
		return 0, res.Error
	}
	if res.RowsAffected == 0 {
		return 0, ErrInsufficientStock
	}
	return p.Stock, nil
}

// contoh: ReduceStock(db, 1, 2) sama dengan SQL di atas
```

`gorm.Expr` membuat GORM menulis `SET balance = balance - 500`. Kalau ditulis `Update("balance", m.Balance-amount)`, GORM mengirim angka hasil hitungan Go, dan race condition di bawah bisa terjadi.

**Hasil:** isi `merchants` setelah `ChargeMerchant(db, 1, 500)` (`1 row affected`):

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | 700 |
| 2 | Toko Budi | 300 |
| 3 | Toko Citra | 0 |

Kalau perintah yang sama dijalankan untuk Toko Budi (`WHERE id = 2 AND balance >= 500`), hasilnya `0 rows affected` karena saldonya hanya 300. Saldonya tetap 300, tidak menjadi minus, dan `ChargeMerchant` mengembalikan `ErrInsufficientBalance`.

Potong stok Keripik sebanyak 2, dijalankan tiga kali berturut-turut: yang pertama mengembalikan sisa 3, yang kedua mengembalikan sisa 1, dan yang ketiga tidak mengubah apa-apa (tidak ada baris yang kembali) karena stok tinggal 1, tidak cukup untuk 2.

Kuncinya ada di syarat `balance >= 500` yang ditaruh di `WHERE`. Database mengecek syarat dan mengubah angka dalam satu langkah, jadi tidak ada celah di antaranya.

Jangan membaca saldo ke aplikasi, menghitung di kode, lalu menulis angka hasilnya (`SET balance = 700`). Kalau ada dua request di waktu yang sama, keduanya membaca saldo lama yang sama, dan perubahan salah satunya akan tertimpa. Ini disebut **race condition** (dua proses "balapan" mengubah data yang sama). Contohnya, saldo Toko Andi 1200, lalu datang request A (potong 500) dan request B (potong 300) bersamaan:

1. A membaca saldo: 1200.
2. B membaca saldo: 1200.
3. A menulis 1200 − 500 = 700.
4. B menulis 1200 − 300 = 900, menimpa tulisan A.

Saldo akhirnya 900, padahal seharusnya 400. Potongan 500 dari A hilang. Dengan `SET balance = balance - 500`, request kedua menunggu request pertama selesai, lalu menghitung dari saldo yang sudah berubah.

Kalau butuh beberapa langkah (misalnya potong saldo, lalu catat payment), pakai transaksi + `SELECT ... FOR UPDATE` (lihat [bab Transaction & Locking MySQL](#mysql--transaction-lock) dan [bab Transaction, MVCC & Locking PostgreSQL](#postgresql--transaction-lock)).

**Bedanya MySQL dan PostgreSQL:**

- Perintah potong saldo sama persis di keduanya.
- PostgreSQL bisa langsung mengembalikan sisa stok dengan `RETURNING` (trik 26). MySQL tidak punya `RETURNING`, jadi sisa stok dibaca dengan `SELECT` terpisah di dalam transaksi yang sama. Selama transaksi belum `COMMIT`, baris itu masih dikunci oleh `UPDATE`, jadi request lain tidak bisa mengubahnya di antara `UPDATE` dan `SELECT`. Cek dulu affected rows: kalau 0, stok tidak cukup, dan angka dari `SELECT` adalah stok lama yang tidak dipotong.

## 26. `RETURNING`: ambil hasil tanpa query tambahan

**Masalahnya:** setelah `INSERT`/`UPDATE`/`DELETE`, kita sering butuh data hasilnya: id baru, sisa stok, atau baris yang dihapus. Tanpa `RETURNING`, itu butuh query `SELECT` tambahan.

Contoh di sini: membuat order lalu mendapat id-nya, dan mengambil email dari antrian sekaligus menghapusnya. Contoh `UPDATE ... RETURNING` (sisa stok) ada di trik 25.

**Data:**

`orders`

| id | user_id | status | total_amount | ordered_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 | 2026-03-01 10:00 |
| 2 | 1 | PAID | 80000 | 2026-03-02 14:30 |
| 3 | 2 | PENDING | 200000 | 2026-03-03 09:15 |

`email_queue`

| id | to_email |
| --- | --- |
| 1 | andi@mail.com |
| 2 | bela@mail.com |
| 3 | cici@mail.com |

**MySQL:**

```sql
-- 1. buat order, lalu ambil id-nya di koneksi yang sama
INSERT INTO orders (user_id, status, total_amount, ordered_at) VALUES (2, 'PENDING', 300000, NOW());
SELECT LAST_INSERT_ID();   -- 4

-- 2. ambil 100 email dari antrian lalu hapus, dalam satu transaksi
START TRANSACTION;
-- kunci 100 baris, lewati yang sedang dikunci worker lain
SELECT id, to_email FROM email_queue ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED;
-- aplikasi mencatat id yang didapat (1, 2, 3), lalu menghapusnya
DELETE FROM email_queue WHERE id IN (1, 2, 3);
COMMIT;
```

**PostgreSQL:**

```sql
-- 1. buat order, langsung dapat id-nya
INSERT INTO orders (user_id, status, total_amount, ordered_at) VALUES (2, 'PENDING', 300000, NOW())
RETURNING id;

-- 2. kosongkan antrian sekaligus mengambil isinya
DELETE FROM email_queue WHERE id IN (
    -- ambil 100 id, lewati yang sedang dikunci worker lain
    SELECT id FROM email_queue ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED
) RETURNING *;
```

**GORM (PostgreSQL):**

```go
// buat order baru dan kembalikan id-nya
func CreateOrder(db *gorm.DB, userID, totalAmount int64) (int64, error) {
	order := Order{UserID: userID, TotalAmount: totalAmount, OrderedAt: time.Now()}
	if err := db.Create(&order).Error; err != nil {
		return 0, err
	}
	return order.ID, nil // diisi GORM dari RETURNING "id"
}

// contoh: CreateOrder(db, 2, 300000) sama dengan SQL di atas

// ambil sampai n email dari antrian, sekaligus menghapusnya
func TakeEmails(db *gorm.DB, n int) ([]EmailQueue, error) {
	var emails []EmailQueue
	sub := db.Model(&EmailQueue{}).Select("id").Order("id").Limit(n).
		Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}) // FOR UPDATE SKIP LOCKED
	// RETURNING *: baris yang dihapus masuk ke emails
	err := db.Clauses(clause.Returning{}).
		Where("id IN (?)", sub).
		Delete(&emails).Error
	return emails, err
}

// contoh: TakeEmails(db, 100) sama dengan SQL di atas
```

`db.Create` di PostgreSQL otomatis menambahkan `RETURNING "id"`, jadi tidak perlu `clause.Returning`. Field `Status` yang kosong diisi `PENDING` dari tag `default`. Bedanya hanya di `ordered_at`: SQL memakai `NOW()` (jam database), sedangkan GORM mengirim `time.Now()` (jam aplikasi). `clause.Returning{}` tanpa kolom berarti `RETURNING *`. Di MySQL, GORM mengabaikan `clause.Returning` (lihat [bab GORM MySQL vs PostgreSQL](#gorm--mysql-vs-postgresql)).

**Hasil:** yang dikembalikan contoh 2 (baris yang dihapus):

| id | to_email |
| --- | --- |
| 1 | andi@mail.com |
| 2 | bela@mail.com |
| 3 | cici@mail.com |

Setelah itu `email_queue` kosong. Contoh 1 mengembalikan id order baru, yaitu `4`.

- Contoh 1: buat order, langsung dapat `id`-nya.
- Contoh 2: ambil sampai 100 email dari antrian, sekaligus hapus dari tabel. `SKIP LOCKED` artinya baris yang sedang dikunci worker lain dilewati, bukan ditunggu. Jadi beberapa worker bisa jalan bersamaan tanpa mengambil email yang sama.

**Bedanya MySQL dan PostgreSQL:**

- MySQL 8 tidak punya `RETURNING`. Id baru diambil dengan `LAST_INSERT_ID()`. Nilainya disimpan per koneksi, jadi aman walaupun koneksi lain juga sedang insert, asal dipanggil di koneksi yang sama.
- Untuk antrian, MySQL butuh dua perintah (`SELECT ... FOR UPDATE SKIP LOCKED`, lalu `DELETE`) di dalam satu transaksi. Kunci dari `FOR UPDATE` bertahan sampai `COMMIT`, jadi worker lain tidak mengambil baris yang sama di antara keduanya. MySQL 8 mendukung `SKIP LOCKED`.
- Bentuk `DELETE ... WHERE id IN (SELECT ... FROM email_queue ... LIMIT 100)` ditolak MySQL, karena subquery membaca tabel yang sedang dihapus (error 1093) dan MySQL tidak menerima `LIMIT` di subquery `IN`. Karena itu id-nya diambil dulu oleh aplikasi.
- Di PostgreSQL, satu perintah `DELETE ... RETURNING` sudah atomic, jadi tidak perlu `BEGIN`/`COMMIT` sendiri.

## 27. Upsert dan "insert kalau belum ada"

**Masalahnya:** kita menghitung jumlah view produk per hari. Kalau baris hari ini belum ada, buat baru. Kalau sudah ada, tambah 1. Di tempat lain, kita ingin menambah kategori hanya kalau namanya belum ada, tanpa error.

**Upsert** artinya "insert, tapi kalau datanya sudah ada, update saja".

**Data:** anggap hari ini `2026-03-10`.

`product_views` (primary key: `product_id, view_date`)

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 4 |

`categories` (`name` unique)

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |

**MySQL:**

```sql
-- tambah 1 view produk hari ini, buat baris baru kalau belum ada
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURDATE(), 1)
ON DUPLICATE KEY UPDATE views = views + 1;   -- sudah ada: naikkan views saja

-- tambah kategori hanya kalau belum ada, tanpa error
INSERT INTO categories (name) VALUES ('Makanan')
ON DUPLICATE KEY UPDATE id = id;   -- sudah ada: tidak mengubah apa-apa
```

**PostgreSQL:**

```sql
-- tambah 1 view produk hari ini, buat baris baru kalau belum ada
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE SET views = product_views.views + 1;

-- tambah kategori hanya kalau belum ada, tanpa error
INSERT INTO categories (name) VALUES ('Makanan') ON CONFLICT (name) DO NOTHING;
```

**GORM (PostgreSQL):**

```go
// tambah 1 view produk hari ini, buat baris baru kalau belum ada
func AddProductView(db *gorm.DB, productID int64) error {
	return db.Clauses(clause.OnConflict{
		Columns: []clause.Column{{Name: "product_id"}, {Name: "view_date"}}, // kalau bentrok di sini...
		DoUpdates: clause.Assignments(map[string]any{
			"views": gorm.Expr("product_views.views + 1"), // ...tambah 1 ke nilai yang sudah ada
		}),
	}).Create(&ProductView{
		ProductID: productID,
		ViewDate:  time.Now(), // kolom DATE: jamnya dibuang
		Views:     1,
	}).Error
}

// contoh: AddProductView(db, 1) sama dengan SQL di atas

// tambah kategori hanya kalau belum ada; true kalau baris baru dibuat
func AddCategory(db *gorm.DB, name string) (bool, error) {
	res := db.Clauses(clause.OnConflict{
		Columns:   []clause.Column{{Name: "name"}},
		DoNothing: true,
	}).Create(&Category{Name: name})
	return res.RowsAffected == 1, res.Error // 0 artinya kategori sudah ada
}

// contoh: AddCategory(db, "Makanan") sama dengan SQL di atas
```

Di PostgreSQL, `Columns` wajib diisi untuk `DoUpdates`, karena `ON CONFLICT ... DO UPDATE` harus tahu unique key mana yang dicek. GORM juga menambahkan `RETURNING "id"` di akhir `INSERT` kategori. `time.Now()` memakai tanggal dari jam aplikasi, sedangkan `CURRENT_DATE` memakai jam database. Hasilnya sama selama zona waktunya sama.

**Hasil:** isi `product_views` setelah `AddProductView(db, 1)` lalu `AddProductView(db, 2)`:

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 5 |
| 2 | 2026-03-10 | 1 |

Baris produk 1 hari ini sudah ada, jadi `views` naik dari 4 menjadi 5. Baris produk 2 belum ada, jadi dibuat baru dengan `views = 1`. Kalau besok (`2026-03-11`) produk 1 dilihat lagi, belum ada baris untuk tanggal itu, jadi dibuat baris baru `(1, 2026-03-11, 1)`.

Insert kategori `Makanan` tidak mengubah apa-apa karena namanya sudah ada, dan tidak ada error. PostgreSQL melaporkan `INSERT 0 0` (0 baris ditambahkan), MySQL melaporkan `0 rows affected`.

- Upsert butuh `PRIMARY KEY` atau `UNIQUE` di kolom yang dicek (`product_id, view_date`, dan `name`), supaya database tahu kapan sebuah baris dianggap "sudah ada".
- Satu query ini menggantikan "cek dulu ada atau tidak, lalu insert atau update". Cara dua langkah itu rawan race condition: dua request bisa sama-sama melihat "belum ada" lalu sama-sama insert.

**Bedanya MySQL dan PostgreSQL:**

- MySQL: `ON DUPLICATE KEY UPDATE` berlaku untuk bentrok di unique key mana saja, tanpa menyebut kolomnya. PostgreSQL: `ON CONFLICT (kolom)` menyebut unique key yang dicek, dan wajib untuk `DO UPDATE`.
- Di PostgreSQL, nilai lama ditulis `product_views.views` (nama tabel di depan), dan nilai yang mau di-insert ditulis `EXCLUDED.views`. Tulis nama tabelnya, karena `views` saja bisa dianggap ambigu. Di MySQL, `views` saja sudah berarti nilai lama.
- MySQL melaporkan `2 rows affected` kalau baris di-update, `1 row affected` kalau baris baru dibuat, dan `0` kalau tidak ada yang berubah.
- Padanan `DO NOTHING` di MySQL adalah `ON DUPLICATE KEY UPDATE id = id` seperti di atas. Ada juga `INSERT IGNORE`, tapi hati-hati: `INSERT IGNORE` bukan hanya melewati duplikat. Error lain juga diubah menjadi warning, misalnya teks yang terlalu panjang dipotong diam-diam, jadi data yang salah bisa masuk tanpa ketahuan.
- **Kenapa ini penting di PostgreSQL:** `INSERT` biasa yang gagal karena duplikat di dalam transaksi membuat **seluruh transaksi rusak**, dan semua perintah berikutnya ditolak sampai `ROLLBACK` (lihat [bab Transaction, MVCC & Locking PostgreSQL](#postgresql--transaction-lock)). `ON CONFLICT` menghindari error itu sejak awal. Di MySQL, error duplikat hanya menggagalkan perintah itu, dan transaksinya bisa lanjut.

## 28. Hapus data duplikat, sisakan satu

**Masalahnya:** tabel `guestbooks` punya beberapa baris dengan email yang sama. Kita ingin menyisakan satu baris per email (yang `id`-nya paling kecil) dan menghapus sisanya.

**Data:**

`guestbooks`

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |
| 3 | ani@mail.com |
| 4 | ani@mail.com |
| 5 | beni@mail.com |

**MySQL:**

```sql
-- lihat dulu duplikatnya
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- hapus, sisakan id terkecil per email
DELETE g1 FROM guestbooks g1
JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id;   -- g1 = duplikat dengan id lebih besar
```

**PostgreSQL:**

```sql
-- lihat dulu duplikatnya
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- hapus, sisakan id terkecil per email
DELETE FROM guestbooks g
USING guestbooks g2                -- pasangkan tabel dengan dirinya sendiri
WHERE g.email = g2.email AND g.id > g2.id;

-- tanpa kolom id: pakai ctid (alamat fisik baris)
DELETE FROM guestbooks a USING guestbooks b
WHERE a.email = b.email AND a.ctid > b.ctid;
```

**GORM (PostgreSQL):**

```go
res := db.Exec(`DELETE FROM guestbooks g
	USING guestbooks g2
	WHERE g.email = g2.email AND g.id > g2.id`)
fmt.Println(res.RowsAffected) // 3
```

GORM tidak punya method untuk `DELETE ... USING`, jadi pakai `Exec`. `RowsAffected` berisi jumlah baris yang dihapus.

**Hasil:** isi `guestbooks` setelah `DELETE` (`3 rows affected`, di PostgreSQL `DELETE 3`):

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |

`SELECT` duplikat sebelumnya menunjukkan ani@mail.com 3 kali dan beni@mail.com 2 kali. Baris 3 dan 4 punya pasangan ani@mail.com dengan id lebih kecil (id 1), dan baris 5 punya pasangan beni@mail.com (id 2). Jadi ketiganya dihapus.

Cara membacanya: tabel `guestbooks` dipasangkan dengan dirinya sendiri (`g1`/`g2` di MySQL, `g`/`g2` di PostgreSQL). Hapus sebuah baris kalau ada baris lain dengan email yang sama dan `id` yang lebih kecil. Baris dengan `id` terkecil tidak punya pasangan yang lebih kecil, jadi selamat.

Lihat dulu duplikatnya dengan `SELECT` sebelum menghapus, dan jalankan `DELETE` di dalam transaksi (trik 29). Setelah bersih, tambahkan `UNIQUE (email)` supaya duplikat tidak muncul lagi.

**Bedanya MySQL dan PostgreSQL:**

- MySQL memakai `DELETE g1 FROM ... JOIN ...`, PostgreSQL memakai `DELETE FROM ... USING ...`. Tujuannya sama: menghapus dari tabel yang dipasangkan dengan dirinya sendiri.
- Cara yang terlihat lebih mudah, `DELETE FROM guestbooks WHERE id NOT IN (SELECT MIN(id) FROM guestbooks GROUP BY email)`, jalan di PostgreSQL tapi ditolak MySQL dengan error 1093 ("You can't specify target table ... for update in FROM clause"), karena subquery membaca tabel yang sedang dihapus.
- Kalau tabel tidak punya kolom `id`, PostgreSQL punya `ctid`, yaitu alamat fisik yang ada di setiap baris. MySQL tidak punya padanannya, jadi tabel perlu diberi kolom id dulu.

## 29. Lihat hasil sebelum commit

**Masalahnya:** kita mau menjalankan `UPDATE` besar dan ingin memastikan hasilnya benar sebelum disimpan permanen. Contoh: naikkan harga 10% untuk semua produk kategori Makanan (`category_id = 1`).

**Data:**

`products`

| id | name | category_id | price |
| --- | --- | --- | --- |
| 1 | Keripik | 1 | 15000.00 |
| 2 | Mouse | 3 | 120000.00 |
| 3 | Teh Botol | 2 | NULL |
| 4 | Roti | 1 | 8000.00 |

`categories`

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |
| 3 | Elektronik |

**MySQL:**

```sql
START TRANSACTION;   -- mulai transaksi
-- naikkan harga 10%
UPDATE products SET price = price * 1.1 WHERE category_id = 1;
-- cek hasilnya
SELECT id, name, price FROM products WHERE category_id = 1;
ROLLBACK;            -- batalkan semua (atau COMMIT untuk menyimpan)
```

**PostgreSQL:**

```sql
BEGIN;      -- mulai transaksi
-- naikkan harga 10% dan tampilkan baris yang berubah
UPDATE products SET price = price * 1.1 WHERE category_id = 1 RETURNING id, name, price;
-- cek hasilnya
ROLLBACK;   -- batalkan semua (atau COMMIT untuk menyimpan)
```

**GORM (PostgreSQL):**

```go
// naikkan harga 10% di satu kategori, kembalikan baris yang berubah, lalu batalkan
func PreviewPriceRise(db *gorm.DB, categoryID int64) ([]Product, error) {
	tx := db.Begin() // BEGIN
	if tx.Error != nil {
		return nil, tx.Error
	}
	defer tx.Rollback() // batalkan semua di akhir fungsi (pakai tx.Commit() untuk menyimpan)

	var changed []Product
	err := tx.Model(&changed).
		Clauses(clause.Returning{Columns: []clause.Column{{Name: "id"}, {Name: "name"}, {Name: "price"}}}).
		Where("category_id = ?", categoryID).
		Update("price", gorm.Expr("price * ?", 1.1)).Error // baris yang berubah masuk ke changed
	return changed, err
}

// contoh: PreviewPriceRise(db, 1) sama dengan SQL di atas
```

Semua perintah di dalam fungsi harus memakai `tx`, bukan `db`. Perintah yang memakai `db` berjalan di luar transaksi, jadi tidak ikut dibatalkan.

**Hasil:** baris yang ditampilkan (`RETURNING` di PostgreSQL, `SELECT` di MySQL):

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 16500.00 |
| 4 | Roti | 8800.00 |

Setelah `ROLLBACK`, harganya kembali ke 15000.00 dan 8000.00, seolah `UPDATE` tidak pernah dijalankan.

Jalankan perubahan di dalam transaksi, lalu lihat hasilnya. Kalau salah, `ROLLBACK` dan tidak ada yang berubah. Kalau benar, `COMMIT`.

**Bedanya MySQL dan PostgreSQL:**

- MySQL tidak punya `RETURNING`, jadi hasilnya dicek dengan `SELECT` terpisah sebelum `ROLLBACK`/`COMMIT`. Hati-hati kalau `UPDATE` mengubah kolom yang dipakai di `WHERE` (misalnya `SET category_id = 2 WHERE category_id = 1`): `SELECT` dengan `WHERE` yang sama tidak akan menemukan barisnya lagi. `RETURNING` di PostgreSQL selalu menampilkan baris yang benar-benar berubah.
- Di PostgreSQL, perubahan struktur tabel (DDL, misalnya `ALTER TABLE`) juga bisa di-rollback, jadi bisa dicoba dengan cara yang sama. Di MySQL, DDL langsung melakukan commit otomatis (**implicit commit**): perubahannya tersimpan, tidak bisa di-rollback, dan transaksi yang sedang berjalan ikut di-commit. Jadi jangan menjalankan `ALTER TABLE` di tengah transaksi MySQL yang mau dicek dulu.
