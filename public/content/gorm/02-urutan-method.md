**Intinya:** setiap perintah GORM dibaca dari kiri ke kanan: **pasang syarat dulu, jalankan aksi terakhir**. Syarat hanya bisa dipasang selama yang kamu pegang masih bertipe `*gorm.DB`.

```text
Baris atas    db / tx ──► Model / Table ──► syarat (Where, Joins, Preload, Order, Limit …) ──► aksi (Find, First, Create, Delete …)

Baris tengah  db.Migrator()        db.DB()               … syarat ──► Association("X")     … syarat ──► Rows() / Row()
                   │                   │                                   │                                 │
Baris bawah   AutoMigrate,         Ping, Close,          Find, Append, Replace,            Next, Scan
              CreateTable,         SetMaxOpenConns …     Delete, Clear, Count
              HasTable …
```

Baris atas adalah alur biasa: `db`, lalu `Model`, lalu syarat sebanyak yang dibutuhkan, dan terakhir satu aksi. Baris tengah adalah **pindah tipe**. `Migrator()` dan `DB()` dipanggil langsung dari `db`, sedangkan `Association(...)` dan `Rows()` dipanggil setelah syarat. Setelah pindah tipe, yang kamu pegang bukan `*gorm.DB` lagi, jadi yang bisa dipanggil hanya aksi milik tipe itu (baris paling bawah). Syarat seperti `Where` tidak bisa dipasang.

```anim
{
  "title": "Dari db ke mana saja: alur biasa, atau pindah tipe",
  "layout": "graph",
  "nodes": [
    {"id": "db", "label": "`db` / `tx`", "sub": "`*gorm.DB`"},
    {"id": "mig", "label": "`Migrator()`"},
    {"id": "sql", "label": "`DB()`"},
    {"id": "model", "label": "`Model` / `Table`"},
    {"id": "migA", "label": "AutoMigrate, CreateTable, HasTable …", "kind": "end"},
    {"id": "sqlA", "label": "Ping, Close, SetMaxOpenConns …", "kind": "end"},
    {"id": "cond", "label": "syarat", "sub": "Where, Joins, Preload, Order, Limit …"},
    {"id": "act", "label": "aksi", "sub": "Find, First, Create, Delete …", "kind": "end"},
    {"id": "assoc", "label": "`Association(\"X\")`"},
    {"id": "rows", "label": "`Rows()` / `Row()`"},
    {"id": "assocA", "label": "Find, Append, Replace, Delete, Clear, Count", "kind": "end"},
    {"id": "rowsA", "label": "Next, Scan", "kind": "end"}
  ],
  "edges": [
    {"from": "db", "to": "mig"},
    {"from": "db", "to": "sql"},
    {"from": "db", "to": "model"},
    {"from": "mig", "to": "migA"},
    {"from": "sql", "to": "sqlA"},
    {"from": "model", "to": "cond"},
    {"from": "cond", "to": "act"},
    {"from": "cond", "to": "assoc"},
    {"from": "cond", "to": "rows"},
    {"from": "assoc", "to": "assocA"},
    {"from": "rows", "to": "rowsA"}
  ],
  "steps": [
    {"nodes": ["db", "model", "cond"], "edges": ["db>model", "model>cond"], "token": {"edge": "model>cond", "label": "*gorm.DB"}, "text": "Alur biasa: `db`, lalu `Model`, lalu syarat sebanyak yang dibutuhkan."},
    {"nodes": ["act"], "edges": ["cond>act"], "token": {"edge": "cond>act", "label": "SQL"}, "text": "Terakhir satu aksi, misalnya `Find`: SQL dijalankan, selesai."},
    {"nodes": ["mig", "sql", "migA", "sqlA"], "edges": ["db>mig", "db>sql", "mig>migA", "sql>sqlA"], "text": "Pindah tipe langsung dari `db`: `Migrator()` dan `DB()`, tanpa Model atau syarat."},
    {"nodes": ["assoc", "rows"], "edges": ["cond>assoc", "cond>rows"], "text": "Pindah tipe setelah syarat: `Association(...)` dan `Rows()`."},
    {"nodes": ["assocA", "rowsA", "migA", "sqlA"], "edges": ["assoc>assocA", "rows>rowsA"], "text": "Setelah pindah tipe, yang dipegang bukan `*gorm.DB` lagi: hanya aksi milik tipe itu yang bisa dipanggil, dan `Where` tidak bisa dipasang."}
  ]
}
```

## Urutan lengkap

1. **`db` atau `tx`**: titik awal, bertipe `*gorm.DB`.
2. **`Model(&User{})` atau `Table("users")`**: memilih tabel. Biasakan ditaruh **paling depan** supaya langsung terlihat tabel mana yang dipakai. Boleh dilewati kalau GORM bisa menebak tabelnya dari variabel di aksi, misalnya `db.Find(&users)` (lihat [Model & Tag](#/gorm/model-tag)).
3. **Syarat**: sebanyak yang dibutuhkan, urutannya bebas. Contohnya `Where`, `Joins`, `Preload`, `Order`, `Limit`.
4. **Penutup**: pilih salah satu:
   - **Aksi** (`Find`, `Create`, `Delete`, ...): SQL dijalankan, selesai.
   - **Pindah tipe** (`Association`, `Rows`, ...): berganti ke tipe lain, lalu pakai method milik tipe itu.

```go
db.Model(&User{}).Where("first_name LIKE ?", "Joko%").Order("id").Limit(10).Find(&users)
// 1  2              3 (syarat)                          3            3          4 (aksi)
```

```anim
{
  "title": "Satu perintah GORM, dibaca dari kiri ke kanan",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "`db`"},
    {"id": "model", "label": "`Model(&User{})`"},
    {"id": "where", "label": "`Where(...)`"},
    {"id": "order", "label": "`Order(\"id\")`"},
    {"id": "limit", "label": "`Limit(10)`"},
    {"id": "find", "label": "`Find(&users)`"},
    {"id": "sql", "label": "database"}
  ],
  "edges": [
    {"from": "db", "to": "model"},
    {"from": "model", "to": "where"},
    {"from": "where", "to": "order"},
    {"from": "order", "to": "limit"},
    {"from": "limit", "to": "find"},
    {"from": "find", "to": "sql", "label": "SQL"}
  ],
  "steps": [
    {"nodes": ["db"], "text": "`db` adalah titik awal, bertipe `*gorm.DB`."},
    {"nodes": ["model"], "edges": ["db>model"], "token": {"edge": "db>model", "label": "*gorm.DB"}, "text": "`Model(&User{})` memilih tabel, lalu mengembalikan `*gorm.DB` lagi."},
    {"nodes": ["where"], "edges": ["model>where"], "token": {"edge": "model>where", "label": "*gorm.DB"}, "text": "`Where` menambah syarat; belum menjalankan apa-apa."},
    {"nodes": ["order"], "edges": ["where>order"], "token": {"edge": "where>order", "label": "*gorm.DB"}, "text": "`Order` juga syarat; karena hasilnya tetap `*gorm.DB`, syarat bisa disambung terus."},
    {"nodes": ["limit"], "edges": ["order>limit"], "token": {"edge": "order>limit", "label": "*gorm.DB"}, "text": "`Limit` juga syarat, masih belum jalan."},
    {"nodes": ["find"], "edges": ["limit>find"], "token": {"edge": "limit>find", "label": "*gorm.DB"}, "text": "`Find` adalah aksi, jadi ditulis paling akhir."},
    {"nodes": ["sql"], "edges": ["find>sql"], "token": {"edge": "find>sql", "label": "SQL"}, "text": "SQL dikirim ke database sekarang juga, di `Find`."}
  ]
}
```

`Model` sebenarnya juga termasuk syarat, jadi secara teknis boleh ditaruh di tengah. `db.Where(...).Model(&User{}).Count(&n)` menghasilkan SQL yang sama. Paling depan hanya kebiasaan supaya mudah dibaca.

`Migrator()` dan `DB()` adalah pengecualian. Keduanya dipanggil **langsung dari `db`**, tanpa Model atau syarat.

## Tiga jenis method

| Jenis | Fungsinya | Contoh |
| --- | --- | --- |
| **Syarat** (penyusun) | Menambah syarat ke query. **Belum menjalankan apa-apa.** Mengembalikan `*gorm.DB`. | `Model`, `Table`, `Where`, `Or`, `Not`, `Select`, `Omit`, `Order`, `Limit`, `Offset`, `Group`, `Having`, `Joins`, `Preload`, `Scopes`, `Unscoped`, `WithContext`, `Raw` |
| **Aksi** (penjalan) | Mengirim SQL ke database **sekarang juga**. Selalu ditulis paling akhir. | `Find`, `First`, `Last`, `Take`, `Scan`, `Pluck`, `Count`, `Create`, `Save`, `Update`, `Updates`, `Delete`, `Exec` |
| **Pindah tipe** | Mengganti yang kamu pegang menjadi tipe lain yang punya method sendiri. Bukan `*gorm.DB` lagi. | `Association(...)` → `*gorm.Association`, `DB()` → `*sql.DB`, `Migrator()` → `gorm.Migrator` |

Contoh membaca satu baris:

```go
db.Model(&User{}).Where("first_name LIKE ?", "Joko%").Order("id").Limit(10).Find(&users)
// Model, Where, Order, Limit = syarat (belum jalan)
// Find = aksi (SQL dikirim di sini)
```

`Raw` termasuk syarat: ia hanya menyimpan SQL-nya, lalu baru jalan saat diberi aksi `Scan` atau `Find`. `Exec` adalah aksi, jadi langsung jalan.

## Semua pindah tipe

| Method | Berubah jadi | Dipanggil dari | Dipakai untuk | Method yang bisa dipakai setelahnya |
| --- | --- | --- | --- | --- |
| `Association("Field")` | `*gorm.Association` | Setelah `Model` (dan syarat) | Mengubah relasi | `Find`, `Append`, `Delete`, `Replace`, `Clear`, `Count`, `Unscoped` |
| `Migrator()` | `gorm.Migrator` | Langsung dari `db` | Mengubah struktur tabel | `AutoMigrate`, `CreateTable`, `DropTable`, `HasTable`, `AddColumn`, `HasColumn`, `RenameColumn`, `CreateIndex`, ... |
| `DB()` | `*sql.DB` (+ `error`) | Langsung dari `db` | Mengatur connection pool | `SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, `SetConnMaxIdleTime`, `Ping`, `Close` |
| `Rows()` | `*sql.Rows` (+ `error`) | Setelah `Raw` atau syarat | Membaca hasil satu baris demi satu | `Next`, `Close`. Isi ke struct dengan `db.ScanRows(rows, &x)` |
| `Row()` | `*sql.Row` | Setelah `Raw` atau syarat | Membaca satu baris langsung ke variabel | `Scan(&a, &b)` |

Contoh:

```go
// Association: mengubah relasi
db.Model(&product).Association("LikedByUsers").Append(&user)

// Migrator: mengubah struktur tabel
err := db.Migrator().AutoMigrate(&GuestBook{})

// DB(): mengatur connection pool
sqlDB, err := db.DB()
sqlDB.SetMaxOpenConns(100)

// Rows(): membaca hasil satu baris demi satu
rows, err := db.Raw("select id, name from sample").Rows()
defer rows.Close()
for rows.Next() {
	db.ScanRows(rows, &samples)
}
```

`Rows()` dan `Row()` juga langsung menjalankan query, jadi sekaligus berperan sebagai aksi.

**Bukan pindah tipe:** `WithContext`, `Session`, `Debug`, `Unscoped`, dan `Begin` tetap mengembalikan `*gorm.DB`, jadi syarat masih bisa disambung. `Transaction(...)` mengembalikan `error`, tapi `tx` di dalamnya tetap `*gorm.DB`.

## Aturan utama: syarat hanya bisa dipasang ke \*gorm.DB

`Where`, `Order`, `Limit`, dan syarat lainnya adalah method milik tipe `*gorm.DB`. Setiap syarat juga **mengembalikan** `*gorm.DB`, jadi hasilnya bisa langsung diberi syarat lagi. Inilah alasan kita bisa menulis `.Where(...).Order(...).Limit(...)` berderet.

`db` dan `tx` (di dalam `Transaction`) sama-sama bertipe `*gorm.DB`, jadi aturannya sama.

Begitu yang kamu pegang **bukan** `*gorm.DB` lagi, syarat tidak bisa dipasang.

### Contoh dengan Association

```go
db.Model(&product).Where("first_name LIKE ?", "Joko%").Association("LikedByUsers").Find(&users)
```

| Bagian | Yang kamu pegang setelahnya | Syarat masih bisa? |
| --- | --- | --- |
| `db` | `*gorm.DB` | Bisa |
| `.Model(&product)` | `*gorm.DB` | Bisa |
| `.Where(...)` | `*gorm.DB` | Bisa |
| `.Association("LikedByUsers")` | `*gorm.Association` | **Tidak** |
| `.Find(&users)` | `error` | Tidak, sudah selesai |

Jadi `Where` harus ditaruh **sebelum** `Association`. Kalau ditaruh sesudahnya, Go langsung menolak:

```go
db.Model(&product).Association("LikedByUsers").Where("first_name LIKE ?", "Joko%").Find(&users)
// error: type *gorm.Association has no field or method Where
```

`*gorm.Association` hanya punya method aksi: `Find`, `Append`, `Delete`, `Replace`, `Clear`, dan `Count`. Satu-satunya pengecualian adalah `Unscoped()`, yang mengembalikan `*gorm.Association` lagi.

### Jangan pasang syarat setelah aksi

```go
db.Find(&users).Where("id = ?", "1") // bisa di-compile, tapi Where tidak berpengaruh
```

`Find` sudah mengirim `SELECT * FROM users` lebih dulu, jadi `users` berisi **semua** user. `Where` yang ditulis sesudahnya sudah terlambat.

### Cara cek tipe di VS Code

Arahkan kursor (hover) ke nama method. Bagian paling akhir dari tulisan yang muncul adalah tipe yang dikembalikan:

```go
func (db *gorm.DB) Where(query interface{}, args ...interface{}) (tx *gorm.DB)
//                                                               ^ mengembalikan *gorm.DB
func (db *gorm.DB) Association(column string) *gorm.Association
//                                            ^ mengembalikan *gorm.Association
```

`(tx *gorm.DB)` artinya method itu mengembalikan `*gorm.DB`. `tx` hanya nama. Kalau yang dikembalikan `*gorm.DB`, syarat masih bisa disambung di belakangnya.

## Apa yang dikembalikan aksi

| Aksi | Mengembalikan | Cara ambil hasilnya |
| --- | --- | --- |
| `db.Find`, `First`, `Create`, `Save`, `Updates`, `Delete`, `Count`, `Scan`, `Exec` | `*gorm.DB` | `.Error` untuk error, `.RowsAffected` untuk jumlah baris |
| `Association(...)` + `Find`, `Append`, `Delete`, `Replace`, `Clear` | `error` | Langsung `err := ...` |
| `Association(...).Count()` | `int64` | Langsung `total := ...` |
| `db.Transaction(...)` | `error` | Langsung `err := ...` |

```go
result := db.Create(&user)
result.Error        // nil kalau berhasil
result.RowsAffected // jumlah baris yang ditulis

err := db.Model(&product).Association("LikedByUsers").Append(&user)
total := db.Model(&product).Association("LikedByUsers").Count()

// aksi db lain: hasilnya juga dibaca lewat .Error / .RowsAffected
err = db.Find(&users).Error                // isi users dengan semua baris
err = db.First(&user, "id = ?", "1").Error // error kalau tidak ketemu
err = db.Save(&user).Error                 // simpan semua kolom user

// jumlah baris yang diubah, lalu yang dihapus
n := db.Model(&User{}).Where("id = ?", "5").Updates(User{Password: "rahasia"}).RowsAffected
n = db.Delete(&User{}, "id = ?", "10").RowsAffected

// Raw + Scan dan Exec juga dibaca lewat .Error
err = db.Raw("select id,name from sample").Scan(&samples).Error // isi samples
err = db.Exec("DELETE FROM user_logs").Error                    // SQL tanpa hasil baris

// aksi Association lain: langsung mengembalikan error
err = db.Model(&product).Association("LikedByUsers").Find(&users)    // ambil yang suka
err = db.Model(&product).Association("LikedByUsers").Delete(&user)   // lepas satu user
err = db.Model(&product).Association("LikedByUsers").Replace(&users) // ganti daftarnya
err = db.Model(&product).Association("LikedByUsers").Clear()         // lepas semua

// Transaction: langsung mengembalikan error
err = db.Transaction(func(tx *gorm.DB) error {
	return tx.Save(&user).Error // error di sini membatalkan transaksi
})
```

Aksi milik `db` mengembalikan `*gorm.DB` hanya supaya kamu bisa membaca `.Error` dan `.RowsAffected`, bukan untuk diberi syarat lagi.
