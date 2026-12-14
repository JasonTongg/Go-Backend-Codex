MySQL has many **built-in functions**, functions that are already there and ready to use in a query. Some work on text, numbers, and dates. Others pick a value based on a condition ("if this, then that, otherwise something else"), such as `CASE`, `IF`, and `COALESCE`.

Functions run **per row**. For example `UPPER(name)` in `SELECT` turns the name in every row into uppercase.

## String functions

String functions work on text: joining, cutting, replacing, and measuring its length.

| Function | Example | Result |
| --- | --- | --- |
| `CONCAT(a, b, ...)` | `CONCAT('Customer #', 1, ': ', 'Alice')` | `Customer #1: Alice` |
| `CONCAT_WS(sep, a, b)` | `CONCAT_WS(' ', 'Joko', NULL, 'Morro')` | `Joko Morro` (skips `NULL`) |
| `UPPER(s)` / `LOWER(s)` | `UPPER('tech')` | `TECH` |
| `LENGTH(s)` | `LENGTH('é')` | `2` (**bytes**) |
| `CHAR_LENGTH(s)` | `CHAR_LENGTH('é')` | `1` (**characters**) |
| `TRIM(s)`, `LTRIM`, `RTRIM` | `TRIM('  08 ')` | `08` |
| `SUBSTRING(s, pos, len)` | `SUBSTRING('alice@x.com', 1, 5)` | `alice` (positions start at 1, not 0) |
| `LEFT(s, n)` / `RIGHT(s, n)` | `RIGHT('4111222233334444', 4)` | `4444` |
| `SUBSTRING_INDEX(s, delim, n)` | `SUBSTRING_INDEX('alice@x.com', '@', -1)` | `x.com` |
| `REPLACE(s, from, to)` | `REPLACE('08-123', '-', '')` | `08123` |
| `LOCATE(sub, s)` | `LOCATE('@', 'a@b.com')` | `2` |
| `LPAD(s, n, pad)` | `LPAD(7, 4, '0')` | `0007` |
| `GROUP_CONCAT(...)` | see chapter 6 | joins many rows into one string |

A quick word on the ones that often confuse people:

- `CONCAT_WS`: WS = "with separator". The first argument is the separator placed between the other values.
- `SUBSTRING_INDEX(s, '@', -1)`: cut the text at the `@` sign. A positive number takes the part **before** it, a negative number takes the part **after** it.
- `LPAD(7, 4, '0')`: add `'0'` on the left until the length is 4.

**Gotchas and tips:**

- `CONCAT` returns `NULL` if any argument is `NULL`. For example `CONCAT('Hello ', NULL)` gives `NULL`, not `'Hello '`. Use `CONCAT_WS`, or wrap the values in `COALESCE`.
- `LENGTH` counts **bytes**, `CHAR_LENGTH` counts **letters**. Letters like `é` or emoji take more than 1 byte. To check the length of user input (which can contain non-Latin letters or emoji), use `CHAR_LENGTH`, not `LENGTH`.

Two examples of string functions in real queries:

```sql
-- get the email domain
SELECT email, SUBSTRING_INDEX(email, '@', -1) AS domain FROM customers;

-- mask a phone number: 0811****1111
SELECT CONCAT(LEFT(phone, 4), '****', RIGHT(phone, 4)) FROM customers;
```

Examples of the other string functions in the table above:

```sql
-- join with a space separator, NULL is skipped: 'Joko Morro'
SELECT CONCAT_WS(' ', 'Joko', NULL, 'Morro');

-- normalize case: email in lowercase, product name in uppercase
SELECT LOWER(email) FROM customers;
SELECT UPPER(name) FROM products;

-- length in bytes vs in characters: 2 and 1
SELECT LENGTH('é'), CHAR_LENGTH('é');

-- strip spaces on both sides, left only, right only: '08', '08 ', '  08'
SELECT TRIM('  08 '), LTRIM('  08 '), RTRIM('  08 ');

-- remove the dash from a phone number: '08123'
SELECT REPLACE('08-123', '-', '');

-- position of '@' in the email (0 if not found)
SELECT email, LOCATE('@', email) FROM customers;

-- 4-digit sequence number: '0007'
SELECT LPAD(7, 4, '0');

-- all product names in one piece of text (covered in chapter 6)
SELECT GROUP_CONCAT(name SEPARATOR ', ') FROM products;
```

## Numeric functions

Numeric functions are for rounding, cutting off decimals, remainders, and the like.

| Function | Example | Result |
| --- | --- | --- |
| `ROUND(x, d)` | `ROUND(12.345, 2)` | `12.35` |
| `FLOOR(x)` / `CEIL(x)` | `CEIL(4.1)` | `5` |
| `TRUNCATE(x, d)` | `TRUNCATE(12.349, 2)` | `12.34` (cut off, no rounding) |
| `ABS(x)` | `ABS(-5)` | `5` |
| `a DIV b` | `17000 DIV 1000` | `17` |
| `a MOD b` / `a % b` | `10 MOD 3` | `1` |
| `GREATEST(...)` / `LEAST(...)` | `GREATEST(0, balance - 100)` | the largest value in the list |
| `RAND()` | `RAND()` | random number between 0 and 1 |

- `FLOOR` always rounds **down**, `CEIL` always rounds **up**, `ROUND` goes to the nearest.
- `GREATEST(0, balance - 100)` is handy so the result never goes below 0.
- `CEIL(total / size)` is the formula for the number of pages in pagination. For example 95 rows at 10 per page: `CEIL(95 / 10)` = `CEIL(9.5)` = 10 pages.

Examples of the numeric functions above:

```sql
SELECT ROUND(12.345, 2);       -- round to nearest: 12.35
SELECT FLOOR(4.1), CEIL(4.1);  -- down to 4, up to 5
SELECT TRUNCATE(12.349, 2);    -- cut off without rounding: 12.34

-- how far each price is from 15000, always positive
SELECT name, ABS(price - 15000) FROM products;

-- price in thousands and the rest: 17500 → 17 and 500
SELECT price DIV 1000 AS price_k, price MOD 1000 AS remainder FROM products;
SELECT 10 % 3;                 -- same as 10 MOD 3: 1

-- balance after taking 100, never below 0
SELECT GREATEST(0, balance - 100) FROM users;
-- how many can be bought: up to the stock, but at most 10
SELECT LEAST(quantity, 10) FROM products;

-- pick 3 random products (slow on big tables)
SELECT * FROM products ORDER BY RAND() LIMIT 3;
```

### What the second number in `ROUND(x, d)` means

The second number (`d`) is **how many digits after the decimal point** are kept. The digits after that are rounded to the nearest value. So `ROUND(AVG(price), 2)` means "compute the average price, then round it to 2 digits after the decimal point".

**Data:**

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Kopi | 10000 |
| 2 | Teh | 12500 |
| 3 | Roti | 15037 |

```sql
SELECT AVG(price)            AS average,      -- 37537 / 3
       ROUND(AVG(price), 2)  AS two_decimals, -- 2 digits after the decimal point
       ROUND(AVG(price))     AS no_decimals,  -- same as ROUND(x, 0)
       ROUND(AVG(price), -3) AS thousands     -- negative number: round to the left of the point
FROM products;
```

**Result:**

| average | two_decimals | no_decimals | thousands |
| --- | --- | --- | --- |
| 12512.3333 | 12512.33 | 12512 | 13000 |

- `d = 2`: two digits stay after the decimal point. `12512.3333` becomes `12512.33`, because the third digit (`3`) is less than 5, so it rounds down.
- `d = 0` or left out: no digits after the decimal point, rounded to the nearest whole number.
- A negative `d` rounds to the **left** of the decimal point: `-1` to tens, `-2` to hundreds, `-3` to thousands. `12512` becomes `13000`, because the hundreds digit (`5`) rounds up.
- If `d` is larger than the number of decimal digits there are, nothing changes. For example `ROUND(12.5, 3)` is still 12.5.

`TRUNCATE(x, d)` uses `d` the same way, except the remaining digits are dropped instead of rounded: `TRUNCATE(12512.3399, 2)` = `12512.33`.

## Date and time functions

Date functions are for getting the current time, taking parts of a date (year, month, day), calculating differences, and moving forward or back by some amount of time.

```sql
SELECT NOW();            -- current date + time, e.g. 2026-03-01 14:30:00
SELECT CURRENT_DATE();   -- today's date only (same as CURDATE())
SELECT CURRENT_TIME();   -- current time only, e.g. 14:30:00
SELECT UTC_TIMESTAMP();  -- current time in the UTC time zone

-- get the parts of the date (year, month, hour, ...) of each payment
SELECT YEAR(created_at), MONTH(created_at), DAY(created_at),
       HOUR(created_at), MINUTE(created_at), SECOND(created_at),
       DATE(created_at),          -- drop the time part
       DAYNAME(created_at),       -- 'Monday'
       WEEKDAY(created_at)        -- 0 = Monday
FROM payments;

-- user age in years (b minus a)
SELECT TIMESTAMPDIFF(YEAR, birth_date, CURDATE()) AS age FROM users;

-- move forward / back from now
SELECT DATE_ADD(NOW(), INTERVAL 7 DAY);    -- 7 days from now
SELECT DATE_SUB(NOW(), INTERVAL 1 MONTH);  -- a month ago
SELECT NOW() + INTERVAL 1 HOUR;            -- an hour from now (short form of DATE_ADD)
-- payments in the last 30 minutes
SELECT * FROM payments WHERE created_at >= NOW() - INTERVAL 30 MINUTE;

-- text to date: 2026-03-01
SELECT STR_TO_DATE('01/03/2026', '%d/%m/%Y');

-- date to epoch (seconds since 1970), then back to a date again
SELECT UNIX_TIMESTAMP(created_at) AS epoch,
       FROM_UNIXTIME(UNIX_TIMESTAMP(created_at)) AS back_to_date
FROM payments;

-- last day of that month: 2026-02-28
SELECT LAST_DAY('2026-02-10');
```

| Function | Example | Result |
| --- | --- | --- |
| `DATEDIFF(a, b)` | `DATEDIFF('2026-03-10', '2026-03-01')` | `9` (days, a − b) |
| `TIMESTAMPDIFF(unit, a, b)` | `TIMESTAMPDIFF(YEAR, birth_date, CURDATE())` | age in years |
| `DATE_ADD(d, INTERVAL n unit)` | `DATE_ADD(NOW(), INTERVAL 7 DAY)` | 7 days from now |
| `DATE_SUB(d, INTERVAL n unit)` | `DATE_SUB(NOW(), INTERVAL 1 MONTH)` | one month ago |
| `d + INTERVAL n unit` | `NOW() - INTERVAL 30 MINUTE` | 30 minutes ago |
| `DATE_FORMAT(d, fmt)` | `DATE_FORMAT(created_at, '%Y-%m')` | `2026-03` |
| `STR_TO_DATE(s, fmt)` | `STR_TO_DATE('01/03/2026', '%d/%m/%Y')` | `2026-03-01` |
| `UNIX_TIMESTAMP(d)` / `FROM_UNIXTIME(n)` | convert to/from epoch (seconds since 1 January 1970) | |
| `LAST_DAY(d)` | `LAST_DAY('2026-02-10')` | `2026-02-28` |

Watch the argument order: `DATEDIFF(a, b)` calculates **a minus b**, while `TIMESTAMPDIFF(unit, a, b)` calculates **b minus a**. That is why the age example puts `birth_date` first, then `CURDATE()`.

`DATE_FORMAT` turns a date into text in the format you choose. Common format codes: `%Y` 4-digit year, `%m` month 01–12, `%d` day of month, `%H` hour 00–23, `%i` minutes, `%s` seconds, `%M` month name, `%W` weekday name.

`STR_TO_DATE` does the opposite: it turns text into a date.

Date functions in report-style queries:

```sql
-- successful payments per month
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, SUM(amount) AS total
FROM payments
WHERE status = 'success'
GROUP BY month        -- one result row per month
ORDER BY month;

-- how many days since the payment was created
SELECT id, DATEDIFF(CURRENT_DATE, created_at) AS days_passed FROM payments;
```

## `CASE`

`CASE` is how you write "if ... then ..." in SQL. It is like `if / else if / else` in a programming language. It produces one value per row.

The **searched** form (the most flexible, any condition):

```sql
-- give each payment a size label (small/medium/large)
SELECT id, amount,
    CASE
        WHEN amount < 1000  THEN 'small'
        WHEN amount <= 2000 THEN 'medium'
        ELSE 'large'
    END AS size
FROM payments;
```

Example results: amount 500 → `small`, amount 1500 → `medium`, amount 5000 → `large`.

The **simple** form (compares one column with several values using `=`):

```sql
-- give each product a text label based on its category
SELECT id,
    CASE category
        WHEN 'Makanan' THEN 'Tasty'
        WHEN 'Minuman' THEN 'Fresh'
        ELSE 'Other'
    END AS label
FROM products;
```

Rules to remember:

- `WHEN` branches are checked in order from the top, and stop at the first match. That is why `amount <= 2000` is enough on the second line. There is no need for `amount >= 1000 AND amount <= 2000`, because anything below 1000 was already "taken" by the first line.
- Without `ELSE`, values that match no `WHEN` become `NULL`.
- The simple form cannot detect `NULL` (`CASE x WHEN NULL` never matches, because `x = NULL` is never true, see chapter 4). Use `CASE WHEN x IS NULL THEN ...`.
- `CASE` can be used in `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`, `UPDATE ... SET`, and inside aggregate functions (chapter 6).

A useful example: sorting in your own custom order instead of alphabetical order.

```sql
-- custom order: PENDING first, then PAID, then CANCELLED
SELECT * FROM orders
ORDER BY CASE status WHEN 'PENDING' THEN 1 WHEN 'PAID' THEN 2 ELSE 3 END, ordered_at DESC;

-- MySQL also has FIELD() for the same thing
SELECT * FROM orders ORDER BY FIELD(status, 'PENDING', 'PAID', 'CANCELLED');
```

## `IF`, `IFNULL`, `COALESCE`, `NULLIF`

These functions are short versions for common cases: pick one of two values, or replace `NULL` with something else.

```sql
SELECT IF(price <= 15000, 'Cheap', 'Expensive') FROM products;    -- price label: Cheap or Expensive

-- nested IF: cleaner when written with CASE
SELECT IF(price <= 15000, 'Cheap', IF(price <= 20000, 'Medium', 'Expensive')) FROM products;

SELECT IFNULL(description, 'no description') FROM products;    -- fallback text when it is NULL
SELECT COALESCE(phone, email, 'no contact') FROM customers;    -- the first contact that is not NULL
-- same, but a phone that is '' also counts as empty
SELECT COALESCE(NULLIF(phone, ''), email, 'no contact') FROM customers;
SELECT total / NULLIF(qty, 0) FROM report;                      -- avoids division by 0: the result is NULL
```

| Function | Result |
| --- | --- |
| `IF(cond, a, b)` | `a` if the condition is true, otherwise `b` (MySQL only) |
| `IFNULL(x, alt)` | `alt` if `x` is NULL (MySQL only) |
| `COALESCE(a, b, c, ...)` | the first argument that is not NULL (standard SQL, accepts many arguments) |
| `NULLIF(a, b)` | `NULL` if `a = b`, otherwise `a` |

Example `COALESCE(phone, email, 'no contact')`. `COALESCE` checks its arguments one by one **from left to right** and returns the first value that is not NULL. So the order of the arguments is the order of preference:

| Argument | What it is for |
| --- | --- |
| 1. `phone` | first choice: if it is there, it is shown |
| 2. `email` | fallback: used when `phone` is NULL |
| 3. `'no contact'` | last resort: used when both `phone` and `email` are NULL |

The result for each customer:

| phone | email | Result |
| --- | --- | --- |
| 0812-1111-2222 | budi@mail.com | 0812-1111-2222 (phone is there, email is not looked at) |
| NULL | ani@mail.com | ani@mail.com |
| NULL | NULL | no contact |

- You can pass any number of arguments, e.g. `COALESCE(phone, whatsapp, email, 'no contact')`.
- The last argument is usually a fixed value, so the result is never NULL. Without `'no contact'`, a customer whose phone and email are both NULL still gives NULL.
- An empty string `''` is **not** NULL. If phone is `''`, you get `''` (blank), not the email. To treat `''` as empty too, turn it into NULL first with `NULLIF(phone, '')`, as in the second line of the example above.

Example `NULLIF(qty, 0)`: dividing by 0 is not allowed. `NULLIF` turns 0 into `NULL`, so the division result is `NULL` instead of an error.

Use `COALESCE` if you want queries that also run on other databases such as PostgreSQL.

## Type conversion

Sometimes a value needs a different type, for example the text `'123'` as the number 123. That is what `CAST` and `CONVERT` are for.

```sql
SELECT CAST('123' AS UNSIGNED);          -- text '123' becomes the number 123
SELECT CAST(amount AS CHAR);             -- number becomes text
SELECT CAST('2026-03-01' AS DATE);       -- text becomes a date
SELECT CONVERT('123', SIGNED);           -- same as CAST: text becomes a number
```

MySQL also converts types automatically when needed (`'10' + 5` = `15`).

> **Gotcha:** don't rely on automatic conversion in a `WHERE` on an indexed column. For example `WHERE phone = 81111` (a number compared with a `VARCHAR` column) stops the index from being used, so the query is slow. Write it with the right type: `WHERE phone = '81111'`.
