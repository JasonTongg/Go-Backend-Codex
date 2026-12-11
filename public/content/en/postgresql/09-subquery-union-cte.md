Subqueries, `UNION`, and CTEs work the same as in MySQL. PostgreSQL adds a few things. The first three are covered in chapter 16 (PostgreSQL-Only Features):

- `generate_series`: easily create a series of numbers or dates
- **writable CTEs**: CTEs that can change data (insert/update/delete)
- control over whether a CTE's result is stored first or not (`MATERIALIZED`)
- a subquery may read the table being updated (in MySQL this is an error)

## Subqueries

The basics are the same as in MySQL. Read it in [MySQL chapter 9, Subqueries, Union & CTEs](#mysql--subquery-union-cte), sections *Scalar subquery: one value*, *Subquery with `IN` / `NOT IN`* and *`EXISTS` / `NOT EXISTS`*.

What is different in PostgreSQL:

- **There is another way to write `IN (subquery)`: `= ANY (subquery)`.** The result is the same.

```sql
-- guests whose email is also in customers (= ANY is the same as IN)
SELECT * FROM guestbooks WHERE email = ANY (SELECT email FROM customers);
```

### Why `SELECT 1`?

Same as in MySQL. Read it in [MySQL chapter 9, Subqueries, Union & CTEs](#mysql--subquery-union-cte), section *Why `SELECT 1`?*.

## Derived tables

The basics are the same as in MySQL. Read it in [MySQL chapter 9, Subqueries, Union & CTEs](#mysql--subquery-union-cte), section *Derived table: subquery in `FROM`*.

What is different in PostgreSQL:

- **Since PostgreSQL 16, the derived table alias (for example `AS ue`) may be left out.** In older versions, the alias is required. Make a habit of writing it anyway, so the query also works in older versions and in other databases.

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

The basics are the same as in MySQL. Read it in [MySQL chapter 9, Subqueries, Union & CTEs](#mysql--subquery-union-cte), section *`UNION` and `UNION ALL`*.

What is different in PostgreSQL:

- **There are `INTERSECT` and `EXCEPT`.** The MySQL notes only mention them briefly (MySQL 8.0.31+).
  - `INTERSECT`: rows that are in **both** results.
  - `EXCEPT`: rows in the first result but **not** in the second.
- **The column types in each `SELECT` must match.** Combining an `integer` column with a `text` column needs a cast, for example `id::text`. In MySQL, this is usually converted automatically.

```sql
SELECT email FROM guestbooks INTERSECT SELECT email FROM customers;   -- in both
SELECT email FROM guestbooks EXCEPT SELECT email FROM customers;      -- in guestbooks, not in customers
```

## CTEs

Same as in MySQL. Read it in [MySQL chapter 9, Subqueries, Union & CTEs](#mysql--subquery-union-cte), section *CTE: `WITH`*. How a CTE differs from a view is covered in chapter 13, section *View vs CTE*.

## `WITH RECURSIVE`

How `WITH RECURSIVE` works, and its examples, are the same as in MySQL. Read the from-zero explanation first in [MySQL chapter 9, Subqueries, Union & CTEs](#mysql--subquery-union-cte), section *`WITH RECURSIVE`*: the analogy, the count-to-5 example, the category tree, and the round-by-round tables.

What is different in PostgreSQL:

**1. The column types of both parts must match exactly.** The category tree example with a `path` column is written like this in PostgreSQL:

```sql
WITH RECURSIVE tree AS (
    SELECT id, name, parent_id, 0 AS depth, name::text AS path   -- cast to text
    FROM categories
    WHERE id = 1
    UNION ALL
    SELECT c.id, c.name, c.parent_id, t.depth + 1, t.path || ' > ' || c.name   -- || joins text
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, name, depth, path FROM tree ORDER BY depth, id;
```

If `name` is `VARCHAR(100)` and you leave out `::text`, the starting point is `VARCHAR(100)` while `t.path || ' > ' || c.name` is `text`. PostgreSQL rejects it with the error `recursive query "tree" column 5 has type character varying(100) in non-recursive term but type text overall`. MySQL has a different problem: it does not reject it, but the column takes the size of the starting point, so the fix there is `CAST(name AS CHAR(500))`.

**2. There is no built-in round limit.** MySQL stops the query after 1000 rounds (`cte_max_recursion_depth`). PostgreSQL has no such limit, so a query that never stops keeps running until it runs out of memory or hits `statement_timeout`. So add a safety limit such as `WHERE t.depth < 20` if the data might loop (A is the parent of B, B is the parent of A).

**3. Extra clauses in PostgreSQL 14+** (rarely used):

- `CYCLE id SET is_cycle USING route`: detects loops in the data, so the recursion stops by itself.
- `SEARCH DEPTH FIRST BY id SET ordering`: adds an ordering column per branch (one branch walked to the end first), which you then use in `ORDER BY ordering`.

**4. For a series of numbers or dates, you don't need recursion.** PostgreSQL has the much shorter `generate_series`, covered in chapter 16.
