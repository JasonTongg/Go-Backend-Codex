Sometimes we need to store data whose shape is not fixed. Take a payment's `metadata`: some have a `campaign`, some have a `coupon`, some have neither. Making a column for every possibility gets messy. For cases like this, PostgreSQL offers **JSON** and **array** types.

PostgreSQL has two JSON types, and in practice the one you use is almost always **`JSONB`**. The way you read and change the data is quite different from MySQL's `JSON_*` functions, so this chapter covers it while comparing with MySQL.

## `JSON` vs `JSONB`

The difference is in how the data is stored:

- `JSON` stores **the text exactly as it was sent**. Every time it is read, the text has to be parsed again.
- `JSONB` parses the text **once when it is saved**, then stores it in a binary format. Reading and searching become much faster.

| | `JSON` | `JSONB` |
| --- | --- | --- |
| Storage | text as is | parsed binary format |
| Whitespace, key order, duplicate keys | preserved | discarded (duplicate keys: the last one wins) |
| Read/query speed | slower (parsed every time) | **fast** |
| GIN index | no | **yes** |
| `@>`, `?` operators | no | yes |

Example of "duplicate keys": if you save `{"a": 1, "a": 2}`, `JSONB` only keeps `{"a": 2}`.

Use `JSON` only when the original text must be stored exactly, down to the spaces. For example, a webhook payload whose signature you will check later, because the signature is calculated from the original text.

An example table with a `JSONB` column, then two ways to fill it:

```sql
-- payments table with a JSONB metadata column
CREATE TABLE payments (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    amount   NUMERIC(15,2) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'   -- if not given, metadata is an empty object
);

-- fill metadata by writing JSON text directly
INSERT INTO payments (amount, metadata)
VALUES (1000, '{"source": "web", "campaign": "summer", "tags": ["promo", "new"], "customer": {"city": "Jakarta"}}');

-- fill metadata with JSON builder functions, no JSON text needed
INSERT INTO payments (amount, metadata)
VALUES (2500, jsonb_build_object('source', 'mobile', 'tags', jsonb_build_array('promo')));
```

## Reading values

There are two kinds of operators, and the difference matters:

- **One arrow `->`**: the result is still **JSON** (`"web"`, with quotes). Use it when you want to go deeper.
- **Two arrows `->>`**: the result is **plain text** (`web`). Use it to display or compare.

| Operator | Example | Result |
| --- | --- | --- |
| `->` | `metadata -> 'source'` | `"web"` (type `jsonb`) |
| `->>` | `metadata ->> 'source'` | `web` (type `text`) |
| `->` with a number | `metadata -> 'tags' -> 0` | `"promo"` (array index starts at **0**) |
| `#>` | `metadata #> '{customer,city}'` | `"Jakarta"` (jsonb) |
| `#>>` | `metadata #>> '{customer,city}'` | `Jakarta` (text) |
| subscript (PG 14+) | `metadata['customer']['city']` | `"Jakarta"` (jsonb) |

`#>` and `#>>` get a nested value in one go. `'{customer,city}'` means "go into `customer`, then take `city`".

An example of reading several values from `metadata` as columns:

```sql
-- show the metadata contents as regular columns
SELECT id,
       metadata ->> 'source'               AS source,
       metadata ->> 'campaign'             AS campaign,
       metadata #>> '{customer,city}'      AS city,   -- get customer.city
       (metadata ->> 'discount')::numeric  AS discount   -- ->> is always text, cast it for calculations
FROM payments;
```

Look at the `discount` line: the result of `->>` is always text. If you want to calculate with it (sum it, compare it as a number), convert its type first with `::numeric`.

Compared with MySQL:

| MySQL | PostgreSQL |
| --- | --- |
| `col->'$.source'` | `col -> 'source'` |
| `col->>'$.source'` | `col ->> 'source'` |
| `col->>'$.customer.city'` | `col #>> '{customer,city}'` or `col -> 'customer' ->> 'city'` |
| `'$.tags[0]'` | `col -> 'tags' -> 0` |

In PostgreSQL, paths are written **without `$.`**. The `->>` operator looks the same in MySQL and PostgreSQL, but what goes on its right side is different: MySQL uses a path `'$.source'`, PostgreSQL just needs the key name `'source'`.

## Filtering by content

There are a few ways to find rows based on what is inside the JSON:

- `->> 'key' = 'value'`: compare one key like a normal column.
- `@>` ("contains"): does the JSON **contain this piece of JSON**? It can use a GIN index, so it is fast.
- `?`: does the JSON **have this key** (or does its array have this string)?
- `@?`: search with an SQL/JSON path (advanced, rarely used).

```sql
-- payments with campaign 'summer' (compare one key)
SELECT * FROM payments WHERE metadata ->> 'campaign' = 'summer';

-- @> "contains": the document contains this JSON fragment (can use a GIN index)
SELECT * FROM payments WHERE metadata @> '{"campaign": "summer"}';
SELECT * FROM payments WHERE metadata @> '{"tags": ["promo"]}';          -- tags array contains "promo"
SELECT * FROM payments WHERE metadata @> '{"customer": {"city": "Jakarta"}}';   -- customers from Jakarta

-- ? : has the key (or string array element)
SELECT * FROM payments WHERE metadata ? 'campaign';   -- has the campaign key
SELECT * FROM payments WHERE metadata ?| ARRAY['campaign', 'coupon'];    -- has any of them
SELECT * FROM payments WHERE metadata ?& ARRAY['source', 'campaign'];    -- has all of them
SELECT * FROM payments WHERE metadata -> 'tags' ? 'promo';               -- tags array contains "promo"

-- SQL/JSON path (PG 12+)
-- payments whose tags contain "promo"
SELECT * FROM payments WHERE metadata @? '$.tags[*] ? (@ == "promo")';
SELECT jsonb_path_query(metadata, '$.tags[*]') FROM payments;   -- get each element of tags
```

How to read `@>`: `metadata @> '{"campaign": "summer"}'` means "is there a `campaign` with the value `summer` inside `metadata`?". Other keys in `metadata` don't matter.

**Gotcha:** some database drivers use `?` as a placeholder for parameters, for example JDBC in Java. With such a driver, the JSONB `?` operator clashes, because it is mistaken for a parameter placeholder. The fix is to use the `jsonb_exists(metadata, 'campaign')` function or the `@>` operator.

## Modifying JSONB

To change part of a JSON value, you don't need to overwrite the whole document. There are special operators and functions:

| Task | Example |
| --- | --- |
| set/change a key | `jsonb_set(metadata, '{discount_code}', '"SAVE20"')` |
| set a nested key | `jsonb_set(metadata, '{customer,city}', '"Bandung"')` |
| insert into an array | `jsonb_insert(metadata, '{tags,0}', '"vip"')` |
| merge / overwrite several keys | `metadata \|\| '{"source": "instagram", "coupon": "X"}'` |
| remove a key | `metadata - 'campaign'` |
| remove several keys | `metadata - ARRAY['campaign', 'coupon']` |
| remove a nested path | `metadata #- '{customer,city}'` |
| remove an array element | `metadata #- '{tags,0}'` |

How they are used in an `UPDATE`:

```sql
-- add or overwrite the source key
UPDATE payments SET metadata = metadata || '{"source": "instagram"}' WHERE id = 1;
-- set the discount_code key to "SAVE20"
UPDATE payments SET metadata = jsonb_set(metadata, '{discount_code}', to_jsonb('SAVE20'::text)) WHERE id = 1;
UPDATE payments SET metadata = metadata - 'campaign' WHERE id = 1;   -- remove the campaign key

-- a column that may be NULL: start from an empty object
UPDATE payments SET metadata = COALESCE(metadata, '{}') || '{"source": "web"}' WHERE id = 2;

-- subscript assignment (PG 14+)
UPDATE payments SET metadata['source'] = '"web"' WHERE id = 3;   -- change source to "web"
```

Things to watch:

- `||` merges two JSON values. If a key already exists, its value is overwritten. If not, it is added.
- The new value in `jsonb_set` must be **jsonb**, not plain text. So a string is written as `'"SAVE20"'` (double quotes inside single quotes) or `to_jsonb('SAVE20'::text)`.
- A column that can be `NULL` needs `COALESCE(metadata, '{}')`, because `NULL || ...` is still `NULL`.
- As in MySQL, it is better to change one key directly in the database than to read the whole JSON into the application, change it, and save all of it back.

## Unpacking JSON into rows

Sometimes JSON content needs to be treated like table rows. For example, counting how many payments there are for each tag. The functions below turn a JSON array or object into rows, and the other way around:

```sql
-- array → rows: one row per tag
SELECT p.id, tag
FROM payments p, jsonb_array_elements_text(p.metadata -> 'tags') AS tag;

-- object → rows: one row per key/value
SELECT key, value FROM payments, jsonb_each_text(metadata) WHERE id = 1;

-- list of keys in the metadata of payment 1
SELECT jsonb_object_keys(metadata) FROM payments WHERE id = 1;

-- count payments per tag
SELECT tag, COUNT(*)
FROM payments, jsonb_array_elements_text(metadata -> 'tags') AS tag
GROUP BY tag;

-- rows → JSON (for an API): all payments as one JSON array
SELECT jsonb_agg(jsonb_build_object('id', id, 'amount', amount)) FROM payments;
SELECT row_to_json(p) FROM payments p LIMIT 1;   -- one row as one JSON object
```

Example result of "array → rows" for the first payment (`tags: ["promo", "new"]`):

| id | tag |
| --- | --- |
| 1 | promo |
| 1 | new |

## JSONB indexes

Without an index, searching a JSONB column means PostgreSQL opens every row one by one. There are two kinds of index you can use:

- **GIN**: an index for searching the "contents" inside the data (keys, array elements). Good for `@>` and `?`.
- **B-Tree** on one key: a normal index, for one key that is often searched with `=`, `<`, or used in `ORDER BY`.

```sql
-- GIN on the whole column: supports @>, ?, ?|, ?&
CREATE INDEX idx_payments_metadata ON payments USING gin (metadata);

-- jsonb_path_ops: smaller and faster, but only for @> (and @?, @@)
CREATE INDEX idx_payments_metadata_path ON payments USING gin (metadata jsonb_path_ops);

-- B-Tree for a single key that is often searched with =, <, ORDER BY
CREATE INDEX idx_payments_source ON payments ((metadata ->> 'source'));
SELECT * FROM payments WHERE metadata ->> 'source' = 'web';   -- this query uses the index above
```

**Gotcha:** the query form must match the index. A GIN index is used for `metadata @> '{"source":"web"}'`, but **not** for `metadata ->> 'source' = 'web'`. The second form needs a B-Tree index on `(metadata ->> 'source')`, like the last example. So choose the query form that matches the index you have.

## Arrays

Besides JSON, PostgreSQL also has an **array** type: one column holding a list of values, e.g. `tags TEXT[]` holding `{promo,new}`. MySQL does not have this type.

Arrays are also covered in chapter 8 (Relations, Joins, LATERAL & Arrays). Operator summary:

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
-- the tags TEXT[] column of the products table (see chapter 8)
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

## When to use JSONB, arrays, or regular columns

The guidance is the same as in MySQL:

| Kind of data | Use |
| --- | --- |
| always present, often filtered, joined, or needs constraints (`NOT NULL`, `UNIQUE`, foreign key) | **regular column** |
| optional attributes that vary, or payloads from outside systems | **JSONB** |
| a simple list of values with no extra attributes (e.g. a list of tags) | **array** |

The difference from MySQL: in PostgreSQL, JSONB and arrays can get a GIN index, so filtering on them stays fast.
