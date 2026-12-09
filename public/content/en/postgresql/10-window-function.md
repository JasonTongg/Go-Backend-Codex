A **window function** calculates something from a group of rows, but **without merging those rows**. Compare it with `GROUP BY`: `GROUP BY` turns 10 product rows into 1 row per category. A window function still returns 10 rows, and each row gets an extra column, such as "average price in its category" or "rank in its category".

The good news: in PostgreSQL (available since version 8.4), you write them **the same way** as in MySQL 8, with `OVER (PARTITION BY ... ORDER BY ... frame)`. Every example in the MySQL window function chapter works here too. This chapter sums them up, then covers the extra features that only PostgreSQL has.

## Window functions from zero: a student example

This part explains window functions slowly, with a very small data set: 5 students in 2 classes. Once this part makes sense, the rest of the chapter is much easier to read.

### Sample data

```sql
-- a small practice table: 5 students, 2 classes
CREATE TABLE students (
    id        INT PRIMARY KEY,   -- unique student number
    name      VARCHAR(50),       -- student name
    classroom CHAR(1),           -- class A or B
    score     INT                -- exam score
);

-- fill in the sample data
INSERT INTO students (id, name, classroom, score) VALUES
    (1, 'Andi', 'A', 80),
    (2, 'Budi', 'A', 60),
    (3, 'Caca', 'A', 70),
    (4, 'Dodi', 'B', 90),
    (5, 'Eka',  'B', 50);
```

| name | classroom | score |
| --- | --- | --- |
| Andi | A | 80 |
| Budi | A | 60 |
| Caca | A | 70 |
| Dodi | B | 90 |
| Eka | B | 50 |

### Boxes vs stickers: how it differs from `GROUP BY`

**`GROUP BY` = put the students into one box per class.** Only the box label and its total get reported. The students themselves are no longer visible.

```sql
-- total score per class: 5 rows squeezed into 2
SELECT classroom, SUM(score) AS total
FROM students
GROUP BY classroom;
```

| classroom | total |
| --- | --- |
| A | 210 |
| B | 140 |

5 rows become 2, and the names are gone. You also can't write `SELECT name` in this query, because one box holds many names and the database doesn't know which one to show.

**A window function = the students stay standing in line, and each one gets a sticker with a number on it.**

```sql
-- the class total, stuck onto every student: still 5 rows
SELECT name, classroom, score,
       SUM(score) OVER (PARTITION BY classroom) AS class_total
FROM students
ORDER BY classroom, name;   -- display order only, to make it easy to read
```

| name | classroom | score | class_total (sticker) |
| --- | --- | --- | --- |
| Andi | A | 80 | 210 |
| Budi | A | 60 | 210 |
| Caca | A | 70 | 210 |
| Dodi | B | 90 | 140 |
| Eka | B | 50 | 140 |

Still 5 rows, the names are still there, and there is just one extra column.

| | `GROUP BY` | Window function |
| --- | --- | --- |
| Number of rows | shrinks (1 per group) | stays the same |
| Detail columns (name) | gone | still there |
| The calculated value | becomes its own row | is stuck onto every row |

### Two switches inside `OVER (...)`

Inside `OVER (...)` there are two switches you can turn on or leave off:

- **`PARTITION BY` = split into teams.** It means: "which of my friends are counted with me?" Without it, all rows are one big team.
- **`ORDER BY` = make each team stand in line, like a queue.** It means: "what is my place in the line?"

Two switches give 4 combinations. What each one does depends on the kind of function: a calculation, a ranking, or `LAG`/`LEAD`.

### With calculations (`SUM`, `AVG`, `COUNT`, `MIN`, `MAX`)

There are only two rules:

- **Without `ORDER BY`**: calculate over **the whole team**. Every team member gets the **same** number.
- **With `ORDER BY`**: calculate **from the front of the line up to me**. The number **keeps growing** (a running total).

```sql
-- a) one big team, no line: the sum of all scores
SELECT name, score, SUM(score) OVER () AS result
FROM students;

-- b) split per class, no line: the sum of my classmates' scores
SELECT name, classroom, score, SUM(score) OVER (PARTITION BY classroom) AS result
FROM students;

-- c) one big team, lined up from the lowest score: the sum from the front up to me
SELECT name, score, SUM(score) OVER (ORDER BY score) AS result
FROM students;

-- d) per class, each class in its own line: the sum from my class's front up to me
SELECT name, classroom, score, SUM(score) OVER (PARTITION BY classroom ORDER BY score) AS result
FROM students;
```

**a) `OVER ()`**: "the sum of everyone's score". Every row gets 350.

| name | score | result |
| --- | --- | --- |
| Andi | 80 | 350 |
| Budi | 60 | 350 |
| Caca | 70 | 350 |
| Dodi | 90 | 350 |
| Eka | 50 | 350 |

**b) `OVER (PARTITION BY classroom)`**: "the sum of my classmates' scores".

| name | classroom | score | result |
| --- | --- | --- | --- |
| Andi | A | 80 | 210 |
| Budi | A | 60 | 210 |
| Caca | A | 70 | 210 |
| Dodi | B | 90 | 140 |
| Eka | B | 50 | 140 |

**c) `OVER (ORDER BY score)`**: "the sum from the front of the line up to me".

| place in line | name | score | result |
| --- | --- | --- | --- |
| 1 | Eka | 50 | 50 |
| 2 | Budi | 60 | 50 + 60 = 110 |
| 3 | Caca | 70 | 110 + 70 = 180 |
| 4 | Andi | 80 | 180 + 80 = 260 |
| 5 | Dodi | 90 | 260 + 90 = 350 |

**d) `OVER (PARTITION BY classroom ORDER BY score)`**: like (c), but each class has its own line and starts from zero again.

| classroom | place in line | name | score | result |
| --- | --- | --- | --- | --- |
| A | 1 | Budi | 60 | 60 |
| A | 2 | Caca | 70 | 60 + 70 = 130 |
| A | 3 | Andi | 80 | 130 + 80 = 210 |
| B | 1 | Eka | 50 | 50 (starts from zero again) |
| B | 2 | Dodi | 90 | 50 + 90 = 140 |

The last person in each team always gets the team total (210 and 140), the same as in (b).

When to use them in an app:

- **(b)** for a group total or average on every row, e.g. "this merchant's total" next to every transaction.
- **(c) and (d)** for running totals, e.g. a balance that grows by date, for each user.

### With rankings (`ROW_NUMBER`, `RANK`, `DENSE_RANK`)

A ranking hands out places in line. **Without `ORDER BY` there is no line, so the numbers mean nothing.** For rankings, `ORDER BY` is practically required.

```sql
-- a) my place in the whole school (lined up from the highest score)
SELECT name, score, ROW_NUMBER() OVER (ORDER BY score DESC) AS place
FROM students;

-- b) my place in my class: numbering starts from 1 again in each class
SELECT name, classroom, score, ROW_NUMBER() OVER (PARTITION BY classroom ORDER BY score DESC) AS class_place
FROM students;

-- c) no ORDER BY: useless for ranking
SELECT name, ROW_NUMBER() OVER () AS random_number,   -- numbers 1-5, but who gets which is random
       RANK() OVER () AS all_one                       -- everyone gets 1, because there is no line
FROM students;
```

**a) `ROW_NUMBER() OVER (ORDER BY score DESC)`**: "what place am I in the whole school?"

| name | score | place |
| --- | --- | --- |
| Dodi | 90 | 1 |
| Andi | 80 | 2 |
| Caca | 70 | 3 |
| Budi | 60 | 4 |
| Eka | 50 | 5 |

**b) `ROW_NUMBER() OVER (PARTITION BY classroom ORDER BY score DESC)`**: "what place am I in my class?"

| name | classroom | score | class_place |
| --- | --- | --- | --- |
| Andi | A | 80 | 1 |
| Caca | A | 70 | 2 |
| Budi | A | 60 | 3 |
| Dodi | B | 90 | 1 |
| Eka | B | 50 | 2 |

**c) Without `ORDER BY`**: `ROW_NUMBER()` still hands out 1, 2, 3 and so on, but in random order. `RANK()` and `DENSE_RANK()` give everyone 1. The same is true even with `PARTITION BY`.

How `ROW_NUMBER`, `RANK`, and `DENSE_RANK` differ when values tie is covered further down in this chapter. An example from an app: "the 3 most expensive products in **each** category" uses form (b), then keeps the rows numbered ≤ 3.

### With `LAG` and `LEAD`: look at the person in front of or behind me

- `LAG(score)` = the score of the person **right in front of me** in the line.
- `LEAD(score)` = the score of the person **right behind me** in the line.

Both also need `ORDER BY`, because without a line there is no "front" or "behind". `PARTITION BY` keeps you from peeking into another team.

```sql
-- the score of the classmate right above me (lined up from the highest score)
SELECT name, classroom, score,
       LAG(score) OVER (PARTITION BY classroom ORDER BY score DESC) AS score_in_front
FROM students;
```

| name | classroom | score | score_in_front |
| --- | --- | --- | --- |
| Andi | A | 80 | NULL (at the front, nobody ahead) |
| Caca | A | 70 | 80 |
| Budi | A | 60 | 70 |
| Dodi | B | 90 | NULL (new class, starts again) |
| Eka | B | 50 | 90 |

An example from an app: "are today's sales up or down compared with yesterday?" is written `sales - LAG(sales) OVER (ORDER BY day)`.

### Cheat sheet

| What you set | Calculations (`SUM`, `AVG`, ...) | Rankings (`ROW_NUMBER`, `RANK`, ...) | `LAG` / `LEAD` |
| --- | --- | --- | --- |
| nothing: `OVER ()` | total of everything, same on every row | useless (random / all 1) | useless |
| `PARTITION BY` only | total per team, same for every member | useless | useless |
| `ORDER BY` only | running total over everyone | place in the whole data set | neighbour in the whole data set |
| `PARTITION BY` + `ORDER BY` | running total per team | place within the team | neighbour within the team |

The phrases to remember:

- **`PARTITION BY`** = who is on my team.
- **`ORDER BY`** = my place in the line.
- **Calculation + `ORDER BY`** = count from the front up to me.

Two things to keep in mind:

- **Ties in `ORDER BY`.** A running total counts rows with exactly the same value together. For example, if two students both score 70, both immediately get a total that already includes both of them. To go strictly one by one, add a unique column: `ORDER BY score, id`.
- **Not allowed in `WHERE`.** Window functions are calculated after `WHERE`. For "only the number 1", wrap the query in a subquery or CTE first, then filter `WHERE place = 1` outside. There is an example in the Top-N part.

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
