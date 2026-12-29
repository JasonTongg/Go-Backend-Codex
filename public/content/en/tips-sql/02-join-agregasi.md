This page has tricks for `JOIN` and aggregates. An **aggregate** is a function that sums up many rows into one number, for example `COUNT`, `SUM`, and `AVG`. Most of the traps are in three places: rows that contain NULL, rows that disappear from the result, and dividing numbers.

## 1. "Including zero": `LEFT JOIN` + `COUNT(column)`

**The problem:** show **every** merchant with its payment count, including merchants that have no payments at all (a count of 0).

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

**MySQL:**

```sql
-- WRONG: INNER JOIN drops merchants without payments
SELECT m.name, COUNT(*) AS total_payment
FROM payments p
JOIN merchants m ON m.id = p.merchant_id
GROUP BY m.id, m.name;

-- WRONG: COUNT(*) counts the NULL row from the LEFT JOIN → a merchant without payments gets 1
SELECT m.name, COUNT(*) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id, m.name;

-- RIGHT: COUNT(p.id) skips NULL, so a merchant without payments gets 0
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- every merchant still appears
GROUP BY m.id, m.name
ORDER BY m.id;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
var rows []MerchantCount
err := db.Table("merchants m").
	// COUNT(p.id), not COUNT(*)
	Select("m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id"). // every merchant still appears
	Group("m.id, m.name").
	Order("m.id").
	Scan(&rows).Error
```

`Scan` is used (not `Find`) because the result is not a full `merchants` row, only a name and a count.

**Result:**

| name | total_payment |
| --- | --- |
| Toko Andi | 4 |
| Toko Budi | 3 |
| Toko Citra | **0** |

With the first WRONG query (`JOIN`), Toko Citra does not show up. With the second WRONG query (`COUNT(*)`), Toko Citra wrongly gets 1.

Why the first two queries are wrong:

- **`INNER JOIN`** (a plain `JOIN`) only keeps merchants that have a match in `payments`. Merchants without payments disappear from the result.
- **`LEFT JOIN`** keeps **every** row of the left table (`merchants`), even when it has no match in the right table (`payments`).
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

The trick: put the table whose rows must all appear on the **left** of the `LEFT JOIN`, then count a column from the **right** table. Why the `GROUP BY` uses `m.id` and not just `m.name` is covered in trick 6.

## 2. Filter the right table in `ON`, not `WHERE`

**The problem:** count the **PAID** orders per user. Users with no PAID order still appear with 0. Then, with the same rule, count the units sold per product, only from PAID orders.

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

Caca has no orders yet. Order 3 is still `PENDING`, the other orders are PAID. Roti has never been bought.

**MySQL:**

```sql
-- 1) PAID orders per user; users without a PAID order still show 0
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- filter in ON: the user still appears
GROUP BY u.id, u.name
ORDER BY u.id;

-- 2) chained join: units sold per product, only from PAID orders, unsold products still show 0
SELECT pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold
FROM products pr
LEFT JOIN order_details od ON od.product_id = pr.id   -- every product still appears
LEFT JOIN orders o ON o.id = od.order_id AND o.status = 'PAID'   -- only pair PAID orders
GROUP BY pr.id, pr.name
ORDER BY pr.id;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
var users []UserPaid
err := db.Table("users u").
	Select("u.name, COUNT(o.id) AS paid_orders").
	// the status filter goes inside the Joins string (the ON part), not in Where
	Joins("LEFT JOIN orders o ON o.user_id = u.id AND o.status = ?", OrderPaid). // OrderPaid = "PAID"
	Group("u.id, u.name").
	Order("u.id").
	Scan(&users).Error

var products []ProductSold
err = db.Table("products pr").
	Select("pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold").
	Joins("LEFT JOIN order_details od ON od.product_id = pr.id"). // every product still appears
	// only pair PAID orders
	Joins("LEFT JOIN orders o ON o.id = od.order_id AND o.status = ?", OrderPaid). // OrderPaid = "PAID"
	Group("pr.id, pr.name").
	Order("pr.id").
	Scan(&products).Error
```

`OrderPaid` is a constant holding the text `"PAID"`, defined in the [Introduction page](#tips-sql--pengantar) so it is not mistyped in many places. So `o.status = ?` with the value `OrderPaid` is the same as `o.status = 'PAID'` in SQL.

Do not move this filter to `.Where("o.status = ?", OrderPaid)`. GORM puts it in `WHERE`, and users without a PAID order disappear from the result (the reason is explained below the result table).

**Result:**

| name | paid_orders |
| --- | --- |
| Ani | 3 |
| Beni | 1 |
| Caca | **0** |

The second query (the chained join) gives Kopi 2, Teh 4, Roti 0.

If `o.status = 'PAID'` is moved to `WHERE`, Caca **disappears** from the result, leaving only Ani 3 and Beni 1 (see also the [MySQL Relations, Joins & Table Design chapter](#mysql--relasi-join)). The reason:

- `WHERE` runs **after** the join.
- Caca's row (no orders) has `o.status` = NULL, so it does not pass `= 'PAID'` and is thrown away.
- As a result, the `LEFT JOIN` behaves like an `INNER JOIN`.

When the condition is in `ON`, it only affects which rows get **paired**, not which users **appear**. Order 3 (`PENDING`) is not paired with Beni, but Beni still appears with his PAID order.

The same applies to chained joins (joining more than two tables), like the second query. That one has an extra trap:

- `od.quantity` from orders that are **not** PAID still gets joined, because the join to `order_details` knows nothing about the order status.
- That is why quantity is only summed when `o.id` exists (meaning the order is PAID).
- With a plain `SUM(od.quantity)`, Kopi becomes 7, because the 5 from order 3, which is still `PENDING`, is counted too.

A cleaner alternative: join `orders` and `order_details` in a subquery first (PAID orders only), then `LEFT JOIN` the result to `products`.

**Difference between MySQL and PostgreSQL:**

- The queries are the same and so are the results.
- In PostgreSQL, `SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END)` can also be written as `SUM(od.quantity) FILTER (WHERE o.id IS NOT NULL)` (see trick 3). MySQL has no `FILTER`.

## 3. Many counts in one query (conditional aggregation)

**The problem:** in one query, we want each merchant's total payments, success count, failed count, success amount, and success percentage. Merchants with no payments still appear.

This is called **conditional aggregation**: the condition goes inside the aggregate function, so one query can produce many numbers at once.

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
| 1 | 1 | 50000 | success |
| 2 | 1 | 30000 | failed |
| 3 | 1 | 20000 | success |
| 4 | 2 | 50000 | success |
| 5 | 2 | 20000 | failed |
| 6 | 2 | 20000 | success |
| 7 | 1 | 10000 | pending |

Toko Citra (id 3) has no payments yet.

**MySQL:**

```sql
-- total, success, failed, amount, and success rate per merchant
SELECT
    m.id, m.name,
    COUNT(p.id)                                   AS total,
    COALESCE(SUM(p.status = 'success'), 0)        AS success_count,   -- number of successful payments
    COALESCE(SUM(p.status = 'failed'), 0)         AS failed_count,    -- number of failed payments
    -- total amount of successful payments
    COALESCE(SUM(IF(p.status = 'success', p.amount, 0)), 0) AS success_amount,
    ROUND(AVG(p.status = 'success') * 100, 1)     AS success_rate_pct   -- percent of successful payments
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants without payments still appear
GROUP BY m.id, m.name
ORDER BY m.id;
```

**PostgreSQL:**

```sql
-- payment summary per merchant in one query
SELECT
    m.id, m.name,
    COUNT(p.id)                                                     AS total,
    COUNT(*) FILTER (WHERE p.status = 'success')                    AS success_count,
    COUNT(*) FILTER (WHERE p.status = 'failed')                     AS failed_count,
    COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0)  AS success_amount,
    -- success percentage; NULLIF prevents a division-by-zero error
    round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants without payments still appear
GROUP BY m.id, m.name
ORDER BY m.id;
```

**GORM (PostgreSQL):**

```go
var rows []MerchantSummary
err := db.Table("merchants m").
	Select(`m.id, m.name,
		COUNT(p.id) AS total,
		COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,
		COUNT(*) FILTER (WHERE p.status = 'failed') AS failed_count,
		COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount,
		round(100.0 * COUNT(*) FILTER (WHERE p.status = 'success') / NULLIF(COUNT(p.id), 0), 1) AS success_rate_pct`).
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id, m.name").
	Order("m.id").
	Scan(&rows).Error
```

GORM has no method for `FILTER`, so the expressions are written straight into `Select`. A backtick string (`` ` ``) can span several lines. The `SuccessRatePct` field in `MerchantSummary` is a pointer so that NULL (Toko Citra) reads as `nil`, not 0.

**Result:**

| id | name | total | success_count | failed_count | success_amount | success_rate_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Toko Andi | 4 | 2 | 1 | 70000 | 50.0 |
| 2 | Toko Budi | 3 | 2 | 1 | 70000 | 66.7 |
| 3 | Toko Citra | 0 | 0 | 0 | 0 | NULL |

Toko Citra has no payments, so its percentage is NULL, not 0 and not an error.

How the MySQL version works:

- In MySQL, a comparison like `p.status = 'success'` gives **1** (true) or **0** (false).
- So `SUM(p.status = 'success')` = the number of matching rows (it adds up the 1s).
- `AVG(p.status = 'success')` = the ratio, a number from 0 to 1. Multiply by 100 to get a percentage.
- `IF(condition, a, b)` means "if the condition is true use `a`, otherwise use `b`". So `SUM(IF(p.status = 'success', p.amount, 0))` only adds up the amounts of successful payments.
- A merchant without payments gives NULL from `SUM` and `AVG`, because all its rows are NULL. That is why `SUM` is wrapped in `COALESCE` to turn it into 0 (see trick 7).

How the PostgreSQL version works:

- `COUNT(*) FILTER (WHERE p.status = 'success')` means "count rows, but only those with status `success`". For a merchant without payments the result is 0, so it needs no `COALESCE`.
- `SUM(p.amount) FILTER (...)` is still NULL when no row matches, so it is still wrapped in `COALESCE`.
- `NULLIF(COUNT(p.id), 0)` turns 0 into NULL. This prevents a *division by zero* error. A number divided by NULL gives NULL, not an error.
- `100.0` is written first so the division is a decimal division, not a whole-number one (see trick 4).

A version that works in both databases: `COUNT(CASE WHEN p.status = 'success' THEN 1 END)`. A `CASE` without `ELSE` gives NULL when the condition does not match, and `COUNT` does not count NULL.

Note: the task "total successful **amount** per merchant" needs `SUM(p.amount)`, not `COUNT(*)`. "Amount" means money, not the number of transactions.

**Difference between MySQL and PostgreSQL:**

- In PostgreSQL, a comparison gives a boolean (`true`/`false`), not 1/0. The MySQL trick `SUM(p.status = 'success')` **fails** in PostgreSQL, because there is no `sum(boolean)`. If you still want this style, turn it into a number first: `SUM((p.status = 'success')::int)`.
- `IF()` only exists in MySQL. In PostgreSQL, use `FILTER` or `CASE WHEN ... THEN ... ELSE ... END`.
- `FILTER` only exists in PostgreSQL. MySQL 8 has no `FILTER`.
- Division by zero: in MySQL a `SELECT` gives NULL (with a warning), while PostgreSQL raises an error right away. That is why the PostgreSQL version uses `NULLIF`.

## 4. The integer division trap

**The problem:** a percentage query always returns 0 (or 100), even though the data clearly isn't like that. For example: what percentage of payments succeeded?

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

4 of the 7 payments succeeded.

**MySQL:**

```sql
-- RIGHT: in MySQL, / always gives a decimal
SELECT ROUND(SUM(status = 'success') / COUNT(*) * 100, 2) AS success_pct FROM payments;

-- WRONG: DIV is whole-number division, 4 DIV 7 = 0, then 0 * 100 = 0
SELECT SUM(status = 'success') DIV COUNT(*) * 100 AS success_pct FROM payments;
```

**PostgreSQL:**

```sql
-- WRONG: 4 / 7 is computed as whole numbers = 0, then 0 * 100 = 0
SELECT COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) * 100 AS success_pct FROM payments;

-- RIGHT: multiply by 100.0 first, so the number is a decimal before dividing
SELECT 100.0 * COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) AS success_pct FROM payments;

-- ALSO RIGHT: convert to numeric first, then round to 2 decimal places
SELECT round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) AS success_pct FROM payments;
```

**GORM (PostgreSQL):**

```go
var pct float64 // float, so the decimals are not lost
err := db.Model(&Payment{}).
	Select("round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) AS success_pct").
	Scan(&pct).Error // pct = 57.14
```

**Why `db.Model(&Payment{})` when the query returns only one number?**

`Model` here is **not** where the result goes. It tells GORM **which table** to read. GORM takes the table name from the `Payment` struct, `payments`, and writes it as `FROM "payments"`. The `COUNT(*)` inside `Select` needs that table, because it counts rows of `payments`. The result itself goes into `Scan(&pct)`.

- `db.Model(&Payment{}).Select(...).Scan(&pct)` and `db.Table("payments").Select(...).Scan(&pct)` both build `SELECT ... FROM "payments"`.
- `db.Select(...).Scan(&pct)` builds `SELECT ... FROM` with no table name, and fails with an `unsupported data type` error. `pct` is a plain `float64`, not a model struct, so GORM cannot work out a table name from it.

For this query `Model` and `Table` are the same, because `Payment` has no soft delete. The difference shows in updates, deletes, and tables with `DeletedAt`. See [`Model` vs `Table`](#gorm--model-tag) in the GORM Model & Tags chapter.

The same trap exists in Go: if the result goes into an `int64`, the decimals are lost. Computing `success / total * 100` with two `int64` values in Go also gives 0.

**Result:**

| success_pct |
| --- |
| 57.14 |

This is the result of the RIGHT MySQL query, the third PostgreSQL query, and GORM. The other queries:

- The `DIV` query in MySQL and the first PostgreSQL query give `0`.
- The second PostgreSQL query gives `57.1428...` with many decimal places, because it is not rounded.

The first PostgreSQL query is wrong because `4 / 7` is computed first as whole numbers, giving `0`, and `0 * 100` is still `0`.

The cause: in PostgreSQL, **a whole number divided by a whole number gives a whole number**, and the decimal part is dropped. `COUNT(*)` gives a whole number, so dividing two `COUNT`s falls into this trap.

The fix: multiply by `100.0` **first** (so the number becomes a decimal before dividing), or convert to `numeric` with `::numeric`. The order matters. `4 / 7 * 100.0` is still 0, because `4 / 7` is calculated first.

**Why is `::numeric` safe, and why does its position matter?**

The rule: **the type of a division result is decided by the types of the numbers being divided.**

- `integer / integer` gives an `integer`. The digits after the decimal point are **dropped**, not rounded. So `4 / 7` = `0`, and `6 / 7` is also `0`.
- `numeric / integer` gives a `numeric`. PostgreSQL first turns the integer into a `numeric` too, so the digits after the decimal point stay.

So it is enough for **one** of the numbers to be `numeric`, as long as the cast happens **before** the division. `::` is applied before `/`, so `COUNT(*) FILTER (...)::numeric / COUNT(*)` means "turn the COUNT result into `numeric`, then divide". Step by step with the data above:

| Step | What is computed | Type | Result |
| --- | --- | --- | --- |
| 1 | `COUNT(*) FILTER (WHERE status = 'success')` | integer | 4 |
| 2 | `4::numeric` | numeric | 4 |
| 3 | `4 / 7` (`COUNT(*)` = 7) | numeric | 0.571428… |
| 4 | `× 100` | numeric | 57.142857… |
| 5 | `round(..., 2)` | numeric | 57.14 |

The cast is safe because turning an integer into `numeric` does not change its value at all: `4` stays exactly `4`, because `numeric` can store any whole number exactly. That is different from casting to `double precision`, which gives an approximate number, and `round(x, 2)` does not accept a double either.

If the cast is placed **after** the division, for example `(COUNT(*) FILTER (...) / COUNT(*))::numeric`, the result is still `0`. The integer division already happened and the decimals are already gone, so what gets turned into `numeric` is the number `0`.

MySQL does not have this trap. The `/` operator always gives a decimal, for example `SELECT 4 / 7` gives `0.5714`. If you really want whole-number division, MySQL uses the `DIV` operator: `SELECT 4 DIV 7` gives `0`.

**Difference between MySQL and PostgreSQL:**

- MySQL: `4 / 7` = `0.5714`, and `4 DIV 7` = `0`.
- PostgreSQL: `4 / 7` = `0`. To get a decimal, write `4.0 / 7` or `4::numeric / 7`.
- A percentage query that is right in MySQL can silently become 0 after moving it to PostgreSQL, with no error. Make a habit of writing `100.0 *` before the division. It is right in both databases.

## 5. Percentage of the total: `SUM(COUNT(*)) OVER ()`

**The problem:** we want the number of payments per status, plus each one's percentage of all payments.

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

The same as in trick 4. That is 7 payments: 4 `success`, 2 `failed`, and 1 `pending`.

**MySQL:**

```sql
-- payments per status and their percentage of the total
SELECT status, COUNT(*) AS total,
       -- divide this status's count by the total of all statuses, as a percent
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM payments
GROUP BY status
ORDER BY total DESC;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
var rows []StatusShare
err := db.Model(&Payment{}).
	Select("status, COUNT(*) AS total, ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage").
	Group("status").
	Order("total DESC").
	Scan(&rows).Error
```

**Result:**

| status | total | percentage |
| --- | --- | --- |
| success | 4 | 57.14 |
| failed | 2 | 28.57 |
| pending | 1 | 14.29 |

All statuses together = 7, so `success` = 4 / 7 × 100 = 57.14.

**What is `SUM(COUNT(*)) OVER ()` for?**

To get **the total of all payments (7)** on every row, even though the rows are already grouped by status. A percentage needs two numbers: the count for that status (for example 4) and the overall total (7). After `GROUP BY`, each row only knows its own count. The `success` row knows 4, but not that the total is 7. `SUM(COUNT(*)) OVER ()` is what gives it the 7.

Read it from the inside out:

1. `GROUP BY status` and `COUNT(*)` group the payments by status: `success` 4, `failed` 2, `pending` 1. Only 3 rows are left.
2. `SUM(COUNT(*)) OVER ()` adds up the `COUNT(*)` column of those three rows, 4 + 2 + 1 = 7, then attaches the number 7 to every row.
3. `100.0 * COUNT(*) / 7` computes each row's percentage.

```anim
{
  "title": "From 7 payments to a percentage per status",
  "layout": "flow",
  "nodes": [
    {"id": "pay", "label": "`payments`", "sub": "7 rows"},
    {"id": "grp", "label": "`GROUP BY status`", "sub": "3 rows"},
    {"id": "win", "label": "`SUM(COUNT(*)) OVER ()`"},
    {"id": "pct", "label": "percent"}
  ],
  "edges": [
    {"from": "pay", "to": "grp"},
    {"from": "grp", "to": "win"},
    {"from": "win", "to": "pct"}
  ],
  "steps": [
    {"nodes": ["pay"], "text": "The `payments` table holds 7 payments."},
    {"nodes": ["grp"], "edges": ["pay>grp"], "token": {"edge": "pay>grp", "label": "7 rows"}, "text": "`GROUP BY status` and `COUNT(*)`: `success` 4, `failed` 2, `pending` 1; only 3 rows are left."},
    {"nodes": ["win"], "edges": ["grp>win"], "token": {"edge": "grp>win", "label": "4, 2, 1"}, "text": "The window function runs after `GROUP BY`: `SUM(COUNT(*)) OVER ()` adds 4 + 2 + 1 = 7."},
    {"nodes": ["pct"], "edges": ["win>pct"], "token": {"edge": "win>pct", "label": "7"}, "text": "The number 7 is attached to every row, then `100.0 * COUNT(*) / 7` computes the percentage: `success` = 57.14."}
  ]
}
```

If step 2 is shown as its own column, `SUM(COUNT(*)) OVER () AS grand_total`, the result looks like this:

| status | total | grand_total |
| --- | --- | --- |
| success | 4 | 7 |
| failed | 2 | 7 |
| pending | 1 | 7 |

Why can `COUNT` sit inside `SUM`? Because of `OVER`. `OVER` marks a **window function**: a function that computes over many rows but does not merge them, so every row still appears. An empty `OVER ()` means "over all result rows". Window functions run **after** `GROUP BY`, so this `SUM` adds up the finished `COUNT(*)` results (4, 2, 1), not the original `payments` rows.

Two similar forms that are wrong:

- `SUM(COUNT(*))` without `OVER` is rejected, because two plain aggregate functions cannot be nested. MySQL gives the error `Invalid use of group function`, PostgreSQL gives `aggregate function calls cannot be nested`.
- `COUNT(*) OVER ()` gives 3 on every row, not 7. It counts the rows left after `GROUP BY` (3 statuses), not the payments.

The full explanation is in the [MySQL Window Function chapter](#mysql--window-function) and the [PostgreSQL Window Function chapter](#postgresql--window-function).

Without a window function, the grand total has to come from a subquery: `100.0 * COUNT(*) / (SELECT COUNT(*) FROM payments)`.

**Difference between MySQL and PostgreSQL:**

- The same query runs in both. MySQL 8 already has window functions.
- In MySQL, `COUNT(*) / SUM(COUNT(*)) OVER () * 100` (without `100.0` in front) is also right, because `/` always gives a decimal.
- In PostgreSQL, that form happens to be right too, because `SUM` of whole numbers gives `numeric`. But the subquery version `COUNT(*) / (SELECT COUNT(*) FROM payments) * 100` becomes 0, because both sides are whole numbers (trick 4). With `100.0` in front, both forms are safe.

## 6. Group by id, display the name

**The problem:** count the payments per merchant. Two different merchants happen to have the same name.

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

**MySQL:**

```sql
-- number of payments per merchant
SELECT m.id, m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id   -- by the unique id, not by name; id is the primary key, so m.name can be left out
ORDER BY m.id;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
var rows []MerchantPaymentCount
err := db.Table("merchants m").
	Select("m.id, m.name, COUNT(p.id) AS total_payment").
	Joins("LEFT JOIN payments p ON p.merchant_id = m.id").
	Group("m.id"). // per id, so two merchants with the same name are not merged
	Order("m.id").
	Scan(&rows).Error
```

**Result:**

| id | name | total_payment |
| --- | --- | --- |
| 1 | Toko Maju | 2 |
| 2 | Toko Maju | 1 |
| 3 | Toko Sinar | 1 |

With `GROUP BY m.name` (and `m.id` removed from the `SELECT`), the two Toko Maju are merged into one row with a total of 3. That query runs without errors in both databases, so the mistake goes unnoticed.

If you group by name, two different merchants that happen to share a name are **merged** into one. `id` is always unique, so group by `id` and display the name.

Why is `GROUP BY m.id` alone enough, even though `m.name` is also in the `SELECT`? Because `m.id` is the primary key, each `id` has exactly one `name`. The database can work out that `name` "follows" `id`. This relationship is called a **functional dependency**. Writing `GROUP BY m.id, m.name` is not wrong either, and that form runs in any database.

So `m.name` can be written or left out, in MySQL and in PostgreSQL alike. Write `GROUP BY m.id, m.name` when:

- `id` is not a primary key, for example a column from a subquery, view, or CTE. The database cannot work out a functional dependency there, so `GROUP BY m.id` alone is rejected.
- `id` is only `UNIQUE`, not a `PRIMARY KEY`. MySQL 8 accepts `UNIQUE NOT NULL` as a basis for a functional dependency, but PostgreSQL accepts only a primary key.
- The same query is also used on other databases, such as SQL Server or Oracle. Both always require every non-aggregated column to be in `GROUP BY`.

**Difference between MySQL and PostgreSQL:**

- Both forms (`GROUP BY m.id` and `GROUP BY m.id, m.name`) run in MySQL 8 and in PostgreSQL, as long as `m.id` is the primary key. MySQL 8 also recognizes a functional dependency on the primary key.
- `SELECT m.id, m.name, COUNT(p.id) ... GROUP BY m.name` (grouped by name, but `m.id` still in the `SELECT`) is rejected by PostgreSQL with an error. MySQL 8 rejects it too, because the `ONLY_FULL_GROUP_BY` mode is on by default.
- If `ONLY_FULL_GROUP_BY` is turned off on a MySQL server, that query still runs, and MySQL picks any one `id` for the Toko Maju row. The result is wrong with no error. PostgreSQL has no mode like this.

## 7. `COALESCE` for empty results

**The problem:** show the total stock per category, including categories with no products yet (their stock is 0, not empty). We also want the total stock for a single category.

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

**MySQL:**

```sql
-- total stock per category; empty categories get 0, not NULL
SELECT c.name, COALESCE(SUM(p.stock), 0) AS total_stock
FROM categories c
LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name
ORDER BY c.id;

-- total stock of one category: NULL when that category has no products yet
SELECT SUM(stock) FROM products WHERE category_id = 3;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
// input: categoryID = category id for the second query (3 matches the second SQL above)
var rows []CategoryStock
err := db.Table("categories c").
	Select("c.name, COALESCE(SUM(p.stock), 0) AS total_stock").
	Joins("LEFT JOIN products p ON p.category_id = c.id").
	Group("c.id, c.name").
	Order("c.id").
	Scan(&rows).Error

// total stock of one category
var total *int64 // pointer: SUM over zero rows is NULL
err = db.Model(&Product{}).
	Select("SUM(stock)").
	Where("category_id = ?", categoryID).
	Scan(&total).Error // nil when the category has no products yet
```

`total` is a pointer so that NULL from the database reads as `nil`. If the category has no products yet, `total` is `nil`, which means the stock is 0.

**Result:**

| name | total_stock |
| --- | --- |
| Minuman | 30 |
| Makanan | 5 |
| Snack | **0** |

Without `COALESCE`, Snack shows NULL. The second query (`category_id = 3`) gives NULL, so `total` in GORM is `nil`.

`SUM` over zero rows gives NULL, not 0. `COALESCE(x, 0)` means "use x, but if it is NULL, use 0". The same happens in the application: a `SELECT SUM(...)` that finds no rows returns NULL, so the code must be ready for NULL.

`COUNT` is different: `COUNT` over zero rows gives 0, so it needs no `COALESCE`. The ones to watch are `SUM`, `AVG`, `MIN`, and `MAX`.

**Difference between MySQL and PostgreSQL:**

- `COALESCE` is the same in both.
- MySQL also has `IFNULL(x, 0)` with the same meaning. PostgreSQL has no `IFNULL`, so make a habit of using `COALESCE`, which works in both.
