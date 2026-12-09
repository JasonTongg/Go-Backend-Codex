A **window function** calculates something from a group of rows (for example an average or a total) **without collapsing the rows**. Every row still appears, with one extra column holding the result. It is available since **MySQL 8.0**.

For example: we want to see **every product**, and next to each product the average price of its category. `GROUP BY` cannot do this, because `GROUP BY` squeezes many rows into one row per group.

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

```text
GROUP BY                         window function
category_id | AVG(price)         id | name   | category_id | price | avg_category_price
1           | 15000              1  | Pencil | 1           | 10000 | 15000
2           | 50000              2  | Pen    | 1           | 20000 | 15000
                                 3  | Bag    | 2           | 50000 | 50000
```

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

### How `PARTITION BY` works

`PARTITION BY` answers the question: "which rows is this number calculated from?" Here is an example with the three products from the table above:

```sql
-- without PARTITION BY: all products count as one group
SELECT name, category_id, price,
       -- average price of all products
       AVG(price) OVER () AS avg_all,
       -- price rank among all products
       RANK() OVER (ORDER BY price DESC) AS rank_all
FROM products;

-- with PARTITION BY: calculated separately for each category
SELECT name, category_id, price,
       -- average price within that product's category only
       AVG(price) OVER (PARTITION BY category_id) AS avg_category,
       -- price rank within its category, starting from 1 again per category
       RANK() OVER (PARTITION BY category_id ORDER BY price DESC) AS rank_category
FROM products;
```

The results of both queries, side by side:

| name | category_id | price | avg_all | rank_all | avg_category | rank_category |
| --- | --- | --- | --- | --- | --- | --- |
| Pensil | 1 | 10000 | 26666.67 | 3 | 15000 | 2 |
| Pulpen | 1 | 20000 | 26666.67 | 2 | 15000 | 1 |
| Tas | 2 | 50000 | 26666.67 | 1 | 50000 | 1 |

What MySQL does for `PARTITION BY category_id`:

1. **Split the rows into groups** by `category_id`. Group 1 holds Pensil and Pulpen, group 2 holds Tas.
2. **Calculate inside each group only.** The average of group 1 = (10000 + 20000) / 2 = 15000. The average of group 2 = 50000. The rank is also per group, so Pulpen is number 1 in category 1, and Tas is number 1 in category 2.
3. **Put the result on every row** of that group. There are still 3 rows; nothing is merged.

Without `PARTITION BY`, all three products are calculated together. The average becomes 80000 / 3 ≈ 26666.67, and the ranks run from 1 to 3 across all products.

How it differs from `GROUP BY`:

| | `GROUP BY category_id` | `PARTITION BY category_id` |
| --- | --- | --- |
| Number of result rows | one per category (2 rows) | still one per product (3 rows) |
| Product columns (`name`, `price`) | gone | still there |
| Good for | a summary per group | the detail of each row + its group's number |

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

```text
ordered_at | total_amount | user_running_total
1 Jan      | 100          | 100
5 Jan      | 50           | 150
9 Jan      | 30           | 180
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
