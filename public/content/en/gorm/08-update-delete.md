**`Save` updates every column.** GORM knows which row from the primary key in the struct.

```go
user := User{}
db.Take(&user, "id = ?", "2")
user.Name.FirstName = "Jason Kedua"
db.Save(&user) // UPDATE users SET ...all columns... WHERE id = '2'
```

| `ID` in the struct | `Save` runs |
| --- | --- |
| Empty (`0`, `""`) | `INSERT` |
| Has a value | `UPDATE ... WHERE id = <ID>` |

Empty fields in the struct also overwrite their columns with empty values. To update only some columns, use `Update` / `Updates`.

**Updating some columns**

```go
// one column
db.Model(&User{}).Where("id = ?", "4").Update("middle_name", "Tong Keempat")

// several columns with a map (empty values are saved too)
db.Model(&User{}).Where("id = ?", "3").Updates(map[string]any{
	"first_name": "ketiga",
	"last_name":  "",
})

// several columns with a struct (empty fields are ignored)
db.Model(&User{}).Where("id = ?", "5").Updates(User{Name: Name{MiddleName: "Tong kelima"}})
```

**Delete**

```go
db.Delete(&user)                         // uses the primary key in the struct
db.Delete(&User{}, "id = ?", "10")       // inline condition
db.Where("id = ?", "11").Delete(&User{}) // with Where
```

**Soft delete** (models with `gorm.Model` / `DeletedAt`): `Delete` only sets `deleted_at`, and normal queries skip that row automatically.

```go
db.Delete(&todo)                              // UPDATE todos SET deleted_at = ...
db.Find(&todos)                               // deleted rows don't appear
db.Unscoped().Find(&todos)                    // includes soft-deleted rows
db.Unscoped().Delete(&todo)                   // permanent delete
```

Without a condition, `db.Delete(&User{})` is rejected with `ErrMissingWhereClause`. To empty a table: `db.Exec("DELETE FROM user_logs")`.
