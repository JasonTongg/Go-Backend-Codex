`SELECT` is used to **read** data. This chapter covers choosing columns, giving them other names (aliases), filtering rows with `WHERE`, sorting, and limiting how many results come back.

## Choosing columns and aliases

After `SELECT`, write the columns you want to show. `*` means every column.

An **alias** is a temporary name for a column or table that only lasts for that query. It is written with `AS`.

- A **column alias** changes the column heading in the result, for example `price` shows up as `Harga Jual`.
- A **table alias** shortens the table name, for example `products` can be written as just `p`. It is required when one table is used twice in the same query (joining a table to itself, chapter 8).

```sql
SELECT * FROM products;                        -- all columns
SELECT id, name, price FROM products;          -- specific columns

-- column alias with AS (quote it if it contains spaces)
SELECT id AS code, name AS product_name, price AS "Selling Price" FROM products;

-- table alias: shortens the query, required when joining the same table
SELECT p.id, p.name FROM products AS p WHERE p.id = 'p0001';
SELECT p.id, p.name FROM products p;           -- AS can be omitted
```

In applications, avoid `SELECT *`. The reasons: unused columns are still read and sent over the network (wasteful), and code can break when a new column is added later.

## Expressions in `SELECT`

A column in `SELECT` does not have to be a real column. It can also be a calculation, like `amount - fee`. The result is calculated per row and named with an alias.

```sql
SELECT amount, fee, amount - fee AS net_amount FROM payments; -- net money after the fee
SELECT id, price DIV 1000 AS price_in_k FROM products;  -- integer division
SELECT id, price / 1000 AS price_k_decimal FROM products; -- normal division, keeps decimals
SELECT 10 MOD 3;                                        -- remainder: 1
SELECT NOW(), 1 + 1;                                    -- no table needed: current time and 2
```

The difference between `DIV` and `/`: `DIV` throws away the digits after the decimal point (15500 `DIV` 1000 = 15), while `/` keeps the decimals (15.5).

## `WHERE`: comparison operators

`WHERE` filters rows: only rows that meet the condition end up in the result. Conditions are written with these operators:

| Operator | Example |
| --- | --- |
| `=`, `!=` / `<>` | `status = 'success'`, `status != 'CANCELLED'` |
| `>`, `>=`, `<`, `<=` | `quantity > 100` |
| `BETWEEN a AND b` | `amount BETWEEN 500 AND 2500` (500 and 2500 are included) |
| `IN (...)` | `status IN ('pending', 'failed')` |
| `NOT IN (...)` | `status NOT IN ('CANCELLED')` |
| `LIKE` | `name LIKE 'A%'` |
| `IS NULL`, `IS NOT NULL` | `phone IS NULL` |

Examples of the operators above:

```sql
SELECT * FROM payments WHERE status = 'success' AND amount >= 1000; -- success, min. 1000
SELECT * FROM payments WHERE amount BETWEEN 500 AND 2500;     -- 500 to 2500, ends included
SELECT * FROM payments WHERE status IN ('pending', 'failed'); -- any value in the list
SELECT * FROM orders WHERE status NOT IN ('CANCELLED');       -- everything not cancelled
SELECT * FROM products WHERE name LIKE 'A%';                  -- names starting with A
SELECT * FROM customers WHERE phone IS NULL;                  -- no phone number yet
SELECT * FROM customers WHERE phone IS NOT NULL;              -- has a phone number
```

`IN (...)` is a short way to write many `OR`s. `status IN ('pending', 'failed')` is the same as `status = 'pending' OR status = 'failed'`.

## `AND`, `OR`, and parentheses

- `AND`: **all** conditions must be true.
- `OR`: **any one** condition is enough.

```sql
SELECT * FROM products WHERE quantity > 100 AND price > 20000;  -- stock > 100 AND price > 20k
SELECT * FROM products WHERE quantity > 500 OR price > 1000000; -- stock > 500 OR price > 1 million

-- AND is evaluated before OR. Use parentheses to make the intent clear:
SELECT * FROM products
WHERE (category = 'Makanan' OR quantity > 500) AND price > 100000;
```

The trap: `AND` is evaluated before `OR`, a bit like multiplication coming before addition. So without parentheses, `a OR b AND c` is read as `a OR (b AND c)`.

This is a very common source of bugs. For example a "notifications for this user" filter that accidentally shows other data too:

```sql
-- WRONG: global notifications (user_id NULL) from any category also show up
WHERE user_id = 'eko' OR user_id IS NULL AND category_id = 'PROMO'

-- CORRECT: only PROMO, whether it belongs to eko or is global
WHERE (user_id = 'eko' OR user_id IS NULL) AND category_id = 'PROMO'
```

In the WRONG version, MySQL reads it as `user_id = 'eko' OR (user_id IS NULL AND category_id = 'PROMO')`. As a result, every notification of `eko` shows up from any category, not just `PROMO`.

In short: when you mix `AND` and `OR`, **always use parentheses**.

## `LIKE`: pattern matching

`LIKE` is used to find text that is "similar", not exactly equal. It has two special characters:

- `%` = zero or more characters of any kind.
- `_` = exactly one character of any kind.

| Pattern | Matches |
| --- | --- |
| `'ayam%'` | starts with "ayam" |
| `'%ayam'` | ends with "ayam" |
| `'%ayam%'` | contains "ayam" anywhere (including at the start and end) |
| `'p00_1'` | `_` = exactly one character of any kind: `p0001`, `p0011`, … |
| `'%\_%'` | contains a literal `_` character (a `\` in front stops it from being special, called escaping) |

Examples:

```sql
SELECT * FROM products WHERE name LIKE 'ayam%';        -- starts with "ayam", e.g. Ayam Geprek
SELECT * FROM products WHERE description LIKE '%ayam'; -- description ends with "ayam"
SELECT * FROM products WHERE name LIKE '%ayam%';       -- contains "ayam" anywhere
SELECT * FROM products WHERE id LIKE 'p00_1';          -- p0001, p0011, p0021, ...
SELECT * FROM products WHERE name LIKE '%\_%';         -- names with a literal _ in them
```

- `'%ayam%'` already covers `'ayam%'` and `'%ayam'`, so there is no need to write all three with `OR`.
- With the default collation (`_ci`), `LIKE` is not case sensitive: `'%ayam%'` matches "Mie Ayam".
- `LIKE 'abc%'` can still use an index (chapter 7), so it stays fast. `LIKE '%abc'` and `LIKE '%abc%'` cannot, so they are slow on large tables. Think of a dictionary: finding words that **start with** "ab" is easy, but finding words that **contain** "ab" means reading the whole dictionary. For text search, use a fulltext index (chapter 7).

## `NULL`

`NULL` means "no value" or "unknown". `NULL` is **not** an empty string `''` and **not** the number 0. For example, a product whose description was never filled in has `description` set to `NULL`.

To find `NULL`, use `IS NULL`, not `= NULL`:

```sql
SELECT * FROM products WHERE description IS NULL;      -- products with no description
SELECT * FROM products WHERE description IS NOT NULL;  -- products that have a description

SELECT * FROM products WHERE description = NULL;  -- WRONG: always empty
```

Why is `= NULL` always empty? Because MySQL treats `NULL` as "don't know". The question "is this description equal to something unknown?" also gets the answer "don't know" (`NULL`), not "yes". And `WHERE` only lets through rows whose answer is "yes".

So any comparison with `NULL` returns `NULL`, and the row does not pass the filter. This also applies to `!=`: `WHERE phone != '0812'` does not return rows whose `phone` is `NULL`.

Always use `IS NULL` / `IS NOT NULL`, or the `<=>` operator (called null-safe equal), which treats two `NULL`s as equal:

```sql
SELECT NULL = NULL;   -- result is NULL (don't know)
SELECT NULL <=> NULL; -- result is 1 (treated as equal)
```

## `ORDER BY`

`ORDER BY` sorts the result. `ASC` = smallest to largest (the default), `DESC` = largest to smallest.

```sql
SELECT * FROM products ORDER BY price;              -- ASC (small → large) is the default
SELECT * FROM products ORDER BY price DESC;         -- large → small
SELECT * FROM products ORDER BY price DESC, id ASC; -- secondary order when prices are equal
SELECT name, price * quantity AS stock_value FROM products ORDER BY stock_value DESC; -- sort by alias
```

- The second column (`id ASC`) is only used for rows whose first column is equal. For example if two products both cost 20000, the one with the smaller id comes first.
- Without `ORDER BY`, the order of results is **not guaranteed**, even though it often looks sorted by id. Don't rely on that order.
- With `ASC`, `NULL` values come first. With `DESC`, they come last.

## `LIMIT` and `OFFSET`

`LIMIT` caps how many rows are returned. `OFFSET` skips a number of rows first. Together they are used for **pagination**, splitting results into pages.

```sql
SELECT * FROM payments ORDER BY amount DESC LIMIT 3;          -- top 3

SELECT * FROM payments ORDER BY id LIMIT 3 OFFSET 3;          -- skip 3, take 3
SELECT * FROM payments ORDER BY id LIMIT 3, 3;                -- same: LIMIT offset, count
```

Pagination formula: `LIMIT size OFFSET (page - 1) * size`. Example with 10 rows per page:

| Page | Query | Rows returned |
| --- | --- | --- |
| 1 | `LIMIT 10 OFFSET 0` | 1–10 |
| 2 | `LIMIT 10 OFFSET 10` | 11–20 |
| 3 | `LIMIT 10 OFFSET 20` | 21–30 |

Always use `ORDER BY` on a unique column (such as `id`). If the order is not fixed, rows can show up twice or be skipped on the next page. For large tables, see *keyset pagination* in chapter 16.

## `DISTINCT`

`DISTINCT` removes duplicate rows from the result, so each row appears only once.

```sql
SELECT DISTINCT price FROM products ORDER BY price; -- list of prices without duplicates
SELECT DISTINCT category_id, price FROM products; -- unique per COMBINATION of columns
SELECT COUNT(DISTINCT customer_id) FROM payments; -- number of unique customers
```

`DISTINCT` applies to the **whole result row**, not just the first column. With `SELECT DISTINCT category_id, price`, a row counts as a duplicate only if both `category_id` **and** `price` are the same.

`SELECT DISTINCT * ...` is almost never useful, because every row is already unique thanks to its primary key.

`COUNT(DISTINCT column)` means "remove the duplicates first, then count". A full example with tables is in the Aggregates, Group By & Having chapter.

## Writing order vs execution order

This section explains why an alias sometimes works and sometimes doesn't.

A query is written in this order:

```sql
-- the order in which you write the parts of a query
SELECT ... FROM ... JOIN ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT ...
```

But MySQL processes it (logically) in this order:

```anim
{
  "title": "The order MySQL processes a query (logically)",
  "layout": "flow",
  "nodes": [
    {"id": "from", "label": "FROM / JOIN"},
    {"id": "where", "label": "WHERE"},
    {"id": "group", "label": "GROUP BY"},
    {"id": "having", "label": "HAVING"},
    {"id": "select", "label": "SELECT"},
    {"id": "distinct", "label": "DISTINCT"},
    {"id": "order", "label": "ORDER BY"},
    {"id": "limit", "label": "LIMIT"}
  ],
  "edges": [
    {"from": "from", "to": "where"},
    {"from": "where", "to": "group"},
    {"from": "group", "to": "having"},
    {"from": "having", "to": "select"},
    {"from": "select", "to": "distinct"},
    {"from": "distinct", "to": "order"},
    {"from": "order", "to": "limit"}
  ],
  "steps": [
    {"nodes": ["from"], "text": "`FROM` / `JOIN` runs first: get the ingredients."},
    {"nodes": ["where"], "edges": ["from>where"], "token": {"edge": "from>where", "label": "rows"}, "text": "`WHERE`: throw away the rotten ones; aliases from `SELECT` do not exist yet here."},
    {"nodes": ["group"], "edges": ["where>group"], "token": {"edge": "where>group", "label": "rows"}, "text": "`GROUP BY`: group them."},
    {"nodes": ["having"], "edges": ["group>having"], "token": {"edge": "group>having", "label": "groups"}, "text": "Then `HAVING`, after `GROUP BY`."},
    {"nodes": ["select"], "edges": ["having>select"], "token": {"edge": "having>select", "label": "groups"}, "text": "`SELECT`: only now is it served and labelled; aliases are created here."},
    {"nodes": ["distinct"], "edges": ["select>distinct"], "token": {"edge": "select>distinct", "label": "result"}, "text": "`DISTINCT` runs after `SELECT`."},
    {"nodes": ["order"], "edges": ["distinct>order"], "token": {"edge": "distinct>order", "label": "result"}, "text": "`ORDER BY`: arrange them; aliases from `SELECT` can be used here."},
    {"nodes": ["limit"], "edges": ["order>limit"], "token": {"edge": "order>limit", "label": "result"}, "text": "`LIMIT`: take part of them."}
  ]
}
```

Think of cooking: first get the ingredients (`FROM`), throw away the bad ones (`WHERE`), group them (`GROUP BY`), then plate and label them (`SELECT`), arrange them (`ORDER BY`), and serve only some (`LIMIT`).

That is why an alias from `SELECT` **cannot** be used in `WHERE` (when `WHERE` runs, the alias has not been created yet), but can be used in `ORDER BY`. MySQL also allows aliases in `HAVING`.
