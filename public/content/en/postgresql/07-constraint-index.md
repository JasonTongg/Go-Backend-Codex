This chapter covers three things:

- **Constraints**: rules the database enforces so data stays correct, for example "price must be more than 0" or "email must not be duplicated". The idea is the same as in MySQL.
- **Indexes**: extra structures that make finding data faster, like the table of contents in a book. Here PostgreSQL is much richer: besides B-Tree (the normal index type), there are GIN, GiST, BRIN, Hash, partial indexes, expression indexes, and covering indexes.
- **Fulltext search**: searching for words inside text. It works differently from MySQL.

## Constraints

An example table with various constraints:

```sql
-- payments table with PK, FK, UNIQUE, DEFAULT and CHECK
CREATE TABLE payments (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    merchant_id BIGINT NOT NULL REFERENCES merchants (id),   -- merchant_id must exist in the merchants table
    customer_id BIGINT NOT NULL,
    reference   TEXT   NOT NULL UNIQUE,   -- the reference number must be unique
    amount      NUMERIC(15,2) NOT NULL,
    fee         NUMERIC(15,2) NOT NULL DEFAULT 0,   -- if not given, fee is 0
    CONSTRAINT fk_payment_customer FOREIGN KEY (customer_id) REFERENCES customers (id),
    CONSTRAINT chk_payment_amount  CHECK (amount > 0),   -- reject a zero or negative amount
    CONSTRAINT chk_payment_fee     CHECK (fee >= 0 AND fee < amount)
);

ALTER TABLE products ADD CONSTRAINT price_check CHECK (price >= 1000);   -- add a rule: price at least 1000
ALTER TABLE products DROP CONSTRAINT price_check;                        -- remove the price_check rule
-- remove the FK (every constraint type is removed with DROP CONSTRAINT)
ALTER TABLE wishlist DROP CONSTRAINT fk_wishlist_product;
```

What the example contains:

- `REFERENCES merchants (id)`: a **foreign key** (FK), meaning `merchant_id` must exist in the `merchants` table.
- `UNIQUE`: `reference` values must not repeat.
- `CHECK (...)`: any rule you like, for example `amount > 0`, or the fee must not be negative and must be smaller than the amount.
- `CONSTRAINT name ...`: gives the constraint a name, so it is easy to drop later.
- Every kind of constraint is dropped the same way: `DROP CONSTRAINT name`.

Differences from MySQL:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| `CHECK` | only really enforced since 8.0.16 | always enforced |
| automatic index on FK columns | **yes** | **no**: create it yourself |
| drop an FK | `DROP FOREIGN KEY` | `DROP CONSTRAINT` |
| `UNIQUE` with many NULLs | allowed | allowed, or reject them with `UNIQUE NULLS NOT DISTINCT` (PG 15+) |
| add a constraint without checking old data right away | – | `ADD CONSTRAINT ... NOT VALID` then `VALIDATE CONSTRAINT` |
| a constraint checked only at commit | – | `DEFERRABLE INITIALLY DEFERRED` |
| `EXCLUDE` (e.g. schedules must not overlap) | – | available |

> **Important gotcha: PostgreSQL does not create an index for a foreign key.** In MySQL, the index on an FK column is created automatically. In PostgreSQL it is not. As a result, if `order_details.order_id` has no index, two things become slow: joining to `orders`, and deleting an order (because the database has to look for child rows in `order_details`). Make it a habit to always `CREATE INDEX` for every FK column.

### Foreign key actions

FK actions decide what happens to child rows when the parent row is deleted. The choices are the same as in MySQL: `NO ACTION` (default), `RESTRICT`, `CASCADE`, `SET NULL`. PostgreSQL adds one more: `SET DEFAULT`.

```sql
order_id BIGINT NOT NULL REFERENCES orders (id) ON DELETE CASCADE,   -- delete an order and its order details go too
-- delete a method and this column becomes NULL
payment_method_id BIGINT REFERENCES payment_methods (id) ON DELETE SET NULL
```

- `ON DELETE CASCADE`: an order is deleted, so its order details are deleted too.
- `ON DELETE SET NULL`: a payment method is deleted, so `payment_method_id` is set to NULL.

### Adding a constraint to a big table without a long lock (advanced)

The problem: adding an FK to a table with millions of rows makes the database check all the old data. During that check, the table is locked and the application cannot write. The fix is to split it into two steps:

```sql
ALTER TABLE orders ADD CONSTRAINT fk_orders_users
    FOREIGN KEY (user_id) REFERENCES users (id) NOT VALID;     -- fast, applies only to new data
ALTER TABLE orders VALIDATE CONSTRAINT fk_orders_users;        -- checks existing data without blocking writes
```

1. `NOT VALID`: the constraint is active right away for new data, but old data is not checked yet. This step is fast.
2. `VALIDATE CONSTRAINT`: check the old data. During this step, the application can still write to the table.

### `EXCLUDE`: no overlaps allowed (advanced)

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

## Basic indexes

How to create and drop indexes:

```sql
CREATE INDEX idx_orders_status ON orders (status);   -- speed up finding orders by status
-- composite index: find payments by merchant, status and time
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);
CREATE UNIQUE INDEX uq_categories_name ON categories (name);   -- index that also rejects duplicate category names
DROP INDEX idx_orders_status;              -- remove the index (no ON table_name)
\di                                         -- psql: show the list of indexes
-- see all indexes of the payments table with their definitions
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'payments';
```

- An index can cover one column or several columns at once (a **composite index**).
- A `UNIQUE INDEX` also rejects duplicate values.
- **Unlike MySQL:** `DROP INDEX` is written without `ON table_name`.

The *leftmost prefix* rule for composite indexes is the same as in MySQL (see MySQL chapter 7). In short, the index `(merchant_id, status, created_at)` can be used to search by `merchant_id` alone, or `merchant_id` + `status`, but not by `status` alone.

**Gotcha:** index names in PostgreSQL must be unique per **schema**, not per table as in MySQL. So two tables cannot have indexes with the same name. Use clear names, for example `idx_<table>_<column>`.

### `CREATE INDEX CONCURRENTLY`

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

## Fulltext search

Fulltext search means searching for words inside text, like the search box in an online shop.

- **In MySQL**: create a `FULLTEXT` index, then search with `MATCH ... AGAINST`.
- **In PostgreSQL**: it works differently. There are three parts:
  1. The text is turned into a `tsvector`, a list of its base words.
  2. The words you search for are written as a `tsquery`.
  3. The two are matched with the `@@` operator.

**Base words** here means words with their affixes removed (this is called *stemming*). For example, "makanan" can become "makan". So a search for "makan" also finds text containing "makanan".

```sql
-- language configuration: 'indonesian' uses the Indonesian stemmer, 'simple' does no stemming
-- see how a sentence is turned into a tsvector
SELECT to_tsvector('indonesian', 'Kripik singkong pedas, makanan ringan');
-- the result is a list of base words (stemmed, lowercase) with their positions, e.g. 'kripik':1 'pedas':3 ...

-- find items whose name has 'kripik' and 'pedas'
SELECT * FROM barang
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'kripik & pedas');

-- user input (safe from special characters): every word must match
WHERE to_tsvector('indonesian', nama) @@ plainto_tsquery('indonesian', 'kripik pedas')
-- Google style: -manis is excluded, "..." is searched as a phrase
WHERE to_tsvector('indonesian', nama) @@ websearch_to_tsquery('indonesian', 'kripik -manis "singkong pedas"')

-- other tsquery operators (see the table below)
-- either word is present: 'kripik' or 'keripik'
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'kripik | keripik')
-- has 'kripik' but does not contain 'manis'
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'kripik & !manis')
-- words starting with 'sing', e.g. 'singkong'
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'sing:*')
-- 'pedas' right after 'singkong' (phrase search)
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'singkong <-> pedas')
```

- `'indonesian'` is the language configuration: words are processed with Indonesian rules. `'simple'` means no stemming, just lowercase.
- `to_tsquery` uses special operators (like `&`). If the input comes straight from a user, don't use it, because odd characters can cause errors.
- For user input, use `plainto_tsquery` (all words must be present) or `websearch_to_tsquery` (supports Google style: `-word` to exclude, `"..."` for a phrase). Both are safe from special characters.

Operators in a `tsquery`:

| `tsquery` operator | Meaning | MySQL boolean mode equivalent |
| --- | --- | --- |
| `a & b` | both are present | `+a +b` |
| `a \| b` | either one is present | `a b` |
| `!a` | does not contain | `-a` |
| `a:*` | a word starting with `a` | `a*` |
| `a <-> b` | `b` right after `a` | `"a b"` |

### GIN index for fulltext

Without an index, PostgreSQL has to turn every row into a `tsvector` on every search. That is slow. There are two ways to create the index:

```sql
-- option 1: expression index (the query must use EXACTLY the same expression)
CREATE INDEX barang_nama_search ON barang USING gin (to_tsvector('indonesian', nama));

-- option 2: generated column (PG 12+), easier to use
ALTER TABLE barang ADD COLUMN search tsvector
    GENERATED ALWAYS AS (to_tsvector('indonesian', coalesce(nama, '') || ' ' || coalesce(deskripsi, ''))) STORED;
CREATE INDEX idx_barang_search ON barang USING gin (search);   -- GIN index on the search column

-- search 'kripik pedas', best matches first
SELECT nama, ts_rank(search, q) AS rank
FROM barang, websearch_to_tsquery('indonesian', 'kripik pedas') q   -- q = the search terms
WHERE search @@ q
ORDER BY rank DESC;
```

- **Option 1: expression index.** An index directly on the formula `to_tsvector(...)`. The downside is that the query must write **exactly the same** formula.
- **Option 2: generated column (PG 12+).** Create a `search` column whose value is computed automatically from `nama` and `deskripsi`, then index that column. The query just writes `search @@ ...`. Easier to use.
- `ts_rank` gives a score for how well each result matches, so the best results appear on top.

**Gotchas:**

- A fulltext expression index **must** use `to_tsvector` with two arguments, meaning the language configuration is written explicitly (`'indonesian'`). Without it, the result depends on the `default_text_search_config` setting, which can change. As a result that formula cannot be indexed.
- The index must be created in the database where the table lives, not in the `postgres` database.

### Fast `LIKE '%word%'` with trigrams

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
