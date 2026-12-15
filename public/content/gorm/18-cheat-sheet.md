Ringkasan syntax GORM untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Arahkan kursor ke kartu (atau ketuk di HP) untuk melihat kegunaannya.** Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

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

**Input:** `user` = satu `User`, `users` = `[]User`, `n` = ukuran batch, `name`, `email` = string.

<div class="versions">

#### Satu data ★

Menyimpan satu data. Hampir semua kasus memakai ini. Setelah Create, `user.ID`, `user.CreatedAt`, dan `user.UpdatedAt` langsung terisi.

```go
err := db.Create(&user).Error
// INSERT INTO users (name,email,age,active,...)
// VALUES (...)
```

#### Banyak data sekaligus ★

Menyimpan puluhan sampai ratusan data dalam satu query. Jauh lebih cepat daripada `Create` di dalam loop.

```go
err := db.Create(&users).Error
// INSERT INTO users (...)
// VALUES (...),(...),(...)
```

#### Dipecah per batch

Untuk ribuan data (import). Satu query yang terlalu besar bisa ditolak MySQL karena batas `max_allowed_packet`, jadi datanya dikirim per `n` baris.

```go
err := db.CreateInBatches(&users, n).Error
// n = 2, 3 data:
// INSERT ... VALUES (...),(...)
// INSERT ... VALUES (...)
```

#### Hanya kolom tertentu

Hanya mengisi kolom yang disebut. Kolom lain memakai DEFAULT dari database.

```go
err := db.Select("Name", "Email").Create(&user).Error
// INSERT INTO users
// (name,email,created_at,updated_at)
// VALUES (...)
```

#### Semua kecuali kolom tertentu

Kebalikan dari `Select`: semua kolom diisi kecuali yang disebut. Juga dipakai untuk mencegah relasi ikut disimpan, misalnya `Omit("Company")`.

```go
err := db.Omit("Age").Create(&user).Error
// INSERT INTO users (name,email,active,
// company_id,created_at,updated_at,deleted_at)
// VALUES (...)
```

#### Dari map

Untuk tabel tanpa struct, misalnya tabel penghubung many-to-many. `created_at`/`updated_at` tidak terisi otomatis, ID tidak diisi balik, dan hook tidak berjalan.

```go
err := db.Model(&User{}).Create(map[string]any{
	"name":  name,
	"email": email,
}).Error
// INSERT INTO users (email,name) VALUES (...)
```

#### Ambil atau buat

Untuk data "ambil kalau ada, buat kalau belum", seperti tag atau kategori. Berjalan dalam dua query, jadi bisa membuat data ganda kalau dipanggil bersamaan.

```go
err := db.Where(User{Email: email}).
	Attrs(User{Name: name}).
	FirstOrCreate(&user).Error
// SELECT * FROM users WHERE users.email = ?
//   ORDER BY users.id LIMIT 1
// kalau tidak ketemu: INSERT INTO users ...
```

#### Upsert

Untuk sinkronisasi data: insert, atau update kalau email sudah ada. Satu query, jadi aman dipanggil bersamaan. Kolomnya harus UNIQUE. Detail di [Clause](#gorm--clause).

```go
err := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "email"}},
	DoUpdates: clause.AssignmentColumns([]string{"name", "age"}),
}).Create(&user).Error
// INSERT ... ON DUPLICATE KEY UPDATE
// name=VALUES(name),age=VALUES(age)
```

</div>

**Rekomendasi:** pakai "Satu data" atau "Banyak data sekaligus". Untuk "buat kalau belum ada" yang bisa dipanggil bersamaan, pakai upsert daripada `FirstOrCreate`.

Kalau struct punya relasi yang terisi (misalnya `user.Company.Name`), `Create` ikut menyimpan relasinya lebih dulu: `INSERT INTO companies (name) VALUES (...) ON DUPLICATE KEY UPDATE id=id`, lalu `company_id` di user diisi. Pakai `Omit("Company")` kalau tidak mau.

## Ambil satu data

**Kegunaan:** halaman detail (`GET /users/:id`), login (cari berdasarkan email), cek apakah data ada.

**Input:** `id` = id user, `email` = email yang dicari. **Hasil:** `var user User`.

<div class="versions">

#### Berdasarkan id ★

Cara paling singkat untuk mencari berdasarkan primary key.

```go
err := db.First(&user, id).Error
// SELECT * FROM users WHERE users.id = ?
//   ORDER BY users.id LIMIT 1
```

#### Dengan kondisi ★

Cari berdasarkan kolom lain. Bentuk `Where` lebih mudah dibaca saat kondisinya lebih dari satu.

```go
err := db.Where("email = ?", email).First(&user).Error
// SELECT * FROM users WHERE email = ?
//   ORDER BY users.id LIMIT 1
```

#### Kondisi langsung di First

Sama persis dengan versi `Where`, hanya lebih pendek. Cocok untuk satu kondisi saja.

```go
err := db.First(&user, "email = ?", email).Error
// SELECT * FROM users WHERE email = ?
//   ORDER BY users.id LIMIT 1
```

#### Tanpa ORDER BY

Untuk kolom UNIQUE (misalnya email): hasilnya pasti satu, jadi urutan tidak penting dan ORDER BY tidak perlu.

```go
err := db.Where("email = ?", email).Take(&user).Error
// SELECT * FROM users WHERE email = ? LIMIT 1
```

#### Data terakhir

Data dengan id terbesar, misalnya pesanan terakhir.

```go
err := db.Last(&user).Error
// SELECT * FROM users
//   ORDER BY users.id DESC LIMIT 1
```

</div>

**Rekomendasi:** `First`. Ketiganya (`First`, `Take`, `Last`) mengembalikan error `gorm.ErrRecordNotFound` kalau data tidak ada. Cek dengan `errors.Is(err, gorm.ErrRecordNotFound)` untuk membalas 404.

Hati-hati memakai ulang variabel: kalau `user.ID` sudah berisi 3, `db.First(&user)` menjadi `WHERE users.id = 3`. Pakai variabel baru (`var user User`) untuk setiap pencarian.

## Ambil banyak data dengan kondisi

**Kegunaan:** halaman daftar, pencarian, filter dari query string (`?active=true&min_age=18`).

**Input:** `minAge` = umur minimal, `name` = nama, `ids` = `[]uint`, `kw` = kata kunci. **Hasil:** `var users []User`.

<div class="versions">

#### String dengan ? ★

Bisa untuk kondisi apa pun (`>`, `<`, `BETWEEN`, fungsi SQL). Paling jelas dan paling fleksibel. Nilai selalu lewat `?`, jangan disambung dengan `+` (SQL injection).

```go
err := db.Where("age >= ? AND active = ?", minAge, true).
	Find(&users).Error
// SELECT * FROM users
//   WHERE (age >= ? AND active = ?)
```

#### Struct

Untuk pencocokan `=`. Field bernilai nol (`0`, `""`, `false`) **diabaikan**, jadi jangan dipakai untuk filter `false` atau `0`.

```go
err := db.Where(&User{Name: name, Age: 0}).Find(&users).Error
// SELECT * FROM users WHERE users.name = ?
// age = 0 hilang dari WHERE
```

#### Map

Untuk pencocokan `=` yang nilainya bisa nol. Semua key dipakai.

```go
err := db.Where(map[string]any{"name": name, "age": 0}).
	Find(&users).Error
// SELECT * FROM users
//   WHERE (users.age = ? AND users.name = ?)
```

#### IN

Untuk daftar id dari input atau dari query lain. GORM mengubah slice menjadi `(?,?,?)`.

```go
err := db.Where("id IN ?", ids).Find(&users).Error
// SELECT * FROM users WHERE id IN (?,?,?)
```

#### Daftar primary key

Versi pendek dari IN, khusus untuk primary key.

```go
err := db.Find(&users, ids).Error
// SELECT * FROM users WHERE users.id IN (?,?,?)
```

#### LIKE

Untuk pencarian teks. Tanda `%` ditaruh di nilai, bukan di string SQL.

```go
err := db.Where("name LIKE ?", "%"+kw+"%").Find(&users).Error
// SELECT * FROM users WHERE name LIKE ?
```

#### OR

Salah satu kondisi terpenuhi. GORM membungkus kondisinya dengan kurung.

```go
err := db.Where("active = ?", false).
	Or("age < ?", minAge).Find(&users).Error
// SELECT * FROM users
//   WHERE (active = ? OR age < ?)
```

#### NOT

Kebalikan dari kondisi.

```go
err := db.Not("active = ?", true).Find(&users).Error
// SELECT * FROM users WHERE NOT active = ?
```

#### Kurung: AND (... OR ...)

Kondisi gabungan. `Where` berisi `db.Where(...)` menjadi satu kurung, jadi OR tidak bercampur dengan AND di luarnya.

```go
err := db.Where("active = ?", true).
	Where(db.Where("age < ?", minAge).
		Or("name LIKE ?", "%"+kw+"%")).
	Find(&users).Error
// SELECT * FROM users WHERE active = ?
//   AND (age < ? OR name LIKE ?)
```

#### Filter opsional ★

Untuk endpoint list dengan filter dari user: `Where` hanya ditambahkan kalau inputnya diisi.

```go
q := db.Model(&User{})
if name != "" {
	q = q.Where("name = ?", name)
}
err := q.Where("age >= ?", minAge).Find(&users).Error
// SELECT * FROM users WHERE name = ? AND age >= ?
```

</div>

**Rekomendasi:** string dengan `?` untuk kondisi tetap, filter opsional untuk input dari user. `Find` tidak pernah mengembalikan `ErrRecordNotFound`; kalau tidak ada data, hasilnya slice kosong dengan `err == nil`.

## Pilih kolom (SELECT)

**Kegunaan:** response API yang hanya butuh beberapa kolom, dropdown (id + nama), daftar email untuk dikirimi notifikasi.

**Hasil:** `var users []User`, `var views []UserView`, `var emails, names []string`.

<div class="versions">

#### Sebutkan kolomnya

Untuk sesekali saja. Hasilnya tetap `User` penuh dengan field lain berisi nilai nol, jadi mudah tertukar dengan data asli.

```go
err := db.Select("id", "name").Find(&users).Error
// SELECT id,name FROM users
```

#### Struct kecil ★

Untuk response API. GORM memilih kolom otomatis dari field `UserView`, jadi kolom yang diambil jelas dari tipe datanya.

```go
err := db.Model(&User{}).Find(&views).Error
// SELECT users.id,users.name FROM users
```

#### Satu kolom ke slice ★

Kalau hanya butuh satu kolom, hasilnya langsung `[]string` atau `[]uint`.

```go
err := db.Model(&User{}).Pluck("email", &emails).Error
// SELECT email FROM users
```

#### Tanpa duplikat

Daftar nilai unik, misalnya daftar kota untuk filter.

```go
err := db.Model(&User{}).Distinct().
	Pluck("name", &names).Error
// SELECT DISTINCT name FROM users
```

</div>

**Rekomendasi:** struct kecil untuk data yang dikirim keluar, `Pluck` untuk satu kolom.

## Urutan dan pagination

**Kegunaan:** daftar terbaru di atas, halaman 1, 2, 3 di tabel admin, infinite scroll.

**Input:** `page` = nomor halaman (mulai 1), `size` = jumlah per halaman, `lastID` = id terakhir di halaman sebelumnya. **Hasil:** `var users []User`.

<div class="versions">

#### OFFSET ★

Untuk tabel admin dengan nomor halaman. Mudah, tapi makin lambat di halaman yang jauh karena database tetap membaca semua baris yang dilewati.

```go
err := db.Order("created_at DESC").Order("id DESC").
	Limit(size).Offset((page - 1) * size).
	Find(&users).Error
// page 2, size 3:
// SELECT * FROM users ORDER BY created_at DESC,id DESC
//   LIMIT 3 OFFSET 3
```

#### Keyset (cursor)

Untuk infinite scroll dan data besar. Cepat di halaman mana pun, tapi tidak bisa lompat ke halaman tertentu. Penjelasan di trik 23 [Tips & Trik SQL: Index & Performa](#tips-sql--index-performa).

```go
err := db.Where("id < ?", lastID).Order("id DESC").
	Limit(size).Find(&users).Error
// SELECT * FROM users WHERE id < ?
//   ORDER BY id DESC LIMIT 3
```

</div>

**Rekomendasi:** OFFSET untuk kebanyakan halaman admin, keyset untuk feed atau tabel jutaan baris. Selalu tambahkan kolom unik (`id`) di akhir ORDER BY supaya urutan tidak berubah antar halaman.

## Count, Group, dan agregasi

**Kegunaan:** total data untuk pagination, jumlah user per perusahaan, laporan.

**Input:** `minAge` = umur minimal. **Hasil:** `var total int64`, `var totals []CompanyTotal`.

<div class="versions">

#### Hitung baris ★

Jumlah baris yang cocok dengan kondisi, misalnya total untuk pagination.

```go
err := db.Model(&User{}).Where("age >= ?", minAge).
	Count(&total).Error
// SELECT count(*) FROM users WHERE age >= ?
```

#### GROUP BY ke struct ★

Untuk SUM, AVG, COUNT per kelompok. Nama field struct harus sama dengan alias (`total` → `Total`). Detail di [Aggregation](#gorm--aggregation).

```go
err := db.Model(&User{}).
	Select("company_id, COUNT(*) AS total").
	Group("company_id").
	Having("COUNT(*) > ?", 0).
	Scan(&totals).Error
// SELECT company_id, COUNT(*) AS total FROM users
//   GROUP BY company_id HAVING COUNT(*) > ?
```

</div>

**Rekomendasi:** `Count` untuk jumlah baris, `Select(...)` + `Scan` ke struct untuk agregasi lain.

## Ambil data relasi

**Kegunaan:** daftar user beserta nama perusahaannya, detail user beserta pesanannya.

**Input:** `minTotal` = total pesanan minimal, `companyName` = nama perusahaan. **Hasil:** `var users []User`.

<div class="versions">

#### Preload ★

Untuk relasi has-many (`Orders`) dan many-to-many. GORM menjalankan satu query tambahan per relasi, bukan per baris.

```go
err := db.Preload("Company").Find(&users).Error
// SELECT * FROM users
// SELECT * FROM companies
//   WHERE companies.id IN (...)
```

#### Preload dengan kondisi

Hanya mengambil sebagian relasi. Usernya tetap diambil semua.

```go
err := db.Preload("Orders", "total > ?", minTotal).
	Find(&users).Error
// SELECT * FROM users
// SELECT * FROM orders
//   WHERE orders.user_id IN (...) AND total > ?
```

#### Joins ★

Untuk relasi belongs-to/has-one, terutama kalau perlu filter atau sort berdasarkan kolom relasi. Satu query dengan LEFT JOIN, dan `user.Company` ikut terisi.

```go
err := db.Joins("Company").
	Where("Company.name = ?", companyName).
	Find(&users).Error
// SELECT users.id,..., Company.id AS Company__id, ...
// FROM users LEFT JOIN companies Company
//   ON users.company_id = Company.id
// WHERE Company.name = ?
```

#### InnerJoins

Seperti `Joins`, tapi user yang tidak punya perusahaan dibuang.

```go
err := db.InnerJoins("Company").Find(&users).Error
// ... FROM users INNER JOIN companies Company
//   ON users.company_id = Company.id
```

#### JOIN manual

Filter berdasarkan tabel lain tanpa butuh datanya. `user.Company` tidak diisi.

```go
err := db.Joins("JOIN companies ON companies.id = users.company_id").
	Where("companies.name = ?", companyName).
	Find(&users).Error
// SELECT users.id,... FROM users
//   JOIN companies ON companies.id = users.company_id
//   WHERE companies.name = ?
```

</div>

**Rekomendasi:** `Joins` untuk relasi tunggal (Company), `Preload` untuk relasi banyak (Orders). Detail di [Preload & Joins](#gorm--preload-joins).

## Update

**Kegunaan:** edit profil, ganti status pesanan, kurangi stok, aktifkan banyak akun sekaligus.

**Input:** `user` = `User` yang sudah diambil (ID terisi), `id` = id user, `name` = nama baru, `age` = umur baru.

<div class="versions">

#### Save: semua kolom

Menyimpan **semua** kolom, termasuk yang tidak diubah. Kolom yang kosong ikut tertimpa nilai nol, jadi hanya aman kalau struct baru saja diambil dari database. Kalau `user.ID = 0`, `Save` menjadi INSERT.

```go
user.Age = age
err := db.Save(&user).Error
// UPDATE users SET name=?,email=?,age=?,active=?,
// company_id=?,created_at=?,updated_at=?,
// deleted_at=? WHERE id = ?
```

#### Satu kolom ★

Mengubah satu kolom. `updated_at` ikut diperbarui.

```go
err := db.Model(&user).Update("name", name).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?
```

#### Beberapa kolom dari struct

Untuk patch dari input. Field bernilai nol (`0`, `""`, `false`) **diabaikan**, jadi tidak bisa mengubah kolom menjadi nol.

```go
err := db.Model(&user).
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?
// age tidak diubah
```

#### Beberapa kolom dari map ★

Untuk patch yang nilainya bisa nol (`active: false`). Semua key disimpan.

```go
err := db.Model(&user).
	Updates(map[string]any{"name": name, "age": 0}).Error
// UPDATE users SET age=?,name=?,updated_at=?
//   WHERE id = ?
```

#### Struct + Select

Tetap memakai struct, tapi hanya kolom yang disebut yang disimpan, termasuk yang bernilai nol.

```go
err := db.Model(&user).Select("name", "age").
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,age=?,updated_at=?
//   WHERE id = ?
```

#### Berdasarkan kondisi ★

Update banyak baris, atau update by id tanpa SELECT dulu.

```go
err := db.Model(&User{}).Where("id = ?", id).
	Update("name", name).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?
```

#### Hitung di database ★

Untuk counter, saldo, dan stok. Aman dari race condition karena nilainya dihitung oleh database, bukan di Go.

```go
err := db.Model(&user).
	Update("age", gorm.Expr("age + ?", 1)).Error
// UPDATE users SET age=age + 1,updated_at=?
//   WHERE id = ?
```

#### Tanpa updated_at

Update internal yang tidak boleh mengubah `updated_at`, misalnya hitungan view. Hook juga tidak berjalan.

```go
err := db.Model(&user).UpdateColumn("age", age).Error
// UPDATE users SET age=? WHERE id = ?
```

</div>

**Rekomendasi:** `Updates(map)` atau `Update` untuk edit dari API, `gorm.Expr` untuk angka yang bertambah/berkurang. Hindari `Save` kecuali struct-nya baru saja diambil dari database. Update tanpa `Where` dan tanpa primary key ditolak dengan error `WHERE conditions required` (`gorm.ErrMissingWhereClause`). Detail di [Update & Delete](#gorm--update-delete).

## Delete

**Kegunaan:** hapus akun, hapus item keranjang, bersihkan data lama.

**Input:** `user` = `User` dengan ID terisi, `id` = id user, `ids` = `[]uint`. **Hasil:** `var users []User`.

<div class="versions">

#### Hapus data yang sudah diambil ★

Karena model punya `DeletedAt`, ini soft delete: baris tidak hilang, hanya `deleted_at` yang diisi.

```go
err := db.Delete(&user).Error
// UPDATE users SET deleted_at=?
//   WHERE users.id = ? AND users.deleted_at IS NULL
```

#### Berdasarkan id ★

Menghapus berdasarkan id dari URL tanpa SELECT dulu. Bisa juga dengan daftar id.

```go
err := db.Delete(&User{}, id).Error
// UPDATE users SET deleted_at=? WHERE users.id = ?
err = db.Delete(&User{}, ids).Error
// ... WHERE users.id IN (?,?)
```

#### Berdasarkan kondisi

Menghapus banyak baris sekaligus.

```go
err := db.Where("active = ?", false).Delete(&User{}).Error
// UPDATE users SET deleted_at=? WHERE active = ?
```

#### Ikut ambil yang sudah dihapus

Untuk halaman "sampah" atau audit. `Unscoped` menghilangkan `deleted_at IS NULL`.

```go
err := db.Unscoped().Find(&users).Error
// SELECT * FROM users
```

#### Hapus permanen

Benar-benar menghapus baris, misalnya permintaan hapus data pribadi atau cron pembersih.

```go
err := db.Unscoped().Delete(&User{}, id).Error
// DELETE FROM users WHERE users.id = ?
```

</div>

**Rekomendasi:** pakai soft delete (`gorm.DeletedAt`) untuk data penting supaya bisa dikembalikan. Tanpa field `DeletedAt`, tiga versi pertama langsung menjadi `DELETE FROM`. Delete tanpa kondisi juga ditolak dengan `WHERE conditions required`.

## Raw SQL

**Kegunaan:** query yang sulit ditulis dengan method GORM: CTE, window function, UNION, atau SQL hasil tuning.

**Input:** `minAge` = umur minimal, `name` = nama, `email` = email. **Hasil:** `var views []UserView`.

<div class="versions">

#### SELECT ke struct ★

Query SELECT bebas, hasilnya di-scan ke struct.

```go
err := db.Raw("SELECT id, name FROM users WHERE age > ?",
	minAge).Scan(&views).Error
```

#### Parameter bernama

Untuk query panjang dengan nilai yang dipakai lebih dari sekali. Lebih mudah dibaca daripada banyak `?`.

```go
err := db.Raw("SELECT id, name FROM users WHERE name = @name OR email = @email",
	sql.Named("name", name), sql.Named("email", email)).
	Scan(&views).Error
```

#### INSERT / UPDATE / DELETE ★

Untuk perintah yang mengubah data. `res.RowsAffected` berisi jumlah baris yang berubah.

```go
res := db.Exec("UPDATE users SET active = ? WHERE age < ?",
	false, minAge)
```

</div>

**Rekomendasi:** `Raw(...).Scan` untuk SELECT, `Exec` untuk perintah yang mengubah data. Raw SQL tidak menambahkan `deleted_at IS NULL` sendiri, jadi tulis kondisi itu sendiri kalau perlu. Detail di [Raw SQL](#gorm--raw-sql).

## Transaction

**Kegunaan:** beberapa query yang harus berhasil semua atau batal semua: checkout (buat order + kurangi stok), transfer saldo.

**Input:** `order` = `Order` baru, `userID` = id user.

<div class="versions">

#### Callback ★

Commit otomatis kalau fungsi mengembalikan `nil`, rollback kalau mengembalikan error atau panic. Tidak mungkin lupa Commit atau Rollback. Di dalamnya selalu pakai `tx`, bukan `db`.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&order).Error; err != nil {
		return err
	}
	return tx.Model(&User{}).Where("id = ?", userID).
		Update("age", gorm.Expr("age + ?", 1)).Error
})
```

#### Manual

Commit dan Rollback ditulis sendiri. Hanya perlu kalau transaksi dibuka dan ditutup di fungsi yang berbeda. Rawan lupa Rollback.

```go
tx := db.Begin()
err := tx.Create(&order).Error
if err == nil {
	err = tx.Model(&User{}).Where("id = ?", userID).
		Update("age", gorm.Expr("age + ?", 1)).Error
}
if err != nil {
	tx.Rollback()
} else {
	err = tx.Commit().Error
}
```

</div>

**Rekomendasi:** `db.Transaction`. Query lewat `db` (bukan `tx`) berjalan di luar transaksi dan tidak ikut di-rollback. Detail di [Transaction](#gorm--transaction).
