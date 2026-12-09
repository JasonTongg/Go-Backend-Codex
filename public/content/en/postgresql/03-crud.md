Writing `INSERT`, `UPDATE`, and `DELETE` in PostgreSQL is almost the same as in MySQL. The difference is that PostgreSQL has two very useful features that MySQL does not:

- **`RETURNING`**: after an insert/update/delete, return the changed rows right away. No extra `SELECT` needed.
- **`ON CONFLICT`**: for **upsert**, meaning "insert if it does not exist yet, update if it already exists".

## `INSERT`

Adds new data. The syntax is the same as in MySQL:

```sql
-- add one product
INSERT INTO products (name, price, stock, category)
VALUES ('Mouse', 250000, 20, 'Mouse');

-- add two products at once
INSERT INTO products (name, price, stock, category) VALUES
    ('Keyboard Mechanical', 450000, 10, 'Keyboard'),
    ('Kaos Polos Black',     75000, 50, 'Pakaian');

-- copy orders before 2025 into the archive table
INSERT INTO order_archive (id, user_id, total_amount)
SELECT id, user_id, total_amount FROM orders WHERE ordered_at < '2025-01-01';

-- add one row where every column uses its default
INSERT INTO counters DEFAULT VALUES;
```

- One row or many rows at once.
- Can take data from a `SELECT` result (example: moving old orders into an archive table).
- `DEFAULT VALUES` means every column gets its default value.

**Gotcha:** text **must** use single quotes. `VALUES ("Mouse", ...)` gives an error, because `"Mouse"` (double quotes) is read as a column name, not text.

## `RETURNING`: get the result right away

The problem it solves: after an insert, we often need the newly created id. After an update, we want to know the new value.

- **In MySQL**, you need a second query: `SELECT LAST_INSERT_ID()` for the new id, or another `SELECT` to see the updated values.
- **In PostgreSQL**, just add `RETURNING` at the end of the query. The result comes back right away, just like a `SELECT` result.

```sql
-- add a product and get its new id and created_at right away
INSERT INTO products (name, price, stock)
VALUES ('Mouse Wireless', 150000, 20)
RETURNING id, created_at;

-- reduce stock by 2 and see the new stock right away
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2  -- only if there is enough stock
RETURNING id, stock;

-- delete expired sessions and get their user_id
DELETE FROM sessions WHERE expires_at < now()
RETURNING user_id;
```

The three examples above:

1. **Insert**: get the `id` and `created_at` that the database created automatically.
2. **Update**: get the `stock` after it was reduced. If the stock was below 2, no row changes, so the result is empty.
3. **Delete**: get the `user_id` of the deleted sessions.

`RETURNING *` returns every column.

## Upsert: `ON CONFLICT`

**Upsert** means: try to insert, but if the data already exists (it clashes with a `UNIQUE` column), do something else. The choices are: just skip it (`DO NOTHING`), or update the existing row (`DO UPDATE`).

A real example: a products table with a unique `sku` column. You import product `P-001`. If `P-001` does not exist yet, create it. If it already exists, update its price.

```sql
-- the examples below assume products has a column: sku TEXT UNIQUE
-- ignore if it already exists (like INSERT IGNORE, but only for unique conflicts)
INSERT INTO categories (name) VALUES ('Makanan')
ON CONFLICT (name) DO NOTHING;

-- update if it already exists. EXCLUDED = the row that failed to insert
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE  -- if the sku exists, update the old row
SET name = EXCLUDED.name,  -- use the name and price from the new data
    price = EXCLUDED.price;

-- count views per product per day: insert 1 or add 1
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE
SET views = product_views.views + 1;  -- add 1 to the existing view count

-- update the price only if it changed
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE SET price = EXCLUDED.price
WHERE products.price <> EXCLUDED.price;  -- skip when old price = new price

-- name the constraint instead of the columns
ON CONFLICT ON CONSTRAINT products_sku_key DO NOTHING
```

What each example does:

- **`DO NOTHING`**: if the `Makanan` category already exists, the insert is skipped with no error.
- **`DO UPDATE SET ... EXCLUDED`**: `EXCLUDED` is the row that **we tried to insert** but which failed because of the clash. So `EXCLUDED.price` = the new price (16000), while `products.price` = the old price already stored.
- **Counter**: if there is no row for product 1 today yet, create it with `views = 1`. If there is, add 1.
- **With `WHERE`**: update only if the price really changed. If it is the same, nothing is written.
- **`ON CONSTRAINT`**: you can also name the constraint instead of the column.

| MySQL | PostgreSQL |
| --- | --- |
| `INSERT IGNORE` | `ON CONFLICT DO NOTHING` |
| `ON DUPLICATE KEY UPDATE c = VALUES(c)` | `ON CONFLICT (column) DO UPDATE SET c = EXCLUDED.c` |
| `REPLACE INTO` | does not exist, use `ON CONFLICT DO UPDATE` |

Note: MySQL's `INSERT IGNORE` ignores many kinds of errors. `ON CONFLICT DO NOTHING` only ignores clashes on unique columns.

**Gotcha:** the columns written in `ON CONFLICT (...)` must have a `UNIQUE` constraint or unique index that **matches exactly**. If there is none, the query fails.

### Old value vs new value: `EXCLUDED`

Inside `ON CONFLICT ... DO UPDATE` there are two versions of the row you can use:

- **The old value**, already stored in the table: write it with the table name, e.g. `products.price`.
- **The new value**, the one you tried to insert: write it with `EXCLUDED`, e.g. `EXCLUDED.price`.

Say `P-001` already exists with price `15000`, and we send price `16000`:

```sql
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE
SET price = EXCLUDED.price;  -- price becomes 16000 (the new value)
```

| `SET` part | What it uses | Result |
| --- | --- | --- |
| `price = products.price` | old value in the table | stays `15000`, nothing changes |
| `price = EXCLUDED.price` | new value from `VALUES` | becomes `16000` |
| `price = products.price + EXCLUDED.price` | old value + new value | becomes `31000` |

`EXCLUDED` is a **built-in name** in PostgreSQL, so you can use it right away without creating it. That is different from MySQL, where you write the `AS new` alias yourself.

**Gotcha: a column name without the table name.** On the right side of `=`, writing just `price` is an error. PostgreSQL can't tell whether you mean the old price (`products.price`) or the new one (`EXCLUDED.price`):

```sql
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE
SET price = price + 1;  -- which price: old or new?
-- ERROR: column reference "price" is ambiguous
```

On the left side of `=` (the column being changed), just write the column name: `SET price = ...`. This rule is also why the counter example above writes `product_views.views + 1`, not `views + 1`.

A long table name can be shortened with an alias:

```sql
-- p = the old row already stored, EXCLUDED = the new row
INSERT INTO products AS p (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE
SET price = p.price + EXCLUDED.price;  -- old price + new price
```

Compared with MySQL:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Old value | `price` | `products.price` (or the table alias) |
| New value | `new.price`, after writing `AS new` | `EXCLUDED.price`, available right away |

Don't confuse it with `NEW` and `OLD` in triggers (chapter 14). Those are built-in names too, but only inside a trigger function.

## `MERGE` (PostgreSQL 15+)

`MERGE` is a standard SQL command for **syncing** one table with a source table. For example: product data from a supplier is first loaded into a `staging_products` table, then matched into the `products` table.

```sql
-- sync products with the contents of staging_products
MERGE INTO products p
USING staging_products s ON p.sku = s.sku  -- match rows by sku
WHEN MATCHED AND s.deleted THEN DELETE  -- exists but marked deleted: delete it
WHEN MATCHED THEN UPDATE SET price = s.price, stock = s.stock  -- exists: update price and stock
-- not there yet: insert a new product
WHEN NOT MATCHED THEN INSERT (sku, name, price, stock) VALUES (s.sku, s.name, s.price, s.stock);
```

How to read it, for each row in `staging_products`:

- if its `sku` exists in `products` and it is marked `deleted`: delete
- if its `sku` exists: update the price and stock
- if its `sku` does not exist yet: insert a new row

**Which one to use:** for upserting one row from an application, `ON CONFLICT` is still simpler. `ON CONFLICT` is also safe when several inserts for the same data happen at the same time.

## `UPDATE`

Changes existing data. The syntax is the same as in MySQL:

```sql
UPDATE products SET category = 'Makanan' WHERE id = 1;  -- change the category of product 1

-- raise all food prices by 10% and record the change time
UPDATE products
SET price = price * 1.10, updated_at = now()
WHERE category = 'Makanan';

UPDATE products SET category = 'Minuman' WHERE id IN (26, 27);  -- recategorize products 26 and 27
UPDATE products SET category = 'Minuman' WHERE id = ANY(ARRAY[26, 27]);  -- array, convenient from an application
```

The last line uses `= ANY(ARRAY[...])`, meaning "the id equals one of the items in the array". The result is the same as `IN (26, 27)`, but it is handy from an application: you send one parameter holding the list of ids, instead of building `IN (?, ?, ?)` yourself.

### Updating with another table: `UPDATE ... FROM`

Used when the update condition depends on another table. Example: cancel every `PENDING` order of a blocked user.

- **In MySQL**: `UPDATE orders o JOIN users u ON ... SET ...`
- **In PostgreSQL**: the other table goes in `FROM`, and the join condition goes in `WHERE`.

```sql
-- MySQL: UPDATE orders o JOIN users u ON ... SET ...
-- cancel PENDING orders of blocked users
UPDATE orders o
SET status = 'CANCELLED'
FROM users u  -- the other table used in the condition
WHERE u.id = o.user_id  -- join condition: the order's owner
  AND u.is_blocked = true
  AND o.status = 'PENDING';
```

**Gotcha:** the table being updated (`orders`) is **not** written again in `FROM`. Only the other table (`users`) goes in `FROM`.

### Many rows with different values

Example: product 1's price becomes 16000 and product 2's becomes 21000, in one query. The trick is to build a "small table" from `VALUES`, then update with `FROM`:

```sql
-- update several products, each to a different price
UPDATE products AS p
SET price = v.price
FROM (VALUES (1, 16000), (2, 21000)) AS v(id, price)  -- small table of (id, new price) pairs
WHERE p.id = v.id;  -- match each product to its row in the small table
```

`(VALUES (1, 16000), (2, 21000)) AS v(id, price)` is a temporary table with two rows and the columns `id` and `price`.

## `DELETE`

Deletes data:

```sql
DELETE FROM products WHERE id = 9;  -- delete product 9

-- delete based on another table: DELETE ... USING
-- delete read records for notifications before 2025
DELETE FROM notification_read nr
USING notification n  -- the other table used in the condition
-- join condition + only notifications before 2025
WHERE n.id = nr.notification_id AND n.created_at < '2025-01-01';
```

To delete based on another table, PostgreSQL uses `DELETE ... USING`. It works like `UPDATE ... FROM`: the other table goes in `USING`, the join condition in `WHERE`. The example above deletes the "already read" records for notifications created before 2025.

**`DELETE ... LIMIT` does not exist** in PostgreSQL. Yet deleting millions of rows in one go can put heavy load on the database. The way to delete a little at a time (for example 10,000 rows per run) is with a subquery:

```sql
-- delete at most 10,000 old logs per run
DELETE FROM user_logs
WHERE id IN (
    SELECT id FROM user_logs  -- pick the ids of old logs to delete
    WHERE created_at < '2025-01-01'
    ORDER BY id
    LIMIT 10000  -- limit to 10,000 rows per run
);
```

Run it repeatedly until no more rows are deleted.

## No safe update mode

- **MySQL** has `SQL_SAFE_UPDATES`, which rejects an `UPDATE`/`DELETE` without a `WHERE` that uses a key.
- **PostgreSQL** has **no** such safety net. `UPDATE products SET price = 0;` without `WHERE` changes **every** row immediately.

A safe habit: run changes inside a transaction, look at the result, then decide.

```sql
BEGIN;      -- start a transaction
UPDATE products SET price = price * 1.1 WHERE category = 'Makanan' RETURNING id, price;  -- check the result
ROLLBACK;   -- undo the change (or COMMIT if it is correct)
```

The steps:

1. `BEGIN` starts a transaction.
2. `UPDATE ... RETURNING` shows exactly which rows changed and their new values.
3. If something is wrong, `ROLLBACK` (cancel). If it is right, `COMMIT` (save).

In `psql`, two habits also help: run every change inside `BEGIN`, and set `\set ON_ERROR_ROLLBACK interactive`. This setting means one failed command does not ruin the whole transaction, so you can fix the command and carry on.
