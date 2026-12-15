A quick-lookup summary of GORM syntax. Each section shows several syntax versions for the same job, what each version is for, and which version is recommended (marked ★). The full explanation is in each chapter.

All SQL on this page comes from GORM v1.31 DryRun with the MySQL driver.

## Models used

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
	CompanyID *uint // pointer so it can be NULL (a user without a company)
	Company   Company
	Orders    []Order
	CreatedAt time.Time
	UpdatedAt time.Time
	DeletedAt gorm.DeletedAt `gorm:"index"` // soft delete
}

// small structs for query results
type UserView struct {
	ID   uint
	Name string
}

type CompanyTotal struct {
	CompanyID uint
	Total     int64
}
```

Because `User` has `DeletedAt`, GORM automatically adds `AND users.deleted_at IS NULL` to every SELECT, UPDATE, and DELETE. To keep things short, that part is left out of the SQL comments below. Quote characters are also left out of the SQL comments.

## Create (INSERT)

**What it is for:** saving new data, such as user sign-up, creating an order, or importing data from a CSV file.

```go
// input: user = one User, users = []User, n = batch size
// 1. one row
err := db.Create(&user).Error
// INSERT INTO users (name,email,age,active,company_id,created_at,updated_at,deleted_at) VALUES (...)
// afterwards user.ID, user.CreatedAt, and user.UpdatedAt are filled in

// 2. many rows in one INSERT
err = db.Create(&users).Error
// INSERT INTO users (...) VALUES (...),(...),(...)

// 3. many rows, split every n rows
err = db.CreateInBatches(&users, n).Error
// n = 2, 3 rows: INSERT ... VALUES (...),(...) then INSERT ... VALUES (...)

// 4. only some columns
err = db.Select("Name", "Email").Create(&user).Error
// INSERT INTO users (name,email,created_at,updated_at) VALUES (...)
err = db.Omit("Age").Create(&user).Error
// INSERT INTO users (name,email,active,company_id,created_at,updated_at,deleted_at) VALUES (...)

// 5. from a map, without a struct
err = db.Model(&User{}).Create(map[string]any{"name": name, "email": email}).Error
// INSERT INTO users (email,name) VALUES (...)

// 6. get it if it exists, create it if it does not
err = db.Where(User{Email: email}).Attrs(User{Name: name}).FirstOrCreate(&user).Error
// SELECT * FROM users WHERE users.email = ? ORDER BY users.id LIMIT 1
// if not found: INSERT INTO users (...) VALUES (...)

// 7. upsert: insert, or update when the email already exists
err = db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "email"}},
	DoUpdates: clause.AssignmentColumns([]string{"name", "age"}),
}).Create(&user).Error
// INSERT ... ON DUPLICATE KEY UPDATE name=VALUES(name),age=VALUES(age)
```

| Version | Use it for |
| --- | --- |
| 1 ★ `Create(&struct)` | Saving one row. Almost every case uses this. |
| 2 ★ `Create(&slice)` | Saving tens to hundreds of rows in a single query. |
| 3 `CreateInBatches` | Thousands of rows (imports). A query that is too large can be rejected by MySQL (the `max_allowed_packet` limit). |
| 4 `Select` / `Omit` | Filling only some columns; the rest use the database DEFAULT. |
| 5 `Create(map)` | Tables without a struct, such as join tables. `created_at`/`updated_at` are not filled automatically, the ID is not written back, and hooks do not run. |
| 6 `FirstOrCreate` | "Get or create" data such as tags or categories. Two queries, so it can clash when called at the same time. |
| 7 `OnConflict` | Data sync: one query, safe under concurrent calls, needs a UNIQUE column. See [Clause](#gorm--clause). |

**Recommendation:** use version 1 or 2. For "create if missing" that can be called concurrently, use upsert (version 7) instead of `FirstOrCreate`.

If the struct has a filled relation (for example `user.Company.Name`), `Create` saves the relation first: `INSERT INTO companies (name) VALUES (...) ON DUPLICATE KEY UPDATE id=id`, then fills `company_id` on the user. Use `Omit("Company")` if you do not want that.

## Get one row

**What it is for:** detail pages (`GET /users/:id`), login (look up by email), checking whether a row exists.

```go
// input: id = user id, email = email to look up
var user User

// 1. by primary key
err := db.First(&user, id).Error
// SELECT * FROM users WHERE users.id = ? ORDER BY users.id LIMIT 1

// 2. with a condition
err = db.Where("email = ?", email).First(&user).Error
err = db.First(&user, "email = ?", email).Error // exactly the same, condition written inline
// SELECT * FROM users WHERE email = ? ORDER BY users.id LIMIT 1

// 3. without ORDER BY
err = db.Where("email = ?", email).Take(&user).Error
// SELECT * FROM users WHERE email = ? LIMIT 1

// 4. the last row
err = db.Last(&user).Error
// SELECT * FROM users ORDER BY users.id DESC LIMIT 1
```

| Version | Use it for |
| --- | --- |
| 1 ★ `First(&user, id)` | Lookup by id. |
| 2 ★ `Where(...).First` | Lookup by another column. The `Where` form reads better when there is more than one condition. |
| 3 `Take` | The column is UNIQUE (email), so order does not matter and ORDER BY is not needed. |
| 4 `Last` | The row with the largest id, such as the latest order. |

**Recommendation:** `First`. All three (`First`, `Take`, `Last`) return the error `gorm.ErrRecordNotFound` when there is no row. Check it with `errors.Is(err, gorm.ErrRecordNotFound)` to answer with a 404.

Be careful when reusing a variable: if `user.ID` already holds 3, `db.First(&user)` becomes `WHERE users.id = 3`. Use a new variable (`var user User`) for each lookup.

## Get many rows with conditions

**What it is for:** list pages, search, filters from the query string (`?active=true&min_age=18`).

```go
// input: minAge = minimum age, name = name, ids = []uint, kw = keyword
var users []User

// 1. string with ?
err := db.Where("age >= ? AND active = ?", minAge, true).Find(&users).Error
// SELECT * FROM users WHERE (age >= ? AND active = ?)

// 2. struct: zero-value fields (0, "", false) are IGNORED
err = db.Where(&User{Name: name, Age: 0}).Find(&users).Error
// SELECT * FROM users WHERE users.name = ?            <- age = 0 is gone

// 3. map: every key is used, zero values included
err = db.Where(map[string]any{"name": name, "age": 0}).Find(&users).Error
// SELECT * FROM users WHERE (users.age = ? AND users.name = ?)

// 4. IN
err = db.Where("id IN ?", ids).Find(&users).Error
err = db.Find(&users, ids).Error // primary key only
// SELECT * FROM users WHERE id IN (?,?,?)

// 5. LIKE
err = db.Where("name LIKE ?", "%"+kw+"%").Find(&users).Error
// SELECT * FROM users WHERE name LIKE ?

// 6. OR and NOT
err = db.Where("active = ?", false).Or("age < ?", minAge).Find(&users).Error
// SELECT * FROM users WHERE (active = ? OR age < ?)
err = db.Not("active = ?", true).Find(&users).Error
// SELECT * FROM users WHERE NOT active = ?

// 7. parentheses: AND (... OR ...)
err = db.Where("active = ?", true).
	Where(db.Where("age < ?", minAge).Or("name LIKE ?", "%"+kw+"%")).
	Find(&users).Error
// SELECT * FROM users WHERE active = ? AND (age < ? OR name LIKE ?)

// 8. optional filters: add a Where only when the input is set
q := db.Model(&User{})
if name != "" {
	q = q.Where("name = ?", name)
}
err = q.Where("age >= ?", minAge).Find(&users).Error
// SELECT * FROM users WHERE name = ? AND age >= ?
```

| Version | Use it for |
| --- | --- |
| 1 ★ string + `?` | Any condition (`>`, `<`, `BETWEEN`, SQL functions). The clearest and most flexible. |
| 2 struct | `=` matches whose values are never zero. Do not use it to filter on `false` or `0`. |
| 3 map | `=` matches whose values can be zero. |
| 4 IN | A list of ids from input or from another query. |
| 5 LIKE | Text search. The `%` goes in the value, not in the SQL string. |
| 6 / 7 OR, NOT, parentheses | Combined conditions. Use version 7 so the OR does not mix with the AND outside the parentheses. |
| 8 ★ step-by-step query | List endpoints with optional filters. |

**Recommendation:** version 1 for fixed conditions, version 8 for user filters. Values always go through `?`; never join them into the SQL string with `+` (SQL injection). `Find` never returns `ErrRecordNotFound`; when there is no data you get an empty slice with `err == nil`.

## Choose columns (SELECT)

**What it is for:** API responses that need only a few columns, dropdowns (id + name), a list of emails to send notifications to.

```go
// input: none
var users []User
var views []UserView
var emails, names []string

// 1. list the columns
err := db.Select("id", "name").Find(&users).Error
// SELECT id,name FROM users            <- the other User fields hold zero values

// 2. small struct: columns are picked automatically from the struct fields
err = db.Model(&User{}).Find(&views).Error
// SELECT users.id,users.name FROM users

// 3. one column into a slice
err = db.Model(&User{}).Pluck("email", &emails).Error
// SELECT email FROM users

// 4. one column without duplicates
err = db.Model(&User{}).Distinct().Pluck("name", &names).Error
// SELECT DISTINCT name FROM users
```

| Version | Use it for |
| --- | --- |
| 1 `Select` | Occasionally. The result is still a full `User` with empty fields, so it is easy to mistake for real data. |
| 2 ★ small struct | API responses. The columns fetched are clear from the type. |
| 3 ★ `Pluck` | Only one column is needed (`[]string`, `[]uint`). |
| 4 `Distinct` | A list of unique values, such as a list of cities. |

**Recommendation:** a small struct (version 2) for data sent out, `Pluck` for a single column.

## Ordering and pagination

**What it is for:** newest items first, pages 1, 2, 3 in an admin table, infinite scroll.

```go
// input: page = page number (starts at 1), size = rows per page, lastID = last id of the previous page
var users []User

// 1. OFFSET
err := db.Order("created_at DESC").Order("id DESC").
	Limit(size).Offset((page - 1) * size).
	Find(&users).Error
// SELECT * FROM users ORDER BY created_at DESC,id DESC LIMIT 3 OFFSET 3   <- page 2, size 3

// 2. keyset (cursor)
err = db.Where("id < ?", lastID).Order("id DESC").Limit(size).Find(&users).Error
// SELECT * FROM users WHERE id < ? ORDER BY id DESC LIMIT 3
```

| Version | Use it for |
| --- | --- |
| 1 ★ OFFSET | Admin tables with page numbers. Easy, but slower the further the page. |
| 2 keyset | Infinite scroll and large data. Fast on any page, but cannot jump to a specific page. |

**Recommendation:** OFFSET for most admin pages, keyset for feeds or tables with millions of rows. Always add a unique column (`id`) at the end of ORDER BY so the order does not shift between pages. Keyset is explained in trick 23 of [SQL Tips & Tricks: Indexes & Performance](#tips-sql--index-performa).

## Count, Group, and aggregation

**What it is for:** the total for pagination, users per company, reports.

```go
// input: minAge = minimum age
var total int64
var totals []CompanyTotal

// 1. count rows
err := db.Model(&User{}).Where("age >= ?", minAge).Count(&total).Error
// SELECT count(*) FROM users WHERE age >= ?

// 2. GROUP BY + HAVING into a struct
err = db.Model(&User{}).
	Select("company_id, COUNT(*) AS total").
	Group("company_id").
	Having("COUNT(*) > ?", 0).
	Scan(&totals).Error
// SELECT company_id, COUNT(*) AS total FROM users GROUP BY company_id HAVING COUNT(*) > ?
```

**Recommendation:** `Count` for the number of rows. For SUM, AVG, and GROUP BY, use `Select(...)` + `Scan` into a struct whose field names match the aliases (`total` → `Total`). Details in [Aggregation](#gorm--aggregation).

## Get related data

**What it is for:** a list of users with their company name, a user detail page with their orders.

```go
// input: minTotal = minimum order total, companyName = company name
var users []User

// 1. Preload: a separate query per relation
err := db.Preload("Company").Find(&users).Error
// SELECT * FROM users
// SELECT * FROM companies WHERE companies.id IN (...)

// 2. Preload with a condition
err = db.Preload("Orders", "total > ?", minTotal).Find(&users).Error
// SELECT * FROM users
// SELECT * FROM orders WHERE orders.user_id IN (...) AND total > ?

// 3. Joins: one query with LEFT JOIN (belongs-to / has-one only)
err = db.Joins("Company").Where("Company.name = ?", companyName).Find(&users).Error
// SELECT users.id,...,Company.id AS Company__id,Company.name AS Company__name
// FROM users LEFT JOIN companies Company ON users.company_id = Company.id WHERE Company.name = ?

// 4. InnerJoins: only users that have a company
err = db.InnerJoins("Company").Find(&users).Error
// ... FROM users INNER JOIN companies Company ON users.company_id = Company.id

// 5. manual JOIN: filter only, the relation is not filled
err = db.Joins("JOIN companies ON companies.id = users.company_id").
	Where("companies.name = ?", companyName).Find(&users).Error
// SELECT users.id,... FROM users JOIN companies ON companies.id = users.company_id WHERE companies.name = ?
```

| Version | Use it for |
| --- | --- |
| 1 ★ `Preload` | Has-many (`Orders`) and many-to-many relations. One extra query per relation, not per row. |
| 2 `Preload` + condition | Fetching only part of the relation. All users are still returned. |
| 3 ★ `Joins("Relation")` | Belongs-to/has-one relations, especially when you filter or sort by a relation column. |
| 4 `InnerJoins` | Like version 3, but rows without the relation are dropped. |
| 5 JOIN string | Filtering by another table without needing its data. |

**Recommendation:** `Joins` for single relations (Company), `Preload` for many relations (Orders). Details in [Preload & Joins](#gorm--preload-joins).

## Update

**What it is for:** editing a profile, changing an order status, reducing stock, activating many accounts at once.

```go
// input: user = a User already loaded (ID set), id = user id, name = new name, age = new age
// 1. save ALL columns
user.Age = age
err := db.Save(&user).Error
// UPDATE users SET name=?,email=?,age=?,active=?,company_id=?,created_at=?,updated_at=?,deleted_at=? WHERE id = ?
// if user.ID = 0, Save becomes an INSERT

// 2. one column
err = db.Model(&user).Update("name", name).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?

// 3. several columns from a struct: zero values are IGNORED
err = db.Model(&user).Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?            <- age is not changed

// 4. several columns from a map: zero values are saved too
err = db.Model(&user).Updates(map[string]any{"name": name, "age": 0}).Error
// UPDATE users SET age=?,name=?,updated_at=? WHERE id = ?

// 5. struct + Select: only the listed columns, zero values are saved too
err = db.Model(&user).Select("name", "age").Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,age=?,updated_at=? WHERE id = ?

// 6. by condition (without loading the row first)
err = db.Model(&User{}).Where("id = ?", id).Update("name", name).Error
err = db.Model(&User{}).Where("active = ?", false).Update("active", true).Error
// UPDATE users SET active=?,updated_at=? WHERE active = ?

// 7. compute in the database
err = db.Model(&user).Update("age", gorm.Expr("age + ?", 1)).Error
// UPDATE users SET age=age + 1,updated_at=? WHERE id = ?

// 8. without updated_at and without hooks
err = db.Model(&user).UpdateColumn("age", age).Error
// UPDATE users SET age=? WHERE id = ?
```

| Version | Use it for |
| --- | --- |
| 1 `Save` | Forms that send every field. Columns left empty are overwritten with zero values, so it is only safe when the struct was loaded from the database first. |
| 2 ★ `Update` | Changing one column. |
| 3 `Updates(struct)` | Patches from input, as long as no field needs to become 0/""/false. |
| 4 ★ `Updates(map)` | Patches whose values can be zero (`active: false`). |
| 5 `Select` + `Updates(struct)` | Keeping the struct but zero values must be saved. |
| 6 ★ `Where` + `Update` | Updating many rows, or updating by id without a SELECT first. |
| 7 ★ `gorm.Expr` | Counters, balances, stock. Safe from race conditions because the math happens in the database. |
| 8 `UpdateColumn(s)` | Internal updates that must not change `updated_at` (such as a view count). |

**Recommendation:** `Updates(map)` or `Update` for API edits, `gorm.Expr` for numbers that go up or down. Avoid `Save` unless the struct was just loaded from the database. An update without a `Where` and without a primary key is rejected with the error `WHERE conditions required` (`gorm.ErrMissingWhereClause`). Details in [Update & Delete](#gorm--update-delete).

## Delete

**What it is for:** deleting an account, removing a cart item, cleaning up old data.

```go
// input: user = a User with ID set, id = user id, ids = []uint
var users []User

// 1. soft delete (the model has DeletedAt): only fills deleted_at
err := db.Delete(&user).Error
// UPDATE users SET deleted_at=? WHERE users.id = ? AND users.deleted_at IS NULL

// 2. by id or list of ids
err = db.Delete(&User{}, id).Error
err = db.Delete(&User{}, ids).Error
// UPDATE users SET deleted_at=? WHERE users.id IN (?,?)

// 3. by condition
err = db.Where("active = ?", false).Delete(&User{}).Error
// UPDATE users SET deleted_at=? WHERE active = ?

// 4. include soft-deleted rows
err = db.Unscoped().Find(&users).Error
// SELECT * FROM users          <- without deleted_at IS NULL

// 5. permanent delete
err = db.Unscoped().Delete(&User{}, id).Error
// DELETE FROM users WHERE users.id = ?
```

| Version | Use it for |
| --- | --- |
| 1 ★ `Delete(&user)` | Deleting a row you already loaded. |
| 2 ★ `Delete(&User{}, id)` | Deleting by the id from the URL without a SELECT first. |
| 3 `Where` + `Delete` | Deleting many rows at once. |
| 4 `Unscoped().Find` | A "trash" or audit page. |
| 5 `Unscoped().Delete` | Permanent deletes, such as personal-data removal requests or a cleanup cron. |

**Recommendation:** use soft delete (`gorm.DeletedAt`) for important data so it can be restored. Without a `DeletedAt` field, versions 1 to 3 become a plain `DELETE FROM`. A delete without a condition is also rejected with `WHERE conditions required`.

## Raw SQL

**What it is for:** queries that are hard to write with GORM methods: CTEs, window functions, UNION, or tuned SQL.

```go
// input: minAge = minimum age, name = name, email = email
var views []UserView

// 1. SELECT into a struct
err := db.Raw("SELECT id, name FROM users WHERE age > ?", minAge).Scan(&views).Error

// 2. named parameters
err = db.Raw("SELECT id, name FROM users WHERE name = @name OR email = @email",
	sql.Named("name", name), sql.Named("email", email)).Scan(&views).Error

// 3. INSERT / UPDATE / DELETE
res := db.Exec("UPDATE users SET active = ? WHERE age < ?", false, minAge)
// res.RowsAffected = number of rows changed
```

**Recommendation:** `Raw(...).Scan` for SELECT, `Exec` for commands that change data. Raw SQL does not add `deleted_at IS NULL` by itself, so write that condition yourself when needed. Details in [Raw SQL](#gorm--raw-sql).

## Transaction

**What it is for:** several queries that must all succeed or all be cancelled: checkout (create order + reduce stock), balance transfers.

```go
// input: order = new Order, userID = user id
// 1. callback: commits automatically on return nil, rolls back on a returned error or panic
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&order).Error; err != nil {
		return err
	}
	return tx.Model(&User{}).Where("id = ?", userID).Update("age", gorm.Expr("age + ?", 1)).Error
})

// 2. manual: you write Commit and Rollback yourself
tx := db.Begin()
err = tx.Create(&order).Error
if err == nil {
	err = tx.Model(&User{}).Where("id = ?", userID).Update("age", gorm.Expr("age + ?", 1)).Error
}
if err != nil {
	tx.Rollback()
} else {
	err = tx.Commit().Error
}
```

| Version | Use it for |
| --- | --- |
| 1 ★ `db.Transaction` | Almost every case. You cannot forget Commit or Rollback. |
| 2 `Begin` / `Commit` | A transaction opened and closed in different functions. Easy to forget the Rollback. |

**Recommendation:** `db.Transaction`. Inside the callback, always use `tx`, not `db`. Queries through `db` run outside the transaction and are not rolled back. Details in [Transaction](#gorm--transaction).
