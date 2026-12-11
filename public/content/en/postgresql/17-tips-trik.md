This chapter is a collection of practical tricks. It contains the tricks from the MySQL Tips & Tricks chapter rewritten with PostgreSQL features, plus traps that only show up in PostgreSQL. Each trick stands on its own, so you can read them in any order.

The examples use the tables `merchants`, `customers`, `payments`, `products`, `orders`, `order_details`.

Each trick shows small example **Data** (what the tables hold) and the query's **Result**, so it is easy to picture.

## GORM models

Every trick also has a **GORM** version. All GORM examples use the structs below, and `db` is a `*gorm.DB` already connected to PostgreSQL (how to connect is in the GORM chapter "Connection"). GORM guesses the table name from the struct name, for example `Payment` → `payments`. Examples that use `clause` need the import `gorm.io/gorm/clause`.

```go
type Customer struct {
	ID   int64
	Name string
}

type Payment struct {
	ID         int64
	MerchantID int64
	CustomerID *int64 // pointer because it may be NULL (guest without an account)
	Amount     int64
	Status     string // success, failed, pending
	CreatedAt  time.Time
}

type User struct {
	ID    int64
	Name  string
	Email string
}

type Order struct {
	ID          int64
	UserID      int64
	Status      string `gorm:"default:PENDING"` // empty = PENDING
	TotalAmount int64
}

type Product struct {
	ID       int64
	Name     string
	Category string
	Price    *float64 // NUMERIC(12,2); pointer because it may be NULL
	Stock    int
}

type Category struct {
	ID   int64
	Name string // unique
}

type ProductView struct {
	ProductID int64     `gorm:"primaryKey"`
	ViewDate  time.Time `gorm:"primaryKey;type:date"` // DATE column
	Views     int
}

type EmailQueue struct {
	ID      int64
	ToEmail string
}

// the table is email_queue, not email_queues
func (EmailQueue) TableName() string { return "email_queue" }
```

## 1. Merchants, including those with no payments

**The problem:** we want a list of **all** merchants with their payment count, including merchants that have no payments at all (count 0).

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Budi |
| 2 | Kopi Sari |
| 3 | Warung Ani |

`payments`

| id | merchant_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 1 |
| 4 | 2 |
| 5 | 2 |
| 6 | 2 |

Warung Ani has no payments yet.

```sql
-- every merchant + its payment count (0 if it has none)
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants without payments still appear
GROUP BY m.id;
```

**With GORM:**

```go
// result holder: field names match the result column names (total_payment → TotalPayment)
type MerchantCount struct {
	Name         string
	TotalPayment int64
}

var rows []MerchantCount
err := db.Table("merchants m").
	Select("m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id"). // merchants with no payments still show up
	Group("m.id").
	Scan(&rows).Error
```

`Scan` is used (not `Find`) because the result is not a full `merchants` row, just a name and a count.

**Result:**

| name | total_payment |
| --- | --- |
| Toko Budi | 3 |
| Kopi Sari | 3 |
| Warung Ani | 0 |

Warung Ani still shows up, with 0. With `COUNT(*)`, Warung Ani would show 1 instead, because its `LEFT JOIN` row (with the payment columns set to `NULL`) is counted too.

It works the same as in MySQL:

- Put the main table (`merchants`) on the **left** of the `LEFT JOIN`, so every merchant still shows up.
- Count a column from the right table (`COUNT(p.id)`), not `COUNT(*)`. A merchant with no payments has `p.id` as `NULL`, and `COUNT(p.id)` doesn't count `NULL`, so the result is 0.

In PostgreSQL, `GROUP BY m.id` is enough even though `m.name` is also in the `SELECT`. The reason is that `m.id` is the primary key, so each `id` has exactly one `name`.

## 2. Many counts at once with `FILTER`

**The problem:** in one query, we want each merchant's total payments, success count, failed count, success amount, and success percentage.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Budi |
| 2 | Kopi Sari |
| 3 | Warung Ani |

`payments`

| id | merchant_id | amount | status |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | success |
| 2 | 1 | 30000 | failed |
| 3 | 1 | 30000 | success |
| 4 | 2 | 50000 | success |
| 5 | 2 | 30000 | success |
| 6 | 2 | 20000 | pending |

```sql
-- payment summary per merchant in one query
SELECT m.id, m.name,
       COUNT(p.id)                                              AS total,
       COUNT(*) FILTER (WHERE p.status = 'success')             AS success_count,
       COUNT(*) FILTER (WHERE p.status = 'failed')              AS failed_count,
       COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount,
       -- success percentage; NULLIF prevents a division-by-zero error
       round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants without payments still appear
GROUP BY m.id;
```

**With GORM:**

```go
type MerchantSummary struct {
	ID             int64
	Name           string
	Total          int64
	SuccessCount   int64
	FailedCount    int64
	SuccessAmount  int64
	SuccessRatePct *float64 // pointer: NULL for a merchant with no payments
}

var rows []MerchantSummary
err := db.Table("merchants m").
	Select(`m.id, m.name,
		COUNT(p.id) AS total,
		COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,
		COUNT(*) FILTER (WHERE p.status = 'failed') AS failed_count,
		COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount,
		round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct`).
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id").
	Scan(&rows).Error
```

GORM has no method for `FILTER`, so the expressions are written straight into `Select`. `SuccessRatePct` is a pointer so that `NULL` (Warung Ani) reads as `nil`, not 0.

**Result:**

| id | name | total | success_count | failed_count | success_amount | success_rate_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Toko Budi | 3 | 2 | 1 | 80000 | 66.7 |
| 2 | Kopi Sari | 3 | 2 | 0 | 80000 | 66.7 |
| 3 | Warung Ani | 0 | 0 | 0 | 0 | NULL |

Warung Ani has no payments, so its percentage is `NULL` (thanks to `NULLIF`), not a division-by-zero error.

- `COUNT(*) FILTER (WHERE p.status = 'success')` means "count rows, but only those with status `success`".
- The MySQL trick `SUM(status = 'success')` **fails** in PostgreSQL, because PostgreSQL can't sum boolean values (there is no `sum(boolean)`). `FILTER` is clearer to read, and the result is 0 for merchants with no payments.
- `NULLIF(COUNT(p.id), 0)` turns 0 into `NULL`. This prevents a *division by zero* error. A number divided by `NULL` gives `NULL`, not an error.

## 3. The integer division trap

**The problem:** a percentage query always returns 0 (or 100), even though the data clearly isn't like that.

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | success |
| 6 | pending |

```sql
SELECT COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) * 100 FROM payments;          -- always 0 or 100
SELECT 100.0 * COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) FROM payments;        -- correct
-- also correct: convert to numeric first, then round to 2 decimals
SELECT round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) FROM payments;
```

**With GORM:**

```go
var pct float64 // float, so the decimals are not lost
err := db.Model(&Payment{}).
	Select("round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2)").
	Scan(&pct).Error // pct = 66.67
```

The same trap exists in Go: if the result goes into an `int64`, the decimals are lost. Computing `success / total * 100` with two `int64` values in Go also gives 0.

**Result:**

| Query | Result |
| --- | --- |
| line 1: `... / COUNT(*) * 100` | `0` |
| line 2: `100.0 * ... / COUNT(*)` | `66.6666666666666667` |
| line 3: `round(...::numeric / COUNT(*) * 100, 2)` | `66.67` |

Line 1 is wrong because `4 / 6` is computed first as whole numbers, giving `0`, and `0 * 100` is still `0`.

The cause: in PostgreSQL, **a whole number divided by a whole number gives a whole number**, and the decimal part is dropped. So 7 successes out of 10 payments: `7 / 10` = `0`, then `0 * 100` = `0`.

The fix: multiply by `100.0` **first** (so the number becomes a decimal before dividing), or convert to `numeric` with `::numeric`. The order matters. `7 / 10 * 100.0` is still 0, because `7 / 10` is calculated first.

## 4. Percentage of the total

**The problem:** we want the number of payments per status, plus each one's percentage of all payments.

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | success |
| 6 | pending |

The same as in trick 3.

```sql
-- payment count per status + its percentage of all payments
SELECT status, COUNT(*),
       round(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage   -- divide by the grand total
FROM payments
GROUP BY status;
```

**With GORM:**

```go
type StatusShare struct {
	Status     string
	Count      int64
	Percentage float64
}

var rows []StatusShare
err := db.Model(&Payment{}).
	Select("status, COUNT(*) AS count, round(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage").
	Group("status").
	Scan(&rows).Error
```

**Result:**

| status | count | percentage |
| --- | --- | --- |
| success | 4 | 66.67 |
| failed | 1 | 16.67 |
| pending | 1 | 16.67 |

Each row is divided by the total of all payments, which is 6.

`SUM(COUNT(*)) OVER ()` means "add up the `COUNT(*)` results of all groups". The result is the total of all payments, attached to every row. This is a window function (see chapter 10).

## 5. One row per group: `DISTINCT ON`

**The problem:** we want the **latest** payment of each customer, one row per customer.

**Data:**

`payments` (other columns not shown)

| id | customer_id | created_at |
| --- | --- | --- |
| 1 | 1 | 2026-03-01 09:00 |
| 2 | 2 | 2026-03-01 10:00 |
| 3 | 1 | 2026-03-03 08:00 |
| 4 | 2 | 2026-03-03 11:00 |
| 5 | 1 | 2026-03-04 15:00 |
| 6 | 2 | 2026-03-04 16:00 |

```sql
-- the latest payment for each customer
SELECT DISTINCT ON (customer_id) *                -- keep one row per customer
FROM payments
ORDER BY customer_id, created_at DESC, id DESC;   -- newest first, so that one is kept
```

**With GORM:**

```go
var last []Payment
err := db.Select("DISTINCT ON (customer_id) *"). // one row per customer
	Order("customer_id, created_at DESC, id DESC"). // newest first
	Find(&last).Error
```

GORM has no method for `DISTINCT ON` (`Distinct()` only produces a plain `DISTINCT`), so it is written in `Select`. The result is full `payments` rows, so `Find` works.

**Result:** (other columns not shown)

| id | customer_id | created_at |
| --- | --- | --- |
| 5 | 1 | 2026-03-04 15:00 |
| 6 | 2 | 2026-03-04 16:00 |

Andi (customer 1) has 3 payments, and the latest is id 5. Bela (customer 2) also has 3, and the latest is id 6. Cici has no payments, so she does not appear.

How `DISTINCT ON (customer_id)` works: sort the data first with `ORDER BY`, then for each `customer_id` take **only the first row**. Because it is sorted by `created_at DESC`, the first row is the newest payment. `id DESC` is added so the result is predictable when two payments have the same time.

This is shorter than `ROW_NUMBER()` + a CTE. But `DISTINCT ON` can only take 1 row per group. For top-N (more than 1) per group, use `ROW_NUMBER()` or `LATERAL ... LIMIT N` (chapters 16 and 10).

## 6. The Nth highest value, and ties

**The problem:** (a) we want the **second** highest amount, and (b) we want the merchant with the highest total, but if two merchants tie for the highest total, both must show up.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Budi |
| 2 | Kopi Sari |
| 3 | Warung Ani |

`payments`

| id | merchant_id | amount | status |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | success |
| 2 | 1 | 30000 | failed |
| 3 | 1 | 30000 | success |
| 4 | 2 | 50000 | success |
| 5 | 2 | 30000 | success |
| 6 | 2 | 20000 | pending |

```sql
-- second highest distinct amount
SELECT DISTINCT amount FROM payments ORDER BY amount DESC OFFSET 1 LIMIT 1;

-- the merchant(s) (can be more than one) with the highest successful total
SELECT m.name, SUM(p.amount) AS total
FROM merchants m JOIN payments p ON p.merchant_id = m.id
WHERE p.status = 'success'
GROUP BY m.id
ORDER BY total DESC
FETCH FIRST 1 ROWS WITH TIES;   -- take the top one, plus any with the same total
```

**With GORM:**

```go
// (a) the second-highest distinct amount
var second int64
err := db.Model(&Payment{}).
	Distinct("amount").
	Order("amount DESC").
	Offset(1).Limit(1). // skip 1, take 1
	Scan(&second).Error // second = 30000

// (b) GORM has no method for FETCH ... WITH TIES, so use Raw
type MerchantTotal struct {
	Name  string
	Total int64
}
var top []MerchantTotal
err = db.Raw(`SELECT m.name, SUM(p.amount) AS total
	FROM merchants m JOIN payments p ON p.merchant_id = m.id
	WHERE p.status = ?
	GROUP BY m.id
	ORDER BY total DESC
	FETCH FIRST 1 ROWS WITH TIES`, "success").Scan(&top).Error
```

`Limit(1)` in GORM is the same as `LIMIT 1`: a merchant with a tied total is left out.

The first query returns `30000`. Without `DISTINCT`, the result is `50000`, because 50000 appears twice (ids 1 and 4), so the second row is 50000 too.

**Result:** second query

| name | total |
| --- | --- |
| Toko Budi | 80000 |
| Kopi Sari | 80000 |

Toko Budi (50000 + 30000) and Kopi Sari (50000 + 30000) both total 80000. With `LIMIT 1`, only one would show, even though both are the highest.

- `OFFSET 1 LIMIT 1` means "skip 1 row, then take 1 row". `DISTINCT` is used so the same amount isn't counted twice.
- `FETCH FIRST 1 ROWS WITH TIES` (PG 13+) is like `LIMIT 1`, but other rows whose value is **equal** to the last row are included too. If two merchants both have a total of 5 million at the top, both show up.

In MySQL, case (b) needs a `= (SELECT MAX(...))` subquery or `RANK()`.

## 7. `RETURNING`: save one query

**The problem:** after an `INSERT`/`UPDATE`/`DELETE`, we often need the resulting data (the new id, the remaining stock, the deleted rows). In MySQL, that usually needs an extra `SELECT`.

**Data:**

`orders`

| id | user_id | status | total_amount |
| --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 |
| 2 | 1 | PAID | 80000 |
| 3 | 2 | PENDING | 200000 |

`products`

| id | name | stock |
| --- | --- | --- |
| 1 | Keripik | 5 |
| 2 | Mouse | 3 |
| 3 | Teh Botol | 10 |
| 4 | Roti | 0 |

`email_queue`

| id | to_email |
| --- | --- |
| 1 | andi@mail.com |
| 2 | bela@mail.com |
| 3 | cici@mail.com |

In PostgreSQL, add `RETURNING` at the end of the statement, and the result comes back right away:

```sql
-- create a row and get its id right away
INSERT INTO orders (user_id, total_amount) VALUES (2, 300000) RETURNING id;

-- reduce stock and get the remaining amount at the same time. No row = not enough stock
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2 RETURNING stock;

-- empty a queue and fetch its contents at the same time
DELETE FROM email_queue WHERE id IN (
    -- take 100 ids, skipping rows another worker has locked
    SELECT id FROM email_queue ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED
) RETURNING *;
```

**With GORM:**

```go
// 1. Create: GORM adds RETURNING "id" by itself and fills order.ID
order := Order{UserID: 2, TotalAmount: 300000}
if err := db.Create(&order).Error; err != nil {
	// handle the error
}
fmt.Println(order.ID) // 4

// 2. cut stock only if there is enough; the remaining stock goes into p.Stock
var p Product
res := db.Model(&p).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "stock"}}}).
	Where("id = ? AND stock >= ?", 1, 2).
	Update("stock", gorm.Expr("stock - ?", 2)) // computed in the database
if res.RowsAffected == 0 {
	// no row changed = not enough stock
}
fmt.Println(p.Stock) // 3

// 3. take 100 emails and delete them from the queue at the same time
var emails []EmailQueue
sub := db.Model(&EmailQueue{}).Select("id").Order("id").Limit(100).
	Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}) // FOR UPDATE SKIP LOCKED
err := db.Clauses(clause.Returning{}). // RETURNING *: the deleted rows go into emails
	Where("id IN (?)", sub).
	Delete(&emails).Error
```

`clause.Returning` only works on PostgreSQL. On MySQL, GORM ignores it (GORM chapter "MySQL vs PostgreSQL").

**Result:**

Example 1 returns the new order's id, which is `4`.

Example 2, run three times in a row:

| Run | `RETURNING stock` gives |
| --- | --- |
| 1 | 3 |
| 2 | 1 |
| 3 | no rows: only 1 left, not enough |

Example 3 returns all three deleted rows (ids 1, 2, 3 with their emails), and afterwards `email_queue` is empty.

- Example 1: create an order and get its `id` right away (no `LAST_INSERT_ID()`).
- Example 2: reduce stock only if there is enough, and get what is left at the same time. If no row comes back, there wasn't enough stock.
- Example 3: take 100 emails from the queue and delete them from the table in one go. `SKIP LOCKED` lets several workers run at the same time without taking the same email (see chapter 12).

## 8. Upsert and "insert if it does not exist"

**Upsert** means "insert, but if the data already exists, update it instead". Example: counting product views per day. If today's row doesn't exist yet, create it. If it does, add 1.

**Data:**

`product_views`

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 4 |

`categories`

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |

Say today is `2026-03-10`.

```sql
-- add 1 view for today, or create the row if it does not exist yet
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE SET views = product_views.views + 1;

-- add the category only if it is not there yet, with no error
INSERT INTO categories (name) VALUES ('Makanan') ON CONFLICT (name) DO NOTHING;
```

**With GORM:**

```go
// add 1 view for today, or create the row if it does not exist
view := ProductView{ProductID: 1, ViewDate: time.Now(), Views: 1} // DATE column: the time part is dropped
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "product_id"}, {Name: "view_date"}}, // if these clash...
	DoUpdates: clause.Assignments(map[string]any{
		"views": gorm.Expr("product_views.views + 1"), // ...add 1 to the existing value
	}),
}).Create(&view).Error

// add a category only if it does not exist, without an error
res := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoNothing: true,
}).Create(&Category{Name: "Makanan"})
// res.RowsAffected == 0 means the category already exists
```

`time.Now()` uses the application's clock, while `CURRENT_DATE` uses the database's. The result is the same as long as the time zones match.

**Result:**

After the first query, today's row goes up by 1:

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 5 |

If the same query runs tomorrow (`2026-03-11`), there is no row for that date yet, so a new row `(1, 2026-03-11, 1)` is created.

The second query changes nothing, because `Makanan` already exists. There is no error; PostgreSQL just reports `INSERT 0 0` (0 rows added).

- `ON CONFLICT (...) DO UPDATE`: if it clashes with a unique key, run the update. `product_views.views` refers to the value already in the table.
- `ON CONFLICT (...) DO NOTHING`: if it already exists, just skip it with no error.

**Why this matters in PostgreSQL:** a plain `INSERT` that fails on a duplicate inside a transaction **breaks the whole transaction**, and every following statement is rejected (chapter 12). `ON CONFLICT` avoids that error in the first place.

## 9. Case-insensitive search

**The problem:** in MySQL (with the default collation), `'mouse'` and `'Mouse'` are treated as equal. In PostgreSQL they are **not**. Text comparison is case-sensitive.

**Data:**

`products`

| id | name |
| --- | --- |
| 1 | Mouse |
| 2 | Mouse Pad |
| 3 | Keyboard |

`users`

| id | email |
| --- | --- |
| 1 | Jason@Mail.com |

```sql
WHERE name = 'mouse'            -- does not match 'Mouse'
WHERE name ILIKE '%mouse%'      -- matches
WHERE lower(email) = lower($1)  -- with an index: CREATE INDEX ... ON users (lower(email))
```

**With GORM:**

```go
var products []Product
err := db.Where("name ILIKE ?", "%mouse%").Find(&products).Error // Mouse, Mouse Pad

email := "jason@mail.com" // what the user typed at login
var user User
err = db.Where("lower(email) = lower(?)", email).First(&user).Error // user 1
```

**Result:**

| Line | Result |
| --- | --- |
| `name = 'mouse'` | nothing (0 rows) |
| `name ILIKE '%mouse%'` | Mouse, Mouse Pad |
| `lower(email) = lower($1)`, `$1 = 'jason@mail.com'` | user 1 (`Jason@Mail.com`) |

- `ILIKE` is a `LIKE` that ignores upper/lower case.
- `lower(email) = lower($1)` turns both sides into lowercase before comparing. To keep it fast, create an index on `lower(email)` (an expression index).

**A common bug after moving from MySQL:** a user signs up with `Jason@Mail.com`, then logs in with `jason@mail.com`, and the login fails. The fix: always store emails in lowercase, or use a unique index on `lower(email)`.

## 10. Double quotes are not strings

**The problem:** in MySQL, `"Makanan"` can be used as text. In PostgreSQL, double quotes mean **a column or table name**, not text.

**Data:**

`products`

| id | name | category |
| --- | --- | --- |
| 1 | Keripik | Makanan |
| 2 | Mouse | Elektronik |
| 3 | Teh Botol | Minuman |
| 4 | Roti | Makanan |

```sql
SELECT * FROM products WHERE category = "Makanan";   -- WRONG: read as a column name
-- ERROR: column "Makanan" does not exist
SELECT * FROM products WHERE category = 'Makanan';   -- correct
```

**With GORM:**

```go
var products []Product
err := db.Where("category = ?", "Makanan").Find(&products).Error // Keripik, Roti
```

Pass values with `?`, do not write them into the string. GORM sends them as values, so this quote problem cannot happen. `db.Where("category = \"Makanan\"")` still fails with `column "Makanan" does not exist`.

**Result:** the first query fails with the error above. The second query (other columns not shown):

| id | name | category |
| --- | --- | --- |
| 1 | Keripik | Makanan |
| 4 | Roti | Makanan |

PostgreSQL reads `"Makanan"` as "a column named Makanan", then gets confused because that column doesn't exist. Text (strings) **always** uses single quotes: `'Makanan'`.

A related trap: don't create tables with uppercase names inside double quotes, like `CREATE TABLE "Categories"`. PostgreSQL turns unquoted names into lowercase. So afterwards `SELECT * FROM Categories` is read as `categories` and isn't found. Every query must write `"Categories"` exactly, quotes included.

## 11. `NOT IN` with NULL, and `NOT EXISTS`

**The problem:** we want customers who have **never** had a payment.

**Data:**

`customers`

| id | name |
| --- | --- |
| 1 | Andi |
| 2 | Bela |
| 3 | Cici |

`payments`

| id | customer_id |
| --- | --- |
| 1 | 1 |
| 2 | 2 |
| 3 | 1 |
| 4 | 2 |
| 5 | 1 |
| 6 | 2 |

```sql
-- customers who have never had a payment
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

**With GORM:**

```go
var customers []Customer
err := db.Where("NOT EXISTS (?)",
	db.Table("payments p").Select("1").Where("p.customer_id = customers.id"), // subquery
).Find(&customers).Error // Cici
```

A GORM query passed into `?` (without `Find`/`Scan` at the end) becomes a subquery.

**Result:**

| id | name |
| --- | --- |
| 3 | Cici |

Now look at the `NOT IN` trap. Say there is one more payment (id 7) from a guest without an account, so its `customer_id` is `NULL`.

```sql
-- NOT IN version: looks the same
SELECT c.* FROM customers c
WHERE c.id NOT IN (SELECT customer_id FROM payments);
```

Once payment id 7 exists, `NOT EXISTS` still returns Cici, but `NOT IN` becomes empty (0 rows) with no error. The reason: PostgreSQL cannot be sure that `3 <> NULL`, so no customer passes.

Same as MySQL: always choose `NOT EXISTS`, not `NOT IN (SELECT ...)`. If the `NOT IN` subquery result contains even one `NULL`, the whole result becomes empty with no error.

## 12. Filter a `LEFT JOIN` in `ON`

**The problem:** we want every user with their number of `PAID` orders, including users with no `PAID` orders (count 0).

**Data:**

`users`

| id | name |
| --- | --- |
| 1 | Andi |
| 2 | Bela |
| 3 | Cici |

`orders`

| id | user_id | status |
| --- | --- | --- |
| 1 | 1 | PAID |
| 2 | 1 | PAID |
| 3 | 2 | PENDING |

```sql
-- every user + their PAID order count (0 if none)
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- PAID filter in ON, not WHERE
GROUP BY u.id;
```

**With GORM:**

```go
type UserPaid struct {
	Name       string
	PaidOrders int64
}

var rows []UserPaid
err := db.Table("users u").
	Select("u.name, COUNT(o.id) AS paid_orders").
	Joins("LEFT JOIN orders o ON o.user_id = u.id AND o.status = ?", "PAID"). // the PAID condition in ON
	Group("u.id").
	Scan(&rows).Error
```

Do not move the condition into `.Where("o.status = ?", "PAID")`. GORM's `Where` becomes a normal `WHERE`, so Bela and Cici disappear.

**Result:**

| name | paid_orders |
| --- | --- |
| Andi | 2 |
| Bela | 0 |
| Cici | 0 |

If `o.status = 'PAID'` moves to `WHERE`, only one row is left, `Andi | 2`. Bela (her order is `PENDING`) and Cici (no orders) disappear.

Same as MySQL: the condition on the right table (`o.status = 'PAID'`) must go in `ON`, not in `WHERE`. If it goes in `WHERE`, users with no orders (whose `o.status` is `NULL`) are thrown out too, so the `LEFT JOIN` behaves like an `INNER JOIN`.

## 13. Reports without missing dates: `generate_series`

**The problem:** a daily revenue report. If there are no payments on the 5th, a plain `GROUP BY` won't show the 5th at all. The chart has a gap.

The fix: first build a list of **all** dates with `generate_series`, then `LEFT JOIN` the payments. Dates with no payments still show up with revenue 0.

**Data:**

`payments`

| amount | status | created_at |
| --- | --- | --- |
| 50000 | success | 2026-03-01 09:00 |
| 30000 | failed | 2026-03-01 10:00 |
| 30000 | success | 2026-03-03 08:00 |
| 50000 | success | 2026-03-03 11:00 |
| 30000 | success | 2026-03-04 15:00 |
| 20000 | pending | 2026-03-04 16:00 |

```sql
-- daily revenue for March 2026, days without payments still appear
SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-31', INTERVAL '1 day') d   -- days 1-31
LEFT JOIN payments p
       -- successful payments made on that day
       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day' AND p.status = 'success'
GROUP BY d ORDER BY d;
```

**With GORM:**

```go
type DailyRevenue struct {
	Day     time.Time
	Revenue int64
}

var days []DailyRevenue
err := db.Raw(`SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
	FROM generate_series(?::date, ?::date, INTERVAL '1 day') d
	LEFT JOIN payments p
	       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day' AND p.status = 'success'
	GROUP BY d ORDER BY d`, "2026-03-01", "2026-03-31").Scan(&days).Error
```

GORM has no method for `generate_series`, so use `Raw`. The start and end dates are still passed with `?`.

**Result:** 31 rows, one per date (cut in the middle):

| day | revenue |
| --- | --- |
| 2026-03-01 | 50000 |
| 2026-03-02 | 0 |
| 2026-03-03 | 80000 |
| 2026-03-04 | 30000 |
| 2026-03-05 | 0 |
| … | … |
| 2026-03-31 | 0 |

March 2 and 5 still show up, with 0. March 4 is only 30000, because the 20000 payment is still `pending`.

## 14. Group by month: `date_trunc`

**The problem:** we want total payments per month.

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 100000 | success | 2026-01-15 10:00 |
| 2 | 50000 | success | 2026-01-20 13:30 |
| 3 | 75000 | failed | 2026-02-03 09:00 |
| 4 | 200000 | success | 2026-03-17 14:22 |

```sql
-- total successful payments per month during 2026
SELECT date_trunc('month', created_at) AS month, SUM(amount)   -- cut the date to the month start
FROM payments
WHERE status = 'success' AND created_at >= '2026-01-01' AND created_at < '2027-01-01'
GROUP BY 1 ORDER BY 1;   -- 1 = the first column (month)
```

**With GORM:**

```go
type MonthlyTotal struct {
	Month time.Time
	Sum   int64
}

var rows []MonthlyTotal
err := db.Model(&Payment{}).
	Select("date_trunc('month', created_at) AS month, SUM(amount) AS sum").
	Where("status = ? AND created_at >= ? AND created_at < ?", "success", "2026-01-01", "2027-01-01").
	Group("month").Order("month"). // same as GROUP BY 1 ORDER BY 1
	Scan(&rows).Error
```

**Result:** (session time zone `Asia/Jakarta`, so it shows `+07`)

| month | sum |
| --- | --- |
| 2026-01-01 00:00:00+07 | 150000 |
| 2026-03-01 00:00:00+07 | 200000 |

February does not appear, because its only payment is `failed`. If empty months must still show, use the approach from trick 13.

`date_trunc('month', created_at)` "cuts" a date down to the start of the month. For example `2026-03-17 14:22` becomes `2026-03-01 00:00`. Every payment in March ends up with the same value, so they can be grouped with `GROUP BY`.

**Important for performance:** still write the date range filter as `>=` and `<` on the original column (`created_at`), so the index on `created_at` is used. `date_trunc` only belongs in `SELECT` and `GROUP BY`. If you write `WHERE date_trunc(...) = ...`, a normal index is not used.

## 15. `NULLS LAST` when sorting

**The problem:** when sorting prices from most expensive, products with no price (`NULL`) show up at the very top.

**Data:**

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 15000.00 |
| 2 | Mouse | 120000.00 |
| 3 | Teh Botol | NULL |
| 4 | Roti | 8000.00 |

```sql
SELECT * FROM products ORDER BY price DESC NULLS LAST;   -- most expensive first, NULL prices last
```

**With GORM:**

```go
var products []Product
err := db.Order("price DESC NULLS LAST").Find(&products).Error
```

**Result:** (other columns not shown)

| name | price |
| --- | --- |
| Mouse | 120000.00 |
| Keripik | 15000.00 |
| Roti | 8000.00 |
| Teh Botol | NULL |

Without `NULLS LAST`, Teh Botol (price `NULL`) would be the top row.

In PostgreSQL, `NULL` is treated as **larger** than every value. So `DESC` puts `NULL` at the **top**, and products with no price suddenly look like the "most expensive". (MySQL is the opposite: `NULL` is treated as the smallest.) `NULLS LAST` forces `NULL` to the bottom.

## 16. Keyset pagination with row comparison

**The problem:** pagination with `OFFSET 10000` gets slower on later pages, because the database still has to step over 10,000 rows first.

**Keyset pagination** doesn't use `OFFSET`. The application remembers the last row of the previous page, then asks for "the rows after that one".

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 535 | 2026-03-01 11:00 |
| 534 | 2026-03-01 10:00 |
| 533 | 2026-03-01 10:00 |
| 532 ← last | 2026-03-01 10:00 |
| 531 | 2026-03-01 10:00 |
| 530 | 2026-03-01 09:30 |

The last row on the previous page is id 532.

```sql
CREATE INDEX idx_payments_created_id ON payments (created_at DESC, id DESC);  -- page order

-- get the 20 payments after the last row of the previous page
SELECT * FROM payments
WHERE (created_at, id) < ('2026-03-01 10:00:00+07', 532)   -- older than the last row
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

**With GORM:**

```go
// lastCreatedAt and lastID come from the last row of the previous page
var page []Payment
err := db.Where("(created_at, id) < (?, ?)", lastCreatedAt, lastID).
	Order("created_at DESC, id DESC").
	Limit(20).
	Find(&page).Error
// next page: use CreatedAt and ID from page[len(page)-1]
```

**Result:**

| id | created_at |
| --- | --- |
| 531 | 2026-03-01 10:00 |
| 530 | 2026-03-01 09:30 |

533 and 534 have the same time as 532 but a bigger id, so they were already on the previous page. 531 has the same time and a smaller id, so it is included. No row is skipped or shown twice.

`(created_at, id) < ('2026-03-01 10:00:00+07', 532)` compares two columns at once. It means: `created_at` is smaller, **or** `created_at` is equal but `id` is smaller. `id` is the tie-breaker when several payments have the same time.

PostgreSQL can use a composite index for a row comparison `(a, b) < (x, y)` like this, so this form is both short and fast. In MySQL, it is safer to write it with `OR`.

## 17. An index for every foreign key

**The problem:** PostgreSQL does **not** automatically create an index for foreign key columns (MySQL/InnoDB does). Without an index, a `JOIN` on that column is slow. A `DELETE` on the parent table is slow too, because PostgreSQL has to search the whole child table for child rows.

The query below finds foreign keys that have no index yet:

```sql
-- find FKs that have no index (simple version: the first FK column)
SELECT c.conrelid::regclass AS table_name, a.attname AS fk_column
FROM pg_constraint c
JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
WHERE c.contype = 'f'          -- only foreign key constraints
  AND NOT EXISTS (              -- with no index that starts with that column
      SELECT 1 FROM pg_index i
      WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1]
  );
```

**Example result**, if `payments.merchant_id` already has an index but `payments.customer_id` does not:

| table_name | fk_column |
| --- | --- |
| payments | customer_id |

This query is a simple version: it only checks the first column of each foreign key, and only checks whether that column is the first column of some index.

## 18. Delete duplicates, keep one

**The problem:** the `guestbooks` table has several rows with the same email. We want to keep one row per email (the one with the smallest `id`) and delete the rest.

**Data:**

`guestbooks`

| id | email |
| --- | --- |
| 1 | a@mail.com |
| 2 | b@mail.com |
| 3 | a@mail.com |
| 4 | a@mail.com |
| 5 | b@mail.com |

```sql
-- delete duplicate emails, keep the row with the smallest id
DELETE FROM guestbooks g
USING guestbooks g2                -- pair the table with itself
WHERE g.email = g2.email AND g.id > g2.id;

-- without an id column: use ctid (the physical row address)
DELETE FROM guestbooks a USING guestbooks b
WHERE a.email = b.email AND a.ctid > b.ctid;
```

**With GORM:**

```go
res := db.Exec(`DELETE FROM guestbooks g
	USING guestbooks g2
	WHERE g.email = g2.email AND g.id > g2.id`)
fmt.Println(res.RowsAffected) // 3
```

GORM has no method for `DELETE ... USING`, so use `Exec`. `RowsAffected` holds the number of deleted rows.

**Result:** `guestbooks` after the first query (PostgreSQL reports `DELETE 3`):

| id | email |
| --- | --- |
| 1 | a@mail.com |
| 2 | b@mail.com |

Rows 3 and 4 have a match `a@mail.com` with a smaller id (id 1), and row 5 has a match `b@mail.com` (id 2). So all three are deleted.

How to read it: the `guestbooks` table is paired with itself (`g` and `g2`). Delete row `g` if there is another row `g2` with the same email and a smaller `id`. The row with the smallest `id` has no smaller partner, so it survives.

If the table has no `id` column, use `ctid`, the physical address PostgreSQL keeps for every row.

## 19. `COUNT(*)` on a large table is slow

**The problem:** `SELECT COUNT(*) FROM payments` feels slow on a table with millions of rows.

The cause is MVCC (chapter 12): each transaction may see a different version of the data, so PostgreSQL has to check every row to see whether it is visible to this transaction. There is no ready-made total to just read.

If an **approximate** number is enough (e.g. "about 1.2 million transactions" on a dashboard), take it from the statistics:

```sql
-- estimated row count from the statistics, returns instantly
SELECT reltuples::bigint AS estimate FROM pg_class WHERE oid = 'payments'::regclass;
```

**With GORM:**

```go
var total int64
db.Model(&Payment{}).Count(&total) // SELECT count(*): exact, but slow on a large table

var estimate int64 // estimate from statistics, instant
db.Raw("SELECT reltuples::bigint FROM pg_class WHERE oid = 'payments'::regclass").Scan(&estimate)

var exists bool // only need to know if any row exists
db.Raw("SELECT EXISTS (SELECT 1 FROM payments)").Scan(&exists)
```

If you only want to know "is there any data or not", use `EXISTS`, not `COUNT(*) > 0`. `EXISTS` stops as soon as it finds one row.

## 20. Check the result before committing

**The problem:** we are about to run a big `UPDATE` and want to make sure the result is right before it is saved for good.

**Data:**

`products`

| id | name | category | price |
| --- | --- | --- | --- |
| 1 | Keripik | Makanan | 15000.00 |
| 2 | Mouse | Elektronik | 120000.00 |
| 3 | Teh Botol | Minuman | NULL |
| 4 | Roti | Makanan | 8000.00 |

```sql
BEGIN;      -- start a transaction
-- raise prices by 10% and show the changed rows
UPDATE products SET price = price * 1.1 WHERE category = 'Makanan' RETURNING id, name, price;
-- check the result
ROLLBACK;   -- undo everything (or COMMIT to keep it)
```

**With GORM:**

```go
tx := db.Begin() // BEGIN

var changed []Product
tx.Model(&changed).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "id"}, {Name: "name"}, {Name: "price"}}}).
	Where("category = ?", "Makanan").
	Update("price", gorm.Expr("price * ?", 1.1)) // the changed rows go into changed

fmt.Println(changed) // check the result
tx.Rollback()        // undo everything (or tx.Commit() to save)
```

**Result:** what `RETURNING` shows:

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 16500.00 |
| 4 | Roti | 8800.00 |

After `ROLLBACK`, the prices go back to 15000.00 and 8000.00, as if the `UPDATE` never ran.

Run the change inside `BEGIN` and look at the result through `RETURNING`. If it is wrong, `ROLLBACK` and nothing changes. If it is right, `COMMIT`.

Because structure changes (DDL) can also be rolled back in PostgreSQL, you can try an `ALTER TABLE` the same way.

## 21. Small PostgreSQL habits

- Table and column names in lowercase `snake_case` (e.g. `order_details`), without quotes.
- Text (strings) always in single quotes.
- Use `TIMESTAMPTZ` (timestamp with time zone) for event times and `NUMERIC` for money.
- Use `GENERATED ... AS IDENTITY` for new ids, and `RETURNING` to get them.
- Create an index for every foreign key.
- In production, create indexes with `CREATE INDEX CONCURRENTLY` (it doesn't block writes to the table).
- Set `lock_timeout` before running migrations in production.
- Don't leave transactions open for a long time (`idle in transaction`).
