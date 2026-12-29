This chapter covers three ways to build more complex queries:

- **Subquery**: a query inside a query. The inner query's result is used by the outer query.
- **`UNION`**: stacks the results of several queries into one list.
- **CTE** (`WITH`): gives a subquery a name, so long queries are easier to read from top to bottom.

## Scalar subquery: one value

Sometimes a query's condition depends on the result of another query. For example "products priced above average". We don't know the average yet, so it is calculated first by the query in brackets, then the outer query uses the result.

**Scalar** means the result is just **one value** (one column, one row), so it can be used anywhere a normal single value can.

```sql
-- products priced above the average
SELECT * FROM products
WHERE price > (SELECT AVG(price) FROM products);

-- show the average on every row
SELECT id, price, (SELECT AVG(price) FROM products) AS avg_price FROM products;
```

How to read the first query: MySQL calculates `SELECT AVG(price) FROM products` first, say the result is 18000. Then the outer query becomes `WHERE price > 18000`.

The rule: a scalar subquery must return one column and at most one row.

- With zero rows, the result is `NULL`.
- With more than one row, you get the error `Subquery returns more than 1 row`.

## Subquery with `IN` / `NOT IN`

When a subquery returns a **list** of values (one column, many rows), use `IN` to check "is this value in that list?".

```sql
-- guestbook emails that are also registered as customers
SELECT DISTINCT email FROM guestbooks
WHERE email IN (SELECT email FROM customers);

-- guestbook emails that are NOT customers
SELECT DISTINCT email FROM guestbooks
WHERE email NOT IN (SELECT email FROM customers);
```

> **The `NOT IN` trap with NULL.** If the subquery returns even one NULL, `NOT IN` returns **zero rows**.
>
> For example, the `email` column in `customers` holds `'a@x.com'` and one `NULL` row. We check the guestbook email `'b@x.com'`:
>
> `'b@x.com' NOT IN ('a@x.com', NULL)` means `'b@x.com' <> 'a@x.com' AND 'b@x.com' <> NULL`. The first part is true. But `x <> NULL` is always NULL ("don't know", not true, see chapter 4). True AND don't know = don't know, so the row does not pass. This happens for **every** email, so the result is empty.
>
> The fix: use `NOT EXISTS`, or add `WHERE column IS NOT NULL` to the subquery.

## `EXISTS` / `NOT EXISTS`

`EXISTS` checks "is there at least one matching row or not?". As soon as it finds the first row, it stops checking. We don't care what is in it, only whether it exists.

```sql
-- customers who have made a successful payment
SELECT c.*
FROM customers c
WHERE EXISTS (
    SELECT 1 FROM payments p
    WHERE p.customer_id = c.id AND p.status = 'success'  -- a successful payment by this customer
);

-- customers who have never paid
SELECT c.*
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);

-- the same result with LEFT JOIN ... IS NULL
SELECT c.*
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;  -- no matching row in payments
```

How to read the first query: for each customer `c`, check whether there is a successful payment whose `customer_id` equals `c.id`. If there is, that customer goes into the result.

- This is called a **correlated subquery**: the subquery uses a column from the outer query (`c.id`), so logically it runs once for every outer row. MySQL usually optimizes it into a semi-join, so it is not as slow as it sounds.
- What you put in the `SELECT` inside `EXISTS` does not matter, because only the existence of a row is checked. See the explanation below.
- `NOT EXISTS` is safe with NULL, so it is preferred over `NOT IN`.

Three ways to find rows that **have no match** (for example customers who have never paid):

| Method | Safe with NULL | Notes |
| --- | --- | --- |
| `LEFT JOIN ... WHERE right.id IS NULL` | yes | good when you also need other columns from the join (chapter 8) |
| `NOT EXISTS (...)` | yes | the clearest intent |
| `NOT IN (subquery)` | **no** | only safe when the subquery column is `NOT NULL` |

### Why `SELECT 1`?

`EXISTS` only asks: "does this subquery return **at least one row**?" The answer is TRUE or FALSE. Whatever columns the subquery selects are thrown away and never used.

Say the data looks like this, for the first query above:

| c.id | name | Subquery result (their successful payments) | `EXISTS` |
| --- | --- | --- | --- |
| 1 | Budi | 2 rows, containing `1` and `1` | TRUE, Budi is in the result |
| 2 | Ani | 0 rows (her payment failed) | FALSE, Ani is left out |
| 3 | Citra | 0 rows (never paid) | FALSE, Citra is left out |

For Budi the subquery returns the number `1` on every row. That number is not used. All that matters is "there are rows". That is why these four queries give exactly the same result:

```sql
-- SELECT 1: the common habit, meaning "the contents don't matter"
SELECT c.* FROM customers c WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);
-- SELECT *: same result, the columns are not read
SELECT c.* FROM customers c WHERE EXISTS (SELECT * FROM payments p WHERE p.customer_id = c.id);
-- SELECT p.id: also the same result
SELECT c.* FROM customers c WHERE EXISTS (SELECT p.id FROM payments p WHERE p.customer_id = c.id);
-- even SELECT NULL is TRUE when the row exists: the row is there, even if it holds NULL
SELECT c.* FROM customers c WHERE EXISTS (SELECT NULL FROM payments p WHERE p.customer_id = c.id);
```

People pick `SELECT 1` because it is the shortest and tells the reader right away that the column values are not needed. There is no speed difference, because MySQL ignores the column list inside `EXISTS`. PostgreSQL does the same.

**Don't mix it up:** the `1` in `SELECT 1` is just the number one, not "the first column" or "the first row". That is different from `ORDER BY 1`, which really does mean "sort by the first column".

## Derived table: subquery in `FROM`

The result of a query can also be used as if it were a **table**, and queried again. A subquery like this goes in `FROM` and is called a **derived table**. It only exists while the query runs.

The example below: first combine all emails from two tables, then count how many times each email appears.

```sql
-- count how many times each email appears in both tables
SELECT ue.email, COUNT(*) AS total
FROM (
    SELECT email FROM guestbooks
    UNION ALL
    SELECT email FROM customers
) AS ue                 -- alias is REQUIRED
GROUP BY ue.email;
```

A derived table **must** have an alias (here `ue`), so the outer query can refer to it by name.

A derived table is useful when you want to use the result of a window function or aggregate as a table. For example to filter the result of `ROW_NUMBER()` (chapter 10), which cannot be filtered directly in `WHERE`.

## Subquery in `UPDATE` and `DELETE`

There is one MySQL-specific limit: when updating or deleting from a table, a subquery inside it **cannot** read that same table directly.

```sql
-- delete products below the average: REJECTED, subquery reads the same table
DELETE FROM products WHERE price < (SELECT AVG(price) FROM products);
-- Error 1093: You can't specify target table 'products' for update in FROM clause

-- fix: wrap it in a derived table, or compute it into a variable first
DELETE FROM products
WHERE price < (SELECT avg_price FROM (SELECT AVG(price) AS avg_price FROM products) AS t);
```

The derived-table wrapping trick works because MySQL calculates that derived table first and stores the result temporarily. So when the `DELETE` runs, it reads that stored result, not the `products` table being changed.

## `UNION` and `UNION ALL`

`UNION` stacks the results of several `SELECT`s into one list, **downward**. (Compare with `JOIN`, which attaches columns **sideways**.)

```sql
SELECT email FROM guestbooks
UNION
SELECT email FROM customers;      -- results combined, duplicates REMOVED

SELECT name FROM customers
UNION ALL
SELECT name FROM merchants;       -- results combined as is, duplicates kept
```

| | `UNION` | `UNION ALL` |
| --- | --- | --- |
| Duplicate rows | removed | kept |
| Speed | slower (has to look for duplicates) | faster |

Example: `jason@mail.com` is in both `guestbooks` and `customers`. With `UNION` it appears once, with `UNION ALL` it appears twice.

Rules:

- Every `SELECT` must have the same number and order of columns. The result column names come from the first `SELECT`.
- Use `UNION` only when you really need to remove duplicates. Otherwise, `UNION ALL`.
- `ORDER BY` and `LIMIT` written at the end apply to the **combined result**, not just the last `SELECT`.

Tip: add a marker column so you can see which table each row came from.

```sql
-- add a column that marks where the data came from
SELECT name, 'customer' AS type FROM customers
UNION ALL
SELECT name, 'merchant' FROM merchants
ORDER BY name;
```

MySQL 8.0.31+ also supports `INTERSECT` (only rows that are in both results, the intersection) and `EXCEPT` (rows in the first result that are not in the second, the difference).

## CTE: `WITH`

When a query has nested subqueries, it becomes hard to read: you have to read from the inside out. A **CTE** (*Common Table Expression*) fixes this. The subquery gets a name and is written at the **start** of the query with `WITH`, and the main query just refers to that name, like a normal table.

Think of a recipe: "prepare the sauce first (step 1), then cook with that sauce (step 2)". It reads in order from top to bottom.

```sql
-- merchants whose successful payments total more than 3000
WITH merchant_success AS (           -- step 1: sum successful payments per merchant
    SELECT m.id, m.name, COUNT(p.id) AS success_count, SUM(p.amount) AS success_amount
    FROM merchants m
    JOIN payments p ON p.merchant_id = m.id  -- pair each payment with its merchant
    WHERE p.status = 'success'
    GROUP BY m.id, m.name
)
-- step 2: keep the merchants whose total is above 3000
SELECT *
FROM merchant_success
WHERE success_amount > 3000
ORDER BY success_amount DESC;
```

How to read it: step 1, calculate the count and total of successful payments per merchant, and call it `merchant_success`. Step 2, take the rows from `merchant_success` whose total is above 3000.

You can also have several CTEs at once, separated by commas. A later CTE can use an earlier one:

```sql
-- the 3 users who spent the most
WITH
paid AS (                -- total paid spending per user
    SELECT user_id, SUM(total_amount) AS spent FROM orders WHERE status = 'PAID' GROUP BY user_id
),
ranked AS (              -- rank them, biggest spender = 1
    SELECT user_id, spent, RANK() OVER (ORDER BY spent DESC) AS rnk FROM paid
)
-- take the top 3 and show the user names
SELECT u.name, r.spent
FROM ranked r
JOIN users u ON u.id = r.user_id  -- get the name from the users table
WHERE r.rnk <= 3;
```

The order: `paid` (total spending per user) → `ranked` (rank the rows from `paid`) → main query (take the top 3 and show their names).

### Subquery (derived table) vs CTE

The result is the same. The difference is in how you write and read it:

| | Derived table | CTE |
| --- | --- | --- |
| Location | inside `FROM` | at the start, before `SELECT` |
| Used several times in one query | write it again | just use its name |
| Readability of long queries | nests inward | reads top to bottom |
| Recursive | no | yes (`WITH RECURSIVE`) |

In short: a short subquery can be written right where it is used. When a query gets long or has several levels, move the pieces into CTEs.

How a CTE differs from a **view** is covered in chapter 13, section *View vs CTE*.

## `WITH RECURSIVE` (advanced)

`WITH RECURSIVE` is a CTE that **calls itself over and over**. It is used for nested data whose depth you don't know in advance, such as a category tree (Electronics → Laptops → Gaming Laptops), a boss-and-staff structure in a company, or comment replies. It can also build a series, such as a list of dates.

**The analogy:** you want to know every descendant of a grandfather. You start with the grandfather and ask "who are his children?". Once you have them, you ask again "who are the children of these children?". You keep going round by round, until one round finds no new children. That is where you stop.

It always has two parts joined with `UNION ALL`:

```sql
WITH RECURSIVE cte_name AS (
    -- 1. starting point (anchor): runs ONCE
    SELECT ...
    UNION ALL
    -- 2. repeating step: uses cte_name, keeps running until there are no new rows
    SELECT ... FROM ... cte_name ...
)
SELECT * FROM cte_name;
```

### The simplest example: count from 1 to 5

```sql
WITH RECURSIVE numbers AS (
    SELECT 1 AS n                           -- starting point
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 5   -- repeating step
)
SELECT n FROM numbers;
```

| round | `numbers` holds (from the previous round) | new row |
| --- | --- | --- |
| start | – | 1 |
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 4 |
| 4 | 4 | 5 |
| 5 | 5 | none, because `5 < 5` is false, so it stops |

The result is 5 rows: 1, 2, 3, 4, 5. The key point: in the repeating step, `numbers` **only holds the new rows from the previous round**, not every row collected so far.

### A real example: a category tree

**Data:**

`categories` (the `name` column is `VARCHAR(100)`)

| id | name | parent_id |
| --- | --- | --- |
| 1 | Elektronik | NULL |
| 2 | Laptop | 1 |
| 3 | HP | 1 |
| 4 | Laptop Gaming | 2 |
| 5 | Aksesoris HP | 3 |
| 6 | Pakaian | NULL |

```sql
-- the Elektronik category with all its descendants, their depth, and their path
WITH RECURSIVE tree AS (
    -- starting point: category id 1, depth 0
    SELECT id, name, parent_id, 0 AS depth, CAST(name AS CHAR(500)) AS path
    FROM categories
    WHERE id = 1
    UNION ALL
    -- repeating step: find the children of the rows found in the previous round
    SELECT c.id, c.name, c.parent_id, t.depth + 1, CONCAT(t.path, ' > ', c.name)
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, name, depth, path FROM tree ORDER BY depth, id;
```

Round by round:

```anim
{
  "title": "The category tree, round by round",
  "layout": "flow",
  "nodes": [
    {"id": "s0", "label": "start", "sub": "Elektronik"},
    {"id": "r1", "label": "round 1", "sub": "Laptop, HP"},
    {"id": "r2", "label": "round 2", "sub": "Laptop Gaming, Aksesoris HP"},
    {"id": "r3", "label": "round 3", "sub": "none"}
  ],
  "edges": [
    {"from": "s0", "to": "r1", "label": "children of id 1"},
    {"from": "r1", "to": "r2", "label": "children of ids 2, 3"},
    {"from": "r2", "to": "r3", "label": "children of ids 4, 5"}
  ],
  "steps": [
    {"nodes": ["s0"], "text": "The anchor runs once: category id 1, Elektronik."},
    {"nodes": ["r1"], "edges": ["s0>r1"], "token": {"edge": "s0>r1", "label": "Elektronik"}, "text": "Round 1: `tree` holds Elektronik; look for children of id 1, found Laptop and HP."},
    {"nodes": ["r2"], "edges": ["r1>r2"], "token": {"edge": "r1>r2", "label": "Laptop, HP"}, "text": "Round 2: `tree` holds only the new rows from the previous round (Laptop, HP); found Laptop Gaming and Aksesoris HP."},
    {"nodes": ["r3"], "edges": ["r2>r3"], "token": {"edge": "r2>r3", "label": "id 4, 5"}, "text": "Round 3: look for children of ids 4 and 5; no new rows."},
    {"nodes": ["r3"], "text": "No new rows, so it stops; Pakaian does not appear because it is not under Elektronik."}
  ]
}
```

**Result:**

| id | name | depth | path |
| --- | --- | --- | --- |
| 1 | Elektronik | 0 | Elektronik |
| 2 | Laptop | 1 | Elektronik > Laptop |
| 3 | HP | 1 | Elektronik > HP |
| 4 | Laptop Gaming | 2 | Elektronik > Laptop > Laptop Gaming |
| 5 | Aksesoris HP | 2 | Elektronik > HP > Aksesoris HP |

Pakaian does not appear, because it is not a descendant of Elektronik. `depth` goes up by 1 for each level down, and `path` joins the names from top to bottom, which is handy for breadcrumbs.

**The other direction (find all parents):** swap the join condition to `c.id = t.parent_id` and start from `WHERE id = 4`. The result is Laptop Gaming, Laptop, then Elektronik, walking up from the child to its root.

### A date series for a daily report

```sql
-- the dates March 1–7 (useful for a daily report with no gaps)
WITH RECURSIVE dates AS (
    SELECT DATE('2026-03-01') AS d                           -- starting point: March 1
    UNION ALL
    SELECT d + INTERVAL 1 DAY FROM dates WHERE d < '2026-03-07'  -- add 1 day until March 7
)
-- revenue per date, 0 if there was no order that day
SELECT dates.d, COALESCE(SUM(o.total_amount), 0) AS revenue
FROM dates
-- LEFT JOIN so dates without orders still show up
LEFT JOIN orders o ON DATE(o.ordered_at) = dates.d AND o.status = 'PAID'
GROUP BY dates.d
ORDER BY dates.d;
```

The rows produced in each round:

| Round | New row | Note |
| --- | --- | --- |
| anchor | 2026-03-01 | starting point |
| 1 | 2026-03-02 | 03-01 < 03-07, continue |
| 2 | 2026-03-03 | |
| … | … | |
| 6 | 2026-03-07 | |
| 7 | (none) | 03-07 is not < 03-07, stop |

The date series is then `LEFT JOIN`ed to `orders`, so days without orders still appear with revenue 0 (no gaps in the report).

### Rules to remember

1. **The repeating step must eventually return 0 rows.** In the number example, `WHERE n < 5` stops it. In the category tree, the recursion stops by itself when there are no more children. If you forget, MySQL stops the query after 1000 rounds (set by `cte_max_recursion_depth`) with an error.
2. **Watch out for data that loops.** With bad data like A being the parent of B and B being the parent of A, the recursion never stops by itself. Add a safety limit, for example `WHERE t.depth < 20` in the repeating step.
3. **The column size comes from the starting point.** That is why there is `CAST(name AS CHAR(500)) AS path`. Without the cast, the `path` column takes the size of `name` in the starting point, so a longer path is rejected with the error *Data too long for column 'path'*.
4. **`UNION ALL` or `UNION`.** `UNION ALL` keeps every row and is faster, so it is the usual choice. `UNION` drops exact duplicate rows.
5. **The order of the result is not guaranteed.** Add `ORDER BY` to the outermost `SELECT`, like `ORDER BY depth, id` above.
