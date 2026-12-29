This chapter collects the features that **only exist in PostgreSQL**, meaning features with no counterpart in the MySQL notes. Topics that MySQL also has (select, joins, regular indexes, transactions, and so on) stay in chapters 1–15, together with their syntax differences. So if you already know MySQL, chapters 1–15 will feel familiar, and this chapter holds the things that are truly new.

Each section stands on its own, so you can read them in any order. Under every heading there is a note on which chapter it relates to.

What's in this chapter:

- **Data types and setup:** PostgreSQL-specific types, extensions, sequences, DDL inside a transaction
- **Writing data:** `RETURNING`, `MERGE`
- **Queries:** `DISTINCT ON`, `date_trunc`
- **Constraints and indexes:** `NOT VALID`, `EXCLUDE`, `CREATE INDEX CONCURRENTLY`, partial/expression/covering indexes, index types, trigrams
- **Joins and arrays:** `FULL OUTER JOIN`, `LATERAL`, the array type, arrays as a junction-table replacement
- **CTEs and series:** `MATERIALIZED`, writable CTEs, `generate_series`, `ARRAY(...)` and `VALUES`
- **Window functions:** `FILTER` in a window
- **Locks:** advisory locks
- **Views, functions, and triggers:** materialized views, volatility, functions that return a table, transition tables, `LISTEN`/`NOTIFY`
- **Security and maintenance:** Row Level Security, statistics and `VACUUM`

## PostgreSQL-specific types

*Related to chapter 1, Introduction, Schemas & Data Types.*

These types do not exist in MySQL, or they exist but work differently.

| Type | Example | Notes |
| --- | --- | --- |
| `BOOLEAN` | `true`, `false` | a real boolean. In MySQL, `BOOLEAN` is really a 0/1 number |
| `UUID` | `gen_random_uuid()` | a random 128-bit ID. The function to make one is built in since PG 13 |
| `JSONB` / `JSON` | `'{"a":1}'` | covered in chapter 11 |
| array | `TEXT[]`, `INTEGER[]` | one column holding a list of values. Written `'{promo,new}'` or `ARRAY['promo','new']` |
| `ENUM` | `CREATE TYPE order_status AS ENUM ('PENDING','PAID')` | create the type first, then use it in a column |
| `INET`, `CIDR` | `'192.168.1.10'` | IP addresses |
| `TSVECTOR` | `to_tsvector('indonesian', nama)` | for fulltext search, covered in chapter 7 |
| `BYTEA` | | binary data (files, images, etc.) |

Examples of the types in the table above:

```sql
CREATE TABLE users (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),  -- random ID
    is_active  BOOLEAN NOT NULL DEFAULT true,   -- a real true / false
    settings   JSONB NOT NULL DEFAULT '{}',     -- JSON data, can be indexed
    raw_signup JSON,                            -- JSON stored as is
    tags       TEXT[] NOT NULL DEFAULT '{}',    -- a list of labels
    last_ip    INET,                            -- one IP address
    office_net CIDR,                            -- one IP network
    search     TSVECTOR,                        -- for fulltext search
    avatar     BYTEA                            -- profile picture file
);
-- fill some of the columns above
INSERT INTO users (tags, last_ip, office_net, settings)
VALUES (ARRAY['promo','new'], '192.168.1.10', '10.0.0.0/24', '{"a":1}');
```

### ENUM: works differently from MySQL

- **In MySQL**, the list of ENUM values is written right in the column: `status ENUM('pending','success')`.
- **In PostgreSQL**, an ENUM is **its own type**. Create the type first with `CREATE TYPE`, then use that type name in the column.

```sql
-- in PostgreSQL, an ENUM is a separate type
-- create an ENUM type with the 4 allowed statuses
CREATE TYPE payment_status AS ENUM ('pending', 'success', 'failed', 'refunded');
-- the status column uses that type, defaulting to 'pending'
CREATE TABLE payments (status payment_status NOT NULL DEFAULT 'pending');
ALTER TYPE payment_status ADD VALUE 'processing';  -- add a new value to the ENUM
```

**Gotcha:** an `ENUM` value cannot be removed without recreating the type. Renaming a value is still possible, with `ALTER TYPE ... RENAME VALUE`. That is why many teams choose `TEXT` + `CHECK (status IN (...))` instead of `ENUM`. That way, adding or removing a value only means changing the `CHECK`.

## Extensions

*Related to chapter 1, Introduction, Schemas & Data Types.*

An **extension** is an add-on feature you can install in PostgreSQL, like a plugin. Extensions are installed **per database**, so if you have two databases, install it in each one.

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;             -- index for LIKE '%word%'
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;  -- query statistics (needs a server setting)
CREATE EXTENSION IF NOT EXISTS citext;              -- case-insensitive text type
SELECT * FROM pg_extension;                         -- see which extensions are installed
```

- `pg_trgm`: creates indexes that can speed up `LIKE '%word%'` searches.
- `pg_stat_statements`: records query statistics (which queries are slowest, most frequent, etc.). Needs an extra setting on the server.
- `citext`: a text type that ignores case, so `'Mouse'` and `'mouse'` are treated as equal.
- `SELECT * FROM pg_extension;`: see which extensions are already installed.

## Sequence: a number-dispensing machine

*Related to chapter 2, Creating & Altering Tables.*

Behind the scenes, identity and `SERIAL` both use a **sequence**. A sequence is a separate object whose job is to hand out numbers in order, like the queue ticket machine at a bank: each time you ask, the next number comes out.

You can also create a sequence yourself, for example for invoice numbers that start at 1000:

```sql
CREATE SEQUENCE invoice_number_seq START 1000;  -- create a sequence starting at 1000
SELECT nextval('invoice_number_seq');   -- take the next number: 1000, 1001, ...
SELECT currval('invoice_number_seq');   -- see the last number taken in this session
SELECT setval('invoice_number_seq', 5000);  -- force the sequence to jump to 5000

-- find the sequence used by products.id
SELECT pg_get_serial_sequence('products', 'id');
```

- `nextval`: take the next number.
- `currval`: see the last number taken **in this session (connection)**.
- `setval`: force the sequence to jump to a certain number.
- `pg_get_serial_sequence`: find the name of the sequence used by a column.

**Getting the id you just created:** the best way is `INSERT ... RETURNING id` (covered in the `RETURNING` section of this chapter), not `currval`. If you want the direct equivalent of MySQL's `LAST_INSERT_ID()`, use `lastval()`.

> **Gotcha:** if you insert data by hand with specific ids (for example from an import), the sequence **does not move forward**. For example, the imported data has ids 1 to 500, but the sequence is still at 1. The next insert gets id 1 again and fails with a *duplicate key* error. Fix it by moving the sequence to the largest id: `SELECT setval(pg_get_serial_sequence('products','id'), (SELECT MAX(id) FROM products));`.

## DDL inside a transaction

*Related to chapter 2, Creating & Altering Tables.*

This is one of PostgreSQL's big advantages over MySQL.

- **In MySQL**, a command like `ALTER TABLE` is permanent right away, even inside a transaction. It cannot be undone.
- **In PostgreSQL**, almost all DDL **can be rolled back**.

```sql
BEGIN;                                               -- start a transaction
ALTER TABLE products ADD COLUMN sku TEXT;            -- add the sku column
UPDATE products SET sku = 'SKU-' || id;              -- fill sku from the id, e.g. SKU-1
ALTER TABLE products ALTER COLUMN sku SET NOT NULL;  -- make sku required
-- something wrong?
ROLLBACK;   -- undo everything: the sku column never existed
```

After `ROLLBACK`, everything goes back to how it was, as if the `sku` column was never created.

Why does this matter? Because it makes **migrations** (scripts that change the database structure) much safer. If step 3 fails, steps 1 and 2 are undone too. The database is not left half-finished.

**Exceptions:** `CREATE DATABASE`, `DROP DATABASE`, `CREATE INDEX CONCURRENTLY`, and `VACUUM` cannot run inside a transaction.

## `RETURNING`: get the result right away

*Related to chapter 3, Insert, Update, Delete & Upsert.*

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

## `MERGE` (PostgreSQL 15+)

*Related to chapter 3, Insert, Update, Delete & Upsert.*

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

## `DISTINCT ON`: one row per group

*Related to chapter 4, Select, ILIKE & Limit.*

A common problem: "get the **latest** payment of each customer" or "get the **most expensive** product in each category". The answer is not one number (like `MAX`) but **one whole row** per group. `DISTINCT ON` is a PostgreSQL-only feature for this.

**An analogy:** students from several classes line up, **one line per class**. In each line, the tallest stands at the front. Then the teacher takes **the person at the front** of every line. The result: one student per class, the tallest one.

- "One line per class" = `DISTINCT ON (class)`.
- "Tallest at the front" = `ORDER BY class, height DESC`.
- "Take the one at the front" = what `DISTINCT ON` does.

**Data:**

`payments`

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | 2026-03-01 09:00 |
| 2 | 2 | 30000 | 2026-03-01 10:00 |
| 3 | 1 | 30000 | 2026-03-03 08:00 |
| 4 | 2 | 50000 | 2026-03-03 11:00 |
| 5 | 1 | 30000 | 2026-03-04 15:00 |
| 6 | 2 | 20000 | 2026-03-04 16:00 |

```sql
-- the latest payment for each customer
SELECT DISTINCT ON (customer_id) customer_id, id, amount, created_at  -- one row per customer
FROM payments
ORDER BY customer_id, created_at DESC;  -- newest first, so that one is kept
```

**How it works**, in two steps:

1. **Sort** by `ORDER BY`: group by `customer_id`, then within each customer put the newest payment on top.
2. **Take the first row** of each `customer_id` and drop the rest.

After step 1 the data looks like this. The ticked rows are the ones step 2 keeps:

| customer_id | id | amount | created_at | kept? |
| --- | --- | --- | --- | --- |
| 1 | 5 | 30000 | 2026-03-04 15:00 | ✅ |
| 1 | 3 | 30000 | 2026-03-03 08:00 | |
| 1 | 1 | 50000 | 2026-03-01 09:00 | |
| 2 | 6 | 20000 | 2026-03-04 16:00 | ✅ |
| 2 | 4 | 50000 | 2026-03-03 11:00 | |
| 2 | 2 | 30000 | 2026-03-01 10:00 | |

**Result:** the two ticked rows: customer 1 → payment id 5 (30000) and customer 2 → payment id 6 (20000).

**`ORDER BY` decides which row is kept.** Change it to `ORDER BY customer_id, amount DESC` and the front row becomes the **largest** payment, so the result is customer 1 → id 1 (50000) and customer 2 → id 4 (50000).

Another example with the same pattern:

```sql
-- the most expensive product in each category
SELECT DISTINCT ON (category) category, name, price  -- one row per category
FROM products
ORDER BY category, price DESC;  -- most expensive first, so that one is kept
```

**How it differs from plain `DISTINCT`:** `DISTINCT` removes rows that are **identical in every column**. `SELECT DISTINCT customer_id FROM payments` does give 1 and 2, but it cannot also show the `id`, `amount` and `created_at` of the latest payment. Add those columns and `DISTINCT` returns all six rows, because no two rows are identical.

**Rules and traps:**

- **The columns in `DISTINCT ON (...)` must be the first columns in `ORDER BY`.** Otherwise PostgreSQL refuses with the error `SELECT DISTINCT ON expressions must match initial ORDER BY expressions`.
- **Always add the sorting column after them** (`created_at DESC`, `price DESC`). Without it, which row is kept from each group is unpredictable.
- **If ties are possible**, add a tie-breaker, for example `ORDER BY customer_id, created_at DESC, id DESC`, so the result is always the same.
- **Only one row per group.** For "the last 3 payments per customer", use `ROW_NUMBER()` (the Window Functions chapter) or `LATERAL ... LIMIT 3` (the `LATERAL` section of this chapter).

MySQL has no `DISTINCT ON`. There, this case is written with `ROW_NUMBER()` + a subquery, so it is much longer. A full example with MySQL, PostgreSQL, and GORM solutions is in [SQL Tips & Tricks](#tips-sql--ranking-top-n), trick 11.

## `date_trunc` from zero

*Related to chapter 5, Built-in Functions, Casts & CASE.*

Imagine you have a pile of shopping receipts and want to file them **by month**. You prepare one envelope per month and label each envelope with the **first day of that month**. A receipt from March 17 goes into the "March 1" envelope, and a receipt from March 31 goes into the "March 1" envelope too.

`date_trunc` is the one writing those envelope labels. It **cuts off** every part of the time that is smaller than the unit you choose and fills it with the earliest value.

How to write it:

```sql
date_trunc('unit', date_column)
```

The unit is written as text (in quotes). These are the results for the same moment, `2026-03-17 14:22:45` (a Tuesday), with different units:

| unit | `date_trunc` result | meaning |
| --- | --- | --- |
| `'year'` | 2026-01-01 00:00:00 | start of the year |
| `'quarter'` | 2026-01-01 00:00:00 | start of the quarter (Q1 = Jan–Mar) |
| `'month'` | 2026-03-01 00:00:00 | start of the month |
| `'week'` | 2026-03-16 00:00:00 | the Monday of that week |
| `'day'` | 2026-03-17 00:00:00 | start of the day (00:00) |
| `'hour'` | 2026-03-17 14:00:00 | start of the hour |
| `'minute'` | 2026-03-17 14:22:00 | start of the minute |

The pattern: every part **to the right of** the chosen unit is reset (month and day become 01, hour/minute/second become 00).

**Why is this useful?** After cutting, every time in the same month has **exactly the same** value, so the rows can be grouped with `GROUP BY`.

**Data:**

`payments`

| id | amount | created_at |
| --- | --- | --- |
| 1 | 50000 | 2026-02-10 09:00 |
| 2 | 30000 | 2026-02-25 18:30 |
| 3 | 20000 | 2026-03-01 08:15 |
| 4 | 40000 | 2026-03-17 14:22 |
| 5 | 10000 | 2026-03-31 23:59 |

```sql
-- total payments per month
SELECT date_trunc('month', created_at) AS month, SUM(amount) AS total
FROM payments
GROUP BY 1      -- 1 = the first column in SELECT (month)
ORDER BY 1;
```

Step 1, every `created_at` is cut down to the start of its month (it gets its envelope label):

| id | created_at | `date_trunc('month', created_at)` |
| --- | --- | --- |
| 1 | 2026-02-10 09:00 | 2026-02-01 00:00 |
| 2 | 2026-02-25 18:30 | 2026-02-01 00:00 |
| 3 | 2026-03-01 08:15 | 2026-03-01 00:00 |
| 4 | 2026-03-17 14:22 | 2026-03-01 00:00 |
| 5 | 2026-03-31 23:59 | 2026-03-01 00:00 |

Step 2, rows with the same label are added up.

**Result:**

| month | total |
| --- | --- |
| 2026-02-01 00:00:00 | 80000 |
| 2026-03-01 00:00:00 | 70000 |

If you change `'month'` to `'day'`, every date becomes its own group. Change it to `'week'` and the groups are weeks (Monday to Sunday).

**For tidy output:** the `date_trunc` result is still a full timestamp with `00:00:00`. To show just the date, add `::date` (`date_trunc('month', created_at)::date` → `2026-03-01`). For text like `2026-03`, wrap it in `to_char(..., 'YYYY-MM')`.

**Things to remember:**

1. **Group with `date_trunc`, not `to_char`.** The `date_trunc` result is a time, so it always sorts correctly. `to_char(created_at, 'Mon YYYY')` gives text, which sorts like a dictionary, so `Apr 2026` comes before `Mar 2026`.
2. **Don't use `date_trunc` in `WHERE` to filter.** `WHERE date_trunc('month', created_at) = '2026-03-01'` stops the index on `created_at` from being used. Write the range directly: `WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'`.
3. **Months with no data will not show up.** If empty months must still appear with 0, combine it with `generate_series` (see [SQL Tips & Tricks](#tips-sql--laporan-tanggal), trick 19).
4. **A `timestamptz` column is cut using the session time zone.** "Start of day" in Jakarta is not the same as "start of day" in UTC. If you need a specific zone, pass it as the third argument: `date_trunc('day', created_at, 'Asia/Jakarta')`.

MySQL has no `date_trunc`. The equivalent is `DATE_FORMAT(created_at, '%Y-%m-01')` for the start of the month, or `DATE(created_at)` for the start of the day. The monthly total example with MySQL, PostgreSQL, and GORM solutions is in [SQL Tips & Tricks](#tips-sql--laporan-tanggal), trick 18.

## Adding a constraint to a big table without a long lock (advanced)

*Related to chapter 7, Constraints, Indexes & Full-Text Search.*

The problem: adding an FK to a table with millions of rows makes the database check all the old data. During that check, the table is locked and the application cannot write. The fix is to split it into two steps:

```sql
ALTER TABLE orders ADD CONSTRAINT fk_orders_users
    FOREIGN KEY (user_id) REFERENCES users (id) NOT VALID;     -- fast, applies only to new data
ALTER TABLE orders VALIDATE CONSTRAINT fk_orders_users;        -- checks existing data without blocking writes
```

1. `NOT VALID`: the constraint is active right away for new data, but old data is not checked yet. This step is fast.
2. `VALIDATE CONSTRAINT`: check the old data. During this step, the application can still write to the table.

## `EXCLUDE`: no overlaps allowed (advanced)

*Related to chapter 7, Constraints, Indexes & Full-Text Search.*

`UNIQUE` can only reject values that are **exactly the same**. But there are cases like room bookings: room A from 09–11 and room A from 10–12 are not exactly the same, but they **clash**. `EXCLUDE` can reject this kind of thing:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;   -- lets a plain column (room_id) be used in a GiST index

-- room booking table that rejects overlapping bookings
CREATE TABLE room_bookings (
    room_id INT NOT NULL,
    during  TSTZRANGE NOT NULL,   -- the booking time range, e.g. 09:00 to 11:00
    EXCLUDE USING gist (room_id WITH =, during WITH &&)   -- same room + overlapping time = rejected
);
```

How to read it: reject a new row if its `room_id` is the same (`=`) **and** its time range overlaps (`&&`). `TSTZRANGE` is a "time range" type, for example from 09:00 to 11:00. The `btree_gist` extension is needed so a normal column like `room_id` can also be used in a GiST index.

## `CREATE INDEX CONCURRENTLY`

*Related to chapter 7, Constraints, Indexes & Full-Text Search.*

The problem: a normal `CREATE INDEX` **blocks** `INSERT`/`UPDATE`/`DELETE` on that table until the index is finished. On a big table, that can mean the application cannot save data for several minutes. In production, use `CONCURRENTLY`:

```sql
-- build the index without blocking INSERT/UPDATE/DELETE on the table
CREATE INDEX CONCURRENTLY idx_payments_created_at ON payments (created_at);
DROP INDEX CONCURRENTLY idx_payments_created_at;   -- remove the index without blocking writes
```

- **The upside:** the table can still be written to while the index is being built.
- **The downside:** it is slower.
- It **cannot** run inside a transaction.
- **Gotcha:** if it fails halfway, the index is left in an `INVALID` state. It must be dropped and created again.

## PostgreSQL-specific indexes

*Related to chapter 7, Constraints, Indexes & Full-Text Search.*

The following index types do not exist (or are limited) in MySQL.

### Partial index: only some rows

A **partial index** only holds the rows that match a `WHERE` condition. The index becomes smaller and faster.

```sql
-- index only for pending payments (small and fast)
CREATE INDEX idx_payments_pending ON payments (created_at) WHERE status = 'pending';

-- unique only among rows that are not deleted (soft delete)
CREATE UNIQUE INDEX uq_users_email_active ON users (email) WHERE deleted_at IS NULL;
```

- **Example 1:** out of millions of payments, maybe only hundreds are `pending`. This index only holds the pending ones, so it is small and fast for a query like "get the oldest pending payments".
- **Example 2 (soft delete):** deleted users are not really deleted, they just get a date in `deleted_at`. With this index, email must be unique **only among users who are still active**. A deleted user may have the same email as a new user.

### Expression index

An **expression index** is an index on the result of a formula, not on the raw column. For example an index on `lower(email)`:

```sql
-- index on lower(email), to find emails ignoring upper/lower case
CREATE INDEX idx_users_email_lower ON users (lower(email));
SELECT * FROM users WHERE lower(email) = 'budi@gmail.com';   -- uses the index

-- index on the date (Jakarta time) to find payments per day
CREATE INDEX idx_payments_created_date ON payments (((created_at AT TIME ZONE 'Asia/Jakarta')::date));  -- the expression is wrapped in parentheses. Plain created_at::date is rejected for TIMESTAMPTZ (depends on the time zone, not IMMUTABLE)
```

**The rule:** the formula in the query must be **exactly the same** as the formula in the index. The `lower(email)` index is not used if the query is `WHERE email = ...`.

About the second example (a date from `created_at`):

- The formula must be wrapped in extra parentheses.
- `created_at::date` alone is **rejected** for a `TIMESTAMPTZ` column. The reason is that the date depends on the time zone. 23:00 in Jakarta is already the next day in Tokyo. An index only accepts formulas whose result is always the same (the term is `IMMUTABLE`). That is why the time zone is written explicitly with `AT TIME ZONE 'Asia/Jakarta'`.

### Covering index: `INCLUDE`

Normally, after finding a row through an index, the database still has to read the table to get the other columns. A **covering index** stores extra columns inside the index, so the query can be answered from the index alone.

```sql
-- index on user_id that also stores status and total_amount
CREATE INDEX idx_orders_user ON orders (user_id) INCLUDE (status, total_amount);
SELECT status, total_amount FROM orders WHERE user_id = 5;   -- Index Only Scan: usually skips the table (except pages vacuum has not yet marked all-visible)
```

In this example, `status` and `total_amount` are stored in the index too. A query that only needs those columns can use an **Index Only Scan**, which usually does not need to read the table at all. The exception is data pages that vacuum (PostgreSQL's routine cleanup process) has not yet marked as "all-visible".

### Index types

When creating an index, you can choose its type with `USING ...`. If you don't say, B-Tree is used.

| Type | Good for | Example |
| --- | --- | --- |
| **B-Tree** (default) | `=`, `<`, `>`, `BETWEEN`, `ORDER BY`, `LIKE 'abc%'` (with the `C` collation or the `text_pattern_ops` opclass) | almost every normal column |
| **GIN** | values that "contain many elements": `JSONB`, arrays, `tsvector`, trigrams | `USING gin (metadata)` |
| **GiST** | geometric data, ranges, `EXCLUDE`, finding the nearest (nearest-neighbour) | PostGIS, `tstzrange` |
| **BRIN** | very large tables whose data is naturally in order (logs, insert time) | `USING brin (created_at)`, very small in size |
| **Hash** | only `=` | rarely needed, B-Tree is usually enough |

**In short:** use B-Tree for normal columns. Use GIN for JSONB, arrays, and text search.

## Fast `LIKE '%word%'` with trigrams

*Related to chapter 7, Constraints, Indexes & Full-Text Search.*

`LIKE '%ayam%'` (with `%` at the front) usually cannot use a normal index, so it is slow on big tables. The `pg_trgm` extension solves this. **Trigram** means the text is split into 3-letter pieces, for example "ayam" becomes "aya" and "yam". The index stores those pieces, so searching for part of a word becomes fast.

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;   -- turn on the trigram feature
-- trigram index so LIKE '%...%' on product names is fast
CREATE INDEX idx_products_name_trgm ON products USING gin (name gin_trgm_ops);

SELECT * FROM products WHERE name ILIKE '%ayam%';                 -- find names containing 'ayam', uses the index
SELECT name, similarity(name, 'ayem goreng') FROM products
WHERE name % 'ayem goreng' ORDER BY 2 DESC;                       -- typo-tolerant search
```

- First query: `ILIKE '%ayam%'` now uses the index.
- Second query: a **typo-tolerant** search. The user types "ayem goreng" and still finds "Ayam Goreng". `%` here is the "similar to" operator, and `similarity` gives a score for how similar they are.

**Which one to use:**

| Need | Use |
| --- | --- |
| search for part of a product name or code (`'%ayam%'`), typo-tolerant | trigram (`pg_trgm`) |
| search for words inside long text (descriptions, articles) | fulltext search |

## `FULL OUTER JOIN`

*Related to chapter 8, Relations & Joins.*

`FULL OUTER JOIN` shows every row from **both** tables. If a row has no match, the columns from the other table are filled with NULL.

- **In MySQL**, this does not exist. You have to build the same result with `LEFT JOIN UNION RIGHT JOIN`.
- **In PostgreSQL**, just write `FULL OUTER JOIN`.

A real example: comparing the stock in the system with the result of a stock count (a physical count in the warehouse). Some products exist only in the system, some are found only during the count, and some are in both but with different numbers.

```sql
-- compare system stock with the stock-take results
SELECT COALESCE(s.product_id, o.product_id) AS product_id,
       s.stock AS recorded_stock,
       o.counted AS counted_stock
FROM system_stock s
FULL OUTER JOIN opname o ON o.product_id = s.product_id   -- take products from both sides, matched or not
WHERE s.stock IS DISTINCT FROM o.counted;   -- only mismatches (including rows that exist on one side only)
```

- `COALESCE(s.product_id, o.product_id)`: take the product id from whichever side is not NULL.
- `WHERE s.stock IS DISTINCT FROM o.counted`: show only the mismatches. This also catches products that exist on only one side, because NULL compared with a number counts as "different" (with a plain `<>`, those rows would be missed).

## `LATERAL`: a subquery per row

*Related to chapter 8, Relations & Joins.*

A common problem: "get the 3 biggest payments for **each** merchant". `GROUP BY` cannot do this, because `GROUP BY` only gives one row per group.

`LATERAL` solves it. Normally a subquery in `FROM` cannot use columns from other tables in the same query. With `LATERAL`, the subquery may use columns from the tables to its left. It works like a loop: "for each merchant, run this query".

```sql
-- the 3 largest payments for EACH merchant
SELECT m.name, top.reference, top.amount
FROM merchants m
CROSS JOIN LATERAL (   -- run this subquery for every merchant
    SELECT p.reference, p.amount
    FROM payments p
    WHERE p.merchant_id = m.id   -- use the merchant from the outer row
    ORDER BY p.amount DESC
    LIMIT 3   -- keep only the top 3
) AS top;

-- LEFT JOIN LATERAL ... ON true: merchants without payments still appear
SELECT m.name, last_p.created_at AS last_payment
FROM merchants m
LEFT JOIN LATERAL (   -- get each merchant's latest payment time
    SELECT created_at FROM payments p
    WHERE p.merchant_id = m.id
    ORDER BY created_at DESC LIMIT 1
) last_p ON true;   -- no extra join condition
```

How to read the first example:

1. Take each merchant `m`.
2. For that merchant, run the subquery: payments belonging to `m.id`, sorted from largest, take 3.
3. Combine the results.

```anim
{
  "title": "LATERAL: the subquery runs for each merchant",
  "layout": "flow",
  "nodes": [
    {"id": "m", "label": "`merchants m`"},
    {"id": "sub", "label": "`LATERAL` subquery", "sub": "`LIMIT 3`"},
    {"id": "r", "label": "result"}
  ],
  "edges": [
    {"from": "m", "to": "sub", "label": "`m.id`"},
    {"from": "sub", "to": "r", "label": "top 3"}
  ],
  "steps": [
    {"nodes": ["m"], "text": "Take each merchant `m`."},
    {"nodes": ["sub"], "edges": ["m>sub"], "token": {"edge": "m>sub", "label": "m.id"}, "text": "For that merchant, run the subquery; it may use `m.id` from the table on its left."},
    {"nodes": ["sub"], "text": "The subquery takes the payments of `m.id`, largest first, and keeps 3."},
    {"nodes": ["r"], "edges": ["sub>r"], "token": {"edge": "sub>r", "label": "3 rows"}, "text": "The results are combined with that merchant."},
    {"edges": ["m>sub"], "token": {"edge": "m>sub", "label": "next merchant"}, "text": "Then repeat for the next merchant, like a loop."},
    {"nodes": ["r"], "text": "`CROSS JOIN LATERAL`: merchants with no payments do not appear; `LEFT JOIN LATERAL ... ON true`: they still appear, with NULL."}
  ]
}
```

Two versions:

- **`CROSS JOIN LATERAL`**: merchants with no payments **do not appear**.
- **`LEFT JOIN LATERAL ... ON true`**: merchants with no payments **still appear**, with NULL values. `ON true` means there is no extra join condition, because the condition is already inside the subquery.

With an index on `payments (merchant_id, amount DESC)`, this `LATERAL` + `LIMIT` pattern is very fast for "top-N per group". For each merchant, the database only reads the first few rows of the index.

MySQL 8.0.14+ also supports `LATERAL`, but in PostgreSQL this pattern is used much more often.

## Arrays

*Related to chapter 11, JSONB.*

Besides JSON, PostgreSQL also has an **array** type: one column holding a list of values, e.g. `tags TEXT[]` holding `{promo,new}`. MySQL does not have this type.

An example of arrays replacing a junction table is in the next section. Operator summary:

| Operator / function | Example | Meaning |
| --- | --- | --- |
| `ARRAY[...]`, `'{a,b}'` | `ARRAY['promo','new']` | create an array |
| `arr[1]` | `tags[1]` | first element (index starts at **1**) |
| `= ANY(arr)` | `'promo' = ANY(tags)` | contains this element |
| `@>` | `tags @> ARRAY['promo']` | contains all of these elements |
| `&&` | `tags && ARRAY['promo','vip']` | has at least one element in common |
| `\|\|` | `tags \|\| 'baru'::text` · `array_append(tags, 'baru')` | append an element |
| `array_length(arr, 1)`, `cardinality(arr)` | | number of elements |
| `unnest(arr)` | | array → rows |
| `array_agg(x)` | | rows → array |

Examples of the items in the table above:

```sql
-- the tags TEXT[] column of the products table (see the next section)
SELECT ARRAY['promo', 'new'];                                 -- create an array with ARRAY[...]
SELECT '{promo,new}'::text[];                                 -- create an array from the text '{a,b}'
SELECT id, tags[1] AS first_tag FROM products;                -- first element (index starts at 1)
SELECT * FROM products WHERE 'promo' = ANY(tags);             -- has the promo tag
SELECT * FROM products WHERE tags @> ARRAY['promo'];          -- has ALL of the listed tags
SELECT * FROM products WHERE tags && ARRAY['promo', 'vip'];   -- has at least one tag in common
UPDATE products SET tags = tags || 'baru'::text WHERE id = 5; -- append an element at the end
SELECT id, array_length(tags, 1), cardinality(tags) FROM products;  -- element count; an empty array gives NULL and 0
SELECT id, unnest(tags) AS tag FROM products;                 -- array to rows, one row per tag
SELECT array_agg(name ORDER BY name) FROM products;           -- rows into one array of product names
```

**Gotcha:** array indexes start at **1** (`tags[1]` = first element), while array indexes inside JSONB start at **0** (`metadata -> 'tags' -> 0` = first element).

## Arrays as an alternative to a junction table

*Related to chapter 8, Relations & Joins.*

For simple data like product tags ("promo", "pedas", "baru"), creating a junction table feels like too much. PostgreSQL can store an **array** (a list of values) directly in one column:

```sql
ALTER TABLE products ADD COLUMN tags TEXT[] NOT NULL DEFAULT '{}';   -- add a tag list column, empty at first

UPDATE products SET tags = ARRAY['promo', 'pedas'] WHERE id = 5;       -- set the tags of product 5
UPDATE products SET tags = array_append(tags, 'baru') WHERE id = 5;    -- add the tag 'baru'
UPDATE products SET tags = array_remove(tags, 'promo') WHERE id = 5;   -- remove the tag 'promo'

SELECT * FROM products WHERE 'promo' = ANY(tags);        -- has the promo tag
SELECT * FROM products WHERE tags @> ARRAY['promo','pedas'];  -- has ALL of these tags
SELECT * FROM products WHERE tags && ARRAY['promo','baru'];   -- has ANY of them

CREATE INDEX idx_products_tags ON products USING gin (tags);  -- speeds up @> and && searches

-- split an array into rows
SELECT id, unnest(tags) AS tag FROM products;   -- one row per tag
-- count products per tag
SELECT tag, COUNT(*) FROM products, unnest(tags) AS tag GROUP BY tag;
```

Explanation:

- `TEXT[]`: a column holding a list of texts. `'{}'` is an empty array.
- `array_append` / `array_remove`: add / remove one tag.
- `'promo' = ANY(tags)`: products that have the `promo` tag.
- `tags @> ARRAY[...]`: products that have **all** the listed tags (`@>` means "contains").
- `tags && ARRAY[...]`: products that have **any** of the listed tags (`&&` means "has something in common").
- The GIN index makes searches with `@>` and `&&` fast.
- `unnest(tags)`: splits the array into rows, one row per tag. Useful for counting how many products have each tag.

**When to use an array, when to use a junction table:**

| Use an array | Use a junction table |
| --- | --- |
| simple values with no extra data (tags, roles) | the relationship has its own data (`price_at_purchase`, `created_at`) |
| no foreign key needed | needs an FK to another table |
| always read together with the parent row | often searched from the other direction |

**Gotchas:**

- Array items cannot have a foreign key. So the database cannot make sure the tags are valid.
- Array positions in PostgreSQL start at **1**, not 0. The first item is `tags[1]`.

## `MATERIALIZED` / `NOT MATERIALIZED` (advanced, fine to skip for now)

*Related to chapter 9, Subqueries, Unions & CTEs.*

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

*Related to chapter 9, Subqueries, Unions & CTEs.*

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

```anim
{
  "title": "Moving old logs to the archive in one command",
  "layout": "flow",
  "nodes": [
    {"id": "logs", "label": "`user_logs`"},
    {"id": "moved", "label": "`moved`", "sub": "`RETURNING *`"},
    {"id": "arch", "label": "`user_logs_archive`"}
  ],
  "edges": [
    {"from": "logs", "to": "moved", "label": "`DELETE`"},
    {"from": "moved", "to": "arch", "label": "`INSERT`"}
  ],
  "steps": [
    {"nodes": ["logs"], "text": "`DELETE` removes logs older than 90 days."},
    {"nodes": ["moved"], "edges": ["logs>moved"], "token": {"edge": "logs>moved", "label": "old logs"}, "text": "`RETURNING *` returns the deleted rows, and they become the content of the CTE `moved`."},
    {"nodes": ["arch"], "edges": ["moved>arch"], "token": {"edge": "moved>arch", "label": "old logs"}, "text": "`INSERT` puts those rows into `user_logs_archive`."},
    {"nodes": ["logs", "moved", "arch"], "text": "It is all one atomic command, so you can never end up with \"deleted but not yet archived\"."}
  ]
}
```

**Example 2: creating an order and then its details.**

1. `INSERT` creates a new order, and `RETURNING id` returns its id.
2. The second `INSERT` uses that id to create the order details.

In MySQL, this needs two separate queries with `LAST_INSERT_ID()` in between.

## `generate_series`: a series without recursion

*Related to chapter 9, Subqueries, Unions & CTEs.*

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

*Related to chapter 9, Subqueries, Unions & CTEs.*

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

## `FILTER` in a window

*Related to chapter 10, Window Functions.*

`FILTER (WHERE ...)` means "only count rows that match this condition". MySQL doesn't have it. The example below shows every payment, plus how many `failed` payments its merchant has:

```sql
-- each payment + the number of failed payments at the same merchant
SELECT id, merchant_id, status, amount,
       COUNT(*) FILTER (WHERE status = 'failed') OVER (PARTITION BY merchant_id) AS merchant_failed_count
FROM payments;
```

## Advisory locks

*Related to chapter 12, Transactions, MVCC & Locking.*

An **advisory lock** is a lock based on **any number you choose**, not tied to any row or table. PostgreSQL only enforces the rule "one number can be held by only one process". What the number means is up to the application.

Analogy: it is like the office bathroom key hanging at the reception desk. The key doesn't lock any door by itself, but everyone agrees "whoever holds the key may go in".

It is used to make sure **only one process** runs a given task at a time:

```sql
-- take lock 12345 (wait if held); released automatically on COMMIT/ROLLBACK
SELECT pg_advisory_xact_lock(12345);

-- try to take a named lock, without waiting: returns true/false
SELECT pg_try_advisory_lock(hashtext('cron:daily-report'));
SELECT pg_advisory_unlock(hashtext('cron:daily-report'));   -- release the lock when the task is done
```

How to read the example above:

- `pg_advisory_xact_lock(12345)`: take lock number 12345. If another process holds it, **wait**. It is released automatically on `COMMIT`/`ROLLBACK`.
- `pg_try_advisory_lock(...)`: **try** to take the lock, without waiting. The result is `true` (got it) or `false` (someone else holds it).
- `hashtext('cron:daily-report')`: turns text into a number, so the lock can have a readable name.
- `pg_advisory_unlock(...)`: release the lock. A lock taken with `pg_try_advisory_lock` (the version without `xact`) is not released when the transaction ends, so it must be released by hand (or it is released when the connection closes).

A real example: the application runs on 3 servers. Each server has a "send daily report" cron job at 08:00. Without a lock, the report is sent 3 times. With `pg_try_advisory_lock`, only the server that gets `true` sends it. The same trick is used to stop two application instances from running a migration at the same time.

```anim
{
  "title": "Three servers, one report",
  "layout": "sequence",
  "nodes": [
    {"id": "s1", "label": "server 1"},
    {"id": "s2", "label": "server 2"},
    {"id": "s3", "label": "server 3"},
    {"id": "pg", "label": "database"}
  ],
  "edges": [
    {"from": "s1", "to": "pg", "label": "try the lock", "id": "t1"},
    {"from": "pg", "to": "s1", "label": "`true`", "dashed": true, "id": "ok1"},
    {"from": "s2", "to": "pg", "label": "try the lock", "id": "t2"},
    {"from": "pg", "to": "s2", "label": "`false`", "dashed": true, "id": "no2"},
    {"from": "s3", "to": "pg", "label": "try", "id": "t3"},
    {"from": "pg", "to": "s3", "label": "`false`", "dashed": true, "id": "no3"},
    {"from": "s1", "to": "s1", "label": "send the report", "id": "send"},
    {"from": "s1", "to": "pg", "label": "release the lock", "id": "unlock"}
  ],
  "steps": [
    {"nodes": ["s1", "s2", "s3"], "text": "At 08:00, the \"send daily report\" cron job runs on all 3 servers."},
    {"edges": ["t1", "ok1"], "token": {"edge": "ok1", "label": "true"}, "text": "Say server 1 is first: `pg_try_advisory_lock` returns `true`."},
    {"edges": ["t2", "no2"], "token": {"edge": "no2", "label": "false"}, "text": "Server 2 tries without waiting and gets `false`, because the lock is taken."},
    {"edges": ["t3", "no3"], "token": {"edge": "no3", "label": "false"}, "text": "Server 3 also gets `false`."},
    {"nodes": ["s1"], "edges": ["send"], "text": "Only the server that got `true` sends it, so the report is not sent 3 times."},
    {"edges": ["unlock"], "token": {"edge": "unlock", "label": "unlock"}, "text": "When the task is done, the lock is released with `pg_advisory_unlock`."}
  ]
}
```

In MySQL, the similar function is `GET_LOCK()`.

## Materialized views

*Related to chapter 13, Views, Functions & Procedures (PL/pgSQL).*

**The problem:** some reports have heavy queries, such as a summary of all merchants' transaction totals. If it runs every time the page opens, the database gets overloaded.

A **materialized view** is a view whose **result is stored** like a table. The heavy query runs once, the result is saved, and later reads just read that result. Good for reports that don't need to be real-time (a few minutes or hours late is fine). MySQL doesn't have this feature.

An example of creating, reading, and refreshing a materialized view:

```sql
-- compute successful payments per merchant once, then store the result
CREATE MATERIALIZED VIEW mv_merchant_summary AS
SELECT m.id, m.name,
       COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,   -- count only successes
       -- total amount of successful payments; 0 if the merchant has none
       COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_total
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- keep merchants with no payments
GROUP BY m.id;                                 -- one row per merchant

SELECT * FROM mv_merchant_summary ORDER BY success_total DESC;   -- fast, reads the stored result

REFRESH MATERIALIZED VIEW mv_merchant_summary;                    -- recompute (blocks readers)

CREATE UNIQUE INDEX ON mv_merchant_summary (id);                  -- required for CONCURRENTLY
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_merchant_summary;       -- readers are not blocked
```

How to use it, step by step:

1. `CREATE MATERIALIZED VIEW`: run the query and store the result.
2. `SELECT`: read the stored result, fast.
3. `REFRESH MATERIALIZED VIEW`: run the query again to update the result. During the refresh, readers have to **wait**.
4. `REFRESH ... CONCURRENTLY`: refresh without blocking readers. The requirement is that the materialized view has a **unique index**.

**Gotcha:** the content of a materialized view does **not** change when the source tables change. If a new payment comes in, it only shows up after a refresh. Refreshes are usually scheduled (cron, `pg_cron`) or called from the application.

```anim
{
  "title": "Materialized view: store once, read fast, refresh by hand",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "application"},
    {"id": "mv", "label": "view", "sub": "materialized"},
    {"id": "t", "label": "source tables"}
  ],
  "edges": [
    {"from": "app", "to": "mv", "label": "`CREATE`", "id": "create"},
    {"from": "mv", "to": "t", "label": "heavy query", "id": "run1"},
    {"from": "t", "to": "mv", "label": "result stored", "dashed": true, "id": "store"},
    {"from": "app", "to": "mv", "label": "`SELECT`", "id": "sel"},
    {"from": "mv", "to": "app", "label": "stored result", "dashed": true, "id": "selr"},
    {"from": "t", "to": "t", "label": "new payment", "id": "newp"},
    {"from": "app", "to": "mv", "label": "`REFRESH`", "id": "refresh"},
    {"from": "mv", "to": "t", "label": "run again", "id": "run2"},
    {"from": "mv", "to": "mv", "label": "readers wait", "id": "wait"}
  ],
  "steps": [
    {"edges": ["create", "run1", "store"], "token": {"edge": "store", "label": "result"}, "text": "`CREATE MATERIALIZED VIEW` runs the heavy query once and stores the result."},
    {"edges": ["sel", "selr"], "token": {"edge": "selr", "label": "fast"}, "text": "`SELECT` only reads the stored result, so it is fast."},
    {"nodes": ["t"], "edges": ["newp"], "text": "A new payment comes into the source table."},
    {"nodes": ["mv"], "text": "The materialized view does not change; that new payment is not visible yet."},
    {"edges": ["refresh", "run2"], "token": {"edge": "refresh", "label": "REFRESH"}, "text": "`REFRESH MATERIALIZED VIEW` runs the query again to update the result."},
    {"nodes": ["mv"], "edges": ["wait"], "text": "During the refresh, readers must wait; `REFRESH ... CONCURRENTLY` does not block readers, as long as there is a unique index."}
  ]
}
```

## Volatility

*Related to chapter 13, Views, Functions & Procedures (PL/pgSQL).*

**Volatility** is a "promise" you make to PostgreSQL about how stable a function's result is. PostgreSQL uses this promise for optimizations, such as reusing results or using the function in an index.

| Category | Meaning | Example |
| --- | --- | --- |
| `IMMUTABLE` | same input → always the same result, does not read the database | math calculations. **Required** for use in an index |
| `STABLE` | same result within one query, may read tables | looking up an exchange rate from a table |
| `VOLATILE` (default) | may change on every call, or modifies data | `random()`, inserting a log |

An example of a `VOLATILE` function:

```sql
-- VOLATILE: the result can differ on every call
CREATE OR REPLACE FUNCTION fn_random_discount()
RETURNS NUMERIC LANGUAGE sql VOLATILE
RETURN round((random() * 10)::numeric, 2);   -- random discount from 0 to 10 (percent)

SELECT fn_random_discount();   -- call it twice and the results can differ
```

A simple example: `fn_net_amount(1000, 50)` always returns `950`, whenever it is called, so it is `IMMUTABLE`. A function that reads the exchange rate from a `kurs` table could return something different tomorrow if the table is updated, so it is `STABLE`.

**Gotcha:** don't mark a function that reads tables as `IMMUTABLE`. PostgreSQL will trust that promise. If the function is used in an index and the table content then changes, the index still holds the old results and its content becomes wrong.

## Functions that return a table

*Related to chapter 13, Views, Functions & Procedures (PL/pgSQL).*

A function can also return **many rows**, not just one value. You do it with `RETURNS TABLE (...)`:

```sql
-- a function that returns one category's products, with a price cap
CREATE OR REPLACE FUNCTION fn_products_by_category(p_category TEXT, p_max_price NUMERIC DEFAULT 1e12)
RETURNS TABLE (id BIGINT, name TEXT, price NUMERIC, stock INT)   -- the result columns
LANGUAGE sql STABLE
AS $$
    SELECT p.id, p.name, p.price, p.stock
    FROM products p JOIN categories c ON c.id = p.category_id   -- get each product's category name
    WHERE c.name = p_category AND p.price <= p_max_price;       -- filter by category and price
$$;

SELECT * FROM fn_products_by_category('Elektronik', 200000);   -- Elektronik products <= 200,000
SELECT * FROM fn_products_by_category(p_category => 'Elektronik');   -- named argument, uses the default
```

A function like this replaces a MySQL stored procedure whose job is to return a query result. The advantage is that its result can be used like a normal table: in a `JOIN`, filtered with `WHERE`, sorted with `ORDER BY`.

The last line of the example uses a **named argument** (`p_category => 'Elektronik'`): the parameter is given by name, and `p_max_price`, which is not filled in, uses its default value (`1e12`, i.e. one trillion).

## Statement-level trigger with transition tables (advanced)

*Related to chapter 14, Triggers & Scheduled Jobs.*

`FOR EACH ROW` runs the function once **per row**. If one `UPDATE` changes 100,000 rows, the function runs 100,000 times. For bulk operations like that, `FOR EACH STATEMENT` is lighter: the function runs **once per statement**.

The catch is that a statement-level trigger has no per-row `NEW`/`OLD`. The solution is **transition tables**: `REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows` lets you read all the old and new rows like normal tables.

```sql
-- function that logs every price change from one UPDATE at once
CREATE OR REPLACE FUNCTION log_bulk_price_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- copy old & new prices from the transition tables into the history
    INSERT INTO price_history (product_id, old_price, new_price)
    SELECT n.id, o.price, n.price
    FROM new_rows n JOIN old_rows o ON o.id = n.id   -- match each new row with its old row
    WHERE n.price IS DISTINCT FROM o.price;          -- only rows whose price changed
    RETURN NULL;   -- AFTER: value is ignored
END;
$$;

-- attach a trigger that runs once per UPDATE statement
CREATE TRIGGER trg_products_bulk_price
AFTER UPDATE ON products
REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows   -- name the old & new row tables
FOR EACH STATEMENT EXECUTE FUNCTION log_bulk_price_change();
```

## `LISTEN` / `NOTIFY` (bonus, fine to skip for now)

*Related to chapter 14, Triggers & Scheduled Jobs.*

**The problem:** the application wants to know as soon as a payment status changes. The usual way is polling, i.e. asking the database every few seconds "has anything changed?". That is wasteful.

With `NOTIFY`, the database **tells** the application. A trigger sends a message to a "channel", and an application that is `LISTEN`ing on that channel receives it right away:

```sql
-- in the trigger function: send the id & new status to payment_status
PERFORM pg_notify('payment_status', json_build_object('id', NEW.id, 'status', NEW.status)::text);

-- in the application / psql
LISTEN payment_status;   -- start receiving messages from that channel
```

Limitations:

- A notification is only sent when the transaction **commits**. If the transaction is rolled back, the notification is not sent.
- A notification is **lost** if no one is `LISTEN`ing at that moment. Nothing stores it.

```anim
{
  "title": "LISTEN / NOTIFY: the database tells the application",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "application"},
    {"id": "pg", "label": "PostgreSQL"},
    {"id": "tx", "label": "transaction"}
  ],
  "edges": [
    {"from": "app", "to": "pg", "label": "`LISTEN payment_status`", "id": "listen"},
    {"from": "tx", "to": "pg", "label": "change payment status", "id": "upd"},
    {"from": "pg", "to": "pg", "label": "trigger: `pg_notify`", "id": "notify"},
    {"from": "tx", "to": "pg", "label": "`COMMIT`", "id": "commit"},
    {"from": "pg", "to": "app", "label": "message", "dashed": true, "id": "deliver"}
  ],
  "steps": [
    {"edges": ["listen"], "token": {"edge": "listen", "label": "LISTEN"}, "text": "The application runs `LISTEN payment_status` to start receiving messages from that channel."},
    {"edges": ["upd"], "token": {"edge": "upd", "label": "UPDATE"}, "text": "A transaction changes a payment status."},
    {"nodes": ["pg"], "edges": ["notify"], "text": "A trigger sends the id and new status to the `payment_status` channel with `pg_notify`."},
    {"edges": ["commit"], "token": {"edge": "commit", "label": "COMMIT"}, "text": "The notification is only sent when the transaction commits; if it is rolled back, nothing is sent."},
    {"edges": ["deliver"], "token": {"edge": "deliver", "label": "id, status"}, "text": "An application that is `LISTEN`ing receives it right away; if no one is listening at that moment, the message is lost."}
  ]
}
```

So for a queue that must not lose messages, still store the data in a table. Use `NOTIFY` just as a "nudge" that new data has arrived.

## Row Level Security (bonus, fine to skip for now)

*Related to chapter 15, Roles, pg_hba.conf & EXPLAIN.*

**Row Level Security (RLS)** limits **which rows** each user may see. For example, user 5 may only see their own orders, even if the query is `SELECT * FROM orders` with no `WHERE`. PostgreSQL adds the filter from the policy automatically.

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;   -- turn on per-row restrictions for orders
-- policy: a user only sees orders with their own user_id
CREATE POLICY orders_owner ON orders
    USING (user_id = current_setting('app.user_id', true)::bigint);  -- true: NULL if never set, instead of an error
-- the application runs: SET app.user_id = '5'; then SELECT * FROM orders only sees user 5's orders
-- note: the table owner and superusers bypass the policy unless ALTER TABLE orders FORCE ROW LEVEL SECURITY
```

## Statistics and maintenance

*Related to chapter 15, Roles, pg_hba.conf & EXPLAIN.*

PostgreSQL chooses a plan based on **statistics**, i.e. a summary of the table's contents (how many rows, which values are common). Stale statistics can make PostgreSQL choose a bad plan. The commands below refresh statistics, clean up dead row versions (see MVCC in chapter 12), and find indexes that are never used:

```sql
ANALYZE payments;                  -- update statistics for the optimizer (autovacuum also does this)
VACUUM (ANALYZE) payments;         -- clean up dead row versions + statistics
-- tables with the most dead rows, and when they were last vacuumed
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum
FROM pg_stat_user_tables ORDER BY n_dead_tup DESC;

-- indexes that have never been used
SELECT relname, indexrelname, idx_scan
FROM pg_stat_user_indexes WHERE idx_scan = 0;
```

An index with `idx_scan = 0` has never been used since the statistics were last reset. Such an index only slows down `INSERT`/`UPDATE` and takes up space, so it may be worth removing.
