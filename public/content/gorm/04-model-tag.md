Satu struct = satu tabel. Pengaturan kolom ditulis di tag `gorm:"..."`, dipisah titik koma.

```go
type Name struct {
	FirstName  string `gorm:"column:first_name"`
	MiddleName string `gorm:"column:middle_name"`
	LastName   string `gorm:"column:last_name"`
}

type User struct {
	ID          string    `gorm:"primary_key;column:id;<-:create"`
	Password    string    `gorm:"column:password"`
	Name        Name      `gorm:"embedded"`
	CreatedAt   time.Time `gorm:"column:created_at;autoCreateTime;<-:create"`
	UpdatedAt   time.Time `gorm:"column:updated_at;autoCreateTime;autoUpdateTime"`
	Information string    `gorm:"-"`
}

func (u *User) TableName() string {
	return "users"
}

// tabel user_logs: contoh tag primaryKey, autoIncrement, size, milli
type UserLog struct {
	ID        int64  `gorm:"column:id;primaryKey;autoIncrement"`     // id dibuat MySQL
	UserId    string `gorm:"column:user_id"`                         // user pemilik log
	Action    string `gorm:"column:action;size:100"`                 // varchar(100)
	CreatedAt int64  `gorm:"column:created_at;autoCreateTime:milli"` // Unix milidetik
}
```

| Tag | Arti |
| --- | --- |
| `column:first_name` | Nama kolom di database |
| `primaryKey` (atau `primary_key`) | Primary key; dipakai `First`, `Last`, `Save`, `Delete` |
| `autoIncrement` | Nilai dibuat MySQL; setelah `Create`, GORM mengisinya balik ke struct |
| `embedded` | Field struct lain (`Name`) disimpan sebagai kolom di tabel yang sama |
| `-` | Diabaikan, tidak disimpan dan tidak dibaca |
| `<-:create` | Hanya boleh ditulis saat INSERT, diabaikan saat UPDATE |
| `autoCreateTime` | Diisi waktu sekarang saat INSERT |
| `autoUpdateTime` | Diisi waktu sekarang saat INSERT dan UPDATE |
| `autoCreateTime:milli` | Untuk field `int64`: diisi Unix timestamp dalam milidetik |
| `size:100` | Panjang kolom saat AutoMigrate (`varchar(100)`); tanpa ini `string` jadi `longtext` |

`autoCreateTime` / `autoUpdateTime` hanya bekerja untuk field `time.Time` atau integer. Pada field `string` tag ini diabaikan dan kolom tetap kosong.

**Nama tabel:** tanpa `TableName()`, GORM memakai nama struct dalam snake\_case jamak: `User` → `users`, `OrderDetail` → `order_details`. Untuk tabel seperti `sample` (bukan `samples`), wajib buat `TableName()`.

## Kapan pakai `db.Model()`

GORM perlu tahu tabelnya, dan ia menebak dari **variabel yang kamu kirim** (yang pakai `&`).

**Apa yang dimaksud "variabel"?** Variabel adalah **wadah** yang kamu berikan ke GORM dengan `&`: tempat GORM menaruh hasil query, atau data yang mau disimpan. Letaknya di dalam kurung method terakhir (`Find`, `First`, `Take`, `Count`, `Create`, `Save`).

```go
var users []User                // buat variabel users, tipenya []User
db.Find(&users)                 // &users = variabel yang dikirim, tipenya []User → GORM tahu: tabel users

var count int64                 // buat variabel count, tipenya int64 (angka)
db.Model(&User{}).Count(&count) // &count = variabel yang dikirim, tipenya int64 → angka tidak punya tabel, jadi perlu Model

user := User{ID: "1"}           // buat variabel user, tipenya User
db.Create(&user)                // &user = variabel yang dikirim, tipenya User → GORM tahu: tabel users
```

Jadi GORM melihat **tipe** variabel itu (`[]User`, `User`, `int64`, `UserResponse`), lalu mencari tabel dari tipe tersebut. Kalau tipenya bukan model, GORM tidak tahu tabelnya.

**Aturannya cuma satu:** apakah variabel itu struct model, yaitu struct yang punya tabel sendiri seperti `User` atau `Wallet`?

- **Ya** → tidak perlu `Model`. GORM sudah tahu tabelnya.
- **Bukan model, atau tidak ada variabel sama sekali** → pakai `Model` untuk menyebut tabelnya.

| Variabel yang dikirim | Model? | Pakai `Model`? | Contoh |
| --- | --- | --- | --- |
| `&users` (`[]User`) | Ya | Tidak | `db.Find(&users)` |
| `&user` (`User`) | Ya | Tidak | `db.First(&user, "id = ?", "1")` |
| `&count` (`int64`) | Bukan | Ya | `db.Model(&User{}).Count(&count)` |
| `&responses` (`[]UserResponse`) | Bukan | Ya | `db.Model(&User{}).Select("id", "first_name").Find(&responses)` |
| `&result` (`AggregationResult`) | Bukan | Ya | `db.Model(&Wallet{}).Select("sum(balance) as total_balance").Take(&result)` |
| Tidak ada variabel | — | Ya | `db.Model(&User{}).Where("id = ?", "3").Update("first_name", "x")` |

**Satu pengecualian:** `Association` selalu pakai `Model` berisi data induknya, karena GORM perlu tahu relasi itu milik siapa: `db.Model(&product).Association("LikedByUsers")`.

`db.Model()` berbeda dengan `gorm.Model`. `gorm.Model` adalah struct berisi `ID`, `CreatedAt`, `UpdatedAt`, dan `DeletedAt` untuk di-embed ke model (lihat soft delete di bawah).

## Cara kerja `embedded`

| Di mana | Bentuk data |
| --- | --- |
| Kode Go | Bertingkat: `user.Name.FirstName` |
| Tabel MySQL | Datar: kolom `first_name`, `middle_name`, `last_name` langsung di tabel `users` |
| JSON (`json.Marshal`) | Bertingkat: `"Name": {"FirstName": "Joko"}`, karena mengikuti bentuk struct Go, bukan tabel |

Contoh ketiga bentuk dari tabel di atas:

```go
user := User{ID: "1", Name: Name{FirstName: "Joko"}}
fmt.Println(user.Name.FirstName) // Joko: di Go tetap bertingkat
db.Create(&user)                 // INSERT kolom first_name langsung ke users

data, _ := json.Marshal(user) // ubah struct ke JSON
fmt.Println(string(data))     // {"ID":"1",...,"Name":{"FirstName":"Joko",...},...}
```

## Cara membuat soft delete

Soft delete artinya data tidak benar-benar dihapus: kolom `deleted_at` diisi waktu hapus, lalu GORM otomatis menyembunyikan baris itu dari semua query.

**Langkah 1: tabel harus punya kolom `deleted_at` yang boleh NULL**

```sql
ALTER TABLE todos ADD COLUMN deleted_at TIMESTAMP NULL;
-- atau langsung di CREATE TABLE: deleted_at TIMESTAMP NULL
```

**Langkah 2: struct harus punya field bertipe `gorm.DeletedAt`.** Pilih salah satu cara:

```go
// Cara A: embed gorm.Model
// isinya ID (uint), CreatedAt, UpdatedAt, DeletedAt; tabel wajib punya keempat kolom itu
type Todo struct {
	gorm.Model
	UserId      string `gorm:"column:user_id"`
	Title       string `gorm:"column:title"`
	Description string `gorm:"column:description"`
}

// Cara B: tulis field DeletedAt sendiri
type Todo struct {
	ID        int64          `gorm:"primaryKey;autoIncrement"`
	Title     string         `gorm:"column:title"`
	DeletedAt gorm.DeletedAt `gorm:"column:deleted_at;index"`
}
```

Tipenya harus `gorm.DeletedAt`, bukan `time.Time`. Dari tipe inilah GORM tahu model ini memakai soft delete.

**Langkah 3: pakai seperti biasa.** SQL yang dihasilkan GORM:

| Kode | SQL |
| --- | --- |
| `db.Delete(&todo)` | `UPDATE todos SET deleted_at = '2026-11-25 ...' WHERE id = 1 AND deleted_at IS NULL` |
| `db.Find(&todos)` | `SELECT * FROM todos WHERE deleted_at IS NULL` |
| `db.Unscoped().Find(&todos)` | `SELECT * FROM todos` (termasuk yang terhapus) |
| `db.Unscoped().Delete(&todo)` | `DELETE FROM todos WHERE id = 1` (hapus permanen) |
| `db.Unscoped().Model(&todo).Update("deleted_at", nil)` | Mengembalikan data yang sudah di-soft-delete |

`First`, `Take`, `Count`, `Update` juga otomatis menambahkan `deleted_at IS NULL`. Untuk melihat atau mengubah baris yang sudah terhapus, selalu pakai `Unscoped()`.

```anim
{
  "title": "Soft delete: isi deleted_at, lalu sembunyikan barisnya",
  "layout": "sequence",
  "nodes": [
    {"id": "code", "label": "GORM"},
    {"id": "db", "label": "tabel `todos`"}
  ],
  "edges": [
    {"from": "code", "to": "db", "label": "`db.Delete(&todo)`", "id": "del"},
    {"from": "db", "to": "db", "label": "`deleted_at` terisi", "id": "filled"},
    {"from": "code", "to": "db", "label": "`db.Find(&todos)`", "id": "find"},
    {"from": "db", "to": "code", "label": "tanpa yang terhapus", "dashed": true, "id": "findr"},
    {"from": "code", "to": "db", "label": "`Unscoped().Find`", "id": "ufind"},
    {"from": "db", "to": "code", "label": "termasuk yang terhapus", "dashed": true, "id": "ufindr"},
    {"from": "code", "to": "db", "label": "`Unscoped().Delete`", "id": "udel"}
  ],
  "steps": [
    {"edges": ["del"], "token": {"edge": "del", "label": "UPDATE"}, "text": "`db.Delete(&todo)` tidak benar-benar menghapus; GORM menjalankan `UPDATE todos SET deleted_at = ...`."},
    {"nodes": ["db"], "edges": ["filled"], "text": "Barisnya masih ada; kolom `deleted_at` sekarang berisi waktu hapus."},
    {"edges": ["find", "findr"], "token": {"edge": "find", "label": "SELECT"}, "text": "`db.Find(&todos)` otomatis menambahkan `WHERE deleted_at IS NULL`, jadi baris itu tidak muncul."},
    {"edges": ["ufind", "ufindr"], "token": {"edge": "ufind", "label": "SELECT"}, "text": "`Unscoped().Find` menjalankan `SELECT * FROM todos`, termasuk yang terhapus."},
    {"edges": ["udel"], "token": {"edge": "udel", "label": "DELETE"}, "text": "`Unscoped().Delete` menjalankan `DELETE FROM todos WHERE id = 1`: hapus permanen."}
  ]
}
```

Kolom database yang berkaitan: `default current_timestamp` mengisi waktu saat INSERT, `on update current_timestamp` mengganti waktu otomatis setiap UPDATE yang benar-benar mengubah nilai.

## `Model` vs `Table`

`db.Model(&Todo{})` dan `db.Table("todos")` sama-sama memilih tabel. Bedanya, `Model` memberi GORM sebuah **struct**, sedangkan `Table` hanya memberi **nama tabel** berupa string. Dari struct, GORM tahu kolom apa saja yang ada (`deleted_at`, `updated_at`, primary key) dan hook apa yang dipasang, jadi ia bisa menambahkan beberapa hal sendiri. Dari string, GORM hanya tahu namanya, jadi query dikirim apa adanya.

Contoh di bawah memakai `Todo` dari bagian soft delete (Cara A, embed `gorm.Model`), jadi `Todo` punya `UpdatedAt` dan `DeletedAt`.

**1. Soft delete.** `Model` otomatis menyembunyikan baris yang sudah dihapus, `Table` tidak.

```go
db.Model(&Todo{}).Count(&count)
// SELECT count(*) FROM `todos` WHERE `todos`.`deleted_at` IS NULL

db.Table("todos").Count(&count)
// SELECT count(*) FROM `todos`   ← baris yang sudah dihapus ikut terhitung
```

`Table` hanya mengganti nama tabel. Kalau hasilnya ditampung ke struct model, misalnya `db.Table("todos").Find(&todos)`, GORM tetap membaca struct `Todo` dan menambahkan `deleted_at IS NULL`. Syarat itu hilang kalau hasilnya ditampung ke `map` atau ke struct tanpa `DeletedAt`.

**2. Update.** Lewat `Model`, GORM mengisi `updated_at`, mengambil id dari struct, dan menjalankan hook seperti `BeforeUpdate` (lihat [Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks)). Lewat `Table`, yang diubah hanya kolom yang kamu tulis.

```go
todo := Todo{Model: gorm.Model{ID: 1}}
db.Model(&todo).Update("title", "Belajar GORM")
// UPDATE `todos` SET `title`=?,`updated_at`=?
//   WHERE `todos`.`deleted_at` IS NULL AND `id` = ?

db.Table("todos").Where("id = ?", 1).Update("title", "Belajar GORM")
// UPDATE `todos` SET `title`=? WHERE id = ?   ← updated_at tidak berubah, hook tidak jalan
```

Keduanya sama-sama menolak `Update` tanpa `WHERE` dengan error `WHERE conditions required`. Syarat `deleted_at IS NULL` dari soft delete tidak dihitung sebagai `WHERE`.

**3. Delete.** Delete lewat struct hanya mengisi `deleted_at`. Delete lewat `Table` benar-benar menghapus barisnya.

```go
db.Delete(&todo)
// UPDATE `todos` SET `deleted_at`=?
//   WHERE `todos`.`id` = ? AND `todos`.`deleted_at` IS NULL

db.Table("todos").Where("id = ?", 1).Delete(map[string]any{})
// DELETE FROM `todos` WHERE id = ?   ← baris hilang dari tabel
```

**Kapan memakai `Table`:** untuk hal yang tidak cocok dengan satu struct.

- Alias tabel: `db.Table("todos AS t").Select("t.title").Where("t.user_id = ?", "1")` menghasilkan ``SELECT t.title FROM todos AS t WHERE t.user_id = ?``.
- Nama tabel yang berubah-ubah, misalnya tabel log per bulan: `db.Table("logs_2026_12")` menghasilkan ``FROM `logs_2026_12` ``.
- Tabel yang tidak punya struct, misalnya tabel penghubung many-to-many. Contohnya `db.Table("user_like_product").Create(...)` di [Create](#gorm--create).
- Struct yang sama untuk tabel lain: `db.Model(&Todo{}).Table("todos_archive")` membaca tabel `todos_archive`, tapi soft delete dari struct `Todo` tetap berlaku.

Ringkasnya: pakai `Model` kalau tabelnya punya struct, supaya soft delete, `updated_at`, dan hook tetap jalan. Pakai `Table` untuk alias, nama tabel dinamis, atau tabel tanpa struct. Kalau memakai `Model` tetapi ingin ikut melihat baris yang sudah dihapus, tambahkan `Unscoped()`: `db.Model(&Todo{}).Unscoped().Count(&count)` menghasilkan ``SELECT count(*) FROM `todos` ``.
