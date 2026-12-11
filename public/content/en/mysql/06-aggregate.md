**Aggregate functions** summarize many rows into **one value**. For example: how many payments there are, what the total is, what the average is, which is the smallest and the largest.

With `GROUP BY`, that summary is calculated **per group**. For example not "the total of all payments", but "the total payments for each merchant".

## Aggregate functions

Without `GROUP BY`, aggregate functions summarize the whole table into a single result row.

```sql
-- summarize the whole payments table into one row
SELECT
    COUNT(*)     AS total_payment,   -- number of rows
    COUNT(customer_id) AS with_customer,          -- rows where customer_id is not NULL
    COUNT(DISTINCT customer_id) AS unique_customer, -- number of unique customers
    SUM(amount)  AS sum_amount,      -- total amount
    AVG(amount)  AS avg_amount,      -- average amount
    MAX(amount)  AS highest_amount,  -- largest amount
    MIN(amount)  AS lowest_amount    -- smallest amount
FROM payments;

-- all unique statuses in one text, e.g. 'failed,pending,success'
SELECT GROUP_CONCAT(DISTINCT status ORDER BY status) AS statuses FROM payments;
```

| Function | Computes |
| --- | --- |
| `COUNT(*)` | all rows, including those containing NULL |
| `COUNT(column)` | rows where the column is **not NULL** |
| `COUNT(DISTINCT column)` | the number of unique values that are not NULL |
| `SUM(column)` | the total. The result is **NULL** if there are no rows at all |
| `AVG(column)` | the average, NULLs are ignored (not counted) |
| `MIN(column)`, `MAX(column)` | smallest / largest, also works for dates and text |
| `GROUP_CONCAT(column)` | joins values into one piece of text |

The difference between `COUNT(*)` and `COUNT(column)` looks trivial, but it really decides the result when using a `LEFT JOIN` (see the conditional aggregation section below, and chapter 16). A quick example: a merchant with no payments still shows up as one row in a `LEFT JOIN`, with `p.id` set to NULL. `COUNT(*)` counts that row (result 1), while `COUNT(p.id)` does not (result 0, the correct one).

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

## `GROUP BY`

`GROUP BY` collects rows with the same value into one group, then the aggregate function is calculated for each group. The result is one row per group.

An illustration with a small `payments` table:

The `payments` table:

| id | merchant_id | amount |
| --- | --- | --- |
| 1 | 1 | 1000 |
| 2 | 1 | 2000 |
| 3 | 2 | 1500 |

Result of `GROUP BY merchant_id`:

| merchant_id | `COUNT(*)` | `SUM(amount)` |
| --- | --- | --- |
| 1 | 2 | 3000 |
| 2 | 1 | 1500 |

Rows 1 and 2 have the same `merchant_id`, so they are merged into one group.

Here is `GROUP BY` in an SQL query:

```sql
-- number of products and total stock per category
SELECT category_id, COUNT(*) AS total_product, SUM(stock) AS total_stock
FROM products
GROUP BY category_id;

-- count and total of payments per merchant per status
SELECT merchant_id, status, COUNT(*), SUM(amount)
FROM payments
GROUP BY merchant_id, status;
```

When `GROUP BY` has several columns, one group = one **combination** of values. For example (merchant 1, success) and (merchant 1, failed) are two different groups.

**Important rule:** every column in `SELECT` must be in `GROUP BY`, or wrapped in an aggregate function. MySQL 8 enforces this rule through the `ONLY_FULL_GROUP_BY` mode:

```sql
-- ERROR: name is not in GROUP BY and is not aggregated
SELECT category_id, name, COUNT(*) FROM products GROUP BY category_id;
```

The reason makes sense. One category holds many products with different names. If the result is only one row per category, which product name should be shown? MySQL cannot choose, so the query is rejected.

Exception: columns that can only have one value per group. With `GROUP BY m.id` (the primary key), each group is guaranteed to hold just one merchant, so `m.name` can be shown.

**Group by id, not by name.** Two merchants can have the same name. `GROUP BY m.name` would merge both into one row, and their totals get mixed. Write `GROUP BY m.id, m.name`.

## `HAVING`: filtering after grouping

`WHERE` cannot filter on aggregate results, because `WHERE` runs **before** grouping (see the execution order in chapter 4). When `WHERE` runs, `COUNT(*)` has not been calculated yet. To filter groups based on an aggregate result, use `HAVING`.

```sql
-- users with more than 1 transaction
SELECT user_id, COUNT(*) AS total_transactions
FROM orders
GROUP BY user_id
HAVING COUNT(*) > 1;

-- merchants with a successful total above 3000
SELECT m.id, m.name, SUM(p.amount) AS total
FROM payments p
JOIN merchants m ON m.id = p.merchant_id    -- link each payment to its merchant
WHERE p.status = 'success'          -- filters ROWS before grouping
GROUP BY m.id, m.name
HAVING SUM(p.amount) > 3000;        -- filters GROUPS after grouping
```

In the second example, the order is:

1. `WHERE p.status = 'success'`: first throw away payments that did not succeed.
2. `GROUP BY m.id, m.name`: group per merchant, then calculate `SUM`.
3. `HAVING SUM(p.amount) > 3000`: throw away merchants whose total is 3000 or less.

| | `WHERE` | `HAVING` |
| --- | --- | --- |
| When | before `GROUP BY` | after `GROUP BY` |
| Filters | rows | groups |
| Can use aggregates (`SUM`, `COUNT`) | no | yes |

Conditions that don't need an aggregate belong in `WHERE`. That way unneeded rows are thrown away before the calculation, which is faster.

In short: `WHERE` filters **rows**, `HAVING` filters **the per-group results**.

## Conditional aggregation

This technique counts several conditions at once in a single query. For example: for each merchant, how many payments in total, how many succeeded, how many failed. Without it, you would need a separate query for each status.

How: put a `CASE` inside the aggregate function, so only matching rows get counted.

```sql
-- per merchant: payment count, successes, failures, successful amount
SELECT
    m.id,
    m.name,
    COUNT(p.id)                                         AS total_payment,
    -- CASE without ELSE: non-matching rows become NULL and are not counted
    COUNT(CASE WHEN p.status = 'success' THEN 1 END)    AS total_success,
    COUNT(CASE WHEN p.status = 'failed'  THEN 1 END)    AS total_failed,
    SUM(CASE WHEN p.status = 'success' THEN p.amount ELSE 0 END) AS success_amount
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id    -- merchants with no payments still appear
GROUP BY m.id, m.name;
```

A shorter MySQL-specific version. In MySQL, a comparison like `p.status = 'success'` returns the number 1 (true) or 0 (false), so it can be added up directly:

```sql
SUM(p.status = 'success')                       -- number of successes
SUM(IF(p.status = 'success', p.amount, 0))       -- successful amount
AVG(p.status = 'success') * 100                  -- success percentage
```

The `AVG` of a list of 1s and 0s equals the share of 1s. For example 1, 0, 1, 1 → average 0.75 → 75% success.

Traps to remember:

- `COUNT(CASE WHEN ... THEN 1 END)`: without `ELSE`, non-matching rows become NULL and are not counted. **Don't** write `ELSE 0` inside `COUNT`, because 0 is not NULL and is still counted. The result would just equal the number of all rows.
- In `SUM`, use `ELSE 0` so the result is 0, not NULL.

## `COALESCE` for empty aggregate results

A category with no products gives `SUM(...) = NULL`, not 0. To show 0, wrap it in `COALESCE` (chapter 5):

```sql
-- product count and total stock per category, 0 when it has no products
SELECT c.name, COUNT(p.id) AS product_count, COALESCE(SUM(p.stock), 0) AS total_stock
FROM categories c
LEFT JOIN products p ON p.category_id = c.id    -- categories with no products still appear
GROUP BY c.id, c.name;
```

## `GROUP_CONCAT`

`GROUP_CONCAT` joins the values from many rows in a group into one piece of text. For example the list of product names in one order.

```sql
-- product names in each order, joined into one piece of text
SELECT o.id, GROUP_CONCAT(p.name ORDER BY p.name SEPARATOR ', ') AS products
FROM orders o
JOIN order_details od ON od.order_id = o.id    -- get the items of each order
JOIN products p ON p.id = od.product_id        -- get the product name of each item
GROUP BY o.id;
-- example result: 1 | Keyboard Mechanical, Mouse Wireless
```

How it works, step by step:

**1. The JOIN gives one row per item.** One order can have several items, so the same order id shows up several times:

| o.id | p.name |
| --- | --- |
| 1 | Mouse Wireless |
| 1 | Keyboard Mechanical |
| 2 | Mouse Wireless |

**2. `GROUP BY o.id` groups the rows per order.** Order 1 has a group of 2 rows, order 2 a group of 1 row. The final result has one row per group.

**3. `GROUP_CONCAT` joins the product names in each group into one piece of text:**

| id | products |
| --- | --- |
| 1 | Keyboard Mechanical, Mouse Wireless |
| 2 | Mouse Wireless |

What each part inside `GROUP_CONCAT(...)` does:

| Part | What it is for |
| --- | --- |
| `p.name` | the value being joined |
| `ORDER BY p.name` | the order of the values inside the text (A-Z here, so Keyboard comes before Mouse). It is not the order of the result rows |
| `SEPARATOR ', '` | what goes between the values. Without `SEPARATOR` it is a comma with no space: `Keyboard Mechanical,Mouse Wireless` |

Without `GROUP_CONCAT` you would have to choose: several rows per order (one per item), or only one product name per order. `GROUP_CONCAT` gives one row per order **and** all of its product names. That suits list screens, such as a "Products" column on an order history page.

Other common variations:

```sql
-- no ORDER BY and no SEPARATOR: order not guaranteed, comma with no space
SELECT o.id, GROUP_CONCAT(p.name) AS products
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- DISTINCT: the same name is written only once
SELECT o.id, GROUP_CONCAT(DISTINCT p.name ORDER BY p.name SEPARATOR ', ') AS products
FROM orders o
JOIN order_details od ON od.order_id = o.id
JOIN products p ON p.id = od.product_id
GROUP BY o.id;

-- no GROUP BY: all rows form one group, so the result is a single piece of text
SELECT GROUP_CONCAT(name ORDER BY name SEPARATOR ', ') AS all_products FROM products;
```

The result length is limited by `group_concat_max_len` (default 1024 bytes). If it is longer, the result is **silently cut off** with no error. Raise the limit if needed: `SET SESSION group_concat_max_len = 100000;`.

## `WITH ROLLUP`: subtotals and a grand total (rarely used)

`WITH ROLLUP` adds subtotal rows and a grand total to a `GROUP BY` result, like a report in Excel.

```sql
-- total per merchant per status, plus subtotals and a grand total
SELECT merchant_id, status, SUM(amount)
FROM payments
GROUP BY merchant_id, status WITH ROLLUP;
```

MySQL adds a subtotal row for each `merchant_id` and one grand-total row at the end. In those extra rows, the summarized column contains `NULL` (for example `status` is `NULL` in a merchant's subtotal row). The `GROUPING(column)` function returns 1 for such subtotal rows, which is useful for labeling them "TOTAL".
