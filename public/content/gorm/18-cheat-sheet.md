Ringkasan syntax GORM untuk dicari cepat. Setiap bagian berisi beberapa versi syntax untuk pekerjaan yang sama, kegunaan tiap versi, dan versi yang paling disarankan (ditandai ★). Penjelasan lengkapnya ada di bab masing-masing.

Semua SQL di halaman ini adalah hasil DryRun GORM v1.31 dengan driver MySQL.

## Model yang dipakai

```go
type Company struct {
	ID   uint
	Name string `gorm:"size:100;uniqueIndex"`
}

type Order struct {
	ID     uint
	UserID uint
	Total  int64
}

type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:100;uniqueIndex"`
	Age       int
	Active    bool
	CompanyID *uint // pointer supaya boleh NULL (user tanpa perusahaan)
	Company   Company
	Orders    []Order
	CreatedAt time.Time
	UpdatedAt time.Time
	DeletedAt gorm.DeletedAt `gorm:"index"` // soft delete
}

// struct kecil untuk hasil query
type UserView struct {
	ID   uint
	Name string
}

type CompanyTotal struct {
	CompanyID uint
	Total     int64
}
```

Karena `User` punya `DeletedAt`, GORM otomatis menambahkan `AND users.deleted_at IS NULL` ke setiap SELECT, UPDATE, dan DELETE. Supaya pendek, bagian itu tidak ditulis di komentar SQL di bawah. Tanda kutip di komentar SQL juga dihilangkan.

## Create (INSERT)

**Kegunaan:** menyimpan data baru, misalnya registrasi user, membuat pesanan, atau import data dari file CSV.

```go
// input: user = satu User, users = []User, n = ukuran batch
// 1. satu data
err := db.Create(&user).Error
// INSERT INTO users (name,email,age,active,company_id,created_at,updated_at,deleted_at) VALUES (...)
// setelah ini user.ID, user.CreatedAt, dan user.UpdatedAt sudah terisi

// 2. banyak data dalam satu INSERT
err = db.Create(&users).Error
// INSERT INTO users (...) VALUES (...),(...),(...)

// 3. banyak data, dipecah per n baris
err = db.CreateInBatches(&users, n).Error
// n = 2, 3 data: INSERT ... VALUES (...),(...) lalu INSERT ... VALUES (...)

// 4. hanya kolom tertentu
err = db.Select("Name", "Email").Create(&user).Error
// INSERT INTO users (name,email,created_at,updated_at) VALUES (...)
err = db.Omit("Age").Create(&user).Error
// INSERT INTO users (name,email,active,company_id,created_at,updated_at,deleted_at) VALUES (...)

// 5. dari map, tanpa struct
err = db.Model(&User{}).Create(map[string]any{"name": name, "email": email}).Error
// INSERT INTO users (email,name) VALUES (...)

// 6. ambil kalau ada, buat kalau belum ada
err = db.Where(User{Email: email}).Attrs(User{Name: name}).FirstOrCreate(&user).Error
// SELECT * FROM users WHERE users.email = ? ORDER BY users.id LIMIT 1
// kalau tidak ketemu: INSERT INTO users (...) VALUES (...)

// 7. upsert: insert, atau update kalau email sudah ada
err = db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "email"}},
	DoUpdates: clause.AssignmentColumns([]string{"name", "age"}),
}).Create(&user).Error
// INSERT ... ON DUPLICATE KEY UPDATE name=VALUES(name),age=VALUES(age)
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ `Create(&struct)` | Menyimpan satu data. Hampir semua kasus memakai ini. |
| 2 ★ `Create(&slice)` | Menyimpan puluhan sampai ratusan data sekaligus dalam satu query. |
| 3 `CreateInBatches` | Ribuan data (import). Query yang terlalu besar bisa ditolak MySQL (batas `max_allowed_packet`). |
| 4 `Select` / `Omit` | Hanya mengisi sebagian kolom, sisanya memakai DEFAULT dari database. |
| 5 `Create(map)` | Tabel tanpa struct, misalnya tabel penghubung. `created_at`/`updated_at` tidak terisi otomatis, ID tidak diisi balik, dan hook tidak berjalan. |
| 6 `FirstOrCreate` | Data "ambil atau buat" seperti tag atau kategori. Dua query, jadi bisa bentrok kalau dipanggil bersamaan. |
| 7 `OnConflict` | Sinkronisasi data: satu query, aman dipanggil bersamaan, butuh kolom UNIQUE. Lihat [Clause](#gorm--clause). |

**Rekomendasi:** pakai versi 1 atau 2. Untuk "buat kalau belum ada" yang bisa dipanggil bersamaan, pakai upsert (versi 7) daripada `FirstOrCreate`.

Kalau struct punya relasi yang terisi (misalnya `user.Company.Name`), `Create` ikut menyimpan relasinya lebih dulu: `INSERT INTO companies (name) VALUES (...) ON DUPLICATE KEY UPDATE id=id`, lalu `company_id` di user diisi. Pakai `Omit("Company")` kalau tidak mau.

## Ambil satu data

**Kegunaan:** halaman detail (`GET /users/:id`), login (cari berdasarkan email), cek apakah data ada.

```go
// input: id = id user, email = email yang dicari
var user User

// 1. berdasarkan primary key
err := db.First(&user, id).Error
// SELECT * FROM users WHERE users.id = ? ORDER BY users.id LIMIT 1

// 2. dengan kondisi
err = db.Where("email = ?", email).First(&user).Error
err = db.First(&user, "email = ?", email).Error // sama persis, kondisi ditulis langsung
// SELECT * FROM users WHERE email = ? ORDER BY users.id LIMIT 1

// 3. tanpa ORDER BY
err = db.Where("email = ?", email).Take(&user).Error
// SELECT * FROM users WHERE email = ? LIMIT 1

// 4. data terakhir
err = db.Last(&user).Error
// SELECT * FROM users ORDER BY users.id DESC LIMIT 1
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ `First(&user, id)` | Cari berdasarkan id. |
| 2 ★ `Where(...).First` | Cari berdasarkan kolom lain. Bentuk `Where` lebih mudah dibaca saat kondisinya lebih dari satu. |
| 3 `Take` | Kolomnya UNIQUE (email), jadi urutan tidak penting dan ORDER BY tidak perlu. |
| 4 `Last` | Data dengan id terbesar, misalnya pesanan terakhir. |

**Rekomendasi:** `First`. Ketiganya (`First`, `Take`, `Last`) mengembalikan error `gorm.ErrRecordNotFound` kalau data tidak ada. Cek dengan `errors.Is(err, gorm.ErrRecordNotFound)` untuk membalas 404.

Hati-hati memakai ulang variabel: kalau `user.ID` sudah berisi 3, `db.First(&user)` menjadi `WHERE users.id = 3`. Pakai variabel baru (`var user User`) untuk setiap pencarian.

## Ambil banyak data dengan kondisi

**Kegunaan:** halaman daftar, pencarian, filter dari query string (`?active=true&min_age=18`).

```go
// input: minAge = umur minimal, name = nama, ids = []uint, kw = kata kunci
var users []User

// 1. string dengan ?
err := db.Where("age >= ? AND active = ?", minAge, true).Find(&users).Error
// SELECT * FROM users WHERE (age >= ? AND active = ?)

// 2. struct: field bernilai nol (0, "", false) DIABAIKAN
err = db.Where(&User{Name: name, Age: 0}).Find(&users).Error
// SELECT * FROM users WHERE users.name = ?            <- age = 0 hilang

// 3. map: semua key dipakai, termasuk nilai nol
err = db.Where(map[string]any{"name": name, "age": 0}).Find(&users).Error
// SELECT * FROM users WHERE (users.age = ? AND users.name = ?)

// 4. IN
err = db.Where("id IN ?", ids).Find(&users).Error
err = db.Find(&users, ids).Error // khusus primary key
// SELECT * FROM users WHERE id IN (?,?,?)

// 5. LIKE
err = db.Where("name LIKE ?", "%"+kw+"%").Find(&users).Error
// SELECT * FROM users WHERE name LIKE ?

// 6. OR dan NOT
err = db.Where("active = ?", false).Or("age < ?", minAge).Find(&users).Error
// SELECT * FROM users WHERE (active = ? OR age < ?)
err = db.Not("active = ?", true).Find(&users).Error
// SELECT * FROM users WHERE NOT active = ?

// 7. kurung: AND (... OR ...)
err = db.Where("active = ?", true).
	Where(db.Where("age < ?", minAge).Or("name LIKE ?", "%"+kw+"%")).
	Find(&users).Error
// SELECT * FROM users WHERE active = ? AND (age < ? OR name LIKE ?)

// 8. filter opsional: tambahkan Where hanya kalau input diisi
q := db.Model(&User{})
if name != "" {
	q = q.Where("name = ?", name)
}
err = q.Where("age >= ?", minAge).Find(&users).Error
// SELECT * FROM users WHERE name = ? AND age >= ?
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ string + `?` | Kondisi apa pun (`>`, `<`, `BETWEEN`, fungsi SQL). Paling jelas dan paling fleksibel. |
| 2 struct | Pencocokan `=` dengan nilai yang pasti tidak nol. Jangan dipakai untuk filter `false` atau `0`. |
| 3 map | Pencocokan `=` yang nilainya bisa nol. |
| 4 IN | Daftar id dari input atau dari query lain. |
| 5 LIKE | Pencarian teks. Tanda `%` ditaruh di nilai, bukan di string SQL. |
| 6 / 7 OR, NOT, kurung | Kondisi gabungan. Pakai versi 7 supaya OR tidak bercampur dengan AND di luar kurung. |
| 8 ★ query bertahap | Endpoint list dengan filter opsional. |

**Rekomendasi:** versi 1 untuk kondisi tetap, versi 8 untuk filter dari user. Nilai selalu lewat `?`, jangan disambung dengan `+` ke string SQL (SQL injection). `Find` tidak pernah mengembalikan `ErrRecordNotFound`; kalau tidak ada data, hasilnya slice kosong dengan `err == nil`.

## Pilih kolom (SELECT)

**Kegunaan:** response API yang hanya butuh beberapa kolom, dropdown (id + nama), daftar email untuk dikirimi notifikasi.

```go
// input: tidak ada
var users []User
var views []UserView
var emails, names []string

// 1. sebutkan kolomnya
err := db.Select("id", "name").Find(&users).Error
// SELECT id,name FROM users            <- field lain di User berisi nilai nol

// 2. struct kecil: kolom dipilih otomatis dari field struct
err = db.Model(&User{}).Find(&views).Error
// SELECT users.id,users.name FROM users

// 3. satu kolom ke slice
err = db.Model(&User{}).Pluck("email", &emails).Error
// SELECT email FROM users

// 4. satu kolom tanpa duplikat
err = db.Model(&User{}).Distinct().Pluck("name", &names).Error
// SELECT DISTINCT name FROM users
```

| Versi | Pakai untuk |
| --- | --- |
| 1 `Select` | Sesekali saja. Hasilnya tetap `User` penuh dengan field kosong, jadi mudah tertukar dengan data asli. |
| 2 ★ struct kecil | Response API. Kolom yang diambil jelas dari tipe datanya. |
| 3 ★ `Pluck` | Hanya butuh satu kolom (`[]string`, `[]uint`). |
| 4 `Distinct` | Daftar nilai unik, misalnya daftar kota. |

**Rekomendasi:** struct kecil (versi 2) untuk data yang dikirim keluar, `Pluck` untuk satu kolom.

## Urutan dan pagination

**Kegunaan:** daftar terbaru di atas, halaman 1, 2, 3 di tabel admin, infinite scroll.

```go
// input: page = nomor halaman (mulai 1), size = jumlah per halaman, lastID = id terakhir halaman sebelumnya
var users []User

// 1. OFFSET
err := db.Order("created_at DESC").Order("id DESC").
	Limit(size).Offset((page - 1) * size).
	Find(&users).Error
// SELECT * FROM users ORDER BY created_at DESC,id DESC LIMIT 3 OFFSET 3   <- page 2, size 3

// 2. keyset (cursor)
err = db.Where("id < ?", lastID).Order("id DESC").Limit(size).Find(&users).Error
// SELECT * FROM users WHERE id < ? ORDER BY id DESC LIMIT 3
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ OFFSET | Tabel admin dengan nomor halaman. Mudah, tapi makin lambat di halaman yang jauh. |
| 2 keyset | Infinite scroll dan data besar. Cepat di halaman mana pun, tapi tidak bisa lompat ke halaman tertentu. |

**Rekomendasi:** OFFSET untuk kebanyakan halaman admin, keyset untuk feed atau tabel jutaan baris. Selalu tambahkan kolom unik (`id`) di akhir ORDER BY supaya urutan tidak berubah antar halaman. Penjelasan keyset ada di trik 23 [Tips & Trik SQL: Index & Performa](#tips-sql--index-performa).

## Count, Group, dan agregasi

**Kegunaan:** total data untuk pagination, jumlah user per perusahaan, laporan.

```go
// input: minAge = umur minimal
var total int64
var totals []CompanyTotal

// 1. hitung baris
err := db.Model(&User{}).Where("age >= ?", minAge).Count(&total).Error
// SELECT count(*) FROM users WHERE age >= ?

// 2. GROUP BY + HAVING ke struct
err = db.Model(&User{}).
	Select("company_id, COUNT(*) AS total").
	Group("company_id").
	Having("COUNT(*) > ?", 0).
	Scan(&totals).Error
// SELECT company_id, COUNT(*) AS total FROM users GROUP BY company_id HAVING COUNT(*) > ?
```

**Rekomendasi:** `Count` untuk jumlah baris. Untuk SUM, AVG, dan GROUP BY, pakai `Select(...)` + `Scan` ke struct yang nama field-nya sama dengan alias (`total` → `Total`). Detail di [Aggregation](#gorm--aggregation).

## Ambil data relasi

**Kegunaan:** daftar user beserta nama perusahaannya, detail user beserta pesanannya.

```go
// input: minTotal = total pesanan minimal, companyName = nama perusahaan
var users []User

// 1. Preload: query terpisah per relasi
err := db.Preload("Company").Find(&users).Error
// SELECT * FROM users
// SELECT * FROM companies WHERE companies.id IN (...)

// 2. Preload dengan kondisi
err = db.Preload("Orders", "total > ?", minTotal).Find(&users).Error
// SELECT * FROM users
// SELECT * FROM orders WHERE orders.user_id IN (...) AND total > ?

// 3. Joins: satu query dengan LEFT JOIN (hanya belongs-to / has-one)
err = db.Joins("Company").Where("Company.name = ?", companyName).Find(&users).Error
// SELECT users.id,...,Company.id AS Company__id,Company.name AS Company__name
// FROM users LEFT JOIN companies Company ON users.company_id = Company.id WHERE Company.name = ?

// 4. InnerJoins: hanya user yang punya perusahaan
err = db.InnerJoins("Company").Find(&users).Error
// ... FROM users INNER JOIN companies Company ON users.company_id = Company.id

// 5. JOIN manual: filter saja, relasi tidak diisi
err = db.Joins("JOIN companies ON companies.id = users.company_id").
	Where("companies.name = ?", companyName).Find(&users).Error
// SELECT users.id,... FROM users JOIN companies ON companies.id = users.company_id WHERE companies.name = ?
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ `Preload` | Relasi has-many (`Orders`) dan many-to-many. Satu query tambahan per relasi, bukan per baris. |
| 2 `Preload` + kondisi | Hanya mengambil sebagian relasi. Usernya tetap diambil semua. |
| 3 ★ `Joins("Relasi")` | Relasi belongs-to/has-one, terutama kalau perlu filter atau sort berdasarkan kolom relasi. |
| 4 `InnerJoins` | Seperti versi 3, tapi baris tanpa relasi dibuang. |
| 5 JOIN string | Filter berdasarkan tabel lain tanpa butuh datanya. |

**Rekomendasi:** `Joins` untuk relasi tunggal (Company), `Preload` untuk relasi banyak (Orders). Detail di [Preload & Joins](#gorm--preload-joins).

## Update

**Kegunaan:** edit profil, ganti status pesanan, kurangi stok, aktifkan banyak akun sekaligus.

```go
// input: user = User yang sudah diambil (ID terisi), id = id user, name = nama baru, age = umur baru
// 1. simpan SEMUA kolom
user.Age = age
err := db.Save(&user).Error
// UPDATE users SET name=?,email=?,age=?,active=?,company_id=?,created_at=?,updated_at=?,deleted_at=? WHERE id = ?
// kalau user.ID = 0, Save menjadi INSERT

// 2. satu kolom
err = db.Model(&user).Update("name", name).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?

// 3. beberapa kolom dari struct: nilai nol DIABAIKAN
err = db.Model(&user).Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?            <- age tidak diubah

// 4. beberapa kolom dari map: nilai nol ikut disimpan
err = db.Model(&user).Updates(map[string]any{"name": name, "age": 0}).Error
// UPDATE users SET age=?,name=?,updated_at=? WHERE id = ?

// 5. struct + Select: hanya kolom yang disebut, nilai nol ikut disimpan
err = db.Model(&user).Select("name", "age").Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,age=?,updated_at=? WHERE id = ?

// 6. berdasarkan kondisi (tanpa mengambil datanya dulu)
err = db.Model(&User{}).Where("id = ?", id).Update("name", name).Error
err = db.Model(&User{}).Where("active = ?", false).Update("active", true).Error
// UPDATE users SET active=?,updated_at=? WHERE active = ?

// 7. hitung di database
err = db.Model(&user).Update("age", gorm.Expr("age + ?", 1)).Error
// UPDATE users SET age=age + 1,updated_at=? WHERE id = ?

// 8. tanpa updated_at dan tanpa hook
err = db.Model(&user).UpdateColumn("age", age).Error
// UPDATE users SET age=? WHERE id = ?
```

| Versi | Pakai untuk |
| --- | --- |
| 1 `Save` | Form yang mengirim semua field. Kolom yang tidak diisi ikut tertimpa nilai nol, jadi hanya aman kalau struct diambil dari database dulu. |
| 2 ★ `Update` | Mengubah satu kolom. |
| 3 `Updates(struct)` | Patch dari input, asalkan tidak ada field yang perlu diubah menjadi 0/""/false. |
| 4 ★ `Updates(map)` | Patch yang nilainya bisa nol (`active: false`). |
| 5 `Select` + `Updates(struct)` | Tetap memakai struct tapi nilai nol harus tersimpan. |
| 6 ★ `Where` + `Update` | Update banyak baris, atau update by id tanpa SELECT dulu. |
| 7 ★ `gorm.Expr` | Counter, saldo, stok. Aman dari race condition karena dihitung di database. |
| 8 `UpdateColumn(s)` | Update internal yang tidak boleh mengubah `updated_at` (misalnya hitungan view). |

**Rekomendasi:** `Updates(map)` atau `Update` untuk edit dari API, `gorm.Expr` untuk angka yang bertambah/berkurang. Hindari `Save` kecuali struct-nya baru saja diambil dari database. Update tanpa `Where` dan tanpa primary key ditolak dengan error `WHERE conditions required` (`gorm.ErrMissingWhereClause`). Detail di [Update & Delete](#gorm--update-delete).

## Delete

**Kegunaan:** hapus akun, hapus item keranjang, bersihkan data lama.

```go
// input: user = User dengan ID terisi, id = id user, ids = []uint
var users []User

// 1. soft delete (model punya DeletedAt): hanya mengisi deleted_at
err := db.Delete(&user).Error
// UPDATE users SET deleted_at=? WHERE users.id = ? AND users.deleted_at IS NULL

// 2. berdasarkan id atau daftar id
err = db.Delete(&User{}, id).Error
err = db.Delete(&User{}, ids).Error
// UPDATE users SET deleted_at=? WHERE users.id IN (?,?)

// 3. berdasarkan kondisi
err = db.Where("active = ?", false).Delete(&User{}).Error
// UPDATE users SET deleted_at=? WHERE active = ?

// 4. ikut ambil data yang sudah di-soft delete
err = db.Unscoped().Find(&users).Error
// SELECT * FROM users          <- tanpa deleted_at IS NULL

// 5. hapus permanen
err = db.Unscoped().Delete(&User{}, id).Error
// DELETE FROM users WHERE users.id = ?
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ `Delete(&user)` | Menghapus data yang sudah diambil. |
| 2 ★ `Delete(&User{}, id)` | Menghapus berdasarkan id dari URL tanpa SELECT dulu. |
| 3 `Where` + `Delete` | Menghapus banyak baris sekaligus. |
| 4 `Unscoped().Find` | Halaman "sampah" atau audit. |
| 5 `Unscoped().Delete` | Hapus permanen, misalnya permintaan hapus data pribadi atau cron pembersih. |

**Rekomendasi:** pakai soft delete (`gorm.DeletedAt`) untuk data penting supaya bisa dikembalikan. Tanpa field `DeletedAt`, versi 1 sampai 3 langsung menjadi `DELETE FROM`. Delete tanpa kondisi juga ditolak dengan `WHERE conditions required`.

## Raw SQL

**Kegunaan:** query yang sulit ditulis dengan method GORM: CTE, window function, UNION, atau SQL hasil tuning.

```go
// input: minAge = umur minimal, name = nama, email = email
var views []UserView

// 1. SELECT ke struct
err := db.Raw("SELECT id, name FROM users WHERE age > ?", minAge).Scan(&views).Error

// 2. parameter bernama
err = db.Raw("SELECT id, name FROM users WHERE name = @name OR email = @email",
	sql.Named("name", name), sql.Named("email", email)).Scan(&views).Error

// 3. INSERT / UPDATE / DELETE
res := db.Exec("UPDATE users SET active = ? WHERE age < ?", false, minAge)
// res.RowsAffected = jumlah baris yang berubah
```

**Rekomendasi:** `Raw(...).Scan` untuk SELECT, `Exec` untuk perintah yang mengubah data. Raw SQL tidak menambahkan `deleted_at IS NULL` sendiri, jadi tulis kondisi itu sendiri kalau perlu. Detail di [Raw SQL](#gorm--raw-sql).

## Transaction

**Kegunaan:** beberapa query yang harus berhasil semua atau batal semua: checkout (buat order + kurangi stok), transfer saldo.

```go
// input: order = Order baru, userID = id user
// 1. callback: commit otomatis kalau return nil, rollback kalau return error atau panic
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&order).Error; err != nil {
		return err
	}
	return tx.Model(&User{}).Where("id = ?", userID).Update("age", gorm.Expr("age + ?", 1)).Error
})

// 2. manual: Commit dan Rollback ditulis sendiri
tx := db.Begin()
err = tx.Create(&order).Error
if err == nil {
	err = tx.Model(&User{}).Where("id = ?", userID).Update("age", gorm.Expr("age + ?", 1)).Error
}
if err != nil {
	tx.Rollback()
} else {
	err = tx.Commit().Error
}
```

| Versi | Pakai untuk |
| --- | --- |
| 1 ★ `db.Transaction` | Hampir semua kasus. Tidak mungkin lupa Commit atau Rollback. |
| 2 `Begin` / `Commit` | Transaksi yang dibuka dan ditutup di fungsi berbeda. Rawan lupa Rollback. |

**Rekomendasi:** `db.Transaction`. Di dalam callback, selalu pakai `tx`, bukan `db`. Query lewat `db` berjalan di luar transaksi dan tidak ikut di-rollback. Detail di [Transaction](#gorm--transaction).
