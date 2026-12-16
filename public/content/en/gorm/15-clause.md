`clause` is the package `gorm.io/gorm/clause`. It holds ready-made pieces of SQL such as `ON CONFLICT`, `RETURNING`, and `FOR UPDATE`, which you can attach to a GORM query.

The regular methods (`Where`, `Order`, `Create`, ...) are enough for almost every query. You need `clause` only for things that have no method of their own:

- **Upsert:** insert, or update if the row already exists.
- **Getting the result right away** after `UPDATE` or `DELETE` (`RETURNING`).
- **Locking rows** inside a transaction (`FOR UPDATE`).
- **Column names that must be quoted**, for example a column named `order`.

```go
import "gorm.io/gorm/clause"
```

All SQL in this chapter is real output from GORM v1.31.2 with the drivers `gorm.io/driver/mysql` v1.6.0 and `gorm.io/driver/postgres` v1.6.3. It was produced in **DryRun** mode (GORM only builds the SQL, it does not run it). When MySQL and PostgreSQL differ, both are shown.

## Keyword list

Keywords marked ★ are used in [SQL Tips & Tricks](#tips-sql--pengantar).

| Keyword | What it is for |
| --- | --- |
| `db.Clauses(...)` ★ | Attaches a clause to a query |
| `clause.Column` ★ | A column name that GORM quotes |
| `clause.PrimaryKey`, `clause.CurrentTable` | The model's primary key and table, without writing them by hand |
| `clause.OrderByColumn` | `ORDER BY` with a safely quoted column name |
| `clause.OrderBy` | `ORDER BY` on several columns or with an expression |
| `clause.OnConflict` ★ | Upsert: `ON CONFLICT` / `ON DUPLICATE KEY UPDATE` |
| `clause.AssignmentColumns` | Content of `DoUpdates`: use the values from the new row |
| `clause.Assignments` ★ | Content of `DoUpdates`: your own values or formulas |
| `clause.Returning` ★ | `RETURNING`: get the changed rows back |
| `clause.Locking` ★ | `FOR UPDATE`, `FOR SHARE`, `NOWAIT`, `SKIP LOCKED` |
| `clause.Associations` | "All relations" for `Preload`, `Omit`, `Select` |
| `gorm.Expr`, `clause.Expr` ★ | A raw SQL piece with `?` |
| `clause.Eq`, `Neq`, `Gt`, `Gte`, `Lt`, `Lte`, `IN`, `Like` | `WHERE` conditions with a quoted column name |
| `clause.And`, `clause.Or`, `clause.Not` | Combining conditions |
| `clause.Insert{Modifier: "IGNORE"}` | `INSERT IGNORE` (MySQL only) |

## Models used

The examples in this chapter use the structs below. `Name` in `Product` and `Category` has a unique index, because upsert needs a unique column. One category has many products (has many), and each product has one category (belongs to).

```go
type Category struct {
	ID       uint
	Name     string `gorm:"size:100;uniqueIndex"`
	Products []Product
}

type Product struct {
	ID         uint
	Name       string `gorm:"size:100;uniqueIndex"`
	Stock      int
	Price      int64
	CategoryID uint
	Category   Category
}

type Job struct {
	ID     uint
	Status string
}
```

## `db.Clauses`

**What it is for:** the entry point for clauses that have no method of their own. You use it whenever you need:

- **Upsert** (`OnConflict`), when saving data that may already exist.
- **The result right after an `UPDATE` or `DELETE`** (`Returning`), for example the remaining balance.
- **Row locks** inside a transaction (`Locking`), for example when reducing stock.

`db.Clauses(...)` attaches one or more clauses to a query. Clauses is a **condition** (see [Method Order](#gorm--urutan-method)), so it can go anywhere before the action (`Find`, `Create`, `Update`, ...).

```go
// input: id = product id (1)
var p Product
err := db.Clauses(clause.Locking{Strength: "UPDATE"}).First(&p, id).Error
```

```text
MySQL:      SELECT * FROM `products` WHERE `products`.`id` = ? ORDER BY `products`.`id` LIMIT ? FOR UPDATE
PostgreSQL: SELECT * FROM "products" WHERE "products"."id" = $1 ORDER BY "products"."id" LIMIT $2 FOR UPDATE
```

You can pass several clauses at once: `db.Clauses(a, b)`. That is the same as `db.Clauses(a).Clauses(b)`.

Not every clause goes through `Clauses`. `clause.OrderByColumn` is passed to `Order`, conditions such as `clause.Eq` are passed to `Where`, and `clause.Associations` is passed to `Preload`, `Omit`, or `Select`. Each section below shows where its clause goes.

## `clause.Column`

**What it is for:**

- Writing a column name that is also an **SQL keyword** (`order`, `group`, `user`) so it works on both MySQL and PostgreSQL.
- Using a **column name from a variable** (for example a sort column from the query string) safely, because GORM quotes it.
- Pointing to a column of a **specific table** when there is an alias or a JOIN (`p.name`).
- Through `clause.PrimaryKey` and `clause.CurrentTable`: writing **code shared by many models**, without knowing each model's table name and primary key.

`clause.Column` is a column name that **GORM quotes for you**: backticks on MySQL, double quotes on PostgreSQL. Its fields:

- `Name`: the column name.
- `Table`: the table name or alias in front of the column (optional).
- `Raw: true`: write `Name` as is, without quotes.

```go
var products []Product

// a column whose name is an SQL keyword
err := db.Order(clause.OrderByColumn{Column: clause.Column{Name: "order"}, Desc: true}).Find(&products).Error

// a column from an aliased table
err = db.Table("products AS p").
	Order(clause.OrderByColumn{Column: clause.Column{Table: "p", Name: "name"}}).
	Find(&products).Error

// the model table's primary key, without writing "products" and "id"
err = db.Order(clause.OrderByColumn{
	Column: clause.Column{Table: clause.CurrentTable, Name: clause.PrimaryKey},
	Desc:   true,
}).Find(&products).Error

// an expression, not quoted
err = db.Order(clause.OrderByColumn{Column: clause.Column{Name: "LENGTH(name)", Raw: true}}).Find(&products).Error
```

```text
MySQL:
SELECT * FROM `products` ORDER BY `order` DESC
SELECT * FROM products AS p ORDER BY `p`.`name`
SELECT * FROM `products` ORDER BY `products`.`id` DESC
SELECT * FROM `products` ORDER BY LENGTH(name)

PostgreSQL:
SELECT * FROM "products" ORDER BY "order" DESC
SELECT * FROM products AS p ORDER BY "p"."name"
SELECT * FROM "products" ORDER BY "products"."id" DESC
SELECT * FROM "products" ORDER BY LENGTH(name)
```

`clause.CurrentTable` is replaced with the model's table name, and `clause.PrimaryKey` with its primary key column. Both are handy in code shared by many models, such as a pagination scope.

### How does GORM know the primary key?

Two things in the `clause.PrimaryKey` example above often cause confusion.

**`Name:` here is not `Product`'s `Name` field.** `Name` is a field of `clause.Column`, meaning "column name". So `clause.Column{Name: clause.PrimaryKey}` means "the column whose name is the primary key". It has nothing to do with `Product.Name`.

**`clause.PrimaryKey` is only a marker.** Its value is the string `"~~~py~~~"`, just as `clause.CurrentTable` is `"~~~ct~~~"`. When building the SQL, GORM looks at the model struct, finds its primary key, and replaces the marker with that column's name.

`Product` has no `primaryKey` tag, but it still has a primary key. **A field named `ID` is treated as the primary key by GORM automatically**, without any tag. You only need the `primaryKey` tag when the primary key is not the `ID` field.

```go
type Product struct { // no tag: the ID field is the primary key automatically
	ID    uint
	Name  string
	Stock int
}

type Voucher struct { // primary key is not ID: the tag is required
	Code string `gorm:"primaryKey"`
	Name string
}

type OrderItem struct { // two-column primary key
	OrderID   uint `gorm:"primaryKey"`
	ProductID uint `gorm:"primaryKey"`
	Qty       int
}

type Note struct { // no ID and no primaryKey tag
	Name  string
	Stock int
}
```

The same query, `Order(clause.OrderByColumn{Column: clause.Column{Table: clause.CurrentTable, Name: clause.PrimaryKey}, Desc: true})`, produces this SQL for each struct:

```text
Product:            SELECT * FROM `products` ORDER BY `products`.`id` DESC
Voucher:            SELECT * FROM `vouchers` ORDER BY `vouchers`.`code` DESC
OrderItem:          SELECT * FROM `order_items` ORDER BY `order_items`.`order_id` DESC
Note:               SELECT * FROM `notes` ORDER BY `notes`.`name` DESC
Table("products"):  error "model value required"
```

- **`Voucher`** uses the column tagged `primaryKey`.
- **`OrderItem`** has two primary keys, but only the first one (`order_id`) is used.
- **`Note`** has no primary key at all. GORM silently uses the **first column** (`name`), with no error. The order is not what you expect, so make sure every model has an `ID` or a `primaryKey` tag.
- **`Table("products")`** gives only a table name, not a struct, so GORM cannot look up the primary key and the query fails. `clause.PrimaryKey` and `clause.CurrentTable` need `Model(...)` or a struct variable in the action, such as `Find(&products)` (see [`Model` vs `Table`](#gorm--model-tag)).

When a plain string is enough and when you need `clause.Column` is explained in the next section, using `Order` as the example.

`clause.Column` is also used inside other clauses: `Columns` in `OnConflict` and `Returning`, and `Column` in `OrderByColumn` and conditions.

## `clause.OrderBy` and `clause.OrderByColumn`

**What it is for:**

- **Sorting in an API** (`?sort=price&desc=true`), where the user picks the column and direction.
- Sorting by a column whose name is an **SQL keyword**.
- Returning results **in a given id order**, for example a recommendation order from another service (`FIELD` on MySQL).
- **Replacing a default order** added earlier in the same query (`Reorder`).

`clause.OrderByColumn` is one column for `ORDER BY`. Its fields:

- `Column`: a `clause.Column` (the column name).
- `Desc: true`: descending order.
- `Reorder: true`: drop any `Order` added earlier in the same query.

`clause.OrderBy` holds several columns (`Columns`) or one free-form piece of SQL (`Expression`).

**It is not required.** For most queries, just write `Order("stock DESC, id")`. GORM already turns that string into a `clause.OrderByColumn`, only with `Raw: true` (pasted as is, without quotes):

```text
Order("stock DESC, id")
is the same as
Order(clause.OrderByColumn{Column: clause.Column{Name: "stock DESC, id", Raw: true}})
```

So when you write a string, you are already using `OrderByColumn` through a shortcut. Writing the `clause` yourself is only needed for four things a string **cannot** do. Each one has an example below.

1. **A column name that is also an SQL keyword**, for example `order`.
2. **A column name from user input**, for example `?sort=price`.
3. **An order that uses values from a variable**, for example following a list of ids.
4. **Replacing an order added earlier** (`Reorder`).

### 1. A column name that is also an SQL keyword

Words like `order`, `group`, `user`, and `key` are SQL keywords. When one is used as a column name, it must be quoted, and the quote character differs per database.

For example, a website's menu table has an `order` column for the display position:

```go
type Menu struct {
	ID    uint
	Name  string
	Order int // menu position: 1 is shown first
}
```

**Data:**

`menus`

| id | name | order |
| --- | --- | --- |
| 1 | Produk | 2 |
| 2 | Beranda | 1 |
| 3 | Kontak | 3 |

```go
var menus []Menu

// string: pasted as is, so it fails
err := db.Order("order").Find(&menus).Error

// clause: GORM adds the quotes that match the database
err = db.Order(clause.OrderByColumn{Column: clause.Column{Name: "order"}}).Find(&menus).Error
```

```text
String:
SELECT * FROM `menus` ORDER BY order      -- error: order is read as a keyword, not a column name

Clause:
MySQL:       SELECT * FROM `menus` ORDER BY `order`
PostgreSQL:  SELECT * FROM "menus" ORDER BY "order"
```

**Result** (the clause query):

| id | name | order |
| --- | --- | --- |
| 2 | Beranda | 1 |
| 1 | Produk | 2 |
| 3 | Kontak | 3 |

You can write the quotes yourself in the string, but then it is only right for one database. `` Order("`order`") `` works on MySQL and fails on PostgreSQL. `` Order(`"order"`) `` works on PostgreSQL, while MySQL reads it as plain text, so the result is silently unsorted. With `clause.Column`, the code is right on both databases (see [MySQL vs PostgreSQL](#gorm--mysql-vs-postgresql)).

### 2. A column name from user input

Say an API has `GET /products?sort=price`. If `sort` goes straight into `Order`, the user can inject any SQL:

```text
sort = "id; DROP TABLE products; --"

Order(sort)
→  ORDER BY id; DROP TABLE products; --

Order(clause.OrderByColumn{Column: clause.Column{Name: sort}})
MySQL:       ORDER BY `id; DROP TABLE products; --`
PostgreSQL:  ORDER BY "id; DROP TABLE products; --"
```

`clause.Column` quotes the whole input as **one column name**. If the input contains a quote character, GORM doubles it so the quote cannot be "closed" from inside. The worst result is a "column not found" error, not extra SQL being run.

Even so, still check the input against a list of allowed columns. Without that list, a user can sort by a column that should stay hidden (for example `password`), or trigger errors that leak the table structure.

```go
// input: sortBy, desc = sort column and direction from the query string ("price", true)
//        allowed = columns that may be used for sorting (map[string]bool{"name": true, "price": true, "stock": true})
if !allowed[sortBy] {
	sortBy = "id" // unknown input: use the default order
}
var products []Product
err := db.Order(clause.OrderByColumn{Column: clause.Column{Name: sortBy}, Desc: desc}).Find(&products).Error
```

```text
MySQL:       SELECT * FROM `products` ORDER BY `price` DESC
PostgreSQL:  SELECT * FROM "products" ORDER BY "price" DESC
```

### 3. Following a list of ids: `FIELD` and `clause.Expr`

**The case:** a recommendation service (or a search engine) returns product ids already sorted from best match, for example `ids = [3, 1, 2]`. We load the products from the database, and the result must stay in the order 3, 1, 2. `WHERE id IN (3, 1, 2)` alone is not enough, because the database may return the rows in any order, for example 1, 2, 3.

**`FIELD(id, 3, 1, 2)`** is a MySQL function that returns the **position** of `id` in the list: id 3 is at position 1, id 1 at position 2, id 2 at position 3. `ORDER BY FIELD(...)` sorts by that position, so the result follows the list.

**Data:**

`products`

| id | name |
| --- | --- |
| 1 | Kopi |
| 2 | Susu |
| 3 | Teh |

```go
// input: ids = product ids from the recommendation service, already sorted ([]uint{3, 1, 2})
var products []Product
err := db.Where("id IN ?", ids).
	Clauses(clause.OrderBy{Expression: clause.Expr{SQL: "FIELD(id,?)", Vars: []any{ids}, WithoutParentheses: true}}).
	Find(&products).Error
```

```text
MySQL:  SELECT * FROM `products` WHERE id IN (?,?,?) ORDER BY FIELD(id,?,?,?)
        values: 3, 1, 2, 3, 1, 2
```

**Result:**

| id | name |
| --- | --- |
| 3 | Teh |
| 1 | Kopi |
| 2 | Susu |

**Why not a string?** `ids` is different on every request, so the numbers cannot be written straight into the string. To put a variable's values into SQL safely, GORM needs two separate parts: a piece of SQL with `?` placeholders, and the values for those `?`. For example `Where("id IN ?", ids)`. `Order` has only one parameter, a string, so there is nowhere to put the values. Building the string yourself, for example with `fmt.Sprintf`, can be injected if `ids` comes from input.

**`clause.Expr` is exactly that pair of parts:**

- `SQL`: the piece of SQL with `?`, here `"FIELD(id,?)"`.
- `Vars`: the values for each `?`, here `ids`.
- `WithoutParentheses: true`: the slice is written `?,?,?`. Without it, GORM writes `FIELD(id,(?,?,?))`, which is wrong because `FIELD` needs a plain list, not one value in parentheses.

`clause.OrderBy{Expression: ...}` means "use this piece of SQL as the content of `ORDER BY`", and it goes in through `Clauses`.

What about `gorm.Expr("FIELD(id,?)", ids)`? It also produces a `clause.Expr`, but `Order` accepts only a string, `clause.OrderByColumn`, and `clause.OrderBy`. `Order(gorm.Expr(...))` is **dropped without an error**, and the SQL comes out with no `ORDER BY` at all. `gorm.Expr` and `clause.Expr` are explained fully in the `gorm.Expr` and `clause.Expr` section below.

Things to remember:
- `FIELD()` exists only on MySQL. GORM still builds the same SQL for PostgreSQL, but PostgreSQL rejects it because the function does not exist.
- An id that is not in the list gets position 0, so it comes first. That does not happen here, because `WHERE id IN ?` already keeps only the ids in the list.

### 4. `Reorder`: replacing an earlier order

**The case:** a product list endpoint has a default order by name. If the user picks their own sort (`?sort=price&desc=true`), that order must **replace** the default, not be added after it.

Calling `Order` twice always **adds**. The first column decides the order, and the second one is only used when the first column's values are equal.

**Data:**

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Kopi | 25000 |
| 2 | Susu | 18000 |
| 3 | Teh | 30000 |
| 4 | Air | 5000 |

```go
// input: sortBy, desc = the user's sort column and direction ("price", true), already checked against the allowed columns
var products []Product
q := db.Model(&Product{}).Order("name") // default order
if sortBy != "" {
	q = q.Order(clause.OrderByColumn{Column: clause.Column{Name: sortBy}, Desc: desc, Reorder: true})
}
err := q.Find(&products).Error
```

```text
Without Reorder:  SELECT * FROM `products` ORDER BY name,`price` DESC
With Reorder:     SELECT * FROM `products` ORDER BY `price` DESC
```

**Result** (with `Reorder`):

| id | name | price |
| --- | --- | --- |
| 3 | Teh | 30000 |
| 1 | Kopi | 25000 |
| 2 | Susu | 18000 |
| 4 | Air | 5000 |

Without `Reorder`, the result is Air, Kopi, Susu, Teh: still sorted by name. Because every name is different, `price DESC` in second place is never used, so the user's sort seems to be ignored, with no error.

**`Reorder` does not remove an `Order` from `Scopes`.** Scopes run last, when the query is executed, so their `Order` is added **after** the `Reorder`. If the default order comes from a scope `byName` containing `Order("name")`, then `db.Scopes(byName).Order(clause.OrderByColumn{..., Reorder: true})` produces `ORDER BY price DESC, name`. For a default order that must be replaceable, put the `Order` directly in the query as above, not in a scope (see [Scopes](#gorm--context-scopes-hooks)).

**In short:** if the column name is ordinary and written by you in the code, use a string. Use `clause` only for the four situations above. The same rule applies to `Where`: `Where("stock > ?", n)` for columns you write yourself, and `clause.Gt{Column: col, ...}` when the column name is in a variable (see the conditions section below).

## `clause.OnConflict` (upsert)

**What it is for:** saving data that may already exist, in **one query** and without a duplicate error. Examples in a project:

- **Syncing data** from another system (product imports, stock from a warehouse): create it if missing, update it if present.
- **Daily counters**, for example product views per day: a new row on the first view, +1 on later views.
- **Data that only needs saving once**, for example tags, categories, or device tokens: skip it if it already exists.

Without upsert, you would `SELECT` first and then choose `INSERT` or `UPDATE`. Besides taking two queries, that can fail when two requests arrive at the same time: both see "not there yet", both insert, and one of them gets a duplicate error.

`clause.OnConflict` builds an **upsert**: insert, but if a row with the same unique value already exists, do something else. It is always paired with `Create`. Its fields:

| Field | Meaning |
| --- | --- |
| `Columns` | The unique columns checked for a conflict. Required on PostgreSQL for `DoUpdates`, ignored on MySQL |
| `DoUpdates` | The columns updated on conflict. Its type is `clause.Set`, usually built with `clause.AssignmentColumns` or `clause.Assignments` |
| `DoNothing: true` | On conflict, do nothing (no error) |
| `UpdateAll: true` | On conflict, update every column |
| `Where` | Update only when the condition is true (PostgreSQL only) |
| `OnConstraint` | Detect the conflict by constraint name (PostgreSQL only) |
| `TargetWhere` | The condition of a unique index that covers only some rows (PostgreSQL only) |

### `Columns`: which columns are checked

**Its type is always `[]clause.Column`**, even for one column. `[]clause.Column{{Name: "name"}}` is short for `[]clause.Column{clause.Column{Name: "name"}}`: a slice holding one `clause.Column`. Passing `[]string{"name"}` does not compile.

**The columns must have a `PRIMARY KEY` or `UNIQUE` in the database.** That is how the database knows when a row "already exists". In this chapter, `name` has the `uniqueIndex` tag in the `Product` struct. But a tag only becomes a real index if the table is created with `AutoMigrate`. If you create tables with your own migration files, make sure a `CREATE UNIQUE INDEX` for that column exists.

If the column is **not** unique:

- **PostgreSQL rejects the query** with the error `there is no unique or exclusion constraint matching the ON CONFLICT specification`.
- **MySQL gives no error.** Since nothing ever conflicts, every `Create` adds a new row, and the data is silently duplicated.

Other things to remember:

- **Composite unique key:** list all its columns, for example `[]clause.Column{{Name: "name"}, {Name: "category_id"}}`, which becomes `ON CONFLICT ("name","category_id")`. On PostgreSQL, this list must match the columns of the unique index. The order may differ, but no column may be missing or extra.
- **MySQL ignores `Columns` entirely.** A conflict on any unique key, including the primary key, triggers the update.
- **A unique index that covers only some rows** (PostgreSQL only), for example names unique only among rows that are not soft-deleted (`WHERE deleted_at IS NULL`): add the condition in `TargetWhere`. `TargetWhere: clause.Where{Exprs: []clause.Expression{gorm.Expr("deleted_at IS NULL")}}` produces `ON CONFLICT ("name") WHERE deleted_at IS NULL`.

### `DoUpdates` with `clause.AssignmentColumns`

**What it is for:** overwriting old data with new data, for example the latest price and stock from an import.

**Data:**

`products`

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 5 | 20000 |
| 2 | Teh | 8 | 15000 |

`AssignmentColumns([]string{...})` means "set these columns to the values from the row being inserted".

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},               // if name conflicts...
	DoUpdates: clause.AssignmentColumns([]string{"stock", "price"}), // ...overwrite stock and price
}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `stock`=VALUES(`stock`),`price`=VALUES(`price`)

PostgreSQL:
INSERT INTO "products" ("name","stock","price","category_id") VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "stock"="excluded"."stock","price"="excluded"."price" RETURNING "id"
```

`VALUES(stock)` on MySQL and `excluded.stock` on PostgreSQL mean the same thing: the value from the row that failed to insert.

**Result:** `products` after the query above:

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 20 | 25000 |
| 2 | Teh | 8 | 15000 |

`Kopi` already exists, so no new row is added. Its stock and price are overwritten with the new values. With `name` set to `"Susu"`, a new row `(3, Susu, 20, 25000)` would be added.

### `DoUpdates` with `clause.Assignments`

**What it is for:** changing the old value with a formula, for example adding to stock or a counter. It can also set a column to a fixed value, for example `"status": "ACTIVE"`.

`Assignments(map[string]any{...})` means "set these columns to values or formulas I write myself". It is usually combined with `gorm.Expr` to add to the old value instead of overwriting it.

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "name"}},
	DoUpdates: clause.Assignments(map[string]any{
		"stock": gorm.Expr("products.stock + ?", stock), // old stock + new stock
	}),
}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `stock`=products.stock + ?

PostgreSQL:
INSERT INTO "products" ("name","stock","price","category_id") VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "stock"=products.stock + $5 RETURNING "id"
```

**Result:** `products` after the query above, run on the starting data:

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 25 | 20000 |
| 2 | Teh | 8 | 15000 |

`Kopi`'s stock goes from 5 to 25. Its price stays 20000 because `price` is not in `Assignments`.

### The content of `DoUpdates`: `clause.Set`

**What it is for:** using both styles in one upsert, for example overwriting the price with the new value while adding to the old stock.

`DoUpdates` has the type `clause.Set`, a slice of `clause.Assignment`. Each `Assignment` is one "column = value" pair:

- `Column`: the column being changed.
- `Value`: its new value. It can be a plain value, `gorm.Expr(...)`, or another column.

`AssignmentColumns` and `Assignments` are **not the only options**. They are just helper functions that build a `clause.Set` so you don't have to write it out:

```text
clause.AssignmentColumns([]string{"price"})
is the same as
clause.Set{{Column: clause.Column{Name: "price"}, Value: clause.Column{Table: "excluded", Name: "price"}}}

clause.Assignments(map[string]any{"stock": 0})
is the same as
clause.Set{{Column: clause.Column{Name: "stock"}, Value: 0}}
```

That is why:

- **`AssignmentColumns` always takes `[]string`**, because that is the function's parameter. Each column gets the value from the new row (`excluded.price`). On MySQL, GORM writes it as `VALUES(price)` automatically.
- **`Assignments` always takes `map[string]any`**. The keys are column names, and the values can be anything: numbers, text, or `gorm.Expr`. A Go map has no order, so GORM sorts the column names alphabetically to keep the SQL stable. `Assignments(map[string]any{"stock": 0, "price": 1000, "category_id": 2})` becomes `` SET `category_id`=?,`price`=?,`stock`=? ``.

If you need both styles at once, combine them with `append`, or write the `clause.Set` yourself. Both build the same SQL. This example uses the `products` data from the `AssignmentColumns` example.

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}

// way 1: combine the two helper functions
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "name"}},
	DoUpdates: append(
		clause.AssignmentColumns([]string{"price"}),                                    // price: overwrite with the new value
		clause.Assignments(map[string]any{"stock": gorm.Expr("products.stock + ?", stock)})..., // stock: add to it
	),
}).Create(&p).Error

// way 2: write the clause.Set yourself
err = db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "name"}},
	DoUpdates: clause.Set{
		{Column: clause.Column{Name: "price"}, Value: clause.Column{Table: "excluded", Name: "price"}},
		{Column: clause.Column{Name: "stock"}, Value: gorm.Expr("products.stock + ?", stock)},
	},
}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `price`=VALUES(`price`),`stock`=products.stock + ?

PostgreSQL:
INSERT INTO "products" ("name","stock","price","category_id") VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "price"="excluded"."price","stock"=products.stock + $5 RETURNING "id"
```

**Result:** `products` after either query above, run on the starting data:

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 25 | 25000 |
| 2 | Teh | 8 | 15000 |

`Kopi`'s price is overwritten to 25000, and its stock goes from 5 to 25.

### `DoNothing`

**What it is for:** "save it if it is not there yet", for example signing an email up for a newsletter or saving a tag, with no error if it already exists.

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
res := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoNothing: true,
}).Create(&p)
// res.RowsAffected: 1 if a new row was created, 0 if the name already exists
```

```text
MySQL:      INSERT INTO `products` (...) VALUES (?,?,?,?) ON DUPLICATE KEY UPDATE `id`=`id`
PostgreSQL: INSERT INTO "products" (...) VALUES ($1,$2,$3,$4) ON CONFLICT ("name") DO NOTHING RETURNING "id"
```

With the starting data, `Kopi` already exists, so nothing changes, there is no error, and `RowsAffected` is 0. MySQL has no "do nothing", so GORM uses the trick of setting `id` to its own value.

### `UpdateAll`

**What it is for:** saving the whole struct again when the row already exists, for example a full sync from another API.

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.OnConflict{UpdateAll: true}).Create(&p).Error
```

```text
MySQL:
INSERT INTO `products` (...) VALUES (?,?,?,?)
ON DUPLICATE KEY UPDATE `name`=VALUES(`name`),`stock`=VALUES(`stock`),`price`=VALUES(`price`),`category_id`=VALUES(`category_id`)

PostgreSQL:
INSERT INTO "products" (...) VALUES ($1,$2,$3,$4)
ON CONFLICT ("id") DO UPDATE SET "name"="excluded"."name","stock"="excluded"."stock","price"="excluded"."price","category_id"="excluded"."category_id" RETURNING "id"
```

Be careful on PostgreSQL. When `Columns` is empty, GORM uses the **primary key** (`ON CONFLICT ("id")`). A conflict on `name` is not caught, so the insert fails with a duplicate key error. For conflicts on another column, set `Columns` yourself: `clause.OnConflict{Columns: []clause.Column{{Name: "name"}}, UpdateAll: true}`. MySQL is not affected, because `ON DUPLICATE KEY` checks every unique key.

### `Where` and `OnConstraint` (PostgreSQL only)

**What it is for:** `Where` makes a **conditional update**, for example accepting only a higher price, or only data with a newer version so old data never overwrites new data. `OnConstraint` points to a unique constraint **by its name** instead of by its columns.

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}

// update the price only if the new price is higher
err := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoUpdates: clause.AssignmentColumns([]string{"price"}),
	Where:     clause.Where{Exprs: []clause.Expression{gorm.Expr("products.price < excluded.price")}},
}).Create(&p).Error

// detect the conflict by constraint name, not column name.
// create the constraint first (the uniqueIndex tag only creates an index):
// ALTER TABLE products ADD CONSTRAINT uq_products_name UNIQUE (name)
err = db.Clauses(clause.OnConflict{OnConstraint: "uq_products_name", DoNothing: true}).Create(&p).Error
```

```text
PostgreSQL:
INSERT INTO "products" (...) VALUES ($1,$2,$3,$4)
ON CONFLICT ("name") DO UPDATE SET "price"="excluded"."price" WHERE products.price < excluded.price RETURNING "id"
INSERT INTO "products" (...) VALUES ($1,$2,$3,$4) ON CONFLICT ON CONSTRAINT uq_products_name DO NOTHING RETURNING "id"

MySQL:
INSERT INTO `products` (...) VALUES (?,?,?,?) ON DUPLICATE KEY UPDATE `price`=VALUES(`price`)
INSERT INTO `products` (...) VALUES (?,?,?,?) ON DUPLICATE KEY UPDATE `id`=`id`
```

**Watch out:** `OnConstraint` only accepts a **constraint** name. The `uniqueIndex` tag on the model creates an **index** (`idx_products_name`), not a constraint. So PostgreSQL rejects `OnConstraint: "idx_products_name"` with the error `constraint "idx_products_name" for table "products" does not exist (SQLSTATE 42704)`. Create the constraint first, as in the code comment, or use `Columns: []clause.Column{{Name: "name"}}`, which also works with a plain unique index.

On MySQL, `Where` and `OnConstraint` are **dropped without an error**. So the price is updated even when it is lower. If you need a condition on MySQL, put it inside the formula, for example `clause.Assignments(map[string]any{"price": gorm.Expr("GREATEST(price, VALUES(price))")})`.

**Why is `Where` nested like that?** The `Where` field of `OnConflict` has the type `clause.Where`. Unlike `db.Where("...")`, it does not take a string directly, so we build the container ourselves. The layers, from outside in:

- **`clause.Where{...}`**: the container for conditions.
- **`Exprs: []clause.Expression{...}`**: the list of conditions. With more than one, they are joined with `AND`.
- **The list items:** `clause.Expression` is an *interface*, meaning "anything that can be written as SQL". So the items do **not have to** be `clause.Expr{SQL: ...}`.

Options for the items in `Exprs`:

```go
// input: maxPrice = the highest price allowed (100000)

// 1. gorm.Expr: shortest, same result as clause.Expr{SQL: ...}
Where: clause.Where{Exprs: []clause.Expression{gorm.Expr("products.price < excluded.price")}},

// 2. clause.Expr: the long form, with the SQL and the values for ? in separate fields
Where: clause.Where{Exprs: []clause.Expression{clause.Expr{SQL: "products.price < excluded.price"}}},

// 3. clause conditions (clause.Lt, clause.Eq, ...): GORM quotes the column names
Where: clause.Where{Exprs: []clause.Expression{
	clause.Lt{Column: clause.Column{Table: "products", Name: "price"}, Value: clause.Column{Table: "excluded", Name: "price"}},
}},

// two conditions: joined with AND, variable values through ?
Where: clause.Where{Exprs: []clause.Expression{
	gorm.Expr("products.price < excluded.price"),
	gorm.Expr("excluded.price <= ?", maxPrice),
}},
```

```text
PostgreSQL (WHERE part only):
1. WHERE products.price < excluded.price
2. WHERE products.price < excluded.price
3. WHERE "products"."price" < "excluded"."price"
4. WHERE products.price < excluded.price AND excluded.price <= $5
```

Use `gorm.Expr` for most cases. Conditions like `clause.Lt` only help when the column name needs quoting or comes from a variable (see the conditions section below). `TargetWhere` has the same type, so it is written the same way.

Other things to remember:
- `DoUpdates` without `Columns` on PostgreSQL produces `ON CONFLICT DO UPDATE SET ...`. PostgreSQL rejects it, because `DO UPDATE` must know which unique key to check.
- An upsert on two unique columns is in [Tips & Tricks no. 27](#tips-sql--mengubah-data), and the MySQL vs PostgreSQL differences are covered in the [MySQL vs PostgreSQL chapter](#gorm--mysql-vs-postgresql).

## `clause.Returning`

**What it is for:** getting the latest data straight from the query that changed it, with no extra `SELECT`:

- **The remaining stock or balance** after a deduction, to send in the response.
- **The deleted rows**, to write to a log or send to a queue.
- **Columns filled by the database** (default values, triggers) after an insert.

Because it is one query, there is no gap in which another request changes the data between the `UPDATE` and the `SELECT`.

`clause.Returning` adds `RETURNING` to an `UPDATE`, `DELETE`, or `INSERT`. The changed rows come straight back into the struct, with no extra `SELECT`.

- `clause.Returning{}` with no columns means `RETURNING *` (all columns).
- `clause.Returning{Columns: []clause.Column{{Name: "stock"}}}` returns only the `stock` column.

**Data:**

`products`

| id | name | stock | price |
| --- | --- | --- | --- |
| 1 | Kopi | 8 | 20000 |
| 2 | Teh | 0 | 15000 |
| 3 | Susu | 0 | 18000 |

```go
// input: id, n = the product bought and the quantity (1 and 5)

// reduce stock, the remaining stock goes straight into p.Stock
var p Product
res := db.Model(&p).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "stock"}}}).
	Where("id = ? AND stock >= ?", id, n).
	Update("stock", gorm.Expr("stock - ?", n))

// delete products that are out of stock, the deleted rows go into deleted
var deleted []Product
err := db.Clauses(clause.Returning{}).Where("stock = ?", 0).Delete(&deleted).Error
```

```text
PostgreSQL:
UPDATE "products" SET "stock"=stock - $1 WHERE id = $2 AND stock >= $3 RETURNING "stock"
DELETE FROM "products" WHERE stock = $1 RETURNING *

MySQL:
UPDATE `products` SET `stock`=stock - ? WHERE id = ? AND stock >= ?
DELETE FROM `products` WHERE stock = ?
```

**Result:** `deleted` after the second query (PostgreSQL):

| id | name | stock | price |
| --- | --- | --- | --- |
| 2 | Teh | 0 | 15000 |
| 3 | Susu | 0 | 18000 |

The first query sets `p.Stock = 3` (8 - 5).

Things to remember:
- **MySQL has no `RETURNING`.** GORM drops it without an error, so `p` and `deleted` stay empty. On MySQL, read the data with a `SELECT` before the `DELETE`, or `SELECT` again after the `UPDATE`.
- **`Create` on PostgreSQL already adds `RETURNING "id"`**, so `p.ID` is filled without `clause.Returning`. `db.Clauses(clause.Returning{}).Create(&p)` replaces it with `RETURNING *`, which helps when the database fills some columns (for example `DEFAULT now()`).

More examples are in [Tips & Tricks no. 25, 26, and 29](#tips-sql--mengubah-data).

## `clause.Locking`

**What it is for:** stopping two processes from changing the same data at the same time.

- **Deducting balance or stock:** read, check that it is enough, then reduce it, without another request getting in first (`FOR UPDATE`).
- **Queue workers:** several workers take different jobs, and no job is processed twice (`SKIP LOCKED`).
- **Requests that must not wait:** fail right away if the data is in use, and ask the user to try again (`NOWAIT`).
- **Protecting referenced data** from changes during a transaction, without blocking other readers (`FOR SHARE`).

`clause.Locking` adds `FOR UPDATE` or `FOR SHARE` at the end of a `SELECT`. The rows read are locked until the transaction ends. Its fields:

| Field | Value | Meaning |
| --- | --- | --- |
| `Strength` | `"UPDATE"` | Lock for changing. Other transactions cannot change or lock this row |
| | `"SHARE"` | Lock for reading. Other transactions may also read with `SHARE`, but cannot change it |
| `Options` | `"NOWAIT"` | If the row is already locked, fail right away instead of waiting |
| | `"SKIP LOCKED"` | Skip rows that are locked and take others |
| `Table` | `clause.Table{Name: ...}` | Lock only this table when the query has a JOIN (`FOR UPDATE OF`) |

**Locks must be used inside a transaction.** Without one, every query commits on its own (autocommit), so the lock is released as soon as the query ends.

```go
// input: id = product id (1); n = number of jobs to take (2)

// inside db.Transaction(func(tx *gorm.DB) error { ... })
var p Product
err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&p, id).Error

// fail right away if the row is locked
err = tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "NOWAIT"}).First(&p, id).Error

// queue worker: take n jobs that no other worker has locked
var jobs []Job
err = tx.Model(&Job{}).Where("status = ?", "PENDING").Order("id").Limit(n).
	Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
	Find(&jobs).Error

// JOIN categories, but lock only products
var products []Product
err = tx.Model(&Product{}).Joins("Category").
	Clauses(clause.Locking{Strength: "UPDATE", Table: clause.Table{Name: clause.CurrentTable}}).
	Find(&products).Error
```

```text
PostgreSQL:
SELECT * FROM "products" WHERE "products"."id" = $1 ORDER BY "products"."id" LIMIT $2 FOR UPDATE
SELECT * FROM "products" WHERE "products"."id" = $1 ORDER BY "products"."id" LIMIT $2 FOR UPDATE NOWAIT
SELECT * FROM "jobs" WHERE status = $1 ORDER BY id LIMIT $2 FOR UPDATE SKIP LOCKED
SELECT "products"."id", ... FROM "products" LEFT JOIN "categories" "Category" ON ... FOR UPDATE OF "products"
```

MySQL produces the same SQL with backticks. `FOR SHARE`, `NOWAIT`, `SKIP LOCKED`, and `OF` need MySQL 8.0 or later.

**Data:**

`jobs`

| id | status |
| --- | --- |
| 1 | PENDING |
| 2 | PENDING |
| 3 | PENDING |
| 4 | PENDING |
| 5 | PENDING |

**Result:** two workers run the `SKIP LOCKED` query above at the same time, with `n = 2`:

| worker | ids it gets |
| --- | --- |
| A | 1, 2 |
| B | 3, 4 |

Worker A locks jobs 1 and 2. Worker B skips them, so it gets jobs 3 and 4, and no job is processed twice. Without `SKIP LOCKED`, worker B waits until A's transaction ends, and then still gets jobs 1 and 2 if their status was not changed.

Transactions are explained in the [Transaction chapter](#gorm--transaction).

## `clause.Associations`

**What it is for:** saying "all relations" without listing each relation name:

- **Loading the full data** for a detail page (`Preload`).
- **Saving only the main row**, so relations that happen to be filled in the struct (for example from a JSON request) are not inserted (`Omit`).
- **Deleting a row together with its child rows** (`Select(...).Delete`).

`clause.Associations` means "every relation field of the model". Its value is just a marker (the string `"~~~as~~~"`), not a field name. It is used in three places:

```go
// input: p = a new product with its Category field filled; c = the category to delete

// load products together with all their relations (here: Category)
var products []Product
err := db.Preload(clause.Associations).Find(&products).Error

// save only the product, its category is not saved
err = db.Omit(clause.Associations).Create(&p).Error

// delete a category together with all its products (has many relation)
err = db.Select(clause.Associations).Delete(&c).Error
```

- **`Preload(clause.Associations)`** loads every relation **one level deep**. Relations of relations (for example `Category.Products`) are not loaded. For those, write the name yourself: `Preload("Category.Products")`.
- **`Omit(clause.Associations)`**: by default, `Create(&p)` also inserts `p.Category` when that field is filled (and skips it if the category already exists). `Omit` prevents that, so only `products` is inserted.
- **`Select(clause.Associations).Delete(...)`** deletes has one and has many relations, and the rows in many2many join tables. Belongs to relations are not deleted: `db.Select(clause.Associations).Delete(&p)` deletes only the product, and its category stays.

Relations are explained in the [Relations chapter](#gorm--relasi) and [Preload & Joins](#gorm--preload-joins).

## `gorm.Expr` and `clause.Expr`

**What it is for:** writing a value that must be **computed by the database**, not by Go:

- **Adding to or subtracting from a number atomically:** `stock - ?`, `balance + ?`, `views + 1`.
- **Calling database functions:** `NOW()`, `GREATEST(...)`, `COALESCE(...)`.
- **Building SQL pieces** that regular methods cannot express, for example a `FIELD(...)` order.

`gorm.Expr("...", values...)` is a raw SQL piece with `?` placeholders. It returns a `clause.Expr`, so these two are the same:

```go
// input: id, n = product id and the stock to add (1 and 5)
err := db.Model(&Product{}).Where("id = ?", id).Update("stock", gorm.Expr("stock + ?", n)).Error
err = db.Model(&Product{}).Where("id = ?", id).Update("stock", clause.Expr{SQL: "stock + ?", Vars: []any{n}}).Error
```

```text
MySQL:      UPDATE `products` SET `stock`=stock + ? WHERE id = ?
PostgreSQL: UPDATE "products" SET "stock"=stock + $1 WHERE id = $2
```

Without `gorm.Expr`, `Update("stock", "stock + 5")` stores the **text** `"stock + 5"`, not the computed value. Use `gorm.Expr` when the value must be computed by the database: in `Update`, in `clause.Assignments`, or in `OnConflict`'s `Where`.

Write `clause.Expr` directly when you need an extra field, such as `WithoutParentheses: true` (see the `FIELD` example in the `clause.OrderBy` section). Otherwise `gorm.Expr` is shorter.

## Conditions: `clause.Eq`, `clause.Or`, and more

**What it is for:** building a `WHERE` from Go code instead of a string:

- **Dynamic filters in an API**, where the filtered columns depend on the input (`?category_id=1&stock=0`).
- Columns whose names are **SQL keywords**.
- **Checking `NULL` correctly:** `clause.Eq` with a `nil` value becomes `IS NULL` automatically.

Besides strings, `Where` also accepts conditions from the `clause` package. GORM quotes their column names.

| Condition | SQL |
| --- | --- |
| `clause.Eq{Column: "name", Value: v}` | `` `name` = ? `` (or `IS NULL` when `v` is `nil`) |
| `clause.Neq{...}` | `` `name` <> ? `` |
| `clause.Gt`, `Gte`, `Lt`, `Lte` | `>`, `>=`, `<`, `<=` |
| `clause.IN{Column: "id", Values: []any{...}}` | `` `id` IN (?,?,?) `` |
| `clause.Like{Column: "name", Value: "%kopi%"}` | `` `name` LIKE ? `` |
| `clause.And(a, b)`, `clause.Or(a, b)`, `clause.Not(a)` | `a AND b`, `(a OR b)`, the opposite of `a` |

```go
// input: minStock, maxPrice = stock and price limits (10 and 25000)
var products []Product
err := db.Where(clause.Gt{Column: "stock", Value: minStock}).
	Where(clause.Lte{Column: "price", Value: maxPrice}).
	Find(&products).Error

// low stock OR price not set
err = db.Where(clause.Or(
	clause.Lt{Column: "stock", Value: minStock},
	clause.Eq{Column: "price", Value: 0},
)).Find(&products).Error

// products without a category
err = db.Where(clause.Eq{Column: "category_id", Value: nil}).Find(&products).Error
```

```text
MySQL:
SELECT * FROM `products` WHERE `stock` > ? AND `price` <= ?
SELECT * FROM `products` WHERE (`stock` < ? OR `price` = ?)
SELECT * FROM `products` WHERE `category_id` IS NULL

PostgreSQL:
SELECT * FROM "products" WHERE "stock" > $1 AND "price" <= $2
SELECT * FROM "products" WHERE ("stock" < $1 OR "price" = $2)
SELECT * FROM "products" WHERE "category_id" IS NULL
```

For ordinary queries, `Where("stock > ?", minStock)` is easier to read. `clause` conditions help when **the column name is in a variable**, for example dynamic filters from a query string:

```go
// input: filters = columns and values to filter on (map[string]any{"category_id": 1, "stock": 0})
//        allowed = columns that may be filtered ([]string{"category_id", "stock"})
var products []Product
var conds []clause.Expression
for _, col := range allowed {
	if v, ok := filters[col]; ok {
		conds = append(conds, clause.Eq{Column: col, Value: v})
	}
}
err := db.Where(clause.And(conds...)).Find(&products).Error
```

```text
MySQL:      SELECT * FROM `products` WHERE `category_id` = ? AND `stock` = ?
PostgreSQL: SELECT * FROM "products" WHERE "category_id" = $1 AND "stock" = $2
```

Column names must still be checked against the `allowed` list. GORM only quotes the column name. It does not check whether the column may be used. Unchecked column names from user input are still dangerous.

## `clause.Insert` (INSERT IGNORE)

**What it is for:** on MySQL, inserting many rows at once while skipping rows that already exist, for example an import where part of the data was imported before.

`clause.Insert{Modifier: "IGNORE"}` produces `INSERT IGNORE`. This is **MySQL only**: rows that conflict with a unique key are skipped without an error.

```go
// input: name, stock, price = the new product ("Kopi", 20, 25000)
p := Product{Name: name, Stock: stock, Price: price}
err := db.Clauses(clause.Insert{Modifier: "IGNORE"}).Create(&p).Error
```

```text
MySQL:      INSERT IGNORE INTO `products` (`name`,`stock`,`price`,`category_id`) VALUES (?,?,?,?)
PostgreSQL: INSERT IGNORE INTO "products" (...) VALUES ($1,$2,$3,$4) RETURNING "id"   -- error, not valid
```

GORM still writes `IGNORE` for PostgreSQL, and PostgreSQL rejects it. `INSERT IGNORE` also turns other errors into warnings, for example text that is too long gets silently truncated. `clause.OnConflict{DoNothing: true}` is safer and works on both databases.

## Clauses that already have a method

The `clause` package also has `clause.Where`, `clause.Limit`, `clause.Select`, `clause.GroupBy`, `clause.From`, and `clause.Join`. These are **the building blocks GORM uses behind the regular methods**: `db.Where(...)` builds a `clause.Where`, `db.Limit(n)` builds a `clause.Limit`, and so on. The result is exactly the same, so just use the methods:

```text
db.Where("price > ?", minPrice)                                                       →  WHERE price > ?
db.Clauses(clause.Where{Exprs: []clause.Expression{gorm.Expr("price > ?", minPrice)}})  →  WHERE price > ?

db.Limit(n)                          →  LIMIT ?
db.Clauses(clause.Limit{Limit: &n})  →  LIMIT ?
```

**These structs are not for dynamic values.** Values from variables (user input, computed results) are already safe with the regular methods and `?`. GORM sends the SQL text and the values to the database **separately**. A value never becomes part of the SQL text, so its content cannot change the query. What causes SQL injection is **concatenating strings yourself** with `+` or `fmt.Sprintf`:

```text
name = "x' OR '1'='1"

db.Where("name = ?", name)
→  WHERE name = ?                    value: x' OR '1'='1   ← safe, searched as plain text

db.Where("name = '" + name + "'")
→  WHERE name = 'x' OR '1'='1'                            ← OR '1'='1' becomes SQL: every row matches
```

**What cannot go through `?` is a column name.** `?` is only for values. `db.Where("? > ?", col, minPrice)` with `col = "price"` produces `WHERE ? > ?`, and `price` is sent as **text**. The database compares the text `'price'` with a number, not the `price` column, so the result is wrong. For column names from a variable, use `clause.Column`, conditions such as `clause.Gt`, or `clause.OrderByColumn`, and check them against a list of allowed columns first:

```text
db.Where(clause.Gt{Column: col, Value: minPrice})
MySQL:       WHERE `price` > ?
PostgreSQL:  WHERE "price" > $1
```

In short:

- **Values from variables** (`minPrice`, `n`, `name`): regular methods with `?`. Already safe.
- **Column names from variables** (`col`, `sortBy`): `clause.Column` and friends, plus a list of allowed columns.
- **`clause.Where`, `clause.Limit`, `clause.Select`, `clause.GroupBy`, `clause.From`, `clause.Join`:** no need to use them directly.

## Common mistakes

- **Forgetting the import** `gorm.io/gorm/clause`. The package is named `clause`, it is not part of `gorm`.
- **`Order(gorm.Expr(...))`.** `Order` accepts only a string, `clause.OrderByColumn`, or `clause.OrderBy`. Anything else is dropped without an error, so the result is unsorted. Use `Clauses(clause.OrderBy{Expression: ...})`.
- **`clause.Locking` outside a transaction.** The lock is released when the query ends, so it protects nothing.
- **`DoUpdates` without `Columns` on PostgreSQL.** PostgreSQL rejects the query.
- **Upsert on a column without `UNIQUE`.** PostgreSQL rejects the query, while MySQL silently adds a new row every time, so the data is duplicated.
- **`UpdateAll` on PostgreSQL** only catches primary key conflicts.
- **Relying on `Returning`, `OnConflict.Where`, or `OnConstraint` on MySQL.** All three are dropped without an error.
- **`INSERT IGNORE` or `FIELD()` on PostgreSQL.** Both exist only on MySQL.
- **Writing `"order"` with double quotes in a string.** Use `clause.Column{Name: "order"}` so the quotes are right on both databases.
