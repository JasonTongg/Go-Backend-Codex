A **window function** calculates something from a group of rows, but **without merging those rows**. Compare it with `GROUP BY`: `GROUP BY` turns 10 product rows into 1 row per category. A window function still returns 10 rows, and each row gets an extra column, such as "average price in its category" or "rank in its category".

The good news: in PostgreSQL (available since version 8.4), you write them **the same way** as in MySQL 8, with `OVER (PARTITION BY ... ORDER BY ... frame)`. Every example in the MySQL window function chapter works here too. This chapter sums them up, then covers the extra features that only PostgreSQL has.

The PostgreSQL-only features related to this chapter, namely `FILTER` in a window, are covered in chapter 16 (PostgreSQL-Only Features).

## Window functions from zero: a student example

Same as in MySQL. Read it in [MySQL chapter 10, Window Functions](#mysql--window-function), section *Window functions from zero: a student example*.

## Syntax summary

Same as in MySQL. Read it in [MySQL chapter 10, Window Functions](#mysql--window-function), section *General form*. Ranking functions, `LAG`/`LEAD`, the other window functions, and named windows are in the same chapter.

## Common patterns

The basics are the same as in MySQL. Read it in [MySQL chapter 10, Window Functions](#mysql--window-function), sections *Running total*, *Percentage of the total* and *`LAG` and `LEAD`: previous and next rows*.

What is different in PostgreSQL:

- **A whole number divided by a whole number gives a whole number.** The decimal part is dropped. So `3 / 10` gives `0`, not `0.3`.
- **`COUNT(*)` returns a `bigint`** (a whole number). So dividing with `COUNT(*)` can hit the problem above.
- **Multiply by `100.0` first, not `* 100`.** In the example below, the divisor `SUM(COUNT(*))` is `numeric` (a decimal number), so it is actually already safe. But make this a habit, so the result is a decimal in every case.

```sql
-- percentage per status (window on top of GROUP BY)
SELECT status, COUNT(*) AS total,
       round(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM payments
GROUP BY status;
```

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

Same as in MySQL. Read it in [MySQL chapter 10, Window Functions](#mysql--window-function), section *General form*. See the note there: a window function cannot go in `WHERE`, so wrap it in a subquery or CTE first.
