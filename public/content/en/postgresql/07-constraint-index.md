This chapter covers three things:

- **Constraints**: rules the database enforces so data stays correct, for example "price must be more than 0" or "email must not be duplicated". The idea is the same as in MySQL.
- **Indexes**: extra structures that make finding data faster, like the table of contents in a book. Here PostgreSQL is much richer: besides B-Tree (the normal index type), there are GIN, GiST, BRIN, Hash, partial indexes, expression indexes, and covering indexes.
- **Fulltext search**: searching for words inside text. It works differently from MySQL.

The PostgreSQL-only features related to this chapter, namely `NOT VALID`, `EXCLUDE`, `CREATE INDEX CONCURRENTLY`, partial indexes, expression indexes, `INCLUDE`, index types (GIN, GiST, BRIN), and trigram indexes, are covered in chapter 16 (PostgreSQL-Only Features).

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
