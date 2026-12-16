`clause` adalah package `gorm.io/gorm/clause`. Isinya potongan SQL siap pakai, seperti `ON CONFLICT`, `RETURNING`, dan `FOR UPDATE`. Potongan itu bisa ditempel ke query GORM.

Method biasa (`Where`, `Order`, `Create`, ...) sudah cukup untuk hampir semua query. `clause` baru dibutuhkan untuk hal-hal yang tidak punya method sendiri:

- **Upsert:** insert, atau update kalau datanya sudah ada.
- **Mengambil hasil langsung** setelah `UPDATE` atau `DELETE` (`RETURNING`).
- **Mengunci baris** di dalam transaksi (`FOR UPDATE`).
- **Nama kolom yang harus dikutip**, misalnya kolom bernama `order`.

```go
import "gorm.io/gorm/clause"
```

Semua SQL di bab ini adalah hasil asli GORM v1.31.2 dengan driver `gorm.io/driver/mysql` v1.6.0 dan `gorm.io/driver/postgres` v1.6.3. SQL dibuat dengan mode **DryRun** (GORM hanya membuat SQL, tidak menjalankannya). Kalau MySQL dan PostgreSQL berbeda, keduanya ditampilkan.

## Daftar keyword

Keyword yang ditandai ★ dipakai di [Tips & Trik SQL](#tips-sql--pengantar).

| Keyword | Untuk apa |
| --- | --- |
| `db.Clauses(...)` ★ | Menempelkan clause ke query |
| `clause.Column` ★ | Nama kolom yang dikutip GORM |
| `clause.PrimaryKey`, `clause.CurrentTable` | Primary key dan tabel milik model, tanpa ditulis manual |
| `clause.OrderByColumn` | `ORDER BY` dengan nama kolom yang aman |
| `clause.OrderBy` | `ORDER BY` beberapa kolom atau dengan ekspresi |
| `clause.OnConflict` ★ | Upsert: `ON CONFLICT` / `ON DUPLICATE KEY UPDATE` |
| `clause.AssignmentColumns` | Isi `DoUpdates`: pakai nilai dari data baru |
| `clause.Assignments` ★ | Isi `DoUpdates`: nilai atau rumus sendiri |
| `clause.Returning` ★ | `RETURNING`: ambil baris yang diubah |
| `clause.Locking` ★ | `FOR UPDATE`, `FOR SHARE`, `NOWAIT`, `SKIP LOCKED` |
| `clause.Associations` | "Semua relasi" untuk `Preload`, `Omit`, `Select` |
| `gorm.Expr`, `clause.Expr` ★ | Potongan SQL mentah dengan `?` |
| `clause.Eq`, `Neq`, `Gt`, `Gte`, `Lt`, `Lte`, `IN`, `Like` | Kondisi `WHERE` dengan nama kolom yang dikutip |
| `clause.And`, `clause.Or`, `clause.Not` | Menggabungkan kondisi |
| `clause.Insert{Modifier: "IGNORE"}` | `INSERT IGNORE` (khusus MySQL) |

## Model yang dipakai

Contoh di bab ini memakai struct berikut. `Name` di `Product` dan `Category` punya unique index, karena upsert butuh kolom unik. Satu kategori punya banyak produk (has many), dan setiap produk punya satu kategori (belongs to).

```go
type Category struct {
	ID       uint
	Name     string `gorm:"size:100;uniqueIndex"`
	Products []Product
}

type Product struct {
	ID         uint
	Name       string `gorm:"size:100;uniqueIndex"`
	Stock      int
	Price      int64
	CategoryID uint
	Category   Category
}

type Job struct {
	ID     uint
	Status string
}
```

## `db.Clauses`

**Kegunaan:** pintu masuk untuk clause yang tidak punya method sendiri. Dipakai setiap kali butuh:

- **Upsert** (`OnConflict`), saat menyimpan data yang mungkin sudah ada.
- **Hasil langsung setelah `UPDATE` atau `DELETE`** (`Returning`), misalnya sisa saldo.
- **Mengunci baris** di dalam transaksi (`Locking`), misalnya saat memotong stok.

`db.Clauses(...)` menempelkan satu atau beberapa clause ke query. Clauses termasuk **syarat** (lihat [Urutan Method](#gorm--urutan-method)), jadi boleh ditaruh di mana saja sebelum aksi (`Find`, `Create`, `Update`, ...).

```go
// input: id = id produk (1)
var p Product
err := db.Clauses(clause.Locking{Strength: "UPDATE"}).First(&p, id).Error
```

```text
MySQL:      SELECT * FROM `products` WHERE `products`.`id` = ? ORDER BY `products`.`id` LIMIT ? FOR UPDATE
PostgreSQL: SELECT * FROM "products" WHERE "products"."id" = $1 ORDER BY "products"."id" LIMIT $2 FOR UPDATE
```

Beberapa clause bisa dikirim sekaligus: `db.Clauses(a, b)`. Hasilnya sama dengan `db.Clauses(a).Clauses(b)`.

Tidak semua clause masuk lewat `Clauses`. `clause.OrderByColumn` dikirim ke `Order`, kondisi seperti `clause.Eq` dikirim ke `Where`, dan `clause.Associations` dikirim ke `Preload`, `Omit`, atau `Select`. Aturannya ada di bagian masing-masing.

## `clause.Column`

**Kegunaan:**

- Menulis nama kolom yang juga **kata kunci SQL** (`order`, `group`, `user`) supaya benar di MySQL dan PostgreSQL.
- Memakai **nama kolom dari variabel** (misalnya kolom sort dari query string) dengan aman, karena GORM mengutipnya.
- Menunjuk kolom milik **tabel tertentu** saat ada alias atau JOIN (`p.name`).
- Lewat `clause.PrimaryKey` dan `clause.CurrentTable`: menulis **kode yang dipakai banyak model**, tanpa perlu tahu nama tabel dan primary key masing-masing.

`clause.Column` adalah nama kolom yang **dikutip oleh GORM**: pakai backtick di MySQL dan tanda kutip ganda di PostgreSQL. Isinya:

- `Name`: nama kolom.
- `Table`: nama tabel atau alias di depan kolom (opsional).
- `Raw: true`: tulis `Name` apa adanya, tanpa kutip.

```go
var products []Product

// kolom yang namanya kata kunci SQL
err := db.Order(clause.OrderByColumn{Column: clause.Column{Name: "order"}, Desc: true}).Find(&products).Error

// kolom dari tabel beralias
err = db.Table("products AS p").
	Order(clause.OrderByColumn{Column: clause.Column{Table: "p", Name: "name"}}).
	Find(&products).Error

// primary key milik tabel model, tanpa menulis "products" dan "id"
err = db.Order(clause.OrderByColumn{
	Column: clause.Column{Table: clause.CurrentTable, Name: clause.PrimaryKey},
	Desc:   true,
}).Find(&products).Error

// ekspresi, tidak dikutip
err = db.Order(clause.OrderByColumn{Column: clause.Column{Name: "LENGTH(name)", Raw: true}}).Find(&products).Error
```

```text
MySQL:
SELECT * FROM `products` ORDER BY `order` DESC
SELECT * FROM products AS p ORDER BY `p`.`name`
SELECT * FROM `products` ORDER BY `products`.`id` DESC
SELECT * FROM `products` ORDER BY LENGTH(name)

PostgreSQL:
SELECT * FROM "products" ORDER BY "order" DESC
SELECT * FROM products AS p ORDER BY "p"."name"
SELECT * FROM "products" ORDER BY "products"."id" DESC
SELECT * FROM "products" ORDER BY LENGTH(name)
```

`clause.CurrentTable` diganti dengan nama tabel model, dan `clause.PrimaryKey` diganti dengan nama kolom primary key-nya. Keduanya berguna di kode yang dipakai untuk banyak model, misalnya scope pagination.

### Dari mana GORM tahu primary key-nya?

Ada dua hal yang sering membingungkan di contoh `clause.PrimaryKey` di atas.

**`Name:` di sini bukan field `Name` milik `Product`.** `Name` adalah field milik `clause.Column`, artinya "nama kolom". Jadi `clause.Column{Name: clause.PrimaryKey}` berarti "kolom yang namanya adalah primary key". Isinya tidak ada hubungannya dengan `Product.Name`.

**`clause.PrimaryKey` hanya penanda.** Nilainya string `"~~~py~~~"`, sama seperti `clause.CurrentTable` yang bernilai `"~~~ct~~~"`. Saat menyusun SQL, GORM melihat struct model, mencari primary key-nya, lalu mengganti penanda itu dengan nama kolomnya.

`Product` tidak punya tag `primaryKey`, tapi tetap punya primary key. **Field bernama `ID` otomatis dianggap primary key oleh GORM**, walaupun tidak diberi tag. Tag `primaryKey` baru perlu kalau primary key-nya bukan field `ID`.

```go
type Product struct { // tanpa tag: field ID otomatis jadi primary key
	ID    uint
	Name  string
	Stock int
}

type Voucher struct { // primary key bukan ID: wajib pakai tag
	Code string `gorm:"primaryKey"`
	Name string
}

type OrderItem struct { // primary key dua kolom
	OrderID   uint `gorm:"primaryKey"`
	ProductID uint `gorm:"primaryKey"`
	Qty       int
}

type Note struct { // tidak ada ID dan tidak ada tag primaryKey
	Name  string
	Stock int
}
```

Query yang sama, `Order(clause.OrderByColumn{Column: clause.Column{Table: clause.CurrentTable, Name: clause.PrimaryKey}, Desc: true})`, menghasilkan SQL berikut untuk setiap struct:

```text
Product:            SELECT * FROM `products` ORDER BY `products`.`id` DESC
Voucher:            SELECT * FROM `vouchers` ORDER BY `vouchers`.`code` DESC
OrderItem:          SELECT * FROM `order_items` ORDER BY `order_items`.`order_id` DESC
Note:               SELECT * FROM `notes` ORDER BY `notes`.`name` DESC
Table("products"):  error "model value required"
```

- **`Voucher`** memakai kolom yang diberi tag `primaryKey`.
- **`OrderItem`** punya dua primary key, tapi yang dipakai hanya yang pertama (`order_id`).
- **`Note`** tidak punya primary key sama sekali. GORM diam-diam memakai **kolom pertama** (`name`), tanpa error. Urutannya tidak sesuai harapan, jadi pastikan setiap model punya `ID` atau tag `primaryKey`.
- **`Table("products")`** hanya memberi nama tabel, bukan struct, jadi GORM tidak bisa mencari primary key-nya dan query gagal. `clause.PrimaryKey` dan `clause.CurrentTable` butuh `Model(...)` atau variabel struct di aksi seperti `Find(&products)` (lihat [`Model` vs `Table`](#gorm--model-tag)).

Kapan cukup menulis string biasa dan kapan perlu `clause.Column` dijelaskan di bagian berikutnya, dengan `Order` sebagai contoh.

`clause.Column` juga dipakai di dalam clause lain: `Columns` di `OnConflict` dan `Returning`, serta `Column` di `OrderByColumn` dan kondisi.

## `clause.OrderBy` dan `clause.OrderByColumn`

**Kegunaan:**

- **Fitur sort di API** (`?sort=price&desc=true`), di mana kolom dan arah urutannya dipilih user.
- Mengurutkan berdasarkan kolom yang namanya **kata kunci SQL**.
- Menampilkan hasil **sesuai urutan id tertentu**, misalnya urutan rekomendasi dari service lain (`FIELD` di MySQL).
- **Mengganti urutan default** yang sudah dipasang lebih dulu di query yang sama (`Reorder`).

`clause.OrderByColumn` adalah satu kolom untuk `ORDER BY`. Isinya:

- `Column`: sebuah `clause.Column` (nama kolom).
- `Desc: true`: urutan menurun.
- `Reorder: true`: buang `Order` yang dipasang sebelumnya di query yang sama.

`clause.OrderBy` berisi beberapa kolom (`Columns`) atau satu potongan SQL bebas (`Expression`).

**Tidak wajib.** Untuk kebanyakan query, tulis langsung `Order("stock DESC, id")`. String itu sebenarnya sudah diubah GORM menjadi `clause.OrderByColumn`, hanya dengan `Raw: true` (ditempel apa adanya, tanpa kutip):

```text
Order("stock DESC, id")
sama dengan
Order(clause.OrderByColumn{Column: clause.Column{Name: "stock DESC, id", Raw: true}})
```

Jadi saat menulis string, kamu sudah memakai `OrderByColumn` lewat jalan pintas. Menulis `clause` sendiri baru perlu untuk empat hal yang **tidak bisa** dilakukan string. Contoh masing-masing ada di bawah.

1. **Nama kolom yang juga kata kunci SQL**, misalnya `order`.
2. **Nama kolom dari input user**, misalnya `?sort=price`.
3. **Urutan yang memakai nilai dari variabel**, misalnya mengikuti daftar id.
4. **Mengganti urutan yang sudah dipasang sebelumnya** (`Reorder`).

### 1. Nama kolom yang juga kata kunci SQL

Kata seperti `order`, `group`, `user`, dan `key` adalah kata kunci SQL. Kalau dipakai sebagai nama kolom, namanya harus diberi tanda kutip, dan tanda kutipnya berbeda di setiap database.

Misalnya tabel menu website punya kolom `order` untuk posisi tampil:

```go
type Menu struct {
	ID    uint
	Name  string
	Order int // posisi menu: 1 tampil paling atas
}
```

**Data:**

`menus`

| id | name | order |
| --- | --- | --- |
| 1 | Produk | 2 |
| 2 | Beranda | 1 |
| 3 | Kontak | 3 |

```go
var menus []Menu

// string: ditempel apa adanya, jadi error
err := db.Order("order").Find(&menus).Error

// clause: GORM memberi tanda kutip yang sesuai database
err = db.Order(clause.OrderByColumn{Column: clause.Column{Name: "order"}}).Find(&menus).Error
```

```text
String:
SELECT * FROM `menus` ORDER BY order      -- error: order dibaca sebagai kata kunci, bukan nama kolom

Clause:
MySQL:       SELECT * FROM `menus` ORDER BY `order`
PostgreSQL:  SELECT * FROM "menus" ORDER BY "order"
```

**Hasil** (query clause):

| id | name | order |
| --- | --- | --- |
| 2 | Beranda | 1 |
| 1 | Produk | 2 |
| 3 | Kontak | 3 |

Kutipnya juga bisa ditulis sendiri di string, tapi hanya benar untuk satu database. `` Order("`order`") `` jalan di MySQL dan error di PostgreSQL. `` Order(`"order"`) `` jalan di PostgreSQL, sedangkan MySQL membacanya sebagai teks biasa, sehingga hasilnya tidak terurut tanpa ada error. Dengan `clause.Column`, kodenya benar di kedua database (lihat [MySQL vs PostgreSQL](#gorm--mysql-vs-postgresql)).

### 2. Nama kolom dari input user

Misalnya API punya `GET /products?sort=price`. Kalau isi `sort` langsung dimasukkan ke `Order`, user bisa menyisipkan SQL apa saja:

```text
sort = "id; DROP TABLE products; --"

Order(sort)
→  ORDER BY id; DROP TABLE products; --

Order(clause.OrderByColumn{Column: clause.Column{Name: sort}})
MySQL:       ORDER BY `id; DROP TABLE products; --`
PostgreSQL:  ORDER BY "id; DROP TABLE products; --"
```

`clause.Column` mengutip seluruh input menjadi **satu nama kolom**. Kalau di dalam input ada tanda kutip, GORM menggandakannya supaya kutipnya tidak bisa "ditutup" dari dalam. Hasil terburuknya hanya error "kolom tidak ditemukan", bukan SQL yang ikut dijalankan.

Walaupun begitu, tetap cocokkan input dengan daftar kolom yang boleh dipakai. Tanpa daftar itu, user bisa mengurutkan berdasarkan kolom yang seharusnya tidak terlihat (misalnya `password`), atau memicu error yang membocorkan struktur tabel.

```go
// input: sortBy, desc = kolom dan arah urutan dari query string ("price", true)
//        allowed = kolom yang boleh dipakai untuk urut (map[string]bool{"name": true, "price": true, "stock": true})
if !allowed[sortBy] {
	sortBy = "id" // input tidak dikenal: pakai urutan default
}
var products []Product
err := db.Order(clause.OrderByColumn{Column: clause.Column{Name: sortBy}, Desc: desc}).Find(&products).Error
```

```text
MySQL:       SELECT * FROM `products` ORDER BY `price` DESC
PostgreSQL:  SELECT * FROM "products" ORDER BY "price" DESC
```

### 3. Urutan mengikuti daftar id: `FIELD` dan `clause.Expr`

**Kasusnya:** service rekomendasi (atau mesin pencari) mengembalikan id produk yang sudah diurutkan dari yang paling cocok, misalnya `ids = [3, 1, 2]`. Kita ambil data produknya dari database, dan hasilnya harus tetap urut 3, 1, 2. `WHERE id IN (3, 1, 2)` saja tidak cukup, karena database bebas mengembalikan baris dalam urutan apa pun, misalnya 1, 2, 3.

**`FIELD(id, 3, 1, 2)`** adalah fungsi MySQL yang mengembalikan **posisi** `id` di dalam daftar: id 3 di posisi 1, id 1 di posisi 2, id 2 di posisi 3. `ORDER BY FIELD(...)` mengurutkan berdasarkan angka posisi itu, jadi hasilnya mengikuti urutan daftar.

**Data:**

`products`

| id | name |
| --- | --- |
| 1 | Kopi |
| 2 | Susu |
| 3 | Teh |

```go
// input: ids = id produk dari service rekomendasi, sudah urut ([]uint{3, 1, 2})
var products []Product
err := db.Where("id IN ?", ids).
	Clauses(clause.OrderBy{Expression: clause.Expr{SQL: "FIELD(id,?)", Vars: []any{ids}, WithoutParentheses: true}}).
	Find(&products).Error
```

```text
MySQL:  SELECT * FROM `products` WHERE id IN (?,?,?) ORDER BY FIELD(id,?,?,?)
        nilai: 3, 1, 2, 3, 1, 2
```

**Hasil:**

| id | name |
| --- | --- |
| 3 | Teh |
| 1 | Kopi |
| 2 | Susu |

**Kenapa tidak bisa lewat string?** Isi `ids` berbeda di setiap request, jadi angkanya tidak bisa ditulis langsung di string. Untuk memasukkan nilai variabel ke SQL dengan aman, GORM butuh dua bagian terpisah: potongan SQL dengan tanda `?`, dan nilai untuk `?` itu. Contohnya `Where("id IN ?", ids)`. `Order` hanya punya satu parameter, yaitu string, jadi tidak ada tempat untuk nilainya. Menyusun string sendiri, misalnya dengan `fmt.Sprintf`, bisa disisipi SQL kalau `ids` berasal dari input.

**`clause.Expr` adalah pasangan dua bagian itu:**

- `SQL`: potongan SQL dengan tanda `?`, di sini `"FIELD(id,?)"`.
- `Vars`: nilai untuk setiap `?`, di sini `ids`.
- `WithoutParentheses: true`: slice ditulis `?,?,?`. Tanpa ini, GORM menulis `FIELD(id,(?,?,?))`, dan itu salah karena `FIELD` butuh daftar biasa, bukan satu nilai dalam kurung.

`clause.OrderBy{Expression: ...}` artinya "pakai potongan SQL ini sebagai isi `ORDER BY`", dan dimasukkan lewat `Clauses`.

Bagaimana dengan `gorm.Expr("FIELD(id,?)", ids)`? Hasilnya juga `clause.Expr`, tapi `Order` hanya menerima string, `clause.OrderByColumn`, dan `clause.OrderBy`. `Order(gorm.Expr(...))` **dibuang tanpa error**, dan SQL-nya keluar tanpa `ORDER BY` sama sekali. Penjelasan lengkap `gorm.Expr` dan `clause.Expr` ada di bagian `gorm.Expr` dan `clause.Expr` di bawah.

Hal yang perlu diingat:
- `FIELD()` hanya ada di MySQL. GORM tetap membuat SQL yang sama untuk PostgreSQL, tapi PostgreSQL menolaknya karena fungsi itu tidak ada.
- Id yang tidak ada di daftar mendapat posisi 0, jadi muncul paling atas. Di contoh ini tidak terjadi, karena `WHERE id IN ?` sudah menyaring hanya id yang ada di daftar.

### 4. `Reorder`: mengganti urutan sebelumnya

**Kasusnya:** endpoint daftar produk punya urutan default berdasarkan nama. Kalau user memilih sort sendiri (`?sort=price&desc=true`), urutan itu harus **menggantikan** urutan default, bukan ditambahkan di belakangnya.

Memanggil `Order` dua kali selalu **menambah**. Kolom pertama yang paling menentukan, dan kolom kedua hanya dipakai kalau nilai kolom pertama sama.

**Data:**

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Kopi | 25000 |
| 2 | Susu | 18000 |
| 3 | Teh | 30000 |
| 4 | Air | 5000 |

```go
// input: sortBy, desc = kolom dan arah urutan pilihan user ("price", true), sudah dicek ke daftar kolom yang boleh
var products []Product
q := db.Model(&Product{}).Order("name") // urutan default
if sortBy != "" {
	q = q.Order(clause.OrderByColumn{Column: clause.Column{Name: sortBy}, Desc: desc, Reorder: true})
}
err := q.Find(&products).Error
```

```text
Tanpa Reorder:  SELECT * FROM `products` ORDER BY name,`price` DESC
Dengan Reorder: SELECT * FROM `products` ORDER BY `price` DESC
```

**Hasil** (dengan `Reorder`):

| id | name | price |
| --- | --- | --- |
| 3 | Teh | 30000 |
| 1 | Kopi | 25000 |
| 2 | Susu | 18000 |
| 4 | Air | 5000 |

Tanpa `Reorder`, hasilnya Air, Kopi, Susu, Teh: tetap urut nama. Karena semua nama berbeda, `price DESC` di posisi kedua tidak pernah dipakai, jadi pilihan sort user seolah-olah diabaikan, tanpa ada error.

**`Reorder` tidak menghapus `Order` dari `Scopes`.** Scope dijalankan paling akhir, saat query dieksekusi, jadi `Order` miliknya ditambahkan **setelah** `Reorder`. Kalau urutan default dipasang lewat scope `byName` yang berisi `Order("name")`, maka `db.Scopes(byName).Order(clause.OrderByColumn{..., Reorder: true})` menghasilkan `ORDER BY price DESC, name`. Untuk urutan default yang perlu bisa diganti, pasang `Order`-nya langsung di query seperti contoh di atas, bukan di scope (lihat [Scopes](#gorm--context-scopes-hooks)).

**Ringkasnya:** kalau nama kolomnya biasa dan ditulis sendiri di kode, pakai string. Pakai `clause` hanya untuk empat keadaan di atas. Aturan yang sama berlaku untuk `Where`: `Where("stock > ?", n)` untuk kolom yang ditulis sendiri, dan `clause.Gt{Column: col, ...}` kalau nama kolomnya ada di variabel (lihat bagian kondisi di bawah).

## `clause.OnConflict` (upsert)

**Kegunaan:** menyimpan data yang mungkin sudah ada, dalam **satu query** dan tanpa error duplicate. Contoh di project:

- **Sinkronisasi data** dari sistem lain (import produk, stok dari gudang): buat kalau belum ada, update kalau sudah ada.
- **Counter harian**, misalnya jumlah view produk per hari: baris baru di view pertama, tambah 1 di view berikutnya.
- **Data yang cukup disimpan sekali**, misalnya tag, kategori, atau token device: abaikan kalau sudah ada.

Tanpa upsert, kita harus `SELECT` dulu, lalu memilih `INSERT` atau `UPDATE`. Selain butuh dua query, cara itu bisa gagal kalau dua request datang bersamaan: keduanya melihat "belum ada", lalu sama-sama insert, dan salah satunya kena error duplicate.

`clause.OnConflict` membuat **upsert**: insert, tapi kalau baris dengan nilai unik yang sama sudah ada, lakukan hal lain. Pasangannya selalu `Create`. Isinya:

| Field | Artinya |
| --- | --- |
| `Columns` | Kolom unik yang dicek bentrok. Wajib di PostgreSQL untuk `DoUpdates`, diabaikan di MySQL |
| `DoUpdates` | Kolom yang di-update kalau bentrok. Tipenya `clause.Set`, biasanya dibuat dengan `clause.AssignmentColumns` atau `clause.Assignments` |
| `DoNothing: true` | Kalau bentrok, jangan lakukan apa-apa (tanpa error) |
| `UpdateAll: true` | Kalau bentrok, update semua kolom |
| `Where` | Update hanya kalau kondisinya benar (khusus PostgreSQL) |
| `OnConstraint` | Cek bentrok berdasarkan nama constraint (khusus PostgreSQL) |
| `TargetWhere` | Syarat untuk unique index yang hanya berlaku sebagian baris (khusus PostgreSQL) |

### `Columns`: kolom mana yang dicek

**Tipenya selalu `[]clause.Column`**, walaupun hanya satu kolom. `[]clause.Column{{Name: "name"}}` adalah bentuk singkat dari `[]clause.Column{clause.Column{Name: "name"}}`: sebuah slice yang berisi satu `clause.Column`. Mengisi `[]string{"name"}` membuat kode tidak bisa di-compile.

**Kolomnya harus punya `PRIMARY KEY` atau `UNIQUE` di database.** Dari situlah database tahu kapan sebuah baris dianggap "sudah ada". Di contoh bab ini, `name` punya tag `uniqueIndex` di struct `Product`. Tapi tag hanya menjadi index sungguhan kalau tabelnya dibuat lewat `AutoMigrate`. Kalau tabel dibuat dengan file migration sendiri, pastikan `CREATE UNIQUE INDEX` untuk kolom itu ada.

Kalau kolomnya **tidak** unik:

- **PostgreSQL menolak query-nya** dengan error `there is no unique or exclusion constraint matching the ON CONFLICT specification`.
- **MySQL tidak memberi error.** Karena tidak pernah ada yang bentrok, setiap `Create` menambah baris baru, dan datanya dobel tanpa ketahuan.

Hal lain yang perlu diingat:

- **Unique key gabungan:** tulis semua kolomnya, misalnya `[]clause.Column{{Name: "name"}, {Name: "category_id"}}`, yang menjadi `ON CONFLICT ("name","category_id")`. Di PostgreSQL, daftar ini harus sama dengan kolom di unique index-nya. Urutannya boleh berbeda, tapi tidak boleh ada yang kurang atau lebih.
- **MySQL mengabaikan `Columns` sama sekali.** Bentrok di unique key mana pun, termasuk primary key, memicu update.
- **Unique index yang hanya berlaku untuk sebagian baris** (khusus PostgreSQL), misalnya nama unik hanya untuk data yang belum di-soft delete (`WHERE deleted_at IS NULL`): tambahkan syaratnya di `TargetWhere`. `TargetWhere: clause.Where{Exprs: []clause.Expression{gorm.Expr("deleted_at IS NULL")}}` menghasilkan `ON CONFLICT ("name") WHERE deleted_at IS NULL`.

### `DoUpdates` dengan `clause.AssignmentColumns`

**Kegunaan:** menimpa data lama dengan data baru, misalnya harga dan stok terbaru dari hasil import.

**Data:**

`products`

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 5 | 20000 |
| 2 | Teh | 8 | 15000 |

`AssignmentColumns([]string{...})` artinya "isi kolom ini dengan nilai dari data yang mau di-insert".

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},               // kalau name bentrok...
	DoUpdates: clause.AssignmentColumns([]string{"stock", "price"}), // ...timpa stock dan price
}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `stock`=VALUES(`stock`),`price`=VALUES(`price`)

PostgreSQL:
INSERT INTO "products" ("name","stock","price","category_id") VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "stock"="excluded"."stock","price"="excluded"."price" RETURNING "id"
```

`VALUES(stock)` di MySQL dan `excluded.stock` di PostgreSQL artinya sama: nilai dari baris yang gagal di-insert.

**Hasil:** isi `products` setelah query di atas:

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 20 | 25000 |
| 2 | Teh | 8 | 15000 |

`Kopi` sudah ada, jadi tidak ada baris baru. Stok dan harganya ditimpa dengan nilai baru. Kalau `name` diisi `"Susu"`, akan ada baris baru `(3, Susu, 20, 25000)`.

### `DoUpdates` dengan `clause.Assignments`

**Kegunaan:** mengubah nilai lama dengan rumus, misalnya menambah stok atau counter. Bisa juga untuk mengisi kolom dengan nilai tetap, misalnya `"status": "ACTIVE"`.

`Assignments(map[string]any{...})` artinya "isi kolom ini dengan nilai atau rumus yang saya tulis sendiri". Biasanya dipakai bersama `gorm.Expr` untuk menambah nilai lama, bukan menimpanya.

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "name"}},
	DoUpdates: clause.Assignments(map[string]any{
		"stock": gorm.Expr("products.stock + ?", stock), // stok lama + stok baru
	}),
}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `stock`=products.stock + ?

PostgreSQL:
INSERT INTO "products" ("name","stock","price","category_id") VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "stock"=products.stock + $5 RETURNING "id"
```

**Hasil:** isi `products` setelah query di atas, dijalankan pada data awal:

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 25 | 20000 |
| 2 | Teh | 8 | 15000 |

Stok `Kopi` bertambah dari 5 menjadi 25. Harganya tetap 20000 karena `price` tidak ada di `Assignments`.

### Isi `DoUpdates`: `clause.Set`

**Kegunaan:** memakai dua cara sekaligus dalam satu upsert, misalnya harga ditimpa dengan nilai baru tapi stok ditambahkan ke stok lama.

`DoUpdates` bertipe `clause.Set`, yaitu slice berisi `clause.Assignment`. Setiap `Assignment` adalah satu pasangan "kolom = nilai":

- `Column`: kolom yang diubah.
- `Value`: nilai barunya. Bisa nilai biasa, `gorm.Expr(...)`, atau kolom lain.

`AssignmentColumns` dan `Assignments` **bukan satu-satunya pilihan**. Keduanya hanya fungsi pembantu yang membuat `clause.Set` supaya kita tidak menulisnya panjang-panjang:

```text
clause.AssignmentColumns([]string{"price"})
sama dengan
clause.Set{{Column: clause.Column{Name: "price"}, Value: clause.Column{Table: "excluded", Name: "price"}}}

clause.Assignments(map[string]any{"stock": 0})
sama dengan
clause.Set{{Column: clause.Column{Name: "stock"}, Value: 0}}
```

Karena itu:

- **`AssignmentColumns` selalu menerima `[]string`**, karena memang begitu parameter fungsinya. Setiap kolom diisi nilai dari data baru (`excluded.price`). Di MySQL, GORM otomatis menulisnya menjadi `VALUES(price)`.
- **`Assignments` selalu menerima `map[string]any`**. Kuncinya nama kolom, nilainya bebas: angka, teks, atau `gorm.Expr`. Isi map di Go tidak punya urutan, jadi GORM mengurutkan nama kolomnya sesuai abjad supaya SQL-nya selalu sama. `Assignments(map[string]any{"stock": 0, "price": 1000, "category_id": 2})` menjadi `` SET `category_id`=?,`price`=?,`stock`=? ``.

Kalau butuh dua jenis sekaligus, gabungkan dengan `append`, atau tulis `clause.Set`-nya sendiri. Kedua cara menghasilkan SQL yang sama. Contoh ini memakai data `products` di contoh `AssignmentColumns`.

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}

// cara 1: gabungkan dua fungsi pembantu
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "name"}},
	DoUpdates: append(
		clause.AssignmentColumns([]string{"price"}),                                    // harga: timpa dengan nilai baru
		clause.Assignments(map[string]any{"stock": gorm.Expr("products.stock + ?", stock)})..., // stok: tambahkan
	),
}).Create(&p).Error

// cara 2: tulis clause.Set sendiri
err = db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "name"}},
	DoUpdates: clause.Set{
		{Column: clause.Column{Name: "price"}, Value: clause.Column{Table: "excluded", Name: "price"}},
		{Column: clause.Column{Name: "stock"}, Value: gorm.Expr("products.stock + ?", stock)},
	},
}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `price`=VALUES(`price`),`stock`=products.stock + ?

PostgreSQL:
INSERT INTO "products" ("name","stock","price","category_id") VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "price"="excluded"."price","stock"=products.stock + $5 RETURNING "id"
```

**Hasil:** isi `products` setelah salah satu query di atas, dijalankan pada data awal:

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 25 | 25000 |
| 2 | Teh | 8 | 15000 |

Harga `Kopi` ditimpa menjadi 25000, dan stoknya bertambah dari 5 menjadi 25.

### `DoNothing`

**Kegunaan:** "simpan kalau belum ada", misalnya mendaftarkan email ke newsletter atau menyimpan tag, tanpa error kalau datanya sudah ada.

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
res := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoNothing: true,
}).Create(&p)
// res.RowsAffected: 1 kalau baris baru dibuat, 0 kalau name sudah ada
```

```text
MySQL:      INSERT INTO `products` (...) VALUES (?,?,?,?) ON DUPLICATE KEY UPDATE `id`=`id`
PostgreSQL: INSERT INTO "products" (...) VALUES ($1,$2,$3,$4) ON CONFLICT ("name") DO NOTHING RETURNING "id"
```

Dengan data awal, `Kopi` sudah ada, jadi tidak ada yang berubah, tidak ada error, dan `RowsAffected` bernilai 0. MySQL tidak punya "do nothing", jadi GORM memakai trik mengisi `id` dengan nilainya sendiri.

### `UpdateAll`

**Kegunaan:** menyimpan ulang seluruh isi struct kalau datanya sudah ada, misalnya hasil sinkronisasi lengkap dari API lain.

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.OnConflict{UpdateAll: true}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (...) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `name`=VALUES(`name`),`stock`=VALUES(`stock`),`price`=VALUES(`price`),`category_id`=VALUES(`category_id`)

PostgreSQL:
INSERT INTO "products" (...) VALUES ($1,$2,$3,$4)
ON CONFLICT ("id") DO UPDATE SET "name"="excluded"."name","stock"="excluded"."stock","price"="excluded"."price","category_id"="excluded"."category_id" RETURNING "id"
```

Hati-hati di PostgreSQL. Kalau `Columns` tidak diisi, GORM memakai **primary key** (`ON CONFLICT ("id")`). Bentrok di `name` tidak tertangkap, jadi insert gagal dengan error duplicate key. Untuk bentrok di kolom lain, tulis `Columns` sendiri: `clause.OnConflict{Columns: []clause.Column{{Name: "name"}}, UpdateAll: true}`. MySQL tidak terpengaruh, karena `ON DUPLICATE KEY` mengecek semua unique key.

### `Where` dan `OnConstraint` (khusus PostgreSQL)

**Kegunaan:** `Where` untuk **update bersyarat**, misalnya hanya menerima harga yang lebih tinggi, atau hanya data dengan versi yang lebih baru supaya data lama tidak menimpa data baru. `OnConstraint` untuk menunjuk unique constraint **lewat namanya**, bukan lewat daftar kolomnya.

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}

// update harga hanya kalau harga baru lebih tinggi
err := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoUpdates: clause.AssignmentColumns([]string{"price"}),
	Where:     clause.Where{Exprs: []clause.Expression{gorm.Expr("products.price < excluded.price")}},
}).Create(&p).Error

// cek bentrok lewat nama constraint, bukan nama kolom.
// constraint-nya dibuat dulu (tag uniqueIndex hanya membuat index):
// ALTER TABLE products ADD CONSTRAINT uq_products_name UNIQUE (name)
err = db.Clauses(clause.OnConflict{OnConstraint: "uq_products_name", DoNothing: true}).Create(&p).Error
```

```text
PostgreSQL:
INSERT INTO "products" (...) VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "price"="excluded"."price" WHERE products.price < excluded.price RETURNING "id"
INSERT INTO "products" (...) VALUES ($1,$2,$3,$4) ON CONFLICT ON CONSTRAINT uq_products_name DO NOTHING RETURNING "id"

MySQL:
INSERT INTO `products` (...) VALUES (?,?,?,?) ON DUPLICATE KEY UPDATE `price`=VALUES(`price`)
INSERT INTO `products` (...) VALUES (?,?,?,?) ON DUPLICATE KEY UPDATE `id`=`id`
```

**Hati-hati:** `OnConstraint` hanya menerima nama **constraint**. Tag `uniqueIndex` di model membuat **index** (`idx_products_name`), bukan constraint. Jadi `OnConstraint: "idx_products_name"` ditolak PostgreSQL dengan error `constraint "idx_products_name" for table "products" does not exist (SQLSTATE 42704)`. Buat constraint-nya dulu seperti di komentar kode, atau pakai `Columns: []clause.Column{{Name: "name"}}`, yang juga bisa memakai unique index biasa.

Di MySQL, `Where` dan `OnConstraint` **dibuang tanpa error**. Akibatnya harga tetap di-update walaupun lebih rendah. Kalau butuh syarat di MySQL, tulis syaratnya di dalam rumus, misalnya `clause.Assignments(map[string]any{"price": gorm.Expr("GREATEST(price, VALUES(price))")})`.

**Kenapa `Where` ditulis bertingkat begitu?** Field `Where` di `OnConflict` bertipe `clause.Where`. Tidak seperti `db.Where("...")`, field ini tidak menerima string langsung, jadi kita yang menyusun wadahnya. Lapisannya dari luar ke dalam:

- **`clause.Where{...}`**: wadah syarat.
- **`Exprs: []clause.Expression{...}`**: daftar syarat. Kalau isinya lebih dari satu, semuanya digabung dengan `AND`.
- **Isi daftarnya:** `clause.Expression` adalah *interface*, artinya "apa saja yang bisa ditulis menjadi SQL". Jadi isinya **tidak harus** `clause.Expr{SQL: ...}`.

Pilihan isi `Exprs`:

```go
// input: maxPrice = harga tertinggi yang boleh disimpan (100000)

// 1. gorm.Expr: paling ringkas, hasilnya sama dengan clause.Expr{SQL: ...}
Where: clause.Where{Exprs: []clause.Expression{gorm.Expr("products.price < excluded.price")}},

// 2. clause.Expr: bentuk panjangnya, SQL dan nilai untuk ? ditulis di field terpisah
Where: clause.Where{Exprs: []clause.Expression{clause.Expr{SQL: "products.price < excluded.price"}}},

// 3. kondisi clause (clause.Lt, clause.Eq, ...): nama kolom dikutip oleh GORM
Where: clause.Where{Exprs: []clause.Expression{
	clause.Lt{Column: clause.Column{Table: "products", Name: "price"}, Value: clause.Column{Table: "excluded", Name: "price"}},
}},

// dua syarat: digabung dengan AND, nilai variabel lewat ?
Where: clause.Where{Exprs: []clause.Expression{
	gorm.Expr("products.price < excluded.price"),
	gorm.Expr("excluded.price <= ?", maxPrice),
}},
```

```text
PostgreSQL (bagian WHERE saja):
1. WHERE products.price < excluded.price
2. WHERE products.price < excluded.price
3. WHERE "products"."price" < "excluded"."price"
4. WHERE products.price < excluded.price AND excluded.price <= $5
```

Pakai `gorm.Expr` untuk kebanyakan kasus. Kondisi seperti `clause.Lt` baru berguna kalau nama kolomnya perlu dikutip atau diambil dari variabel (lihat bagian kondisi di bawah). `TargetWhere` bertipe sama, jadi ditulis dengan cara yang sama.

Hal lain yang perlu diingat:
- `DoUpdates` tanpa `Columns` di PostgreSQL menghasilkan `ON CONFLICT DO UPDATE SET ...`. PostgreSQL menolaknya, karena `DO UPDATE` harus tahu unique key mana yang dicek.
- Contoh upsert dengan dua kolom unik ada di [Tips & Trik no. 27](#tips-sql--mengubah-data), dan perbedaan MySQL vs PostgreSQL dibahas di [bab MySQL vs PostgreSQL](#gorm--mysql-vs-postgresql).

## `clause.Returning`

**Kegunaan:** mendapat data terbaru langsung dari query yang mengubahnya, tanpa `SELECT` tambahan:

- **Sisa stok atau saldo** setelah dipotong, untuk dikirim di response.
- **Data yang dihapus**, untuk dicatat di log atau dikirim ke antrian.
- **Kolom yang diisi database** (nilai default, trigger) setelah insert.

Karena cukup satu query, tidak ada celah waktu di mana request lain mengubah data di antara `UPDATE` dan `SELECT`.

`clause.Returning` menambahkan `RETURNING` ke `UPDATE`, `DELETE`, atau `INSERT`. Baris yang diubah langsung dikembalikan ke struct, tanpa query `SELECT` tambahan.

- `clause.Returning{}` tanpa kolom artinya `RETURNING *` (semua kolom).
- `clause.Returning{Columns: []clause.Column{{Name: "stock"}}}` hanya mengembalikan kolom `stock`.

**Data:**

`products`

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 8 | 20000 |
| 2 | Teh | 0 | 15000 |
| 3 | Susu | 0 | 18000 |

```go
// input: id, n = produk yang dibeli dan jumlahnya (1 dan 5)

// kurangi stok, sisa stok langsung masuk ke p.Stock
var p Product
res := db.Model(&p).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "stock"}}}).
	Where("id = ? AND stock >= ?", id, n).
	Update("stock", gorm.Expr("stock - ?", n))

// hapus produk yang stoknya habis, baris yang dihapus masuk ke deleted
var deleted []Product
err := db.Clauses(clause.Returning{}).Where("stock = ?", 0).Delete(&deleted).Error
```

```text
PostgreSQL:
UPDATE "products" SET "stock"=stock - $1 WHERE id = $2 AND stock >= $3 RETURNING "stock"
DELETE FROM "products" WHERE stock = $1 RETURNING *

MySQL:
UPDATE `products` SET `stock`=stock - ? WHERE id = ? AND stock >= ?
DELETE FROM `products` WHERE stock = ?
```

**Hasil:** isi `deleted` setelah query kedua (PostgreSQL):

| id | name | stock | price |
| --- | --- | --- | --- |
| 2 | Teh | 0 | 15000 |
| 3 | Susu | 0 | 18000 |

Query pertama mengisi `p.Stock = 3` (8 - 5).

Hal yang perlu diingat:
- **MySQL tidak punya `RETURNING`.** GORM membuangnya tanpa error, jadi `p` dan `deleted` tidak terisi. Di MySQL, baca datanya dengan `SELECT` sebelum `DELETE`, atau `SELECT` lagi setelah `UPDATE`.
- **`Create` di PostgreSQL sudah otomatis memakai `RETURNING "id"`**, jadi `p.ID` terisi tanpa `clause.Returning`. `db.Clauses(clause.Returning{}).Create(&p)` menggantinya dengan `RETURNING *`, yang berguna kalau ada kolom yang diisi database (misalnya `DEFAULT now()`).

Contoh lain ada di [Tips & Trik no. 25, 26, dan 29](#tips-sql--mengubah-data).

## `clause.Locking`

**Kegunaan:** mencegah dua proses mengubah data yang sama pada waktu bersamaan.

- **Memotong saldo atau stok:** baca, cek cukup atau tidak, lalu kurangi, tanpa didahului request lain (`FOR UPDATE`).
- **Worker antrian:** beberapa worker mengambil job yang berbeda, dan tidak ada job yang diproses dua kali (`SKIP LOCKED`).
- **Request yang tidak boleh menunggu:** langsung gagal kalau data sedang dipakai, lalu minta user mencoba lagi (`NOWAIT`).
- **Menjaga data yang dirujuk** supaya tidak diubah selama transaksi, tanpa menghalangi pembaca lain (`FOR SHARE`).

`clause.Locking` menambahkan `FOR UPDATE` atau `FOR SHARE` di akhir `SELECT`. Baris yang terbaca dikunci sampai transaksi selesai. Isinya:

| Field | Nilai | Artinya |
| --- | --- | --- |
| `Strength` | `"UPDATE"` | Kunci untuk diubah. Transaksi lain tidak bisa mengubah atau ikut mengunci baris ini |
| | `"SHARE"` | Kunci untuk dibaca. Transaksi lain boleh ikut membaca dengan `SHARE`, tapi tidak boleh mengubah |
| `Options` | `"NOWAIT"` | Kalau baris sedang dikunci, langsung error, tidak menunggu |
| | `"SKIP LOCKED"` | Lewati baris yang sedang dikunci, ambil yang lain |
| `Table` | `clause.Table{Name: ...}` | Kunci hanya tabel ini saat query memakai JOIN (`FOR UPDATE OF`) |

**Lock harus dipakai di dalam transaksi.** Tanpa transaksi, setiap query langsung di-commit (autocommit), jadi lock-nya langsung lepas begitu query selesai.

```go
// input: id = id produk (1); n = jumlah job yang diambil (2)

// di dalam db.Transaction(func(tx *gorm.DB) error { ... })
var p Product
err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&p, id).Error

// error langsung kalau baris sedang dikunci
err = tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "NOWAIT"}).First(&p, id).Error

// worker antrian: ambil n job yang belum dikunci worker lain
var jobs []Job
err = tx.Model(&Job{}).Where("status = ?", "PENDING").Order("id").Limit(n).
	Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
	Find(&jobs).Error

// JOIN ke categories, tapi yang dikunci hanya products
var products []Product
err = tx.Model(&Product{}).Joins("Category").
	Clauses(clause.Locking{Strength: "UPDATE", Table: clause.Table{Name: clause.CurrentTable}}).
	Find(&products).Error
```

```text
PostgreSQL:
SELECT * FROM "products" WHERE "products"."id" = $1 ORDER BY "products"."id" LIMIT $2 FOR UPDATE
SELECT * FROM "products" WHERE "products"."id" = $1 ORDER BY "products"."id" LIMIT $2 FOR UPDATE NOWAIT
SELECT * FROM "jobs" WHERE status = $1 ORDER BY id LIMIT $2 FOR UPDATE SKIP LOCKED
SELECT "products"."id", ... FROM "products" LEFT JOIN "categories" "Category" ON ... FOR UPDATE OF "products"
```

MySQL menghasilkan SQL yang sama dengan backtick. `FOR SHARE`, `NOWAIT`, `SKIP LOCKED`, dan `OF` butuh MySQL 8.0 ke atas.

**Data:**

`jobs`

| id | status |
| --- | --- |
| 1 | PENDING |
| 2 | PENDING |
| 3 | PENDING |
| 4 | PENDING |
| 5 | PENDING |

**Hasil:** dua worker menjalankan query `SKIP LOCKED` di atas pada saat yang sama, dengan `n = 2`:

| worker | id yang didapat |
| --- | --- |
| A | 1, 2 |
| B | 3, 4 |

Worker A mengunci job 1 dan 2. Worker B melewati keduanya, jadi mendapat job 3 dan 4, dan tidak ada job yang dikerjakan dua kali. Tanpa `SKIP LOCKED`, worker B menunggu sampai transaksi A selesai, lalu tetap mendapat job 1 dan 2 kalau statusnya belum diubah.

Penjelasan transaksi ada di [bab Transaction](#gorm--transaction).

## `clause.Associations`

**Kegunaan:** menyebut "semua relasi" tanpa menulis nama relasinya satu per satu:

- **Mengambil data lengkap** untuk halaman detail (`Preload`).
- **Menyimpan data utama saja**, supaya relasi yang kebetulan terisi di struct (misalnya dari request JSON) tidak ikut ter-insert (`Omit`).
- **Menghapus data beserta data turunannya** (`Select(...).Delete`).

`clause.Associations` artinya "semua field relasi milik model". Nilainya hanya sebuah penanda (string `"~~~as~~~"`), bukan nama field. Dipakai di tiga tempat:

```go
// input: p = produk baru yang field Category-nya terisi; c = kategori yang dihapus

// ambil produk sekaligus semua relasinya (di sini: Category)
var products []Product
err := db.Preload(clause.Associations).Find(&products).Error

// simpan produk saja, kategorinya tidak ikut disimpan
err = db.Omit(clause.Associations).Create(&p).Error

// hapus kategori beserta semua produknya (relasi has many)
err = db.Select(clause.Associations).Delete(&c).Error
```

- **`Preload(clause.Associations)`** memuat semua relasi **satu tingkat**. Relasi dari relasi (misalnya `Category.Products`) tidak ikut. Untuk itu, tulis namanya sendiri: `Preload("Category.Products")`.
- **`Omit(clause.Associations)`**: secara default, `Create(&p)` juga meng-insert `p.Category` kalau field itu diisi (dan dilewati kalau kategorinya sudah ada). `Omit` mencegahnya, jadi hanya `products` yang di-insert.
- **`Select(clause.Associations).Delete(...)`** menghapus relasi has one, has many, dan baris di tabel penghubung many2many. Relasi belongs to tidak ikut dihapus: `db.Select(clause.Associations).Delete(&p)` hanya menghapus produk, kategorinya tetap ada.

Penjelasan relasi ada di [bab Relasi](#gorm--relasi) dan [Preload & Joins](#gorm--preload-joins).

## `gorm.Expr` dan `clause.Expr`

**Kegunaan:** menulis nilai yang harus **dihitung oleh database**, bukan oleh Go:

- **Menambah atau mengurangi angka secara atomic:** `stock - ?`, `balance + ?`, `views + 1`.
- **Memakai fungsi database:** `NOW()`, `GREATEST(...)`, `COALESCE(...)`.
- **Menyusun potongan SQL** yang tidak bisa ditulis lewat method biasa, misalnya urutan `FIELD(...)`.

`gorm.Expr("...", nilai...)` adalah potongan SQL mentah dengan tanda `?`. Hasilnya bertipe `clause.Expr`, jadi keduanya sama:

```go
// input: id, n = id produk dan jumlah tambahan stok (1 dan 5)
err := db.Model(&Product{}).Where("id = ?", id).Update("stock", gorm.Expr("stock + ?", n)).Error
err = db.Model(&Product{}).Where("id = ?", id).Update("stock", clause.Expr{SQL: "stock + ?", Vars: []any{n}}).Error
```

```text
MySQL:      UPDATE `products` SET `stock`=stock + ? WHERE id = ?
PostgreSQL: UPDATE "products" SET "stock"=stock + $1 WHERE id = $2
```

Tanpa `gorm.Expr`, `Update("stock", "stock + 5")` menyimpan **teks** `"stock + 5"`, bukan hasil hitungannya. Pakai `gorm.Expr` kalau nilainya harus dihitung di database: di `Update`, di `clause.Assignments`, atau di `Where` milik `OnConflict`.

`clause.Expr` ditulis langsung kalau butuh field tambahan, misalnya `WithoutParentheses: true` (lihat contoh `FIELD` di bagian `clause.OrderBy`). Untuk yang lain, `gorm.Expr` lebih ringkas.

## Kondisi: `clause.Eq`, `clause.Or`, dan lainnya

**Kegunaan:** menyusun `WHERE` dari kode Go, bukan dari string:

- **Filter dinamis di API**, di mana kolom yang difilter bergantung pada input (`?category_id=1&stock=0`).
- Kolom yang namanya **kata kunci SQL**.
- **Mengecek `NULL` dengan benar:** `clause.Eq` dengan nilai `nil` otomatis menjadi `IS NULL`.

Selain string, `Where` juga menerima kondisi dari package `clause`. Nama kolomnya dikutip oleh GORM.

| Kondisi | SQL |
| --- | --- |
| `clause.Eq{Column: "name", Value: v}` | `` `name` = ? `` (atau `IS NULL` kalau `v` bernilai `nil`) |
| `clause.Neq{...}` | `` `name` <> ? `` |
| `clause.Gt`, `Gte`, `Lt`, `Lte` | `>`, `>=`, `<`, `<=` |
| `clause.IN{Column: "id", Values: []any{...}}` | `` `id` IN (?,?,?) `` |
| `clause.Like{Column: "name", Value: "%kopi%"}` | `` `name` LIKE ? `` |
| `clause.And(a, b)`, `clause.Or(a, b)`, `clause.Not(a)` | `a AND b`, `(a OR b)`, kebalikan dari `a` |

```go
// input: minStock, maxPrice = batas stok dan harga (10 dan 25000)
var products []Product
err := db.Where(clause.Gt{Column: "stock", Value: minStock}).
	Where(clause.Lte{Column: "price", Value: maxPrice}).
	Find(&products).Error

// stok menipis ATAU harga belum diisi
err = db.Where(clause.Or(
	clause.Lt{Column: "stock", Value: minStock},
	clause.Eq{Column: "price", Value: 0},
)).Find(&products).Error

// produk tanpa kategori
err = db.Where(clause.Eq{Column: "category_id", Value: nil}).Find(&products).Error
```

```text
MySQL:
SELECT * FROM `products` WHERE `stock` > ? AND `price` <= ?
SELECT * FROM `products` WHERE (`stock` < ? OR `price` = ?)
SELECT * FROM `products` WHERE `category_id` IS NULL

PostgreSQL:
SELECT * FROM "products" WHERE "stock" > $1 AND "price" <= $2
SELECT * FROM "products" WHERE ("stock" < $1 OR "price" = $2)
SELECT * FROM "products" WHERE "category_id" IS NULL
```

Untuk query biasa, `Where("stock > ?", minStock)` lebih mudah dibaca. Kondisi `clause` berguna saat **nama kolomnya ada di variabel**, misalnya filter dinamis dari query string:

```go
// input: filters = kolom dan nilai yang difilter (map[string]any{"category_id": 1, "stock": 0})
//        allowed = kolom yang boleh difilter ([]string{"category_id", "stock"})
var products []Product
var conds []clause.Expression
for _, col := range allowed {
	if v, ok := filters[col]; ok {
		conds = append(conds, clause.Eq{Column: col, Value: v})
	}
}
err := db.Where(clause.And(conds...)).Find(&products).Error
```

```text
MySQL:      SELECT * FROM `products` WHERE `category_id` = ? AND `stock` = ?
PostgreSQL: SELECT * FROM "products" WHERE "category_id" = $1 AND "stock" = $2
```

Nama kolom tetap harus dicocokkan dengan daftar `allowed`. GORM hanya mengutip nama kolom, bukan memeriksa apakah kolomnya boleh dipakai. Kolom dari input user yang tidak dicek tetap berbahaya.

## `clause.Insert` (INSERT IGNORE)

**Kegunaan:** di MySQL, memasukkan banyak baris sekaligus sambil melewati baris yang sudah ada, misalnya import data yang sebagian sudah pernah di-import.

`clause.Insert{Modifier: "IGNORE"}` membuat `INSERT IGNORE`. Ini **khusus MySQL**: baris yang bentrok dengan unique key dilewati tanpa error.

```go
// input: name, stock, price = data produk baru ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.Insert{Modifier: "IGNORE"}).Create(&p).Error
```

```text
MySQL:      INSERT IGNORE INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
PostgreSQL: INSERT IGNORE INTO "products" (...) VALUES ($1,$2,$3,$4) RETURNING "id"   -- error, tidak valid
```

GORM tetap menulis `IGNORE` untuk PostgreSQL, dan PostgreSQL menolaknya. `INSERT IGNORE` juga mengubah error lain menjadi warning, misalnya teks yang terlalu panjang dipotong diam-diam. Lebih aman pakai `clause.OnConflict{DoNothing: true}`, yang bekerja di kedua database.

## Clause yang sudah punya method

Package `clause` juga berisi `clause.Where`, `clause.Limit`, `clause.Select`, `clause.GroupBy`, `clause.From`, dan `clause.Join`. Ini adalah **bahan yang dipakai GORM di balik method biasa**: `db.Where(...)` membuat `clause.Where`, `db.Limit(n)` membuat `clause.Limit`, dan seterusnya. Hasilnya sama persis, jadi pakai method-nya saja:

```text
db.Where("price > ?", minPrice)                                                       →  WHERE price > ?
db.Clauses(clause.Where{Exprs: []clause.Expression{gorm.Expr("price > ?", minPrice)}})  →  WHERE price > ?

db.Limit(n)                          →  LIMIT ?
db.Clauses(clause.Limit{Limit: &n})  →  LIMIT ?
```

**Struct ini bukan untuk nilai yang dinamis.** Nilai dari variabel (input user, hasil hitungan) sudah aman lewat method biasa dengan tanda `?`. GORM mengirim teks SQL dan nilainya **terpisah** ke database. Nilai tidak pernah menjadi bagian dari teks SQL, jadi isinya tidak bisa mengubah query. Yang menyebabkan SQL injection adalah **menyambung string sendiri** dengan `+` atau `fmt.Sprintf`:

```text
name = "x' OR '1'='1"

db.Where("name = ?", name)
→  WHERE name = ?                    nilai: x' OR '1'='1   ← aman, dicari sebagai teks biasa

db.Where("name = '" + name + "'")
→  WHERE name = 'x' OR '1'='1'                            ← OR '1'='1' ikut jadi SQL: semua baris cocok
```

**Yang tidak bisa lewat `?` adalah nama kolom.** Tanda `?` hanya untuk nilai. `db.Where("? > ?", col, minPrice)` dengan `col = "price"` menghasilkan `WHERE ? > ?`, dan `price` dikirim sebagai **teks**. Database membandingkan teks `'price'` dengan angka, bukan kolom `price`, jadi hasilnya salah. Untuk nama kolom dari variabel, pakai `clause.Column`, kondisi seperti `clause.Gt`, atau `clause.OrderByColumn`, dan cocokkan dulu dengan daftar kolom yang boleh:

```text
db.Where(clause.Gt{Column: col, Value: minPrice})
MySQL:       WHERE `price` > ?
PostgreSQL:  WHERE "price" > $1
```

Ringkasnya:

- **Nilai dari variabel** (`minPrice`, `n`, `name`): method biasa dengan `?`. Sudah aman.
- **Nama kolom dari variabel** (`col`, `sortBy`): `clause.Column` dan kawan-kawannya, ditambah daftar kolom yang boleh.
- **`clause.Where`, `clause.Limit`, `clause.Select`, `clause.GroupBy`, `clause.From`, `clause.Join`:** tidak perlu dipakai langsung.

## Kesalahan umum

- **Lupa import** `gorm.io/gorm/clause`. Nama package-nya `clause`, bukan bagian dari `gorm`.
- **`Order(gorm.Expr(...))`.** `Order` hanya menerima string, `clause.OrderByColumn`, atau `clause.OrderBy`. Tipe lain dibuang tanpa error, jadi hasilnya tidak terurut. Pakai `Clauses(clause.OrderBy{Expression: ...})`.
- **`clause.Locking` di luar transaksi.** Lock langsung lepas setelah query selesai, jadi tidak melindungi apa-apa.
- **`DoUpdates` tanpa `Columns` di PostgreSQL.** PostgreSQL menolak query-nya.
- **Upsert pada kolom tanpa `UNIQUE`.** PostgreSQL menolak query-nya, sedangkan MySQL diam-diam menambah baris baru setiap kali, jadi datanya dobel.
- **`UpdateAll` di PostgreSQL** hanya menangkap bentrok di primary key.
- **Mengandalkan `Returning`, `OnConflict.Where`, atau `OnConstraint` di MySQL.** Ketiganya dibuang tanpa error.
- **`INSERT IGNORE` atau `FIELD()` di PostgreSQL.** Keduanya hanya ada di MySQL.
- **Menulis `"order"` dengan kutip ganda di string.** Pakai `clause.Column{Name: "order"}` supaya kutipnya benar di kedua database.
