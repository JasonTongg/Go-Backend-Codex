Trik di halaman ini soal memilih baris yang tepat: mencari data yang tidak punya pasangan, mencari teks dengan `LIKE`, dan mengurutkan data yang berisi `NULL`. Beberapa di antaranya berjalan berbeda di MySQL dan PostgreSQL, jadi query yang benar di satu database bisa salah di database lain.

## 13. Cari yang tidak punya pasangan: `NOT EXISTS`, bukan `NOT IN`

**Masalahnya:** tampilkan customer yang **belum pernah** punya payment. Lalu, sebagai soal kedua, tampilkan customer yang punya **minimal satu** payment sukses.

**Data:**

`customers`

| id | name |
| --- | --- |
| 1 | Ani |
| 2 | Beni |
| 3 | Caca |
| 4 | Dodi |

`payments` (kolom lain tidak ditampilkan)

| id | customer_id | status |
| --- | --- | --- |
| 1 | 1 | success |
| 2 | 2 | failed |
| 3 | 1 | success |
| 4 | 2 | success |
| 5 | 4 | failed |
| 6 | 1 | success |
| 7 | 2 | pending |
| 8 | NULL | success |

Caca (id 3) belum pernah punya payment. Satu-satunya payment Dodi (id 4) gagal. Payment id 8 dibayar oleh tamu tanpa akun, jadi `customer_id`-nya `NULL`.

**MySQL:**

```sql
-- customer yang belum pernah punya payment
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);

-- JEBAKAN: versi NOT IN kelihatannya sama, tapi hasilnya kosong
SELECT c.* FROM customers c
WHERE c.id NOT IN (SELECT customer_id FROM payments);

-- soal kedua: customer yang punya minimal satu payment sukses
SELECT c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
// customer yang belum pernah punya payment
var customers []Customer
err := db.Where("NOT EXISTS (?)",
	db.Table("payments p").
		Select("1").
		Where("p.customer_id = customers.id"), // tabel utama tanpa alias: customers
).Find(&customers).Error

// soal kedua: nama customer yang punya minimal satu payment sukses
var names []string
err = db.Model(&Customer{}).
	Where("EXISTS (?)",
		db.Table("payments p").
			Select("1").
			Where("p.customer_id = customers.id AND p.status = ?", PaymentSuccess), // PaymentSuccess = "success"
	).
	Pluck("name", &names).Error
```

Query GORM yang dimasukkan ke `?` tanpa `Find` atau `Scan` di ujungnya menjadi subquery (query di dalam query). `Find(&customers)` menulis `FROM "customers"` tanpa alias, jadi subquery menyebut `customers.id`, bukan `c.id`. Jebakan `NOT IN` juga ada di GORM: `db.Where("id NOT IN (?)", db.Model(&Payment{}).Select("customer_id"))` menghasilkan `NOT IN (SELECT "customer_id" FROM "payments")` dan ikut kosong.

**Hasil:**

| id | name |
| --- | --- |
| 3 | Caca |

Query `NOT EXISTS` mengembalikan Caca. Query `NOT IN` mengembalikan **0 baris** tanpa error. Soal kedua mengembalikan Ani dan Beni. Dodi tidak muncul karena payment-nya gagal, dan Caca belum pernah bayar. Payment tamu (id 8) tidak dihitung milik siapa pun.

Kenapa `NOT IN` kosong? Ambil Caca (id 3) sebagai contoh:

1. Subquery menghasilkan daftar `1, 2, 1, 2, 4, 1, 2, NULL`.
2. `3 NOT IN (...)` sama artinya dengan `3 <> 1 AND 3 <> 2 AND ... AND 3 <> NULL`.
3. Semua perbandingan bernilai true, kecuali `3 <> NULL`. `NULL` artinya "tidak diketahui", jadi database tidak bisa memastikan id tamu itu bukan 3. Hasil perbandingannya juga `NULL`.
4. `true AND NULL` hasilnya `NULL`. `WHERE` hanya meloloskan baris yang hasilnya true, jadi Caca dibuang.

```anim
{
  "title": "Kenapa NOT IN membuang Caca",
  "layout": "flow",
  "nodes": [
    {"id": "sub", "label": "subquery", "sub": "`1, 2, 1, 2, 4, 1, 2, NULL`"},
    {"id": "exp", "label": "`3 NOT IN (...)`"},
    {"id": "cmp", "label": "perbandingan", "sub": "`3 <> NULL` → `NULL`"},
    {"id": "and", "label": "`true AND NULL`", "sub": "→ `NULL`"},
    {"id": "where", "label": "WHERE", "sub": "Caca dibuang"}
  ],
  "edges": [
    {"from": "sub", "to": "exp"},
    {"from": "exp", "to": "cmp"},
    {"from": "cmp", "to": "and"},
    {"from": "and", "to": "where"}
  ],
  "steps": [
    {"nodes": ["sub"], "text": "Subquery menghasilkan daftar `1, 2, 1, 2, 4, 1, 2, NULL`."},
    {"nodes": ["exp"], "edges": ["sub>exp"], "token": {"edge": "sub>exp", "label": "Caca (id 3)"}, "text": "Untuk Caca (id 3), `3 NOT IN (...)` sama artinya dengan `3 <> 1 AND 3 <> 2 AND ... AND 3 <> NULL`."},
    {"nodes": ["cmp"], "edges": ["exp>cmp"], "token": {"edge": "exp>cmp", "label": "Caca (id 3)"}, "text": "Semua perbandingan true, kecuali `3 <> NULL`: hasilnya `NULL`, karena `NULL` artinya \"tidak diketahui\"."},
    {"nodes": ["and"], "edges": ["cmp>and"], "token": {"edge": "cmp>and", "label": "NULL"}, "text": "`true AND NULL` hasilnya `NULL`."},
    {"nodes": ["where"], "edges": ["and>where"], "token": {"edge": "and>where", "label": "NULL"}, "text": "`WHERE` hanya meloloskan baris yang hasilnya true, jadi Caca dibuang."},
    {"nodes": ["where"], "text": "Ani, Beni, dan Dodi dibuang karena id mereka ada di daftar, jadi hasil `NOT IN` kosong."}
  ]
}
```

Ani, Beni, dan Dodi dibuang karena id mereka memang ada di daftar. Hasil akhirnya kosong. Cukup **satu** `NULL` di hasil subquery untuk membuat seluruh `NOT IN` kosong. Penjelasan lengkap tentang `NULL` di subquery ada di [bab Subquery, Union & CTE MySQL](#mysql--subquery-union-cte).

`NOT EXISTS` tidak kena masalah ini. Untuk setiap customer, ia hanya bertanya "adakah payment dengan `customer_id` sama dengan id ini?". Untuk payment id 8, `NULL = 3` tidak bernilai true, jadi payment itu tidak dianggap cocok dengan siapa pun. Caca tidak punya payment yang cocok, jadi ia lolos. `LEFT JOIN payments p ON p.customer_id = c.id WHERE p.id IS NULL` juga aman. Jadi, untuk "yang tidak punya pasangan", selalu pilih `NOT EXISTS`, jangan `NOT IN (SELECT ...)`.

Untuk "minimal satu", `EXISTS` lebih tepat daripada join + `GROUP BY` + `HAVING COUNT(...) >= 1`. `EXISTS` berhenti mencari begitu menemukan satu baris yang cocok, dan tidak membuat baris customer menjadi dobel seperti join. Ani punya tiga payment sukses, tapi tetap muncul satu kali.

## 14. `LIKE` dan `NOT LIKE`

**Masalahnya:** ada tiga pencarian teks. Cari menu yang namanya mengandung kata "ayam". Cari produk yang namanya mengandung salah satu dari beberapa kata ("Wireless" atau "Mechanical"). Cari menu yang namanya **tidak** mengandung kata "ayam".

Ingat dulu: di `LIKE`, `%` artinya "teks apa saja, boleh kosong". Jadi `'%ayam%'` artinya "mengandung ayam di mana saja", `'ayam%'` artinya "diawali ayam", dan `'%ayam'` artinya "diakhiri ayam".

**Data:**

`menus`

| id | name |
| --- | --- |
| 1 | ayam goreng |
| 2 | nasi ayam |
| 3 | soto ayam kampung |
| 4 | es teh manis |

`products` (kolom lain tidak ditampilkan)

| id | name |
| --- | --- |
| 1 | Wireless Mouse |
| 2 | Mechanical Keyboard |
| 3 | Mouse Pad |

**MySQL:**

```sql
-- 1. menu yang mengandung kata ayam
--    '%ayam%' sudah mencakup 'ayam%' dan '%ayam'
SELECT * FROM menus WHERE name LIKE '%ayam%';

-- 2. produk yang mengandung salah satu kata: cukup satu pola per kata
SELECT * FROM products WHERE name LIKE '%Wireless%' OR name LIKE '%Mechanical%';

-- 3. JEBAKAN: NOT LIKE dengan OR hampir selalu true
SELECT * FROM menus WHERE name NOT LIKE 'ayam%' OR name NOT LIKE '%ayam';
--    yang dimaksud "tidak mengandung ayam":
SELECT * FROM menus WHERE name NOT LIKE '%ayam%';
```

**PostgreSQL:**

Sama dengan MySQL.

**GORM (PostgreSQL):**

```go
// input: keyword (misalnya "ayam"), words = daftar kata, minimal satu (misalnya "Wireless", "Mechanical")

// 1. nama menu yang mengandung keyword
var menus []Menu
// tanda % ditaruh di nilai argumen, bukan di string query
err := db.Where("name LIKE ?", "%"+keyword+"%").Find(&menus).Error

// 2. nama produk yang mengandung salah satu kata
cond := db.Where("name LIKE ?", "%"+words[0]+"%")
for _, w := range words[1:] {
	cond = cond.Or("name LIKE ?", "%"+w+"%") // satu pola per kata
}
var products []Product
err = db.Where(cond).Find(&products).Error

// 3. nama menu yang tidak mengandung keyword
var menusWithout []Menu
err = db.Where("name NOT LIKE ?", "%"+keyword+"%").Find(&menusWithout).Error
```

Query 2 di GORM membuat satu `LIKE` untuk setiap kata di `words` dan menyambungnya dengan `OR`. Kalau `cond` adalah satu-satunya syarat, GORM menulisnya apa adanya, sama dengan query 2 di SQL. Kalau ada syarat lain, misalnya `db.Where("stock > ?", 0).Where(cond)`, GORM membungkus `cond` dalam tanda kurung: `WHERE stock > 0 AND (name LIKE '%Wireless%' OR name LIKE '%Mechanical%')`. Jadi `OR` tidak mengacaukan syarat lainnya. Jangan menyambung input user langsung ke string query (`"name LIKE '%" + keyword + "%'"`). Pakai `?` supaya aman dari SQL injection.

**Hasil:** (query 1)

| id | name |
| --- | --- |
| 1 | ayam goreng |
| 2 | nasi ayam |
| 3 | soto ayam kampung |

Query 2 mengembalikan Wireless Mouse dan Mechanical Keyboard. Query 3 versi jebakan meloloskan **keempat** menu, termasuk tiga menu yang jelas mengandung "ayam". Query 3 versi benar hanya mengembalikan es teh manis.

Kenapa versi jebakan salah? Coba dengan nama "ayam goreng":

- `name NOT LIKE 'ayam%'` bernilai false, karena namanya memang diawali "ayam".
- `name NOT LIKE '%ayam'` bernilai true, karena namanya tidak diakhiri "ayam".
- Dengan `OR`, cukup satu yang true, jadi "ayam goreng" **lolos**, padahal mengandung "ayam".

Satu-satunya nama yang dibuang oleh versi jebakan adalah nama yang diawali **dan** diakhiri "ayam", misalnya "ayam". Hampir semua nama akan lolos.

Ini sesuai hukum De Morgan: kebalikan dari `A OR B` adalah `NOT A AND NOT B`. Mengganti `OR` dengan `AND` pun belum cukup. `name NOT LIKE 'ayam%' AND name NOT LIKE '%ayam'` artinya "tidak diawali dan tidak diakhiri ayam", jadi "soto ayam kampung" masih lolos. Untuk "tidak mengandung ayam", cukup satu pola: `NOT LIKE '%ayam%'`.

Bedanya MySQL dan PostgreSQL:

- Di MySQL (collation default), `LIKE` tidak membedakan huruf besar-kecil, jadi `'%wireless%'` tetap menemukan "Wireless Mouse". Di PostgreSQL, `LIKE` membedakannya, jadi `'%wireless%'` tidak menemukan apa-apa. Contoh di atas memakai huruf yang sama persis dengan datanya, jadi hasilnya sama di kedua database. Lihat trik 15 untuk pencarian yang tidak peka huruf besar-kecil.

## 15. Pencarian tidak peka huruf besar-kecil

**Masalahnya:** user mengetik "mouse" di kotak pencarian dan berharap menemukan "Mouse" dan "Mouse Pad". User yang mendaftar dengan email `Jason@Mail.com` login dengan mengetik `jason@mail.com`, dan login harus berhasil. Huruf besar-kecil harus diabaikan.

**Data:**

`products` (kolom lain tidak ditampilkan)

| id | name |
| --- | --- |
| 1 | Mouse |
| 2 | Mouse Pad |
| 3 | Keyboard |

`users` (kolom lain tidak ditampilkan)

| id | email |
| --- | --- |
| 1 | Jason@Mail.com |

**MySQL:**

```sql
-- collation default MySQL 8 (utf8mb4_0900_ai_ci) tidak membedakan huruf besar-kecil,
-- jadi LIKE dan = biasa sudah cukup
SELECT * FROM products WHERE name LIKE '%mouse%';
SELECT * FROM users WHERE email = 'jason@mail.com';
```

**PostgreSQL:**

```sql
-- ILIKE = LIKE yang tidak membedakan huruf besar-kecil
SELECT * FROM products WHERE name ILIKE '%mouse%';

-- ubah kedua sisi ke huruf kecil sebelum dibandingkan
SELECT * FROM users WHERE lower(email) = lower('jason@mail.com');

-- expression index supaya lower(email) tetap cepat
CREATE INDEX idx_users_lower_email ON users (lower(email));

-- SALAH di PostgreSQL: keduanya membedakan huruf besar-kecil, hasilnya 0 baris
SELECT * FROM products WHERE name LIKE '%mouse%';
SELECT * FROM users WHERE email = 'jason@mail.com';
```

**GORM (PostgreSQL):**

```go
// input: keyword (misalnya "mouse"), email (misalnya "jason@mail.com")

// produk yang namanya mengandung keyword, huruf besar-kecil diabaikan
var products []Product
err := db.Where("name ILIKE ?", "%"+keyword+"%").Find(&products).Error

// cari user saat login, huruf besar-kecil email diabaikan
var user User
err = db.Where("lower(email) = lower(?)", email).Take(&user).Error
```

`Take` menambah `LIMIT 1` karena kita hanya butuh satu user. Kalau tidak ada yang cocok, `err` berisi `gorm.ErrRecordNotFound`.

**Hasil:** (pencarian produk)

| id | name |
| --- | --- |
| 1 | Mouse |
| 2 | Mouse Pad |

Pencarian email menemukan user 1 (`Jason@Mail.com`). Hasilnya sama untuk query MySQL dan query PostgreSQL di atas. Query yang ditandai "SALAH" di PostgreSQL mengembalikan 0 baris.

Kenapa MySQL tidak membedakan huruf besar-kecil? Karena **collation**, yaitu aturan untuk membandingkan dan mengurutkan teks. Collation default MySQL 8 adalah `utf8mb4_0900_ai_ci`. Akhiran `ci` artinya *case-insensitive* (huruf besar-kecil dianggap sama), dan `ai` artinya *accent-insensitive* (huruf beraksen dianggap sama, misalnya `'cafe' = 'café'`). Jadi `=` dan `LIKE` di MySQL sudah mengabaikan huruf besar-kecil tanpa usaha apa pun.

Di PostgreSQL, perbandingan teks biasa membedakan huruf besar-kecil. Ada dua cara mengatasinya:

- `ILIKE` adalah `LIKE` yang tidak membedakan huruf besar-kecil. Cocok untuk kotak pencarian.
- `lower(email) = lower(...)` mengubah kedua sisi menjadi huruf kecil sebelum dibandingkan. Cocok untuk mencocokkan nilai persis, seperti email saat login.

Index biasa pada `email` tidak terpakai untuk `lower(email)`, karena yang dicari adalah hasil fungsi, bukan isi kolomnya. Karena itu dibuat **expression index**, yaitu index yang menyimpan hasil `lower(email)`. Query harus menulis `lower(email)` persis sama supaya index ini terpakai.

**Bug yang sering terjadi setelah pindah dari MySQL ke PostgreSQL:** user mendaftar dengan `Jason@Mail.com`, lalu login dengan `jason@mail.com`. Di MySQL login berhasil. Setelah aplikasi pindah ke PostgreSQL, query `WHERE email = ?` yang sama tidak menemukan user, dan login gagal. Masalah kedua: `UNIQUE` pada email di MySQL menolak `jason@mail.com` kalau `Jason@Mail.com` sudah ada, sedangkan di PostgreSQL keduanya bisa tersimpan sebagai dua akun berbeda. Solusinya: selalu simpan email dalam huruf kecil (misalnya `strings.ToLower` di Go sebelum disimpan), atau pakai unique index pada `lower(email)`: `CREATE UNIQUE INDEX ... ON users (lower(email))`.

Bedanya MySQL dan PostgreSQL:

- MySQL: dengan collation default, `=` dan `LIKE` tidak membedakan huruf besar-kecil (dan aksen). Kalau ingin membedakannya, tambahkan collation lain, misalnya `WHERE name = 'mouse' COLLATE utf8mb4_0900_as_cs`.
- PostgreSQL: `=` dan `LIKE` membedakan huruf besar-kecil. Pakai `ILIKE` atau `lower(...)` untuk mengabaikannya.
- MySQL tidak punya `ILIKE`. Sebaliknya, `lower(kolom) = lower(?)` jalan di kedua database.

## 16. Tanda kutip ganda bukan string

**Masalahnya:** tampilkan order yang statusnya `PAID`. Query lama dari proyek MySQL menulis `status = "PAID"` dengan tanda kutip ganda. Setelah dipindah ke PostgreSQL, query itu error.

**Data:**

`orders` (kolom lain tidak ditampilkan)

| id | user_id | status | total_amount |
| --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 |
| 2 | 2 | PENDING | 80000 |
| 3 | 1 | PAID | 45000 |
| 4 | 3 | CANCELLED | 60000 |

**MySQL:**

```sql
-- benar, dan jalan di kedua database
SELECT * FROM orders WHERE status = 'PAID';

-- di MySQL ini juga jalan: "PAID" dibaca sebagai teks (dengan sql_mode default)
SELECT * FROM orders WHERE status = "PAID";

-- nama tabel dan kolom dikutip dengan backtick
SELECT `id`, `status` FROM `orders` WHERE `status` = 'PAID';
```

**PostgreSQL:**

```sql
-- benar
SELECT * FROM orders WHERE status = 'PAID';

-- SALAH: "PAID" dibaca sebagai nama kolom
SELECT * FROM orders WHERE status = "PAID";
-- ERROR:  column "PAID" does not exist

-- nama tabel dan kolom dikutip dengan tanda kutip ganda
SELECT "id", "status" FROM "orders" WHERE "status" = 'PAID';
```

**GORM (PostgreSQL):**

```go
// input: status (misalnya OrderPaid = "PAID")

// order dengan status tertentu
var orders []Order
// nilai lewat ?, jadi tidak perlu memikirkan tanda kutip
err := db.Where("status = ?", status).Find(&orders).Error
```

Kirim nilai lewat `?`, jangan ditulis langsung di string. GORM mengirimnya sebagai nilai, terpisah dari query, jadi masalah tanda kutip ini tidak terjadi. Menulis `db.Where("status = \"PAID\"")` tetap error `column "PAID" does not exist`. Perhatikan juga bahwa GORM sendiri menulis nama tabel sesuai dialek: `FROM "orders"` untuk PostgreSQL, dan `` FROM `orders` `` untuk MySQL.

**Hasil:** (kolom lain tidak ditampilkan)

| id | user_id | status | total_amount |
| --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 |
| 3 | 1 | PAID | 45000 |

Di PostgreSQL, query dengan `"PAID"` gagal dengan error di atas. Query dengan `'PAID'` mengembalikan dua baris ini di kedua database.

Di SQL ada dua jenis tanda kutip dengan arti berbeda. **String** (teks) ditulis dengan tanda kutip tunggal: `'PAID'`. **Identifier** (nama tabel atau kolom) boleh dikutip, misalnya kalau namanya sama dengan kata kunci SQL. PostgreSQL memakai tanda kutip ganda untuk identifier, mengikuti standar SQL. Jadi `"PAID"` dibaca sebagai "kolom bernama PAID", lalu PostgreSQL bingung karena kolom itu tidak ada. MySQL memakai backtick untuk identifier, dan secara default menganggap tanda kutip ganda sebagai string. Aturan paling aman: teks **selalu** pakai tanda kutip tunggal, karena itu jalan di kedua database.

Jebakan terkait di PostgreSQL: jangan membuat tabel dengan nama berhuruf besar di dalam tanda kutip, misalnya `CREATE TABLE "Categories"`. PostgreSQL mengubah nama tanpa tanda kutip menjadi huruf kecil. Jadi setelah itu `SELECT * FROM Categories` dibaca sebagai `categories` dan tidak ketemu. Setiap query wajib menulis `"Categories"` persis, lengkap dengan tanda kutip. Pakai nama huruf kecil saja, seperti `categories`.

Bedanya MySQL dan PostgreSQL:

- MySQL: `"..."` adalah string, kecuali `sql_mode` berisi `ANSI_QUOTES`. Identifier dikutip dengan backtick: `` `orders` ``.
- PostgreSQL: `"..."` adalah identifier. Backtick tidak dikenal dan membuat syntax error.
- Keduanya: `'...'` adalah string.

## 17. Posisi NULL saat mengurutkan

**Masalahnya:** tampilkan produk dari yang termahal. Produk yang harganya belum diisi (`NULL`) harus selalu di paling bawah, baik saat diurutkan dari termahal maupun dari termurah.

**Data:**

`products` (kolom lain tidak ditampilkan)

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 15000.00 |
| 2 | Mouse | 120000.00 |
| 3 | Teh Botol | NULL |
| 4 | Roti | 8000.00 |

**MySQL:**

```sql
-- termahal dulu, harga NULL paling bawah
SELECT * FROM products ORDER BY price IS NULL, price DESC;

-- termurah dulu, harga NULL tetap paling bawah
SELECT * FROM products ORDER BY price IS NULL, price ASC;
```

**PostgreSQL:**

```sql
-- termahal dulu, harga NULL paling bawah
SELECT * FROM products ORDER BY price DESC NULLS LAST;

-- termurah dulu, harga NULL tetap paling bawah
SELECT * FROM products ORDER BY price ASC NULLS LAST;
```

**GORM (PostgreSQL):**

```go
// termahal dulu, harga NULL paling bawah
var products []Product
err := db.Order("price DESC NULLS LAST").Find(&products).Error

// termurah dulu, harga NULL tetap paling bawah
err = db.Order("price ASC NULLS LAST").Find(&products).Error
```

**Hasil:** (termahal dulu)

| name | price |
| --- | --- |
| Mouse | 120000.00 |
| Keripik | 15000.00 |
| Roti | 8000.00 |
| Teh Botol | NULL |

Urutan termurah dulu adalah Roti, Keripik, Mouse, lalu Teh Botol di paling bawah.

Tanpa `NULLS LAST`, PostgreSQL menaruh Teh Botol di baris **paling atas**, dan produk tanpa harga tiba-tiba terlihat sebagai "termahal". Penyebabnya, PostgreSQL menganggap `NULL` **lebih besar** dari semua nilai. `NULLS LAST` memaksa `NULL` ditaruh di bawah, dan `NULLS FIRST` kebalikannya. MySQL justru menganggap `NULL` **paling kecil**. Jadi `ORDER BY price DESC` di MySQL sudah menaruh Teh Botol di bawah, tapi `ORDER BY price ASC` menaruhnya di paling atas.

MySQL tidak punya `NULLS LAST`. Penggantinya adalah `ORDER BY price IS NULL, ...`. Ekspresi `price IS NULL` bernilai 0 (false) untuk produk yang punya harga dan 1 (true) untuk Teh Botol. Database mengurutkan berdasarkan nilai ini dulu, jadi semua produk yang punya harga ada di atas dan Teh Botol di bawah. Setelah itu, produk yang punya harga diurutkan dengan `price DESC` atau `price ASC`. Untuk urutan termahal di MySQL, `price IS NULL` sebenarnya tidak wajib, tapi menulisnya membuat maksud query jelas dan tetap benar kalau urutannya nanti diganti menjadi `ASC`.

Bedanya MySQL dan PostgreSQL:

- PostgreSQL: `NULL` paling besar. `ASC` menaruh `NULL` di bawah, `DESC` menaruhnya di atas.
- MySQL: `NULL` paling kecil. `ASC` menaruh `NULL` di atas, `DESC` menaruhnya di bawah.
- `NULLS FIRST` dan `NULLS LAST` hanya ada di PostgreSQL. Cara `ORDER BY price IS NULL, price DESC` jalan di kedua database, karena PostgreSQL juga mengurutkan false sebelum true.
