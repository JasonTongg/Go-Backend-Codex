This chapter is a collection of practical tricks. It contains the tricks from the MySQL Tips & Tricks chapter rewritten with PostgreSQL features, plus traps that only show up in PostgreSQL. Each trick stands on its own, so you can read them in any order.

The examples use the tables `merchants`, `customers`, `payments`, `products`, `orders`, `order_details`.

## 1. Merchants, including those with no payments

**The problem:** we want a list of **all** merchants with their payment count, including merchants that have no payments at all (count 0).

```sql
-- every merchant + its payment count (0 if it has none)
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants without payments still appear
GROUP BY m.id;
```

It works the same as in MySQL:

- Put the main table (`merchants`) on the **left** of the `LEFT JOIN`, so every merchant still shows up.
- Count a column from the right table (`COUNT(p.id)`), not `COUNT(*)`. A merchant with no payments has `p.id` as `NULL`, and `COUNT(p.id)` doesn't count `NULL`, so the result is 0.

In PostgreSQL, `GROUP BY m.id` is enough even though `m.name` is also in the `SELECT`. The reason is that `m.id` is the primary key, so each `id` has exactly one `name`.

## 2. Many counts at once with `FILTER`

**The problem:** in one query, we want each merchant's total payments, success count, failed count, success amount, and success percentage.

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

- `COUNT(*) FILTER (WHERE p.status = 'success')` means "count rows, but only those with status `success`".
- The MySQL trick `SUM(status = 'success')` **fails** in PostgreSQL, because PostgreSQL can't sum boolean values (there is no `sum(boolean)`). `FILTER` is clearer to read, and the result is 0 for merchants with no payments.
- `NULLIF(COUNT(p.id), 0)` turns 0 into `NULL`. This prevents a *division by zero* error. A number divided by `NULL` gives `NULL`, not an error.

## 3. The integer division trap

**The problem:** a percentage query always returns 0 (or 100), even though the data clearly isn't like that.

```sql
SELECT COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) * 100 FROM payments;          -- always 0 or 100
SELECT 100.0 * COUNT(*) FILTER (WHERE status = 'success') / COUNT(*) FROM payments;        -- correct
-- also correct: convert to numeric first, then round to 2 decimals
SELECT round(COUNT(*) FILTER (WHERE status = 'success')::numeric / COUNT(*) * 100, 2) FROM payments;
```

The cause: in PostgreSQL, **a whole number divided by a whole number gives a whole number**, and the decimal part is dropped. So 7 successes out of 10 payments: `7 / 10` = `0`, then `0 * 100` = `0`.

The fix: multiply by `100.0` **first** (so the number becomes a decimal before dividing), or convert to `numeric` with `::numeric`. The order matters. `7 / 10 * 100.0` is still 0, because `7 / 10` is calculated first.

## 4. Percentage of the total

**The problem:** we want the number of payments per status, plus each one's percentage of all payments.

```sql
-- payment count per status + its percentage of all payments
SELECT status, COUNT(*),
       round(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage   -- divide by the grand total
FROM payments
GROUP BY status;
```

`SUM(COUNT(*)) OVER ()` means "add up the `COUNT(*)` results of all groups". The result is the total of all payments, attached to every row. This is a window function (see chapter 10).

## 5. One row per group: `DISTINCT ON`

**The problem:** we want the **latest** payment of each customer, one row per customer.

```sql
-- the latest payment for each customer
SELECT DISTINCT ON (customer_id) *                -- keep one row per customer
FROM payments
ORDER BY customer_id, created_at DESC, id DESC;   -- newest first, so that one is kept
```

How `DISTINCT ON (customer_id)` works: sort the data first with `ORDER BY`, then for each `customer_id` take **only the first row**. Because it is sorted by `created_at DESC`, the first row is the newest payment. `id DESC` is added so the result is predictable when two payments have the same time.

This is shorter than `ROW_NUMBER()` + a CTE. But `DISTINCT ON` can only take 1 row per group. For top-N (more than 1) per group, use `ROW_NUMBER()` or `LATERAL ... LIMIT N` (chapters 8 and 10).

## 6. The Nth highest value, and ties

**The problem:** (a) we want the **second** highest amount, and (b) we want the merchant with the highest total, but if two merchants tie for the highest total, both must show up.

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

- `OFFSET 1 LIMIT 1` means "skip 1 row, then take 1 row". `DISTINCT` is used so the same amount isn't counted twice.
- `FETCH FIRST 1 ROWS WITH TIES` (PG 13+) is like `LIMIT 1`, but other rows whose value is **equal** to the last row are included too. If two merchants both have a total of 5 million at the top, both show up.

In MySQL, case (b) needs a `= (SELECT MAX(...))` subquery or `RANK()`.

## 7. `RETURNING`: save one query

**The problem:** after an `INSERT`/`UPDATE`/`DELETE`, we often need the resulting data (the new id, the remaining stock, the deleted rows). In MySQL, that usually needs an extra `SELECT`.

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

- Example 1: create an order and get its `id` right away (no `LAST_INSERT_ID()`).
- Example 2: reduce stock only if there is enough, and get what is left at the same time. If no row comes back, there wasn't enough stock.
- Example 3: take 100 emails from the queue and delete them from the table in one go. `SKIP LOCKED` lets several workers run at the same time without taking the same email (see chapter 12).

## 8. Upsert and "insert if it does not exist"

**Upsert** means "insert, but if the data already exists, update it instead". Example: counting product views per day. If today's row doesn't exist yet, create it. If it does, add 1.

```sql
-- add 1 view for today, or create the row if it does not exist yet
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE SET views = product_views.views + 1;

-- add the category only if it is not there yet, with no error
INSERT INTO categories (name) VALUES ('Makanan') ON CONFLICT (name) DO NOTHING;
```

- `ON CONFLICT (...) DO UPDATE`: if it clashes with a unique key, run the update. `product_views.views` refers to the value already in the table.
- `ON CONFLICT (...) DO NOTHING`: if it already exists, just skip it with no error.

**Why this matters in PostgreSQL:** a plain `INSERT` that fails on a duplicate inside a transaction **breaks the whole transaction**, and every following statement is rejected (chapter 12). `ON CONFLICT` avoids that error in the first place.

## 9. Case-insensitive search

**The problem:** in MySQL (with the default collation), `'mouse'` and `'Mouse'` are treated as equal. In PostgreSQL they are **not**. Text comparison is case-sensitive.

```sql
WHERE name = 'mouse'            -- does not match 'Mouse'
WHERE name ILIKE '%mouse%'      -- matches
WHERE lower(email) = lower($1)  -- with an index: CREATE INDEX ... ON users (lower(email))
```

- `ILIKE` is a `LIKE` that ignores upper/lower case.
- `lower(email) = lower($1)` turns both sides into lowercase before comparing. To keep it fast, create an index on `lower(email)` (an expression index).

**A common bug after moving from MySQL:** a user signs up with `Jason@Mail.com`, then logs in with `jason@mail.com`, and the login fails. The fix: always store emails in lowercase, or use a unique index on `lower(email)`.

## 10. Double quotes are not strings

**The problem:** in MySQL, `"Makanan"` can be used as text. In PostgreSQL, double quotes mean **a column or table name**, not text.

```sql
SELECT * FROM products WHERE category = "Makanan";   -- WRONG: read as a column name
-- ERROR: column "Makanan" does not exist
SELECT * FROM products WHERE category = 'Makanan';   -- correct
```

PostgreSQL reads `"Makanan"` as "a column named Makanan", then gets confused because that column doesn't exist. Text (strings) **always** uses single quotes: `'Makanan'`.

A related trap: don't create tables with uppercase names inside double quotes, like `CREATE TABLE "Categories"`. PostgreSQL turns unquoted names into lowercase. So afterwards `SELECT * FROM Categories` is read as `categories` and isn't found. Every query must write `"Categories"` exactly, quotes included.

## 11. `NOT IN` with NULL, and `NOT EXISTS`

**The problem:** we want customers who have **never** had a payment.

```sql
-- customers who have never had a payment
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
```

Same as MySQL: always choose `NOT EXISTS`, not `NOT IN (SELECT ...)`. If the `NOT IN` subquery result contains even one `NULL`, the whole result becomes empty with no error.

## 12. Filter a `LEFT JOIN` in `ON`

**The problem:** we want every user with their number of `PAID` orders, including users with no `PAID` orders (count 0).

```sql
-- every user + their PAID order count (0 if none)
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'   -- PAID filter in ON, not WHERE
GROUP BY u.id;
```

Same as MySQL: the condition on the right table (`o.status = 'PAID'`) must go in `ON`, not in `WHERE`. If it goes in `WHERE`, users with no orders (whose `o.status` is `NULL`) are thrown out too, so the `LEFT JOIN` behaves like an `INNER JOIN`.

## 13. Reports without missing dates: `generate_series`

**The problem:** a daily revenue report. If there are no payments on the 5th, a plain `GROUP BY` won't show the 5th at all. The chart has a gap.

The fix: first build a list of **all** dates with `generate_series`, then `LEFT JOIN` the payments. Dates with no payments still show up with revenue 0.

```sql
-- daily revenue for March 2026, days without payments still appear
SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-31', INTERVAL '1 day') d   -- days 1-31
LEFT JOIN payments p
       -- successful payments made on that day
       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day' AND p.status = 'success'
GROUP BY d ORDER BY d;
```

## 14. Group by month: `date_trunc`

**The problem:** we want total payments per month.

```sql
-- total successful payments per month during 2026
SELECT date_trunc('month', created_at) AS month, SUM(amount)   -- cut the date to the month start
FROM payments
WHERE status = 'success' AND created_at >= '2026-01-01' AND created_at < '2027-01-01'
GROUP BY 1 ORDER BY 1;   -- 1 = the first column (month)
```

`date_trunc('month', created_at)` "cuts" a date down to the start of the month. For example `2026-03-17 14:22` becomes `2026-03-01 00:00`. Every payment in March ends up with the same value, so they can be grouped with `GROUP BY`.

**Important for performance:** still write the date range filter as `>=` and `<` on the original column (`created_at`), so the index on `created_at` is used. `date_trunc` only belongs in `SELECT` and `GROUP BY`. If you write `WHERE date_trunc(...) = ...`, a normal index is not used.

## 15. `NULLS LAST` when sorting

**The problem:** when sorting prices from most expensive, products with no price (`NULL`) show up at the very top.

```sql
SELECT * FROM products ORDER BY price DESC NULLS LAST;   -- most expensive first, NULL prices last
```

In PostgreSQL, `NULL` is treated as **larger** than every value. So `DESC` puts `NULL` at the **top**, and products with no price suddenly look like the "most expensive". (MySQL is the opposite: `NULL` is treated as the smallest.) `NULLS LAST` forces `NULL` to the bottom.

## 16. Keyset pagination with row comparison

**The problem:** pagination with `OFFSET 10000` gets slower on later pages, because the database still has to step over 10,000 rows first.

**Keyset pagination** doesn't use `OFFSET`. The application remembers the last row of the previous page, then asks for "the rows after that one":

```sql
CREATE INDEX idx_payments_created_id ON payments (created_at DESC, id DESC);  -- page order

-- get the 20 payments after the last row of the previous page
SELECT * FROM payments
WHERE (created_at, id) < ('2026-03-01 10:00:00+07', 532)   -- older than the last row
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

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

This query is a simple version: it only checks the first column of each foreign key, and only checks whether that column is the first column of some index.

## 18. Delete duplicates, keep one

**The problem:** the `guestbooks` table has several rows with the same email. We want to keep one row per email (the one with the smallest `id`) and delete the rest.

```sql
-- delete duplicate emails, keep the row with the smallest id
DELETE FROM guestbooks g
USING guestbooks g2                -- pair the table with itself
WHERE g.email = g2.email AND g.id > g2.id;

-- without an id column: use ctid (the physical row address)
DELETE FROM guestbooks a USING guestbooks b
WHERE a.email = b.email AND a.ctid > b.ctid;
```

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

If you only want to know "is there any data or not", use `EXISTS`, not `COUNT(*) > 0`. `EXISTS` stops as soon as it finds one row.

## 20. Check the result before committing

**The problem:** we are about to run a big `UPDATE` and want to make sure the result is right before it is saved for good.

```sql
BEGIN;      -- start a transaction
-- raise prices by 10% and show the changed rows
UPDATE products SET price = price * 1.1 WHERE category = 'Makanan' RETURNING id, name, price;
-- check the result
ROLLBACK;   -- undo everything (or COMMIT to keep it)
```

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
