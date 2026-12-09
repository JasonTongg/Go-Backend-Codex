Some data has a **different shape in every row**. Take payment `metadata`: a web payment has a `campaign`, an app payment has a `device`, another payment has `tags`. If every possibility got its own column, the table would be full of columns that are mostly empty.

For cases like this, MySQL has the `JSON` column type. It holds a JSON document, for example `{"source": "web", "tags": ["promo"]}`. MySQL **checks that the JSON is valid** on insert. It suits payment `metadata`, user settings, or payloads (data sent by someone else) from third parties that are stored as is.

## Creating and filling

An example table with a JSON column, then two ways to fill it:

```sql
-- a cut-down payments table, other columns left out
CREATE TABLE payments (
    id       BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    amount   DECIMAL(15,2) NOT NULL,
    metadata JSON                    -- JSON column, checked for validity on insert
);

-- store JSON written as plain text
INSERT INTO payments (amount, metadata)
VALUES (1000, '{"source": "web", "campaign": "summer", "tags": ["promo", "new"]}');

-- build JSON with functions (no quoting mistakes)
INSERT INTO payments (amount, metadata)
VALUES (2500, JSON_OBJECT('source', 'mobile', 'tags', JSON_ARRAY('promo')));
```

There are two ways to fill it:

- Write the JSON as plain text (the first insert). Be careful with quotes.
- Build the JSON with the `JSON_OBJECT` and `JSON_ARRAY` functions (the second insert). Safer, because MySQL takes care of the quotes.

Invalid JSON is rejected with the error `Invalid JSON text`.

## JSON paths: pointing at a part

To read or change part of a JSON document, we need the "address" of that part. This address is called a **path**. A path always starts with `$`, which means the whole document.

Say the document is:

```text
{"source": "web", "customer": {"city": "Jakarta"}, "tags": ["promo", "new"]}
```

| Path | Points to | Result from the example above |
| --- | --- | --- |
| `$` | the whole document | the whole JSON |
| `$.source` | the `source` key | `"web"` |
| `$.customer.city` | a nested key (a key inside a key) | `"Jakarta"` |
| `$.tags[0]` | the first array element (counting from 0) | `"promo"` |
| `$.tags[last]` | the last array element | `"new"` |
| `$."key with space"` | a key that contains spaces | – |

Examples of the items in the table above:

```sql
-- store the sample document in the variable @doc
SET @doc = '{"source": "web", "customer": {"city": "Jakarta"}, "tags": ["promo", "new"]}';

-- read the value at each path (JSON_EXTRACT is covered below)
SELECT
    JSON_EXTRACT(@doc, '$.customer.city')    AS city,       -- "Jakarta"
    JSON_EXTRACT(@doc, '$.tags[0]')          AS first_tag,  -- "promo"
    JSON_EXTRACT(@doc, '$.tags[last]')       AS last_tag,   -- "new"
    JSON_EXTRACT(@doc, '$."key with space"') AS spaced;     -- NULL, this key does not exist
```

## Reading values

Two ways to read the `source` value from the `metadata` column:

```sql
-- read source from metadata, full function version
SELECT
    id,
    JSON_EXTRACT(metadata, '$.source')                 AS source_json,  -- "web" (with quotes)
    JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.source'))   AS source        -- web
FROM payments;

-- the same, short version with the -> and ->> operators
SELECT
    metadata->'$.source'  AS source_json,   -- same as JSON_EXTRACT
    metadata->>'$.source' AS source         -- same as JSON_UNQUOTE(JSON_EXTRACT(...))
FROM payments
WHERE metadata IS NOT NULL;               -- skip rows without metadata
```

There are two kinds of result:

- **`->`** (or `JSON_EXTRACT`) returns a **JSON value**. If it is text, the quotes come along: `"web"`.
- **`->>`** (or `JSON_UNQUOTE(JSON_EXTRACT(...))`) returns **plain text**, without quotes: `web`.

Simply put: almost always use `->>` for display or for comparing with a string. With `->`, comparing against `'web'` can fail because the result is still `"web"` (with quotes).

## Filtering by JSON content

JSON contents can be used in `WHERE` and `GROUP BY` like a normal column:

```sql
-- payments from the summer campaign
SELECT * FROM payments WHERE metadata->>'$.campaign' = 'summer';

-- tags array contains "promo" (the second argument must be valid JSON, so the string needs double quotes)
SELECT * FROM payments WHERE JSON_CONTAINS(metadata, '"promo"', '$.tags');

-- same: tags contains "promo", shorter way (MySQL 8.0.17+)
SELECT * FROM payments WHERE 'promo' MEMBER OF (metadata->'$.tags');

-- payments that have a campaign key
SELECT * FROM payments WHERE JSON_CONTAINS_PATH(metadata, 'one', '$.campaign');

-- count and total amount per source
SELECT metadata->>'$.source' AS source, COUNT(*), SUM(amount)
FROM payments
GROUP BY source;
```

A short explanation of each example:

- **`metadata->>'$.campaign' = 'summer'`**: take the `campaign` value and compare it with text.
- **`JSON_CONTAINS`**: checks whether the `tags` array contains `"promo"`. The second argument must be valid JSON, so text is written with double quotes inside single quotes: `'"promo"'`.
- **`MEMBER OF`** (MySQL 8.0.17+): a shorter way to check what an array contains.
- **`JSON_CONTAINS_PATH`**: checks whether the key **exists** (whatever its value). `'one'` means at least one of the paths must exist.
- JSON values can also be used in `GROUP BY`, like the stats-per-source example.

## Functions for inspecting structure

| Function | Example result |
| --- | --- |
| `JSON_KEYS(doc)` | `["tags", "source", "campaign"]` |
| `JSON_LENGTH(doc, '$.tags')` | `2` |
| `JSON_TYPE(doc->'$.tags')` | `ARRAY` |
| `JSON_VALID(str)` | `1` if the string is valid JSON |
| `JSON_PRETTY(doc)` | nicely formatted JSON |

Examples of the items in the table above:

```sql
-- look at the structure of payment 1's metadata
SELECT
    JSON_KEYS(metadata)             AS key_list,   -- list of top-level keys
    JSON_LENGTH(metadata, '$.tags') AS tag_count,  -- number of tags
    JSON_TYPE(metadata->'$.tags')   AS tags_type,  -- ARRAY
    JSON_PRETTY(metadata)           AS pretty      -- nicely formatted JSON
FROM payments WHERE id = 1;

-- check whether a text is valid JSON before saving it
SELECT JSON_VALID('{"source": "web"}') AS valid_json,    -- 1
       JSON_VALID('{source: web}')     AS invalid_json;  -- 0
```

## Changing JSON

Important: the functions below **do not change the column directly**. They only **produce a new JSON document**. To save it, use them inside `UPDATE ... SET metadata = JSON_SET(...)`.

| Function | If the path exists | If the path does not exist |
| --- | --- | --- |
| `JSON_SET(doc, path, val, ...)` | replaced | added |
| `JSON_INSERT(doc, path, val)` | **left alone** | added |
| `JSON_REPLACE(doc, path, val)` | replaced | **left alone** |
| `JSON_REMOVE(doc, path)` | removed | – |
| `JSON_ARRAY_APPEND(doc, path, val)` | append to the end of the array | – |

Simply put: `JSON_SET` = "set it, no matter what". `JSON_INSERT` = "set it only if it is not there yet". `JSON_REPLACE` = "set it only if it is already there".

Examples in `SELECT` and `UPDATE`:

```sql
-- preview the result first without saving
SELECT JSON_SET(metadata, '$.discount_code', 'SAVE20', '$.source', 'instagram')
FROM payments WHERE id = 1;

-- save discount_code into payment 1's metadata
UPDATE payments
SET metadata = JSON_SET(metadata, '$.discount_code', 'SAVE20')
WHERE id = 1;

-- remove the campaign key
UPDATE payments SET metadata = JSON_REMOVE(metadata, '$.campaign') WHERE id = 1;

-- add 'vip' to the end of the tags array
UPDATE payments SET metadata = JSON_ARRAY_APPEND(metadata, '$.tags', 'vip') WHERE id = 1;

-- add retry_count = 0 only if the key does not exist yet
UPDATE payments SET metadata = JSON_INSERT(metadata, '$.retry_count', 0) WHERE id = 1;

-- change source only if the key already exists
UPDATE payments SET metadata = JSON_REPLACE(metadata, '$.source', 'instagram') WHERE id = 1;

-- metadata still NULL? JSON_SET(NULL, ...) returns NULL. Start from an empty object:
UPDATE payments
SET metadata = JSON_SET(COALESCE(metadata, JSON_OBJECT()), '$.source', 'web')
WHERE id = 2;
```

**Gotcha:** if the column is still `NULL`, `JSON_SET(NULL, ...)` also returns `NULL`, so nothing gets saved. The fix is in the last example: start from an empty object with `COALESCE(metadata, JSON_OBJECT())`.

### Safe JSON updates

- Change **one key** with `JSON_SET`/`JSON_REMOVE` inside `UPDATE`. Do not read the whole JSON into the application, change it in code, and write all of it back. If another request changes the same JSON between your read and your write, its change gets overwritten and lost.
- If the change depends on the old value, do it inside a transaction with `SELECT ... FOR UPDATE` (Transactions & Locking chapter).
- Limit it with `WHERE id = ...` and check how many rows changed.

## Indexing JSON columns (advanced)

An **index** is a helper structure that makes searching fast, like the table of contents in a book. The problem is that a JSON column **cannot be indexed directly** with a regular index. So a query like `WHERE metadata->>'$.source' = 'web'` has to check every row one by one.

The fix: create a **generated column**, a column whose value is calculated automatically from another column. Pull the frequently searched key out into its own column, then index that column:

```sql
-- source column calculated from the JSON automatically, then indexed
ALTER TABLE payments
    ADD COLUMN source VARCHAR(20) GENERATED ALWAYS AS (metadata->>'$.source') VIRTUAL,
    ADD INDEX idx_payments_source (source);  -- so searching by source is fast

SELECT * FROM payments WHERE source = 'web';  -- uses the index
```

`VIRTUAL` means the value is not stored separately but calculated when read. Queries just use the `source` column like a normal column.

MySQL 8.0.13+ also supports a **functional index**, an index built directly from an expression, without an extra column:

```sql
-- index built directly from the campaign value in the JSON
CREATE INDEX idx_payments_campaign
ON payments ((CAST(metadata->>'$.campaign' AS CHAR(30)) COLLATE utf8mb4_bin));
```

The downside: the expression in the query must match the expression in the index **exactly** for the index to be used. That is why a generated column is usually easier to maintain.

For JSON **arrays** (like `tags`), MySQL 8.0.17+ has a **multi-valued index**, an index that records every element of the array. It is used by `MEMBER OF`, `JSON_CONTAINS`, and `JSON_OVERLAPS`:

```sql
-- index every element of the tags array
ALTER TABLE payments ADD INDEX idx_payments_tags ((CAST(metadata->'$.tags' AS CHAR(20) ARRAY)));

SELECT * FROM payments WHERE 'promo' MEMBER OF (metadata->'$.tags');  -- uses the index
```

## When to use JSON vs a regular column

| Use a regular column | Use JSON |
| --- | --- |
| the data is always there and has a fixed shape | optional attributes that differ per row |
| often filtered, joined, or aggregated | more often read whole than filtered |
| needs constraints (`NOT NULL`, FK, `CHECK`) | external payloads stored as is |

If a JSON key starts showing up often in `WHERE` or `JOIN`, that is a sign it should become its own column.

**Simply put:** JSON is for free-form "extra" data. Core data that is searched often stays in regular columns.
