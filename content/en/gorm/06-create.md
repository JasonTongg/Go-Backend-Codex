`db.Create(&data)` runs an INSERT. Pass a pointer so GORM can write `ID` (auto increment), `CreatedAt`, and `UpdatedAt` back into the struct.

```go
// one record
user := User{ID: "1", Password: "rahasia", Name: Name{FirstName: "Jason"}}
result := db.Create(&user)
result.Error        // nil on success
result.RowsAffected // number of rows saved

// many records in one INSERT
var users []User
for i := 2; i < 7; i++ {
	users = append(users, User{ID: strconv.Itoa(i), Password: "rahasia"})
}
result = db.Create(&users)

// auto increment: ID is set after Create
userLog := UserLog{UserId: "1", Action: "Test Action"}
db.Create(&userLog)
fmt.Println(userLog.ID) // e.g. 11
```

**Upsert (insert, or update if it already exists):**

```go
db.Clauses(clause.OnConflict{UpdateAll: true}).Create(&user)
```

**Insert into a table without a struct** (e.g. a many-to-many join table):

```go
db.Table("user_like_product").Create(map[string]interface{}{
	"user_id":    "1",
	"product_id": "P001",
})
```

A test that uses a fixed ID can only PASS once. The second run fails with `Duplicate entry '1' for key 'users.PRIMARY'` until the data is deleted.
