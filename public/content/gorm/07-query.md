GORM menentukan tabel dari tipe variabel yang dikirim: `&user` bertipe `User`, jadi tabelnya diambil dari `User.TableName()`.

**Ambil satu data**

| Method | SQL | Kalau tidak ketemu |
| --- | --- | --- |
| `db.First(&user)` | `ORDER BY id LIMIT 1` | error `record not found` |
| `db.Last(&user)` | `ORDER BY id DESC LIMIT 1` | error `record not found` |
| `db.Take(&user)` | `LIMIT 1`, tanpa urutan | error `record not found` |

```go
db.First(&user, "id = ?", "2")   // inline condition
db.Take(&user, "id = ?", "2")

var lastUser User  // struct baru yang masih kosong
db.Last(&lastUser) // ORDER BY id DESC LIMIT 1
```

Kolom `id` bertipe `varchar` diurutkan sebagai teks: `"1" < "10" < "2" < "9"`. Jadi `Last` bisa mengembalikan `"9"`, bukan `"10"`.

**Ambil banyak data**

```go
db.Find(&users)                                          // semua
db.Find(&users, "id in ?", []string{"9", "10", "11"})   // IN
```

**Kondisi**

```go
// beberapa Where digabung dengan AND
db.Where("first_name like ?", "%Jason%").
	Where("password like ?", "%rahasia%").
	Where("id > ?", "5").
	Find(&users)

// sama, dalam satu string (inline condition)
db.Find(&users, "first_name like ? AND password like ? AND id > ?", "%Jason%", "%rahasia%", "5")

db.Where("id > ?", "5").Or("id = ?", "2").Find(&users) // OR
db.Not("id > ?", "5").Find(&users)                      // NOT

// kondisi dari struct (field kosong diabaikan)
db.Where(User{Name: Name{FirstName: "Jason2", LastName: "123"}}).Find(&users)

// kondisi dari map (nilai kosong tetap dipakai)
db.Where(map[string]any{"middle_name": ""}).Find(&users)
```

Inline condition hanya menerima satu string kondisi; argumen setelahnya selalu dianggap nilai untuk `?`.

**Select, Order, Limit, Offset**

```go
db.Select("id", "first_name").Find(&users)          // hanya kolom tertentu
db.Order("id asc").Limit(5).Offset(5).Find(&users)  // paging
```

**Hasil ke struct lain (bukan model)**: pakai `Model` untuk menentukan tabel.

```go
type UserResponse struct {
	ID        string `gorm:"column:id"`
	FirstName string `gorm:"column:first_name"`
	LastName  string `gorm:"column:last_name"`
}

var responses []UserResponse
db.Model(&User{}).Select("id", "first_name", "last_name").Find(&responses)
```

**Count**: variabel harus `int64`, dan `Model` wajib karena `count` tidak punya tabel.

```go
var count int64
db.Model(&User{}).Joins("Wallet").Where("Wallet.balance > ?", 500000).Count(&count)
assert.Equal(t, int64(4), count) // int64(4), bukan 4
```
