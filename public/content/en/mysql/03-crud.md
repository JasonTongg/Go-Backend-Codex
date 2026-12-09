There are three commands for changing what is inside a table:

- `INSERT`: add new rows.
- `UPDATE`: change existing rows.
- `DELETE`: remove rows.

## `INSERT`

`INSERT` puts new rows into a table. You name the columns to fill, then give the values in the same order.

```sql
-- one row, listing the columns
INSERT INTO products (id, name, price, quantity)
VALUES ('p0001', 'Mie Ayam Original', 15000, 100);

-- many rows at once (much faster than many separate INSERTs)
INSERT INTO products (id, name, description, price, quantity) VALUES
    ('p0003', 'Nasi Goreng Spesial', 'Nasi goreng dengan telur', 18000, 500),
    ('p0004', 'Mie Goreng Jawa', 'Mie goreng dengan ayam', 17000, 450),
    ('p0005', 'Ayam Geprek', NULL, 22000, 350);
```

- Columns you don't list are filled automatically: with their `DEFAULT` value, or `NULL`, or the `AUTO_INCREMENT` number. But if that column is `NOT NULL` and has no default, the insert fails.
- **Always write the column list.** `INSERT INTO products VALUES (...)` without a column list depends on the column order in the table. As soon as a new column is added, the order shifts and this query breaks.
- Text (strings) goes in single quotes `'...'`. MySQL also accepts double quotes by default, but single quotes are standard SQL and work in every database.

### Insert from a query result

Instead of typing values one by one, you can put the result of a `SELECT` straight into another table. The example below moves old orders into an archive table.

```sql
-- copy orders from before 2025 into the archive table
INSERT INTO order_archive (id, user_id, total_amount)
SELECT id, user_id, total_amount
FROM orders
WHERE ordered_at < '2025-01-01';
```

### Upsert: insert, or update if it already exists

**Upsert** = update + insert. It means: "if the data is not there yet, add it. If it is already there, just update it." For example a product view counter: the first view creates a new row, later views just add to the number.

"Already there" here means the primary key value or a `UNIQUE` column value is already used by another row.

```sql
-- if the primary key / unique key collides, run an UPDATE
INSERT INTO product_stats (product_id, view_count)
VALUES ('p0001', 1)
ON DUPLICATE KEY UPDATE view_count = view_count + 1;

-- MySQL 8.0.19+: refer to the new values through an alias
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000) AS new
ON DUPLICATE KEY UPDATE name = new.name, price = new.price;

-- p0001 already exists: this row is skipped with no error
INSERT IGNORE INTO product_stats (product_id, view_count) VALUES ('p0001', 1);

-- old p0001 is deleted first, then the new row goes in: view_count = 1
REPLACE INTO product_stats (product_id, view_count) VALUES ('p0001', 1);
```

In the first example: if `p0001` is not in `product_stats` yet, a new row is created with `view_count = 1`. If it is already there, its `view_count` goes up by 1.

There are a few variants, and the difference is what happens when the key already exists:

| Variant | If the key already exists |
| --- | --- |
| `INSERT` | `Duplicate entry` error |
| `INSERT IGNORE` | the row is silently skipped (other errors also become warnings, be careful) |
| `INSERT ... ON DUPLICATE KEY UPDATE` | the old row is updated |
| `REPLACE INTO` | the old row is **deleted**, then a new one is inserted. Delete triggers and `ON DELETE CASCADE` also run |

Use `ON DUPLICATE KEY UPDATE` for upserts. Avoid `REPLACE` on tables referenced by foreign keys, because deleting the old row can also delete data in other tables.

### `AS new` in an upsert

Inside `ON DUPLICATE KEY UPDATE`, a plain column name such as `price` refers to the **old value** already in the table. To use the **new value** you were trying to insert, first name the new row with `AS new`, then write `new.price`.

Say `p0001` already exists with price `15000`, and we send price `16000`:

```sql
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000) AS new
ON DUPLICATE KEY UPDATE price = new.price;  -- price becomes 16000 (the new value)
```

| `UPDATE` part | `price` refers to | Result |
| --- | --- | --- |
| `price = price` | old value in the table | stays `15000`, nothing changes |
| `price = new.price` | new value from `VALUES` | becomes `16000` |
| `price = price + new.price` | old value + new value | becomes `31000` |

You don't need `AS new` when the update doesn't use the new value, like the view counter above (`view_count = view_count + 1`).

`new` is **not a built-in keyword**. It is just an alias you create yourself with `AS`, and it only exists inside that one `INSERT` statement. Without `AS new`, writing `new.price` is an error:

```sql
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000)
ON DUPLICATE KEY UPDATE price = new.price;  -- no AS new
-- ERROR 1054: Unknown column 'new.price' in 'field list'
```

Since it is only an alias, any name works, as long as it matches the name after `AS`:

```sql
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000) AS incoming
ON DUPLICATE KEY UPDATE price = incoming.price;  -- 'incoming' matches the AS name
```

A few things to remember:

- `AS new` needs MySQL 8.0.19 or later. The old way is `price = VALUES(price)`, which still works but has been deprecated since MySQL 8.0.20.
- Don't confuse it with `NEW` in triggers (chapter 14). Inside a trigger, `NEW.price` and `OLD.price` really are built-in keywords, so they work without any `AS`.
- In PostgreSQL the equivalent is `EXCLUDED.price` in `ON CONFLICT ... DO UPDATE`, also with no `AS` needed.

## `UPDATE`

`UPDATE` changes existing rows. The pattern is: `UPDATE table SET column = new_value WHERE condition`. The `WHERE` part decides which rows change.

**Important:** without `WHERE`, **every** row in the table changes.

```sql
-- set the category for one product only (p0001)
UPDATE products
SET category = 'Makanan'
WHERE id = 'p0001';

-- several columns
UPDATE products
SET category = 'Makanan', description = 'dapat diskon'
WHERE id = 'p0002';

-- new value computed from the old value
UPDATE products
SET price = price + 1000, quantity = quantity - 1
WHERE quantity < 200;

-- many ids at once
UPDATE products SET id_category = 'c0002' WHERE id IN ('p0026', 'p0027');

-- 10% increase for one category
UPDATE products
SET price = price + price * 10 / 100
WHERE category_id = 3;
```

Look at `SET price = price + 1000`: the new value is calculated from the old value in that same row. If the old price was 15000, the result is 16000.

### Update with a join

Sometimes the condition for changing a row lives in **another table**. For example: cancel orders that belong to blocked users. The order status is in the `orders` table, but the blocked flag is in the `users` table. With `JOIN`, both tables can be used in one `UPDATE`. (JOIN is covered fully in chapter 8.)

```sql
-- cancel PENDING orders belonging to blocked users
UPDATE orders o
JOIN users u ON u.id = o.user_id   -- link each order to its owner
SET o.status = 'CANCELLED'
WHERE u.is_blocked = TRUE AND o.status = 'PENDING';
```

### `CASE` inside `UPDATE`

`CASE` is used when you want to change many rows to **different** values in one statement. Read it as: "if the id is `p0001` make it 16000, if `p0002` make it 21000, otherwise keep the old price".

```sql
-- give two products different prices in one statement
UPDATE products
SET price = CASE id
    WHEN 'p0001' THEN 16000
    WHEN 'p0002' THEN 21000
    ELSE price          -- otherwise keep the price (without this it becomes NULL)
END
WHERE id IN ('p0001', 'p0002');
```

`ELSE price` matters. Without it, rows that match no `WHEN` would be set to `NULL`.

## `DELETE`

`DELETE` removes rows. Just like `UPDATE`, without `WHERE` **every** row is deleted.

```sql
DELETE FROM products WHERE id = 'p0009'; -- delete one product by id

-- delete 'read' marks for old notifications (condition is in another table)
DELETE nr FROM notificationread nr
JOIN notification n ON n.id = nr.notification_id  -- get the notification's date
WHERE n.create_at < '2025-01-01';

-- delete at most N rows (useful for deleting in batches on large tables)
DELETE FROM user_logs WHERE created_at < '2025-01-01' ORDER BY id LIMIT 10000;
```

`LIMIT` in `DELETE` is useful for very large tables. Deleting millions of rows at once can keep the table locked for a long time. It is safer to delete a little at a time, for example 10,000 rows per run, repeated until done.

## Safe update mode

MySQL Workbench turns on `sql_safe_updates` by default. It is a safety catch so you don't accidentally change or delete a whole table. In this mode, `UPDATE`/`DELETE` is refused if its `WHERE` does not use a key column (or there is no `LIMIT`):

```text
Error Code: 1175. You are using safe update mode and you tried to update a table
without a WHERE that uses a KEY column.
```

If you are really sure, you can turn the safety catch off for a moment:

```sql
SET SQL_SAFE_UPDATES = 0; -- turn off for this session
UPDATE products SET stock = 45 WHERE name = 'Kaos Polos Black'; -- WHERE is not a key
SET SQL_SAFE_UPDATES = 1; -- turn it back on
```

A better way: change the query to use the primary key. Look up the id first, then use `WHERE id = ...`.

## Safe habits before `UPDATE`/`DELETE`

An `UPDATE` or `DELETE` that hits the wrong rows is hard to undo. Get used to these steps:

1. First run a `SELECT` with **exactly the same** `WHERE`. Check how many rows come back and whether they are the right ones.
2. Run it inside a **transaction**. A transaction keeps changes from being permanent until you say `COMMIT`. Check the result first, then `COMMIT` (or `ROLLBACK` to undo if it is wrong).

```sql
START TRANSACTION;           -- start a transaction: changes are not permanent yet
DELETE FROM guestbooks WHERE email = 'eko@gmail.com'; -- delete messages from this email
SELECT * FROM guestbooks;    -- check whether the result looks right
ROLLBACK;                    -- undo everything; use COMMIT if it is correct
```

3. Watch the `N row(s) affected` message (how many rows were hit). If the number is far from what you expected, roll back.
