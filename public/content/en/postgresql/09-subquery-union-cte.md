Subqueries, `UNION`, and CTEs work the same as in MySQL. PostgreSQL adds a few things. The first three are covered in chapter 16 (PostgreSQL-Only Features):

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

## `WITH RECURSIVE`

`WITH RECURSIVE` is a CTE that **calls itself over and over**. It is used for nested data whose depth you don't know in advance, such as a category tree (Electronics → Laptops → Gaming Laptops), a boss-and-staff structure in a company, or comment replies.

**The analogy:** you want to know every descendant of a grandfather. You start with the grandfather and ask "who are his children?". Once you have them, you ask again "who are the children of these children?". You keep going round by round, until one round finds no new children. That is where you stop.

It always has two parts joined with `UNION ALL`:

```sql
WITH RECURSIVE cte_name AS (
    -- 1. starting point: runs ONCE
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

The result is 5 rows: 1, 2, 3, 4, 5. The key point: in the repeating step, `numbers` **only holds the new rows from the previous round**, not every row collected so far. (For a number series like this, PostgreSQL actually has the shorter `generate_series`, see chapter 16. This example is only for understanding how it works.)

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
    SELECT id, name, parent_id, 0 AS depth, name::text AS path
    FROM categories
    WHERE id = 1
    UNION ALL
    -- repeating step: find the children of the rows found in the previous round
    SELECT c.id, c.name, c.parent_id, t.depth + 1, t.path || ' > ' || c.name
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, name, depth, path FROM tree ORDER BY depth, id;
```

Round by round:

| round | `tree` holds | looking for | new rows |
| --- | --- | --- | --- |
| start | – | category id 1 | Elektronik |
| 1 | Elektronik | children of id 1 | Laptop, HP |
| 2 | Laptop, HP | children of ids 2 and 3 | Laptop Gaming, Aksesoris HP |
| 3 | Laptop Gaming, Aksesoris HP | children of ids 4 and 5 | none, so it stops |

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

### Rules to remember

1. **The repeating step must eventually return 0 rows.** Otherwise the query keeps going. In the number example, `WHERE n < 5` stops it. In the category tree, the recursion stops by itself when there are no more children.
2. **Watch out for data that loops.** With bad data like A being the parent of B and B being the parent of A, the recursion never ends. Add a safety limit, for example `WHERE t.depth < 20` in the repeating step. PostgreSQL 14+ also has a `CYCLE id SET is_cycle USING route` clause that detects loops like this.
3. **The column types of both parts must match.** That is why there is `name::text AS path`. Without the cast, the starting point is `VARCHAR(100)` while `t.path || ' > ' || c.name` is `text`, and PostgreSQL rejects it with the error `recursive query "tree" column 5 has type character varying(100) in non-recursive term but type text overall`.
4. **`UNION ALL` or `UNION`.** `UNION ALL` keeps every row and is faster, so it is the usual choice. `UNION` drops exact duplicate rows, which can also stop a loop in data that cycles.
5. **The order of the result is not guaranteed.** Add `ORDER BY` to the outermost `SELECT`, like `ORDER BY depth, id` above. PostgreSQL 14+ also has `SEARCH DEPTH FIRST BY id SET ordering` if you want the rows grouped by branch (one branch walked to the end first).

`WITH RECURSIVE` is written the same way as in MySQL 8. The difference is rule 3: MySQL does not reject it, but the column takes its size from the starting point, so a longer `path` gives a *Data too long* error. In MySQL, the fix is `CAST(name AS CHAR(500)) AS path`.
