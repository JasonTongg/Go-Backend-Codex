GORM picks the table from the type of the variable you pass: `&user` is of type `User`, so the table comes from `User.TableName()`.

**Get one record**

| Method | SQL | If not found |
| --- | --- | --- |
| `db.First(&user)` | `ORDER BY id LIMIT 1` | error `record not found` |
| `db.Last(&user)` | `ORDER BY id DESC LIMIT 1` | error `record not found` |
| `db.Take(&user)` | `LIMIT 1`, no ordering | error `record not found` |

```go
db.First(&user, "id = ?", "2")   // inline condition
db.Take(&user, "id = ?", "2")

var lastUser User  // a new, still empty struct
db.Last(&lastUser) // ORDER BY id DESC LIMIT 1
```

An `id` column of type `varchar` is sorted as text: `"1" < "10" < "2" < "9"`. So `Last` can return `"9"`, not `"10"`.

**Get many records**

```go
db.Find(&users)                                          // all
db.Find(&users, "id in ?", []string{"9", "10", "11"})   // IN
```

**Conditions**

```go
// multiple Where calls are combined with AND
db.Where("first_name like ?", "%Jason%").
	Where("password like ?", "%rahasia%").
	Where("id > ?", "5").
	Find(&users)

// same thing, in one string (inline condition)
db.Find(&users, "first_name like ? AND password like ? AND id > ?", "%Jason%", "%rahasia%", "5")

db.Where("id > ?", "5").Or("id = ?", "2").Find(&users) // OR
db.Not("id > ?", "5").Find(&users)                      // NOT

// conditions from a struct (zero-value fields are ignored)
db.Where(User{Name: Name{FirstName: "Jason2", LastName: "123"}}).Find(&users)

// conditions from a map (zero values are still used)
db.Where(map[string]any{"middle_name": ""}).Find(&users)
```

An inline condition only accepts one condition string; any arguments after it are always treated as values for `?`.

**Select, Order, Limit, Offset**

```go
db.Select("id", "first_name").Find(&users)          // only specific columns
db.Order("id asc").Limit(5).Offset(5).Find(&users)  // paging
```

**Results into a different struct (not a model)**: use `Model` to specify the table.

```go
type UserResponse struct {
	ID        string `gorm:"column:id"`
	FirstName string `gorm:"column:first_name"`
	LastName  string `gorm:"column:last_name"`
}

var responses []UserResponse
db.Model(&User{}).Select("id", "first_name", "last_name").Find(&responses)
```

**Count**: the variable must be `int64`, and `Model` is required because `count` has no table.

```go
var count int64
db.Model(&User{}).Joins("Wallet").Where("Wallet.balance > ?", 500000).Count(&count)
assert.Equal(t, int64(4), count) // int64(4), not 4
```

**Pluck**: get **one column** only, straight into a plain slice such as `[]string` or `[]int64`, without making a struct.

```go
var firstNames []string
db.Model(&User{}).Where("id > ?", "5").Pluck("first_name", &firstNames)
// SELECT `first_name` FROM `users` WHERE id > ?
// firstNames holds the first_name of every matching row

db.Model(&User{}).Distinct("first_name").Order("first_name").Pluck("first_name", &firstNames)
// SELECT DISTINCT `first_name` FROM `users` ORDER BY first_name   ← no duplicate names
```

The first argument is the column name, the second is the slice to fill. `Model` is required, because `[]string` has no table. Without `Model`, GORM returns the error `Table not set`.

Without `Pluck`, you would use `Find(&users)`, which reads every column (`SELECT *`), and then take the names one by one in a loop. Another way is `Select("first_name").Scan(&firstNames)`, which builds the same SQL as `Pluck`. `Pluck` is for one column only. If you need two or more columns, use `Select` and then `Scan` or `Find` into a struct.
