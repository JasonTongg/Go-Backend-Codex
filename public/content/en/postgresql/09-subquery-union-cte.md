Subqueries, `UNION`, and CTEs work the same as in MySQL. PostgreSQL adds a few things:

- `generate_series`: easily create a series of numbers or dates
- **writable CTEs**: CTEs that can change data (insert/update/delete)
- control over whether a CTE's result is stored first or not (`MATERIALIZED`)
- a subquery may read the table being updated (in MySQL this is an error)

## Subqueries

A **subquery** is a query inside a query. It is written the same as in MySQL:

```sql
-- scalar subquery: products priced above the average
SELECT * FROM products WHERE price > (SELECT AVG(price) FROM products);

-- IN / EXISTS / NOT EXISTS: same as MySQL
-- customers with at least one successful payment
SELECT c.* FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');

-- customers who have never paid
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);

-- guests whose email is also in customers (= ANY is the same as IN)
SELECT * FROM guestbooks WHERE email = ANY (SELECT email FROM customers);
```

- **Scalar subquery:** a subquery that returns one value. For example products priced above the average.
- **`EXISTS`:** customers who **have** at least one successful payment.
- **`NOT EXISTS`:** customers who have **never** paid.
- **`= ANY (subquery)`:** the same as `IN (subquery)`.

**The `NOT IN` with NULL gotcha** (same as in MySQL): if the subquery result contains even one NULL, `NOT IN` returns an empty result. The reason is that the database cannot be sure a value is "not equal" to NULL. Use `NOT EXISTS` to be safe.

### Why `SELECT 1`?

`EXISTS` only asks: "does this subquery return **at least one row**?" The answer is TRUE or FALSE. Whatever columns the subquery selects are thrown away and never used.

Say the data looks like this, for the `EXISTS` query above:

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

People pick `SELECT 1` because it is the shortest and tells the reader right away that the column values are not needed. There is no speed difference, because PostgreSQL ignores the column list inside `EXISTS`. MySQL does the same.

**Don't mix it up:** the `1` in `SELECT 1` is just the number one, not "the first column" or "the first row". That is different from `ORDER BY 1`, which really does mean "sort by the first column".

## Derived tables

A **derived table** is a subquery in the `FROM` part, used like a normal table. Example: combine the emails from two tables, then count how many times each email appears.

```sql
-- count how many times each email appears in the two tables
SELECT ue.email, COUNT(*)
FROM (
    SELECT email FROM guestbooks
    UNION ALL   -- join the emails of both tables, keeping duplicates
    SELECT email FROM customers
) AS ue
GROUP BY ue.email;
```

Since PostgreSQL 16, the derived table alias (`AS ue`) may be left out. But make a habit of writing it anyway, so the query also works in older versions and in other databases.

## A subquery reading the table being updated

- **In MySQL**, a query like "delete products priced below the average price of **products**" is rejected with error 1093 (*You can't specify target table ... for update in FROM clause*). The reason is that the subquery reads the same table that is being changed. You have to work around it with a derived table.
- **In PostgreSQL**, this error **does not exist**. The query just runs:

```sql
-- delete products priced below the average
DELETE FROM products WHERE price < (SELECT AVG(price) FROM products);   -- just works
-- raise the price by 10% for products with stock above 100
UPDATE products SET price = price * 1.1
WHERE id IN (SELECT id FROM products WHERE stock > 100);
```

## `UNION`, `INTERSECT`, `EXCEPT`

All three combine the results of two `SELECT`s, like set operations:

```sql
SELECT email FROM guestbooks UNION SELECT email FROM customers;       -- no duplicates
SELECT name FROM customers UNION ALL SELECT name FROM merchants;      -- as is
SELECT email FROM guestbooks INTERSECT SELECT email FROM customers;   -- in both
SELECT email FROM guestbooks EXCEPT SELECT email FROM customers;      -- in guestbooks, not in customers
```

| Operator | Result |
| --- | --- |
| `UNION` | both combined, duplicates removed |
| `UNION ALL` | both combined as they are (faster, since it does not check for duplicates) |
| `INTERSECT` | rows that are in **both** results |
| `EXCEPT` | rows in the first result but **not** in the second |

**Gotcha:** the column types in each `SELECT` must match. Combining an `integer` column with a `text` column needs a cast (for example `id::text`). In MySQL, this is usually converted automatically.

## CTEs

A **CTE** (Common Table Expression) is a query given a name with `WITH`, then used in the main query like a table. The point is to make long queries easier to read: compute part A first, give it a name, then use it.

```sql
-- total successful payments per merchant, then keep those above 3000
WITH merchant_success AS (
    SELECT m.id, m.name, SUM(p.amount) AS total
    FROM merchants m
    JOIN payments p ON p.merchant_id = m.id
    WHERE p.status = 'success'
    GROUP BY m.id
)
SELECT * FROM merchant_success WHERE total > 3000 ORDER BY total DESC;
```

How to read it: first compute the total successful payments per merchant and call it `merchant_success`. After that, take the ones with a total above 3000.

How a CTE differs from a **view** and a **materialized view** is covered in chapter 13, section *View vs CTE*.

### `MATERIALIZED` / `NOT MATERIALIZED` (advanced, fine to skip for now)

There are two ways the database can run a CTE:

- **Stored first (materialized):** the CTE is computed once, its result is kept temporarily, then used by the main query.
- **Merged in (inlined):** the CTE is "pasted" straight into the main query, as if it were written as a subquery. The benefit is that filters from the main query and indexes can still be used to speed things up.

Since PostgreSQL 12, a CTE used only **once** is merged in automatically. If needed, you can control it yourself:

```sql
WITH totals AS MATERIALIZED (...)      -- compute once, store the result (like PG ≤ 11)
WITH totals AS NOT MATERIALIZED (...)  -- force inlining into the main query
```

`MATERIALIZED` is useful in two cases:

- The CTE is expensive to compute and used many times in the main query, so it is better to compute it only once.
- To "fence off" the optimizer, meaning stop the database from changing how that part is run.

## Writable CTEs: changing data inside `WITH`

This is a PostgreSQL-only feature. An `INSERT`/`UPDATE`/`DELETE` with `RETURNING` can be used as a CTE. The rows it returns are then used in the next query. Everything happens in **one atomic command**, meaning it all succeeds or it all fails.

```sql
-- move old logs to the archive in one statement
WITH moved AS (
    DELETE FROM user_logs
    WHERE created_at < now() - INTERVAL '90 days'
    RETURNING *   -- return the rows just deleted
)
INSERT INTO user_logs_archive SELECT * FROM moved;

-- create an order and then its details, using the id of the newly created order
WITH new_order AS (
    INSERT INTO orders (user_id, total_amount, status)
    VALUES (2, 300000, 'PENDING')
    RETURNING id   -- return the new order id
)
INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
SELECT id, 5, 150000, 2 FROM new_order;   -- use that new order id
```

**Example 1: moving old logs into an archive.**

1. `DELETE` removes logs older than 90 days, and `RETURNING *` returns the deleted rows.
2. `INSERT` puts those rows into `user_logs_archive`.

Because it is one command, you can never end up with "deleted but not yet archived".

**Example 2: creating an order and then its details.**

1. `INSERT` creates a new order, and `RETURNING id` returns its id.
2. The second `INSERT` uses that id to create the order details.

In MySQL, this needs two separate queries with `LAST_INSERT_ID()` in between.

## `WITH RECURSIVE`

`WITH RECURSIVE` is used for nested data like a category tree (category → subcategory → sub-subcategory). It is written the same as in MySQL:

```sql
-- get category 1 with all its descendants and their depth
WITH RECURSIVE tree AS (
    -- starting point: category id 1, depth 0
    SELECT id, name, parent_id, 0 AS depth FROM categories WHERE id = 1
    UNION ALL
    SELECT c.id, c.name, c.parent_id, t.depth + 1
    FROM categories c JOIN tree t ON c.parent_id = t.id   -- find the children of rows already found
)
SELECT * FROM tree;
```

How it works:

1. The first part (before `UNION ALL`) is the starting point: the category with `id = 1`, depth 0.
2. The second part finds the children of the rows already found, and adds 1 to the depth.
3. Step 2 repeats until there are no more children.

PostgreSQL 14+ adds two clauses (rarely used):

- `SEARCH DEPTH FIRST BY ...`: controls the order of the result (follow one branch all the way down first).
- `CYCLE ... SET ...`: detects loops in graph data, for example A → B → A, so the recursion does not go round forever.

## `generate_series`: a series without recursion

`generate_series` creates a series of numbers or dates. In MySQL, the same thing needs a longer `WITH RECURSIVE`.

```sql
SELECT generate_series(1, 5);                                            -- make the numbers 1 to 5
-- make a list of dates from 1 to 7 March 2026
SELECT generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day')::date AS d;

-- daily revenue with no missing dates
SELECT d::date AS day, COALESCE(SUM(o.total_amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day') AS d
LEFT JOIN orders o   -- days with no orders still show up
       ON o.ordered_at >= d AND o.ordered_at < d + INTERVAL '1 day'   -- only orders on that day
      AND o.status = 'PAID'
GROUP BY d
ORDER BY d;

-- 100,000 rows of dummy data for testing
INSERT INTO products (name, price, stock)
SELECT 'Produk ' || i, (random() * 100000)::int + 1000, (random() * 500)::int
FROM generate_series(1, 100000) AS i;
```

Three common uses:

1. **A series of numbers or dates:** `1..5`, or every day from 1 to 7 March.
2. **A daily report with no missing dates.** The problem: if a certain day has no orders, a plain `GROUP BY` does not show that day at all. The chart ends up with gaps. The fix is to first build a list of every date with `generate_series`, then `LEFT JOIN` to `orders`. Days with no orders still appear with revenue 0.
3. **Dummy data for testing:** creating 100 thousand products with random names, prices, and stock in one query.

## `ARRAY(...)` subqueries and `VALUES`

Two more short tricks: turning a subquery result into an array, and building a small table with `VALUES`.

```sql
-- each order with its product_ids in one array
SELECT o.id, ARRAY(SELECT product_id FROM order_details od WHERE od.order_id = o.id) AS products
FROM orders o;

-- a small table of statuses + sort numbers, no CREATE TABLE
SELECT * FROM (VALUES ('pending', 1), ('success', 2), ('failed', 3)) AS s(status, sort_order);
```

- **`ARRAY(subquery)`:** the subquery result becomes one array. For example, for each order, its list of `product_id`s in one column, like `{1,2,5}`.
- **`VALUES` as a small table:** creates a temporary table right in the query, without `CREATE TABLE`. For example, a list of statuses with their sort numbers, which can be joined to sort by status.
