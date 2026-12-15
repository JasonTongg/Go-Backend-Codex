A quick-lookup summary of GORM syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Hover over a card (or tap it on a phone) to see what it is for.** Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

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

**Input:** `user` = one `User`, `users` = `[]User`, `n` = batch size, `name`, `email` = strings.

<div class="versions">

#### One row ★

Saves one row. Almost every case uses this. After Create, `user.ID`, `user.CreatedAt`, and `user.UpdatedAt` are filled in.

```go
err := db.Create(&user).Error
// INSERT INTO users (name,email,age,active,...)
// VALUES (...)
```

#### Many rows at once ★

Saves tens to hundreds of rows in a single query. Much faster than `Create` inside a loop.

```go
err := db.Create(&users).Error
// INSERT INTO users (...)
// VALUES (...),(...),(...)
```

#### Split into batches

For thousands of rows (imports). A single query that is too large can be rejected by MySQL because of the `max_allowed_packet` limit, so the data is sent `n` rows at a time.

```go
err := db.CreateInBatches(&users, n).Error
// n = 2, 3 rows:
// INSERT ... VALUES (...),(...)
// INSERT ... VALUES (...)
```

#### Only some columns

Fills only the listed columns. The other columns use the database DEFAULT.

```go
err := db.Select("Name", "Email").Create(&user).Error
// INSERT INTO users
// (name,email,created_at,updated_at)
// VALUES (...)
```

#### All except some columns

The opposite of `Select`: every column is filled except the listed ones. Also used to stop a relation from being saved, such as `Omit("Company")`.

```go
err := db.Omit("Age").Create(&user).Error
// INSERT INTO users (name,email,active,
// company_id,created_at,updated_at,deleted_at)
// VALUES (...)
```

#### From a map

For tables without a struct, such as many-to-many join tables. `created_at`/`updated_at` are not filled automatically, the ID is not written back, and hooks do not run.

```go
err := db.Model(&User{}).Create(map[string]any{
	"name":  name,
	"email": email,
}).Error
// INSERT INTO users (email,name) VALUES (...)
```

#### Get or create

For "get it if it exists, create it if not" data such as tags or categories. It runs as two queries, so it can create duplicates when called at the same time.

```go
err := db.Where(User{Email: email}).
	Attrs(User{Name: name}).
	FirstOrCreate(&user).Error
// SELECT * FROM users WHERE users.email = ?
//   ORDER BY users.id LIMIT 1
// if not found: INSERT INTO users ...
```

#### Upsert

For data sync: insert, or update when the email already exists. One query, so it is safe under concurrent calls. The column must be UNIQUE. Details in [Clause](#gorm--clause).

```go
err := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "email"}},
	DoUpdates: clause.AssignmentColumns([]string{"name", "age"}),
}).Create(&user).Error
// INSERT ... ON DUPLICATE KEY UPDATE
// name=VALUES(name),age=VALUES(age)
```

</div>

**Recommendation:** use "One row" or "Many rows at once". For "create if missing" that can be called concurrently, use upsert instead of `FirstOrCreate`.

If the struct has a filled relation (for example `user.Company.Name`), `Create` saves the relation first: `INSERT INTO companies (name) VALUES (...) ON DUPLICATE KEY UPDATE id=id`, then fills `company_id` on the user. Use `Omit("Company")` if you do not want that.

## Get one row

**What it is for:** detail pages (`GET /users/:id`), login (look up by email), checking whether a row exists.

**Input:** `id` = user id, `email` = email to look up. **Result:** `var user User`.

<div class="versions">

#### By id ★

The shortest way to look up by primary key.

```go
err := db.First(&user, id).Error
// SELECT * FROM users WHERE users.id = ?
//   ORDER BY users.id LIMIT 1
```

#### With a condition ★

Look up by another column. The `Where` form reads better when there is more than one condition.

```go
err := db.Where("email = ?", email).First(&user).Error
// SELECT * FROM users WHERE email = ?
//   ORDER BY users.id LIMIT 1
```

#### Condition inside First

Exactly the same as the `Where` version, just shorter. Good for a single condition.

```go
err := db.First(&user, "email = ?", email).Error
// SELECT * FROM users WHERE email = ?
//   ORDER BY users.id LIMIT 1
```

#### Without ORDER BY

For UNIQUE columns (such as email): there is only one match, so order does not matter and ORDER BY is not needed.

```go
err := db.Where("email = ?", email).Take(&user).Error
// SELECT * FROM users WHERE email = ? LIMIT 1
```

#### The last row

The row with the largest id, such as the latest order.

```go
err := db.Last(&user).Error
// SELECT * FROM users
//   ORDER BY users.id DESC LIMIT 1
```

</div>

**Recommendation:** `First`. All three (`First`, `Take`, `Last`) return the error `gorm.ErrRecordNotFound` when there is no row. Check it with `errors.Is(err, gorm.ErrRecordNotFound)` to answer with a 404.

Be careful when reusing a variable: if `user.ID` already holds 3, `db.First(&user)` becomes `WHERE users.id = 3`. Use a new variable (`var user User`) for each lookup.

## Get many rows with conditions

**What it is for:** list pages, search, filters from the query string (`?active=true&min_age=18`).

**Input:** `minAge` = minimum age, `name` = name, `ids` = `[]uint`, `kw` = keyword. **Result:** `var users []User`.

<div class="versions">

#### String with ? ★

Works for any condition (`>`, `<`, `BETWEEN`, SQL functions). The clearest and most flexible. Values always go through `?`; never join them in with `+` (SQL injection).

```go
err := db.Where("age >= ? AND active = ?", minAge, true).
	Find(&users).Error
// SELECT * FROM users
//   WHERE (age >= ? AND active = ?)
```

#### Struct

For `=` matches. Zero-value fields (`0`, `""`, `false`) are **ignored**, so do not use it to filter on `false` or `0`.

```go
err := db.Where(&User{Name: name, Age: 0}).Find(&users).Error
// SELECT * FROM users WHERE users.name = ?
// age = 0 is gone from the WHERE
```

#### Map

For `=` matches whose values can be zero. Every key is used.

```go
err := db.Where(map[string]any{"name": name, "age": 0}).
	Find(&users).Error
// SELECT * FROM users
//   WHERE (users.age = ? AND users.name = ?)
```

#### IN

For a list of ids from input or from another query. GORM turns the slice into `(?,?,?)`.

```go
err := db.Where("id IN ?", ids).Find(&users).Error
// SELECT * FROM users WHERE id IN (?,?,?)
```

#### List of primary keys

A short form of IN, for the primary key only.

```go
err := db.Find(&users, ids).Error
// SELECT * FROM users WHERE users.id IN (?,?,?)
```

#### LIKE

For text search. The `%` goes in the value, not in the SQL string.

```go
err := db.Where("name LIKE ?", "%"+kw+"%").Find(&users).Error
// SELECT * FROM users WHERE name LIKE ?
```

#### OR

Either condition matches. GORM wraps the conditions in parentheses.

```go
err := db.Where("active = ?", false).
	Or("age < ?", minAge).Find(&users).Error
// SELECT * FROM users
//   WHERE (active = ? OR age < ?)
```

#### NOT

The opposite of a condition.

```go
err := db.Not("active = ?", true).Find(&users).Error
// SELECT * FROM users WHERE NOT active = ?
```

#### Parentheses: AND (... OR ...)

Combined conditions. A `Where` that holds `db.Where(...)` becomes one pair of parentheses, so the OR does not mix with the AND outside it.

```go
err := db.Where("active = ?", true).
	Where(db.Where("age < ?", minAge).
		Or("name LIKE ?", "%"+kw+"%")).
	Find(&users).Error
// SELECT * FROM users WHERE active = ?
//   AND (age < ? OR name LIKE ?)
```

#### Optional filters ★

For list endpoints with user filters: a `Where` is added only when its input is set.

```go
q := db.Model(&User{})
if name != "" {
	q = q.Where("name = ?", name)
}
err := q.Where("age >= ?", minAge).Find(&users).Error
// SELECT * FROM users WHERE name = ? AND age >= ?
```

</div>

**Recommendation:** a string with `?` for fixed conditions, optional filters for user input. `Find` never returns `ErrRecordNotFound`; when there is no data you get an empty slice with `err == nil`.

## Choose columns (SELECT)

**What it is for:** API responses that need only a few columns, dropdowns (id + name), a list of emails to send notifications to.

**Result:** `var users []User`, `var views []UserView`, `var emails, names []string`.

<div class="versions">

#### List the columns

Only occasionally. The result is still a full `User` with the other fields holding zero values, so it is easy to mistake for real data.

```go
err := db.Select("id", "name").Find(&users).Error
// SELECT id,name FROM users
```

#### Small struct ★

For API responses. GORM picks the columns automatically from the `UserView` fields, so the columns fetched are clear from the type.

```go
err := db.Model(&User{}).Find(&views).Error
// SELECT users.id,users.name FROM users
```

#### One column into a slice ★

When you need only one column, the result is directly a `[]string` or `[]uint`.

```go
err := db.Model(&User{}).Pluck("email", &emails).Error
// SELECT email FROM users
```

#### Without duplicates

A list of unique values, such as a list of cities for a filter.

```go
err := db.Model(&User{}).Distinct().
	Pluck("name", &names).Error
// SELECT DISTINCT name FROM users
```

</div>

**Recommendation:** a small struct for data sent out, `Pluck` for a single column.

## Ordering and pagination

**What it is for:** newest items first, pages 1, 2, 3 in an admin table, infinite scroll.

**Input:** `page` = page number (starts at 1), `size` = rows per page, `lastID` = last id on the previous page. **Result:** `var users []User`.

<div class="versions">

#### OFFSET ★

For admin tables with page numbers. Easy, but slower the further the page, because the database still reads every skipped row.

```go
err := db.Order("created_at DESC").Order("id DESC").
	Limit(size).Offset((page - 1) * size).
	Find(&users).Error
// page 2, size 3:
// SELECT * FROM users ORDER BY created_at DESC,id DESC
//   LIMIT 3 OFFSET 3
```

#### Keyset (cursor)

For infinite scroll and large data. Fast on any page, but cannot jump to a specific page. Explained in trick 23 of [SQL Tips & Tricks: Indexes & Performance](#tips-sql--index-performa).

```go
err := db.Where("id < ?", lastID).Order("id DESC").
	Limit(size).Find(&users).Error
// SELECT * FROM users WHERE id < ?
//   ORDER BY id DESC LIMIT 3
```

</div>

**Recommendation:** OFFSET for most admin pages, keyset for feeds or tables with millions of rows. Always add a unique column (`id`) at the end of ORDER BY so the order does not shift between pages.

## Count, Group, and aggregation

**What it is for:** the total for pagination, users per company, reports.

**Input:** `minAge` = minimum age. **Result:** `var total int64`, `var totals []CompanyTotal`.

<div class="versions">

#### Count rows ★

The number of rows that match a condition, such as the total for pagination.

```go
err := db.Model(&User{}).Where("age >= ?", minAge).
	Count(&total).Error
// SELECT count(*) FROM users WHERE age >= ?
```

#### GROUP BY into a struct ★

For SUM, AVG, COUNT per group. The struct field names must match the aliases (`total` → `Total`). Details in [Aggregation](#gorm--aggregation).

```go
err := db.Model(&User{}).
	Select("company_id, COUNT(*) AS total").
	Group("company_id").
	Having("COUNT(*) > ?", 0).
	Scan(&totals).Error
// SELECT company_id, COUNT(*) AS total FROM users
//   GROUP BY company_id HAVING COUNT(*) > ?
```

</div>

**Recommendation:** `Count` for the number of rows, `Select(...)` + `Scan` into a struct for other aggregates.

## Get related data

**What it is for:** a list of users with their company name, a user detail page with their orders.

**Input:** `minTotal` = minimum order total, `companyName` = company name. **Result:** `var users []User`.

<div class="versions">

#### Preload ★

For has-many (`Orders`) and many-to-many relations. GORM runs one extra query per relation, not per row.

```go
err := db.Preload("Company").Find(&users).Error
// SELECT * FROM users
// SELECT * FROM companies
//   WHERE companies.id IN (...)
```

#### Preload with a condition

Fetches only part of the relation. All users are still returned.

```go
err := db.Preload("Orders", "total > ?", minTotal).
	Find(&users).Error
// SELECT * FROM users
// SELECT * FROM orders
//   WHERE orders.user_id IN (...) AND total > ?
```

#### Joins ★

For belongs-to/has-one relations, especially when you filter or sort by a relation column. One query with LEFT JOIN, and `user.Company` is filled too.

```go
err := db.Joins("Company").
	Where("Company.name = ?", companyName).
	Find(&users).Error
// SELECT users.id,..., Company.id AS Company__id, ...
// FROM users LEFT JOIN companies Company
//   ON users.company_id = Company.id
// WHERE Company.name = ?
```

#### InnerJoins

Like `Joins`, but users without a company are dropped.

```go
err := db.InnerJoins("Company").Find(&users).Error
// ... FROM users INNER JOIN companies Company
//   ON users.company_id = Company.id
```

#### Manual JOIN

Filters by another table without needing its data. `user.Company` is not filled.

```go
err := db.Joins("JOIN companies ON companies.id = users.company_id").
	Where("companies.name = ?", companyName).
	Find(&users).Error
// SELECT users.id,... FROM users
//   JOIN companies ON companies.id = users.company_id
//   WHERE companies.name = ?
```

</div>

**Recommendation:** `Joins` for single relations (Company), `Preload` for many relations (Orders). Details in [Preload & Joins](#gorm--preload-joins).

## Update

**What it is for:** editing a profile, changing an order status, reducing stock, activating many accounts at once.

**Input:** `user` = a `User` already loaded (ID set), `id` = user id, `name` = new name, `age` = new age.

<div class="versions">

#### Save: all columns

Saves **every** column, including the ones you did not change. Empty columns are overwritten with zero values, so it is only safe when the struct was just loaded from the database. If `user.ID = 0`, `Save` becomes an INSERT.

```go
user.Age = age
err := db.Save(&user).Error
// UPDATE users SET name=?,email=?,age=?,active=?,
// company_id=?,created_at=?,updated_at=?,
// deleted_at=? WHERE id = ?
```

#### One column ★

Changes one column. `updated_at` is refreshed too.

```go
err := db.Model(&user).Update("name", name).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?
```

#### Several columns from a struct

For patches from input. Zero-value fields (`0`, `""`, `false`) are **ignored**, so you cannot set a column to zero this way.

```go
err := db.Model(&user).
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?
// age is not changed
```

#### Several columns from a map ★

For patches whose values can be zero (`active: false`). Every key is saved.

```go
err := db.Model(&user).
	Updates(map[string]any{"name": name, "age": 0}).Error
// UPDATE users SET age=?,name=?,updated_at=?
//   WHERE id = ?
```

#### Struct + Select

Keeps the struct, but only the listed columns are saved, zero values included.

```go
err := db.Model(&user).Select("name", "age").
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users SET name=?,age=?,updated_at=?
//   WHERE id = ?
```

#### By condition ★

Updates many rows, or updates by id without a SELECT first.

```go
err := db.Model(&User{}).Where("id = ?", id).
	Update("name", name).Error
// UPDATE users SET name=?,updated_at=? WHERE id = ?
```

#### Compute in the database ★

For counters, balances, and stock. Safe from race conditions because the database does the math, not Go.

```go
err := db.Model(&user).
	Update("age", gorm.Expr("age + ?", 1)).Error
// UPDATE users SET age=age + 1,updated_at=?
//   WHERE id = ?
```

#### Without updated_at

Internal updates that must not change `updated_at`, such as a view count. Hooks do not run either.

```go
err := db.Model(&user).UpdateColumn("age", age).Error
// UPDATE users SET age=? WHERE id = ?
```

</div>

**Recommendation:** `Updates(map)` or `Update` for API edits, `gorm.Expr` for numbers that go up or down. Avoid `Save` unless the struct was just loaded from the database. An update without a `Where` and without a primary key is rejected with the error `WHERE conditions required` (`gorm.ErrMissingWhereClause`). Details in [Update & Delete](#gorm--update-delete).

## Delete

**What it is for:** deleting an account, removing a cart item, cleaning up old data.

**Input:** `user` = a `User` with ID set, `id` = user id, `ids` = `[]uint`. **Result:** `var users []User`.

<div class="versions">

#### Delete a loaded row ★

Because the model has `DeletedAt`, this is a soft delete: the row stays, only `deleted_at` is filled.

```go
err := db.Delete(&user).Error
// UPDATE users SET deleted_at=?
//   WHERE users.id = ? AND users.deleted_at IS NULL
```

#### By id ★

Deletes by the id from the URL without a SELECT first. Also works with a list of ids.

```go
err := db.Delete(&User{}, id).Error
// UPDATE users SET deleted_at=? WHERE users.id = ?
err = db.Delete(&User{}, ids).Error
// ... WHERE users.id IN (?,?)
```

#### By condition

Deletes many rows at once.

```go
err := db.Where("active = ?", false).Delete(&User{}).Error
// UPDATE users SET deleted_at=? WHERE active = ?
```

#### Include deleted rows

For a "trash" or audit page. `Unscoped` removes `deleted_at IS NULL`.

```go
err := db.Unscoped().Find(&users).Error
// SELECT * FROM users
```

#### Permanent delete

Really removes the row, such as for personal-data removal requests or a cleanup cron.

```go
err := db.Unscoped().Delete(&User{}, id).Error
// DELETE FROM users WHERE users.id = ?
```

</div>

**Recommendation:** use soft delete (`gorm.DeletedAt`) for important data so it can be restored. Without a `DeletedAt` field, the first three versions become a plain `DELETE FROM`. A delete without a condition is also rejected with `WHERE conditions required`.

## Raw SQL

**What it is for:** queries that are hard to write with GORM methods: CTEs, window functions, UNION, or tuned SQL.

**Input:** `minAge` = minimum age, `name` = name, `email` = email. **Result:** `var views []UserView`.

<div class="versions">

#### SELECT into a struct ★

Any SELECT query, scanned into a struct.

```go
err := db.Raw("SELECT id, name FROM users WHERE age > ?",
	minAge).Scan(&views).Error
```

#### Named parameters

For long queries where a value is used more than once. Easier to read than many `?`.

```go
err := db.Raw("SELECT id, name FROM users WHERE name = @name OR email = @email",
	sql.Named("name", name), sql.Named("email", email)).
	Scan(&views).Error
```

#### INSERT / UPDATE / DELETE ★

For commands that change data. `res.RowsAffected` holds the number of rows changed.

```go
res := db.Exec("UPDATE users SET active = ? WHERE age < ?",
	false, minAge)
```

</div>

**Recommendation:** `Raw(...).Scan` for SELECT, `Exec` for commands that change data. Raw SQL does not add `deleted_at IS NULL` by itself, so write that condition yourself when needed. Details in [Raw SQL](#gorm--raw-sql).

## Transaction

**What it is for:** several queries that must all succeed or all be cancelled: checkout (create order + reduce stock), balance transfers.

**Input:** `order` = new `Order`, `userID` = user id.

<div class="versions">

#### Callback ★

Commits automatically when the function returns `nil`, rolls back when it returns an error or panics. You cannot forget Commit or Rollback. Inside it, always use `tx`, not `db`.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&order).Error; err != nil {
		return err
	}
	return tx.Model(&User{}).Where("id = ?", userID).
		Update("age", gorm.Expr("age + ?", 1)).Error
})
```

#### Manual

You write Commit and Rollback yourself. Only needed when the transaction is opened and closed in different functions. Easy to forget the Rollback.

```go
tx := db.Begin()
err := tx.Create(&order).Error
if err == nil {
	err = tx.Model(&User{}).Where("id = ?", userID).
		Update("age", gorm.Expr("age + ?", 1)).Error
}
if err != nil {
	tx.Rollback()
} else {
	err = tx.Commit().Error
}
```

</div>

**Recommendation:** `db.Transaction`. Queries through `db` (not `tx`) run outside the transaction and are not rolled back. Details in [Transaction](#gorm--transaction).
