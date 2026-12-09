GORM dibuat supaya kode Go kita **tidak tergantung database**. Hampir semua kode di bab-bab sebelumnya (`Create`, `Where`, `First`, `Preload`, `Transaction`, dan seterusnya) bisa dipakai apa adanya di MySQL maupun PostgreSQL.

Yang berbeda hanya beberapa bagian "di pinggir". Bab ini membahas bagian-bagian itu satu per satu, supaya kalau suatu saat pindah database, kita tahu apa saja yang perlu dicek.

Semua SQL di bab ini adalah hasil asli dari GORM v1.31.2, driver `gorm.io/driver/mysql` v1.6.0 dan `gorm.io/driver/postgres` v1.6.3, dibuat dengan mode **DryRun** (GORM hanya membuat SQL, tidak menjalankannya). Cara mencobanya sendiri ada di akhir bab.

## Ringkasan cepat

| Bagian | Sama atau beda? | Yang perlu dilakukan |
| --- | --- | --- |
| Method GORM (`Create`, `Where`, `First`, `Update`, `Preload`, `Transaction`, ...) | sama | tidak ada |
| Tanda `?` di `Where("email = ?", ...)` | sama | tetap tulis `?`, driver yang mengubahnya |
| Kutip nama tabel/kolom yang dibuat GORM | otomatis disesuaikan | tidak ada |
| Import driver dan format DSN | **beda** | ganti driver dan DSN |
| SQL yang kita tulis sendiri di dalam string | **beda** | tulis sesuai database, atau pakai yang standar |
| Upsert (`clause.OnConflict`) | perilakunya **beda** | lihat bagian Upsert |
| `clause.Returning` | **beda** | MySQL mengabaikannya |
| Tipe kolom hasil `AutoMigrate` | **beda** | cek tag `size` dan `type` |
| Kode error database | **beda** | nyalakan `TranslateError` |
| Perilaku database (huruf besar/kecil, transaksi) | **beda** | tes ulang query yang terpengaruh |

## 1. Driver dan DSN

Ini satu-satunya bagian yang **pasti** berubah. Setiap database punya package driver sendiri dan format DSN (alamat koneksi) sendiri.

```bash
go get gorm.io/driver/mysql      # untuk MySQL
go get gorm.io/driver/postgres   # untuk PostgreSQL
```

```go
// MySQL
import "gorm.io/driver/mysql"

dsn := "root:PASSWORD@tcp(127.0.0.1:3306)/belajar?charset=utf8mb4&parseTime=True&loc=Local"
db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{})

// PostgreSQL
import "gorm.io/driver/postgres"

dsn := "host=127.0.0.1 user=postgres password=PASSWORD dbname=belajar port=5432 sslmode=disable TimeZone=Asia/Jakarta"
db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
```

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Bentuk DSN | `user:pass@tcp(host:port)/db?param=nilai` | `key=value` dipisah spasi (atau `postgres://user:pass@host:port/db`) |
| Port bawaan | `3306` | `5432` |
| Supaya kolom waktu dibaca jadi `time.Time` | wajib `parseTime=True` | otomatis |
| Zona waktu | `loc=Local` | `TimeZone=Asia/Jakarta` |
| SSL | tidak perlu ditulis untuk lokal | lokal biasanya `sslmode=disable` |

Kalau aplikasi perlu bisa jalan di dua database, pilih driver-nya dari config:

```go
func OpenConnection(driver, dsn string) (*gorm.DB, error) {
	var dialector gorm.Dialector
	switch driver {
	case "mysql":
		dialector = mysql.Open(dsn)
	case "postgres":
		dialector = postgres.Open(dsn)
	default:
		return nil, fmt.Errorf("driver tidak dikenal: %s", driver)
	}

	return gorm.Open(dialector, &gorm.Config{
		TranslateError: true, // error duplicate dll. jadi sama di kedua database
	})
}
```

Bagian kode lain (repository, service) tidak perlu tahu database apa yang dipakai.

## 2. SQL yang dibuat GORM: otomatis disesuaikan

Untuk query yang **dibuat oleh GORM**, kita tidak perlu memikirkan perbedaannya. Kode Go-nya sama persis:

```go
db.Where("email = ?", "jason@mail.com").First(&user)
db.Create(&User{Name: "Jason", Email: "jason@mail.com"})
```

SQL yang dihasilkan:

```text
MySQL:
SELECT * FROM `users` WHERE email = ? ORDER BY `users`.`id` LIMIT ?
INSERT INTO `users` (`name`,`email`,`bio`,`balance`,`created_at`) VALUES (?,?,?,?,?)

PostgreSQL:
SELECT * FROM "users" WHERE email = $1 ORDER BY "users"."id" LIMIT $2
INSERT INTO "users" ("name","email","bio","balance","created_at") VALUES ($1,$2,$3,$4,$5) RETURNING "id"
```

Yang disesuaikan otomatis:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Tempat nilai (placeholder) | `?` | `$1`, `$2`, ... (kita tetap menulis `?`, driver yang mengubah) |
| Kutip nama tabel/kolom | `` `users` `` (backtick) | `"users"` (tanda kutip dua) |
| Mengambil ID setelah insert | lewat fitur "last insert id" MySQL | lewat `RETURNING "id"` |

Hasil akhirnya sama: setelah `db.Create(&user)`, `user.ID` sudah terisi di kedua database.

## 3. SQL yang kita tulis sendiri: tidak diterjemahkan

Ini sumber masalah paling sering. GORM **tidak membaca isi string** yang kita tulis. Apa pun yang ada di dalam tanda kutip dikirim apa adanya ke database. Ini berlaku di:

- `db.Raw("...")` dan `db.Exec("...")`
- `Where("...")`, `Select("...")`, `Order("...")`, `Group("...")`, `Having("...")`, `Joins("...")`
- `gorm.Expr("...")`

Contoh perbedaan yang sering ditemui:

| Kebutuhan | MySQL | PostgreSQL | Bisa dipakai di keduanya |
| --- | --- | --- | --- |
| ganti NULL dengan nilai lain | `IFNULL(x, 0)` | `COALESCE(x, 0)` | `COALESCE(x, 0)` |
| format tanggal | `DATE_FORMAT(created_at, '%Y-%m')` | `to_char(created_at, 'YYYY-MM')` | tidak ada, format di Go saja |
| gabung teks | `CONCAT(a, ' ', b)` | `CONCAT(a, ' ', b)` atau `a \|\| ' ' \|\| b` | `CONCAT(a, ' ', b)` |
| cari teks tanpa beda huruf besar/kecil | `LIKE` (biasanya sudah tidak beda) | `ILIKE` | `LOWER(name) LIKE LOWER(?)` |
| kutip nama kolom | `` `order` `` | `"order"` | hindari, pakai `clause` (lihat di bawah) |
| ambil isi JSON | `JSON_EXTRACT(data, '$.city')` | `data->>'city'` | `datatypes.JSONQuery` (bagian 7) |

**Tips:** kalau ingin kodenya bisa jalan di dua database, pakai fungsi SQL standar (`COALESCE`, `CASE`, `LOWER`, `CONCAT`), dan kerjakan format tanggal atau teks di Go.

### Jebakan: kutip nama kolom yang ditulis sendiri

Kolom bernama `order` adalah kata khusus di SQL, jadi harus dikutip. Kalau kutipnya ditulis sendiri di string, hasilnya cuma cocok untuk satu database:

```go
db.Order(`"order" DESC`).Find(&users)
```

```text
MySQL:      SELECT * FROM `users` ORDER BY "order" DESC
PostgreSQL: SELECT * FROM "users" ORDER BY "order" DESC
```

Di PostgreSQL ini benar. Di MySQL, `"order"` dibaca sebagai **teks biasa**, bukan nama kolom. Query-nya tidak error, tapi hasilnya **tidak terurut** sama sekali. Error yang tidak kelihatan seperti ini paling susah dicari.

Solusinya: biarkan GORM yang menulis kutipnya, lewat `clause.OrderByColumn`:

```go
db.Order(clause.OrderByColumn{Column: clause.Column{Name: "order"}, Desc: true}).Find(&users)
```

```text
MySQL:      SELECT * FROM `users` ORDER BY `order` DESC
PostgreSQL: SELECT * FROM "users" ORDER BY "order" DESC
```

## 4. Upsert (`clause.OnConflict`)

Upsert artinya "insert, tapi kalau datanya sudah ada, update saja". Kode GORM-nya sama:

```go
db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "email"}},       // kalau email bentrok...
	DoUpdates: clause.AssignmentColumns([]string{"name"}), // ...update kolom name
}).Create(&user)
```

SQL yang dihasilkan:

```text
MySQL:
INSERT INTO `users` (...) VALUES (?,?,?,?,?) ON DUPLICATE KEY UPDATE `name`=VALUES(`name`)

PostgreSQL:
INSERT INTO "users" (...) VALUES ($1,$2,$3,$4,$5) ON CONFLICT ("email") DO UPDATE SET "name"="excluded"."name" RETURNING "id"
```

Perbedaannya:

- **MySQL mengabaikan `Columns`.** Di SQL MySQL tidak ada kata `email` sama sekali. Update terjadi kalau bentrok di unique key **mana saja** (primary key, email, username, dll.).
- **PostgreSQL memakai `Columns`.** Update hanya terjadi kalau yang bentrok adalah `email`. Kolom itu juga **wajib** punya unique index atau unique constraint. Kalau tidak, PostgreSQL menolak query-nya.

`DoNothing: true` (abaikan kalau sudah ada) juga berbeda bentuknya:

```text
MySQL:      ... ON DUPLICATE KEY UPDATE `id`=`id`
PostgreSQL: ... ON CONFLICT DO NOTHING RETURNING "id"
```

MySQL tidak punya "do nothing", jadi GORM memakai trik mengisi `id` dengan nilainya sendiri.

## 5. `clause.Returning`: diabaikan di MySQL

`RETURNING` dipakai supaya database langsung mengembalikan data terbaru setelah `UPDATE`, misalnya saldo setelah dikurangi:

```go
var user User
db.Model(&user).Clauses(clause.Returning{}).
	Where("id = ?", 1).
	Update("balance", gorm.Expr("balance - ?", 10))
```

```text
MySQL:      UPDATE `users` SET `balance`=balance - ? WHERE id = ?
PostgreSQL: UPDATE "users" SET "balance"=balance - $1 WHERE id = $2 RETURNING *
```

MySQL tidak punya `RETURNING`, jadi GORM **diam-diam membuangnya**. Tidak ada error, tapi `user` tidak terisi saldo terbaru. Di MySQL, ambil ulang datanya dengan `First` setelah update (di dalam transaksi kalau perlu).

## 6. Tipe kolom hasil `AutoMigrate`

Kalau kita tidak menulis `type:` di tag, GORM yang memilih tipe kolomnya, dan pilihannya berbeda di setiap database. Hasil untuk struct berikut:

```go
type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:191;uniqueIndex"`
	Bio       string
	Active    bool
	Balance   float64
	Order     int
	CreatedAt time.Time
}
```

| Field Go | MySQL | PostgreSQL |
| --- | --- | --- |
| `ID uint` | `bigint unsigned AUTO_INCREMENT` | `bigserial` |
| `Name string` + `size:100` | `varchar(100)` | `varchar(100)` |
| `Bio string` (tanpa `size`) | `longtext` | `text` |
| `Active bool` | `boolean` (di MySQL sama dengan `tinyint(1)`) | `boolean` |
| `Balance float64` | `double` | `decimal` |
| `Order int` | `bigint` | `bigint` |
| `CreatedAt time.Time` | `datetime(3) NULL` | `timestamptz` |

Yang perlu diperhatikan:

- **`string` tanpa `size` jadi `longtext` di MySQL.** MySQL tidak bisa membuat index biasa di kolom `longtext`. Jadi kolom `string` yang diberi `index` atau `uniqueIndex` **wajib** diberi `size`, misalnya `size:191`, supaya jadi `varchar`. Di PostgreSQL, `text` bisa di-index tanpa masalah. Supaya aman di keduanya, selalu beri `size` untuk kolom yang di-index.
- **Uang jangan pakai `float64`.** Di MySQL jadi `double` yang bisa membulatkan angka. Untuk uang, tulis jelas: `gorm:"type:decimal(15,2)"`, yang sama di kedua database.
- **Tag `type:` spesifik database.** `type:enum('a','b')` dan `type:datetime` hanya ada di MySQL. `type:jsonb` dan `type:uuid` hanya ada di PostgreSQL. Kalau ingin bisa dipakai di keduanya, pakai tipe yang ada di dua-duanya (`varchar(n)`, `text`, `decimal(p,s)`, `bigint`, `boolean`).

## 7. Kolom JSON

Tipe kolom JSON berbeda: `json` di MySQL, `jsonb` di PostgreSQL. Package `gorm.io/datatypes` menyesuaikannya otomatis:

```go
import "gorm.io/datatypes"

type Product struct {
	ID         uint
	Name       string
	Attributes datatypes.JSON // MySQL: JSON, PostgreSQL: JSONB
}

db.Where(datatypes.JSONQuery("attributes").Equals("Jakarta", "city")).Find(&products)
```

```text
MySQL:      SELECT * FROM `products` WHERE JSON_EXTRACT(`attributes`,?) = ?               [$.city Jakarta]
PostgreSQL: SELECT * FROM "products" WHERE json_extract_path_text("attributes"::json,$1) = $2   [city Jakarta]
```

Kode Go-nya sama, SQL-nya disesuaikan. Bandingkan dengan menulis `Where("attributes->>'city' = ?", ...)` sendiri, yang hanya jalan di PostgreSQL.

## 8. Error dari database

Setiap database punya kode error sendiri. Contohnya email kembar (duplicate key):

| | MySQL | PostgreSQL |
| --- | --- | --- |
| duplicate key | error nomor `1062` | kode `23505` |
| foreign key tidak ditemukan | error nomor `1452` | kode `23503` |

Kalau mengecek kode ini langsung, kodenya harus berbeda untuk setiap database. Dengan `TranslateError: true`, keduanya diubah jadi error GORM yang sama:

```go
db, err := gorm.Open(dialector, &gorm.Config{TranslateError: true})

err := db.Create(&user).Error
if errors.Is(err, gorm.ErrDuplicatedKey) {
	// email sudah terdaftar (MySQL maupun PostgreSQL)
}
if errors.Is(err, gorm.ErrForeignKeyViolated) {
	// data relasinya tidak ada
}
```

Hasil tes `TranslateError`:

| Database | Kode error | Diterjemahkan jadi | Hasil tes |
| --- | --- | --- | --- |
| MySQL | 1062 | `gorm.ErrDuplicatedKey` | ✓ |
| PostgreSQL | 23505 | `gorm.ErrDuplicatedKey` | ✓ |
| MySQL | 1452 | `gorm.ErrForeignKeyViolated` | ✓ |
| PostgreSQL | 23503 | `gorm.ErrForeignKeyViolated` | ✓ |

## 9. Kode sama, hasil bisa beda

Bagian ini bukan soal GORM, tapi soal sifat database-nya. Kode GORM-nya sama persis, tapi hasilnya bisa berbeda. Penjelasan lengkapnya ada di materi MySQL dan PostgreSQL.

| Kasus | MySQL | PostgreSQL |
| --- | --- | --- |
| `Where("name LIKE ?", "jason%")` | biasanya **tidak** membedakan huruf besar/kecil (`Jason` ikut ketemu) | **membedakan** (`Jason` tidak ketemu). Pakai `ILIKE` atau `LOWER(...)` |
| Satu query gagal di dalam `db.Transaction` lalu errornya diabaikan | query berikutnya tetap jalan | **semua** query berikutnya ditolak: `current transaction is aborted` |
| Isolation level bawaan transaksi | `REPEATABLE READ` | `READ COMMITTED` |
| `Order("score DESC")` kalau ada `NULL` | `NULL` di paling bawah | `NULL` di paling atas |

Contoh kasus pertama dan cara amannya:

```go
db.Where("name LIKE ?", "jason%").Find(&users)        // MySQL: Jason ikut. PostgreSQL: tidak
db.Where("name ILIKE ?", "jason%").Find(&users)       // hanya PostgreSQL: abaikan besar/kecil
db.Where("LOWER(name) LIKE ?", "jason%").Find(&users) // jalan sama di kedua database
```

Contoh kasus kedua, yang paling sering bikin bingung saat pindah ke PostgreSQL:

```go
db.Transaction(func(tx *gorm.DB) error {
	tx.Create(&Category{Name: "Makanan"}) // misalnya gagal: duplicate, error-nya tidak dicek
	tx.Create(&Category{Name: "Minuman"}) // MySQL: berhasil. PostgreSQL: ditolak
	return nil
})
```

Aturan amannya sama untuk kedua database: **selalu cek error setiap query di dalam transaksi**, dan langsung `return err` kalau gagal.

## 10. Jebakan: satu `gorm.Config` untuk dua koneksi

Kalau aplikasi membuka koneksi ke MySQL **dan** PostgreSQL sekaligus, jangan memakai satu variabel `*gorm.Config` untuk keduanya:

```go
cfg := &gorm.Config{}
mysqlDB, _ := gorm.Open(mysql.Open(dsnMySQL), cfg)
pgDB, _ := gorm.Open(postgres.Open(dsnPG), cfg) // SALAH: cfg dipakai lagi
```

`gorm.Open` menyimpan driver-nya di dalam config itu. Saat dipakai untuk koneksi kedua, koneksi pertama ikut "berubah". Dalam tes, `mysqlDB` jadi membuat SQL bergaya PostgreSQL (`"products"`, `$1`). Buat config baru untuk setiap koneksi:

```go
mysqlDB, _ := gorm.Open(mysql.Open(dsnMySQL), &gorm.Config{})
pgDB, _ := gorm.Open(postgres.Open(dsnPG), &gorm.Config{})
```

## Checklist pindah dari MySQL ke PostgreSQL

1. Ganti driver (`gorm.io/driver/postgres`) dan DSN.
2. Cari semua string SQL buatan sendiri: `Raw`, `Exec`, `Where("...")`, `Select("...")`, `Order("...")`, `Group("...")`, `Joins("...")`, `gorm.Expr`. Ganti fungsi khusus MySQL (`IFNULL`, `DATE_FORMAT`, backtick, `JSON_EXTRACT`).
3. Cek tag `type:` di struct. Ganti tipe khusus MySQL (`enum`, `datetime`, `json`).
4. Cek semua `clause.OnConflict`: pastikan kolom di `Columns` punya unique index.
5. Nyalakan `TranslateError: true` dan pakai `errors.Is(err, gorm.ErrDuplicatedKey)`, bukan cek angka error MySQL.
6. Tes ulang pencarian teks (`LIKE`), pengurutan yang ada `NULL`, dan transaksi yang mungkin mengabaikan error.

## Mencoba sendiri dengan DryRun

Program ini menampilkan SQL untuk kedua database **tanpa** perlu MySQL atau PostgreSQL yang menyala:

```go
package main

import (
	"fmt"
	"time"

	"gorm.io/driver/mysql"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/clause"
)

type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:191;uniqueIndex"`
	Bio       string
	Balance   float64
	CreatedAt time.Time
}

// DryRun: GORM hanya membuat SQL, tidak menjalankannya.
// Port 1 sengaja dipakai supaya tidak pernah konek ke database sungguhan.
func dryRun(d gorm.Dialector) *gorm.DB {
	db, err := gorm.Open(d, &gorm.Config{
		DryRun:                 true,
		DisableAutomaticPing:   true,
		SkipDefaultTransaction: true, // tanpa ini, Create/Update tetap mencoba konek untuk BEGIN
	})
	if err != nil {
		panic(err)
	}
	return db
}

func main() {
	dbs := []struct {
		name string
		db   *gorm.DB
	}{
		{"mysql", dryRun(mysql.New(mysql.Config{DSN: "u:p@tcp(127.0.0.1:1)/db", SkipInitializeWithVersion: true}))},
		{"postgres", dryRun(postgres.Open("host=127.0.0.1 port=1 user=u dbname=db sslmode=disable"))},
	}

	for _, x := range dbs {
		var user User
		fmt.Println("=====", x.name)

		stmt := x.db.Where("email = ?", "jason@mail.com").First(&user).Statement
		fmt.Println(stmt.SQL.String())

		stmt = x.db.Create(&User{Name: "Jason", Email: "jason@mail.com"}).Statement
		fmt.Println(stmt.SQL.String())

		stmt = x.db.Clauses(clause.OnConflict{
			Columns:   []clause.Column{{Name: "email"}},
			DoUpdates: clause.AssignmentColumns([]string{"name"}),
		}).Create(&User{Name: "Jason", Email: "jason@mail.com"}).Statement
		fmt.Println(stmt.SQL.String())
	}
}
```

```text
===== mysql
SELECT * FROM `users` WHERE email = ? ORDER BY `users`.`id` LIMIT ?
INSERT INTO `users` (`name`,`email`,`bio`,`balance`,`created_at`) VALUES (?,?,?,?,?)
INSERT INTO `users` (`name`,`email`,`bio`,`balance`,`created_at`) VALUES (?,?,?,?,?) ON DUPLICATE KEY UPDATE `name`=VALUES(`name`)
===== postgres
SELECT * FROM "users" WHERE email = $1 ORDER BY "users"."id" LIMIT $2
INSERT INTO "users" ("name","email","bio","balance","created_at") VALUES ($1,$2,$3,$4,$5) RETURNING "id"
INSERT INTO "users" ("name","email","bio","balance","created_at") VALUES ($1,$2,$3,$4,$5) ON CONFLICT ("email") DO UPDATE SET "name"="excluded"."name" RETURNING "id"
```

**Jebakan DryRun:** tanpa `SkipDefaultTransaction: true`, `Create` dan `Update` tetap mencoba konek ke database untuk membuka transaksi, walaupun `DryRun` aktif. Dengan DSN yang mengarah ke database sungguhan, program ini bisa ikut konek.

**Gampangnya:** kode GORM hampir 100% sama. Yang berubah saat pindah database: **driver + DSN**, **SQL yang ditulis sendiri di dalam string**, **tag `type:`**, dan perilaku **upsert/returning**. Nyalakan `TranslateError`, lalu tes ulang query yang hasilnya tergantung huruf besar/kecil, `NULL`, atau transaksi.
