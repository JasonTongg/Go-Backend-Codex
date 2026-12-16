A quick-lookup summary of PostgreSQL SQL syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every result on this page was run on PostgreSQL 16 with the sample data below and the setting `TimeZone = 'Asia/Jakarta'`. Each card starts from this original data, so a card that changes data does not affect other cards. Results are written briefly as `-- result:` comments.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Creating and saving data",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Making an automatic ID column",
          "q": "What kind of ID?",
          "options": [
            {
              "label": "A sequential number, the old way",
              "cards": [
                "Automatic ID columns / SERIAL / BIGSERIAL"
              ]
            },
            {
              "label": "Standard SQL sequential number, no manual values",
              "cards": [
                "Automatic ID columns / IDENTITY ALWAYS ★"
              ]
            },
            {
              "label": "Standard SQL sequential number, manual values allowed",
              "cards": [
                "Automatic ID columns / IDENTITY BY DEFAULT"
              ]
            },
            {
              "label": "A unique random code",
              "hint": "UUID",
              "cards": [
                "Automatic ID columns / UUID with gen_random_uuid()"
              ]
            }
          ]
        },
        {
          "label": "Saving new rows",
          "q": "Where does the data come from?",
          "options": [
            {
              "label": "Many rows written out directly",
              "cards": [
                "Insert and upsert / Many rows at once ★"
              ]
            },
            {
              "label": "From another query's result",
              "cards": [
                "Insert and upsert / INSERT … SELECT"
              ]
            }
          ]
        },
        {
          "label": "Saving, but the data may exist",
          "q": "If it exists, what should happen?",
          "options": [
            {
              "label": "Skip it, without an error",
              "cards": [
                "Insert and upsert / ON CONFLICT DO NOTHING"
              ]
            },
            {
              "label": "Update its values",
              "q": "How should it update?",
              "options": [
                {
                  "label": "The standard way",
                  "hint": "Upsert",
                  "cards": [
                    "Insert and upsert / ON CONFLICT DO UPDATE ★"
                  ]
                },
                {
                  "label": "Only when something changed",
                  "cards": [
                    "Insert and upsert / Update only when it changed"
                  ]
                },
                {
                  "label": "Name the constraint that conflicts",
                  "cards": [
                    "Insert and upsert / ON CONFLICT ON CONSTRAINT"
                  ]
                },
                {
                  "label": "The table has a partial unique index",
                  "cards": [
                    "Insert and upsert / Upsert into a partial unique index"
                  ]
                }
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Changing or deleting data",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Changing data",
          "q": "How should it change?",
          "options": [
            {
              "label": "Values come from another table",
              "cards": [
                "Update and delete / UPDATE … FROM ★"
              ]
            },
            {
              "label": "A different value per row in one query",
              "cards": [
                "Update and delete / UPDATE with CASE"
              ]
            },
            {
              "label": "Reducing stock without conflicts",
              "hint": "Atomic",
              "cards": [
                "Update and delete / Reduce stock atomically ★"
              ]
            },
            {
              "label": "Seeing old and new values after the change",
              "hint": "RETURNING",
              "cards": [
                "Update and delete / See the old and new values"
              ]
            }
          ]
        },
        {
          "label": "Deleting data",
          "q": "How should it be deleted?",
          "options": [
            {
              "label": "Based on data in another table",
              "cards": [
                "Update and delete / DELETE … USING"
              ]
            },
            {
              "label": "Moving data to another table while deleting",
              "cards": [
                "Update and delete / Move data with a writable CTE ★"
              ]
            },
            {
              "label": "Emptying the whole table",
              "cards": [
                "Update and delete / TRUNCATE vs DELETE"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Finding and filtering data",
      "q": "What do you filter by?",
      "options": [
        {
          "label": "Text or a list of values",
          "q": "How do you search?",
          "options": [
            {
              "label": "Text ignoring upper and lower case",
              "cards": [
                "Filtering with WHERE / ILIKE ★",
                "Filtering with WHERE / lower() = lower()"
              ]
            },
            {
              "label": "Text matching a pattern",
              "hint": "Regex",
              "cards": [
                "Filtering with WHERE / Regex ~*"
              ]
            },
            {
              "label": "A value matching any item in a list",
              "cards": [
                "Filtering with WHERE / = ANY(array) ★"
              ]
            }
          ]
        },
        {
          "label": "Empty values (NULL)",
          "q": "What do you want to do?",
          "options": [
            {
              "label": "Comparing two values that can be NULL",
              "cards": [
                "Filtering with WHERE / IS DISTINCT FROM"
              ]
            },
            {
              "label": "Replacing NULL, or turning a value into NULL",
              "cards": [
                "Filtering with WHERE / COALESCE and NULLIF"
              ]
            }
          ]
        },
        {
          "label": "Rows without a match",
          "q": "Which way?",
          "options": [
            {
              "label": "The recommended way",
              "cards": [
                "Rows without a match / NOT EXISTS ★"
              ]
            },
            {
              "label": "The JOIN way",
              "cards": [
                "Rows without a match / LEFT JOIN … IS NULL"
              ]
            },
            {
              "label": "The way that traps you with NULL",
              "cards": [
                "Rows without a match / NOT IN (the NULL trap)"
              ]
            },
            {
              "label": "The difference between two query results",
              "cards": [
                "Rows without a match / EXCEPT"
              ]
            }
          ]
        },
        {
          "label": "Dates and times",
          "q": "What do you want to do?",
          "options": [
            {
              "label": "Filtering a date range safely",
              "cards": [
                "Dates and times / Half-open range ★",
                "Dates and times / ::date and BETWEEN"
              ]
            },
            {
              "label": "Summarising per month",
              "cards": [
                "Dates and times / date_trunc per month ★"
              ]
            },
            {
              "label": "Showing months with no data too",
              "cards": [
                "Dates and times / generate_series for empty months"
              ]
            },
            {
              "label": "Adding or subtracting time",
              "cards": [
                "Dates and times / Arithmetic with intervals"
              ]
            },
            {
              "label": "Confused about time zones",
              "cards": [
                "Dates and times / timestamptz vs timestamp"
              ]
            }
          ]
        },
        {
          "label": "JSONB and arrays",
          "q": "What do you want to do?",
          "options": [
            {
              "label": "Reading values from JSONB",
              "cards": [
                "JSONB and arrays / ->, ->>, and #>>"
              ]
            },
            {
              "label": "Finding rows whose JSONB contains something",
              "cards": [
                "JSONB and arrays / @> (contains) ★",
                "JSONB and arrays / ? (key exists)"
              ]
            },
            {
              "label": "Changing JSONB contents",
              "cards": [
                "JSONB and arrays / jsonb_set, ||, and -"
              ]
            },
            {
              "label": "Searching inside an array",
              "cards": [
                "JSONB and arrays / Searching arrays"
              ]
            },
            {
              "label": "Changing or unpacking an array",
              "cards": [
                "JSONB and arrays / Changing and expanding arrays"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Counting and summarising",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Counting and summing",
          "q": "What kind of summary?",
          "options": [
            {
              "label": "Counting rows or values",
              "cards": [
                "Aggregation / COUNT(*), COUNT(column), COUNT(DISTINCT)"
              ]
            },
            {
              "label": "A summary per group, then filter results",
              "cards": [
                "Aggregation / GROUP BY + HAVING"
              ]
            },
            {
              "label": "Several conditional numbers in one query",
              "cards": [
                "Aggregation / FILTER ★",
                "Aggregation / SUM(CASE …)"
              ]
            },
            {
              "label": "Merging text or values from many rows",
              "cards": [
                "Aggregation / string_agg and array_agg"
              ]
            },
            {
              "label": "Plus subtotal and total rows",
              "cards": [
                "Aggregation / ROLLUP + GROUPING"
              ]
            }
          ]
        },
        {
          "label": "Taking the top rows per group",
          "q": "How many rows per group?",
          "options": [
            {
              "label": "Just one row",
              "cards": [
                "One or N rows per group / DISTINCT ON ★"
              ]
            },
            {
              "label": "Several rows, ranked with a number",
              "cards": [
                "One or N rows per group / ROW_NUMBER() ★"
              ]
            },
            {
              "label": "Several rows, with a subquery per group",
              "cards": [
                "One or N rows per group / LATERAL"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Splitting results into pages",
      "q": "How big is the data?",
      "options": [
        {
          "label": "Small, or you must jump to a given page",
          "cards": [
            "Pagination / LIMIT + OFFSET"
          ]
        },
        {
          "label": "Large, and ties at the page edge should appear too",
          "cards": [
            "Pagination / FETCH FIRST … WITH TIES"
          ]
        },
        {
          "label": "Large, with infinite scroll",
          "hint": "Keyset",
          "cards": [
            "Pagination / Keyset with row comparison ★"
          ]
        }
      ]
    },
    {
      "label": "Writing step-by-step queries (CTE)",
      "q": "What for?",
      "options": [
        {
          "label": "Splitting a long query into tidy parts",
          "cards": [
            "CTE / Plain WITH ★"
          ]
        },
        {
          "label": "Controlling whether a part is computed once or inlined",
          "cards": [
            "CTE / MATERIALIZED / NOT MATERIALIZED"
          ]
        },
        {
          "label": "Hierarchical data, like a category tree",
          "cards": [
            "CTE / WITH RECURSIVE"
          ]
        }
      ]
    },
    {
      "label": "Locking rows and queues",
      "q": "What is the lock for?",
      "options": [
        {
          "label": "Read then change, without conflicts",
          "cards": [
            "Locks / FOR UPDATE"
          ]
        },
        {
          "label": "Don't want to wait long if locked",
          "cards": [
            "Locks / NOWAIT and lock_timeout"
          ]
        },
        {
          "label": "A job queue, skipping locked rows",
          "cards": [
            "Locks / SKIP LOCKED ★"
          ]
        },
        {
          "label": "Locking something that is not a row",
          "cards": [
            "Locks / Advisory lock"
          ]
        }
      ]
    },
    {
      "label": "Making queries faster",
      "q": "What is the problem?",
      "options": [
        {
          "label": "The query is slow and needs an index",
          "q": "What is the index for?",
          "options": [
            {
              "label": "Filtering and ordering on several columns",
              "cards": [
                "Indexes and EXPLAIN / Composite index ★"
              ]
            },
            {
              "label": "Only a subset of rows is searched often",
              "cards": [
                "Indexes and EXPLAIN / Partial index"
              ]
            },
            {
              "label": "Searching on a function result, such as lower()",
              "cards": [
                "Indexes and EXPLAIN / Expression index"
              ]
            },
            {
              "label": "You want to skip reading the table",
              "cards": [
                "Indexes and EXPLAIN / INCLUDE (covering index)"
              ]
            },
            {
              "label": "Searching inside a JSONB column",
              "cards": [
                "Indexes and EXPLAIN / GIN for JSONB"
              ]
            }
          ]
        },
        {
          "label": "You want to know why a query is slow",
          "cards": [
            "Indexes and EXPLAIN / EXPLAIN ANALYZE ★"
          ]
        }
      ]
    }
  ]
}
```

## Tables used

```sql
CREATE TABLE users (
    id    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,      -- automatic constraint name: users_email_key
    city  TEXT                       -- may be NULL
);

CREATE TABLE products (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name     TEXT NOT NULL,
    category TEXT,
    price    NUMERIC(12,2) NOT NULL,
    stock    INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    tags     TEXT[] NOT NULL DEFAULT '{}'   -- text array
);

CREATE TABLE orders (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id    BIGINT REFERENCES users (id),  -- NULL = guest buyer without an account
    total      NUMERIC(12,2) NOT NULL,
    status     TEXT NOT NULL,                 -- paid, cancelled, pending
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE payments (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders (id),
    amount   NUMERIC(15,2) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'
);

CREATE TABLE jobs (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    status     TEXT NOT NULL DEFAULT 'pending',
    started_at TIMESTAMPTZ
);

CREATE TABLE categories (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    parent_id BIGINT REFERENCES categories (id),   -- NULL = top-level category
    name      TEXT NOT NULL
);
```

`users`

| id | name | email | city |
| --- | --- | --- | --- |
| 1 | Ani | ani@mail.com | Jakarta |
| 2 | Budi | budi@mail.com | Bandung |
| 3 | Citra | citra@mail.com | NULL |
| 4 | Dodi | dodi@mail.com | Jakarta |

`products`

| id | name | category | price | stock | tags |
| --- | --- | --- | --- | --- | --- |
| 1 | Mouse Wireless | elektronik | 150000 | 10 | {promo,new} |
| 2 | Keyboard | elektronik | 300000 | 0 | {promo} |
| 3 | Mie Ayam | makanan | 15000 | 50 | {} |
| 4 | Bakso Urat | makanan | 20000 | 5 | {new} |
| 5 | Kopi Susu | minuman | 18000 | 30 | {promo} |

`orders`

| id | user_id | total | status | created_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | 50000 | paid | 2026-01-05 10:00 |
| 2 | 1 | 120000 | paid | 2026-01-20 14:00 |
| 3 | 2 | 75000 | cancelled | 2026-01-20 09:00 |
| 4 | 2 | 200000 | paid | 2026-03-02 11:00 |
| 5 | NULL | 30000 | pending | 2026-03-15 16:00 |
| 6 | 3 | 90000 | paid | 2026-03-31 23:30 |

`payments`

| id | order_id | amount | metadata |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | `{"method": "ewallet", "provider": "gopay", "customer": {"city": "Jakarta"}, "tags": ["promo"]}` |
| 2 | 2 | 120000 | `{"method": "card", "bank": "BCA", "customer": {"city": "Bandung"}}` |
| 3 | 4 | 200000 | `{"method": "ewallet", "provider": "ovo", "tags": ["promo", "new"]}` |
| 4 | 6 | 90000 | `{"method": "transfer", "bank": "BCA"}` |

`jobs`

| id | status | started_at |
| --- | --- | --- |
| 1 | pending | NULL |
| 2 | pending | NULL |
| 3 | pending | NULL |

`categories`

| id | parent_id | name |
| --- | --- | --- |
| 1 | NULL | Makanan |
| 2 | 1 | Mie |
| 3 | 2 | Mie Kuah |
| 4 | 1 | Bakso |
| 5 | NULL | Minuman |

The times in `orders.created_at` are Jakarta time (`+07`). February deliberately has no orders, and order 6 is deliberately placed at 23:30 on the last day of March.

## Automatic ID columns

**What it is for:** an `id` column that fills itself on insert, such as a user id, order id, or product id. MySQL only has `AUTO_INCREMENT`; PostgreSQL has several options.

<div class="versions">

#### SERIAL / BIGSERIAL

The old way, still common in tutorials and older tables.

- `SERIAL` = an `INTEGER` column + a sequence (a number generator) named `table_id_seq` + `DEFAULT nextval(...)`. `BIGSERIAL` is the same with a `BIGINT` column.
- `SERIAL` is not a real type. In `\d categories_old` the column shows up as `integer` with the default `nextval('categories_old_id_seq'::regclass)`.
- A manual id is accepted without warning, but the sequence does not move forward.

**Use it when:** maintaining an older table that already uses `SERIAL`. No need to change it if it works.

**Watch out:** after ids are filled in by hand (an import, say), the next insert can collide with an existing id. Sync the sequence with `setval(...)` after an import.

```sql
CREATE TABLE categories_old
  (id SERIAL PRIMARY KEY, name TEXT);

INSERT INTO categories_old (name)
VALUES ('Makanan')
RETURNING id;
-- result: id = 1
INSERT INTO categories_old (id, name)
VALUES (2, 'Manual');
-- result: accepted without error
INSERT INTO categories_old (name)
VALUES ('Minuman');
-- result: ERROR: duplicate key value
--   violates unique constraint
--   "categories_old_pkey"
```

#### IDENTITY ALWAYS ★

The SQL-standard way since PostgreSQL 10. Used by every sample table on this page.

- `GENERATED ALWAYS AS IDENTITY` = the database **always** fills the id.
- An insert with a manual id is rejected, so the accidental collision seen with `SERIAL` cannot happen by mistake.
- If you really need to set the id yourself (importing old data, say), write `OVERRIDING SYSTEM VALUE`.

**Use it when:** creating a new table. This is the default choice.

**Watch out:** `OVERRIDING SYSTEM VALUE` does not move the sequence either. After an import, sync it with `setval(pg_get_serial_sequence('table', 'id'), (SELECT max(id) FROM table))`. Numbers already taken are not given back on `ROLLBACK`, so ids can have gaps.

```sql
CREATE TABLE categories_new (
    id BIGINT GENERATED ALWAYS AS IDENTITY
      PRIMARY KEY,
    name TEXT
);

INSERT INTO categories_new (id, name)
VALUES (5, 'Manual');
-- result: ERROR: cannot insert a
--   non-DEFAULT value into column "id"
--   HINT: Use OVERRIDING SYSTEM VALUE to
--   override.
INSERT INTO categories_new (id, name)
  OVERRIDING SYSTEM VALUE
VALUES (5, 'Import') RETURNING id;
-- result: id = 5
```

#### IDENTITY BY DEFAULT

Like `ALWAYS`, but a manual id is simply accepted.

- `GENERATED BY DEFAULT AS IDENTITY` = the database fills the id **only if** the `id` column is not given.
- If `id` is given, that value is used, with no `OVERRIDING` needed.
- It behaves like `SERIAL`, but with standard syntax.

**Use it when:** the table is often filled with ids from outside, such as syncing from another system or seed data with fixed ids.

**Watch out:** as with `SERIAL`, the sequence does not move when an id is set by hand. Below, id 2 is set manually, and the second normal insert collides at id 2.

```sql
CREATE TABLE categories_sync (
    id BIGINT GENERATED BY DEFAULT
      AS IDENTITY PRIMARY KEY,
    name TEXT
);

INSERT INTO categories_sync (id, name)
VALUES (2, 'From another system');
INSERT INTO categories_sync (name)
VALUES ('A')
RETURNING id;
-- result: id = 1
INSERT INTO categories_sync (name)
VALUES ('B');
-- result: ERROR: duplicate key value
--   violates unique constraint
--   "categories_sync_pkey"
```

#### UUID with gen_random_uuid()

A random UUID as the id, not a running number.

- `UUID` = a dedicated 16-byte type, smaller than storing the UUID as text.
- `gen_random_uuid()` is built in since PostgreSQL 13; no extension needed.
- The id cannot be guessed, so it is safe in URLs (`/orders/e822...`), and it can be generated in the application before the insert.

**Use it when:** users can see the id (URLs, public APIs), or data is created in many places and merged later.

**Watch out:** random UUIDs are not ordered, so `ORDER BY id` is not creation order. Sort by a `created_at` column instead. The index is also bigger than a `BIGINT` one.

```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT
      gen_random_uuid(),
    name TEXT
);

INSERT INTO sessions (name)
VALUES ('web login')
RETURNING id;
-- result: id =
--   e82296a3-6752-4d79-b6fd-78c4c469d07f
--   (random, different every insert)
```

</div>

**Recommendation:** `BIGINT GENERATED ALWAYS AS IDENTITY` for new tables, `UUID` when the id is public. Details in [Creating & Altering Tables](#postgresql--tabel) and the *Sequence* section of [PostgreSQL Special Features](#postgresql--fitur-khusus).

## Insert and upsert

**What it is for:** saving new data, importing data, or "save it if it is new, update it if it exists" (upsert), such as syncing users from a Google login or a shopping cart.

<div class="versions">

#### Many rows at once ★

One `INSERT` with several `VALUES` groups.

- Each `(...)` after `VALUES` = one new row. The values follow the column list order.
- Columns that are not listed (`id`, `tags`) use their DEFAULT.
- `RETURNING id, name` returns the new ids in the same query. MySQL needs a separate `LAST_INSERT_ID()`.

**Use it when:** saving one to a few hundred rows, such as order items. Much faster than inserting one by one in a loop.

**Watch out:** if one row fails (breaking a CHECK, say), every row in that statement fails. Text must use single quotes `'...'`.

```sql
INSERT INTO products
  (name, category, price, stock)
VALUES ('Teh Manis', 'minuman', 8000, 40),
       ('Es Jeruk',  'minuman', 10000, 25)
RETURNING id, name;
-- result: (6, Teh Manis), (7, Es Jeruk)
```

#### INSERT … SELECT

The new rows come from a `SELECT`, not typed by hand.

- `INSERT INTO target (columns...)` = the table and columns to fill.
- `SELECT ... FROM source WHERE ...` = the rows to copy. The number and order of columns must match the target column list.
- Everything runs inside the database; the data never passes through the application.

**Use it when:** copying or archiving data, such as moving out-of-stock products to an archive table.

**Watch out:** columns are matched by **position**, not by name. Write the column list on both sides so they do not get swapped.

```sql
CREATE TABLE products_archive
  (LIKE products INCLUDING DEFAULTS);

INSERT INTO products_archive
  (id, name, category, price, stock, tags)
SELECT
  id,
  name,
  category,
  price,
  stock,
  tags
FROM products
WHERE stock = 0;
-- result: INSERT 0 1 (Keyboard)
```

#### ON CONFLICT DO NOTHING

If a row collides on a unique column, it is skipped without an error.

- `ON CONFLICT (email)` = check for collisions on `email`. The column needs a UNIQUE constraint or a unique index.
- `DO NOTHING` = skip the colliding row; other rows still go in.
- Without `(email)`, every kind of unique collision is skipped.

**Use it when:** "insert it if it is not there yet", such as recording a tag or stopping a double click from creating duplicates.

**Watch out:** `RETURNING` returns nothing for skipped rows (0 rows), so you do not get the existing id. The sequence number is used up even when the row is skipped.

```sql
INSERT INTO users (name, email, city)
VALUES ('Ani Baru', 'ani@mail.com', 'Bogor')
ON CONFLICT (email) DO NOTHING
RETURNING id;
-- result: 0 rows, Ani's data unchanged
```

#### ON CONFLICT DO UPDATE ★

A real upsert: insert if missing, update if present, in one atomic statement.

- `ON CONFLICT (email)` = the unique column to check.
- `DO UPDATE SET name = EXCLUDED.name` = `EXCLUDED` is the row you **tried to insert**. So `EXCLUDED.city` = `'Bogor'` (the new value), while `users.city` = the old value in the table.
- `RETURNING ..., (xmax = 0) AS inserted` = a trick to tell which rows were newly created (`t`) and which were updated (`f`).

**Use it when:** syncing or re-importing data that may already exist. Safe to call from several requests at once.

**Watch out:** one statement must not contain two rows with the same email. That gives `ON CONFLICT DO UPDATE command cannot affect row a second time`. A column without a table name on the right of `=` is also an error: `SET name = name` gives `column reference "name" is ambiguous`.

```sql
INSERT INTO users (name, email, city)
VALUES
  ('Ani Baru', 'ani@mail.com', 'Bogor'),
  ('Eka', 'eka@mail.com', 'Medan')
ON CONFLICT (email) DO UPDATE
SET name = EXCLUDED.name,
    city = EXCLUDED.city
RETURNING
  id,
  name,
  city,
  (xmax = 0) AS inserted;
-- result: (1, Ani Baru, Bogor, f) <- Ani
--   updated
--   (6, Eka, Medan, t) <- Eka newly created
-- id 5 was used up by
-- Ani's colliding row, so Eka gets 6
```

#### Update only when it changed

`DO UPDATE` with `WHERE`, so a row with identical content is not rewritten.

- `WHERE users.city IS DISTINCT FROM EXCLUDED.city` = update only when the old city differs from the new one. `IS DISTINCT FROM` stays correct even when one side is NULL.
- If the `WHERE` is false, the row is neither inserted nor updated. `RETURNING` returns 0 rows.
- `COALESCE(EXCLUDED.city, users.city)` is another variation: if the new value is empty (NULL), the old value is kept.

**Use it when:** a regular sync where most data is unchanged. Unchanged rows are not rewritten and do not fire UPDATE triggers.

**Watch out:** use `IS DISTINCT FROM`, not `<>`. With `<>`, the comparison `NULL <> 'Solo'` is NULL (not true), so Citra, whose city is NULL, would never be updated.

```sql
INSERT INTO users (name, email, city)
VALUES ('Citra', 'citra@mail.com', 'Solo')
ON CONFLICT (email) DO UPDATE
SET city = EXCLUDED.city
WHERE
  users.city IS DISTINCT FROM EXCLUDED.city
RETURNING id, city;
-- result the first time: (3, Solo)
-- run again: 0 rows, the city is already
-- Solo
```

#### ON CONFLICT ON CONSTRAINT

Name the **constraint** instead of the columns.

- `ON CONSTRAINT users_email_key` = the UNIQUE constraint name. The automatic name is `table_column_key`; see it with `\d users`.
- The rest is the same as a normal `DO UPDATE`.
- Handy when the constraint has many columns, so you do not have to list them all.

**Use it when:** the constraint has a clear name and spans several columns, such as `UNIQUE (user_id, product_id)`.

**Watch out:** this works only for constraints, not for a plain unique index (`CREATE UNIQUE INDEX`). A unique index name gives `constraint "..." for table "users" does not exist`. If the constraint is renamed, the query breaks too.

```sql
INSERT INTO users (name, email, city)
VALUES ('Budi B', 'budi@mail.com', NULL)
ON CONFLICT
  ON CONSTRAINT users_email_key DO UPDATE
SET city =
  COALESCE(EXCLUDED.city, users.city)
RETURNING id, name, city;
-- result: (2, Budi, Bandung)
-- name is not in SET so it stays Budi; the
-- new city is NULL so Bandung is kept
```

#### Upsert into a partial unique index

A unique rule that applies to some rows only, such as "one pending order per user".

- `CREATE UNIQUE INDEX ... WHERE status = 'pending'` = unique only among pending rows. Any number of `paid` orders is fine.
- `ON CONFLICT (user_id) WHERE status = 'pending'` = this `WHERE` must be written so PostgreSQL finds the matching index.
- `orders.total + EXCLUDED.total` = add to the old value, like adding to a cart.

**Use it when:** a uniqueness rule applies only under a condition: one active cart per user, one primary address per user.

**Watch out:** if you forget `WHERE status = 'pending'`, you get `there is no unique or exclusion constraint matching the ON CONFLICT specification`. The same error appears when the column is not unique at all.

```sql
CREATE UNIQUE INDEX one_pending_per_user
  ON orders (user_id)
  WHERE status = 'pending';

INSERT INTO orders (user_id, total, status)
VALUES (1, 10000, 'pending')
ON CONFLICT (user_id)
WHERE status = 'pending'
DO UPDATE SET
  total = orders.total + EXCLUDED.total
RETURNING id, total, (xmax = 0) AS inserted;
-- result the first time: (7, 10000, t)
-- repeated with total 5000: (7, 15000, f)
```

</div>

**Recommendation:** insert many rows in one `VALUES`, upsert with `ON CONFLICT (column) DO UPDATE SET ... = EXCLUDED....`. Details in [Insert, Update, Delete & Upsert](#postgresql--crud) and [SQL Tips: Changing Data Safely](#tips-sql--mengubah-data).

## Filtering with WHERE

**What it is for:** searching products from a search box, filtering with a list of ids from the application, and handling columns that may be NULL.

**Input:** `$1` = a parameter sent by the application (the placeholder in Go drivers such as `pgx`).

<div class="versions">

#### ILIKE ★

Text search that ignores upper and lower case.

- In PostgreSQL, `LIKE` and `=` are **case-sensitive**: `'mouse%'` does not match `Mouse Wireless`. In MySQL (default collation) both ignore case.
- `ILIKE` = `LIKE` that ignores case.
- `%` = any text (may be empty), `_` = exactly one character.

**Use it when:** a simple search box, "the name contains this word".

**Watch out:** `ILIKE '%word%'` cannot use a normal B-tree index, so it becomes a seq scan on a big table. That needs a trigram index (see the Special Features chapter). If user input contains `%` or `_`, those characters act as wildcards. Escape them with `\` first.

```sql
SELECT id, name
FROM products
WHERE name LIKE 'mouse%';
-- result: 0 rows (LIKE is case-sensitive)

SELECT id, name
FROM products
WHERE name ILIKE '%mouse%';
-- result: (1, Mouse Wireless)
```

#### lower() = lower()

Match text **exactly**, but ignore case.

- `lower(name)` = turn the column into lower case, `lower('MIE AYAM')` = turn the input into lower case, then compare with `=`.
- It can use an index if there is an expression index `ON users (lower(email))` (see the Index section).
- The same expression index, made `UNIQUE`, stops duplicate emails that differ only in case, such as `ANI@mail.com` and `ani@mail.com`.

**Use it when:** logging in with an email or username, which must match exactly while ignoring case.

**Watch out:** a normal index on `email` is not used for `lower(email)`. The index must be built from exactly the same expression.

```sql
SELECT id, name
FROM products
WHERE lower(name) = lower('MIE AYAM');
-- result: (3, Mie Ayam)
```

#### Regex ~*

Match a pattern with a regular expression.

- `~` = matches the regex, case-sensitive. `~*` = ignores case.
- `!~` and `!~*` = does not match.
- `^(mie|bakso)` = starts with "mie" or "bakso". `^` means the start of the text, `|` means "or".

**Use it when:** a pattern that is hard to write with `LIKE`, such as several alternative words or a specific format (postcode, phone number).

**Watch out:** regex does not use a normal index and is slower than `LIKE`. In MySQL the operator is `REGEXP`, not `~`.

```sql
SELECT id, name
FROM products
WHERE name ~* '^(mie|bakso)';
-- result: (3, Mie Ayam), (4, Bakso Urat)
```

#### = ANY(array) ★

Like `IN`, but the list of values is **one** array.

- `id = ANY($1)` = matches if `id` equals one of the elements of array `$1`.
- The application sends a single parameter holding the list (such as a `[]int64` in Go), of any length.
- An empty array is safe: the result is 0 rows, not an error.
- The opposite: `id <> ALL($1)` = differs from every element.

**Use it when:** the list of ids comes from the application, such as "get the products in this cart". The query keeps one shape however many ids there are.

**Watch out:** `IN ()` with an empty list is a syntax error, and `IN ($1, $2, ...)` has to be rebuilt every time the number of ids changes. `= ANY` avoids both problems.

```sql
PREPARE by_ids(bigint[]) AS
SELECT id, name
FROM products
WHERE id = ANY($1)
ORDER BY id;

EXECUTE by_ids('{1,3}');
-- result: (1, Mouse Wireless),
--   (3, Mie Ayam)
EXECUTE by_ids('{}');
-- result: 0 rows, no error

SELECT id
FROM products
WHERE id IN (1, 3, 99);
-- result: 1, 3
--   (IN with fixed values is fine too)
```

#### IS DISTINCT FROM

"Different" and "equal" comparisons that stay correct when NULL is involved.

- `city <> 'Jakarta'` for Citra (city NULL) is NULL, not true, so Citra is **not** included.
- `city IS DISTINCT FROM 'Jakarta'` = NULL is treated as an ordinary value that differs from 'Jakarta', so Citra is included.
- `IS NOT DISTINCT FROM` = "equal", and `NULL IS NOT DISTINCT FROM NULL` is true. In MySQL this is written `<=>`.

**Use it when:** the column may be NULL and NULL must count as "different", or a filter parameter may be NULL (`city IS NOT DISTINCT FROM $1`).

**Watch out:** `IS DISTINCT FROM` and `IS NOT DISTINCT FROM` cannot use a B-tree index. On test data with 20 thousand users, `city = 'Medan'` used the index, while `city IS NOT DISTINCT FROM 'Medan'` became a seq scan. For ordinary filters, keep using `=` and `<>`.

```sql
SELECT id, name
FROM users
WHERE city <> 'Jakarta';
-- result: (2, Budi)

SELECT id, name
FROM users
WHERE city IS DISTINCT FROM 'Jakarta';
-- result: (2, Budi), (3, Citra)

PREPARE by_city(text) AS
SELECT id, name
FROM users
WHERE city IS NOT DISTINCT FROM $1;
EXECUTE by_city(NULL);
-- result: (3, Citra). With city = $1 the
--   result is 0 rows
```

#### COALESCE and NULLIF

Two small functions for turning NULL into something else, and back.

- `COALESCE(a, b, ...)` = take the first value that is not NULL. Used for fallback values: `COALESCE(city, '-')`.
- `NULLIF(a, b)` = return NULL if `a = b`, otherwise `a`.
- `COALESCE(NULLIF(city, ''), '-')` = empty text and NULL are both shown as `-`.
- `x / NULLIF(y, 0)` = avoid a division-by-zero error; the result is NULL.

**Use it when:** showing a default for missing data, or dividing by a number that can be zero (stock, number of orders).

**Watch out:** every argument of `COALESCE` must have the same type. `COALESCE(stock, '-')` fails with `invalid input syntax for type integer: "-"` because `stock` is a number. Turn it into text first: `COALESCE(stock::text, '-')`. `IFNULL` exists only in MySQL; `COALESCE` exists in both.

```sql
SELECT id, name, COALESCE(city, '-') AS city
FROM users;
-- result: Ani Jakarta, Budi Bandung, Citra
--   -, Dodi Jakarta

SELECT
  name,
  price / NULLIF(stock, 0)
    AS price_per_stock
FROM products WHERE id = 2;
-- result: (Keyboard, NULL). Without NULLIF:
--   ERROR: division by zero
```

</div>

**Recommendation:** `ILIKE` for search, `lower(...) = lower(...)` with an expression index for login, `= ANY($1)` for a list of ids from the application. Details in [Select, ILIKE & Limit](#postgresql--select) and [SQL Tips: Filtering & Search](#tips-sql--filter-pencarian).

## Rows without a match

**What it is for:** finding "users who never ordered", "products never bought", or "categories without products" (an anti-join).

<div class="versions">

#### NOT EXISTS ★

"Get users for whom **no** order exists."

- `WHERE NOT EXISTS (subquery)` = the row is kept if the subquery returns no rows at all.
- `SELECT 1` = the column content does not matter; only whether a row exists is checked.
- `o.user_id = u.id` = links the subquery to the user row being checked.

**Use it when:** finding data without a match. It is safe from NULL and its intent is the clearest to read.

**Watch out:** do not forget the linking condition `o.user_id = u.id`. Without it, the subquery looks at the whole orders table, and the result is 0 rows because orders is never empty.

```sql
SELECT u.id, u.name
FROM users u
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.user_id = u.id
);
-- result: (4, Dodi)
```

#### LEFT JOIN … IS NULL

Join every user with their orders, then keep those that found no match.

- `LEFT JOIN orders o ON o.user_id = u.id` = every user stays. A user without orders gets NULL in the `o.*` columns.
- `WHERE o.id IS NULL` = keep only rows without a match. Use a column that cannot be NULL when a match exists, such as the primary key.

**Use it when:** you also want to show columns from the right table in the same query, or you are used to this pattern from MySQL. The result is the same as `NOT EXISTS`.

**Watch out:** extra conditions on the right table (such as `status = 'paid'`) belong in `ON`, not in `WHERE`. For "users without a paid order", putting `o.status = 'paid'` in `WHERE` returns 0 rows, while the right answer is Dodi.

```sql
SELECT u.id, u.name
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.id IS NULL;
-- result: (4, Dodi)

-- users without a paid order: condition in
-- ON
SELECT u.id, u.name
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
  AND o.status = 'paid'
WHERE o.id IS NULL;
-- result: (4, Dodi)
```

#### NOT IN (the NULL trap)

It looks the simplest, but it is wrong when the subquery contains NULL.

- `u.id NOT IN (SELECT user_id FROM orders)` = the id is not in the list of user_ids.
- Order 5 is a guest buyer with `user_id` NULL. `4 NOT IN (1, 2, NULL)` is NULL (not true), because the database cannot tell whether 4 equals NULL.
- As a result **every** row disappears. There is no error; the result is simply empty.

**Use it when:** the list is a set of fixed values (`NOT IN ('a', 'b')`), or the subquery column is guaranteed NOT NULL.

**Watch out:** this is the most common trap. If you must use `NOT IN`, add `WHERE user_id IS NOT NULL` to the subquery. Safer to use `NOT EXISTS` straight away.

```sql
SELECT u.id, u.name FROM users u
WHERE u.id NOT IN
  (SELECT user_id FROM orders);
-- result: 0 rows, because there is a NULL
--   user_id (guest order)

SELECT u.id, u.name FROM users u
WHERE u.id NOT IN (
  SELECT user_id
  FROM orders
  WHERE user_id IS NOT NULL
);
-- result: (4, Dodi)
```

#### EXCEPT

Set subtraction: all user ids minus the user ids that have orders.

- `SELECT id FROM users` = the first set.
- `EXCEPT SELECT user_id FROM orders` = drop values that also appear in the second set. A NULL in the second set does not break the result.
- Duplicates are removed automatically. `EXCEPT ALL` keeps duplicates.

**Use it when:** comparing two lists of ids, such as "ids in the old table that are missing from the new table" during a data migration.

**Watch out:** the result has only the compared column. If you need the user's name, you have to join again, so for reports `NOT EXISTS` is more practical.

```sql
SELECT id FROM users
EXCEPT
SELECT user_id FROM orders;
-- result: 4
```

</div>

**Recommendation:** `NOT EXISTS`. Avoid `NOT IN (subquery)` unless the column is certainly NOT NULL. Details in [Subquery, Union & CTE](#postgresql--subquery-union-cte) and [SQL Tips: Filtering & Search](#tips-sql--filter-pencarian).

## Aggregation

**What it is for:** summary numbers for dashboards and reports: number of orders, revenue, counts per status, products per category, and subtotals.

<div class="versions">

#### COUNT(*), COUNT(column), COUNT(DISTINCT)

Three ways to count, with different meanings.

- `COUNT(*)` = number of rows, including those with NULL.
- `COUNT(user_id)` = number of rows whose `user_id` is **not** NULL. Guest orders are not counted.
- `COUNT(DISTINCT user_id)` = number of unique values; NULL is not counted.

**Use it when:** `COUNT(*)` for a row count, `COUNT(DISTINCT ...)` for the number of unique customers.

**Watch out:** after a `LEFT JOIN`, use `COUNT(o.id)`, not `COUNT(*)`. Dodi, who has no orders, still has one joined row, so `COUNT(*)` gives him 1 when it should be 0.

```sql
SELECT
  COUNT(*) AS all_rows,
  COUNT(user_id) AS with_user,
  COUNT(DISTINCT user_id) AS unique_users
FROM orders;
-- result: all_rows = 6, with_user = 5,
--   unique_users = 3

SELECT
  u.name,
  COUNT(o.id) AS correct,
  COUNT(*) AS wrong
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id ORDER BY u.id;
-- result: Ani 2/2, Budi 2/2, Citra 1/1,
--   Dodi 0/1
```

#### FILTER ★

Conditional aggregation: several counts with different conditions in one query.

- `COUNT(*) FILTER (WHERE status = 'paid')` = count only the rows that meet the condition.
- `FILTER` works on every aggregate function: `SUM`, `AVG`, `array_agg`, and others.
- The table is read once for all the numbers; no separate queries needed.

**Use it when:** a dashboard needs several numbers at once: paid count, cancelled count, and revenue. The PostgreSQL way, and the easiest to read.

**Watch out:** `SUM(...) FILTER` returns NULL (not 0) when no row matches. Wrap it in `COALESCE(..., 0)`. `COUNT` still gives 0. MySQL has no `FILTER`.

```sql
SELECT
  COUNT(*) FILTER (WHERE status = 'paid')
    AS paid,
  COUNT(*) FILTER
    (WHERE status = 'cancelled')
    AS cancelled,
  SUM(total) FILTER (WHERE status = 'paid')
    AS revenue
FROM orders;
-- result: paid = 4, cancelled = 1, revenue
--   = 460000.00

SELECT
  SUM(total) FILTER
    (WHERE status = 'refund') AS a,
  COALESCE(
    SUM(total) FILTER
      (WHERE status = 'refund'),
    0
  ) AS b
FROM orders;
-- result: a = NULL, b = 0
```

#### SUM(CASE …)

The old way that works in every database.

- `CASE WHEN status = 'paid' THEN 1 ELSE 0 END` = turn each row into 1 or 0, then add them up.
- `COUNT(CASE WHEN ... THEN 1 END)` = without `ELSE`, other rows become NULL and are not counted.
- `SUM(CASE WHEN ... THEN total END)` = add up total only for matching rows.

**Use it when:** the query must run on both MySQL and PostgreSQL. The result is the same as `FILTER`.

**Watch out:** the MySQL trick `SUM(status = 'paid')` does not work in PostgreSQL; it gives `ERROR: function sum(boolean) does not exist`. Use `FILTER` or `CASE`.

```sql
SELECT
  SUM(
    CASE
      WHEN status = 'paid' THEN 1
      ELSE 0
    END
  ) AS paid,
  COUNT(
    CASE
      WHEN status = 'cancelled' THEN 1
    END
  ) AS cancelled,
  SUM(
    CASE WHEN status = 'paid' THEN total END
  ) AS revenue
FROM orders;
-- result: paid = 4, cancelled = 1, revenue
--   = 460000.00
```

#### GROUP BY + HAVING

One result row per group, then filter the groups.

- `WHERE status = 'paid'` = filter **rows** before grouping.
- `GROUP BY user_id` = one result row per user.
- `HAVING SUM(total) >= 100000` = filter **groups** after they are computed.
- `GROUP BY u.id` followed by `SELECT u.name` is allowed, because `id` is the primary key.

**Use it when:** "users with at least 100 thousand in paid orders", "categories with more than 10 products".

**Watch out:** a `SELECT` alias cannot be used in `HAVING`. `HAVING jumlah > 1` gives `ERROR: column "jumlah" does not exist`, although MySQL allows it. Repeat the expression: `HAVING COUNT(*) > 1`. Aliases are allowed in `ORDER BY`.

```sql
SELECT
  user_id,
  COUNT(*) AS jumlah,
  SUM(total) AS total
FROM orders
WHERE status = 'paid'
GROUP BY user_id
HAVING SUM(total) >= 100000
ORDER BY user_id;
-- result: (1, 2, 170000.00),
--   (2, 1, 200000.00)
```

#### string_agg and array_agg

Combine many rows into one text or one array.

- `string_agg(name, ', ' ORDER BY name)` = join names with the separator `', '`, sorted by name. Similar to `GROUP_CONCAT` in MySQL.
- `array_agg(id ORDER BY id)` = collect into a PostgreSQL array, such as `{1,2}`. Go drivers can read it straight into a slice.
- `ORDER BY` goes **inside** the function's parentheses.

**Use it when:** showing a short list per group, such as "the products in each category" on one line.

**Watch out:** the separator in `string_agg` is required. `string_agg(name)` gives `ERROR: function string_agg(text) does not exist`. Without an `ORDER BY` inside, the order of the items is not guaranteed.

```sql
SELECT
  category,
  string_agg(name, ', ' ORDER BY name)
    AS products,
  array_agg(id ORDER BY id) AS ids
FROM products
GROUP BY category
ORDER BY category;
-- result: elektronik | Keyboard, Mouse
--   Wireless | {1,2}
--   makanan | Bakso Urat, Mie Ayam | {3,4}
--   minuman | Kopi Susu | {5}
```

#### ROLLUP + GROUPING

Subtotals and a grand total in one query.

- `GROUP BY ROLLUP (status)` = one row per status, plus one total row at the end with `status` NULL.
- `GROUPING(status)` = 1 if the row is a total row, 0 if it is a normal row.
- `GROUPING SETS ((status), (month), ())` = several groupings at once; `()` means the grand total.

**Use it when:** a report with subtotals, such as revenue per status plus the overall total.

**Watch out:** do not use `COALESCE(status, 'TOTAL')` for the label. If the column itself contains NULL, the real NULL row gets the TOTAL label too. For example, `ROLLUP (status, user_id)` produces two `pending | NULL` rows, one for the guest order and one subtotal. `GROUPING()` tells them apart.

```sql
SELECT
  CASE
    WHEN GROUPING(status) = 1 THEN 'TOTAL'
    ELSE status
  END AS status,
  SUM(total) AS revenue
FROM orders
GROUP BY ROLLUP (status)
ORDER BY GROUPING(status), status;
-- result: cancelled  75000.00
--         paid      460000.00
--         pending    30000.00
--         TOTAL     565000.00
```

</div>

**Recommendation:** `FILTER` for conditional counts, `COUNT(right_column)` after a `LEFT JOIN`, `GROUPING()` to label total rows. Details in [Aggregate, FILTER & Group By](#postgresql--aggregate) and [SQL Tips: Join & Aggregation](#tips-sql--join-agregasi).

## One or N rows per group

**What it is for:** "each user's latest order", "the two most expensive products per category", "the latest price of each product".

<div class="versions">

#### DISTINCT ON ★

Take the **first** row of each group. PostgreSQL only.

- `DISTINCT ON (user_id)` = one row per `user_id`.
- `ORDER BY user_id, created_at DESC` = the order inside each group decides which row is taken. Here, the newest.
- The other columns (`id`, `total`) come from that same row.

**Use it when:** one row per group is enough: latest order per user, latest status per shipment. The shortest query.

**Watch out:** `ORDER BY` must **start** with the same columns as `DISTINCT ON`. Otherwise: `ERROR: SELECT DISTINCT ON expressions must match initial ORDER BY expressions`. Without any `ORDER BY` there is no error, but the row taken is arbitrary. In this data it was actually the **oldest** order.

```sql
SELECT DISTINCT ON (user_id)
  user_id,
  id,
  total,
  created_at
FROM orders
WHERE user_id IS NOT NULL
ORDER BY user_id, created_at DESC;
-- result:
--   (1, 2, 120000.00, 2026-01-20 14:00)
--   (2, 4, 200000.00, 2026-03-02 11:00)
--   (3, 6,  90000.00, 2026-03-31 23:30)
```

#### ROW_NUMBER() ★

Number the rows inside each group, then keep numbers 1 to N.

- `ROW_NUMBER() OVER (PARTITION BY category ORDER BY price DESC)` = numbers 1, 2, 3 in each category; the most expensive gets 1.
- The subquery is needed because a window function cannot be used in `WHERE`.
- `WHERE rn <= 2` = keep the top two per category.

**Use it when:** you need **more than one** row per group, or the query must also run on MySQL 8.

**Watch out:** `ROW_NUMBER` gives tied values different numbers, so one of them is cut off arbitrarily. If ties must all be included, use `RANK()`. Using a window function directly in `WHERE` gives `ERROR: window functions are not allowed in WHERE`.

```sql
SELECT category, name, price
FROM (
    SELECT
      p.*,
      ROW_NUMBER() OVER (
        PARTITION BY category
        ORDER BY price DESC
      ) AS rn
    FROM products p
) t
WHERE rn <= 2
ORDER BY category, price DESC;
-- result: elektronik Keyboard 300000,
--   elektronik Mouse Wireless 150000,
--   makanan Bakso Urat 20000, makanan Mie
--   Ayam 15000,
--         minuman Kopi Susu 18000
```

#### LATERAL

Run a small subquery **for each row** of the left table.

- `LEFT JOIN LATERAL (...) o ON true` = for each user, run a subquery that may use `u.id`.
- Inside it, `ORDER BY created_at DESC LIMIT 1` = that user's latest order. Change to `LIMIT 2` for the two latest.
- `LEFT JOIN ... ON true` = users without orders stay, with NULL columns. `CROSS JOIN LATERAL` would drop them.

**Use it when:** the left table is small (one page of users, say) and the right table is big with an index on `(user_id, created_at)`. Each subquery reads only a few rows from the index.

**Watch out:** if the left table is very big, the subquery runs once per row. In MySQL, `LATERAL` only exists since version 8.0.14.

```sql
SELECT
  u.id,
  u.name,
  o.id AS order_id,
  o.total
FROM users u
LEFT JOIN LATERAL (
    SELECT id, total FROM orders
    WHERE user_id = u.id
    ORDER BY created_at DESC
    LIMIT 1
) o ON true
ORDER BY u.id;
-- result: (1, Ani, 2, 120000.00),
--   (2, Budi, 4, 200000.00),
--   (3, Citra, 6, 90000.00),
--   (4, Dodi, NULL, NULL)
```

</div>

**Recommendation:** `DISTINCT ON` for one row per group, `ROW_NUMBER()` for N rows, `LATERAL` when each group should be read through an index. Details in the *DISTINCT ON* and *LATERAL* sections of [PostgreSQL Special Features](#postgresql--fitur-khusus), [Window Function](#postgresql--window-function), and [SQL Tips: Ranking & Top-N](#tips-sql--ranking-top-n).

## Pagination

**What it is for:** splitting a long list into pages, such as the product list of an online shop or the order history in an app.

**Input:** page 2 with 2 rows per page. The last row of page 1 is order id 2 (`created_at` 2026-01-20 14:00).

<div class="versions">

#### LIMIT + OFFSET

Skip some rows, then take the next few.

- `ORDER BY price DESC, id DESC` = the order must be deterministic. `id` is added so equal prices keep a fixed order.
- `LIMIT 2` = take 2 rows. `OFFSET 2` = skip the first 2 rows (page 1).
- Formula: `OFFSET (page - 1) * size`.
- The SQL-standard form is `OFFSET 2 ROWS FETCH FIRST 2 ROWS ONLY`, with the same result.

**Use it when:** small to medium data, or the user needs to jump to a specific page (page 7).

**Watch out:** the database still reads every skipped row, so `OFFSET 100000` is slow. If new data arrives between two requests, a row can appear twice or be skipped.

```sql
SELECT id, name, price
FROM products
ORDER BY price DESC, id DESC
LIMIT 2 OFFSET 2;
-- result: (4, Bakso Urat, 20000.00),
--   (5, Kopi Susu, 18000.00)
```

#### FETCH FIRST … WITH TIES

Take N rows, plus any other rows tied with the last one.

- `FETCH FIRST 2 ROWS` = take 2 rows.
- `WITH TIES` = if the next rows have the same `ORDER BY` value as row 2, they are included.
- Example: orders 2 and 3 are both on 2026-01-20, so the result has 3 rows.

**Use it when:** a fair "top 3", where everyone with the same score must be included.

**Watch out:** the result can have more than N rows, so it does not suit pages of a fixed size. `WITH TIES` requires `ORDER BY`. MySQL does not have this feature.

```sql
SELECT id, created_at::date AS day
FROM orders
ORDER BY created_at::date
FETCH FIRST 2 ROWS WITH TIES;
-- result: (1, 2026-01-05), (2, 2026-01-20),
--   (3, 2026-01-20)
-- with LIMIT 2 only orders 1 and 2
```

#### Keyset with row comparison ★

The next page starts **after** the last row of the previous page, instead of skipping rows.

- `(created_at, id) < ('2026-01-20 14:00+07', 2)` = a row comparison: compare `created_at` first and, if equal, compare `id`. The values come from the last row of the previous page.
- `ORDER BY created_at DESC, id DESC` must use the same columns and direction as the comparison.
- With an index on `(created_at DESC, id DESC)`, PostgreSQL jumps straight to that position in the index (shown as `Index Cond` in EXPLAIN).

**Use it when:** infinite scroll, cursor-based APIs, or big tables. Page 1 and page 10,000 are equally fast.

**Watch out:** all columns must go the same direction (all `DESC` or all `ASC`). The long form `created_at < x OR (created_at = x AND id < y)` gives the same result, but in EXPLAIN it is only a `Filter`, not used to jump in the index. You cannot jump to a specific page.

```sql
SELECT id, total, created_at
FROM orders
WHERE (created_at, id) <
  ('2026-01-20 14:00+07', 2)
ORDER BY created_at DESC, id DESC
LIMIT 2;
-- result: (3, 75000.00, 2026-01-20 09:00),
--   (1, 50000.00, 2026-01-05 10:00)
```

</div>

**Recommendation:** keyset with row comparison for long lists and APIs, `LIMIT/OFFSET` for small lists that need page numbers. Details in [Select, ILIKE & Limit](#postgresql--select) and [SQL Tips: Index & Performance](#tips-sql--index-performa).

## Update and delete

**What it is for:** changing prices from a list, reducing stock at checkout, deleting based on another table, archiving old data, and emptying a table.

<div class="versions">

#### UPDATE … FROM ★

Update with data from another table or from a `VALUES` list.

- `FROM (VALUES (3, 16000), (4, 22000)) AS v(id, price)` = a temporary table with ids and new prices.
- `WHERE p.id = v.id` = pair each product with a row in `v`. This is the join condition.
- It can also be `FROM other_table t WHERE t.x = p.x`. In MySQL this is written `UPDATE a JOIN b ON ... SET ...`.

**Use it when:** updating many rows with different values in one query, such as importing a price list.

**Watch out:** if one target row matches **several** rows in `FROM`, PostgreSQL does not raise an error and uses one of them arbitrarily. Example: Budi has two orders, and `UPDATE users SET name = o.status FROM orders o ...` silently changed Budi's name to `cancelled`. Make sure the pairing is one to one.

```sql
UPDATE products p
SET price = v.price
FROM (VALUES (3, 16000), (4, 22000))
  AS v(id, price)
WHERE p.id = v.id
RETURNING p.id, p.name, p.price;
-- result: (3, Mie Ayam, 16000.00),
--   (4, Bakso Urat, 22000.00)
```

#### UPDATE with CASE

The new value is chosen per row with `CASE`.

- `CASE id WHEN 1 THEN 8 WHEN 2 THEN 5 ELSE stock END` = id 1 becomes 8, id 2 becomes 5, the rest stays.
- `WHERE id IN (1, 2)` = limit the rows that change. Without it, every row is updated (to the same value).
- `RETURNING` shows the values after the change.

**Use it when:** several rows get different values, and the query must also run on MySQL.

**Watch out:** do not forget `ELSE stock`. Without `ELSE`, rows that do not match get NULL. The NOT NULL `stock` column rejects it with `null value in column "stock" of relation "products" violates not-null constraint`. A nullable column would lose its value without any error.

```sql
UPDATE products
SET stock = CASE id
  WHEN 1 THEN 8
  WHEN 2 THEN 5
  ELSE stock
END
WHERE id IN (1, 2)
RETURNING id, stock;
-- result: (1, 8), (2, 5)
```

#### Reduce stock atomically ★

Do the arithmetic inside the database and check the condition in the same statement.

- `SET stock = stock - 3` = computed from the latest value in the database, not from a number the application read earlier.
- `AND stock >= 3` = succeeds only if there is enough stock.
- `RETURNING` returns 1 row on success, 0 rows if stock is short. The application just checks the row count.

**Use it when:** checkout, balances, quotas, or counters. Two simultaneous requests cannot push stock below zero.

**Watch out:** do not read the stock first and then send `SET stock = 2` from the application, because another request can slip in between. Without `AND stock >= 3`, the CHECK constraint rejects it with `new row for relation "products" violates check constraint "products_stock_check"`.

```sql
UPDATE products SET stock = stock - 3
WHERE id = 4 AND stock >= 3
RETURNING id, stock;
-- result the first time: (4, 2)
-- repeated: 0 rows, only 2 left
```

#### See the old and new values

In PostgreSQL 16, `RETURNING` only sees the **new** values. The old value can be fetched through a subquery in `FROM`.

- `FROM (SELECT id, stock FROM products WHERE id = 1 FOR UPDATE) old` = read the same row before it changes, and lock it.
- `RETURNING old.stock, p.stock` = `old.stock` is the value before, `p.stock` the value after.
- `FOR UPDATE` makes sure no other transaction changes the row between the read and the update.

**Use it when:** writing changes to an audit log, or returning "stock went from 10 to 8" to the application.

**Watch out:** without `FOR UPDATE`, the "old" value can be stale if there is a concurrent update. If the audit log is needed everywhere, a trigger is safer than relying on every query.

```sql
UPDATE products p
SET stock = p.stock - 2
FROM (
  SELECT id, stock
  FROM products
  WHERE id = 1
  FOR UPDATE
) old
WHERE p.id = old.id
RETURNING
  p.id,
  old.stock AS old_stock,
  p.stock AS new_stock;
-- result: (1, 10, 8)
```

#### DELETE … USING

Delete rows based on a condition in another table.

- `DELETE FROM orders o` = the table to delete from.
- `USING users u` = another table used for the condition.
- `WHERE u.id = o.user_id AND u.email = ...` = the join condition and the filter.
- In MySQL this is written `DELETE o FROM orders o JOIN users u ON ...`.

**Use it when:** "delete this user's cancelled orders", or delete data that matches a list in another table.

**Watch out:** if you forget the join condition, every orders row matches every user, so every order that passes the other filters is deleted. Try it as a `SELECT` first, or run it inside `BEGIN`.

```sql
DELETE FROM orders o
USING users u
WHERE u.id = o.user_id
  AND u.email = 'budi@mail.com'
  AND o.status = 'cancelled'
RETURNING o.id, o.status;
-- result: (3, cancelled)
```

#### Move data with a writable CTE ★

`DELETE ... RETURNING` inside `WITH`, with the result inserted straight into another table.

- `WITH moved AS (DELETE ... RETURNING *)` = delete the rows and return their content as a temporary table `moved`.
- `INSERT INTO orders_archive SELECT * FROM moved` = insert the deleted rows into the archive table.
- The delete and the insert happen in one statement, so it is atomic: if the insert fails, the delete is undone.

**Use it when:** archiving old data, or moving jobs from a queue to a history table. MySQL cannot do this in one statement.

**Watch out:** foreign keys still apply. Deleting an order that still has a payment is rejected with `update or delete on table "orders" violates foreign key constraint "payments_order_id_fkey" on table "payments"`. The example below only moves cancelled orders, which have no payment.

```sql
CREATE TABLE orders_archive (LIKE orders);

WITH moved AS (
    DELETE FROM orders
    WHERE status = 'cancelled'
    RETURNING *
)
INSERT INTO orders_archive
SELECT *
FROM moved
RETURNING id, status;
-- result: (3, cancelled). The orders table
--   keeps ids 1, 2, 4, 5, 6
```

#### TRUNCATE vs DELETE

Two ways to empty a table.

- `DELETE FROM jobs` = delete rows one by one. It can take a `WHERE`, DELETE triggers fire, and the sequence is not reset.
- `TRUNCATE jobs RESTART IDENTITY` = empty the whole table at once, much faster for big tables. `RESTART IDENTITY` restarts ids at 1.
- In PostgreSQL, `TRUNCATE` can be rolled back when run inside a transaction. In MySQL it cannot.

**Use it when:** `TRUNCATE` to empty a staging table or test data. `DELETE` to remove part of the data.

**Watch out:** `TRUNCATE orders` is rejected with `cannot truncate a table referenced in a foreign key constraint` because payments points to orders. `TRUNCATE orders CASCADE` also empties the **whole** payments table, so be careful.

```sql
DELETE FROM jobs;
INSERT INTO jobs DEFAULT VALUES
RETURNING id;
-- result: id = 4 (sequence continues)

TRUNCATE jobs RESTART IDENTITY;
INSERT INTO jobs DEFAULT VALUES
RETURNING id;
-- result: id = 1 (sequence restarted)
```

</div>

**Recommendation:** `UPDATE ... FROM (VALUES ...)` for bulk updates, `stock = stock - n WHERE stock >= n` for counters, a writable CTE to move data. Always try it inside `BEGIN` first. Details in [Insert, Update, Delete & Upsert](#postgresql--crud), the *Writable CTE* section of [PostgreSQL Special Features](#postgresql--fitur-khusus), and [SQL Tips: Changing Data Safely](#tips-sql--mengubah-data).

## Dates and times

**What it is for:** daily and monthly reports, "orders this month" filters, payment deadlines, and charts where empty months still show up.

<div class="versions">

#### Half-open range ★

`>=` the start and `<` the start of the next period.

- `created_at >= '2026-03-01'` = from midnight on 1 March.
- `created_at < '2026-04-01'` = up to just before midnight on 1 April, so 23:30 on the 31st is still included.
- The column is compared as is, so an index on `created_at` can be used.
- Month start from any date: `date_trunc('month', x)` and `date_trunc('month', x) + interval '1 month'`.

**Use it when:** every period filter: today, this month, a date range from a form.

**Watch out:** a date without a time on a `TIMESTAMPTZ` column is read as midnight in the session's time zone. Make sure the application session uses the right zone.

```sql
SELECT id, created_at
FROM orders
WHERE created_at >= '2026-03-01'
  AND created_at <  '2026-04-01'
ORDER BY id;
-- result: 4, 5, 6
--   (including the 23:30 order on the 31st)
```

#### ::date and BETWEEN

Two common ways, each with its own trap.

- `created_at BETWEEN '2026-03-01' AND '2026-03-31'` = the upper bound is `2026-03-31 00:00`, so the 23:30 order on the 31st is **lost**.
- `created_at::date BETWEEN ...` = the result is correct, because the time is dropped first.
- But `created_at::date` changes the column, so a normal index on `created_at` is not used (seq scan).

**Use it when:** a one-off query on a small table, or on a column that really is of type `DATE`.

**Watch out:** an index on `(created_at::date)` for a `TIMESTAMPTZ` column is rejected with `functions in index expression must be marked IMMUTABLE`, because the result depends on the session time zone. Just use a half-open range.

```sql
SELECT id FROM orders
WHERE created_at BETWEEN
  '2026-03-01' AND '2026-03-31';
-- result: 4, 5 (order 6 at 23:30 is lost)

SELECT id FROM orders
WHERE created_at::date BETWEEN
  '2026-03-01' AND '2026-03-31';
-- result: 4, 5, 6
--   (correct, but does not use the index)
```

#### date_trunc per month ★

Cut a time down to the start of its period, then group.

- `date_trunc('month', created_at)` = turn every time into the start of its month, such as `2026-03-31 23:30` into `2026-03-01 00:00`.
- `::date` = drop the time so it shows `2026-03-01`.
- `GROUP BY 1` = group by the first column of the `SELECT`.
- Other units: `'day'`, `'week'` (starts on Monday), `'year'`, `'hour'`.

**Use it when:** reports per day, week, or month. The result is still a time type, so it can be sorted and joined.

**Watch out:** `date_trunc` on `TIMESTAMPTZ` uses the session time zone. A UTC session can put an order at 05:00 Jakarta time on 1 April into March. `to_char(created_at, 'YYYY-MM')` works too, but the result is text.

```sql
SELECT
  date_trunc('month', created_at)::date
    AS month,
  COUNT(*) AS orders,
  SUM(total) AS revenue
FROM orders
GROUP BY 1
ORDER BY 1;
-- result: 2026-01-01 | 3 | 245000.00
--   2026-03-01 | 3 | 320000.00
--   (February does not appear)
```

#### generate_series for empty months

Build a series of every month, then `LEFT JOIN` the data.

- `generate_series('2026-01-01'::timestamptz, '2026-03-01', interval '1 month')` = a series of month starts: January, February, March.
- `LEFT JOIN orders o ON ... >= b.month AND ... < b.month + interval '1 month'` = pair each month with its orders using a half-open range.
- `COUNT(o.id)` and `COALESCE(SUM(...), 0)` = a month without orders gets 0 instead of disappearing.

**Use it when:** a chart or report where every period must appear, including empty ones. MySQL needs a recursive CTE to build the series.

**Watch out:** use `COUNT(o.id)`, not `COUNT(*)`, so an empty month is 0. A `generate_series` with an interval step returns `timestamptz`, even when the start is a `date`.

```sql
SELECT b.month::date AS month,
       COUNT(o.id) AS orders,
       COALESCE(SUM(o.total), 0) AS revenue
FROM generate_series(
  '2026-01-01'::timestamptz,
  '2026-03-01',
  interval '1 month'
) AS b(month)
LEFT JOIN orders o
       ON o.created_at >= b.month
      AND o.created_at < b.month +
        interval '1 month'
GROUP BY b.month
ORDER BY b.month;
-- result: 2026-01-01 | 3 | 245000.00
--         2026-02-01 | 0 | 0
--         2026-03-01 | 3 | 320000.00
```

#### Arithmetic with intervals

Add or subtract time, and compute date differences.

- `created_at + interval '30 minutes'` = a payment deadline.
- `now() - interval '7 days'` = seven days ago, for a "last week" filter.
- `date - date` = the difference in days (a whole number). `age(a, b)` = the difference in years, months, and days.
- `date + 30` = add 30 days.

**Use it when:** payment deadlines, voucher validity, "users who have not logged in for 30 days".

**Watch out:** `+ interval '1 month'` from 31 January gives 28 February (the last day of that month), not 3 March. `date + interval` returns a `timestamp` (with a time), while `date + 30` stays a `date`.

```sql
SELECT
  id,
  created_at + interval '30 minutes'
    AS pay_deadline
FROM orders WHERE id = 5;
-- result: (5, 2026-03-15 16:30:00+07)

SELECT
  '2026-01-31'::date + interval '1 month'
    AS a,
  '2026-01-31'::date + 30 AS b,
  '2026-03-31'::date - '2026-01-31'::date
    AS days_between,
  age(
    '2026-03-31'::date,
    '2026-01-31'::date
  ) AS age;
-- result: a = 2026-02-28 00:00:00, b =
--   2026-03-02, days_between = 59, age = 2
--   mons
```

#### timestamptz vs timestamp

Store with a time zone, display in whatever zone is asked for.

- `TIMESTAMPTZ` = stored as UTC, displayed in the session's `TimeZone` setting. The same moment, displayed to match.
- `TIMESTAMP` = no zone. A `+07` offset in the input is silently dropped.
- `AT TIME ZONE 'Asia/Makassar'` = turn a `TIMESTAMPTZ` into the local time in that zone (the result is a `TIMESTAMP`).

**Use it when:** `TIMESTAMPTZ` for every "when did this happen" column (`created_at`, `paid_at`). `TIMESTAMP` is almost never needed.

**Watch out:** `::date`, `date_trunc`, and date filters follow the session zone. An order at 05:00 Jakarta time on 1 April is 31 March in a UTC session. Set `TimeZone` on the application connection, or write `AT TIME ZONE 'Asia/Jakarta'` explicitly.

```sql
SELECT
  '2026-03-31 23:30+07'::timestamptz AS tz,
  '2026-03-31 23:30+07'::timestamp AS no_tz;
-- result: tz = 2026-03-31 23:30:00+07,
--   no_tz = 2026-03-31 23:30:00
--   (offset dropped)

SELECT
  created_at AT TIME ZONE 'UTC' AS utc,
  created_at AT TIME ZONE 'Asia/Makassar'
    AS wita
FROM orders WHERE id = 6;
-- result: utc = 2026-03-31 16:30:00, wita =
--   2026-04-01 00:30:00

SET TimeZone = 'UTC';
SELECT
  '2026-04-01 05:00+07'::timestamptz::date;
-- result: 2026-03-31 (in an Asia/Jakarta
--   session: 2026-04-01)
```

</div>

**Recommendation:** `TIMESTAMPTZ` columns, filters with half-open ranges, reports with `date_trunc`, and `generate_series` when empty periods must show. Details in the *date_trunc* and *generate_series* sections of [PostgreSQL Special Features](#postgresql--fitur-khusus) and [SQL Tips: Reports by Date](#tips-sql--laporan-tanggal).

## JSONB and arrays

**What it is for:** storing data whose shape varies (payment details per method, user settings) in a `JSONB` column, and small lists (tags, labels) in an array column.

<div class="versions">

#### ->, ->>, and #>>

Reading values from JSONB.

- `metadata -> 'method'` = the result is **JSONB** (`"ewallet"`, still with quotes).
- `metadata ->> 'method'` = the result is **text** (`ewallet`). Use this to compare with text or to display.
- `metadata -> 'customer' ->> 'city'` = go down a level. `metadata #>> '{customer,city}'` = the same, written as a path.
- `metadata -> 'tags' ->> 0` = an element of a JSON array; indexes start at **0**.

**Use it when:** displaying or filtering on one value from JSONB.

**Watch out:** `metadata -> 'method' = 'ewallet'` is an error (`invalid input syntax for type json`) because it compares JSONB with text. Use `->>`. A missing key gives NULL, not an error. For numbers, cast first: `(metadata ->> 'fee')::numeric`.

```sql
SELECT
  id,
  metadata -> 'method' AS json_val,
  metadata ->> 'method' AS text_val,
  metadata -> 'customer' ->> 'city' AS city,
  metadata #>> '{customer,city}'
    AS city_path,
  metadata -> 'tags' ->> 0 AS first_tag
FROM payments WHERE id = 1;
-- result: (1, "ewallet", ewallet, Jakarta,
--   Jakarta, promo)
```

#### @> (contains) ★

"Does this JSONB contain the following piece of JSON?"

- `metadata @> '{"method": "ewallet"}'` = the `method` key has the value `"ewallet"`.
- `metadata @> '{"tags": ["promo"]}'` = the `tags` array contains `"promo"` (other elements are allowed).
- It can use a GIN index on `metadata`. With 50 thousand rows, EXPLAIN shows `Bitmap Index Scan on idx_payments_metadata`.

**Use it when:** filtering on JSONB content in a big table. This is the most efficient JSONB operator.

**Watch out:** `metadata ->> 'method' = 'ewallet'` gives the same result but does **not** use the GIN index (EXPLAIN: `Seq Scan`). To make `->>` fast, create an expression index `ON payments ((metadata ->> 'method'))`.

```sql
SELECT id
FROM payments
WHERE metadata @> '{"method": "ewallet"}';
-- result: 1, 3

SELECT id
FROM payments
WHERE metadata @> '{"tags": ["promo"]}';
-- result: 1, 3
```

#### ? (key exists)

Check whether a key, or a text element of a JSON array, exists.

- `metadata ? 'bank'` = has the key `bank`.
- `metadata ?| array['bank', 'provider']` = has **any** of these keys. `?&` = has **all** of them.
- `metadata -> 'tags' ? 'new'` = the `tags` array contains the text `"new"`.
- It can use the same GIN index as `@>`.

**Use it when:** filtering data that has a given field, such as payments that record a bank.

**Watch out:** `?` only checks keys at the top level. For nested keys, use `@>` or `metadata -> 'customer' ? 'city'`.

```sql
SELECT id
FROM payments
WHERE metadata ? 'bank';
-- result: 2, 4

SELECT id
FROM payments
WHERE metadata -> 'tags' ? 'new';
-- result: 3
```

#### jsonb_set, ||, and -

Change part of a JSONB value without rewriting all of it.

- `jsonb_set(metadata, '{customer,city}', '"Surabaya"')` = replace the value at that path. The new value must be JSONB: text is written `'"Surabaya"'` or `to_jsonb('Surabaya'::text)`.
- `metadata || '{"status": "settled"}'` = merge; the same key is overwritten.
- `metadata - 'bank'` = remove a key.

**Use it when:** changing one field (status, note) in a JSONB column.

**Watch out:** `jsonb_set` silently **changes nothing** if the parent of the path does not exist. Payment 3 has no `customer`, so `'{customer,city}'` is not created. If the new value is NULL, the whole `jsonb_set` result becomes NULL, and a NOT NULL column rejects it with `null value in column "metadata"`.

```sql
UPDATE payments
SET metadata = jsonb_set(
  metadata,
  '{customer,city}',
  '"Surabaya"'
)
WHERE id = 1
RETURNING metadata -> 'customer';
-- result: {"city": "Surabaya"}

UPDATE payments
SET metadata = metadata ||
  '{"status": "settled"}'
WHERE id = 4 RETURNING metadata;
-- result: {"bank": "BCA", "method":
--   "transfer", "status": "settled"}

UPDATE payments
SET metadata = metadata - 'bank'
WHERE id = 4 RETURNING metadata;
-- result: {"method": "transfer", "status":
--   "settled"}
```

#### Searching arrays

A `TEXT[]` column, not JSON, with array operators.

- `'promo' = ANY(tags)` = the array contains `promo`.
- `tags @> ARRAY['promo', 'new']` = contains **all** of these elements.
- `tags && ARRAY['new', 'vip']` = shares **at least one** element.
- `tags[1]` = the first element. PostgreSQL array indexes start at **1**.

**Use it when:** a small list that is always read together with its row, such as product tags. `@>` and `&&` can use a GIN index.

**Watch out:** `cardinality(tags)` gives 0 for an empty array, but `array_length(tags, 1)` gives NULL. If the elements need extra data (tag name, colour) or a foreign key, use a join table.

```sql
SELECT id, name
FROM products
WHERE 'promo' = ANY(tags);
-- result: 1, 2, 5

SELECT id, name
FROM products
WHERE tags @> ARRAY['promo', 'new'];
-- result: 1

SELECT id, name
FROM products
WHERE tags && ARRAY['new', 'vip'];
-- result: 1, 4
```

#### Changing and expanding arrays

Add, remove, and turn an array into rows.

- `array_append(tags, 'sale')` = add at the end. `array_remove(tags, 'promo')` = remove every element with that value.
- `tags || 'sale'::text` = add an element with the operator.
- `unnest(tags)` = one row per element. With `GROUP BY` you can count how often each tag is used.

**Use it when:** adding or removing tags, and building tag statistics.

**Watch out:** `tags || 'sale'` without `::text` is an error, because `'sale'` is read as an array: `malformed array literal: "sale"`. Use `array_append` to be safe.

```sql
SELECT unnest(tags) AS tag, COUNT(*)
FROM products GROUP BY 1 ORDER BY 2 DESC, 1;
-- result: promo 3, new 2

UPDATE products
SET tags = array_append(tags, 'sale')
WHERE id = 3
RETURNING tags;
-- result: {sale}

UPDATE products
SET tags = array_remove(tags, 'promo')
WHERE id = 1
RETURNING tags;
-- result: {new}
```

</div>

**Recommendation:** `->>` for reading, `@>` with a GIN index for filtering, `jsonb_set` to change one field (make sure the parent exists). Arrays suit simple tags. Details in [JSONB](#postgresql--jsonb-array) and the *Array* section of [PostgreSQL Special Features](#postgresql--fitur-khusus).

## CTE

**What it is for:** breaking a long query into named steps, and walking hierarchical data such as categories, org charts, or reply threads.

<div class="versions">

#### Plain WITH ★

Give a subquery a name, then use it in the main query.

- `WITH paid AS (...)` = a subquery named `paid`, holding the paid total per user.
- The main query uses `paid` like a normal table.
- Since PostgreSQL 12, a CTE used **once** is merged into the main query (inlined). Outer filters are pushed inside, and indexes can still be used.

**Use it when:** the query has several steps, so it reads top to bottom. No extra cost compared with a subquery.

**Watch out:** a CTE is **not** inlined if it is used more than once, contains a volatile function such as `random()`, or contains `INSERT/UPDATE/DELETE`. In EXPLAIN it shows up as `CTE Scan`.

```sql
WITH paid AS (
    SELECT user_id, SUM(total) AS total
    FROM orders
    WHERE status = 'paid'
    GROUP BY user_id
)
SELECT u.name, p.total
FROM paid p
JOIN users u ON u.id = p.user_id
ORDER BY p.total DESC;
-- result: Budi 200000.00, Ani 170000.00,
--   Citra 90000.00
```

#### MATERIALIZED / NOT MATERIALIZED

Decide yourself whether the CTE is computed once and stored, or inlined.

- `AS MATERIALIZED` = compute once, store the result; outer filters are not pushed inside (like PostgreSQL 11 and older).
- `AS NOT MATERIALIZED` = force inlining, even when it is used more than once.
- Check it with EXPLAIN: a `CTE Scan on o` means materialized. If the plan reads the `orders` table directly (no `CTE Scan`), it was inlined.

**Use it when:** `MATERIALIZED` for a heavy CTE used many times, or to stop the optimizer from reordering that part. `NOT MATERIALIZED` when a CTE is used twice but the outer filter must use an index.

**Watch out:** `MATERIALIZED` on a big CTE means the outer filter `WHERE id = 3` cannot use an index, so the whole CTE is computed first. Do not add it without checking EXPLAIN.

```sql
EXPLAIN (COSTS OFF)
WITH o AS (SELECT * FROM orders)
SELECT *
FROM o
WHERE id = 3;
-- result: Index Scan using orders_pkey
--   on orders, Index Cond: (id = 3)
--   <- inlined, the primary key index
--   is used
--   (on a small, already ANALYZEd table it
--   can also be Seq Scan on orders)

EXPLAIN (COSTS OFF)
WITH o AS MATERIALIZED
  (SELECT * FROM orders)
SELECT *
FROM o
WHERE id = 3;
-- result: CTE Scan on o, Filter: (id = 3)
--   <- computed first
--           CTE o -> Seq Scan on orders
```

#### WITH RECURSIVE

A CTE that calls itself, for hierarchical data.

- The first part (before `UNION ALL`) = the starting point: the Makanan category.
- The second part = the repeating step: find the children of rows already found (`c.parent_id = t.id`). It stops when there are no more children.
- `t.path || ' > ' || c.name` = build the full path, `t.level + 1` = the depth.

**Use it when:** category trees, nested menus, manager-employee chains, reply threads.

**Watch out:** if the data forms a loop (A is B's parent, B is A's parent), the query repeats forever. On PostgreSQL 14+, add `CYCLE id SET is_cycle USING visited` after the CTE's parentheses to stop it. Column types in the first and second parts must match, otherwise you get `recursive query "tree" column ... has type ... in non-recursive term but type ... overall`.

```sql
WITH RECURSIVE tree AS (
    SELECT
      id,
      name,
      1 AS level,
      name AS path
    FROM categories WHERE id = 1
    UNION ALL
    SELECT
      c.id,
      c.name,
      t.level + 1,
      t.path || ' > ' || c.name
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, level, path
FROM tree
ORDER BY path;
-- result: 1 | 1 | Makanan
--         4 | 2 | Makanan > Bakso
--         2 | 2 | Makanan > Mie
--         3 | 3 | Makanan > Mie > Mie Kuah
```

</div>

**Recommendation:** plain `WITH` for readability. `MATERIALIZED` only after checking EXPLAIN. `WITH RECURSIVE` for hierarchical data. Details in [Subquery, Union & CTE](#postgresql--subquery-union-cte) and the *MATERIALIZED* section of [PostgreSQL Special Features](#postgresql--fitur-khusus).

## Locks

**What it is for:** stopping two processes from changing the same data at once, such as two checkouts for the last item in stock, several workers taking jobs from a queue, or a cron job that must not run twice.

Every card in this section was tried with two `psql` sessions at once: session A holds the lock, session B runs the card's query.

<div class="versions">

#### FOR UPDATE

Lock the rows you read until the transaction ends.

- `SELECT ... FOR UPDATE` = read the rows and lock them. Other transactions that want to change or lock the same rows must **wait**.
- The lock is released on `COMMIT` or `ROLLBACK`.
- `FOR SHARE` = a weaker lock: others can still take `FOR SHARE`, but cannot change the row.

**Use it when:** a "read, compute in the application, then write" pattern that cannot be turned into a single `UPDATE`, such as a transfer between two accounts.

**Watch out:** keep the transaction short. Do not call an external API while holding the lock. Locking several rows in a different order in two transactions can cause `deadlock detected`. Lock in the same order, such as `ORDER BY id`.

```sql
BEGIN;
SELECT id, stock
FROM products
WHERE id = 1
FOR UPDATE;
-- result: (1, 10). Another session locking
--   id 1 waits here
UPDATE products
SET stock = stock - 1
WHERE id = 1;
COMMIT;
-- lock released, the other session
-- continues
```

#### NOWAIT and lock_timeout

Do not wait long if the row is locked.

- `FOR UPDATE NOWAIT` = if the row is locked, fail immediately. No waiting at all.
- `SET lock_timeout = '1s'` = wait at most 1 second, then fail. Applies to every kind of lock in that session.
- `SET LOCAL lock_timeout` inside a transaction = applies only until the transaction ends.

**Use it when:** a user request that should fail fast ("being processed, try again") rather than hang. `lock_timeout` also matters for `ALTER TABLE` migrations in production.

**Watch out:** this error breaks the transaction (`current transaction is aborted`), so you must `ROLLBACK` before trying again. The application needs to catch this error and tell it apart from others.

```sql
SELECT id
FROM jobs
WHERE id = 1
FOR UPDATE NOWAIT;
-- result: ERROR: could not obtain lock
--   on row in relation "jobs"

SET lock_timeout = '1s';
SELECT id FROM jobs WHERE id = 1 FOR UPDATE;
-- result (after 1 second): ERROR: canceling
-- statement due to lock timeout
```

#### SKIP LOCKED ★

Skip rows that are locked, take the next one.

- The subquery `SELECT id ... ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED` = find the earliest pending job that is **not** held by another worker, and lock it.
- `UPDATE ... SET status = 'processing' WHERE id = (...)` = mark that job in the same statement.
- `RETURNING id, status` = the worker knows right away which job it got.

**Use it when:** a job queue with several workers. Each worker gets a different job without waiting for the others. MySQL needs two steps (SELECT then UPDATE); PostgreSQL needs one statement.

**Watch out:** without `SKIP LOCKED`, the second worker waits until the first one finishes, so all workers queue up one by one. If no job is left, the result is 0 rows. That is the signal for the worker to rest for a moment.

```sql
-- session A is holding job 1
-- (SELECT ... WHERE id = 1 FOR UPDATE)
UPDATE jobs
SET
  status = 'processing',
  started_at = now()
WHERE id = (
    SELECT id FROM jobs
    WHERE status = 'pending'
    ORDER BY id
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, status;
-- result: (2, processing). Job 1
--   is skipped, no waiting
```

#### Advisory lock

A lock on a **number** you choose, not tied to a row or table.

- `pg_advisory_xact_lock(42)` = take lock number 42, waiting if another session holds it. Released automatically when the transaction ends.
- `pg_try_advisory_lock(42)` = try to take it without waiting: `true` if you got it, `false` if it is held.
- The version without `xact` is a **session** lock: it is kept after `COMMIT`, until `pg_advisory_unlock(42)` is called or the connection closes.

**Use it when:** a cron job or task that must not run twice across several servers, or locking something that has no row yet (such as "the import for merchant 42").

**Watch out:** a session lock (without `xact`) can be left behind if you forget to unlock it, especially through a connection pool that reuses connections. Prefer `pg_advisory_xact_lock` when you can. Unlocking a lock you do not hold returns `false` with `WARNING: you don't own a lock of type ExclusiveLock`.

```sql
-- session A: BEGIN; SELECT
-- pg_advisory_lock(42),
-- pg_advisory_xact_lock(7); COMMIT;
SELECT
  pg_try_advisory_lock(42) AS got_42,
  pg_try_advisory_xact_lock(7) AS got_7;
-- result: got_42 = f (session A's session
--   lock is still held after COMMIT)
--   got_7 = t
--   (the xact lock was released at COMMIT)
```

</div>

**Recommendation:** `UPDATE ... WHERE id = (SELECT ... FOR UPDATE SKIP LOCKED) RETURNING` for job queues, `pg_advisory_xact_lock` to stop duplicate runs, and `lock_timeout` so nothing waits forever. Details in [Transaction, MVCC & Locking](#postgresql--transaction-lock) and the *Advisory lock* section of [PostgreSQL Special Features](#postgresql--fitur-khusus).

## Indexes and EXPLAIN

**What it is for:** speeding up queries that run often, such as order history per user, the pending order queue, login by email, and JSONB filters.

The EXPLAIN results in this section were taken after filling the tables with 20 thousand users, 200 thousand orders, and 50 thousand payments, then running `ANALYZE`. With the 6-row sample data, PostgreSQL always picks a seq scan because it is cheaper.

<div class="versions">

#### Composite index ★

One index over several columns.

- `ON orders (user_id, created_at)` = sorted by `user_id`, then by `created_at` within each user.
- A match for `WHERE user_id = ? ORDER BY created_at DESC LIMIT 5`: PostgreSQL reads the index backwards (`Index Scan Backward`), with no sort.
- This index also serves `WHERE user_id = ?` on its own.

**Use it when:** a query filters with `=` on one column and then sorts or filters a range on another. This is the index you need most often.

**Watch out:** column order matters. This index is **not** used for `WHERE created_at >= ...` alone, because `created_at` is not the first column (EXPLAIN result: seq scan). PostgreSQL also does not create indexes for foreign keys automatically, so `orders.user_id` needs its own index.

```sql
CREATE INDEX idx_orders_user_created
  ON orders (user_id, created_at);

EXPLAIN (COSTS OFF)
SELECT *
FROM orders
WHERE user_id = 42
ORDER BY created_at DESC
LIMIT 5;
-- result: Limit
--   -> Index Scan Backward using
--   idx_orders_user_created on orders
--                Index Cond: (user_id = 42)
```

#### Partial index

An index only for rows that meet a condition.

- `WHERE status = 'pending'` in `CREATE INDEX` = only pending orders go into the index. If pending is 5% of the data, the index is small and fast.
- The query must contain the same condition (`WHERE status = 'pending'`) for the index to be used.
- A partial unique index can also enforce "unique only for some rows" (see the Insert and upsert section).

**Use it when:** queries often look for a small part of the data: pending orders, unprocessed jobs, rows that are not deleted (`deleted_at IS NULL`).

**Watch out:** queries for other statuses (`status = 'paid'`) cannot use this index (EXPLAIN result: seq scan + sort). MySQL has no partial indexes.

```sql
CREATE INDEX idx_orders_pending
  ON orders (created_at)
  WHERE status = 'pending';

EXPLAIN (COSTS OFF)
SELECT id
FROM orders
WHERE status = 'pending'
ORDER BY created_at
LIMIT 10;
-- result: Limit -> Index Scan using
--   idx_orders_pending on orders
```

#### Expression index

An index on the result of an expression, not on the column itself.

- `ON users (lower(email))` = the index stores the lower-case email.
- The query must use **exactly the same** expression: `WHERE lower(email) = lower($1)`.
- Made `UNIQUE`, this index stops duplicate emails that differ only in case: `Key (lower(email))=(ani@mail.com) already exists`.

**Use it when:** searches that always use a function: `lower(email)`, `(metadata ->> 'method')`, or a local date.

**Watch out:** the function must be IMMUTABLE. `(created_at::date)` on `TIMESTAMPTZ` is rejected with `functions in index expression must be marked IMMUTABLE`. Accepted instead: `((created_at AT TIME ZONE 'Asia/Jakarta')::date)`. `email ILIKE ...` does not use this index (EXPLAIN result: seq scan).

```sql
CREATE INDEX idx_users_email_lower
  ON users (lower(email));

EXPLAIN (COSTS OFF)
SELECT *
FROM users
WHERE lower(email) = lower('U42@mail.com');
-- result: Index Scan using
--   idx_users_email_lower on users
--   Index Cond:
--   (lower(email) = 'u42@mail.com'::text)
```

#### INCLUDE (covering index)

Store extra columns in the index so the table does not need to be read.

- `ON orders (user_id) INCLUDE (total)` = the index is sorted by `user_id`, and each entry also stores `total`.
- A query that only needs `user_id` and `total` can be answered from the index alone: `Index Only Scan`, `Heap Fetches: 0`.
- `INCLUDE` columns are not sorted, so they cannot be used for searching or sorting.

**Use it when:** a very frequent query that needs only one or two extra columns, such as total spend per user.

**Watch out:** `Index Only Scan` needs an up-to-date visibility map, so the table must have been `VACUUM`ed. Before the vacuum, the same query on the test data was still a `Bitmap Heap Scan`. A bigger index also makes inserts and updates slower.

```sql
CREATE INDEX idx_orders_user_incl
  ON orders (user_id)
  INCLUDE (total);
VACUUM ANALYZE orders;

EXPLAIN (
  ANALYZE,
  COSTS OFF,
  TIMING OFF,
  SUMMARY OFF
)
SELECT user_id, total
FROM orders
WHERE user_id = 42;
-- result: Index Only Scan using
--   idx_orders_user_incl on orders
--   (actual rows=10 loops=1)
--           Index Cond: (user_id = 42)
--           Heap Fetches: 0
```

#### GIN for JSONB

An index for searching **inside** JSONB (and arrays).

- `USING GIN (metadata)` = every key and value in the JSONB goes into the index.
- Used by the operators `@>`, `?`, `?|`, and `?&`.
- For array columns (`tags`), GIN is used by `@>` and `&&`.

**Use it when:** a big table that is often filtered on JSONB or array content.

**Watch out:** `->>` does not use a GIN index. `WHERE metadata ->> 'bank' = 'BCA'` is still a seq scan, while `metadata @> '{"bank": "BCA"}'` uses the index. Write the filter with `@>`, or create an expression index for `->>`.

```sql
CREATE INDEX idx_payments_metadata
  ON payments
  USING GIN (metadata);

EXPLAIN (COSTS OFF)
SELECT id
FROM payments
WHERE metadata @> '{"bank": "BCA"}';
-- result: Bitmap Heap Scan on payments
--   -> Bitmap Index Scan
--   on idx_payments_metadata

EXPLAIN (COSTS OFF)
SELECT id
FROM payments
WHERE metadata ->> 'bank' = 'BCA';
-- result: Seq Scan on payments
```

#### EXPLAIN ANALYZE ★

Run the query and see what the database really did.

- `EXPLAIN` = the plan only; the query does not run.
- `EXPLAIN (ANALYZE)` = the query **runs**, then shows the real row counts (`actual rows`) and timing.
- `BUFFERS` = the number of pages read from memory (`hit`) and from disk (`read`).
- What to look for: `Seq Scan` on a big table, a large `Rows Removed by Filter`, or an estimated row count far from `actual rows`.

**Use it when:** a query is slow, or after creating an index to make sure it is used.

**Watch out:** `EXPLAIN ANALYZE` on an `UPDATE` or `DELETE` really changes the data. Wrap it in `BEGIN; ... ROLLBACK;`. Results on a small table do not represent production, because a seq scan really is cheaper on a small table.

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT * FROM orders WHERE total = 5000;
-- result: Seq Scan on orders
--   (actual rows=667 loops=1)
--   Filter: (total = '5000'::numeric)
--           Rows Removed by Filter: 199339
--         Execution Time: 14.810 ms
-- 199 thousand rows thrown away to get 667:
-- a candidate for an index on total
```

</div>

**Recommendation:** start with a composite index that matches the `WHERE` + `ORDER BY` of your most frequent query, then prove it with `EXPLAIN ANALYZE`. Partial, expression, and GIN indexes for special cases. Details in [Constraint, Index & Fulltext](#postgresql--constraint-index), the *Index khusus PostgreSQL* section of [PostgreSQL Special Features](#postgresql--fitur-khusus), [Role, pg_hba.conf & EXPLAIN](#postgresql--role-explain), and [SQL Tips: Index & Performance](#tips-sql--index-performa).
