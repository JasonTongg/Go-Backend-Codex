This page has tricks for ranking: the N-th highest value, rows that tie, the top N per group, one row per group, and running totals. Almost all of them use a **window function**, a function that computes something over a set of rows without merging those rows into one (the full explanation is in the [MySQL Window Function chapter](#mysql--window-function)).

## 8. The N-th highest value (e.g. the second)

**The problem:** we want the **second** highest payment amount, counted over **distinct** values (no duplicates). If the amounts are 5000, 5000, 3000, the answer is 3000, not 5000.

**Data:**

`payments` (other columns not shown)

| id | amount |
| --- | --- |
| 1 | 5000 |
| 2 | 3000 |
| 3 | 2000 |
| 4 | 5000 |
| 5 | 2000 |
| 6 | 2000 |
| 7 | 1000 |

The distinct values are 5000, 3000, 2000, 1000, so the answer is **3000**.

**MySQL:**

```sql
-- WRONG: returns the top TWO rows, not the second value
SELECT DISTINCT * FROM payments ORDER BY amount DESC LIMIT 2;

-- RIGHT (option 1): take the distinct values, skip 1, take 1
SELECT DISTINCT amount FROM payments ORDER BY amount DESC LIMIT 1 OFFSET 1;

-- RIGHT (option 2): DENSE_RANK, which also shows every payment with that value
WITH r AS (
    -- rank the rows: equal amounts get the same number
    SELECT p.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk
    FROM payments p
)
SELECT * FROM r WHERE rnk = 2;

-- RIGHT (option 3): without a window function, for the second value only
SELECT MAX(amount) FROM payments
WHERE amount < (SELECT MAX(amount) FROM payments);
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
// input: n = the rank to find (2 for the second highest)

// option 1: just the n-th highest value
var amounts []int64
err := db.Model(&Payment{}).
	Distinct("amount").
	Order("amount DESC").
	Limit(1).Offset(n - 1). // skip the top n-1 values
	Pluck("amount", &amounts).Error

// option 2: every payment whose amount is the n-th highest
var rows []RankedPayment
ranked := db.Model(&Payment{}).
	Select("payments.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk")
err = db.Table("(?) AS r", ranked). // the subquery is used like a table
	Where("rnk = ?", n).
	Scan(&rows).Error

// option 3: the second value only, without a window function
var second *int64 // nil when there is no second value
err = db.Model(&Payment{}).
	Select("MAX(amount)").
	Where("amount < (?)", db.Model(&Payment{}).Select("MAX(amount)")).
	Scan(&second).Error
```

`Pluck("amount", &amounts)` reads one column only, `amount`, straight into the `[]int64` slice without a struct. The SQL: `SELECT DISTINCT "amount" FROM "payments" ORDER BY amount DESC LIMIT 1 OFFSET 1` (for `n = 2`). `Pluck` is explained in [GORM: Query](#gorm--query). `Pluck` fills a slice, so when there is no n-th value, `amounts` is empty. Option 3 uses `*int64` because `MAX` over no rows gives `NULL`, so `second` stays `nil`.

When a `*gorm.DB` is passed as an argument (`Table("(?) AS r", ranked)` or `Where("amount < (?)", ...)`), GORM writes it as a subquery inside the parentheses. So GORM writes the CTE `WITH r AS (...)` from the SQL as a subquery in `FROM`. The result is the same.

Why is option 2 written in two steps in GORM (`ranked` first, then the outer query) instead of one query? Because `rnk` does not exist yet when `WHERE` runs. The database works in this order: `FROM` → `WHERE` → window functions (`DENSE_RANK`) → result. So `rnk` is computed only **after** `WHERE` is done.

If merged into one, `db.Model(&Payment{}).Select("payments.*, DENSE_RANK() OVER (ORDER BY amount DESC) AS rnk").Where("rnk = ?", n)`, GORM builds `SELECT payments.*, DENSE_RANK() ... AS rnk FROM "payments" WHERE rnk = $1`. PostgreSQL rejects it with the error `column "rnk" does not exist`. Writing `DENSE_RANK() OVER (...)` directly in `WHERE` is rejected too, with the error `window functions are not allowed in WHERE`. MySQL rejects both as well.

So the rank has to be computed first in an inner query, then filtered in the outer query. The `ranked` variable is only there to make it easier to read. The inner query can be written directly inside `Table("(?) AS r", db.Model(&Payment{}).Select(...))`, and the SQL is exactly the same. If you want the `WITH` form like the SQL above, use `db.Raw("WITH r AS (...) SELECT * FROM r WHERE rnk = ?", n).Scan(&rows)`.

**Result:** option 2

| id | amount | rnk |
| --- | --- | --- |
| 2 | 3000 | 2 |

If two payments had the amount 3000, both would appear with `rnk` = 2.

Options 1 and 3 return a single number, `3000`. The WRONG query returns two rows with the amount 5000 (id 1 and id 4), not the second highest value.

Why the WRONG query is wrong: `DISTINCT *` removes nothing, because every row is already unique by `id`. `DISTINCT` must be applied to the value column only (`DISTINCT amount`). If `DISTINCT` is dropped completely (`SELECT amount ... LIMIT 1 OFFSET 1`), the result is 5000, because 5000 appears twice, so the second row is also 5000.

How each option works:

- **Option 1:** `LIMIT 1 OFFSET 1` means "skip 1 row, then take 1 row". `DISTINCT` makes sure the same amount is not counted twice. For the N-th value, replace `OFFSET 1` with `OFFSET N-1`.
- **Option 2:** `DENSE_RANK` gives each row a rank number. Equal amounts get the same number, and the next number does not skip. In this data: 5000 (id 1 and 4) gets 1, 3000 gets 2, 2000 (three rows) gets 3, 1000 gets 4. With `RANK`, 3000 would get 3, because `RANK` skips numbers after the two tied rows. So for "the N-th value", use `DENSE_RANK`.
- **Option 3:** find the largest value that is still smaller than the largest value. Easy to read, but only for the second value. For the third value the subqueries have to be nested, so options 1 or 2 are better.

**Difference between MySQL and PostgreSQL:**

- PostgreSQL also accepts the reversed order `OFFSET 1 LIMIT 1` and the standard SQL form `OFFSET 1 ROWS FETCH FIRST 1 ROWS ONLY`.
- MySQL only accepts `LIMIT 1 OFFSET 1` or the short form `LIMIT 1, 1` (the first number is the offset).

## 9. "The highest" can be more than one: careful with `LIMIT 1`

**The problem:** we want the merchant with the highest total of successful payments. If two merchants share the highest total, **both** must appear.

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

Only `success` payments count. Toko Budi 50000 + 30000 = 80000 (payment 2 failed, so it is left out). Kopi Sari 50000 + 30000 = 80000 (payment 6 is still pending, so it is left out). The totals tie.

**MySQL:**

```sql
-- NOT QUITE RIGHT: if two merchants have the same total, one is cut off
SELECT m.id, m.name, SUM(p.amount) AS total
FROM merchants m JOIN payments p ON p.merchant_id = m.id
WHERE p.status = 'success'
GROUP BY m.id, m.name
ORDER BY total DESC
LIMIT 1;

-- RIGHT: every tied merchant is included
WITH totals AS (
    -- total successful payments per merchant
    SELECT m.id, m.name, SUM(p.amount) AS total
    FROM merchants m JOIN payments p ON p.merchant_id = m.id
    WHERE p.status = 'success'
    GROUP BY m.id, m.name
)
-- take every merchant whose total equals the highest value
SELECT * FROM totals
WHERE total = (SELECT MAX(total) FROM totals)
ORDER BY id;
```

**PostgreSQL:**

```sql
-- merchant(s) with the highest successful total
SELECT m.id, m.name, SUM(p.amount) AS total
FROM merchants m JOIN payments p ON p.merchant_id = m.id
WHERE p.status = 'success'
GROUP BY m.id, m.name
ORDER BY total DESC
FETCH FIRST 1 ROWS WITH TIES;   -- take the top row, plus rows with the same total
```

The MySQL CTE query also works in PostgreSQL.

**GORM (PostgreSQL):**

```go
// GORM has no method for FETCH ... WITH TIES, so use Raw
var top []MerchantTotal
err := db.Raw(`SELECT m.id, m.name, SUM(p.amount) AS total
	FROM merchants m JOIN payments p ON p.merchant_id = m.id
	WHERE p.status = ?
	GROUP BY m.id, m.name
	ORDER BY total DESC
	FETCH FIRST 1 ROWS WITH TIES`, PaymentSuccess).Scan(&top).Error // PaymentSuccess = "success"
```

Avoid `.Order("total DESC").Limit(1)` or `First` here. Both produce `LIMIT 1`, so tied merchants get cut off.

**Result:**

| id | name | total |
| --- | --- | --- |
| 1 | Toko Budi | 80000 |
| 2 | Kopi Sari | 80000 |

The `LIMIT 1` query returns only one merchant, either Toko Budi or Kopi Sari, with no guarantee which. `LIMIT 1` always takes exactly one row. If two merchants have exactly the same total, one of them is cut off without any warning.

Warung Ani does not appear because it has no payments yet, so it does not pass the `JOIN`.

The right ways:

- **CTE + `MAX`:** first compute each merchant's total in the `totals` CTE, find the highest value with `MAX`, then take **every** merchant with that value.
- **`FETCH FIRST 1 ROWS WITH TIES`:** like `LIMIT 1`, but other rows whose `ORDER BY` value is **equal** to the last row are included too. The order among tied rows is not guaranteed, so Kopi Sari may appear above Toko Budi.
- **`RANK()`:** another way that works in both MySQL and PostgreSQL is `RANK() OVER (ORDER BY total DESC)` and then keeping rank 1. `RANK` gives equal values the same number, so every merchant tied at the top gets 1.

**How `FETCH FIRST n ROWS WITH TIES` works, step by step:**

1. Sort the rows by `ORDER BY`.
2. Take the first `n` rows, just like `LIMIT n`.
3. Look at the `ORDER BY` value of row `n`, the last row taken.
4. The following rows whose `ORDER BY` value is **the same** as row `n` are taken too. Stop at the first row with a different value.

An example with the `payments` table above (all statuses), sorted from the largest `amount`:

```sql
SELECT id, amount FROM payments
ORDER BY amount DESC
FETCH FIRST 3 ROWS WITH TIES;
```

After sorting, the amounts are 50000, 50000, 30000, 30000, 30000, 20000. The first three rows are 50000, 50000, 30000, so row 3 is 30000. The next two rows are also 30000, so they are taken too. The 20000 row is different, so it stops there. The result has 5 rows, not 3:

```anim
{
  "title": "FETCH FIRST 3 ROWS WITH TIES, step by step",
  "layout": "flow",
  "nodes": [
    {"id": "r1", "label": "50000", "sub": "row 1"},
    {"id": "r2", "label": "50000", "sub": "row 2"},
    {"id": "r3", "label": "30000", "sub": "row 3"},
    {"id": "r4", "label": "30000", "sub": "row 4"},
    {"id": "r5", "label": "30000", "sub": "row 5"},
    {"id": "r6", "label": "20000", "sub": "row 6"}
  ],
  "edges": [
    {"from": "r1", "to": "r2"},
    {"from": "r2", "to": "r3"},
    {"from": "r3", "to": "r4"},
    {"from": "r4", "to": "r5"},
    {"from": "r5", "to": "r6"}
  ],
  "steps": [
    {"nodes": ["r1", "r2", "r3", "r4", "r5", "r6"], "text": "Sort the rows by `ORDER BY amount DESC`."},
    {"nodes": ["r1", "r2", "r3"], "edges": ["r1>r2", "r2>r3"], "text": "Take the first 3 rows, just like `LIMIT 3`."},
    {"nodes": ["r3"], "text": "Look at the `ORDER BY` value of row 3: 30000."},
    {"nodes": ["r4"], "edges": ["r3>r4"], "token": {"edge": "r3>r4", "label": "30000"}, "text": "The next row is also 30000, so it is taken too."},
    {"nodes": ["r5"], "edges": ["r4>r5"], "token": {"edge": "r4>r5", "label": "30000"}, "text": "Row 5 is also 30000, so it is taken too."},
    {"nodes": ["r6"], "edges": ["r5>r6"], "text": "The 20000 row is different, so it stops there; the result has 5 rows, not 3."}
  ]
}
```

| id | amount |
| --- | --- |
| 1 | 50000 |
| 4 | 50000 |
| 2 | 30000 |
| 3 | 30000 |
| 5 | 30000 |

With `FETCH FIRST 3 ROWS ONLY` (the same as `LIMIT 3`), the result is exactly 3 rows, and which 30000 payment is taken is not fixed. With `FETCH FIRST 1 ROWS WITH TIES`, the result is 2 rows (ids 1 and 4), because both are 50000.

Things to remember:

- The comparison uses **every column in `ORDER BY`**. If you write `ORDER BY amount DESC, id`, no two rows tie because `id` is always unique, so `WITH TIES` works exactly like `LIMIT`.
- The result is the same as filtering `RANK() OVER (ORDER BY amount DESC) <= n`: every row ranked `n` or better.
- `FIRST`/`NEXT` and `ROW`/`ROWS` are interchangeable and mean the same: `FETCH FIRST 1 ROW WITH TIES` = `FETCH NEXT 1 ROWS WITH TIES`.

**Difference between MySQL and PostgreSQL:**

- MySQL has no `FETCH FIRST ... WITH TIES`. Use CTE + `MAX` or `RANK()`.
- PostgreSQL has `WITH TIES` since version 13. `WITH TIES` requires `ORDER BY`, because that is how PostgreSQL knows which rows count as tied.

## 10. Top N per group

**The problem:** we want the 2 largest payments of **each** merchant. `ORDER BY amount DESC LIMIT 2` is not enough, because it takes the top 2 of the whole table, not per merchant.

**Data:**

`payments` (other columns not shown)

| id | merchant_id | amount |
| --- | --- | --- |
| 1 | 1 | 5000 |
| 2 | 1 | 3000 |
| 3 | 1 | 2000 |
| 4 | 2 | 5000 |
| 5 | 2 | 2000 |
| 6 | 2 | 2000 |
| 7 | 1 | 1000 |

**MySQL:**

```sql
-- the 2 largest payments per merchant
WITH ranked AS (
    -- number the rows 1, 2, 3... per merchant, starting from the largest amount
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn
    FROM payments p
)
SELECT * FROM ranked
WHERE rn <= 2   -- take the top 2 of each merchant
ORDER BY merchant_id, rn;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
// input: n = how many top payments per merchant (2 in this example)

// the n largest payments per merchant
var rows []RankedRow
ranked := db.Model(&Payment{}).
	Select("payments.*, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY amount DESC, id) AS rn")
err := db.Table("(?) AS ranked", ranked). // the subquery is used like a table
	Where("rn <= ?", n).
	Order("merchant_id, rn").
	Scan(&rows).Error
```

As in trick 8, GORM writes the `ranked` CTE as a subquery in `FROM`. The result is the same.

**Result:** (other columns not shown)

| id | merchant_id | amount | rn |
| --- | --- | --- | --- |
| 1 | 1 | 5000 | 1 |
| 2 | 1 | 3000 | 2 |
| 4 | 2 | 5000 | 1 |
| 5 | 2 | 2000 | 2 |

How it works: number the rows inside each group with `ROW_NUMBER`, then keep the numbers you want.

- `PARTITION BY merchant_id` restarts the numbering at 1 for each merchant.
- `ORDER BY amount DESC` gives number 1 to the largest amount.
- A window function cannot go in `WHERE`, because `WHERE` runs before window functions are computed. So the numbers are made in the CTE first, then filtered outside.

Payments 5 and 6 are both 2000. Id 5 is picked because `id` is part of the window's `ORDER BY`, so the smaller one gets its number first. Without `id`, the database is free to pick either one, and the result can change between runs.

If ties at the cut-off should all be included, replace `ROW_NUMBER` with `RANK` or `DENSE_RANK` (see trick 9). With `RANK`, merchant 2 gets three rows: payments 4, 5, and 6, because payments 5 and 6 both get number 2.

Another way is `JOIN LATERAL` with `LIMIT 2` per merchant, available in PostgreSQL and in MySQL (since 8.0.14). It is fast when a matching index exists. An example is in the [PostgreSQL Special Features chapter](#postgresql--fitur-khusus).

## 11. One row per group (the latest row per customer)

**The problem:** we want the **latest** payment of each customer, one row per customer.

**Data:**

`payments` (other columns not shown)

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 1 | 1 | 5000 | 2026-01-05 09:00:00 |
| 2 | 2 | 3000 | 2026-01-20 14:00:00 |
| 3 | 1 | 2000 | 2026-03-02 10:00:00 |
| 4 | 2 | 5000 | 2026-03-10 08:00:00 |
| 5 | 4 | 2000 | 2026-03-15 11:00:00 |
| 6 | 1 | 2000 | 2026-03-20 16:00:00 |
| 7 | 2 | 1000 | 2026-03-31 10:00:00 |

**MySQL:**

```sql
-- the latest payment of each customer
WITH latest AS (
    -- number 1 = each customer's newest payment
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn
    FROM payments p
)
SELECT * FROM latest
WHERE rn = 1   -- keep only the newest one
ORDER BY customer_id;
```

**PostgreSQL:**

```sql
-- the latest payment of each customer
SELECT DISTINCT ON (customer_id) *                -- take one row per customer
FROM payments
ORDER BY customer_id, created_at DESC, id DESC;   -- newest on top, so that is the one taken
```

The MySQL `ROW_NUMBER` query also works in PostgreSQL.

**GORM (PostgreSQL):**

```go
var latest []Payment
err := db.Select("DISTINCT ON (customer_id) *"). // one row per customer
	Order("customer_id, created_at DESC, id DESC"). // newest on top
	Find(&latest).Error
```

GORM has no method for `DISTINCT ON` (`Distinct()` only produces a plain `DISTINCT`), so it goes in `Select`. The result is whole `payments` rows, so `Find` works.

**Result:** (other columns not shown)

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 6 | 1 | 2000 | 2026-03-20 16:00:00 |
| 7 | 2 | 1000 | 2026-03-31 10:00:00 |
| 5 | 4 | 2000 | 2026-03-15 11:00:00 |

The MySQL version has one extra column, `rn`, which is 1 on every row.

Customer 1 has 3 payments (id 1, 3, 6), and the newest is id 6. Customer 2 also has 3 (id 2, 4, 7), and the newest is id 7. Customer 4 only has id 5. A customer without any payment (for example customer 3) does not appear.

- **`ROW_NUMBER`:** the same as trick 10, but ordered by `created_at DESC`, so number 1 is the newest payment. Then keep `rn = 1`.
- **`DISTINCT ON (customer_id)`:** sort the data with `ORDER BY` first, then for each `customer_id` take **only the first row**. Because the sort is `created_at DESC`, the first row is the newest payment. `ORDER BY` must start with the same column as the `DISTINCT ON` list (here `customer_id`).

`id DESC` is added so the result is fixed when two payments have the same time.

`DISTINCT ON` is shorter than `ROW_NUMBER` + CTE. But `DISTINCT ON` can only take 1 row per group. For more than 1 row per group, use the trick 10 approach.

If there are guest payments (`customer_id` NULL), all guest payments count as one group, so one row with `customer_id` NULL also appears. Add `WHERE customer_id IS NOT NULL` if you do not want that row.

**Difference between MySQL and PostgreSQL:**

- MySQL has no `DISTINCT ON`. Use `ROW_NUMBER()` and keep `rn = 1`.
- PostgreSQL can use both. `DISTINCT ON` is shorter to write.

## 12. Running total, difference, and growth (`SUM OVER`, `LAG`)

**The problem:** for each user, we want to see the `PAID` orders in time order, with three extra numbers:

- **Running total**: a total that keeps growing from row to row.
- **Difference**: this row's value minus the previous row's value. The previous row's value is fetched with `LAG`.
- **Growth**: that difference as a percentage of the previous value.

**Data:**

`orders`

| id | user_id | status | total_amount | ordered_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | PAID | 100 | 2026-03-01 09:00:00 |
| 2 | 1 | PAID | 50 | 2026-03-05 10:00:00 |
| 3 | 2 | PENDING | 75 | 2026-03-02 11:00:00 |
| 4 | 1 | PAID | 120 | 2026-03-08 13:00:00 |
| 5 | 2 | PAID | 30 | 2026-03-09 15:00:00 |

**MySQL:**

```sql
-- running total, difference, and growth of PAID orders per user, in time order
SELECT id, user_id, ordered_at, total_amount,
       -- add up total_amount from the first order up to this row
       SUM(total_amount) OVER w AS running_total,
       -- difference from the same user's previous order
       total_amount - LAG(total_amount) OVER w AS diff_prev,
       -- the difference as a percentage; NULLIF avoids dividing by 0
       ROUND(100.0 * (total_amount - LAG(total_amount) OVER w)
             / NULLIF(LAG(total_amount) OVER w, 0), 1) AS growth_pct
FROM orders
WHERE status = 'PAID'
WINDOW w AS (PARTITION BY user_id ORDER BY ordered_at, id)   -- a window named w, reused above
ORDER BY user_id, ordered_at, id;
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
// GORM's query builder has no place for the WINDOW clause, so use Raw
var rows []OrderRunning
err := db.Raw(`SELECT id, user_id, ordered_at, total_amount,
		SUM(total_amount) OVER w AS running_total,
		total_amount - LAG(total_amount) OVER w AS diff_prev,
		ROUND(100.0 * (total_amount - LAG(total_amount) OVER w)
			/ NULLIF(LAG(total_amount) OVER w, 0), 1) AS growth_pct
	FROM orders
	WHERE status = ?
	WINDOW w AS (PARTITION BY user_id ORDER BY ordered_at, id)
	ORDER BY user_id, ordered_at, id`, OrderPaid).Scan(&rows).Error // OrderPaid = "PAID"
```

**Result:** (order 3 is left out because it is still `PENDING`; the `ordered_at` column is not shown)

| id | user_id | total_amount | running_total | diff_prev | growth_pct |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 100 | 100 | NULL | NULL |
| 2 | 1 | 50 | 150 | -50 | -50.0 |
| 4 | 1 | 120 | 270 | 70 | 140.0 |
| 5 | 2 | 30 | 30 | NULL | NULL |

How to read the result:

- User 1's `running_total`: 100, then 100 + 50 = 150, then 150 + 120 = 270. For user 2, the count starts over because of `PARTITION BY user_id`.
- `diff_prev` and `growth_pct` are NULL on each user's first order, because there is no previous order yet.
- `growth_pct` for order 2: down 50 from 100, so -50.0%. Order 4: up 70 from 50, so 140.0%.

A few details in the query:

- `WINDOW w AS (...)` gives the window definition a name, so `PARTITION BY user_id ORDER BY ordered_at, id` is not written four times.
- Use `100.0`, not `100`, so the division does not become integer division (see trick 4).
- `NULLIF(x, 0)` turns 0 into NULL. If the previous order is 0, the result is NULL instead of an error.
- `id` is added to the window's `ORDER BY`. Without `id`, two orders with the same `ordered_at` count as "tied" and are added together, so both get the same running total (explained in the [MySQL Window Function chapter](#mysql--window-function), Frame section).

**Difference between MySQL and PostgreSQL:**

- Without `NULLIF`, when the previous value is 0, MySQL returns NULL (with a warning), while PostgreSQL fails right away with `division by zero`. With `NULLIF`, both return NULL.
