**`Save` mengubah semua kolom.** GORM tahu baris mana dari primary key di struct.

```go
user := User{}
db.Take(&user, "id = ?", "2")
user.Name.FirstName = "Jason Kedua"
db.Save(&user) // UPDATE users SET ...semua kolom... WHERE id = '2'
```

| `ID` di struct | `Save` menjalankan |
| --- | --- |
| Kosong (`0`, `""`) | `INSERT` |
| Ada nilainya | `UPDATE ... WHERE id = <ID>` |

Field yang kosong di struct ikut menimpa kolom jadi kosong. Untuk mengubah sebagian kolom, pakai `Update` / `Updates`.

**Update sebagian kolom**

```go
// satu kolom
db.Model(&User{}).Where("id = ?", "4").Update("middle_name", "Tong Keempat")

// beberapa kolom dengan map (nilai kosong ikut disimpan)
db.Model(&User{}).Where("id = ?", "3").Updates(map[string]any{
	"first_name": "ketiga",
	"last_name":  "",
})

// beberapa kolom dengan struct (field kosong diabaikan)
db.Model(&User{}).Where("id = ?", "5").Updates(User{Name: Name{MiddleName: "Tong kelima"}})
```

**Delete**

```go
db.Delete(&user)                         // pakai primary key di struct
db.Delete(&User{}, "id = ?", "10")       // inline condition
db.Where("id = ?", "11").Delete(&User{}) // dengan Where
```

**Soft delete** (model dengan `gorm.Model` / `DeletedAt`): `Delete` hanya mengisi `deleted_at`, dan query biasa otomatis melewati baris itu.

```go
db.Delete(&todo)                              // UPDATE todos SET deleted_at = ...
db.Find(&todos)                               // baris terhapus tidak muncul
db.Unscoped().Find(&todos)                    // termasuk yang soft-deleted
db.Unscoped().Delete(&todo)                   // hapus permanen
```

Tanpa kondisi, `db.Delete(&User{})` ditolak dengan `ErrMissingWhereClause`. Untuk mengosongkan tabel: `db.Exec("DELETE FROM user_logs")`.
