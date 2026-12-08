`db.Create(&data)` menjalankan INSERT. Kirim pointer supaya GORM bisa mengisi balik `ID` (auto increment), `CreatedAt`, dan `UpdatedAt` ke struct.

```go
// satu data
user := User{ID: "1", Password: "rahasia", Name: Name{FirstName: "Jason"}}
result := db.Create(&user)
result.Error        // nil kalau berhasil
result.RowsAffected // jumlah baris yang tersimpan

// banyak data dalam satu INSERT
var users []User
for i := 2; i < 7; i++ {
	users = append(users, User{ID: strconv.Itoa(i), Password: "rahasia"})
}
result = db.Create(&users)

// auto increment: ID terisi setelah Create
userLog := UserLog{UserId: "1", Action: "Test Action"}
db.Create(&userLog)
fmt.Println(userLog.ID) // misalnya 11
```

**Upsert (insert atau update kalau sudah ada):**

```go
db.Clauses(clause.OnConflict{UpdateAll: true}).Create(&user)
```

**Insert ke tabel tanpa struct** (misalnya tabel penghubung many-to-many):

```go
db.Table("user_like_product").Create(map[string]interface{}{
	"user_id":    "1",
	"product_id": "P001",
})
```

Test yang memakai ID tetap hanya bisa PASS sekali. Run kedua gagal dengan `Duplicate entry '1' for key 'users.PRIMARY'` sampai datanya dihapus.
