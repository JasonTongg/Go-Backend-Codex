A **window function** calculates something from a group of rows, but **without merging those rows**. Compare it with `GROUP BY`: `GROUP BY` turns 10 product rows into 1 row per category. A window function still returns 10 rows, and each row gets an extra column, such as "average price in its category" or "rank in its category".

The good news: in PostgreSQL (available since version 8.4), you write them **the same way** as in MySQL 8, with `OVER (PARTITION BY ... ORDER BY ... frame)`. Every example in the MySQL window function chapter works here too. This chapter sums them up, then covers the extra features that only PostgreSQL has.

## Syntax summary

The part inside `OVER (...)` decides which "group of rows" the function looks at:

- `PARTITION BY category_id`: group by category (like `GROUP BY`, but rows are not merged).
- `ORDER BY price DESC`: the order of rows inside each group, important for ranks and row numbers.
- `WINDOW w AS (...)`: gives a name to an `OVER (...)` so you don't have to repeat it.

The example below ranks products within each category and compares their price with the category average:

```sql
-- rank each product's price in its category + the category average
SELECT id, category_id, price,
       ROW_NUMBER() OVER w                              AS row_num,
       RANK()       OVER w                              AS rnk,
       DENSE_RANK() OVER w                              AS dense_rnk,
       AVG(price)   OVER (PARTITION BY category_id)     AS avg_category,
       price - AVG(price) OVER (PARTITION BY category_id) AS diff_from_avg
FROM products
WINDOW w AS (PARTITION BY category_id ORDER BY price DESC);   -- w = per category, most expensive first

-- other window functions from the table below
-- LAST_VALUE and NTH_VALUE need a frame to the end of the category (w_all)
SELECT id, category_id, price,
       SUM(price)   OVER (PARTITION BY category_id)     AS sum_category,   -- total price per category
       MIN(price)   OVER (PARTITION BY category_id)     AS min_category,   -- cheapest price in the category
       MAX(price)   OVER (PARTITION BY category_id)     AS max_category,   -- most expensive price in the category
       COUNT(*)     OVER (PARTITION BY category_id)     AS count_category, -- number of products in the category
       LAG(price, 1, 0)    OVER w                       AS prev_price,     -- price 1 row before, 0 if there is none
       LEAD(price)         OVER w                       AS next_price,     -- price of the next row, NULL if there is none
       FIRST_VALUE(price)  OVER w                       AS first_price,    -- price of the first row = most expensive
       LAST_VALUE(price)   OVER w_all                   AS last_price,     -- price of the last row = cheapest
       NTH_VALUE(price, 2) OVER w_all                   AS second_price,   -- 2nd most expensive price in the category
       NTILE(4)            OVER w                       AS quartile,       -- split into 4 groups: 1 = most expensive
       PERCENT_RANK()      OVER w                       AS pct_rank,       -- 0 = most expensive, cheaper moves toward 1
       CUME_DIST()         OVER w                       AS cume_dist       -- share of rows priced >= this row
FROM products
WINDOW w     AS (PARTITION BY category_id ORDER BY price DESC),
       w_all AS (w ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING);   -- frame = the whole category
```

| Function | Result |
| --- | --- |
| `ROW_NUMBER()` | unique row number (1, 2, 3, 4), even when values are equal |
| `RANK()` | rank, skips numbers after a tie (1, 2, 2, 4) |
| `DENSE_RANK()` | rank without skipped numbers (1, 2, 2, 3) |
| `SUM/AVG/MIN/MAX/COUNT() OVER` | total, average, etc. per group, but rows stay intact |
| `LAG(x, n, default)`, `LEAD(...)` | get the value from the previous / next row |
| `FIRST_VALUE`, `LAST_VALUE`, `NTH_VALUE` | get the value at the first / last / n-th position in the frame |
| `NTILE(n)` | split the rows into n groups of roughly equal size |
| `PERCENT_RANK()`, `CUME_DIST()` | the row's relative position, as a number from 0 to 1 |

## Common patterns

The four examples below are needs that come up often in applications:

- **Running total**: a total that keeps adding up, e.g. how much a user has spent from their first order up to this one.
- **Difference from the previous row**: e.g. how much this payment differs from the previous one.
- **Percentage per status**: e.g. 70% of payments succeeded, 30% failed.
- **Item contribution**: what percentage one item makes up of its order total.

```sql
-- running total per user (add id so rows with the same time don't jump)
SELECT id, user_id, ordered_at, total_amount,
       SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at, id) AS running_total
FROM orders WHERE status = 'PAID';

-- difference from the previous payment at the same merchant
SELECT id, merchant_id, amount,
       amount - LAG(amount) OVER (PARTITION BY merchant_id ORDER BY created_at) AS diff_prev
FROM payments;

-- percentage per status (window on top of GROUP BY)
SELECT status, COUNT(*) AS total,
       round(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM payments
GROUP BY status;

-- each item's contribution to the order total
SELECT order_id, product_id, quantity * price_at_purchase AS subtotal,
       round(quantity * price_at_purchase * 100.0
             / SUM(quantity * price_at_purchase) OVER (PARTITION BY order_id), 2) AS pct
FROM order_details;
```

**Why `* 100.0` and not `* 100`?** `COUNT(*)` returns a `bigint` (a whole number). In PostgreSQL, a whole number divided by a whole number gives a whole number, and the decimal part is dropped. So `3 / 10` gives `0`, not `0.3`.

In the percentage example above, the divisor is `SUM(...)`, which is `numeric` (a decimal number), so it is actually already safe. But make it a habit to multiply by `100.0` first. That way the result is a decimal in every case.

## Top-N per group

The problem: we want "the 2 most expensive products **in each category**", not the 2 most expensive products overall. A plain `LIMIT 2` can't do that, because it applies to the whole result.

PostgreSQL has three ways:

```sql
-- 1. ROW_NUMBER + CTE (same as MySQL)
WITH ranked AS (
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC) AS rn
    FROM products p
)
SELECT * FROM ranked WHERE rn <= 2;   -- keep the top 2 per category

-- 2. DISTINCT ON (top-1 only)
SELECT DISTINCT ON (category_id) * FROM products ORDER BY category_id, price DESC;

-- 3. LATERAL + LIMIT (fast if there is an index on (category_id, price DESC))
SELECT c.name, top.*
FROM categories c
CROSS JOIN LATERAL (   -- run this subquery for every category
    SELECT name, price FROM products p
    WHERE p.category_id = c.id ORDER BY price DESC LIMIT 2
) top;
```

| Way | When to use it |
| --- | --- |
| `ROW_NUMBER` + CTE | the general way, exactly like MySQL, works for any N |
| `DISTINCT ON` | you only need **1** row per group (e.g. the most expensive product per category). Shortest to write |
| `LATERAL` + `LIMIT` | big data with an index on `(category_id, price DESC)`. For each category, PostgreSQL only has to read the top 2 rows from the index |

## `FILTER` in a window

`FILTER (WHERE ...)` means "only count rows that match this condition". MySQL doesn't have it. The example below shows every payment, plus how many `failed` payments its merchant has:

```sql
-- each payment + the number of failed payments at the same merchant
SELECT id, merchant_id, status, amount,
       COUNT(*) FILTER (WHERE status = 'failed') OVER (PARTITION BY merchant_id) AS merchant_failed_count
FROM payments;
```

## Frames

A **frame** is the "window" of rows used to calculate the value for the current row. For example "the 6 days before up to today" for a 7-day moving average.

You write frames the same way as in MySQL:

- `ROWS`: based on the **number of rows** (e.g. the 6 rows before).
- `RANGE`: based on the **value** of the ordering column, including `RANGE` with a time distance (`INTERVAL`).

What PostgreSQL has and **MySQL does not**:

- `GROUPS`: based on **groups of equal values**. Rows with the same value count as one step.
- `EXCLUDE`: leaves certain rows out of the frame, such as the current row itself.

Examples of `RANGE`, `GROUPS`, and `EXCLUDE`:

```sql
-- 7-day moving average based on the date VALUE (not the number of rows), good when some days are missing
SELECT d, revenue,
       AVG(revenue) OVER (ORDER BY d RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW) AS ma7
FROM daily_revenue;

-- GROUPS: count by groups of equal values
SUM(x) OVER (ORDER BY score GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW)

-- EXCLUDE: exclude the current row from the frame
AVG(price) OVER (PARTITION BY category_id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
                 EXCLUDE CURRENT ROW) AS avg_other_products
```

Why is `RANGE` a better fit in the first example? Say the 3rd of the month has no data. `ROWS BETWEEN 6 PRECEDING` takes the 6 **rows** before, so the window stretches back to older dates. `RANGE BETWEEN INTERVAL '6 days' PRECEDING` still takes the 6 **days** before, no matter how many rows that is.

Notes:

- `RANGE` with an `INTERVAL` distance needs PostgreSQL 11 or later. Very useful for time series data (data per date/hour).
- `LAST_VALUE` still needs a frame that reaches `UNBOUNDED FOLLOWING` (the last row of the group), same as in MySQL. Otherwise the frame only goes up to the current row, so the result is usually just the current row's own value.

## Window functions cannot be used in `WHERE`

Window functions are calculated **after** `WHERE` has filtered the rows. So you can't write `WHERE rn <= 2` in the same query.

The fix is the same as in MySQL: wrap the query in a CTE or subquery first, then filter in the outer query (like the `ROW_NUMBER` + CTE example above). PostgreSQL also does not allow window functions in `GROUP BY` or `HAVING`.
