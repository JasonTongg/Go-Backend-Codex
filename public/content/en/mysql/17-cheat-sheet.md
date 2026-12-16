A quick-lookup summary of MySQL syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

The `-- result:` comment on each card is the output of that query on the sample data below. Things that are specific to MySQL 8 and only show up on a real server (error message text, locks between two sessions, `EXPLAIN` output) are written according to the MySQL 8 documentation.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Saving new data",
      "hint": "INSERT · ON DUPLICATE KEY UPDATE · REPLACE",
      "q": "What is the situation?",
      "options": [
        {
          "label": "The data is definitely new",
          "hint": "INSERT ... VALUES · INSERT ... SELECT",
          "q": "What does the data look like?",
          "options": [
            {
              "label": "Just one row",
              "hint": "INSERT ... VALUES",
              "cards": [
                "Adding data (INSERT) / One row ★"
              ]
            },
            {
              "label": "Many rows at once",
              "hint": "INSERT ... VALUES (a, b), (c, d)",
              "cards": [
                "Adding data (INSERT) / Many rows at once ★"
              ]
            },
            {
              "label": "Taken from another query's result",
              "hint": "INSERT ... SELECT",
              "cards": [
                "Adding data (INSERT) / From a SELECT"
              ]
            },
            {
              "label": "Filling every column in table order",
              "hint": "INSERT INTO tabel VALUES (...)",
              "cards": [
                "Adding data (INSERT) / Without a column list"
              ]
            }
          ]
        },
        {
          "label": "The data may already exist",
          "hint": "ON DUPLICATE KEY UPDATE · INSERT IGNORE",
          "q": "If it exists, what should happen?",
          "options": [
            {
              "label": "Update its values",
              "hint": "ON DUPLICATE KEY UPDATE · AS new · VALUES()",
              "q": "Which way?",
              "options": [
                {
                  "label": "The standard recommended way",
                  "hint": "ON DUPLICATE KEY UPDATE · AS new",
                  "cards": [
                    "Upsert: insert or update / ON DUPLICATE KEY UPDATE ★",
                    "Upsert: insert or update / Alias AS new ★"
                  ]
                },
                {
                  "label": "The old way with VALUES()",
                  "hint": "ON DUPLICATE KEY UPDATE + VALUES()",
                  "cards": [
                    "Upsert: insert or update / VALUES(), the old way"
                  ]
                }
              ]
            },
            {
              "label": "Skip it, without an error",
              "hint": "INSERT IGNORE",
              "cards": [
                "Upsert: insert or update / INSERT IGNORE"
              ]
            },
            {
              "label": "Delete it and replace with a new row",
              "hint": "REPLACE INTO",
              "cards": [
                "Upsert: insert or update / REPLACE"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Changing or deleting data",
      "hint": "UPDATE · DELETE · TRUNCATE",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Changing data",
          "hint": "UPDATE · CASE · JOIN · LIMIT",
          "q": "How should it change?",
          "options": [
            {
              "label": "One row by key (id)",
              "hint": "UPDATE ... SET ... WHERE id = ?",
              "cards": [
                "Changing data (UPDATE) / By key ★"
              ]
            },
            {
              "label": "Only if a condition matches, safe from races",
              "hint": "UPDATE ... SET qty = qty - n WHERE qty >= n",
              "cards": [
                "Changing data (UPDATE) / Conditional update (atomic) ★"
              ]
            },
            {
              "label": "A different value per row in one query",
              "hint": "UPDATE ... SET x = CASE id WHEN ... END",
              "cards": [
                "Changing data (UPDATE) / CASE for different values"
              ]
            },
            {
              "label": "Values come from another table",
              "hint": "UPDATE ... JOIN ... SET",
              "cards": [
                "Changing data (UPDATE) / UPDATE with JOIN"
              ]
            },
            {
              "label": "Only the first few rows in some order",
              "hint": "UPDATE ... ORDER BY ... LIMIT",
              "cards": [
                "Changing data (UPDATE) / ORDER BY ... LIMIT"
              ]
            }
          ]
        },
        {
          "label": "Deleting data",
          "hint": "DELETE · JOIN · LIMIT · TRUNCATE",
          "q": "How should it be deleted?",
          "options": [
            {
              "label": "One row by key (id)",
              "hint": "DELETE FROM ... WHERE id = ?",
              "cards": [
                "Deleting data (DELETE) / By key ★"
              ]
            },
            {
              "label": "Based on data in another table",
              "hint": "DELETE t FROM t JOIN ...",
              "cards": [
                "Deleting data (DELETE) / DELETE with JOIN"
              ]
            },
            {
              "label": "Millions of rows, bit by bit",
              "hint": "DELETE ... ORDER BY ... LIMIT",
              "cards": [
                "Deleting data (DELETE) / In batches with LIMIT ★"
              ]
            },
            {
              "label": "Emptying the whole table",
              "hint": "TRUNCATE TABLE · DELETE FROM",
              "cards": [
                "Deleting data (DELETE) / TRUNCATE vs DELETE everything"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Finding and filtering data",
      "hint": "LIKE · REGEXP · IS NULL · EXISTS · BETWEEN",
      "q": "What do you filter by?",
      "options": [
        {
          "label": "Text",
          "hint": "LIKE · REGEXP · MATCH ... AGAINST",
          "q": "How do you search the text?",
          "options": [
            {
              "label": "Starting with a given word",
              "hint": "LIKE 'kata%'",
              "cards": [
                "Searching text / LIKE prefix ★"
              ]
            },
            {
              "label": "Containing a word anywhere",
              "hint": "LIKE '%kata%'",
              "cards": [
                "Searching text / LIKE contains"
              ]
            },
            {
              "label": "Matching a pattern",
              "hint": "REGEXP",
              "cards": [
                "Searching text / REGEXP"
              ]
            },
            {
              "label": "Searching words in long text, like a search engine",
              "hint": "MATCH(kolom) AGAINST('kata')",
              "cards": [
                "Searching text / FULLTEXT (MATCH ... AGAINST)"
              ]
            }
          ]
        },
        {
          "label": "Empty values (NULL)",
          "hint": "IS NULL · <=> · IFNULL · COALESCE",
          "q": "What do you want to do?",
          "options": [
            {
              "label": "Checking whether a column is empty",
              "hint": "IS NULL · IS NOT NULL",
              "cards": [
                "Handling NULL / IS NULL / IS NOT NULL ★"
              ]
            },
            {
              "label": "Finding rows not equal to a value, including NULL",
              "hint": "<> · IS NULL · OR",
              "cards": [
                "Handling NULL / Not equal, including NULL"
              ]
            },
            {
              "label": "Comparing two values that can be NULL",
              "hint": "<=>",
              "cards": [
                "Handling NULL / The <=> operator (NULL-safe)"
              ]
            },
            {
              "label": "Replacing NULL with a default value",
              "hint": "IFNULL · COALESCE",
              "cards": [
                "Handling NULL / IFNULL / COALESCE ★"
              ]
            }
          ]
        },
        {
          "label": "Dates and times",
          "hint": ">= · < · DATE() · BETWEEN · DATE_FORMAT",
          "q": "Filter or summarise?",
          "options": [
            {
              "label": "Filtering",
              "hint": ">= · < · DATE() · BETWEEN · INTERVAL",
              "q": "How do you filter?",
              "options": [
                {
                  "label": "A safe, fast date range",
                  "hint": ">= AND <",
                  "cards": [
                    "Filtering and summarising by date / Range with >= and < ★"
                  ]
                },
                {
                  "label": "One specific date",
                  "hint": "DATE(kolom) = '...'",
                  "cards": [
                    "Filtering and summarising by date / DATE(column) = date"
                  ]
                },
                {
                  "label": "A range with BETWEEN",
                  "hint": "BETWEEN ... AND ...",
                  "cards": [
                    "Filtering and summarising by date / BETWEEN (the time trap)"
                  ]
                },
                {
                  "label": "The last N days",
                  "hint": "- INTERVAL N DAY",
                  "cards": [
                    "Filtering and summarising by date / INTERVAL (last N days)"
                  ]
                }
              ]
            },
            {
              "label": "Summarising per month",
              "hint": "DATE_FORMAT + GROUP BY",
              "cards": [
                "Filtering and summarising by date / Monthly summary (DATE_FORMAT)"
              ]
            }
          ]
        },
        {
          "label": "Data in another table",
          "hint": "EXISTS · IN · JOIN · LEFT JOIN ... IS NULL",
          "q": "Which rows do you want?",
          "options": [
            {
              "label": "Those with a match in another table",
              "hint": "EXISTS · IN · JOIN",
              "cards": [
                "Filtering by another table / EXISTS ★",
                "Filtering by another table / IN (subquery)",
                "Filtering by another table / JOIN"
              ]
            },
            {
              "label": "Those with no match in another table",
              "hint": "NOT EXISTS · LEFT JOIN ... IS NULL · NOT IN",
              "cards": [
                "Filtering by another table / NOT EXISTS ★",
                "Filtering by another table / LEFT JOIN ... IS NULL",
                "Filtering by another table / NOT IN (the NULL trap)"
              ]
            }
          ]
        },
        {
          "label": "JSON column contents",
          "hint": "-> · ->> · JSON_EXTRACT · JSON_CONTAINS",
          "q": "What do you want to do?",
          "options": [
            {
              "label": "Reading a value as JSON",
              "hint": "->",
              "cards": [
                "Reading JSON / The -> operator (JSON value)"
              ]
            },
            {
              "label": "Reading a value as plain text",
              "hint": "->>",
              "cards": [
                "Reading JSON / The ->> operator (plain text) ★"
              ]
            },
            {
              "label": "Reading a value with the long-form functions",
              "hint": "JSON_EXTRACT + JSON_UNQUOTE",
              "cards": [
                "Reading JSON / JSON_EXTRACT + JSON_UNQUOTE"
              ]
            },
            {
              "label": "Checking whether an array contains a value",
              "hint": "JSON_CONTAINS",
              "cards": [
                "Reading JSON / JSON_CONTAINS (check array contents)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Counting and summarising",
      "hint": "COUNT · GROUP BY · HAVING · WITH ROLLUP",
      "q": "What are you counting?",
      "options": [
        {
          "label": "Number of rows or values",
          "hint": "COUNT(*) · COUNT(kolom) · COUNT(DISTINCT)",
          "q": "Which ones?",
          "options": [
            {
              "label": "All rows",
              "hint": "COUNT(*)",
              "cards": [
                "Counting and summarising (aggregation) / COUNT(*) ★"
              ]
            },
            {
              "label": "Only rows where the column is filled",
              "hint": "COUNT(kolom)",
              "cards": [
                "Counting and summarising (aggregation) / COUNT(column)"
              ]
            },
            {
              "label": "Distinct values (no duplicates)",
              "hint": "COUNT(DISTINCT kolom)",
              "cards": [
                "Counting and summarising (aggregation) / COUNT(DISTINCT column)"
              ]
            }
          ]
        },
        {
          "label": "A summary per group",
          "hint": "GROUP BY · HAVING · SUM(CASE) · WITH ROLLUP",
          "q": "What kind of summary?",
          "options": [
            {
              "label": "Counts per group, then filter the results",
              "hint": "GROUP BY + HAVING",
              "cards": [
                "Counting and summarising (aggregation) / GROUP BY + HAVING ★"
              ]
            },
            {
              "label": "Several conditional numbers in one query",
              "hint": "SUM(CASE WHEN ...) · SUM(kondisi)",
              "cards": [
                "Counting and summarising (aggregation) / SUM(CASE WHEN ...) ★",
                "Counting and summarising (aggregation) / SUM(condition), MySQL style"
              ]
            },
            {
              "label": "Plus a grand-total row",
              "hint": "GROUP BY ... WITH ROLLUP",
              "cards": [
                "Counting and summarising (aggregation) / WITH ROLLUP"
              ]
            }
          ]
        },
        {
          "label": "Top rows per group",
          "hint": "ROW_NUMBER · PARTITION BY · subquery · JOIN",
          "q": "Which way?",
          "options": [
            {
              "label": "The modern, readable way",
              "hint": "ROW_NUMBER() OVER (PARTITION BY ...) + WITH",
              "cards": [
                "Top-N per group / ROW_NUMBER + CTE ★",
                "Top-N per group / ROW_NUMBER + derived table"
              ]
            },
            {
              "label": "Ways without a window function",
              "hint": "Subquery berkorelasi · JOIN ... MAX",
              "cards": [
                "Top-N per group / Correlated subquery",
                "Top-N per group / JOIN to MAX per group"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Building text",
      "hint": "CONCAT · CONCAT_WS · GROUP_CONCAT",
      "q": "How should the text be built?",
      "options": [
        {
          "label": "Joining several columns",
          "hint": "CONCAT · CONCAT_WS",
          "cards": [
            "Joining text / CONCAT",
            "Joining text / CONCAT_WS ★"
          ]
        },
        {
          "label": "Merging many rows into one text",
          "hint": "GROUP_CONCAT",
          "cards": [
            "Joining text / GROUP_CONCAT"
          ]
        }
      ]
    },
    {
      "label": "Splitting results into pages",
      "hint": "LIMIT ... OFFSET · WHERE id > ?",
      "q": "How big is the data?",
      "options": [
        {
          "label": "Small, or you must jump to a given page",
          "hint": "LIMIT ... OFFSET",
          "cards": [
            "Pagination / LIMIT ... OFFSET"
          ]
        },
        {
          "label": "Large, ordered by id",
          "hint": "WHERE id > ? ORDER BY id LIMIT",
          "cards": [
            "Pagination / Keyset by id ★"
          ]
        },
        {
          "label": "Large, newest first",
          "hint": "WHERE a < ? OR (a = ? AND id < ?)",
          "cards": [
            "Pagination / Two-column keyset (newest first)"
          ]
        }
      ]
    },
    {
      "label": "Locking rows",
      "hint": "FOR UPDATE · FOR SHARE · NOWAIT · SKIP LOCKED",
      "q": "What is the lock for?",
      "options": [
        {
          "label": "Read then change, without conflicts",
          "hint": "FOR UPDATE + START TRANSACTION",
          "cards": [
            "Locking rows / FOR UPDATE ★"
          ]
        },
        {
          "label": "Reading while stopping others from changing it",
          "hint": "FOR SHARE",
          "cards": [
            "Locking rows / FOR SHARE"
          ]
        },
        {
          "label": "Don't wait, fail right away if locked",
          "hint": "FOR UPDATE NOWAIT",
          "cards": [
            "Locking rows / FOR UPDATE NOWAIT"
          ]
        },
        {
          "label": "A job queue, skipping locked rows",
          "hint": "FOR UPDATE SKIP LOCKED",
          "cards": [
            "Locking rows / FOR UPDATE SKIP LOCKED"
          ]
        }
      ]
    },
    {
      "label": "Making queries faster",
      "hint": "CREATE INDEX · EXPLAIN",
      "q": "What is the problem?",
      "options": [
        {
          "label": "Filtering and ordering on several columns",
          "hint": "CREATE INDEX (a, b)",
          "cards": [
            "Indexes and EXPLAIN / Composite index (leftmost prefix) ★"
          ]
        },
        {
          "label": "The query needs few columns and should skip the table",
          "hint": "CREATE INDEX (filter, kolom dibaca)",
          "cards": [
            "Indexes and EXPLAIN / Covering index"
          ]
        },
        {
          "label": "You want to know why a query is slow",
          "hint": "EXPLAIN",
          "cards": [
            "Indexes and EXPLAIN / EXPLAIN ★"
          ]
        }
      ]
    }
  ]
}
```

## Tables used

```sql
CREATE TABLE categories (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE products (
    id          VARCHAR(10)  PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    category_id INT          NULL,
    price       INT UNSIGNED NOT NULL,
    quantity    INT UNSIGNED NOT NULL DEFAULT 0,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE customers (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    email VARCHAR(100) NULL UNIQUE,
    city  VARCHAR(50)  NULL
);

CREATE TABLE payments (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT         NULL,
    amount      INT         NOT NULL,
    status      VARCHAR(10) NOT NULL,
    paid_at     DATETIME    NOT NULL,
    metadata    JSON        NULL
);

CREATE TABLE product_stats (
    product_id VARCHAR(10) PRIMARY KEY,
    view_count INT NOT NULL
);

CREATE TABLE jobs (
    id     INT AUTO_INCREMENT PRIMARY KEY,
    status VARCHAR(10) NOT NULL
);
```

`categories`

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |
| 3 | Snack |

`products` (the `created_at` column is not shown)

| id | name | category_id | price | quantity |
| --- | --- | --- | --- | --- |
| p0001 | Mie Ayam Original | 1 | 15000 | 100 |
| p0002 | Mie Ayam Bakso | 1 | 20000 | 0 |
| p0003 | Nasi Goreng Spesial | 1 | 18000 | 500 |
| p0004 | Es Teh Manis | 2 | 5000 | 300 |
| p0005 | Kopi Susu | 2 | 12000 | 50 |
| p0006 | Ayam Geprek | NULL | 22000 | 350 |

`customers`

| id | name | email | city |
| --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | Jakarta |
| 2 | Ani | ani@mail.com | Bandung |
| 3 | Citra | NULL | NULL |
| 4 | Dedi | dedi@mail.com | Jakarta |

`payments`

| id | customer_id | amount | status | paid_at | metadata |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 50000 | success | 2025-03-01 09:15:00 | `{"source": "web", "tags": ["promo"]}` |
| 2 | 2 | 30000 | success | 2025-03-01 20:40:00 | `{"source": "mobile", "device": "android"}` |
| 3 | 1 | 50000 | failed | 2025-03-02 11:00:00 | `{"source": "web"}` |
| 4 | 1 | 40000 | success | 2025-03-15 08:30:00 | NULL |
| 5 | NULL | 10000 | pending | 2025-03-31 23:59:00 | `{"source": "mobile", "device": "ios"}` |
| 6 | 3 | 25000 | success | 2025-04-01 00:00:00 | `{"source": "web", "tags": ["new", "promo"]}` |

`product_stats`

| product_id | view_count |
| --- | --- |
| p0001 | 10 |
| p0002 | 3 |

`jobs`

| id | status |
| --- | --- |
| 1 | pending |
| 2 | pending |
| 3 | done |

Every card starts from the data above (changes in one card do not carry over to another). The default collation in MySQL 8 is `utf8mb4_0900_ai_ci`, so text comparisons are case-insensitive: `'mie'` equals `'Mie'`.

## Adding data (INSERT)

**What it is for:** saving new data, such as a new product from an admin form, importing many rows from a CSV file, or moving old data into an archive table.

**Input:** the `products` table.

<div class="versions">

#### One row ★

`INSERT INTO table (column, ...) VALUES (value, ...)` adds one row. The values follow the order of the columns you list, not the column order of the table.

- Columns you leave out get their `DEFAULT` (`quantity` becomes 0, `created_at` becomes the current time), or `NULL` if the column allows NULL (`category_id`).
- Text is written in single quotes `'...'`.

**Use it when:** saving one record from a form or an API request. This is the standard way.

**Watch out:** leaving out a `NOT NULL` column with no default makes the insert fail: `ERROR 1364: Field 'name' doesn't have a default value`. An id that is already taken fails with `ERROR 1062: Duplicate entry 'p0001' for key 'products.PRIMARY'`.

```sql
INSERT INTO products (id, name, price)
VALUES ('p0007', 'Pisang Goreng', 8000);
-- result: 1 row inserted
-- p0007 | Pisang Goreng | category_id NULL
-- | price 8000 | quantity 0
```

#### Many rows at once ★

One `INSERT` with several `VALUES (...)` groups separated by commas.

- All rows are sent in one statement, so there is only one round trip to the server.
- One statement also means one unit: if one row fails (a duplicate id, for example), no rows are inserted.

**Use it when:** saving tens to hundreds of rows, such as order items or an import. Much faster than many separate `INSERT`s.

**Watch out:** one giant query (tens of thousands of rows) can be rejected for exceeding `max_allowed_packet`. Split it into 500 to 1000 rows per statement.

```sql
INSERT INTO products
  (id, name, category_id, price, quantity)
VALUES
    (
      'p0007',
      'Pisang Goreng',
      3,
      8000,
      40
    ),
    (
      'p0008',
      'Keripik Singkong',
      3,
      10000,
      25
    );
-- result: 2 rows inserted, product count
--   becomes 8
```

#### From a SELECT

`INSERT INTO ... SELECT ...` puts the result of a query straight into another table, without going through the application.

- The `SELECT` columns are matched to the `INSERT` column list by **position**, not by name.
- Every `SELECT` filter (`WHERE`, `JOIN`) can be used.

**Use it when:** archiving old data, copying data into a report table, or filling a new table from an old one.

**Watch out:** swapped column order does not always cause an error. If the types fit, the data lands in the wrong column without any warning.

```sql
-- product_archive (id, name, price) already
-- exists
INSERT INTO product_archive
  (id, name, price)
SELECT id, name, price
FROM products
WHERE quantity = 0;
-- result: 1 row inserted
-- p0002 | Mie Ayam Bakso | 20000
```

#### Without a column list

`INSERT INTO table VALUES (...)` without naming the columns. You must give a value for **every** column, in the table's column order.

**Use it when:** only for quick experiments in a console. Never in application code.

**Watch out:** as soon as a column is added to the table, this query breaks because the number of values no longer matches: `ERROR 1136: Column count doesn't match value count at row 1`. Worse, if the column order changes but the count stays the same, data goes into the wrong columns.

```sql
INSERT INTO categories
VALUES (4, 'Dessert');
-- result: works, because categories has
--   exactly 2 columns

INSERT INTO categories VALUES ('Dessert');
-- result: ERROR 1136, value count does
--   not match column count
```

</div>

**Recommendation:** always write the column list, and use one multi-row `INSERT` for large amounts of data. Details in [CRUD](#mysql--crud).

## Upsert: insert or update

**What it is for:** saving data that may already exist. For example a product view counter (the first view creates the row, later views increase it), syncing data from a third party, or saving user settings.

**Input:** the `product_stats` table (p0001 = 10, p0002 = 3). "Already exists" means a primary key or `UNIQUE` value clashes.

<div class="versions">

#### ON DUPLICATE KEY UPDATE ★

If the key does not exist yet, a new row is inserted. If it does, the `UPDATE` part runs on the existing row.

- Inside the `UPDATE` part, a plain column name (`view_count`) refers to the **old value** in the table.
- Affected rows: 1 = new row inserted, 2 = existing row updated, 0 = existing row was already identical.

**Use it when:** counters, "save or update", syncing. This is the standard upsert in MySQL.

**Watch out:** **every** primary key and `UNIQUE` key is checked. If the table has more than one unique key, the row that gets updated may not be the one you expect.

```sql
INSERT INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 1)
ON DUPLICATE KEY UPDATE
  view_count = view_count + 1;
-- result: p0001 exists, view_count 10 -> 11
--   (affected rows 2)

-- with p0003 (does not exist): new row
-- p0003 = 1 (affected rows 1)
```

#### Alias AS new ★

`AS new` names the row being inserted, so the **new value** can be used in the `UPDATE` part through `new.column`.

- `new` is not a keyword, just an alias name. Any name works as long as it matches what follows `AS`.
- Works for multi-row inserts: each row uses its own values.
- Needs MySQL 8.0.19 or newer.

**Use it when:** overwriting old data with new data, such as syncing prices or profiles from another system.

**Watch out:** without `AS new`, writing `new.view_count` fails with `Unknown column`. Do not confuse it with `NEW` in triggers, which is a built-in keyword.

```sql
INSERT INTO product_stats
  (product_id, view_count)
VALUES ('p0002', 4), ('p0004', 2) AS new
ON DUPLICATE KEY UPDATE
  view_count = new.view_count;
-- result:
-- p0002 exists -> 3 replaced by 4
-- p0004 is new -> new row, 2
```

#### VALUES(), the old way

`VALUES(column)` inside the `UPDATE` part means "the value we tried to insert for this column". It does the same job as `new.column`.

**Use it when:** the server is MySQL older than 8.0.19, or when reading old code.

**Watch out:** deprecated since MySQL 8.0.20 and raises a warning. For new code use the `AS new` alias.

```sql
INSERT INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 5)
ON DUPLICATE KEY UPDATE view_count =
  view_count + VALUES(view_count);
-- result: p0001 = 10 + 5 = 15
```

#### INSERT IGNORE

Rows whose key clashes are **silently skipped**, the other rows are still inserted. The existing data is not changed at all.

**Use it when:** you only need to make sure the data exists, without updating it. For example recording "this user has seen this notification".

**Watch out:** `IGNORE` also turns other errors into warnings. For example a `NOT NULL` column that is not filled: the row is still inserted with an empty value (`''` or 0) instead of being rejected. Data mistakes go unnoticed.

```sql
INSERT IGNORE INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 1), ('p0005', 1);
-- result: affected rows 1
-- p0001 skipped (stays 10), p0005 inserted
-- with 1
```

#### REPLACE

`REPLACE` is not an update. If the key clashes, the old row is **deleted** and the new row is inserted.

- Affected rows 2 (1 delete + 1 insert).
- Columns you do not list go back to their `DEFAULT` instead of keeping the old value.

**Use it when:** small tables without relations whose rows are always replaced whole. Rarely needed.

**Watch out:** because there is a delete, `DELETE` triggers run and `ON DELETE CASCADE` can delete data in other tables. Example on `products`: `REPLACE INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam Original', 15000)` sets `category_id` to NULL and `quantity` to 0.

```sql
REPLACE INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 1);
-- result: affected rows 2, p0001 = 1
--   (old value 10 is gone)
```

</div>

**Recommendation:** `ON DUPLICATE KEY UPDATE`, with `AS new` when you need the new value. Avoid `REPLACE` on tables referenced by foreign keys. Details in [CRUD](#mysql--crud).

## Handling NULL

**What it is for:** finding data that has not been filled in (customers without an email), showing `-` for empty data, and writing a "not Jakarta" filter that does not silently drop empty rows.

**Input:** the `customers` table (Citra has a NULL `email` and `city`).

<div class="versions">

#### IS NULL / IS NOT NULL ★

`NULL` means "unknown", not zero and not empty text. The only way to check for NULL is `IS NULL` or `IS NOT NULL`.

- `column = NULL` always gives NULL (not true), so no rows pass.
- `''` (empty text) is not NULL. `'' IS NULL` gives 0.

**Use it when:** finding data that is missing or present.

**Watch out:** never write `= NULL` or `<> NULL`. There is no error, the result is just empty, so the bug is hard to notice.

```sql
SELECT id, name
FROM customers
WHERE email IS NULL;
-- result: 3 | Citra

SELECT id, name
FROM customers
WHERE email = NULL;
-- result: empty (not an error)
```

#### Not equal, including NULL

`city <> 'Jakarta'` does **not** return rows whose `city` is NULL, because `NULL <> 'Jakarta'` gives NULL. Add `OR city IS NULL` if empty rows should be included too.

**Use it when:** an "anything but X" filter where rows that are not filled in must still show up.

**Watch out:** the same trap exists in `NOT IN ('Jakarta', NULL)`: the result is always empty because the list contains NULL.

```sql
SELECT id, name
FROM customers
WHERE city <> 'Jakarta';
-- result: 2 | Ani   (Citra is missing)

SELECT id, name FROM customers
WHERE city <> 'Jakarta' OR city IS NULL;
-- result: 2 | Ani, 3 | Citra
```

#### The <=> operator (NULL-safe)

`<=>` is an "equals" that treats NULL as a normal value.

- `NULL <=> NULL` = 1, `1 <=> NULL` = 0. The result is never NULL.
- `NOT (a <=> b)` means "different", including when one side is NULL.

**Use it when:** comparing two columns that can both be NULL, such as detecting changed data (`NOT (old.city <=> new.city)`).

**Watch out:** `<=>` is MySQL-specific. The PostgreSQL equivalent is `IS NOT DISTINCT FROM`. For code that many people read, `OR ... IS NULL` is easier to understand.

```sql
SELECT id, name FROM customers
WHERE NOT (city <=> 'Jakarta');
-- result: 2 | Ani, 3 | Citra

SELECT NULL <=> NULL, 1 <=> NULL;
-- result: 1 | 0
```

#### IFNULL / COALESCE ★

Replaces NULL with a fallback value when displaying.

- `IFNULL(a, b)`: if `a` is NULL, use `b`. Only two arguments.
- `COALESCE(a, b, c, ...)`: takes the first non-NULL value from the left. Standard SQL, also works in PostgreSQL.

**Use it when:** showing `-` for empty data, layering fallbacks (email, then city, then a default text), or turning an empty `SUM` into 0.

**Watch out:** this only changes the displayed result, the data in the table stays NULL. Wrapping a column in `WHERE` (`WHERE IFNULL(city, '') = ''`) stops the index on that column from being used.

```sql
SELECT
  name,
  IFNULL(email, '-') AS email,
  COALESCE(email, city, 'no contact')
    AS contact
FROM customers;
-- result (Citra's row):
-- Citra | - | no contact
```

</div>

**Recommendation:** always check for NULL with `IS NULL`, and remember that `<>` and `NOT IN` drop NULL rows. Details in [SELECT](#mysql--select) and [Functions](#mysql--fungsi).

## Searching text

**What it is for:** a product search box, name autocomplete, and "contains a certain word" filters.

**Input:** the `name` column of the `products` table.

<div class="versions">

#### LIKE prefix ★

`LIKE 'mie%'` finds text that **starts with** "mie". `%` = zero or more of any character, `_` = exactly one character.

- With a `_ci` collation, upper and lower case are treated the same.
- A prefix pattern can still use an index on `name`, so it stays fast on large tables.

**Use it when:** autocomplete or searching from the start of a word (product codes, names).

**Watch out:** `%` and `_` typed by the user are treated as pattern characters too. Escape them first (`\%`, `\_`) if users may type them.

```sql
SELECT id, name
FROM products
WHERE name LIKE 'mie%';
-- result: p0001 | Mie Ayam Original
--         p0002 | Mie Ayam Bakso
```

#### LIKE contains

`LIKE '%ayam%'` finds text that **contains** "ayam" anywhere, including at the start and the end.

**Use it when:** small tables (thousands of rows), or a rarely used search in an admin page.

**Watch out:** a leading `%` means the index cannot be used, so MySQL reads the whole table. On large tables this is slow. Use a fulltext index instead.

```sql
SELECT id, name
FROM products
WHERE name LIKE '%ayam%';
-- result: p0001 | Mie Ayam Original
--         p0002 | Mie Ayam Bakso
--         p0006 | Ayam Geprek
```

#### REGEXP

`REGEXP` matches a regular expression. `|` = or, `^` = start of text, `$` = end of text.

- In MySQL 8, `REGEXP` follows the column collation, so with `_ci` it is case-insensitive too.
- Handy for several alternatives at once without writing many `OR ... LIKE`.

**Use it when:** patterns that `LIKE` cannot express, such as "starts with mie or nasi" (`'^(mie|nasi)'`) or format validation.

**Watch out:** like `LIKE '%...%'`, `REGEXP` does not use an index and reads the whole table.

```sql
SELECT id, name
FROM products
WHERE name REGEXP 'goreng|geprek';
-- result: p0003 | Nasi Goreng Spesial
--         p0006 | Ayam Geprek
```

#### FULLTEXT (MATCH ... AGAINST)

A fulltext index splits text into words, then searches by word, not by character pattern.

- Needs an index: `ALTER TABLE products ADD FULLTEXT INDEX ft_products_name (name);`
- The default mode (natural language) sorts results by relevance.
- `IN BOOLEAN MODE` accepts operators: `+word` must be present, `-word` must not be present.

**Use it when:** text search on large tables (article titles, product names, descriptions).

**Watch out:** it searches whole words. Short words (in InnoDB, fewer than 3 characters, `innodb_ft_min_token_size`) and stopwords are not indexed. Searching part of a word (`'goren'`) does not match, unless you use `goren*` in boolean mode.

```sql
SELECT id, name FROM products
WHERE MATCH(name) AGAINST('goreng');
-- result: p0003 | Nasi Goreng Spesial

SELECT id, name FROM products
WHERE MATCH(name)
  AGAINST('+mie -bakso' IN BOOLEAN MODE);
-- result: p0001 | Mie Ayam Original
```

</div>

**Recommendation:** `LIKE 'prefix%'` for autocomplete, fulltext for word search on large tables. `LIKE '%...%'` and `REGEXP` only for small tables. Details in [SELECT](#mysql--select), [Constraint & Index](#mysql--constraint-index), and [SQL Tips: Filter & Search](#tips-sql--filter-pencarian).

## Filtering by another table

**What it is for:** finding rows that have a match in another table (customers who have paid successfully) or rows that do **not** (customers who have never paid, categories without products).

**Input:** the `customers` and `payments` tables. Note payment id 5, whose `customer_id` is NULL.

<div class="versions">

#### EXISTS ★

`EXISTS (subquery)` is true when the subquery finds **at least one** row. The subquery links to the outer row through `p.customer_id = c.id` (a correlated subquery).

- MySQL stops searching as soon as it finds one row, so what you put in the inner `SELECT` does not matter. `SELECT 1` is just a habit.
- Each customer appears at most once, however many payments they have.

**Use it when:** "show A that has B", especially when the condition involves more than one column.

**Watch out:** forgetting `p.customer_id = c.id` leaves the subquery unlinked. The result is every customer (as long as there is any successful payment in the table), not only those with payments.

```sql
SELECT id, name FROM customers c
WHERE EXISTS (
    SELECT 1 FROM payments p
    WHERE p.customer_id = c.id
      AND p.status = 'success'
);
-- result: 1 | Budi, 2 | Ani, 3 | Citra
```

#### IN (subquery)

`IN (subquery)` checks whether a value is in the list produced by the subquery. For a single column it gives the same result as `EXISTS`.

**Use it when:** the condition is a single column and the subquery is simple. Easier to read than `EXISTS`.

**Watch out:** the `IN` version is safe even if the subquery contains NULL. The NULL problem only appears with `NOT IN` (last card).

```sql
SELECT id, name FROM customers
WHERE id IN (
    SELECT customer_id
    FROM payments
    WHERE status = 'success'
);
-- result: 1 | Budi, 2 | Ani, 3 | Citra
```

#### JOIN

`JOIN` pairs each customer with **each** of their payments, so one customer can appear many times.

**Use it when:** you also want to show columns from the second table (such as `amount`, `paid_at`).

**Watch out:** if you only want a list of customers, rows are duplicated (Budi has 2 successful payments). Patching it with `DISTINCT` works, but MySQL still joins every row first and then removes the duplicates.

```sql
SELECT c.id, c.name
FROM customers c
JOIN payments p ON p.customer_id = c.id
WHERE p.status = 'success';
-- result: 1 | Budi, 2 | Ani, 1 | Budi, 3 |
--   Citra (Budi twice)
```

#### NOT EXISTS ★

The opposite of `EXISTS`: take rows whose subquery finds **nothing**. This is called an anti-join.

- A NULL in `payments.customer_id` has no effect, because `NULL = c.id` never matches any customer.

**Use it when:** "A that has no B": customers who have never paid, categories without products, users who have not verified.

**Watch out:** extra conditions on the second table (such as "never paid **successfully**") belong inside the subquery, not in the outer `WHERE`.

```sql
SELECT id, name FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM payments p
    WHERE p.customer_id = c.id
);
-- result: 4 | Dedi
```

#### LEFT JOIN ... IS NULL

`LEFT JOIN` keeps every customer. Customers without payments get `p.*` columns filled with NULL, then `WHERE p.id IS NULL` keeps only those rows.

- Check a column that is never NULL when a match exists, usually the primary key (`p.id`).

**Use it when:** it gives the same result as `NOT EXISTS`. Use it if the team is more used to the join form.

**Watch out:** conditions on the right table (such as `p.status = 'success'`) belong in `ON`, not in `WHERE`. In `WHERE`, the condition removes the NULL rows and the result is always empty.

```sql
SELECT c.id, c.name
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;
-- result: 4 | Dedi
```

#### NOT IN (the NULL trap)

`x NOT IN (a, b, NULL)` means `x <> a AND x <> b AND x <> NULL`. The last part is always NULL, so no row passes.

- `payments.customer_id` contains one NULL (payment id 5), so the result is **empty**, even though Dedi has never paid.
- The same happens with `categories` vs `products`: Snack has no products, but `NOT IN (SELECT category_id FROM products)` is empty because Ayam Geprek has no category.

**Use it when:** the list is written by hand (`NOT IN ('failed', 'pending')`) or the subquery column is `NOT NULL`.

**Watch out:** if you still use `NOT IN` with a subquery, add `WHERE column IS NOT NULL` inside the subquery.

```sql
SELECT id, name FROM customers
WHERE id NOT IN
  (SELECT customer_id FROM payments);
-- result: empty

SELECT id, name FROM customers
WHERE id NOT IN (
    SELECT customer_id
    FROM payments
    WHERE customer_id IS NOT NULL
);
-- result: 4 | Dedi
```

</div>

**Recommendation:** `EXISTS` for "has a match" and `NOT EXISTS` for "has no match". Never use `NOT IN` with a subquery whose column can be NULL. Details in [Subquery, UNION & CTE](#mysql--subquery-union-cte) and [Relations & JOIN](#mysql--relasi-join).

## Counting and summarising (aggregation)

**What it is for:** dashboard numbers (number of transactions, number of active customers), revenue per status, and per-customer reports.

**Input:** the `payments` table (6 rows, one row with a NULL `customer_id`).

<div class="versions">

#### COUNT(*) ★

`COUNT(*)` counts **every row**, whatever it contains, including rows with NULL columns.

**Use it when:** "how many rows": number of transactions, number of products.

**Watch out:** after a `LEFT JOIN`, a row "without a match" still counts as 1. Dedi, who has never paid, gets `COUNT(*)` = 1. For that case use `COUNT(p.id)`.

```sql
SELECT COUNT(*) AS all_rows FROM payments;
-- result: 6
```

#### COUNT(column)

`COUNT(column)` counts rows where that column is **not NULL**.

**Use it when:** counting only filled-in data, or counting matches after a `LEFT JOIN` (`COUNT(p.id)`) so that rows without a match give 0.

**Watch out:** duplicate values are all counted. Customer 1 has three payments, so they are counted three times.

```sql
SELECT COUNT(customer_id) AS with_customer
FROM payments;
-- result: 5   (payment id 5 is not counted)

SELECT
  c.name,
  COUNT(*) AS wrong,
  COUNT(p.id) AS correct
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
GROUP BY c.id, c.name;
-- result (Dedi's row): Dedi | 1 | 0
```

#### COUNT(DISTINCT column)

`COUNT(DISTINCT column)` removes duplicate values first, then counts. NULL is not counted.

**Use it when:** "how many different ones": number of customers who have paid, number of cities.

**Watch out:** `DISTINCT` inside `SUM` is almost always wrong. `SUM(DISTINCT amount)` = 155000, not 205000, because payments 1 and 3 happen to both be 50000 and one of them is dropped.

```sql
SELECT COUNT(DISTINCT customer_id)
  AS unique_customers
FROM payments;
-- result: 3   (customers 1, 2, 3)
```

#### GROUP BY + HAVING ★

`GROUP BY` groups rows with the same value, then aggregate functions are calculated per group.

- `WHERE` filters **rows** before grouping.
- `HAVING` filters **groups** after they are calculated, and may use `SUM`, `COUNT`.

**Use it when:** totals per status, per customer, per category, then keeping the groups that meet a condition.

**Watch out:** every column in `SELECT` must be in `GROUP BY` or wrapped in an aggregate. `SELECT status, amount FROM payments GROUP BY status` is rejected (`ERROR 1055`, `ONLY_FULL_GROUP_BY` mode). `SUM` over no rows at all gives NULL, not 0: wrap it in `COALESCE(SUM(amount), 0)`.

```sql
SELECT
  customer_id,
  COUNT(*) AS cnt,
  SUM(amount) AS total
FROM payments
WHERE status = 'success'
GROUP BY customer_id
HAVING SUM(amount) > 30000;
-- result: 1 | 2 | 90000
```

#### SUM(CASE WHEN ...) ★

A `CASE` inside an aggregate counts several conditions in **one** query (conditional aggregation).

- `COUNT(CASE WHEN ... THEN 1 END)`: without `ELSE`, non-matching rows become NULL and are not counted.
- `SUM(CASE WHEN ... THEN amount ELSE 0 END)`: `ELSE 0` so the result is 0, not NULL.

**Use it when:** reports with many number columns (successful count, failed count, successful amount) per group. Standard SQL, also works in PostgreSQL.

**Watch out:** never write `ELSE 0` inside `COUNT`. 0 is not NULL, so it is still counted and the result equals `COUNT(*)`.

```sql
SELECT
  customer_id,
  COUNT(*) AS cnt,
  COUNT(
    CASE WHEN status = 'success' THEN 1 END
  ) AS success,
  SUM(
    CASE
      WHEN status = 'success' THEN amount
      ELSE 0
    END
  ) AS success_amount
FROM payments
GROUP BY customer_id;
-- result:
-- NULL | 1 | 0 | 0
-- 1    | 3 | 2 | 90000
-- 2    | 1 | 1 | 30000
-- 3    | 1 | 1 | 25000
```

#### SUM(condition), MySQL style

In MySQL, a comparison such as `status = 'success'` gives 1 or 0, so it can be summed directly.

- `SUM(condition)` = number of matching rows.
- `AVG(condition) * 100` = percentage of matching rows.

**Use it when:** quick MySQL queries where the team knows the trick. Shorter than `CASE`.

**Watch out:** does not work in PostgreSQL (booleans cannot be passed to `SUM`). If the query has to be portable to another database, use `CASE`.

```sql
SELECT
  customer_id,
  SUM(status = 'success') AS success,
  ROUND(AVG(status = 'success') * 100)
    AS success_pct
FROM payments
GROUP BY customer_id;
-- result (customer 1): 1 | 2 | 67
```

#### WITH ROLLUP

`WITH ROLLUP` adds a total row at the end of a `GROUP BY` result. In that extra row, the grouped column contains NULL.

- `GROUPING(status)` is 1 on the total row, useful for labelling it "TOTAL" (MySQL 8.0.1 or newer).

**Use it when:** simple reports that need subtotals and a grand total in one query.

**Watch out:** the NULL on the total row can be confused with a real NULL in the data. Use `GROUPING()`, not `COALESCE(status, 'TOTAL')`. For complex reports, calculating totals in the application is often easier to maintain.

```sql
SELECT
  IF(GROUPING(status), 'TOTAL', status)
    AS status,
  SUM(amount) AS total
FROM payments
GROUP BY status WITH ROLLUP;
-- result:
-- failed  | 50000
-- pending | 10000
-- success | 145000
-- TOTAL   | 205000
```

</div>

**Recommendation:** `COUNT(*)` for row counts, `COUNT(p.id)` after a `LEFT JOIN`, and `SUM(CASE ...)` for multi-condition reports. Details in [Aggregate](#mysql--aggregate) and [SQL Tips: Join & Aggregation](#tips-sql--join-agregasi).

## Top-N per group

**What it is for:** the most expensive product in each category, the latest transaction of each customer, or the top 3 scores in each class.

**Input:** the `products` table. Ayam Geprek (no category) is left out.

<div class="versions">

#### ROW_NUMBER + CTE ★

`ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` numbers rows 1, 2, 3, ... within each group. Then you keep the numbers you want.

- `PARTITION BY category_id`: numbering restarts at 1 in each category.
- `ORDER BY price DESC`: number 1 = highest price.
- `WITH ranked AS (...)` (a CTE) names the intermediate result, so the main query stays short. A window function cannot be used directly in `WHERE`, so it has to be wrapped first.

**Use it when:** top-1 or top-N per group. Change `rn = 1` to `rn <= 3` for the top 3. Needs MySQL 8.0 or newer.

**Watch out:** if prices tie, `ROW_NUMBER` picks one of them, and which one is not guaranteed. Add a unique column to `ORDER BY` (`price DESC, id`) so the result is always the same. Use `RANK()` if all tied rows must be included.

```sql
WITH ranked AS (
    SELECT
      id,
      name,
      category_id,
      price,
      ROW_NUMBER() OVER (
        PARTITION BY category_id
        ORDER BY price DESC
      ) AS rn
    FROM products
    WHERE category_id IS NOT NULL
)
SELECT category_id, id, name, price
FROM ranked
WHERE rn = 1;
-- result: 1 | p0002 | Mie Ayam Bakso |
--   20000
--   2 | p0005 | Kopi Susu      | 12000
```

#### ROW_NUMBER + derived table

The same as the CTE version, but the intermediate query is written directly in `FROM (...) AS ranked` (a derived table).

**Use it when:** short queries that use the intermediate result only once. The result and speed are the same as the CTE version.

**Watch out:** a derived table must have an alias (`AS ranked`). If the intermediate result is used twice or nested, a CTE is much easier to read.

```sql
SELECT category_id, id, name, price
FROM (
    SELECT
      id,
      name,
      category_id,
      price,
      ROW_NUMBER() OVER (
        PARTITION BY category_id
        ORDER BY price DESC
      ) AS rn
    FROM products
    WHERE category_id IS NOT NULL
) AS ranked
WHERE rn = 1;
-- result: same as the CTE version
```

#### Correlated subquery

For each product, the subquery finds the highest price in its category. Products whose price equals that price are kept.

**Use it when:** the server is MySQL 5.7 (no window functions yet), or you only need the top 1.

**Watch out:** tied products are **all included**. If Nasi Goreng were also 20000, category 1 would return 2 rows. For a top-N above 1 this version gets complicated. It needs an index on `(category_id, price)` to stay fast.

```sql
SELECT p.category_id, p.id, p.name, p.price
FROM products p
WHERE p.price = (
    SELECT MAX(p2.price) FROM products p2
    WHERE p2.category_id = p.category_id
);
-- result: 1 | p0002 | Mie Ayam Bakso |
--   20000
--   2 | p0005 | Kopi Susu      | 12000
```

#### JOIN to MAX per group

First calculate the highest price per category in a derived table, then join back to `products` to get the full rows.

**Use it when:** an alternative to the correlated subquery on older MySQL. MySQL calculates `MAX` per category only once.

**Watch out:** same as the correlated subquery: tied products are all included, and it is only practical for top-1.

```sql
SELECT p.category_id, p.id, p.name, p.price
FROM products p
JOIN (
    SELECT
      category_id,
      MAX(price) AS max_price
    FROM products
    GROUP BY category_id
) m ON m.category_id = p.category_id
  AND m.max_price = p.price;
-- result: same as the correlated subquery
```

</div>

**Recommendation:** `ROW_NUMBER` with a CTE on MySQL 8, with a unique column in `ORDER BY` so the result is stable. Details in [Window Function](#mysql--window-function), [Subquery, UNION & CTE](#mysql--subquery-union-cte), and [SQL Tips: Ranking & Top-N](#tips-sql--ranking-top-n).

## Pagination

**What it is for:** a transaction list split into pages, infinite scroll in an app, and API endpoints that return data a little at a time.

**Input:** the `payments` table (ids 1 to 6), 2 rows per page.

<div class="versions">

#### LIMIT ... OFFSET

`LIMIT n OFFSET m` skips `m` rows and then takes `n` rows. The formula is `OFFSET (page - 1) * size`.

- `LIMIT 2, 2` (offset first, then count) is the same as `LIMIT 2 OFFSET 2`.
- Always use `ORDER BY` on a unique column, so the order between pages does not change.

**Use it when:** numbered pages (1, 2, 3, ...) on small to medium tables, or admin pages.

**Watch out:** MySQL still reads every skipped row. `OFFSET 100000` means reading 100,000 rows and throwing them away, so later pages get slower and slower. If new data arrives while the user moves between pages, rows can appear twice.

```sql
-- page 2
SELECT id, amount FROM payments
ORDER BY id
LIMIT 2 OFFSET 2;
-- result: 3 | 50000
--         4 | 40000
```

#### Keyset by id ★

Not "skip so many rows" but "take rows whose id is greater than the last id on the previous page". That last id is called the cursor and the application sends it back.

- With an index (the primary key), MySQL jumps straight to the cursor position. Page 1000 is as fast as page 1.
- New data does not cause duplicated or skipped rows.

**Use it when:** infinite scroll, APIs with "load more", exporting big data in chunks.

**Watch out:** you cannot jump straight to a specific page (page 50, say). The cursor column must be unique and ordered.

```sql
-- the previous page ended at id 4
SELECT id, amount FROM payments
WHERE id > 4
ORDER BY id
LIMIT 2;
-- result: 5 | 10000
--         6 | 25000
```

#### Two-column keyset (newest first)

When the order is based on a column that can repeat (such as `paid_at`), add `id` as a tie-breaker. The cursor is the (`paid_at`, `id`) pair of the last row.

- The condition: an earlier date, **or** the same date with a smaller id.
- Needs an index on `(paid_at, id)` to be fast.

**Use it when:** a "newest first" feed based on a date.

**Watch out:** `ORDER BY` must use the same columns and direction as the cursor condition (`paid_at DESC, id DESC`). If they differ, rows get skipped.

```sql
-- page 1 ended at id 5
-- (2025-03-31 23:59:00)
SELECT id, paid_at FROM payments
WHERE paid_at < '2025-03-31 23:59:00'
   OR (
     paid_at = '2025-03-31 23:59:00'
       AND id < 5
   )
ORDER BY paid_at DESC, id DESC
LIMIT 2;
-- result: 4 | 2025-03-15 08:30:00
--         3 | 2025-03-02 11:00:00
```

</div>

**Recommendation:** keyset pagination for APIs and large tables. `LIMIT ... OFFSET` only when numbered pages are truly needed. Details in [SELECT](#mysql--select) and [Syntax Summary](#mysql--ringkasan-syntax).

## Changing data (UPDATE)

**What it is for:** changing prices, reducing stock when an order comes in, changing the status of many rows, or changing data based on another table.

**Input:** the `products`, `payments`, `customers`, and `jobs` tables.

<div class="versions">

#### By key ★

`UPDATE table SET column = value WHERE condition`. The new value can be calculated from the old value in the same row (`price = price + 1000`).

- Several columns are separated by commas in one `SET`.
- Affected rows only counts rows that **actually changed**. Setting the same value gives 0.

**Use it when:** changing one row by primary key, or a group of rows with a clear condition.

**Watch out:** without `WHERE`, **every** row changes. Get into the habit of running a `SELECT` with the same `WHERE` first to see which rows are hit.

```sql
UPDATE products
SET price = 16000
WHERE id = 'p0001';
-- result: p0001 price 15000 -> 16000

UPDATE products
SET
  price = price + 1000,
  quantity = quantity - 1
WHERE category_id = 2;
-- result: p0004 | 6000  | 299
--         p0005 | 13000 | 49
```

#### Conditional update (atomic) ★

The safety condition goes straight into `WHERE` (`quantity >= 2`). A single `UPDATE` is atomic, so no other request can slip in between the check and the change.

- Check **affected rows** in the application: 1 = success, 0 = condition not met (not enough stock).

**Use it when:** reducing stock, deducting a balance, using a quota. Simpler than `SELECT ... FOR UPDATE` when one row is enough to decide.

**Watch out:** `UNSIGNED` columns cannot go negative. Without the `quantity >= 2` condition, reducing a stock of 0 fails with `ERROR 1690: BIGINT UNSIGNED value is out of range`. Do not rely on that error as your only safeguard.

```sql
UPDATE products SET quantity = quantity - 2
WHERE id = 'p0005' AND quantity >= 2;
-- result: affected rows 1, stock 50 -> 48

UPDATE products SET quantity = quantity - 2
WHERE id = 'p0002' AND quantity >= 2;
-- result: affected rows 0 (stock 0),
--   nothing changes
```

#### CASE for different values

`CASE` gives each row a different value in one statement. Read it as: "if the id is p0001 set 16000, if p0004 set 6000, otherwise keep it".

**Use it when:** changing many rows at once, each with its own value, such as saving a drag-and-drop order or new prices from an import.

**Watch out:** always write `ELSE column`. Without `ELSE`, rows that match no `WHEN` are set to NULL. On a `NOT NULL` column the statement fails with `ERROR 1048: Column 'price' cannot be null`.

```sql
UPDATE products
SET price = CASE id
    WHEN 'p0001' THEN 16000
    WHEN 'p0004' THEN 6000
    ELSE price
END
WHERE id IN ('p0001', 'p0004');
-- result: p0001 = 16000, p0004 = 6000
```

#### UPDATE with JOIN

The condition for changing a row lives in another table. `JOIN` links both tables inside one `UPDATE`, and `SET` only changes columns of the table you name (`p.status`).

**Use it when:** "change every X belonging to a Y that ...", such as cancelling payments of blocked customers.

**Watch out:** an `UPDATE` with a JOIN cannot use `ORDER BY` or `LIMIT`. Updating a table based on a subquery on **the same table** (`UPDATE products ... WHERE x = (SELECT ... FROM products)`) is rejected with `ERROR 1093`. Use a JOIN to a derived table instead.

```sql
UPDATE payments p
JOIN customers c ON c.id = p.customer_id
SET p.status = 'failed'
WHERE c.city = 'Jakarta'
  AND p.status = 'success';
-- result: 2 rows changed
--   (payments 1 and 4, both Budi's)
```

#### ORDER BY ... LIMIT

`UPDATE ... ORDER BY ... LIMIT n` only changes the first `n` rows in that order.

**Use it when:** taking one job from a queue, or changing big data a little at a time so the table is not locked for long.

**Watch out:** without `ORDER BY`, which rows are hit is not guaranteed. For a queue taken by many workers at once, use `FOR UPDATE SKIP LOCKED` (see the lock section).

```sql
UPDATE jobs SET status = 'processing'
WHERE status = 'pending'
ORDER BY id
LIMIT 1;
-- result: job 1 = processing, job 2 stays
--   pending
```

</div>

**Recommendation:** update by key with a clear `WHERE`, and use a conditional update for stock or balances. Details in [CRUD](#mysql--crud) and [SQL Tips: Changing Data Safely](#tips-sql--mengubah-data).

## Deleting data (DELETE)

**What it is for:** deleting wrongly entered data, cleaning up old logs, deleting data based on another table, or emptying a test table.

**Input:** the `payments`, `customers`, and `jobs` tables.

<div class="versions">

#### By key ★

`DELETE FROM table WHERE condition` deletes the matching rows.

**Use it when:** deleting one row by primary key, or a small group of rows.

**Watch out:** without `WHERE`, every row is deleted. In MySQL Workbench, `sql_safe_updates` mode rejects a `DELETE` whose `WHERE` does not use a key. Many applications prefer soft delete (a `deleted_at` column) so data can be restored.

```sql
DELETE FROM payments WHERE id = 5;
-- result: 1 row deleted, 5 rows left
```

#### DELETE with JOIN

The delete condition lives in another table. The alias after `DELETE` (`DELETE p`) decides which table loses rows.

**Use it when:** "delete every X belonging to a Y that ...".

**Watch out:** `DELETE p, c FROM ...` deletes from **both** tables. Make sure only the alias of the intended table follows `DELETE`.

```sql
DELETE p FROM payments p
JOIN customers c ON c.id = p.customer_id
WHERE c.city = 'Jakarta'
  AND p.status = 'failed';
-- result: 1 row deleted (payment 3),
--   customers unchanged
```

#### In batches with LIMIT ★

`DELETE ... ORDER BY id LIMIT n` deletes at most `n` rows. Run it repeatedly until affected rows is 0.

**Use it when:** deleting millions of old rows (logs, notifications). Deleting everything at once can lock the table for a long time and make replication fall behind. Chunks of 1,000 to 10,000 rows per run are safer.

**Watch out:** without `ORDER BY`, which rows are deleted in each run is not guaranteed. `LIMIT` cannot be used in a `DELETE` with a JOIN.

```sql
DELETE FROM payments
WHERE paid_at < '2025-03-31'
ORDER BY id
LIMIT 2;
-- result: payments 1 and 2 deleted
-- the next run deletes 3 and 4, then
-- affected rows is 0
```

#### TRUNCATE vs DELETE everything

`TRUNCATE TABLE` empties a table by recreating it, instead of deleting rows one by one.

- Much faster for large tables.
- The `AUTO_INCREMENT` counter goes back to 1. After `DELETE FROM jobs`, the next id continues (4).

**Use it when:** emptying test tables, staging tables, or temporary tables.

**Watch out:** `TRUNCATE` commits automatically and cannot be rolled back, does not fire `DELETE` triggers, and fails if another table's foreign key references it.

```sql
DELETE FROM jobs;
INSERT INTO jobs (status)
VALUES ('pending');
-- result: new id = 4

TRUNCATE TABLE jobs;
INSERT INTO jobs (status)
VALUES ('pending');
-- result: new id = 1
```

</div>

**Recommendation:** delete by key, delete in batches with `LIMIT` for large data, and use `TRUNCATE` only for tables that may really be emptied. Details in [CRUD](#mysql--crud) and [SQL Tips: Changing Data Safely](#tips-sql--mengubah-data).

## Filtering and summarising by date

**What it is for:** daily and monthly reports, transactions from the last 7 days, and "transactions on a given date" filters.

**Input:** the `paid_at` column (DATETIME) of the `payments` table. Assume there is an index on `paid_at`.

<div class="versions">

#### DATE(column) = date

`DATE(paid_at)` drops the time part, then compares with the date. The result is correct.

**Use it when:** small tables, or one-off queries in a console.

**Watch out:** a column wrapped in a function cannot use a normal index, so MySQL calculates `DATE()` for **every** row. The same goes for `YEAR(paid_at) = 2025` and `MONTH(paid_at) = 3`.

```sql
SELECT id, paid_at FROM payments
WHERE DATE(paid_at) = '2025-03-01';
-- result: 1 | 2025-03-01 09:15:00
--         2 | 2025-03-01 20:40:00
```

#### Range with >= and < ★

Write the date as a range: from 00:00 that day (`>=`) up to **before** 00:00 the next day (`<`).

- The column is not wrapped in a function, so the index on `paid_at` can be used.
- The same pattern works for a month: `>= '2025-03-01' AND < '2025-04-01'`.

**Use it when:** every date filter in the application.

**Watch out:** use `<` for the upper bound, not `<=`. That way you never have to think about 23:59:59 or fractional seconds.

```sql
SELECT id, paid_at FROM payments
WHERE paid_at >= '2025-03-01'
  AND paid_at < '2025-03-02';
-- result: 1 | 2025-03-01 09:15:00
--         2 | 2025-03-01 20:40:00
```

#### BETWEEN (the time trap)

`BETWEEN a AND b` is the same as `>= a AND <= b`. On a DATETIME column, `'2025-03-31'` is read as `'2025-03-31 00:00:00'`.

**Use it when:** the column is a DATE (no time), or the bounds are numbers.

**Watch out:** on a DATETIME column, transactions on the last day after 00:00 are **not included**. Payment id 5 (31 March at 23:59) is missing from the March report.

```sql
SELECT id FROM payments
WHERE paid_at BETWEEN
  '2025-03-01' AND '2025-03-31';
-- result: 1, 2, 3, 4   (id 5 is missing)
```

#### Monthly summary (DATE_FORMAT)

`DATE_FORMAT(paid_at, '%Y-%m')` turns the date into the text `2025-03`, which is then used as the group. Format codes: `%Y` year, `%m` month, `%d` day, `%H:%i` hour:minute.

**Use it when:** reports per month or per day (`DATE(paid_at)` for per day).

**Watch out:** months without transactions do not appear at all. If every month must show, build a date series with `WITH RECURSIVE` and then `LEFT JOIN`. For displaying dates in the app, formatting in the application is more flexible (language, time zone).

```sql
SELECT
  DATE_FORMAT(paid_at, '%Y-%m') AS month,
  COUNT(*) AS cnt,
  SUM(amount) AS total
FROM payments
GROUP BY month
ORDER BY month;
-- result: 2025-03 | 5 | 180000
--         2025-04 | 1 | 25000
```

#### INTERVAL (last N days)

`date - INTERVAL 7 DAY` calculates the date 7 days earlier. Other units: `HOUR`, `MONTH`, `YEAR`. The function forms are `DATE_SUB(...)` and `DATE_ADD(...)`.

- In an application you usually use `NOW()` or `CURDATE()`: `paid_at >= CURDATE() - INTERVAL 7 DAY`.
- The column is still not wrapped in a function, so the index is still used.

**Use it when:** "last 7 days", "last 30 days", calculating due dates.

**Watch out:** adding a month to the end of a month is clipped to the last day of the target month: `'2025-01-31' + INTERVAL 1 MONTH` = `2025-02-28`. `NOW()` follows the MySQL session time zone, which can differ from the application's time zone.

```sql
-- assume today is 2025-04-01
SELECT id FROM payments
WHERE
  paid_at >= '2025-04-01' - INTERVAL 7 DAY;
-- result: 5, 6
```

</div>

**Recommendation:** always filter dates with a `>=` and `<` range without wrapping the column. Details in [Functions](#mysql--fungsi) and [SQL Tips: Reports by Date](#tips-sql--laporan-tanggal).

## Joining text

**What it is for:** building combined labels (name and city), full addresses, or a list of product names per category in one column.

**Input:** the `customers` table (Citra's `city` is NULL), `categories`, and `products`.

<div class="versions">

#### CONCAT

`CONCAT(a, b, c, ...)` joins all arguments into one text.

**Use it when:** every part is always filled in, such as `CONCAT('INV-', id)`.

**Watch out:** if **even one** argument is NULL, the whole result is NULL. Citra's row becomes NULL, not `Citra - `. Wrap columns that can be NULL with `IFNULL(city, '-')`.

```sql
SELECT
  name,
  CONCAT(name, ' - ', city) AS label
FROM customers;
-- result: Budi  | Budi - Jakarta
--         Citra | NULL
```

#### CONCAT_WS ★

`CONCAT_WS(separator, a, b, ...)` (WS = with separator) joins the parts with a separator between each one.

- NULL arguments are **skipped**, along with their separator. No doubled separators.

**Use it when:** joining several columns where some may be empty: addresses, contacts, full names.

**Watch out:** only NULL is skipped. Empty text `''` still counts as present, so its separator still appears (`'Budi - '`).

```sql
SELECT CONCAT_WS(' - ', name, city) AS label
FROM customers;
-- result: Budi  | Budi - Jakarta
--         Citra | Citra
```

#### GROUP_CONCAT

`GROUP_CONCAT` is an aggregate function: it joins values from many rows in a group into one text.

- `ORDER BY` inside sets the order, `SEPARATOR` sets the separator (default is a comma with no space).
- `DISTINCT` removes duplicates: `GROUP_CONCAT(DISTINCT status ORDER BY status)` = `failed,pending,success`.

**Use it when:** showing a short list per row, such as article tags or products per category.

**Watch out:** the result length is limited by `group_concat_max_len` (default 1024 bytes). Anything longer is **silently cut off** (only a warning). For long lists, raise the limit or fetch normal rows and join them in the application.

```sql
SELECT
  c.name,
  GROUP_CONCAT(
    p.name ORDER BY p.price SEPARATOR ', '
  ) AS products
FROM categories c
LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;
-- result:
-- Makanan | Mie Ayam Original, Nasi Goreng
-- Spesial, Mie Ayam Bakso
-- Minuman | Es Teh Manis, Kopi Susu
-- Snack   | NULL
```

</div>

**Recommendation:** `CONCAT_WS` when some parts can be NULL, `GROUP_CONCAT` for short lists per group. Details in [Functions](#mysql--fungsi) and [Aggregate](#mysql--aggregate).

## Reading JSON

**What it is for:** reading payment `metadata` (transaction source, device), filtering by JSON content, and checking whether a tag is in an array.

**Input:** the `metadata` column (JSON) of the `payments` table. Paths start with `$`: `$.source` = the `source` key, `$.tags[0]` = the first element of the `tags` array.

<div class="versions">

#### The -> operator (JSON value)

`column->'$.path'` extracts part of the JSON. The result is still a **JSON value**, so text keeps its quotes: `"web"`.

- A missing key gives NULL, and so does a NULL column.
- Good for parts that really are objects or arrays (`metadata->'$.tags'` = `["promo"]`).

**Use it when:** the result will still be handled as JSON (passed to another JSON function or sent whole to the application).

**Watch out:** when displayed or joined with text, the quotes come along: `CONCAT('source: ', metadata->'$.source')` = `source: "web"`.

```sql
SELECT id, metadata->'$.source' AS source
FROM payments;
-- result: 1 | "web"
--         2 | "mobile"
--         4 | NULL
```

#### The ->> operator (plain text) ★

`column->>'$.path'` is the same as `->`, then the quotes are removed. The result is plain text: `web`.

**Use it when:** displaying values, comparing in `WHERE`, or grouping in `GROUP BY`. This is the one used most often.

**Watch out:** a filter like `WHERE metadata->>'$.source' = 'web'` reads the whole table. If it is used often, create a generated column from that path and index it (see the JSON chapter).

```sql
SELECT id FROM payments
WHERE metadata->>'$.source' = 'web';
-- result: 1, 3, 6

SELECT id, metadata->>'$.device' AS device
FROM payments WHERE id IN (2, 3);
-- result: 2 | android
--         3 | NULL   (no device key)
```

#### JSON_EXTRACT + JSON_UNQUOTE

The function forms of both operators: `JSON_EXTRACT(column, path)` = `->`, and `JSON_UNQUOTE(JSON_EXTRACT(...))` = `->>`.

- The first argument can be any expression (a variable, a function result), not only a column name as with `->`.
- `JSON_EXTRACT` can take several paths at once and returns an array.

**Use it when:** the JSON does not come straight from a column (such as a `@doc` variable or a `JSON_OBJECT` result), or in older code.

**Watch out:** longer to write. For a normal column, `->>` is easier to read.

```sql
SELECT
  id,
  JSON_UNQUOTE(
    JSON_EXTRACT(metadata, '$.source')
  ) AS source
FROM payments;
-- result: same as metadata->>'$.source'
-- 1 | web, 2 | mobile, ...
```

#### JSON_CONTAINS (check array contents)

`JSON_CONTAINS(target, candidate)` checks whether the candidate value is inside the target. The candidate must be **JSON text**, so a string is written `'"promo"'` (double quotes inside single quotes).

**Use it when:** finding rows whose array contains a certain value, such as payments tagged `promo`.

**Watch out:** writing `'promo'` without the double quotes gives an `Invalid JSON text` error. To check whether a key exists, use `JSON_CONTAINS_PATH(metadata, 'one', '$.device')`.

```sql
SELECT id FROM payments
WHERE JSON_CONTAINS(
  metadata->'$.tags',
  '"promo"'
);
-- result: 1, 6
```

</div>

**Recommendation:** `->>` for reading and filtering, `->` only when the result will still be handled as JSON. Details in [JSON](#mysql--json).

## Locking rows

**What it is for:** stopping two requests from changing the same data at the same time: buying the last item in stock, deducting a wallet balance, using a one-time coupon, or sharing jobs among many workers.

**Input:** the `products` and `jobs` tables. Every lock only applies inside a transaction and is released on `COMMIT` or `ROLLBACK`.

<div class="versions">

#### FOR UPDATE ★

`SELECT ... FOR UPDATE` reads rows while **locking** them until the transaction ends. Other transactions that want to change or lock the same rows have to wait.

- The flow: read with a lock, check in the application, change, then `COMMIT`.
- The second request only reads after the first one commits, so it always sees the latest stock.

**Use it when:** the application's decision needs data that is read first (checking a balance, the stock of several items, a coupon's status).

**Watch out:** the `WHERE` condition should use an index. Without one, InnoDB can lock far more rows than it reads. Keep transactions short: do not call an external API while holding a lock. A plain `SELECT` outside a transaction locks nothing.

```sql
START TRANSACTION;
SELECT quantity
FROM products
WHERE id = 'p0001'
FOR UPDATE;
-- result: 100, row p0001 is locked

UPDATE products
SET quantity = quantity - 2
WHERE id = 'p0001';
COMMIT;
-- result: quantity 98, lock released
```

#### FOR SHARE

`FOR SHARE` is a shared lock: other transactions may still read with `FOR SHARE`, but may not change the row until we are done.

- The old syntax is `LOCK IN SHARE MODE` (before MySQL 8.0), still accepted.

**Use it when:** making sure a parent row is not changed or deleted during the transaction, such as making sure a category still exists while inserting a new product.

**Watch out:** two transactions that both hold `FOR SHARE` and then both try to `UPDATE` that row will deadlock. If you will end up changing the row, use `FOR UPDATE` straight away.

```sql
START TRANSACTION;
SELECT id
FROM categories
WHERE id = 1
FOR SHARE;
-- category 1 cannot be changed/deleted by
-- other transactions

INSERT INTO products
  (id, name, category_id, price)
VALUES ('p0007', 'Bakso Urat', 1, 25000);
COMMIT;
```

#### FOR UPDATE NOWAIT

`NOWAIT` means do not wait. If the row is locked by another transaction, the query fails immediately.

**Use it when:** rejecting right away is better than making the user wait, such as "this seat is being booked by someone else".

**Watch out:** the application must handle the error (`ERROR 3572: Statement aborted because lock(s) could not be acquired immediately and NOWAIT is set`) and show a clear message. Needs MySQL 8.0 or newer.

```sql
START TRANSACTION;
SELECT quantity
FROM products
WHERE id = 'p0001'
FOR UPDATE NOWAIT;
-- result: immediate error 3572 if p0001
--   is locked,
-- no waiting until a timeout
```

#### FOR UPDATE SKIP LOCKED

`SKIP LOCKED` skips rows that are currently locked and takes the next free row.

- Worker A locks job 1. Worker B running the same query gets job 2 instead of waiting for job 1.

**Use it when:** a job queue in a database table with many workers. Each worker gets a different job without waiting for the others. Needs MySQL 8.0 or newer.

**Watch out:** the result is deliberately inconsistent (locked rows are invisible), so never use it for reports or counts. Use `ORDER BY` and `LIMIT` with an index on `(status, id)` to keep it fast.

```sql
START TRANSACTION;
SELECT id FROM jobs
WHERE status = 'pending'
ORDER BY id
LIMIT 1
FOR UPDATE SKIP LOCKED;
-- result for worker A: 1
-- result for worker B
-- (while A has not committed): 2

UPDATE jobs
SET status = 'processing'
WHERE id = 1;
COMMIT;
```

</div>

**Recommendation:** a conditional update (UPDATE section) for single-row cases, `FOR UPDATE` when the application must read before deciding, `SKIP LOCKED` for job queues. Details in [Transaction & Lock](#mysql--transaction-lock).

## Indexes and EXPLAIN

**What it is for:** speeding up slow queries, choosing the right index columns, and making sure an index is actually used.

**Input:** the `payments` table. On a 6-row table MySQL may well choose to read the whole table because it is cheaper. The difference only shows on large tables.

<div class="versions">

#### Composite index (leftmost prefix) ★

A multi-column index is sorted by the first column, then by the second column within it, like a phone book (last name, then first name).

- Usable for `WHERE customer_id = ?` and `WHERE customer_id = ? AND status = ?`.
- **Not** usable for `WHERE status = ?` alone, because the first column is skipped.
- Column order: columns compared with `=` first, columns used for ranges or `ORDER BY` last.

**Use it when:** frequently run queries filter on several columns at once.

**Watch out:** every index slows down `INSERT`/`UPDATE` and takes space. An index on `(customer_id, status)` already covers an index on `(customer_id)`, so you do not need both.

```sql
CREATE INDEX idx_payments_customer_status
    ON payments (customer_id, status);

-- uses the index
SELECT id, amount
FROM payments
WHERE customer_id = 1
  AND status = 'success';
SELECT id, amount
FROM payments
WHERE customer_id = 1;

-- does not use the index
-- (first column skipped)
SELECT id, amount
FROM payments
WHERE status = 'success';
```

#### Covering index

When **every** column the query needs is in the index, MySQL only reads the index without opening the table rows. In `EXPLAIN`, the `Extra` column shows `Using index`.

- The primary key is always stored in every InnoDB index, so `id` comes for free.

**Use it when:** very frequent queries that need only a few columns, such as counts or id lists.

**Watch out:** adding columns to an index just to make it "covering" makes the index bigger. Do it only for queries that are proven slow and used often.

```sql
-- customer_id, status, and id are all in
-- the index
SELECT id, customer_id, status
FROM payments
WHERE customer_id = 1;
-- EXPLAIN: key =
-- idx_payments_customer_status, Extra =
-- Using index

-- amount is not in the index, so table rows
-- are still read
SELECT id, amount
FROM payments
WHERE customer_id = 1;
```

#### EXPLAIN ★

`EXPLAIN` shows the execution plan without running the query. The most important columns:

- `type`: how the table is read. From good to bad: `const`, `eq_ref`, `ref`, `range`, `index`, `ALL` (`ALL` = reading the whole table).
- `key`: the chosen index. NULL means no index is used.
- `rows`: the estimated number of rows read.
- `Extra`: `Using filesort` or `Using temporary` signal extra work.

**Use it when:** every time a query feels slow, before adding an index. Check again after the index is created.

**Watch out:** `rows` is only an estimate from statistics. `EXPLAIN ANALYZE` (MySQL 8.0.18+) actually **runs** the query and shows real times and row counts, so be careful using it on `UPDATE`/`DELETE` or heavy queries in production.

```sql
EXPLAIN
SELECT id FROM payments
WHERE DATE(paid_at) = '2025-03-01';
-- type = ALL, key = NULL (function on the
-- column, paid_at index unused)

EXPLAIN
SELECT id FROM payments
WHERE paid_at >= '2025-03-01'
  AND paid_at < '2025-03-02';
-- on a large table: type = range, key = the
-- index on paid_at
```

</div>

**Recommendation:** create composite indexes that match your most frequent `WHERE` clauses, then check them with `EXPLAIN`. Never wrap an indexed column in a function. Details in [Constraint & Index](#mysql--constraint-index), [User & EXPLAIN](#mysql--user-explain), and [SQL Tips: Index & Performance](#tips-sql--index-performa).
