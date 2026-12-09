GORM is built so our Go code **does not depend on the database**. Almost all the code in the earlier chapters (`Create`, `Where`, `First`, `Preload`, `Transaction`, and so on) works as is on both MySQL and PostgreSQL.

Only a few parts "at the edges" differ. This chapter goes through them one by one, so that if you ever switch databases, you know what to check.

All SQL in this chapter is real output from GORM v1.31.2 with the drivers `gorm.io/driver/mysql` v1.6.0 and `gorm.io/driver/postgres` v1.6.3, produced in **DryRun** mode (GORM only builds the SQL, it does not run it). How to try it yourself is at the end of the chapter.

## Quick summary

| Part | Same or different? | What to do |
| --- | --- | --- |
| GORM methods (`Create`, `Where`, `First`, `Update`, `Preload`, `Transaction`, ...) | same | nothing |
| The `?` in `Where("email = ?", ...)` | same | keep writing `?`, the driver converts it |
| Quoting of table/column names GORM generates | adjusted automatically | nothing |
| Driver import and DSN format | **different** | change the driver and DSN |
| SQL you write yourself inside a string | **different** | write it for that database, or use standard SQL |
| Upsert (`clause.OnConflict`) | behaves **differently** | see the Upsert section |
| `clause.Returning` | **different** | MySQL ignores it |
| Column types from `AutoMigrate` | **different** | check the `size` and `type` tags |
| Database error codes | **different** | turn on `TranslateError` |
| Database behaviour (upper/lower case, transactions) | **different** | retest the affected queries |

## 1. Driver and DSN

This is the only part that **always** changes. Each database has its own driver package and its own DSN (connection address) format.

```bash
go get gorm.io/driver/mysql      # for MySQL
go get gorm.io/driver/postgres   # for PostgreSQL
```

```go
// MySQL
import "gorm.io/driver/mysql"

dsn := "root:PASSWORD@tcp(127.0.0.1:3306)/belajar?charset=utf8mb4&parseTime=True&loc=Local"
db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{})

// PostgreSQL
import "gorm.io/driver/postgres"

dsn := "host=127.0.0.1 user=postgres password=PASSWORD dbname=belajar port=5432 sslmode=disable TimeZone=Asia/Jakarta"
db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
```

| | MySQL | PostgreSQL |
| --- | --- | --- |
| DSN shape | `user:pass@tcp(host:port)/db?param=value` | space-separated `key=value` (or `postgres://user:pass@host:port/db`) |
| Default port | `3306` | `5432` |
| To read time columns as `time.Time` | `parseTime=True` is required | automatic |
| Time zone | `loc=Local` | `TimeZone=Asia/Jakarta` |
| SSL | no need to write it for local | local is usually `sslmode=disable` |

If the app needs to run on both databases, pick the driver from config:

```go
func OpenConnection(driver, dsn string) (*gorm.DB, error) {
	var dialector gorm.Dialector
	switch driver {
	case "mysql":
		dialector = mysql.Open(dsn)
	case "postgres":
		dialector = postgres.Open(dsn)
	default:
		return nil, fmt.Errorf("unknown driver: %s", driver)
	}

	return gorm.Open(dialector, &gorm.Config{
		TranslateError: true, // duplicate errors etc. become the same on both databases
	})
}
```

The rest of the code (repository, service) does not need to know which database is used.

## 2. SQL that GORM generates: adjusted automatically

For queries **GORM builds**, you don't have to think about the differences. The Go code is exactly the same:

```go
db.Where("email = ?", "jason@mail.com").First(&user)
db.Create(&User{Name: "Jason", Email: "jason@mail.com"})
```

The generated SQL:

```text
MySQL:
SELECT * FROM `users` WHERE email = ? ORDER BY `users`.`id` LIMIT ?
INSERT INTO `users` (`name`,`email`,`bio`,`balance`,`created_at`) VALUES (?,?,?,?,?)

PostgreSQL:
SELECT * FROM "users" WHERE email = $1 ORDER BY "users"."id" LIMIT $2
INSERT INTO "users" ("name","email","bio","balance","created_at") VALUES ($1,$2,$3,$4,$5) RETURNING "id"
```

What gets adjusted automatically:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Value slots (placeholders) | `?` | `$1`, `$2`, ... (you still write `?`, the driver converts it) |
| Quoting table/column names | `` `users` `` (backtick) | `"users"` (double quotes) |
| Getting the ID after insert | MySQL's "last insert id" feature | `RETURNING "id"` |

The end result is the same: after `db.Create(&user)`, `user.ID` is filled on both databases.

## 3. SQL you write yourself: not translated

This is the most common source of problems. GORM **does not read the contents of strings** you write. Whatever is inside the quotes is sent to the database as is. This applies to:

- `db.Raw("...")` and `db.Exec("...")`
- `Where("...")`, `Select("...")`, `Order("...")`, `Group("...")`, `Having("...")`, `Joins("...")`
- `gorm.Expr("...")`

Common differences:

| Need | MySQL | PostgreSQL | Works on both |
| --- | --- | --- | --- |
| replace NULL with another value | `IFNULL(x, 0)` | `COALESCE(x, 0)` | `COALESCE(x, 0)` |
| format a date | `DATE_FORMAT(created_at, '%Y-%m')` | `to_char(created_at, 'YYYY-MM')` | none, format it in Go |
| join text | `CONCAT(a, ' ', b)` | `CONCAT(a, ' ', b)` or `a \|\| ' ' \|\| b` | `CONCAT(a, ' ', b)` |
| search text ignoring upper/lower case | `LIKE` (usually already ignores case) | `ILIKE` | `LOWER(name) LIKE LOWER(?)` |
| quote a column name | `` `order` `` | `"order"` | avoid it, use `clause` (see below) |
| read a JSON value | `JSON_EXTRACT(data, '$.city')` | `data->>'city'` | `datatypes.JSONQuery` (section 7) |

**Tip:** if you want the code to run on both databases, use standard SQL functions (`COALESCE`, `CASE`, `LOWER`, `CONCAT`), and do date or text formatting in Go.

### Gotcha: quoting a column name yourself

A column named `order` is a reserved word in SQL, so it must be quoted. If you write the quotes yourself in the string, the result only fits one database:

```go
db.Order(`"order" DESC`).Find(&users)
```

```text
MySQL:      SELECT * FROM `users` ORDER BY "order" DESC
PostgreSQL: SELECT * FROM "users" ORDER BY "order" DESC
```

On PostgreSQL this is correct. On MySQL, `"order"` is read as **plain text**, not a column name. The query does not fail, but the result is **not sorted** at all. Silent bugs like this are the hardest to find.

The fix: let GORM write the quotes, with `clause.OrderByColumn`:

```go
db.Order(clause.OrderByColumn{Column: clause.Column{Name: "order"}, Desc: true}).Find(&users)
```

```text
MySQL:      SELECT * FROM `users` ORDER BY `order` DESC
PostgreSQL: SELECT * FROM "users" ORDER BY "order" DESC
```

## 4. Upsert (`clause.OnConflict`)

Upsert means "insert, but if the row already exists, update it instead". The GORM code is the same:

```go
db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "email"}},       // if email clashes...
	DoUpdates: clause.AssignmentColumns([]string{"name"}), // ...update the name column
}).Create(&user)
```

The generated SQL:

```text
MySQL:
INSERT INTO `users` (...) VALUES (?,?,?,?,?) ON DUPLICATE KEY UPDATE `name`=VALUES(`name`)

PostgreSQL:
INSERT INTO "users" (...) VALUES ($1,$2,$3,$4,$5) ON CONFLICT ("email") DO UPDATE SET "name"="excluded"."name" RETURNING "id"
```

The differences:

- **MySQL ignores `Columns`.** The MySQL SQL does not mention `email` at all. The update happens on a clash in **any** unique key (primary key, email, username, etc.).
- **PostgreSQL uses `Columns`.** The update only happens when the clash is on `email`. That column also **must** have a unique index or unique constraint. Otherwise PostgreSQL rejects the query.

`DoNothing: true` (skip if it already exists) also looks different:

```text
MySQL:      ... ON DUPLICATE KEY UPDATE `id`=`id`
PostgreSQL: ... ON CONFLICT DO NOTHING RETURNING "id"
```

MySQL has no "do nothing", so GORM uses the trick of setting `id` to its own value.

## 5. `clause.Returning`: ignored on MySQL

`RETURNING` makes the database send back the latest data right after an `UPDATE`, for example the balance after a deduction:

```go
var user User
db.Model(&user).Clauses(clause.Returning{}).
	Where("id = ?", 1).
	Update("balance", gorm.Expr("balance - ?", 10))
```

```text
MySQL:      UPDATE `users` SET `balance`=balance - ? WHERE id = ?
PostgreSQL: UPDATE "users" SET "balance"=balance - $1 WHERE id = $2 RETURNING *
```

MySQL has no `RETURNING`, so GORM **silently drops it**. There is no error, but `user` does not get the latest balance. On MySQL, read the data again with `First` after the update (inside a transaction if needed).

## 6. Column types from `AutoMigrate`

If you don't write `type:` in the tag, GORM picks the column type, and the choice differs per database. The result for this struct:

```go
type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:191;uniqueIndex"`
	Bio       string
	Active    bool
	Balance   float64
	Order     int
	CreatedAt time.Time
}
```

| Go field | MySQL | PostgreSQL |
| --- | --- | --- |
| `ID uint` | `bigint unsigned AUTO_INCREMENT` | `bigserial` |
| `Name string` + `size:100` | `varchar(100)` | `varchar(100)` |
| `Bio string` (no `size`) | `longtext` | `text` |
| `Active bool` | `boolean` (in MySQL the same as `tinyint(1)`) | `boolean` |
| `Balance float64` | `double` | `decimal` |
| `Order int` | `bigint` | `bigint` |
| `CreatedAt time.Time` | `datetime(3) NULL` | `timestamptz` |

What to watch out for:

- **A `string` without `size` becomes `longtext` on MySQL.** MySQL cannot create a normal index on a `longtext` column. So a `string` column with `index` or `uniqueIndex` **must** have a `size`, for example `size:191`, so it becomes a `varchar`. On PostgreSQL, `text` can be indexed without trouble. To be safe on both, always give indexed columns a `size`.
- **Don't use `float64` for money.** On MySQL it becomes `double`, which can round numbers. For money, write it explicitly: `gorm:"type:decimal(15,2)"`, which is the same on both databases.
- **The `type:` tag is database-specific.** `type:enum('a','b')` and `type:datetime` only exist on MySQL. `type:jsonb` and `type:uuid` only exist on PostgreSQL. If you want it to work on both, use types that exist on both (`varchar(n)`, `text`, `decimal(p,s)`, `bigint`, `boolean`).

## 7. JSON columns

The JSON column type differs: `json` on MySQL, `jsonb` on PostgreSQL. The `gorm.io/datatypes` package adjusts it automatically:

```go
import "gorm.io/datatypes"

type Product struct {
	ID         uint
	Name       string
	Attributes datatypes.JSON // MySQL: JSON, PostgreSQL: JSONB
}

db.Where(datatypes.JSONQuery("attributes").Equals("Jakarta", "city")).Find(&products)
```

```text
MySQL:      SELECT * FROM `products` WHERE JSON_EXTRACT(`attributes`,?) = ?               [$.city Jakarta]
PostgreSQL: SELECT * FROM "products" WHERE json_extract_path_text("attributes"::json,$1) = $2   [city Jakarta]
```

The Go code is the same, and the SQL is adjusted. Compare that with writing `Where("attributes->>'city' = ?", ...)` yourself, which only works on PostgreSQL.

## 8. Database errors

Each database has its own error codes. For example, a duplicate email (duplicate key):

| | MySQL | PostgreSQL |
| --- | --- | --- |
| duplicate key | error number `1062` | code `23505` |
| foreign key not found | error number `1452` | code `23503` |

If you check these codes directly, the code has to differ per database. With `TranslateError: true`, both become the same GORM error:

```go
db, err := gorm.Open(dialector, &gorm.Config{TranslateError: true})

err := db.Create(&user).Error
if errors.Is(err, gorm.ErrDuplicatedKey) {
	// email already registered (MySQL or PostgreSQL)
}
if errors.Is(err, gorm.ErrForeignKeyViolated) {
	// the related row does not exist
}
```

`TranslateError` test results:

| Database | Error code | Translated to | Test result |
| --- | --- | --- | --- |
| MySQL | 1062 | `gorm.ErrDuplicatedKey` | ✓ |
| PostgreSQL | 23505 | `gorm.ErrDuplicatedKey` | ✓ |
| MySQL | 1452 | `gorm.ErrForeignKeyViolated` | ✓ |
| PostgreSQL | 23503 | `gorm.ErrForeignKeyViolated` | ✓ |

## 9. Same code, possibly different results

This part is not about GORM, but about how each database behaves. The GORM code is exactly the same, but the results can differ. The full explanation is in the MySQL and PostgreSQL notes.

| Case | MySQL | PostgreSQL |
| --- | --- | --- |
| `Where("name LIKE ?", "jason%")` | usually does **not** care about upper/lower case (`Jason` is found too) | **does** care (`Jason` is not found). Use `ILIKE` or `LOWER(...)` |
| One query fails inside `db.Transaction` and the error is ignored | the next queries still run | **every** next query is rejected: `current transaction is aborted` |
| Default transaction isolation level | `REPEATABLE READ` | `READ COMMITTED` |
| `Order("score DESC")` with `NULL` values | `NULL` at the bottom | `NULL` at the top |

An example of the first case and the safe way to write it:

```go
db.Where("name LIKE ?", "jason%").Find(&users)        // MySQL: Jason matches. PostgreSQL: no
db.Where("name ILIKE ?", "jason%").Find(&users)       // PostgreSQL only: ignores case
db.Where("LOWER(name) LIKE ?", "jason%").Find(&users) // behaves the same on both databases
```

An example of the second case, which confuses people most when moving to PostgreSQL:

```go
db.Transaction(func(tx *gorm.DB) error {
	tx.Create(&Category{Name: "Makanan"}) // say it fails: duplicate, and the error is not checked
	tx.Create(&Category{Name: "Minuman"}) // MySQL: succeeds. PostgreSQL: rejected
	return nil
})
```

The safe rule is the same on both databases: **always check the error of every query inside a transaction**, and `return err` right away if it fails.

## 10. Gotcha: one `gorm.Config` for two connections

If the app opens connections to MySQL **and** PostgreSQL at the same time, don't share one `*gorm.Config` variable between them:

```go
cfg := &gorm.Config{}
mysqlDB, _ := gorm.Open(mysql.Open(dsnMySQL), cfg)
pgDB, _ := gorm.Open(postgres.Open(dsnPG), cfg) // WRONG: cfg is reused
```

`gorm.Open` stores the driver inside that config. When it is used for the second connection, the first connection "changes" too. In testing, `mysqlDB` started generating PostgreSQL-style SQL (`"products"`, `$1`). Create a new config for each connection:

```go
mysqlDB, _ := gorm.Open(mysql.Open(dsnMySQL), &gorm.Config{})
pgDB, _ := gorm.Open(postgres.Open(dsnPG), &gorm.Config{})
```

## Checklist for moving from MySQL to PostgreSQL

1. Change the driver (`gorm.io/driver/postgres`) and the DSN.
2. Find every hand-written SQL string: `Raw`, `Exec`, `Where("...")`, `Select("...")`, `Order("...")`, `Group("...")`, `Joins("...")`, `gorm.Expr`. Replace MySQL-only functions (`IFNULL`, `DATE_FORMAT`, backticks, `JSON_EXTRACT`).
3. Check the `type:` tags in your structs. Replace MySQL-only types (`enum`, `datetime`, `json`).
4. Check every `clause.OnConflict`: make sure the columns in `Columns` have a unique index.
5. Turn on `TranslateError: true` and use `errors.Is(err, gorm.ErrDuplicatedKey)` instead of checking MySQL error numbers.
6. Retest text searches (`LIKE`), sorting with `NULL` values, and transactions that might ignore an error.

## Try it yourself with DryRun

This program prints the SQL for both databases **without** needing a running MySQL or PostgreSQL:

```go
package main

import (
	"fmt"
	"time"

	"gorm.io/driver/mysql"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/clause"
)

type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:191;uniqueIndex"`
	Bio       string
	Balance   float64
	CreatedAt time.Time
}

// DryRun: GORM only builds the SQL, it does not run it.
// Port 1 is used on purpose so it never connects to a real database.
func dryRun(d gorm.Dialector) *gorm.DB {
	db, err := gorm.Open(d, &gorm.Config{
		DryRun:                 true,
		DisableAutomaticPing:   true,
		SkipDefaultTransaction: true, // without this, Create/Update still try to connect for BEGIN
	})
	if err != nil {
		panic(err)
	}
	return db
}

func main() {
	dbs := []struct {
		name string
		db   *gorm.DB
	}{
		{"mysql", dryRun(mysql.New(mysql.Config{DSN: "u:p@tcp(127.0.0.1:1)/db", SkipInitializeWithVersion: true}))},
		{"postgres", dryRun(postgres.Open("host=127.0.0.1 port=1 user=u dbname=db sslmode=disable"))},
	}

	for _, x := range dbs {
		var user User
		fmt.Println("=====", x.name)

		stmt := x.db.Where("email = ?", "jason@mail.com").First(&user).Statement
		fmt.Println(stmt.SQL.String())

		stmt = x.db.Create(&User{Name: "Jason", Email: "jason@mail.com"}).Statement
		fmt.Println(stmt.SQL.String())

		stmt = x.db.Clauses(clause.OnConflict{
			Columns:   []clause.Column{{Name: "email"}},
			DoUpdates: clause.AssignmentColumns([]string{"name"}),
		}).Create(&User{Name: "Jason", Email: "jason@mail.com"}).Statement
		fmt.Println(stmt.SQL.String())
	}
}
```

```text
===== mysql
SELECT * FROM `users` WHERE email = ? ORDER BY `users`.`id` LIMIT ?
INSERT INTO `users` (`name`,`email`,`bio`,`balance`,`created_at`) VALUES (?,?,?,?,?)
INSERT INTO `users` (`name`,`email`,`bio`,`balance`,`created_at`) VALUES (?,?,?,?,?) ON DUPLICATE KEY UPDATE `name`=VALUES(`name`)
===== postgres
SELECT * FROM "users" WHERE email = $1 ORDER BY "users"."id" LIMIT $2
INSERT INTO "users" ("name","email","bio","balance","created_at") VALUES ($1,$2,$3,$4,$5) RETURNING "id"
INSERT INTO "users" ("name","email","bio","balance","created_at") VALUES ($1,$2,$3,$4,$5) ON CONFLICT ("email") DO UPDATE SET "name"="excluded"."name" RETURNING "id"
```

**DryRun gotcha:** without `SkipDefaultTransaction: true`, `Create` and `Update` still try to connect to the database to open a transaction, even with `DryRun` on. With a DSN pointing at a real database, this program could end up connecting.

**In short:** GORM code is almost 100% the same. What changes when you switch databases: **driver + DSN**, **SQL you write yourself inside strings**, **`type:` tags**, and **upsert/returning** behaviour. Turn on `TranslateError`, then retest queries whose results depend on upper/lower case, `NULL`, or transactions.
