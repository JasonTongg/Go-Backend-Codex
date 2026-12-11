An **aggregate function** sums up many rows into one value, for example `COUNT` (number of rows) or `SUM` (total). `GROUP BY` makes that summary per group, for example total sales per merchant.

It works the same as in MySQL. The main differences:

- PostgreSQL has **`FILTER`** for counting with a condition (for example "count only the successful ones").
- There are `string_agg` and `array_agg` for combining many values.
- The `GROUP BY` rule is **always strict** and cannot be turned off.

## Aggregate functions

The most commonly used aggregate functions, all computed over the `payments` table:

```sql
-- count rows and get the total, average, smallest and largest payment
SELECT COUNT(*), COUNT(phone), COUNT(DISTINCT customer_id),
       SUM(amount), AVG(amount), MIN(amount), MAX(amount)
FROM payments;

-- boolean, combining, JSON, median and mode aggregates
SELECT bool_and(amount > 0)              AS all_positive,   -- true if ALL amounts are > 0
       bool_or(status = 'failed')        AS any_failed,     -- true if ANY payment failed
       string_agg(status::text, ', ')    AS status_list,    -- join texts with a comma
       array_agg(amount)                 AS amount_list,    -- collect amounts into an array
       jsonb_agg(id)                     AS id_list,        -- collect ids into a JSON array
       jsonb_object_agg(id, status)      AS status_by_id,   -- JSON object {"id": "status"}
       percentile_cont(0.5) WITHIN GROUP (ORDER BY amount) AS median_amount,  -- middle value
       mode() WITHIN GROUP (ORDER BY status)              AS top_status      -- most common
FROM payments;
```

| Function | Notes |
| --- | --- |
| `COUNT(*)` vs `COUNT(column)` | same as MySQL: `COUNT(*)` counts every row, `COUNT(column)` does not count NULLs |
| `SUM(int)` | the result is `bigint`. `SUM(bigint)` and `SUM(numeric)` give `numeric` |
| `AVG(int)` | the result is `numeric` with many decimal places, so wrap it in `round(..., 2)` |
| `bool_and(x)`, `bool_or(x)` | are **all** true / is **any** true |
| `string_agg(text, sep)` | joins many texts into one (MySQL: `GROUP_CONCAT`) |
| `array_agg(x)` | collects many values into one array |
| `jsonb_agg(x)`, `jsonb_object_agg(k, v)` | collects into JSON |
| `percentile_cont(0.5) WITHIN GROUP (ORDER BY x)` | median (the middle value) |
| `mode() WITHIN GROUP (ORDER BY x)` | the value that appears most often |

### `COUNT(DISTINCT ...)`: count only the different values

Imagine a guest book at a shop. Today it has 5 signatures, but Budi came 3 times. If someone asks "how many **visits** were there?", the answer is 5. If they ask "how many **people** came?", Budi is counted only once.

`DISTINCT` inside `COUNT` means: **remove the duplicate values first, then count**. So `COUNT(DISTINCT customer_id)` answers "how many different customers are there", not "how many payments are there".

**Data:**

`payments`

| id | customer_id | amount |
| --- | --- | --- |
| 1 | 1 | 50000 |
| 2 | 2 | 30000 |
| 3 | 1 | 50000 |
| 4 | 1 | 40000 |
| 5 | NULL | 10000 |

```sql
SELECT COUNT(*)                    AS payment_count,
       COUNT(customer_id)          AS payments_with_customer,
       COUNT(DISTINCT customer_id) AS customer_count
FROM payments;
```

**Result:**

| payment_count | payments_with_customer | customer_count |
| --- | --- | --- |
| 5 | 4 | 2 |

- `COUNT(*)` counts every row, so the result is 5.
- `COUNT(customer_id)` skips the row whose `customer_id` is NULL (id 5), then counts the values 1, 2, 1, 1. Customer 1 is counted three times, so the result is 4.
- `COUNT(DISTINCT customer_id)` removes the duplicates first, leaving 1 and 2, then counts them. NULL is not counted either. The result is 2.

You can also count per group. For example `SELECT merchant_id, COUNT(DISTINCT customer_id) FROM payments GROUP BY merchant_id` answers "how many customers does each merchant have".

**Be careful with `SUM(DISTINCT ...)`.** `DISTINCT` also works inside `SUM` and `AVG`, but there it is almost always wrong. With the data above, `SUM(amount)` = 180000, while `SUM(DISTINCT amount)` = 130000, because id 1 and id 3 both happen to be 50000 and one of them is dropped. Yet they are two different payments. Use `DISTINCT` only inside `COUNT`, to count "how many different ones there are".

## `GROUP BY` and `HAVING`

`GROUP BY` groups the rows, then the aggregate functions are computed per group. `HAVING` filters the groups **after** they are computed (while `WHERE` filters rows **before** they are grouped).

Example: total successful payments per merchant, only those with a total above 3000.

```sql
-- total successful payments per merchant, only totals above 3000
SELECT m.id, m.name, SUM(p.amount) AS total
FROM merchants m
JOIN payments p ON p.merchant_id = m.id   -- pair each payment with its merchant
WHERE p.status = 'success'                -- drop unsuccessful payments first
GROUP BY m.id                      -- m.name is allowed because m.id is the primary key
HAVING SUM(p.amount) > 3000;       -- the alias "total" can NOT be used in HAVING
```

Rules to remember:

- **Every column in `SELECT` must be in `GROUP BY`, or wrapped in an aggregate function.**
  - In MySQL, this rule (`ONLY_FULL_GROUP_BY`) can be turned off.
  - In PostgreSQL, this rule **always applies** and cannot be turned off.
- **Exception:** if the table's primary key is in `GROUP BY`, the other columns of that table may be in `SELECT`. In the example, `m.name` is allowed because `m.id` is the primary key. One `id` always has one `name`, so there is no doubt.
- **`GROUP BY 1, 2`** means group by the 1st and 2nd columns in `SELECT`. Handy for quick queries.
- **In `HAVING`, write the expression again** (`SUM(p.amount)`). An alias like `total` is not recognised there.

## `FILTER`: conditional aggregation

A common problem: in one query, we want to count several things at once. For example per merchant: the number of all payments, the number of successful ones, the number of failed ones, and the total amount of successful ones.

- **In MySQL**, you do it with `CASE` inside the aggregate, for example `SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)`. Long and hard to read.
- **In PostgreSQL**, there is `FILTER (WHERE ...)`. It is a standard SQL feature that MySQL does not have, and it is much tidier.

```sql
-- per merchant: all payments, successful ones, failed ones, successful amount
SELECT
    m.id, m.name,
    COUNT(p.id)                                          AS total,
    COUNT(*) FILTER (WHERE p.status = 'success')         AS success_count,
    COUNT(*) FILTER (WHERE p.status = 'failed')          AS failed_count,
    COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_amount
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchants with no payments still show up
GROUP BY m.id, m.name;
```

How to read it: `COUNT(*) FILTER (WHERE p.status = 'success')` means "count rows, but **only** those whose status is `success`".

`FILTER (WHERE ...)` can be added to any aggregate: `COUNT`, `SUM`, `AVG`, `string_agg`, `array_agg`. It also works on aggregates used as a window, for example `SUM(...) FILTER (WHERE ...) OVER (...)`. But pure window functions like `row_number()` or `lag()` do **not** accept `FILTER`.

### The MySQL trick `SUM(status = 'success')` does not work

In MySQL, people often write `SUM(status = 'success')` to count successful rows. It works because in MySQL a comparison gives the number 1 or 0.

In PostgreSQL, a comparison gives a `boolean` (true/false), not a number. So `SUM` cannot add it up:

```sql
SUM(status = 'success')                 -- ERROR: function sum(boolean) does not exist
SUM((status = 'success')::int)          -- works: true/false is turned into 1/0 first
COUNT(*) FILTER (WHERE status = 'success')   -- clearest: count only successful rows
AVG((status = 'success')::int)          -- success ratio 0–1
```

- Option 1: turn the boolean into a number with `::int` (true = 1, false = 0).
- Option 2 (the clearest): use `FILTER`.
- `AVG((status = 'success')::int)` gives the success ratio between 0 and 1. For example 0.75 means 75% succeeded.

**Safe with `LEFT JOIN`:** a merchant with no payments still shows up with a row full of NULLs. That NULL row does not match the `WHERE` condition in the filter, so `COUNT(*) FILTER (...)` for that merchant is 0, not 1.

## `string_agg` and `array_agg`

Used to combine many values from one group into one. Example: for each order, show the list of its product names in one row.

```sql
-- for each order, join its product names and ids into one row
SELECT o.id,
       string_agg(p.name, ', ' ORDER BY p.name)  AS product_names,
       array_agg(p.id ORDER BY p.id)            AS product_ids
FROM orders o
JOIN order_details od ON od.order_id = o.id   -- get the items of each order
JOIN products p ON p.id = od.product_id       -- get the product name of each item
GROUP BY o.id;
-- 1 | Keyboard Mechanical, Mouse Wireless | {1,2}
```

- `string_agg(p.name, ', ' ORDER BY p.name)`: join the product names with a comma separator, sorted by name.
- `array_agg(p.id ORDER BY p.id)`: collect the product ids into the array `{1,2}`.

Differences from MySQL's `GROUP_CONCAT`:

- **No length limit.** In MySQL, the `GROUP_CONCAT` result is cut off when it exceeds `group_concat_max_len`.
- **The argument must be `text`.** To join numbers, cast them first: `string_agg(id::text, ',')`.

How the query above works, step by step:

**1. The JOIN gives one row per item.** One order can have several items, so the same order id shows up several times:

| o.id | p.name |
| --- | --- |
| 1 | Mouse Wireless |
| 1 | Keyboard Mechanical |
| 2 | Mouse Wireless |

**2. `GROUP BY o.id` groups the rows per order.** Order 1 has a group of 2 rows, order 2 a group of 1 row. The final result has one row per group.

**3. `string_agg` joins the product names in each group into one piece of text:**

| id | product_names |
| --- | --- |
| 1 | Keyboard Mechanical, Mouse Wireless |
| 2 | Mouse Wireless |

What each part inside `string_agg(...)` does:

| Part | What it is for |
| --- | --- |
| `p.name` | the value being joined (must be text) |
| `', '` | what goes between the values. **Required**: `string_agg(p.name)` without a separator is an error, because the function takes two arguments |
| `ORDER BY p.name` | the order of the values inside the text (A-Z here, so Keyboard comes before Mouse). Written inside the parentheses, with no comma before it. It is not the order of the result rows |

Without `string_agg` you would have to choose: several rows per order (one per item), or only one product name per order. `string_agg` gives one row per order **and** all of its product names. That suits list screens, such as a "Products" column on an order history page.

Other common variations:

```sql
-- no ORDER BY: the order of the names inside the text is not guaranteed
SELECT o.id, string_agg(p.name, ', ') AS product_names
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- DISTINCT: the same name is written only once
SELECT o.id, string_agg(DISTINCT p.name, ', ' ORDER BY p.name) AS product_names
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- no GROUP BY: all rows form one group, so the result is a single piece of text
SELECT string_agg(name, ', ' ORDER BY name) AS all_products FROM products;
```

## `COALESCE` for empty results

Same as MySQL: `SUM` over zero rows gives NULL, not 0. For example a category that has no products at all. Wrap it in `COALESCE(..., 0)` so the result is 0:

```sql
-- product count and total stock per category, 0 if it has no products
SELECT c.name, COUNT(p.id) AS product_count, COALESCE(SUM(p.stock), 0) AS total_stock
FROM categories c
LEFT JOIN products p ON p.category_id = c.id   -- categories with no products still show up
GROUP BY c.id, c.name;
```

`COUNT(p.id)` does not need `COALESCE`, because `COUNT` already gives 0 when there is no data.

## `ROLLUP`, `CUBE`, `GROUPING SETS` (advanced, fine to skip for now)

These are for reports that need **subtotals and a total** in one query, like an Excel table with a "Total" row at the bottom.

```sql
-- subtotal per merchant + grand total (MySQL: WITH ROLLUP)
SELECT merchant_id, status, SUM(amount)
FROM payments
GROUP BY ROLLUP (merchant_id, status);

-- all subtotal combinations
GROUP BY CUBE (merchant_id, status);

-- choose the combinations you want in one query
GROUP BY GROUPING SETS ((merchant_id), (status), ());
```

- **`ROLLUP (merchant_id, status)`**: totals per merchant per status, then a subtotal per merchant, then a grand total. In MySQL it is called `WITH ROLLUP`.
- **`CUBE (merchant_id, status)`**: every combination of subtotals: per merchant, per status, per both, and the grand total.
- **`GROUPING SETS (...)`**: choose the combinations you want yourself. The example above: a subtotal per merchant, a subtotal per status, and the grand total (`()`).

In a subtotal row, the column being "summed over" holds NULL. To give it a clear label, use `GROUPING(column)`. It is 1 when that row is a subtotal row for that column:

```sql
-- total per merchant, then label the grand total row 'TOTAL'
SELECT CASE WHEN GROUPING(merchant_id) = 1 THEN 'TOTAL' ELSE merchant_id::text END AS merchant,
       SUM(amount)
FROM payments
GROUP BY ROLLUP (merchant_id);
```

As a result, the grand total row is labelled `TOTAL` instead of NULL.
