A collection of query tricks that came up while doing exercises. Many of them are **traps**: the query runs without errors and the result looks right, but it is wrong. The examples use the `merchants`, `customers`, `payments`, `products`, `orders`, and `order_details` tables.

## 1. "Including zero": `LEFT JOIN` + `COUNT(column)`

Task: show every merchant **including those with no payments yet**, with their payment count.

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

Why the first two queries are wrong:

- **`INNER JOIN`** (a plain `JOIN`) only keeps merchants that have a match in `payments`. Merchants without payments disappear from the result.
- **`COUNT(*)`** counts **rows**. `LEFT JOIN` still produces one row for a merchant without payments (with the payment columns set to NULL), so that merchant is counted as 1, not 0.
- **`COUNT(p.id)`** only counts values that are **not NULL**, so a merchant without payments gets 0.

The trick: put the table whose rows must all appear on the **left** of the `LEFT JOIN`, then count a column from the **right** table.

## 2. Put filters on the right table in `ON`, not `WHERE`

Task: the number of **PAID** orders per user. Users with no PAID order still appear with 0.

```sql
-- PAID orders per user; users without a PAID order still show 0
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- filter in ON: the user still appears
GROUP BY u.id, u.name;
```

If `o.status = 'PAID'` is moved to `WHERE`, users without a PAID order **disappear** (Relations, Joins & Table Design chapter). The reason: `WHERE` runs after the join, and a user row without orders has `o.status` = NULL, so it does not pass `= 'PAID'`. When the condition is in `ON`, it only affects which rows get paired, not which users appear.

The same applies to chained joins (joining more than two tables):

```sql
-- units sold per product, only from PAID orders, unsold products still show 0
SELECT pr.name, COALESCE(SUM(CASE WHEN o.id IS NOT NULL THEN od.quantity END), 0) AS sold
FROM products pr
LEFT JOIN order_details od ON od.product_id = pr.id   -- every product still appears
LEFT JOIN orders o ON o.id = od.order_id AND o.status = 'PAID'   -- only pair PAID orders
GROUP BY pr.id, pr.name;
```

This query has an extra trap. `od.quantity` from orders that are **not** PAID still gets joined, because the join to `order_details` knows nothing about the order status. That is why quantity is only summed when `o.id` exists (meaning the order is PAID). A cleaner alternative: join `orders` and `order_details` in a subquery first, then `LEFT JOIN` the result to `products`.

## 3. Conditional aggregation: many counts in one query

**Conditional aggregation** means counting with a condition inside the aggregate function. This way one query can produce many numbers at once, for example the number of successful and failed payments per merchant.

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

How it works:

- In MySQL, a comparison like `p.status = 'success'` gives **1** (true) or **0** (false).
- So `SUM(p.status = 'success')` = the number of matching rows (it adds up the 1s).
- And `AVG(p.status = 'success')` = the ratio, a number from 0 to 1. Multiply by 100 to get a percentage.
- A merchant without payments gives `NULL` from `SUM`/`AVG`, because all its rows are NULL. That is why they are wrapped in `COALESCE` to turn it into 0.
- A version that works in every database (portable): `COUNT(CASE WHEN p.status = 'success' THEN 1 END)`.

Note: the task "total successful **amount** per merchant" needs `SUM(p.amount)`, not `COUNT(*)`. "Amount" means money, not the number of transactions.

## 4. Percentage of the total: `SUM(COUNT(*)) OVER ()`

This query counts payments per status together with their percentage of all payments.

```sql
-- payments per status and their percentage of the total
SELECT status, COUNT(*) AS total,
       -- divide this status's count by the total of all, as a percent
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM payments
GROUP BY status;
```

`COUNT(*)` counts per status, then `SUM(COUNT(*)) OVER ()` adds all those results into the overall total (full explanation in the Window Functions chapter).

Without a window function, the overall total has to come from a subquery: `COUNT(*) / (SELECT COUNT(*) FROM payments)`.

## 5. The N-th highest value (e.g. the second)

Task: the second highest **distinct** (no duplicates) payment amount. For example, if the amounts are 5000, 5000, 3000, 2000, the answer is 3000, not 5000.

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

Why the first way is wrong: `DISTINCT *` removes nothing, because every row is already unique by `id`. `DISTINCT` must be applied to the value column only (`DISTINCT amount`).

## 6. "The highest" can be more than one: careful with `LIMIT 1`

Task: the merchant(s) (one **or more**) with the highest successful total.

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

`LIMIT 1` always takes just one row. If two merchants have exactly the same total, one of them is cut off without warning. The right way: compute the highest value first, then take **every** merchant with that value.

Another way: `RANK() OVER (ORDER BY total DESC) = 1`.

## 7. Top-N per group

Examples: "the 2 largest payments of each merchant" or "the last payment of each customer".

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

How: number the rows in each group with `ROW_NUMBER`, then keep the numbers you want. A window function cannot go in `WHERE`, so the result is filtered outside through a CTE.

`id` is added to `ORDER BY` so the order is fixed when values are equal.

## 8. Finding rows without a match: choose `NOT EXISTS`

Task: customers who have **never** paid.

```sql
-- customers who have never paid
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

**The `NOT IN` trap:** `NOT IN (SELECT customer_id FROM ...)` returns **zero rows** if there is even one NULL in the subquery result (Subqueries, Union & CTEs chapter). So use `NOT EXISTS`. `LEFT JOIN ... WHERE p.id IS NULL` is also safe.

For "at least one", `EXISTS` fits better than a join + `GROUP BY` + `HAVING COUNT(...) >= 1`:

```sql
-- customers with at least one successful payment
SELECT c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');
```

`EXISTS` stops searching as soon as it finds one matching row, and it does not duplicate customer rows the way a join does.

## 9. `LIKE` and `NOT LIKE`

First, remember: `%` means "any text, possibly empty". So `'%ayam%'` = contains the word "ayam" anywhere.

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

The trap in the third example, tried with the name "ayam goreng":

- `name NOT LIKE 'ayam%'`: false, because the name does start with "ayam".
- `name NOT LIKE '%ayam'`: true, because the name does not end with "ayam".
- With `OR`, one true is enough, so "ayam goreng" **passes**, even though it contains "ayam". Almost every name will pass.

Remember De Morgan's law: the opposite of `A OR B` is `NOT A AND NOT B`.

## 10. Running total, difference, and growth

A **running total** is a total that keeps growing from row to row. The **difference** is this row's value minus the previous row's value (`LAG`).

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

Add `id` to the window's `ORDER BY` so rows with the same time are not summed together (Window Functions chapter).

## 11. Per-period reports without missing dates

An example report of successful payment totals per month:

```sql
-- total per month
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, SUM(amount) AS total   -- month in the 2026-03 format
FROM payments WHERE status = 'success'
GROUP BY month ORDER BY month;
```

**Trap:** months or days with no transactions **do not show up at all** in the result, rather than showing up with 0. If the report must be complete (for example for a chart), build a date series with `WITH RECURSIVE`, then `LEFT JOIN` it to the transaction data (Subqueries, Union & CTEs chapter).

## 12. Date filters that still use the index

Two ways to write a date filter that give the same result but run at different speeds:

```sql
-- slow: function on the column
WHERE DATE(ordered_at) = '2026-03-01'   -- orders on 1 March 2026
WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 3   -- data for March 2026

-- fast: half-open range
WHERE ordered_at >= '2026-03-01' AND ordered_at < '2026-03-02'   -- orders on 1 March 2026
WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'   -- data for March 2026
```

If the column is wrapped in a function like `DATE()` or `YEAR()`, MySQL cannot use the index and has to check every row. The fix: use a **half-open range**, meaning `>=` the start date and `<` the day after the end.

**Avoid** `BETWEEN '2026-03-01' AND '2026-03-31'` for `DATETIME`/`TIMESTAMP` columns. The upper bound is read as `2026-03-31 00:00:00`, so transactions on the 31st after 00:00 (for example at 10 a.m.) are missed.

## 13. Group by id, display the name

When grouping data per merchant, write the `GROUP BY` like this:

```sql
GROUP BY m.id, m.name   -- group by the unique id, not by name
```

If you group by name, two different merchants that happen to share a name are **merged** into one. `id` is always unique, so group by `id` and display the name.

## 14. `COALESCE` for empty results

Example: total stock per category, including categories with no products yet.

```sql
-- total stock per category; empty categories get 0, not NULL
SELECT c.name, COALESCE(SUM(p.stock), 0) AS total_stock
FROM categories c LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;
```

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

The index must be created on the table in the query's `FROM`/`WHERE`, in this example `payments`, not `merchants`.

Column order: columns compared with `=` go first, columns used with a range (`>=`) go last.

## 16. Atomic updates for balances and stock

**Atomic** means one step that cannot be interrupted halfway.

```sql
-- take 500 from the balance only if enough, in one statement
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- check affected rows: 0 means the balance is not enough
```

Do not read the balance into the application, calculate in code, then write the resulting number (`SET balance = 9500`). If two requests come at the same time, both read the same old balance, and one of the changes gets overwritten. This is called a **race condition** (two processes "racing" to change the same data). If you need several steps, use a transaction + `SELECT ... FOR UPDATE` (Transactions & Locking chapter).

## 17. Upsert for counters

**Upsert** = insert if it does not exist, update if it does. Example: counting product views per day.

```sql
-- add 1 view for today; create the row if it is not there yet
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURDATE(), 1)
ON DUPLICATE KEY UPDATE views = views + 1;   -- already there: just increase views
```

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

- **`OFFSET`** is slow when the number is large. For page 5,001, MySQL still reads the first 100,000 rows and then throws them away.
- **Keyset** remembers the last position ("the last id shown was 100020"), then continues straight from there using the index.
- If the order is by a non-unique column (for example `created_at`), use the pair (column, id) so no row is skipped or repeated.

The downside of keyset: it cannot jump straight to a specific page (for example page 50). But it fits infinite scroll and "load more" APIs.

## 19. Checking "exists or not" with `EXISTS`

Two ways to check whether user 5 has any order:

```sql
-- reads every matching row just to know whether it is > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- stops at the first row
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;
```

If all you need to know is "is there any", do not use `COUNT(*)`. `COUNT(*)` counts every matching row, while `EXISTS` stops as soon as it finds the first one.

## 20. Delete duplicate rows, keep one

An example of cleaning up repeated emails in the `guestbooks` table:

```sql
-- look at the duplicates first
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- delete them, keeping the smallest id per email
DELETE g1 FROM guestbooks g1
JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id;   -- g1 = the duplicate with the larger id
```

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
