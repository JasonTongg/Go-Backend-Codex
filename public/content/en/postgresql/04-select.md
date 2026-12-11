The basics of `SELECT` in PostgreSQL are the same as in MySQL. This chapter only covers what is different:

- text comparison is **case-sensitive** (`'Mouse'` is not equal to `'mouse'`)
- `ILIKE` and regex for searching text
- `DISTINCT ON` for taking one row per group
- `NULLS FIRST/LAST` for choosing where NULLs go when sorting
- how to write `LIMIT`

## Choosing columns and aliases

An **alias** is another name for a column or table in the query result.

```sql
-- show columns under other names (aliases) in the result
SELECT id, name AS product_name, price AS "Selling Price" FROM products;
SELECT p.id, p.name FROM products p WHERE p.id = 1;  -- p is a short alias for products
```

**Gotcha:** if an alias has spaces or capital letters, use **double** quotes (`"Harga Jual"`), not single quotes. The reason is that an alias is a name (identifier), and in PostgreSQL names use double quotes. `AS 'Harga'` is an error in PostgreSQL, even though MySQL allows it.

## `WHERE`

Comparison operators, `AND`/`OR`, `BETWEEN`, `IN`, and `IS NULL` are the same as in MySQL. PostgreSQL adds a few:

| Operator | Example | Meaning |
| --- | --- | --- |
| `<>` / `!=` | `status <> 'CANCELLED'` | not equal (same as MySQL) |
| `= ANY(array)` | `id = ANY(ARRAY[1,2,3])` | like `IN`, but takes an array. Handy from application code, since you send one parameter holding the list |
| `<> ALL(array)` | `status <> ALL(ARRAY['a','b'])` | like `NOT IN` |
| `IS DISTINCT FROM` | `a IS DISTINCT FROM b` | "different", and still correct when NULL is involved |
| `IS NOT DISTINCT FROM` | `a IS NOT DISTINCT FROM b` | "equal", and still correct when NULL is involved (in MySQL: `<=>`) |
| `IS TRUE`, `IS FALSE` | `is_active IS TRUE` | for booleans |

Examples of the items in the table above:

```sql
SELECT * FROM orders WHERE status <> 'CANCELLED';         -- all except cancelled
SELECT * FROM orders WHERE status != 'CANCELLED';         -- the same thing
SELECT * FROM products WHERE id = ANY(ARRAY[1,2,3]);      -- id 1, 2, or 3
SELECT * FROM orders WHERE status <> ALL(ARRAY['CANCELLED','PENDING']);  -- NOT IN
-- categories other than Makanan, rows with a NULL category included
SELECT * FROM products WHERE category IS DISTINCT FROM 'Makanan';
-- $1 from the app may be NULL: NULL then matches a NULL category
SELECT * FROM products WHERE category IS NOT DISTINCT FROM $1;
SELECT * FROM products WHERE is_active IS TRUE;    -- active ones only
SELECT * FROM products WHERE is_active IS FALSE;   -- inactive ones only
```

Why do you need `IS DISTINCT FROM`? Because `NULL <> 5` is not `true`, it is NULL (unknown), so the row is left out. `NULL IS DISTINCT FROM 5` is `true`.

A boolean column can be used directly as a condition: `WHERE is_active` (active ones) and `WHERE NOT is_active` (inactive ones).

## Strings are case-sensitive

- **In MySQL**, `'Mouse' = 'mouse'` is usually `true`, because the default collation ignores case.
- **In PostgreSQL**, it is `false`. Uppercase and lowercase are treated as different.

```sql
SELECT * FROM products WHERE name = 'mouse';          -- does NOT match 'Mouse'
SELECT * FROM products WHERE lower(name) = 'mouse';   -- matches
SELECT * FROM products WHERE name ILIKE 'mouse';      -- matches
```

To ignore case, there are two ways: turn both sides into lowercase with `lower()`, or use `ILIKE`.

### Email or username that is unique regardless of case

The problem: a user signs up with `budi@gmail.com`, then another user signs up with `Budi@Gmail.com`. In PostgreSQL those two texts are different, so a normal `UNIQUE` lets both in. The fix is a unique index on the lowercase version:

```sql
-- make emails unique regardless of upper/lower case
CREATE UNIQUE INDEX uq_users_email_lower ON users (lower(email));
SELECT * FROM users WHERE lower(email) = lower('Budi@Gmail.com');  -- uses the index above
```

This index rejects the same email even when the capital letters differ. Queries that use `lower(email)` can also use this index, so they are fast.

Another option: use the `citext` type from the `citext` extension, which ignores case automatically.

## `LIKE`, `ILIKE`, and regex

This section is about searching text by a pattern. `ILIKE` is a `LIKE` that ignores case. **Regex** (regular expression) is a more flexible way to write patterns, such as "starts with Mie" or "contains ayam or bakso".

| Pattern | Meaning |
| --- | --- |
| `name LIKE 'Mouse%'` | starts with "Mouse" (**case-sensitive**) |
| `name ILIKE '%mouse%'` | contains "mouse", **ignoring** case |
| `name NOT ILIKE '%bakso%'` | does not contain "bakso" |
| `name ~ '^Mie'` | regex, case-sensitive (`^` means "starts with") |
| `name ~* 'ayam|bakso'` | regex, ignoring case (`|` means "or") |
| `name !~* 'bakso'` | does not match the regex |
| `name SIMILAR TO '(Mie|Nasi)%'` | a mix of LIKE + regex (rarely used) |

Examples of the patterns in the table above:

```sql
SELECT * FROM products WHERE name LIKE 'Mouse%';        -- starts with "Mouse"
SELECT * FROM products WHERE name ILIKE '%mouse%';      -- has "mouse", any case
SELECT * FROM products WHERE name NOT ILIKE '%bakso%';  -- no "bakso"
SELECT * FROM products WHERE name ~ '^Mie';             -- regex: starts with "Mie"
SELECT * FROM products WHERE name ~* 'ayam|bakso';      -- has "ayam" or "bakso"
SELECT * FROM products WHERE name !~* 'bakso';          -- regex: no "bakso"
SELECT * FROM products WHERE name SIMILAR TO '(Mie|Nasi)%';  -- starts Mie/Nasi
```

**In short:** `~` = matches the regex, add `*` = ignore case, add `!` in front = does not match.

`LIKE '%word%'` and `ILIKE '%word%'` searches can be sped up with a trigram index (the `pg_trgm` extension, covered in chapter 7). In MySQL, a search with `%` at the front cannot be helped by a normal index.

## `NULL`

Same as MySQL: use `IS NULL` / `IS NOT NULL`. Do not use `= NULL`, because the result is always NULL (not `true`), so no row matches.

To compare two columns that might hold NULL, use `IS [NOT] DISTINCT FROM` (see the table in the `WHERE` section).

## `ORDER BY`

Sorts the result. The syntax is the same as in MySQL, plus you can choose where NULLs go:

```sql
SELECT * FROM products ORDER BY price DESC, id;        -- sort by price high to low, then by id
SELECT * FROM products ORDER BY category NULLS FIRST;  -- put NULLs first
SELECT * FROM products ORDER BY category DESC NULLS LAST;  -- category Z to A, NULLs at the end
-- sort by the stock_value alias (price x stock), largest first
SELECT name, price * stock AS stock_value FROM products ORDER BY stock_value DESC;
-- ASC (the default) written out: NULLs go last automatically
SELECT * FROM products ORDER BY category ASC;
```

What often surprises people is **where NULLs end up**. PostgreSQL treats NULL as the **largest** value, the opposite of MySQL:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| NULL position with `ASC` | first | **last** (NULL is treated as the largest) |
| NULL position with `DESC` | last | **first** |
| How to control NULL position | the `ORDER BY col IS NULL` trick | `NULLS FIRST` / `NULLS LAST` |

**Gotcha:** `ORDER BY price DESC` in PostgreSQL puts products with no price (NULL) at the **very top**. If you don't want that, add `NULLS LAST`.

## `LIMIT`, `OFFSET`, `FETCH`

Limits the number of rows, for example for pagination (page 1, page 2, ...).

```sql
SELECT * FROM payments ORDER BY amount DESC LIMIT 3;  -- the 3 largest payments
SELECT * FROM payments ORDER BY id LIMIT 3 OFFSET 3;  -- page 2: skip 3, take 3

-- page 2 written the SQL-standard way
SELECT * FROM payments ORDER BY id OFFSET 3 ROWS FETCH FIRST 3 ROWS ONLY;

-- top 3, plus any ties at 3rd place (PG 13+)
SELECT * FROM payments ORDER BY amount DESC FETCH FIRST 3 ROWS WITH TIES;
```

- `LIMIT 3`: take 3 rows.
- `LIMIT 3 OFFSET 3`: skip the first 3 rows, then take 3 (page 2).
- `OFFSET ... FETCH FIRST ... ROWS ONLY`: the same, written the SQL-standard way.
- `WITH TIES` (PG 13+): if some values tie with the last row, include them too. Example: top 3 payments, but positions 3 and 4 have the same amount, so the result has 4 rows.

**Gotcha:** MySQL's `LIMIT 3, 3` form is **not supported**. Always write `LIMIT n OFFSET m`.

## `DISTINCT` and `DISTINCT ON`

`DISTINCT` removes rows that are exactly the same, just like in MySQL:

```sql
SELECT DISTINCT category FROM products;  -- list categories without duplicates
SELECT COUNT(DISTINCT customer_id) FROM payments;  -- number of different customers who paid
```

`COUNT(DISTINCT column)` means "remove the duplicates first, then count". A full example with tables is in the Aggregate, FILTER & Group By chapter.

### `DISTINCT ON`: one row per group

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
- **Only one row per group.** For "the last 3 payments per customer", use `ROW_NUMBER()` (the Window Function chapter) or `LATERAL ... LIMIT 3` (the Relasi, Join, LATERAL & Array chapter).

MySQL has no `DISTINCT ON`. There, this case is written with `ROW_NUMBER()` + a subquery, so it is much longer. The GORM version is in the Tips & Trik Query chapter, trick 5.

## Integer division

This is a common source of bugs when moving from MySQL.

- **In MySQL**, `5 / 2` = `2.5000`.
- **In PostgreSQL**, `5 / 2` = **2**. When a whole number is divided by a whole number, the result is also a whole number, and the decimal part is thrown away.

```sql
SELECT 5 / 2;          -- 2   (integer divided by integer = integer, truncated toward zero: -5 / 2 = -2)
SELECT 5 / 2.0;        -- 2.5000000000000000
SELECT 5::numeric / 2; -- 2.5000000000000000
```

A classic bug: computing a percentage with `COUNT(*) / total * 100`. For example `30 / 120 * 100`. In PostgreSQL, `30 / 120` = 0, so the result is always 0.

**The fix:** convert (cast) one of the numbers to `numeric`, for example `5::numeric / 2`, or write `2.0` instead of `2`.

## Order of execution

The database does not run a query top to bottom as written. The real order is the same as in MySQL:

```text
FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT
```

The difference is in using aliases:

- **In MySQL**, an alias from `SELECT` may be used in `HAVING`.
- **In PostgreSQL**, an alias from `SELECT` **may not** be used in `HAVING` or in `WHERE`. Aliases are only allowed in `ORDER BY` (and in `GROUP BY` as an output column name).

The reason shows in the order above: `WHERE` and `HAVING` run **before** `SELECT`, so the alias does not exist yet.
