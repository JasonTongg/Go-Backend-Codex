A collection of query tricks that came up while doing exercises. Many of them are **traps**: the query runs without errors and the result looks right, but it is wrong. The examples use the `merchants`, `customers`, `payments`, `products`, `orders`, and `order_details` tables. Each trick comes with a small piece of sample data and the query result.

## GORM models

Every trick also has a **GORM** version. All GORM examples use the structs below, and `db` is a `*gorm.DB` already connected to MySQL (how to connect is in the GORM "Connection" chapter). GORM guesses the table name from the struct name, for example `Payment` → `payments`. Examples that use `clause` need the import `gorm.io/gorm/clause`.

Queries that use `JOIN`, `GROUP BY`, or window functions are written with `Table(...)`, `Select(...)`, `Joins(...)`, and the result is read with `Scan` into a small struct whose fields match the result column names (`total_payment` → `TotalPayment`). Queries that are too long for the query builder are written with `db.Raw`.

```go
type Merchant struct {
	ID      int64
	Name    string
	Balance int64
}

type Customer struct {
	ID   int64
	Name string
}

type Payment struct {
	ID         int64
	MerchantID int64
	CustomerID int64
	Amount     int64
	Status     string // success, failed, pending
	CreatedAt  time.Time
}

type User struct {
	ID   int64
	Name string
}

type Order struct {
	ID          int64
	UserID      int64
	Status      string // PAID, PENDING, ...
	TotalAmount int64
	OrderedAt   time.Time
}

type OrderDetail struct {
	OrderID   int64
	ProductID int64
	Quantity  int
}

type Category struct {
	ID   int64
	Name string
}

type Product struct {
	ID         int64
	Name       string
	CategoryID int64
	Stock      int
}

type Menu struct {
	ID   int64
	Name string
}

type ProductView struct {
	ProductID int64     `gorm:"primaryKey"`
	ViewDate  time.Time `gorm:"primaryKey;type:date"` // DATE column
	Views     int
}

type Guestbook struct {
	ID    int64
	Email string
}

// status values used in the examples, so they are not mistyped in many places
const (
	PaymentSuccess = "success"
	OrderPaid      = "PAID"
)
```

### When GORM is automatic, and when you write SQL pieces

GORM can build a query by itself when its shape can be guessed from the struct:

- `db.Find(&merchants)` → `SELECT * FROM merchants`
- `db.First(&m, id)` → `SELECT * FROM merchants WHERE merchants.id = ? ORDER BY merchants.id LIMIT 1`
- `db.Where(&Order{UserID: userID, Status: OrderPaid}).Find(&orders)` → `SELECT * FROM orders WHERE orders.user_id = ? AND orders.status = 'PAID'`. Fields with a zero value (`0`, `""`) are not used as conditions.
- `db.Create(&p)`, `db.Save(&p)`, `db.Delete(&p)` to insert, update, and delete one row.
- `db.Preload("Payments").Find(&merchants)` → two queries: get the merchants, then get every payment of those merchants.

The tricks in this chapter use `COUNT` after a `LEFT JOIN`, `CASE`, window functions, `EXISTS`, and `ON DUPLICATE KEY UPDATE`. GORM has no method for all of these, so those parts are written as strings in `Select`, `Joins`, `Where`, or `Raw`. GORM still does the rest: it puts the SQL in order, fills in `?` safely, and puts the result into the struct.

The automatic version sometimes looks easier, but it is slower. For example, for trick 1:

```go
type Merchant struct {
	ID       int64
	Name     string
	Balance  int64
	Payments []Payment // has many relation: payments.merchant_id → merchants.id
}

var merchants []Merchant
err := db.Preload("Payments").Find(&merchants).Error
for _, m := range merchants {
	fmt.Println(m.Name, len(m.Payments)) // the payment count is computed in Go
}
```

The result is correct, but every payment row is pulled into the application just to be counted. If one merchant has 100,000 payments, all 100,000 rows are read. With `COUNT(p.id)`, the database sends only one number per merchant.

Examples that take input (an id, an amount, a keyword, a page) are written as functions, for example `ChargeMerchant(db, merchantID, amount)`. The values go in through `?`, and GORM fills them in safely. Do not glue values directly into the query string, because that invites SQL injection.

If you want to write columns as Go fields (not strings), there is the `gorm.io/gen` library, which generates query code from your structs. It needs a code generation step, and it is not covered here.

## 1. "Including zero": `LEFT JOIN` + `COUNT(column)`

Task: show every merchant **including those with no payments yet**, with their payment count.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Andi |
| 2 | Toko Budi |
| 3 | Toko Citra |

`payments`

| id | merchant_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 1 |
| 4 | 2 |
| 5 | 2 |
| 6 | 2 |
| 7 | 1 |

Toko Citra (id 3) has no payments at all.

```sql
-- WRONG: INNER JOIN drops merchants without payments
SELECT m.name, COUNT(*) FROM payments p JOIN merchants m ON m.id = p.merchant_id GROUP BY m.name;

-- WRONG: COUNT(*) counts the NULL row from the LEFT JOIN → a merchant without payments gets 1
SELECT m.name, COUNT(*) FROM merchants m LEFT JOIN payments p ON p.merchant_id = m.id GROUP BY m.id, m.name;

-- RIGHT: COUNT(p.id) skips NULL, so a merchant without payments gets 0
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- every merchant still appears
GROUP BY m.id, m.name;
```

**With GORM:**

```go
// result holder: field names match the result columns (total_payment → TotalPayment)
type MerchantCount struct {
	Name         string
	TotalPayment int64
}

var rows []MerchantCount
err := db.Table("merchants m").
	Select("m.name, COUNT(p.id) AS total_payment"). // COUNT(p.id), not COUNT(*)
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id"). // every merchant still shows up
	Group("m.id, m.name").
	Scan(&rows).Error
```

`Scan` is used (not `Find`) because the result is not a full `merchants` row, only a name and a count.

**Result** of the right query:

| name | total_payment |
| --- | --- |
| Toko Andi | 4 |
| Toko Budi | 3 |
| Toko Citra | **0** |

With the first query (`JOIN`), Toko Citra does not show up. With the second query (`COUNT(*)`), Toko Citra wrongly gets 1.

Why the first two queries are wrong:

- **`INNER JOIN`** (a plain `JOIN`) only keeps merchants that have a match in `payments`. Merchants without payments disappear from the result.
- **`COUNT(*)`** counts **rows**. `LEFT JOIN` still produces one row for a merchant without payments (with the payment columns set to NULL), so that merchant is counted as 1, not 0.
- **`COUNT(p.id)`** only counts values that are **not NULL**, so a merchant without payments gets 0.

To make it visible, this is the table after the `LEFT JOIN`, **before** counting per merchant:

| m.name | p.id | counted by `COUNT(*)`? | counted by `COUNT(p.id)`? |
| --- | --- | --- | --- |
| Toko Andi | 1 | ✅ | ✅ |
| Toko Andi | 2 | ✅ | ✅ |
| Toko Andi | 3 | ✅ | ✅ |
| Toko Andi | 7 | ✅ | ✅ |
| Toko Budi | 4 | ✅ | ✅ |
| Toko Budi | 5 | ✅ | ✅ |
| Toko Budi | 6 | ✅ | ✅ |
| Toko Citra | NULL | ✅ | ❌ |

Toko Citra has no payments, but the `LEFT JOIN` still writes **one row** for it, so that Toko Citra shows up in the result. Because there is no matching payment, the `payments` columns in that row are NULL.

- `COUNT(*)` asks "how many **rows** are there?". Toko Citra has one row, so the result is 1, even though it has 0 payments.
- `COUNT(p.id)` asks "how many **`p.id` values are not NULL**?". In Toko Citra's row, `p.id` is NULL, so it is not counted. The result is 0, which is correct.

Think of a shopping list per person. Citra bought nothing, but her name is still written on the list with an empty item column. Counting rows means counting names, so Citra counts as 1. Counting the items that actually exist gives Citra 0.

The trick: put the table whose rows must all appear on the **left** of the `LEFT JOIN`, then count a column from the **right** table.

## 2. Put filters on the right table in `ON`, not `WHERE`

Task: the number of **PAID** orders per user. Users with no PAID order still appear with 0.

**Data:**

`users`

| id | name |
| --- | --- |
| 1 | Ani |
| 2 | Beni |
| 3 | Caca |

`orders`

| id | user_id | status |
| --- | --- | --- |
| 1 | 1 | PAID |
| 2 | 1 | PAID |
| 3 | 2 | PENDING |
| 4 | 1 | PAID |
| 5 | 2 | PAID |

```sql
-- PAID orders per user; users without a PAID order still show 0
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- filter in ON: the user still appears
GROUP BY u.id, u.name;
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
	// the status filter goes inside the Joins string (the ON part), not in Where
	Joins("LEFT JOIN orders o ON o.user_id = u.id AND o.status = ?", OrderPaid).
	Group("u.id, u.name").
	Scan(&rows).Error
```

Do not move this filter to `.Where("o.status = ?", OrderPaid)`. GORM puts it in `WHERE`, and users without a PAID order disappear from the result (the reason is explained below the result table).

**Result:**

| name | paid_orders |
| --- | --- |
| Ani | 3 |
| Beni | 1 |
| Caca | **0** |

If `o.status = 'PAID'` is moved to `WHERE`, users without a PAID order **disappear** (Relations, Joins & Table Design chapter). The reason: `WHERE` runs after the join, and a user row without orders has `o.status` = NULL, so it does not pass `= 'PAID'`. When the condition is in `ON`, it only affects which rows get paired, not which users appear.

The same applies to chained joins (joining more than two tables):

**Data:** the same `orders` as above, plus:

`products`

| id | name |
| --- | --- |
| 1 | Kopi |
| 2 | Teh |
| 3 | Roti |

`order_details`

| order_id | product_id | quantity |
| --- | --- | --- |
| 1 | 1 | 2 |
| 3 | 1 | 5 |
| 2 | 2 | 1 |
| 5 | 2 | 3 |

Order 3 is still `PENDING`, the other orders are PAID. Roti has never been bought.

```sql
-- units sold per product, only from PAID orders, unsold products still show 0
SELECT pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold
FROM products pr
LEFT JOIN order_details od ON od.product_id = pr.id   -- every product still appears
LEFT JOIN orders o ON o.id = od.order_id AND o.status = 'PAID'   -- only pair PAID orders
GROUP BY pr.id, pr.name;
```

**With GORM:**

```go
type ProductSold struct {
	Name string
	Sold int64
}

var rows []ProductSold
err := db.Table("products pr").
	Select("pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold").
	Joins("LEFT JOIN order_details od ON od.product_id = pr.id"). // every product still shows up
	Joins("LEFT JOIN orders o ON o.id = od.order_id AND o.status = ?", OrderPaid). // PAID orders only
	Group("pr.id, pr.name").
	Scan(&rows).Error
```

**Result:** Kopi 2, Teh 4, Roti 0. With a plain `SUM(od.quantity)`, Kopi becomes 7, because the 5 from order 3, which is still `PENDING`, is counted too.

This query has an extra trap. `od.quantity` from orders that are **not** PAID still gets joined, because the join to `order_details` knows nothing about the order status. That is why quantity is only summed when `o.id` exists (meaning the order is PAID). A cleaner alternative: join `orders` and `order_details` in a subquery first, then `LEFT JOIN` the result to `products`.

## 3. Conditional aggregation: many counts in one query

**Conditional aggregation** means counting with a condition inside the aggregate function. This way one query can produce many numbers at once, for example the number of successful and failed payments per merchant.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Andi |
| 2 | Toko Budi |
| 3 | Toko Citra |

`payments`

| id | merchant_id | amount | status |
| --- | --- | --- | --- |
| 1 | 1 | 5000.00 | success |
| 2 | 1 | 3000.00 | failed |
| 3 | 1 | 2000.00 | success |
| 4 | 2 | 5000.00 | success |
| 5 | 2 | 2000.00 | failed |
| 6 | 2 | 2000.00 | success |
| 7 | 1 | 1000.00 | pending |

Toko Citra (id 3) has no payments yet.

```sql
-- total, success, failed, amount, and success rate per merchant
SELECT
    m.id, m.name,
    COUNT(p.id)                                   AS total,
    COALESCE(SUM(p.status = 'success'), 0)        AS success_count,   -- number of successful payments
    COALESCE(SUM(p.status = 'failed'), 0)         AS failed_count,   -- number of failed payments
    -- total amount of successful payments
    COALESCE(SUM(IF(p.status = 'success', p.amount, 0)), 0) AS success_amount,
    ROUND(AVG(p.status = 'success') * 100, 1)     AS success_rate_pct   -- percent of successful payments
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants without payments still appear
GROUP BY m.id, m.name;
```

**With GORM:**

```go
type MerchantStats struct {
	ID             int64
	Name           string
	Total          int64
	SuccessCount   int64
	FailedCount    int64
	SuccessAmount  int64
	SuccessRatePct *float64 // pointer: NULL when the merchant has no payments yet
}

var rows []MerchantStats
err := db.Table("merchants m").
	Select(`m.id, m.name,
		COUNT(p.id) AS total,
		COALESCE(SUM(p.status = 'success'), 0) AS success_count,
		COALESCE(SUM(p.status = 'failed'), 0) AS failed_count,
		COALESCE(SUM(IF(p.status = 'success', p.amount, 0)), 0) AS success_amount,
		ROUND(AVG(p.status = 'success') * 100, 1) AS success_rate_pct`).
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id, m.name").
	Scan(&rows).Error
```

Long expressions are written as they are in `Select`. A backtick string (`` ` ``) can span several lines.

**Result** (some columns):

| name | total | success_count | success_amount | success_rate_pct |
| --- | --- | --- | --- | --- |
| Toko Andi | 4 | 2 | 7000.00 | 50.0 |
| Toko Budi | 3 | 2 | 7000.00 | 66.7 |
| Toko Citra | 0 | 0 | 0.00 | NULL |

How it works:

- In MySQL, a comparison like `p.status = 'success'` gives **1** (true) or **0** (false).
- So `SUM(p.status = 'success')` = the number of matching rows (it adds up the 1s).
- And `AVG(p.status = 'success')` = the ratio, a number from 0 to 1. Multiply by 100 to get a percentage.
- A merchant without payments gives `NULL` from `SUM`/`AVG`, because all its rows are NULL. That is why they are wrapped in `COALESCE` to turn it into 0.
- A version that works in every database (portable): `COUNT(CASE WHEN p.status = 'success' THEN 1 END)`.

Note: the task "total successful **amount** per merchant" needs `SUM(p.amount)`, not `COUNT(*)`. "Amount" means money, not the number of transactions.

## 4. Percentage of the total: `SUM(COUNT(*)) OVER ()`

This query counts payments per status together with their percentage of all payments.

**Data:**

`payments`

| id | status |
| --- | --- |
| 1 | success |
| 2 | failed |
| 3 | success |
| 4 | success |
| 5 | failed |
| 6 | success |
| 7 | pending |

That is 7 payments: 4 `success`, 2 `failed`, and 1 `pending`.

```sql
-- payments per status and their percentage of the total
SELECT status, COUNT(*) AS total,
       -- divide this status's count by the total of all, as a percent
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM payments
GROUP BY status;
```

**With GORM:**

```go
type StatusPct struct {
	Status     string
	Total      int64
	Percentage float64
}

var rows []StatusPct
err := db.Model(&Payment{}).
	Select("status, COUNT(*) AS total, ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage").
	Group("status").
	Scan(&rows).Error
```

**Result:**

| status | total | percentage |
| --- | --- | --- |
| success | 4 | 57.14 |
| failed | 2 | 28.57 |
| pending | 1 | 14.29 |

All statuses together = 7, so `success` = 4 / 7 × 100 = 57.14.

`COUNT(*)` counts per status, then `SUM(COUNT(*)) OVER ()` adds all those results into the overall total (full explanation in the Window Functions chapter).

Without a window function, the overall total has to come from a subquery: `COUNT(*) / (SELECT COUNT(*) FROM payments)`.

## 5. The N-th highest value (e.g. the second)

Task: the second highest **distinct** (no duplicates) payment amount. For example, if the amounts are 5000, 5000, 3000, 2000, the answer is 3000, not 5000.

**Data:**

`payments`

| id | amount |
| --- | --- |
| 1 | 5000.00 |
| 2 | 3000.00 |
| 3 | 2000.00 |
| 4 | 5000.00 |
| 5 | 2000.00 |
| 6 | 2000.00 |
| 7 | 1000.00 |

The distinct values are 5000, 3000, 2000, 1000, so the answer is **3000**.

```sql
-- WRONG: returns the top TWO rows, not the second value
SELECT DISTINCT * FROM payments ORDER BY amount DESC LIMIT 2;

-- RIGHT (option 1): distinct values, skip 1, take 1
SELECT DISTINCT amount FROM payments ORDER BY amount DESC LIMIT 1 OFFSET 1;

-- RIGHT (option 2): DENSE_RANK, which also shows every payment with that value
WITH r AS (SELECT p.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk FROM payments p)
SELECT * FROM r WHERE rnk = 2;

-- RIGHT (option 3): without a window function
SELECT MAX(amount) FROM payments WHERE amount < (SELECT MAX(amount) FROM payments);
```

**With GORM:**

```go
type RankedPayment struct {
	Payment     // every payments column
	Rnk     int // extra column from DENSE_RANK
}

// approach 1: just the n-th highest value (n = 2 for the second value)
func NthHighestAmount(db *gorm.DB, n int) (amount int64, found bool, err error) {
	var amounts []int64
	err = db.Model(&Payment{}).
		Distinct("amount").
		Order("amount DESC").
		Limit(1).Offset(n - 1). // skip the top n-1 values
		Pluck("amount", &amounts).Error
	if err != nil || len(amounts) == 0 {
		return 0, false, err // there is no n-th value
	}
	return amounts[0], true, nil
}

// approach 2: every payment whose amount is the n-th highest
func PaymentsWithNthHighest(db *gorm.DB, n int) ([]RankedPayment, error) {
	var rows []RankedPayment
	ranked := db.Model(&Payment{}).
		Select("payments.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk")
	err := db.Table("(?) AS r", ranked). // the subquery is used like a table
		Where("rnk = ?", n).
		Scan(&rows).Error
	return rows, err
}

// approach 3: the second value only, without a window function
func SecondHighestAmount(db *gorm.DB) (*int64, error) {
	var second *int64 // nil when there is no second value
	err := db.Model(&Payment{}).
		Select("MAX(amount)").
		Where("amount < (?)", db.Model(&Payment{}).Select("MAX(amount)")).
		Scan(&second).Error
	return second, err
}

// example: NthHighestAmount(db, 2) and PaymentsWithNthHighest(db, 2) match the SQL above
```

When a `*gorm.DB` is passed as an argument (`Table("(?) AS r", ranked)` or `Where("amount < (?)", ...)`), GORM writes it as a subquery inside the parentheses.

**Result:**

- WRONG query: two rows with amount 5000.00 (id 1 and id 4), not the second highest value.
- Ways 1 and 3: one number, `3000.00`.
- Way 2: one row, payment id 2 (`3000.00`) with `rnk` = 2.

Why the first way is wrong: `DISTINCT *` removes nothing, because every row is already unique by `id`. `DISTINCT` must be applied to the value column only (`DISTINCT amount`).

## 6. "The highest" can be more than one: careful with `LIMIT 1`

Task: the merchant(s) (one **or more**) with the highest successful total.

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Andi |
| 2 | Toko Budi |
| 3 | Toko Citra |

`payments`

| id | merchant_id | amount | status |
| --- | --- | --- | --- |
| 1 | 1 | 5000.00 | success |
| 3 | 1 | 2000.00 | success |
| 4 | 2 | 5000.00 | success |
| 6 | 2 | 2000.00 | success |

Only `success` payments count. The totals are tied: Toko Andi 5000 + 2000 = 7000, Toko Budi 5000 + 2000 = 7000.

```sql
-- not quite right: if two merchants have the same total, one gets cut off
SELECT m.name FROM ... GROUP BY m.id ORDER BY SUM(p.amount) DESC LIMIT 1;

-- RIGHT: every tie is included
WITH totals AS (
    -- successful payment total per merchant
    SELECT m.id, m.name, SUM(p.amount) AS total
    FROM merchants m JOIN payments p ON p.merchant_id = m.id
    WHERE p.status = 'success'
    GROUP BY m.id, m.name
)
-- take every merchant whose total equals the highest value
SELECT * FROM totals WHERE total = (SELECT MAX(total) FROM totals);
```

**With GORM:**

```go
type MerchantTotal struct {
	ID    int64
	Name  string
	Total int64
}

// a CTE is easier to read when written directly with Raw
var rows []MerchantTotal
err := db.Raw(`
	WITH totals AS (
		SELECT m.id, m.name, SUM(p.amount) AS total
		FROM merchants m JOIN payments p ON p.merchant_id = m.id
		WHERE p.status = ?
		GROUP BY m.id, m.name
	)
	SELECT * FROM totals WHERE total = (SELECT MAX(total) FROM totals)`, PaymentSuccess).
	Scan(&rows).Error
```

Avoid `.Order("total DESC").Limit(1)` or `First` here: both are the same as `LIMIT 1`, so merchants with a tie get cut off.

**Result:** the `LIMIT 1` query returns only one merchant (Toko Andi or Toko Budi, not guaranteed which). The right query returns both:

| id | name | total |
| --- | --- | --- |
| 1 | Toko Andi | 7000.00 |
| 2 | Toko Budi | 7000.00 |

`LIMIT 1` always takes just one row. If two merchants have exactly the same total, one of them is cut off without warning. The right way: compute the highest value first, then take **every** merchant with that value.

Another way: `RANK() OVER (ORDER BY total DESC) = 1`.

## 7. Top-N per group

Examples: "the 2 largest payments of each merchant" or "the last payment of each customer".

**Data:**

`payments`

| id | merchant_id | customer_id | amount | created_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 5000.00 | 2026-01-05 09:00:00 |
| 2 | 1 | 2 | 3000.00 | 2026-01-20 14:00:00 |
| 3 | 1 | 1 | 2000.00 | 2026-03-02 10:00:00 |
| 4 | 2 | 2 | 5000.00 | 2026-03-10 08:00:00 |
| 5 | 2 | 4 | 2000.00 | 2026-03-15 11:00:00 |
| 6 | 2 | 1 | 2000.00 | 2026-03-20 16:00:00 |
| 7 | 1 | 2 | 1000.00 | 2026-03-31 10:00:00 |

```sql
-- the 2 largest payments per merchant
WITH ranked AS (
    -- number rows 1, 2, 3... per merchant, largest amount first
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn
    FROM payments p
)
SELECT * FROM ranked WHERE rn <= 2;   -- keep the top 2 of each merchant

-- the LATEST payment of each customer
WITH last AS (
    -- number 1 = the newest payment of each customer
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn
    FROM payments p
)
SELECT * FROM last WHERE rn = 1;   -- keep only the newest one
```

**With GORM:**

```go
type RankedRow struct {
	Payment
	Rn int
}

// the n largest payments per merchant
func TopPaymentsPerMerchant(db *gorm.DB, n int) ([]RankedRow, error) {
	var rows []RankedRow
	err := db.Table("(?) AS ranked",
		db.Model(&Payment{}).
			Select("payments.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn")).
		Where("rn <= ?", n).
		Scan(&rows).Error
	return rows, err
}

// the latest payment of each customer
func LatestPaymentPerCustomer(db *gorm.DB) ([]RankedRow, error) {
	var rows []RankedRow
	err := db.Table("(?) AS last",
		db.Model(&Payment{}).
			Select("payments.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn")).
		Where("rn = ?", 1).
		Scan(&rows).Error
	return rows, err
}

// example: TopPaymentsPerMerchant(db, 2) matches the SQL above
```

GORM writes this subquery as a derived table (`SELECT * FROM (SELECT ...) AS ranked WHERE rn <= 2`). The result is the same as the `WITH` version.

**Result** for the 2 biggest payments per merchant (some columns shown):

| id | merchant_id | amount | rn |
| --- | --- | --- | --- |
| 1 | 1 | 5000.00 | 1 |
| 2 | 1 | 3000.00 | 2 |
| 4 | 2 | 5000.00 | 1 |
| 5 | 2 | 2000.00 | 2 |

Payments 5 and 6 are both 2000.00. Id 5 is picked because `id` decides the order (smaller first).

The second query (the last payment of each customer) returns id 6 for customer 1, id 7 for customer 2, and id 5 for customer 4. Customer 3 does not show up because they have no payments yet.

How: number the rows in each group with `ROW_NUMBER`, then keep the numbers you want. A window function cannot go in `WHERE`, so the result is filtered outside through a CTE.

`id` is added to `ORDER BY` so the order is fixed when values are equal.

## 8. Finding rows without a match: choose `NOT EXISTS`

Task: customers who have **never** paid.

**Data:**

`customers`

| id | name |
| --- | --- |
| 1 | Ani |
| 2 | Beni |
| 3 | Caca |
| 4 | Dodi |

`payments`

| id | customer_id | status |
| --- | --- | --- |
| 1 | 1 | success |
| 2 | 2 | failed |
| 3 | 1 | success |
| 4 | 2 | success |
| 5 | 4 | failed |
| 6 | 1 | success |
| 7 | 2 | pending |

Caca (id 3) has never paid, and the only payment from Dodi (id 4) failed.

```sql
-- customers who have never paid
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

**With GORM:**

```go
var customers []Customer
err := db.Where("NOT EXISTS (?)",
	db.Table("payments p").
		Select("1").
		Where("p.customer_id = customers.id")). // the main table has no alias: customers
	Find(&customers).Error
```

`Find(&customers)` produces `FROM customers` without an alias, so the subquery refers to `customers.id`, not `c.id`.

**Result:**

| id | name |
| --- | --- |
| 3 | Caca |

**The `NOT IN` trap:** `NOT IN (SELECT customer_id FROM ...)` returns **zero rows** if there is even one NULL in the subquery result (Subqueries, Union & CTEs chapter). So use `NOT EXISTS`. `LEFT JOIN ... WHERE p.id IS NULL` is also safe.

For "at least one", `EXISTS` fits better than a join + `GROUP BY` + `HAVING COUNT(...) >= 1`:

```sql
-- customers with at least one successful payment
SELECT c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');
```

**With GORM:**

```go
var names []string
err := db.Model(&Customer{}).
	Where("EXISTS (?)",
		db.Table("payments p").
			Select("1").
			Where("p.customer_id = customers.id AND p.status = ?", PaymentSuccess)).
	Pluck("name", &names).Error
```

**Result:** Ani and Beni. Dodi does not show up because his payment failed, and Caca has never paid.

To see the `NOT IN` trap, say there is one more payment with a NULL `customer_id` (for example a guest payment without an account). `WHERE c.id NOT IN (SELECT customer_id FROM payments)` is then **empty** (0 rows), while `NOT EXISTS` still returns Caca.

`EXISTS` stops searching as soon as it finds one matching row, and it does not duplicate customer rows the way a join does.

## 9. `LIKE` and `NOT LIKE`

First, remember: `%` means "any text, possibly empty". So `'%ayam%'` = contains the word "ayam" anywhere.

**Data:**

`menus`

| name |
| --- |
| ayam goreng |
| nasi ayam |
| soto ayam kampung |
| es teh manis |

```sql
-- '%ayam%' already covers 'ayam%' and '%ayam'
WHERE name LIKE '%ayam%'   -- names that contain the word ayam

-- searching for several words: one pattern per word is enough
WHERE name LIKE '%Wireless%' OR name LIKE '%Mechanical%'

-- TRAP: NOT LIKE with OR is almost always true (every name fails to match at least one of the patterns)
WHERE name NOT LIKE 'ayam%' OR name NOT LIKE '%ayam'
-- what "does not contain ayam" actually means:
WHERE name NOT LIKE '%ayam%'
```

**With GORM:**

```go
// menu names that contain the keyword
func SearchMenus(db *gorm.DB, keyword string) ([]Menu, error) {
	var menus []Menu
	// put the % signs in the argument value, not in the query string
	err := db.Where("name LIKE ?", "%"+keyword+"%").Find(&menus).Error
	return menus, err
}

// product names that contain any of the words
func SearchProducts(db *gorm.DB, words []string) ([]Product, error) {
	if len(words) == 0 {
		return nil, nil // no words: nothing to search for
	}
	cond := db.Where("name LIKE ?", "%"+words[0]+"%")
	for _, w := range words[1:] {
		cond = cond.Or("name LIKE ?", "%"+w+"%") // one pattern per word
	}
	var products []Product
	err := db.Where(cond).Find(&products).Error
	return products, err
}

// menu names that do not contain the keyword
func MenusWithout(db *gorm.DB, keyword string) ([]Menu, error) {
	var menus []Menu
	err := db.Where("name NOT LIKE ?", "%"+keyword+"%").Find(&menus).Error
	return menus, err
}

// example: SearchProducts(db, []string{"Wireless", "Mechanical"})
```

`SearchProducts` builds one `LIKE` per word and joins them with `OR`. For `[]string{"Wireless", "Mechanical"}`, the SQL is the same as the example above. If another condition is added later, for example `db.Where("stock > ?", 0).Where(cond)`, GORM wraps `cond` in parentheses (`WHERE stock > 0 AND (name LIKE ... OR name LIKE ...)`), so the `OR` does not mess up the other conditions. Do not glue user input directly into the query string (`"name LIKE '%" + keyword + "%'"`). Use `?` so the query is safe from SQL injection.

**Result:**

| filter | names that pass |
| --- | --- |
| `LIKE '%ayam%'` | ayam goreng, nasi ayam, soto ayam kampung |
| `NOT LIKE 'ayam%' OR NOT LIKE '%ayam'` | **all of them** (wrong) |
| `NOT LIKE '%ayam%'` | es teh manis |

The trap in the third example, tried with the name "ayam goreng":

- `name NOT LIKE 'ayam%'`: false, because the name does start with "ayam".
- `name NOT LIKE '%ayam'`: true, because the name does not end with "ayam".
- With `OR`, one true is enough, so "ayam goreng" **passes**, even though it contains "ayam". Almost every name will pass.

Remember De Morgan's law: the opposite of `A OR B` is `NOT A AND NOT B`.

## 10. Running total, difference, and growth

A **running total** is a total that keeps growing from row to row. The **difference** is this row's value minus the previous row's value (`LAG`).

**Data:**

`orders`

| id | user_id | status | total_amount | ordered_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | PAID | 100.00 | 2026-03-01 09:00:00 |
| 2 | 1 | PAID | 50.00 | 2026-03-05 10:00:00 |
| 3 | 2 | PENDING | 75.00 | 2026-03-02 11:00:00 |
| 4 | 1 | PAID | 120.00 | 2026-03-08 13:00:00 |
| 5 | 2 | PAID | 30.00 | 2026-03-09 15:00:00 |

```sql
-- running total and difference of PAID orders per user, by time
SELECT id, user_id, ordered_at, total_amount,
       -- add up total_amount from the first order to this row
       SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS running_total,
       -- difference from the same user's previous order
       total_amount - LAG(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS diff_prev
FROM orders
WHERE status = 'PAID';
```

**With GORM:**

```go
type OrderRunning struct {
	ID           int64
	UserID       int64
	OrderedAt    time.Time
	TotalAmount  int64
	RunningTotal int64
	DiffPrev     *int64 // pointer: each user's first order has no previous order (NULL)
}

var rows []OrderRunning
err := db.Model(&Order{}).
	Select(`id, user_id, ordered_at, total_amount,
		SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS running_total,
		total_amount - LAG(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS diff_prev`).
	Where("status = ?", OrderPaid).
	Scan(&rows).Error
```

**Result** (order 3 is left out because it is still `PENDING`):

| id | user_id | total_amount | running_total | diff_prev |
| --- | --- | --- | --- | --- |
| 1 | 1 | 100.00 | 100.00 | NULL |
| 2 | 1 | 50.00 | 150.00 | -50.00 |
| 4 | 1 | 120.00 | 270.00 | 70.00 |
| 5 | 2 | 30.00 | 30.00 | NULL |

`diff_prev` is NULL on each user's first order, because there is no earlier order. The running total also starts over for user 2 (`PARTITION BY user_id`).

Add `id` to the window's `ORDER BY` so rows with the same time are not summed together (Window Functions chapter).

## 11. Per-period reports without missing dates

An example report of successful payment totals per month:

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 5000.00 | success | 2026-01-05 09:00:00 |
| 2 | 3000.00 | failed | 2026-01-20 14:00:00 |
| 3 | 2000.00 | success | 2026-03-02 10:00:00 |
| 4 | 5000.00 | success | 2026-03-10 08:00:00 |
| 5 | 2000.00 | failed | 2026-03-15 11:00:00 |
| 6 | 2000.00 | success | 2026-03-20 16:00:00 |
| 7 | 1000.00 | pending | 2026-03-31 10:00:00 |

`success` payments happened in January (5000) and March (2000, 5000, 2000). There are no payments in February.

```sql
-- total per month
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, SUM(amount) AS total   -- month in the 2026-03 format
FROM payments WHERE status = 'success'
GROUP BY month ORDER BY month;
```

**With GORM:**

```go
type MonthTotal struct {
	Bulan string
	Total int64
}

var rows []MonthTotal
err := db.Model(&Payment{}).
	Select("DATE_FORMAT(created_at, '%Y-%m') AS bulan, SUM(amount) AS total").
	Where("status = ?", PaymentSuccess).
	Group("bulan").
	Order("bulan").
	Scan(&rows).Error
```

**Result:**

| month | total |
| --- | --- |
| 2026-01 | 5000.00 |
| 2026-03 | 9000.00 |

February (`2026-02`) is missing from the result, although a chart should show it as 0.

**Trap:** months or days with no transactions **do not show up at all** in the result, rather than showing up with 0. If the report must be complete (for example for a chart), build a date series with `WITH RECURSIVE`, then `LEFT JOIN` it to the transaction data (Subqueries, Union & CTEs chapter).

## 12. Date filters that still use the index

Two ways to write a date filter that give the same result but run at different speeds:

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 1 | 2026-01-05 09:00:00 |
| 2 | 2026-01-20 14:00:00 |
| 3 | 2026-03-02 10:00:00 |
| 4 | 2026-03-10 08:00:00 |
| 5 | 2026-03-15 11:00:00 |
| 6 | 2026-03-20 16:00:00 |
| 7 | 2026-03-31 10:00:00 |

The March payments are id 3 to 7. Id 7 happened on March 31 at 10:00.

```sql
-- slow: function on the column
WHERE DATE(ordered_at) = '2026-03-01'   -- orders on 1 March 2026
WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 3   -- data for March 2026

-- fast: half-open range
WHERE ordered_at >= '2026-03-01' AND ordered_at < '2026-03-02'   -- orders on 1 March 2026
WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'   -- data for March 2026
```

**With GORM:**

```go
// every payment in one month
func PaymentsInMonth(db *gorm.DB, year int, month time.Month) ([]Payment, error) {
	// slow (a function on the column, the created_at index is not used):
	//   db.Where("YEAR(created_at) = ? AND MONTH(created_at) = ?", year, month)

	// fast: compute the date bounds in Go and leave the column as it is
	start := time.Date(year, month, 1, 0, 0, 0, 0, time.Local)
	end := start.AddDate(0, 1, 0) // the 1st of the next month
	var payments []Payment
	err := db.Where("created_at >= ? AND created_at < ?", start, end).Find(&payments).Error
	return payments, err
}

// example: PaymentsInMonth(db, 2026, time.March)
```

`AddDate(0, 1, 0)` adds one month, so you do not have to think about whether the month has 28, 30, or 31 days. December is also fine: `AddDate` from December 1, 2026 gives January 1, 2027.

**Result:** the slow and fast ways return the same rows, ids 3, 4, 5, 6, 7 for March. Only the speed differs. But `created_at BETWEEN '2026-03-01' AND '2026-03-31'` returns only 3, 4, 5, 6: id 7 is **missed** (explained below).

If the column is wrapped in a function like `DATE()` or `YEAR()`, MySQL cannot use the index and has to check every row. The fix: use a **half-open range**, meaning `>=` the start date and `<` the day after the end.

**Avoid** `BETWEEN '2026-03-01' AND '2026-03-31'` for `DATETIME`/`TIMESTAMP` columns. The upper bound is read as `2026-03-31 00:00:00`, so transactions on the 31st after 00:00 (for example at 10 a.m.) are missed.

## 13. Group by id, display the name

When grouping data per merchant, write the `GROUP BY` like this:

```sql
GROUP BY m.id, m.name   -- group by the unique id, not by name
```

**Data:**

`merchants`

| id | name |
| --- | --- |
| 1 | Toko Maju |
| 2 | Toko Maju |
| 3 | Toko Sinar |

`payments`

| id | merchant_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 3 |

Merchants 1 and 2 are two different shops that happen to have the same name.

```sql
-- number of payments per merchant
SELECT m.id, m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id, m.name;   -- try GROUP BY m.name instead (and remove m.id from SELECT)
```

**With GORM:**

```go
type MerchantCount struct {
	ID           int64
	Name         string
	TotalPayment int64
}

var rows []MerchantCount
err := db.Table("merchants m").
	Select("m.id, m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id, m.name"). // id first, so two merchants with the same name are not merged
	Scan(&rows).Error
```

**Result** with `GROUP BY m.id, m.name` (right, each merchant on its own):

| id | name | total_payment |
| --- | --- | --- |
| 1 | Toko Maju | 2 |
| 2 | Toko Maju | 1 |
| 3 | Toko Sinar | 1 |

With `GROUP BY m.name`, the two Toko Maju are merged into one row with a total of 3.

If you group by name, two different merchants that happen to share a name are **merged** into one. `id` is always unique, so group by `id` and display the name.

## 14. `COALESCE` for empty results

Example: total stock per category, including categories with no products yet.

**Data:**

`categories`

| id | name |
| --- | --- |
| 1 | Minuman |
| 2 | Makanan |
| 3 | Snack |

`products`

| id | name | category_id | stock |
| --- | --- | --- | --- |
| 1 | Kopi | 1 | 10 |
| 2 | Teh | 1 | 20 |
| 3 | Roti | 2 | 5 |

Snack (id 3) has no products yet.

```sql
-- total stock per category; empty categories get 0, not NULL
SELECT c.name, COALESCE(SUM(p.stock), 0) AS total_stock
FROM categories c LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;
```

**With GORM:**

```go
type CategoryStock struct {
	Name      string
	TotalStok int64
}

// total stock of every category, empty categories get 0
func CategoryStocks(db *gorm.DB) ([]CategoryStock, error) {
	var rows []CategoryStock
	err := db.Table("categories c").
		Select("c.name, COALESCE(SUM(p.stock), 0) AS total_stok").
		Joins("LEFT JOIN products p ON p.category_id = c.id").
		Group("c.id, c.name").
		Scan(&rows).Error
	return rows, err
}

// total stock of one category
func CategoryTotalStock(db *gorm.DB, categoryID int64) (int64, error) {
	var total *int64 // pointer: SUM over zero rows is NULL
	err := db.Model(&Product{}).
		Select("SUM(stock)").
		Where("category_id = ?", categoryID).
		Scan(&total).Error
	if err != nil || total == nil {
		return 0, err // the category has no products yet
	}
	return *total, nil
}
```

**Result:**

| name | total_stock |
| --- | --- |
| Minuman | 30 |
| Makanan | 5 |
| Snack | **0** |

Without `COALESCE`, Snack shows NULL.

`SUM` over zero rows gives `NULL`, not 0. `COALESCE(x, 0)` means "use x, but if it is NULL, use 0". The same happens in the application: a `SELECT SUM(...)` that finds no rows returns NULL, so the code must be ready for NULL.

## 15. A composite index must be on the filtered table

Task: create a composite index (an index over several columns) for a payment query by merchant, status, and date.

```sql
-- WRONG: the index is on the merchants table, and the id column is already the primary key
ALTER TABLE merchants ADD INDEX idx_x (id, status, created_at);

-- RIGHT: the index is on the table being searched
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);

-- check whether this query uses the new index
EXPLAIN
SELECT * FROM payments
WHERE merchant_id = 1 AND status = 'success' AND created_at >= '2026-01-01';
```

**With GORM:**

```go
// the index is written in the struct tags; columns with the same index name are combined into one index
type Payment struct {
	ID         int64
	MerchantID int64     `gorm:"index:idx_payments_merchant_status_created,priority:1"`
	Status     string    `gorm:"size:20;index:idx_payments_merchant_status_created,priority:2"`
	CreatedAt  time.Time `gorm:"index:idx_payments_merchant_status_created,priority:3"`
	// ... other columns
}

// create just this index (AutoMigrate also creates it)
err := db.Migrator().CreateIndex(&Payment{}, "idx_payments_merchant_status_created")
// CREATE INDEX `idx_payments_merchant_status_created` ON `payments`(`merchant_id`,`status`,`created_at`)
```

`priority` sets the column order in the index (1 = first column). `size:20` makes the `status` column a `VARCHAR(20)`. Without `size`, GORM creates a `string` column as `longtext`, which cannot be used in a normal index. For a column that has an `index` tag, GORM automatically uses `VARCHAR(191)` instead.

The index must be created on the table in the query's `FROM`/`WHERE`, in this example `payments`, not `merchants`.

Column order: columns compared with `=` go first, columns used with a range (`>=`) go last.

## 16. Atomic updates for balances and stock

**Atomic** means one step that cannot be interrupted halfway.

**Data:**

`merchants`

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | 1200 |
| 2 | Toko Budi | 300 |
| 3 | Toko Citra | 0 |

```sql
-- take 500 from the balance only if enough, in one statement
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- check affected rows: 0 means the balance is not enough
```

**With GORM:**

```go
var ErrInsufficientBalance = errors.New("insufficient balance")

// take money from a merchant's balance only if it is enough, in one statement
func ChargeMerchant(db *gorm.DB, merchantID, amount int64) error {
	res := db.Model(&Merchant{}).
		Where("id = ? AND balance >= ?", merchantID, amount).
		Update("balance", gorm.Expr("balance - ?", amount)) // computed in the database, not in Go
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return ErrInsufficientBalance // no row was changed
	}
	return nil
}

// example: ChargeMerchant(db, 1, 500) matches the SQL above
```

`gorm.Expr` makes GORM write `SET balance = balance - 500`. If you write `Update("balance", m.Balance-amount)`, GORM sends the number computed in Go, and the race condition above can happen.

**Result:** `1 row affected`, Toko Andi's balance drops from 1200 to 700.

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | **700** |
| 2 | Toko Budi | 300 |

If the same statement runs for Toko Budi (`WHERE id = 2 AND balance >= 500`), the result is `0 rows affected` because the balance is only 300. It stays 300 and never goes negative.

Do not read the balance into the application, calculate in code, then write the resulting number (`SET balance = 9500`). If two requests come at the same time, both read the same old balance, and one of the changes gets overwritten. This is called a **race condition** (two processes "racing" to change the same data). If you need several steps, use a transaction + `SELECT ... FOR UPDATE` (Transactions & Locking chapter).

## 17. Upsert for counters

**Upsert** = insert if it does not exist, update if it does. Example: counting product views per day.

**Data:** say today is `2026-03-10`.

`product_views`

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 4 |

```sql
-- add 1 view for today; create the row if it is not there yet
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURDATE(), 1)
ON DUPLICATE KEY UPDATE views = views + 1;   -- already there: just increase views
```

**With GORM:**

```go
// add 1 view for today; create the row if it is not there yet
func AddProductView(db *gorm.DB, productID int64) error {
	return db.Clauses(clause.OnConflict{
		// already there: just increase views
		DoUpdates: clause.Assignments(map[string]interface{}{"views": gorm.Expr("views + 1")}),
	}).Create(&ProductView{
		ProductID: productID,
		ViewDate:  time.Now(), // DATE column, MySQL keeps only the date
		Views:     1,
	}).Error
}

// example: AddProductView(db, 1) matches the SQL above
```

On MySQL, GORM writes `clause.OnConflict` as `ON DUPLICATE KEY UPDATE views = views + 1`. You do not need to list the conflict columns (`Columns`), because MySQL itself checks every `PRIMARY KEY`/`UNIQUE`.

**Result:** today's row for product 1 already exists, so `views` goes from 4 to 5. If the same query runs for product 2 (`VALUES (2, CURDATE(), 1)`), there is no row yet, so a new one is created:

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | **5** |
| 2 | 2026-03-10 | **1** |

MySQL reports `2 rows affected` when a row is updated, and `1 row affected` when a new row is created.

- It needs a `PRIMARY KEY`/`UNIQUE (product_id, view_date)`, so MySQL knows when a row counts as "already there".
- This one query replaces "check whether it exists, then insert or update". That two-step approach is prone to race conditions: two requests can both see "not there yet" and both insert.

## 18. Fast pagination for big tables (keyset)

**Pagination** = splitting results into pages (for example 20 rows per page).

```sql
-- a large OFFSET is slow: MySQL still reads and then throws away the first 100,000 rows
SELECT * FROM payments ORDER BY id LIMIT 20 OFFSET 100000;

-- keyset: continue from the last id of the previous page
SELECT * FROM payments WHERE id > 100020 ORDER BY id LIMIT 20;

-- sorting by a non-unique column: use the pair (column, id) as a tiebreaker
SELECT * FROM payments
WHERE created_at < '2026-03-01 10:00:00'   -- older than the last row shown
   OR (created_at = '2026-03-01 10:00:00' AND id < 532)   -- same time: continue after the last id
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

**With GORM:**

```go
// next page sorted by id: continue from the last id of the previous page
func PaymentsAfterID(db *gorm.DB, lastID int64, limit int) ([]Payment, error) {
	var page []Payment
	err := db.Where("id > ?", lastID).Order("id").Limit(limit).Find(&page).Error
	return page, err
}

// next page sorted by newest created_at: use the (created_at, id) pair
func PaymentsBefore(db *gorm.DB, lastAt time.Time, lastID int64, limit int) ([]Payment, error) {
	var page []Payment
	err := db.Where("created_at < ? OR (created_at = ? AND id < ?)", lastAt, lastAt, lastID).
		Order("created_at DESC, id DESC").
		Limit(limit).
		Find(&page).Error
	return page, err
}

// example: PaymentsAfterID(db, 100020, 20) matches the SQL above
```

`lastID` and `lastAt` come from the last row of the previous page. They are usually sent to the client as a "cursor", and the client sends them back to ask for the next page.

**A small example:** `payments` holds ids 1 to 7, with 3 rows per page. Page 1 (`ORDER BY id LIMIT 3`) holds 1, 2, 3. Page 2 (`WHERE id > 3 ...`) holds 4, 5, 6. Page 3 (`WHERE id > 6 ...`) holds 7. The number after `id >` is the last id of the previous page.

For the third query (ordered by `created_at`), say the data looks like this. Three rows have exactly the same time (10:00):

`payments`

| id | created_at |
| --- | --- |
| 529 | 2026-03-01 09:00:00 |
| 530 | 2026-03-01 11:00:00 |
| 531 | 2026-03-01 10:00:00 |
| 532 | 2026-03-01 10:00:00 |
| 533 | 2026-03-01 10:00:00 |

With `ORDER BY created_at DESC, id DESC` and 3 rows per page, page 1 holds 530, 533, 532. Its last row is `(10:00, 532)`, and those are the values used in the query. Page 2 holds 531, then 529.

With only `created_at < '2026-03-01 10:00:00'`, row 531 would be **skipped**, because its time is the same as the last row of page 1.

- **`OFFSET`** is slow when the number is large. For page 5,001, MySQL still reads the first 100,000 rows and then throws them away.
- **Keyset** remembers the last position ("the last id shown was 100020"), then continues straight from there using the index.
- If the order is by a non-unique column (for example `created_at`), use the pair (column, id) so no row is skipped or repeated.

The downside of keyset: it cannot jump straight to a specific page (for example page 50). But it fits infinite scroll and "load more" APIs.

## 19. Checking "exists or not" with `EXISTS`

Two ways to check whether user 5 has any order:

**Data:**

`orders`

| id | user_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 1 |
| 5 | 2 |

User 1 has 3 orders, user 2 has 2 orders, and user 5 has none.

```sql
-- reads every matching row just to know whether it is > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- stops at the first row
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;
```

**With GORM:**

```go
// has the user ever placed an order?
func UserHasOrder(db *gorm.DB, userID int64) (bool, error) {
	var has bool
	err := db.Raw("SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = ?)", userID).Scan(&has).Error
	return has, err
}
```

Avoid `db.Model(&Order{}).Where("user_id = ?", userID).Count(&n)` just to check whether something exists, because `Count` runs `SELECT count(*)`, which reads every matching row.

**Result** (user 5 has no orders, user 1 has three):

| query | user 5 | user 1 |
| --- | --- | --- |
| `COUNT(*)` | 0 | 3 |
| `EXISTS (...)` | 0 | 1 |

`EXISTS` only answers 1 (yes) or 0 (no). For user 1, `EXISTS` already stops at the first order.

If all you need to know is "is there any", do not use `COUNT(*)`. `COUNT(*)` counts every matching row, while `EXISTS` stops as soon as it finds the first one.

## 20. Delete duplicate rows, keep one

An example of cleaning up repeated emails in the `guestbooks` table:

**Data:**

`guestbooks`

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |
| 3 | ani@mail.com |
| 4 | ani@mail.com |
| 5 | beni@mail.com |

```sql
-- look at the duplicates first
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- delete them, keeping the smallest id per email
DELETE g1 FROM guestbooks g1
JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id;   -- g1 = the duplicate with the larger id
```

**With GORM:**

```go
// look at the duplicates first
type Dup struct {
	Email string
	Total int64
}

var dups []Dup
err := db.Model(&Guestbook{}).
	Select("email, COUNT(*) AS total").
	Group("email").
	Having("COUNT(*) > ?", 1).
	Scan(&dups).Error

// delete, keep the smallest id per email (a DELETE with JOIN is written with Exec)
res := db.Exec(`DELETE g1 FROM guestbooks g1
	JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id`)
// res.RowsAffected = number of deleted rows
```

The version `db.Where("id NOT IN (?)", db.Model(&Guestbook{}).Select("MIN(id)").Group("email")).Delete(&Guestbook{})` looks neater, but on MySQL it fails with error 1093, because MySQL does not let a subquery read the table being deleted from.

The duplicate `SELECT` shows ani@mail.com 3 times and beni@mail.com 2 times.

**Result** after the `DELETE` (`3 rows affected`: ids 3, 4, and 5 are deleted):

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |

How the `DELETE` above works: the table is joined with itself. For each pair of rows with the same email, the row with the **larger** `id` is deleted. In the end, only the row with the smallest `id` per email is left.

Look at the duplicates with `SELECT` before deleting. Once clean, add `UNIQUE (email)` so duplicates do not come back.

## 21. Small habits that prevent big problems

- Always list the columns in `INSERT` and in the application's `SELECT` (do not use `SELECT *`), so the code does not break when a column is added.
- Use `DECIMAL` for money, not `FLOAT`. `FLOAT` can make numbers slightly off.
- Store the product's price and name at transaction time (`price_at_purchase`); do not recompute from the products table. Product prices can change, but the price on an old transaction must stay the same.
- Run a `SELECT` with the same `WHERE` before an `UPDATE`/`DELETE`, and use a transaction.
- The `ORDER BY` in pagination must be unique (add `id`).
- Put parentheses around `OR` conditions: `WHERE (a OR b) AND c`.
- Use lowercase `snake_case` table names so they are safe on Linux (on Linux, table names are case-sensitive).
- Name your own constraints and indexes (`fk_orders_users`, `idx_orders_status`), so they are easy to drop and easy to read in error messages.
