A **window function** calculates something from a group of rows (for example an average or a total) **without collapsing the rows**. Every row still appears, with one extra column holding the result. It is available since **MySQL 8.0**.

For example: we want to see **every product**, and next to each product the average price of its category. `GROUP BY` cannot do this, because `GROUP BY` squeezes many rows into one row per group.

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

### Syntax summary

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

## `GROUP BY` vs window function

The two queries below compute the same average price in two different ways:

```sql
-- GROUP BY: one row per category
SELECT category_id, AVG(price) FROM products GROUP BY category_id;

-- window: all products still shown, plus their category average
SELECT id, name, category_id, price,
       AVG(price) OVER (PARTITION BY category_id) AS avg_category_price
FROM products;
```

The difference shows in the result:

Result of `GROUP BY` (rows are merged, one row per category):

| category_id | `AVG(price)` |
| --- | --- |
| 1 | 15000 |
| 2 | 50000 |

Result of the window function (every row stays, with the average attached to each one):

| id | name | category_id | price | avg_category_price |
| --- | --- | --- | --- | --- |
| 1 | Pencil | 1 | 10000 | 15000 |
| 2 | Pen | 1 | 20000 | 15000 |
| 3 | Bag | 2 | 50000 | 50000 |

- `GROUP BY`: one row per category. The product details are gone.
- Window function: every product is still shown, plus a column with its category average.

## General form

A window function is always written with `OVER (...)`. What goes inside `OVER` decides which rows take part in the calculation.

```sql
function() OVER (                 -- the window function, e.g. SUM() or RANK()
    PARTITION BY group_column     -- optional: compute separately per group
    ORDER BY order_column         -- optional: order inside the group
    ROWS BETWEEN ... AND ...      -- optional: row range (frame)
)
```

The three parts inside `OVER`, all optional:

- **`PARTITION BY`**: splits rows into groups. The calculation is done separately for each group. Like `GROUP BY`, but the rows are not merged.
- **`ORDER BY`**: the order of rows inside each group. Important for rankings and running totals.
- **`ROWS BETWEEN ...`**: called the **frame**, the range of rows included in the calculation (for example "this row and the 2 rows before it"). Covered in the Frame section below.

Notes:

- Without `PARTITION BY`, the whole query result is treated as one group.
- An empty `OVER ()` means the whole result, with no ordering.
- Window functions are computed **after** `WHERE`, `GROUP BY`, and `HAVING`. Because of that, a window function **cannot be used in `WHERE`**. To filter on its result, first wrap the query in a CTE or derived table (a subquery in `FROM`), then filter outside. There is an example in the Top-N section below.

## Ranking: `ROW_NUMBER`, `RANK`, `DENSE_RANK`

All three give each row a position number (a rank). The difference is how they handle **equal values** (ties).

```sql
-- rank payments from the largest amount, three ways
SELECT id, amount,
       ROW_NUMBER() OVER (ORDER BY amount DESC) AS row_num,    -- always 1, 2, 3, 4
       RANK()       OVER (ORDER BY amount DESC) AS rnk,        -- ties share a number, then skip
       DENSE_RANK() OVER (ORDER BY amount DESC) AS dense_rnk   -- ties share a number, no skip
FROM payments;
```

| amount | `ROW_NUMBER` | `RANK` | `DENSE_RANK` |
| --- | --- | --- | --- |
| 4500 | 1 | 1 | 1 |
| 3000 | 2 | 2 | 2 |
| 3000 | 3 | 2 | 2 |
| 2500 | 4 | **4** | **3** |

| Function | When values are equal | Number after the tie |
| --- | --- | --- |
| `ROW_NUMBER()` | still different numbers (order among ties is arbitrary) | continues |
| `RANK()` | same number | **skips** (1, 2, 2, 4) |
| `DENSE_RANK()` | same number | no skip (1, 2, 2, 3) |

Think of a running race. Two people finish together in 2nd place. With `RANK`, the next person is 4th (because 3 people finished ahead). With `DENSE_RANK`, the next person is 3rd.

Ranking can also be done **per group** with `PARTITION BY`. The numbering starts from 1 again in each group:

```sql
-- price rank within each category
SELECT category_id, name, price,
       RANK() OVER (PARTITION BY category_id ORDER BY price DESC) AS price_rank
FROM products;

-- order sequence for each user (1st order, 2nd order, ...)
SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ordered_at) AS order_number
FROM orders
WHERE status = 'PAID';
```

### Top-N per group

This is a very common pattern, for example "the 2 most expensive products in each category".

It takes two steps:

1. Number the rows in each category (most expensive = 1).
2. Keep the rows numbered 1 and 2.

Because a window function cannot be used in `WHERE`, step 1 is wrapped in a CTE (`WITH ranked AS ...`) first, then step 2 filters the result:

```sql
-- the 2 most expensive products in each category
WITH ranked AS (
    -- step 1: number rows per category, most expensive = 1
    SELECT p.*, ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC) AS rn
    FROM products p
)
SELECT * FROM ranked WHERE rn <= 2;  -- step 2: keep numbers 1 and 2
```

Replace `ROW_NUMBER` with `DENSE_RANK` if all products with the same price must be included. With `ROW_NUMBER`, if 3 products share the top price, only 2 are returned.

## Aggregates as windows

Regular aggregate functions (`SUM`, `AVG`, `MIN`, `MAX`, `COUNT`) can also be used with `OVER`. The result: the group's aggregate value appears on every row, and the rows are not merged.

### Group total on every row

Every payment is still shown, plus the total of all payments for the same merchant:

```sql
-- every payment, plus the total of all its merchant's payments
SELECT p.id, m.name, p.amount,
       SUM(p.amount) OVER (PARTITION BY p.merchant_id) AS merchant_total
FROM payments p
JOIN merchants m ON m.id = p.merchant_id;  -- get the merchant name
```

### Difference from the group average

Example: how far each product's price is from its category average. The average is computed in a subquery first, then subtracted outside:

```sql
-- how far each product's price is from its category average
SELECT *, price - avg_category_price AS difference
FROM (
    -- first put the category average on every row
    SELECT *, AVG(price) OVER (PARTITION BY category_id) AS avg_category_price
    FROM products
) AS p;
```

### Group min and max

The highest and lowest price of the category can also be attached to every product:

```sql
-- the category's highest and lowest price next to every product
SELECT *,
       MAX(price) OVER (PARTITION BY category_id) AS max_category_price,
       MIN(price) OVER (PARTITION BY category_id) AS min_category_price
FROM products;
```

### Running total

A **running total** is a total that keeps growing from row to row, like the balance in a bank book. Example: each user's total spending up to their n-th order.

```sql
-- each user's running spending total, by order date
SELECT id, user_id, ordered_at, total_amount,
       SUM(total_amount) OVER (PARTITION BY user_id ORDER BY ordered_at) AS user_running_total
FROM orders
WHERE status = 'PAID';
```

As soon as there is an `ORDER BY` inside `OVER`, `SUM` becomes cumulative: it adds up from the first row to the current row.

Example result for one user:

| ordered_at | total_amount | user_running_total |
| --- | --- | --- |
| 1 Jan | 100 | 100 |
| 5 Jan | 50 | 150 |
| 9 Jan | 30 | 180 |

```anim
{
  "title": "One user's running total, row by row",
  "layout": "flow",
  "nodes": [
    {"id": "d1", "label": "1 Jan", "sub": "spent 100"},
    {"id": "d2", "label": "5 Jan", "sub": "spent 50"},
    {"id": "d3", "label": "9 Jan", "sub": "spent 30"}
  ],
  "edges": [
    {"from": "d1", "to": "d2"},
    {"from": "d2", "to": "d3"}
  ],
  "steps": [
    {"nodes": ["d1"], "text": "First row: running total = 100."},
    {"nodes": ["d2"], "edges": ["d1>d2"], "token": {"edge": "d1>d2", "label": "100"}, "text": "The second row adds up from the first row to this one: 100 + 50 = 150."},
    {"nodes": ["d3"], "edges": ["d2>d3"], "token": {"edge": "d2>d3", "label": "150"}, "text": "Third row: 150 + 30 = 180, like the balance in a savings book."}
  ]
}
```

> **The running total trap.** With `ORDER BY`, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. That means rows with the **same** `ORDER BY` value (for example two orders in the same second) are treated as one group, so the running total jumps for all of them at once instead of growing one by one. To make it grow row by row, add a unique column to the ordering (`ORDER BY ordered_at, id`) or write the frame explicitly: `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

### Percentage of the total

To answer "what percent of the total is this part", divide the row's value by the group total (from the window), then multiply by 100:

```sql
-- each item's contribution to its order total
SELECT order_id, product_id,
       quantity * price_at_purchase AS subtotal,
       ROUND(quantity * price_at_purchase
             / SUM(quantity * price_at_purchase) OVER (PARTITION BY order_id) * 100, 2) AS contribution_pct
FROM order_details;

-- percentage per status out of all payments (window on top of a GROUP BY result)
SELECT status, COUNT(*) AS total,
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM payments
GROUP BY status;
```

`SUM(COUNT(*)) OVER ()` looks odd, but it is valid. The order is:

1. `GROUP BY status` first computes `COUNT(*)` for each status, for example success = 80, failed = 20.
2. The window `SUM(...) OVER ()` then adds up all those results (80 + 20 = 100) and puts 100 on every row.
3. Each `COUNT(*)` is divided by 100 and multiplied by 100 to get a percentage.

## `LAG` and `LEAD`: previous and next rows

- `LAG` takes a value from the **previous row**.
- `LEAD` takes a value from the **next row**.

They are for comparing a row with the rows near it, for example "how much does this payment differ from the previous payment of the same merchant".

```sql
-- compare each payment with the payments before and after it
SELECT id, merchant_id, amount, created_at,
       LAG(amount)  OVER (PARTITION BY merchant_id ORDER BY created_at) AS previous_amount,
       LEAD(amount) OVER (PARTITION BY merchant_id ORDER BY created_at) AS next_amount,
       amount - LAG(amount) OVER (PARTITION BY merchant_id ORDER BY created_at) AS diff
FROM payments;
```

- `LAG(column, n, default)`: the value `n` rows back (if `n` is not given, it is 1). The first row has no previous row, so it gets NULL, or `default` if given, for example `LAG(amount, 1, 0)` gives 0.
- Good for month-over-month growth, gaps between orders, or detecting status changes.

Example: monthly revenue growth. This month's revenue minus last month's revenue (`LAG`), divided by last month's revenue:

```sql
-- monthly revenue growth in percent
WITH monthly AS (    -- total successful revenue per month
    SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, SUM(amount) AS revenue
    FROM payments WHERE status = 'success'
    GROUP BY month
)
-- (this month - last month) / last month * 100
SELECT month, revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month) * 100, 2) AS growth_pct
FROM monthly;
```

## Other window functions

| Function | Result |
| --- | --- |
| `FIRST_VALUE(x)` | the value of `x` in the first row of the window |
| `LAST_VALUE(x)` | the value in the last row of the **frame**. Needs `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` to really get the last row of the group |
| `NTH_VALUE(x, n)` | the value in the n-th row |
| `NTILE(n)` | splits rows into n equal-sized groups (quartiles: `NTILE(4)`) |
| `PERCENT_RANK()`, `CUME_DIST()` | relative position, a number from 0 to 1 |

Examples of the items in the table above:

```sql
-- first, last, and 2nd payment amount per merchant
SELECT id, merchant_id, amount, created_at,
       FIRST_VALUE(amount) OVER (PARTITION BY merchant_id ORDER BY created_at
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS first_amount,
       LAST_VALUE(amount) OVER (PARTITION BY merchant_id ORDER BY created_at
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS last_amount,
       NTH_VALUE(amount, 2) OVER (PARTITION BY merchant_id ORDER BY created_at
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS second_amount
FROM payments;

-- quartile (1-4) and relative position of amount (0 to 1)
SELECT id, amount,
       NTILE(4)       OVER (ORDER BY amount) AS quartile,
       PERCENT_RANK() OVER (ORDER BY amount) AS pct_rank,
       CUME_DIST()    OVER (ORDER BY amount) AS cume_dist
FROM payments;
```

**The `LAST_VALUE` trap:** with `ORDER BY`, the default frame only goes up to the current row. So without an explicit frame, the "last row" it sees is the row itself, not the last row of the group.

## Frame: row range (advanced)

The **frame** decides which rows are included in the calculation, relative to the current row. The most common example is a **moving average**: the average of this row and a few rows before it. It is often used to see a smoother trend, for example in daily revenue.

```sql
-- 3-row moving average (this row + the 2 before it)
SELECT d, revenue,
       AVG(revenue) OVER (ORDER BY d ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg_3
FROM daily_revenue;

-- other frame bounds
SELECT d, revenue,
       -- running total: from the first row up to this row
       SUM(revenue) OVER (ORDER BY d ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
       -- average of 1 row before, this row, and 1 row after
       AVG(revenue) OVER (ORDER BY d ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) AS centered_avg_3,
       -- remaining total: from this row to the last row
       SUM(revenue) OVER (ORDER BY d ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING) AS remaining_total
FROM daily_revenue;
```

| Bound | Meaning |
| --- | --- |
| `UNBOUNDED PRECEDING` | from the first row of the group |
| `n PRECEDING` | n rows before |
| `CURRENT ROW` | this row |
| `n FOLLOWING` | n rows after |
| `UNBOUNDED FOLLOWING` | up to the last row of the group |

So `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` means "from 2 rows before up to this row", 3 rows in total.

## Named window

When the same `OVER (...)` definition is used many times, write it once in a `WINDOW` clause, give it a name, then use the name:

```sql
-- two rankings that share the same window definition
SELECT id, amount,
       ROW_NUMBER() OVER w AS rn,
       RANK()       OVER w AS rnk
FROM payments
WINDOW w AS (PARTITION BY merchant_id ORDER BY amount DESC);  -- window definition named w
```

The result is the same as writing `OVER (PARTITION BY merchant_id ORDER BY amount DESC)` twice, just tidier.

## Summary

| Need | Use |
| --- | --- |
| row number / rank | `ROW_NUMBER`, `RANK`, `DENSE_RANK` |
| top N in each group | ranking + CTE, then filter `rn <= N` |
| group total or average on every row | `SUM`/`AVG ... OVER (PARTITION BY ...)` |
| running total | `SUM ... OVER (ORDER BY ...)` |
| compare with the previous/next row | `LAG`, `LEAD` |
| moving average | frame `ROWS BETWEEN n PRECEDING AND CURRENT ROW` |
