Many PostgreSQL functions have the same names as in MySQL. But some of the most used ones turn out to be different:

- joining text uses `||`
- changing data types (casting) uses `::`
- working with dates uses `date_trunc`, `EXTRACT`, and `to_char`
- there is **no** `IF()` and no `IFNULL()`

The PostgreSQL-only features related to this chapter, namely `date_trunc`, are covered in chapter 16 (PostgreSQL-Only Features).

## Cast: `::`

To **cast** means to change a value from one type to another, for example the text `'123'` into the number `123`. In PostgreSQL, the short way is to write `::` followed by the type name.

```sql
SELECT '123'::INTEGER;            -- turn the text '123' into the number 123
SELECT '2026-03-01'::DATE;        -- turn text into a date
SELECT now()::DATE;               -- drop the time
SELECT price::TEXT FROM products;  -- turn the price number into text
SELECT CAST('123' AS INTEGER);    -- SQL standard, same thing
```

`::` and `CAST(... AS ...)` give the same result. `::` is just a shorter way to write it.

Why do you need casts more often in PostgreSQL?

- **In MySQL**, data types are often converted automatically. Numbers and text can be mixed freely.
- **In PostgreSQL**, type rules are much stricter. `WHERE id = '5'` is still accepted, because `'5'` there has no fixed type yet, so PostgreSQL adapts it. But joining a number with text, or comparing two different types, often needs an explicit cast (written by you).

### `::numeric`: what is numeric?

`numeric` is an **exact decimal number** type. The number is stored digit by digit, the way we write it, so `0.1` is really stored as `0.1`. `numeric` is **not** a float and **not** a double. It can also be written as `decimal`, and its MySQL equivalent is `DECIMAL`.

Float (`real`, 4 bytes) and double (`double precision`, 8 bytes) are **approximate** numbers (floating point). The computer stores them in binary, and many decimal numbers such as `0.1` cannot be stored exactly that way, so calculations can be slightly off.

```sql
SELECT 0.1::double precision + 0.2::double precision AS with_double,
       0.1::numeric + 0.2::numeric                   AS with_numeric,
       4 / 6                                         AS integer_division,
       round(4::numeric / 6 * 100, 2)                AS percent;
```

**Result:**

| with_double | with_numeric | integer_division | percent |
| --- | --- | --- | --- |
| 0.30000000000000004 | 0.3 | 0 | 66.67 |

- With double, `0.1 + 0.2` is not exactly `0.3`. With `numeric`, the result is exactly `0.3`.
- `4 / 6` gives `0`, because an integer divided by an integer is an integer (the decimals are dropped). Once one side is cast to `numeric`, the division becomes decimal.
- `round(x, 2)` with two arguments only exists for `numeric`. `round(double_value, 2)` is rejected with the error `function round(double precision, integer) does not exist`. That is why this chapter often puts `::numeric` before `round`.

A number written directly with a decimal point, for example `0.1`, is already `numeric` in PostgreSQL. So `SELECT 0.1 + 0.2` gives exactly `0.3`. The problem above only appears when the value comes from a column or a result of type `real`/`double precision`.

`numeric` can be written with limits:

- `numeric(12,2)`: at most 12 digits, 2 of them after the decimal point. Stored values are rounded to 2 decimals. Good for prices and money.
- `numeric` without numbers: no digit limit you need to worry about, the value is kept as it is. This is the form used in `::numeric`.

Which one to use: use `numeric` for money and any number that must be exact. Use `double precision` for numbers that are approximate anyway, such as sensor readings, coordinates, or scores. `numeric` is a little slower to compute, but for money even the tiniest difference is a problem.

**In MySQL:** the equivalent is `DECIMAL`, and the cast is written `CAST(x AS DECIMAL(10,2))`. Be careful: `CAST(x AS DECIMAL)` without numbers means `DECIMAL(10,0)` in MySQL, so the number is rounded to a whole number. In MySQL, `4 / 6` already gives a decimal (`0.6667`), so a cast like this is needed less often.

## String functions

Functions for working with text:

| Function | Example | Result |
| --- | --- | --- |
| `a \|\| b` | `'Customer #' \|\| 1 \|\| ': ' \|\| name` | `Customer #1: Alice` |
| `concat(a, b, ...)` | `concat('a', NULL, 'b')` | `ab` (NULL is ignored) |
| `concat_ws(sep, ...)` | `concat_ws(' ', first, middle, last)` | join with a separator |
| `upper`, `lower`, `initcap` | `initcap('joko morro')` | `Joko Morro` |
| `length(s)` / `char_length(s)` | `length('é')` | `1` (number of **characters**, unlike MySQL) |
| `octet_length(s)` | `octet_length('é')` | `2` (number of bytes) |
| `trim`, `ltrim`, `rtrim`, `btrim` | `trim('  08 ')` | `08` |
| `substring(s from 1 for 5)` / `substr(s, 1, 5)` | | take part of the text |
| `left(s, n)`, `right(s, n)` | `right('4111222233334444', 4)` | `4444` |
| `split_part(s, delim, n)` | `split_part('alice@x.com', '@', 2)` | `x.com` |
| `replace(s, a, b)` | | replace text a with b |
| `position(sub in s)` / `strpos(s, sub)` | `strpos('a@b.com', '@')` | `2` |
| `lpad(s, n, pad)` | `lpad('7', 4, '0')` | `0007` |
| `regexp_replace(s, pattern, replacement, 'g')` | `regexp_replace('08-12 3', '\D', '', 'g')` | `08123` |
| `string_agg(col, sep)` | chapter 6 | equivalent of `GROUP_CONCAT` |
| `format('%s: %s', a, b)` | | like `sprintf` |

Examples of the functions in the table above:

```sql
-- join text
SELECT concat('a', NULL, 'b');                    -- ab (NULL is ignored)
SELECT concat_ws(' ', 'Budi', NULL, 'Santoso');   -- Budi Santoso
-- upper/lower case
SELECT upper('mie ayam'), lower('MIE'), initcap('joko morro');  -- MIE AYAM, mie, Joko Morro
-- text length: characters vs bytes
SELECT length('é'), char_length('é'), octet_length('é');  -- 1, 1, 2
-- strip spaces (or other characters) from the edges
SELECT trim('  08 '), ltrim('  08 '), rtrim('  08 ');  -- '08', '08 ', '  08'
SELECT btrim('xx08xx', 'x');                      -- 08
-- take part of the text
SELECT substring('Mie Ayam Bakso' from 1 for 8);  -- Mie Ayam
SELECT substr('Mie Ayam Bakso', 5, 4);            -- Ayam
SELECT left('4111222233334444', 4), right('4111222233334444', 4);  -- 4111, 4444
SELECT split_part('alice@x.com', '@', 2);         -- x.com
-- find and replace
SELECT replace('Mie Ayam', 'Ayam', 'Bakso');      -- Mie Bakso
SELECT position('@' in 'a@b.com'), strpos('a@b.com', '@');  -- 2, 2
SELECT lpad('7', 4, '0');                         -- 0007
SELECT regexp_replace('08-12 3', '\D', '', 'g');  -- 08123
-- all product names as one text, separated by commas
SELECT string_agg(name, ', ') FROM products;
-- text with placeholders, e.g. 'Mie Ayam: 16000.00'
SELECT format('%s: %s', name, price) FROM products;
```

A few examples from the table explained:

- `split_part('alice@x.com', '@', 2)`: cut the text at every `@`, then take the 2nd piece.
- `regexp_replace(..., '\D', '', 'g')`: remove everything that is **not** a digit (`\D`). `'g'` means replace all of them, not just the first.

Three differences from MySQL to remember:

1. **`||` with NULL gives NULL.** `'a' || NULL` = NULL. If you want NULL ignored, use `concat()`.
2. **`||` means something else.** In MySQL, `||` is `OR` (logical "or"), except in certain modes. In PostgreSQL, `||` joins text.
3. **`length` counts characters.** In PostgreSQL, `length('é')` = 1. In MySQL, `LENGTH` counts bytes, so the result is 2.

## Number functions

| Function | Example | Notes |
| --- | --- | --- |
| `round(x, d)` | `round(12.345::numeric, 2)` | `round(double, d)` **does not exist**: cast to `numeric` first |
| `floor`, `ceil`, `trunc(x, d)`, `abs` | | round down, round up, cut decimals, absolute value |
| `div(a, b)` | `div(17000, 1000)` | `17` (whole-number division) |
| `a % b` / `mod(a, b)` | `10 % 3` | `1` (remainder) |
| `greatest`, `least` | `greatest(0, balance - 100)` | largest / smallest value in the list |
| `random()` | | a random number 0–1 |

**Gotcha:** `round(value, 2)` only works on the `numeric` type. If the value is `double precision` (a normal decimal number), cast it to `numeric` first. The `2` in `round(x, 2)` means two digits after the decimal point, the same as in MySQL. The full explanation with examples, including negative numbers, is in the [MySQL Built-in Functions chapter](#mysql--fungsi), section *What the second number in `ROUND(x, d)` means*.

```sql
SELECT round(AVG(price), 2) FROM products;                  -- AVG integer → numeric, safe
SELECT round((total::numeric / count) * 100, 2) FROM ...;   -- cast so it is not integer division

-- other number functions from the table above
SELECT floor(12.7), ceil(12.1), trunc(12.345, 2), abs(-5);  -- 12, 13, 12.34, 5
SELECT div(17000, 1000), mod(10, 3), 10 % 3;                 -- 17, 1, 1
SELECT greatest(0, balance - 100) FROM users;    -- balance minus 100, at least 0
SELECT least(price, 50000) FROM products;        -- the price, at most 50000
SELECT * FROM products ORDER BY random() LIMIT 3;  -- pick 3 random products
```

- The first line is safe, because `AVG` of an integer column is already `numeric`.
- The second line: `total` is cast to `numeric` so the division is not rounded down (remember, in PostgreSQL an integer divided by an integer gives an integer).

## Date and time

This section covers getting the current time, taking parts of a date (year, month, day), and doing math with dates.

```sql
SELECT now();                -- timestamptz: start of the transaction
SELECT CURRENT_DATE;         -- no parentheses
SELECT CURRENT_TIMESTAMP;    -- same as now()
SELECT clock_timestamp();    -- actual time when called (changes within a transaction)

-- pull date parts out of created_at
SELECT EXTRACT(YEAR FROM created_at),       -- year
       EXTRACT(MONTH FROM created_at),      -- month (1-12)
       EXTRACT(DOW FROM created_at),        -- day of the week, 0 = Sunday
       date_part('day', created_at),        -- day of the month (1-31)
       created_at::date                     -- date only, time dropped
FROM payments;

-- date math (the MySQL equivalents are in the table below)
SELECT now() + INTERVAL '7 days', now() - INTERVAL '30 minutes';  -- in 7 days, 30 min ago
SELECT date '2026-03-10' - date '2026-03-01';    -- 9 (number of days)
SELECT now() - created_at FROM payments;         -- the result is an interval
SELECT age(birth_date) FROM users;               -- e.g. 25 years 3 mons
-- text or epoch to a date, and a date to epoch
SELECT to_date('01/03/2026', 'DD/MM/YYYY');      -- 2026-03-01
SELECT to_timestamp(1772323200);                 -- 2026-03-01 00:00 UTC
SELECT EXTRACT(EPOCH FROM created_at) FROM payments;  -- seconds since 1970
-- end of month and a series of dates
SELECT (date_trunc('month', created_at) + INTERVAL '1 month - 1 day')::date FROM payments;
SELECT generate_series('2026-03-01'::date, '2026-03-07', '1 day');  -- 7 rows
```

The difference between `now()` and `clock_timestamp()`:

- `now()` (and `CURRENT_TIMESTAMP`) gives the time **when the transaction started**. Called many times in the same transaction, the result stays the same.
- `clock_timestamp()` gives the time **right now**, so it can change even within the same transaction.

`EXTRACT(... FROM ...)` takes one part of a date. For `DOW` (day of week), 0 = Sunday.

Equivalents in MySQL:

| Need | PostgreSQL | MySQL |
| --- | --- | --- |
| add time | `now() + INTERVAL '7 days'` | `DATE_ADD(NOW(), INTERVAL 7 DAY)` |
| subtract time | `now() - INTERVAL '30 minutes'` | `NOW() - INTERVAL 30 MINUTE` |
| difference in days (date) | `date '2026-03-10' - date '2026-03-01'` → `9` | `DATEDIFF(a, b)` |
| difference between timestamps | `a - b` → `interval` | `TIMESTAMPDIFF` |
| age | `age(birth_date)` → `25 years 3 mons` | `TIMESTAMPDIFF(YEAR, ...)` |
| start of month/day | `date_trunc('month', created_at)` | `DATE_FORMAT(x, '%Y-%m-01')` |
| format | `to_char(created_at, 'YYYY-MM')` | `DATE_FORMAT(x, '%Y-%m')` |
| turn text into a date (parse) | `to_date('01/03/2026', 'DD/MM/YYYY')`, `to_timestamp(...)` | `STR_TO_DATE` |
| epoch (seconds since 1970) | `EXTRACT(EPOCH FROM ts)`, `to_timestamp(1772323200)` | `UNIX_TIMESTAMP`, `FROM_UNIXTIME` |
| end of month | `(date_trunc('month', d) + INTERVAL '1 month - 1 day')::date` | `LAST_DAY` |
| series of dates | `generate_series('2026-03-01'::date, '2026-03-07', '1 day')` | `WITH RECURSIVE` |

What is nice in PostgreSQL: dates can be added and subtracted with normal operators (`+`, `-`). A date minus a date gives a number of days. A timestamp minus a timestamp gives an `interval` (a length of time).

Common `to_char` format codes:

| Code | Meaning | Example |
| --- | --- | --- |
| `YYYY` | year | 2026 |
| `MM` | month (number) | 03 |
| `DD` | day of month | 01 |
| `HH24` | hour (00–23) | 14 |
| `MI` | minute | 05 |
| `SS` | second | 09 |
| `Mon`, `Month` | month name (short, long) | Mar, March |
| `Day` | day name | Sunday |

Examples:

```sql
-- successful total per month
SELECT date_trunc('month', created_at) AS month, SUM(amount)  -- round down to the month
FROM payments
WHERE status = 'success'  -- only successful payments
GROUP BY 1          -- 1 = first column in SELECT
ORDER BY 1;         -- sort by month

-- how many days since creation
SELECT id, CURRENT_DATE - created_at::date AS days_passed FROM payments;

-- show a date as text using to_char format codes
SELECT to_char(created_at, 'YYYY-MM-DD HH24:MI:SS') FROM payments;  -- 2026-03-01 14:05:09
SELECT to_char(created_at, 'DD Mon YYYY') FROM payments;   -- 01 Mar 2026
-- day and month names (padded with spaces to 9 letters)
SELECT to_char(created_at, 'Day'), to_char(created_at, 'Month') FROM payments;
```

- `GROUP BY 1` and `ORDER BY 1` mean "group/sort by the first column in `SELECT`", so you don't have to write `date_trunc(...)` again.
- `CURRENT_DATE - created_at::date`: a date minus a date, giving a number of days.

**When to use `date_trunc`, when to use `to_char`:**

- `date_trunc` rounds the time down to the start of the month/day and the result is still a **timestamp** (e.g. `2026-03-01 00:00:00`). Good for grouping and sorting.
- `to_char` gives **text** (e.g. `'2026-03'`). Good for display.

## `CASE`, `COALESCE`, `NULLIF`

The basics are the same as in MySQL. Read it in [MySQL chapter 5, Built-in Functions & CASE](#mysql--fungsi), sections *`CASE`* and *`IF`, `IFNULL`, `COALESCE`, `NULLIF`*. `CASE`, `COALESCE`, and `NULLIF` are written exactly the same.

What is different in PostgreSQL:

- There is **no** `IF()`. Use `CASE WHEN cond THEN a ELSE b END`.
- There is **no** `IFNULL()`. Use `COALESCE(x, alt)`.
- There is **no** `FIELD()`. Use `array_position(ARRAY['a','b'], column)`. If not found, the result is NULL, not 0.
- Dividing by zero is an error in PostgreSQL. Use `total / NULLIF(count, 0)` so the result is NULL, not an error.
- Every possible result in `CASE` or `COALESCE` must have the same type. `COALESCE(price, 'tidak ada')` is an error, because it mixes a number with text. Write `COALESCE(price::text, 'tidak ada')`.

```sql
-- instead of IF()
SELECT id, CASE WHEN status = 'success' THEN 'paid' ELSE 'unpaid' END FROM payments;
-- instead of IFNULL()
SELECT name, COALESCE(category, '-') FROM products;
-- instead of FIELD(): Makanan first, then Minuman, the rest (NULL) last
SELECT * FROM products ORDER BY array_position(ARRAY['Makanan','Minuman'], category);
```

## Other useful functions

A few other functions that come in handy day to day:

```sql
SELECT gen_random_uuid();                       -- make a random UUID (v4)
SELECT md5('teks'), encode(sha256('teks'), 'hex');  -- hash text with MD5 and SHA-256
SELECT pg_typeof(price) FROM products LIMIT 1;  -- check the type of an expression
SELECT version();                               -- show the PostgreSQL version
```

- `gen_random_uuid()`: creates a random UUID (version 4).
- `md5`, `sha256`: create a hash of the text. `encode(..., 'hex')` turns the `sha256` result into hexadecimal text.
- `pg_typeof(...)`: check the data type of a value or column. Useful when you are confused about why a cast is needed.
- `version()`: see the PostgreSQL version.
