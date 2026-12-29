Reports are usually grouped per day or per month. This page covers how to build totals per month, reports with no missing dates even when some days have no transactions, and how to write date filters so the index is still used.

## 18. Totals per month

**The problem:** we want the total of successful payments per month during 2026, for example for a sales chart.

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 5000 | success | 2026-01-05 09:00:00 |
| 2 | 3000 | failed | 2026-01-20 14:00:00 |
| 3 | 2000 | success | 2026-03-02 10:00:00 |
| 4 | 5000 | success | 2026-03-10 08:00:00 |
| 5 | 2000 | failed | 2026-03-15 11:00:00 |
| 6 | 2000 | success | 2026-03-20 16:00:00 |
| 7 | 1000 | pending | 2026-03-31 10:00:00 |

`success` payments happened in January (5000) and March (2000, 5000, 2000). There are no payments at all in February.

**MySQL:**

```sql
-- total successful payments per month during 2026
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month,   -- month in the 2026-03 format
       SUM(amount) AS total
FROM payments
WHERE status = 'success'
  AND created_at >= '2026-01-01' AND created_at < '2027-01-01'   -- range on the raw column (trick 20)
GROUP BY month
ORDER BY month;
```

**PostgreSQL:**

```sql
-- total successful payments per month during 2026
SELECT date_trunc('month', created_at) AS month,   -- cut the date to the start of the month
       SUM(amount) AS total
FROM payments
WHERE status = 'success'
  AND created_at >= '2026-01-01' AND created_at < '2027-01-01'   -- range on the raw column (trick 20)
GROUP BY month
ORDER BY month;
```

**GORM (PostgreSQL):**

```go
// input: year = the report year (2026 for the SQL above)
start := time.Date(year, 1, 1, 0, 0, 0, 0, time.Local)
end := start.AddDate(1, 0, 0) // January 1 of the next year

// total successful payments per month in one year
var rows []MonthTotal
err := db.Model(&Payment{}).
	Select("date_trunc('month', created_at) AS month, SUM(amount) AS total").
	Where("status = ? AND created_at >= ? AND created_at < ?", PaymentSuccess, start, end). // PaymentSuccess = "success"
	Group("month").
	Order("month").
	Scan(&rows).Error
```

**Result:**

| month | total |
| --- | --- |
| 2026-01 | 5000 |
| 2026-03 | 9000 |

The `failed` payments (3000 and 2000) and the `pending` one (1000) are not counted.

**Trap:** February (`2026-02`) is missing from the result, although a chart should show it as 0. Months or days with no transactions **do not show up at all**, rather than showing up with 0. The reason is that `GROUP BY` only builds groups from rows that exist. If the report must be complete, use the approach in trick 19.

How the grouping works: every date is turned into "its month". `date_trunc('month', created_at)` **cuts** the date to the start of the month, so `2026-03-20 16:00:00` becomes `2026-03-01 00:00:00`. `DATE_FORMAT(created_at, '%Y-%m')` in MySQL turns it into the text `'2026-03'`. After that, every March payment has the same value, so they can be grouped with `GROUP BY`.

**Important for performance:** the date range filter is still written as `>=` and `<` on the raw column (`created_at`), so the index on `created_at` is used. Functions like `date_trunc` and `DATE_FORMAT` belong only in `SELECT` and `GROUP BY`. If you write `WHERE date_trunc('month', created_at) = '2026-03-01'` or `WHERE DATE_FORMAT(created_at, '%Y-%m') = '2026-03'`, a normal index is not used (the reason is in trick 20).

Difference between MySQL and PostgreSQL:

- MySQL uses `DATE_FORMAT`, which returns text like `2026-03`. PostgreSQL uses `date_trunc`, which returns the timestamp at the start of the month, for example `2026-01-01 00:00:00+07` when the session time zone is `Asia/Jakarta`. In GORM, this column goes into a `time.Time` field.
- For a `timestamptz` column (the type GORM creates for `time.Time` in PostgreSQL), `date_trunc` cuts the date according to the session time zone. So the month boundaries follow the time zone of the connection.
- If you want text like in MySQL, PostgreSQL has `to_char(created_at, 'YYYY-MM')`.

## 19. Reports without missing dates

**The problem:** we want a daily revenue report for March 2026. If there are no payments on March 2, a plain `GROUP BY` won't show March 2 at all, just like February in trick 18. The chart has a gap.

The fix: first build a list of **all** dates, then `LEFT JOIN` it to `payments`. Dates with no payments still show up with revenue 0.

**Data:**

`payments`

| id | amount | status | created_at |
| --- | --- | --- | --- |
| 1 | 50000 | success | 2026-03-01 09:00:00 |
| 2 | 30000 | failed | 2026-03-01 10:00:00 |
| 3 | 30000 | success | 2026-03-03 08:00:00 |
| 4 | 50000 | success | 2026-03-03 11:00:00 |
| 5 | 30000 | success | 2026-03-04 15:00:00 |
| 6 | 20000 | pending | 2026-03-04 16:00:00 |

**MySQL:**

```sql
-- 1) a series of dates from March 1 to March 31
WITH RECURSIVE dates AS (
    SELECT DATE('2026-03-01') AS d                                -- starting point: March 1
    UNION ALL
    SELECT d + INTERVAL 1 DAY FROM dates WHERE d < '2026-03-31'   -- add 1 day until March 31
)
-- 2) revenue per date, 0 if there was no successful payment that day
SELECT dates.d AS day, COALESCE(SUM(p.amount), 0) AS revenue
FROM dates
LEFT JOIN payments p
       ON p.created_at >= dates.d AND p.created_at < dates.d + INTERVAL 1 DAY   -- payments on that date
      AND p.status = 'success'
GROUP BY dates.d
ORDER BY dates.d;
```

**PostgreSQL:**

```sql
-- daily revenue for March 2026, dates without payments still appear
SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-31'::date, INTERVAL '1 day') d   -- days 1 to 31
LEFT JOIN payments p
       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day'   -- payments on that date
      AND p.status = 'success'
GROUP BY d
ORDER BY d;
```

**GORM (PostgreSQL):**

```go
// input: from, to = first and last date, format "2006-01-02" ("2026-03-01" and "2026-03-31" for the SQL above)

// daily revenue from from to to; dates without payments still appear
var days []DayRevenue
err := db.Raw(`SELECT d::date AS day, COALESCE(SUM(p.amount), 0) AS revenue
	FROM generate_series(?::date, ?::date, INTERVAL '1 day') d
	LEFT JOIN payments p
	       ON p.created_at >= d AND p.created_at < d + INTERVAL '1 day'
	      AND p.status = ?
	GROUP BY d
	ORDER BY d`, from, to, PaymentSuccess).Scan(&days).Error // PaymentSuccess = "success"
```

GORM has no method for `generate_series`, so the query is written with `Raw`. The start date, end date, and status are still passed with `?`.

**Result:** 31 rows, one per date (cut in the middle):

| day | revenue |
| --- | --- |
| 2026-03-01 | 50000 |
| 2026-03-02 | 0 |
| 2026-03-03 | 80000 |
| 2026-03-04 | 30000 |
| 2026-03-05 | 0 |
| … | … |
| 2026-03-31 | 0 |

March 2 and 5 still show up, with 0. March 1 is only 50000, because the 30000 payment `failed`. March 4 is only 30000, because the 20000 payment is still `pending`.

How it works:

1. The list of dates is the left table. It has 31 rows, from March 1 to March 31.
2. `LEFT JOIN` keeps every date. A date with no matching payment is still there, with `p.amount` set to `NULL`.
3. `SUM` over only `NULL` values is `NULL`, and `COALESCE(..., 0)` turns it into 0.

```anim
{
  "title": "Why a date with no payments still shows 0",
  "layout": "flow",
  "nodes": [
    {"id": "dates", "label": "31 dates", "sub": "left table"},
    {"id": "lj", "label": "LEFT JOIN", "sub": "`payments`"},
    {"id": "sum", "label": "`SUM`"},
    {"id": "co", "label": "`COALESCE(..., 0)`"},
    {"id": "out", "label": "result"}
  ],
  "edges": [
    {"from": "dates", "to": "lj"},
    {"from": "lj", "to": "sum"},
    {"from": "sum", "to": "co"},
    {"from": "co", "to": "out"}
  ],
  "steps": [
    {"nodes": ["dates"], "text": "The list of dates is the left table: 31 rows, from March 1 to 31."},
    {"nodes": ["lj"], "edges": ["dates>lj"], "token": {"edge": "dates>lj", "label": "March 2"}, "text": "`LEFT JOIN` keeps every date; March 2 has no matching payment, so `p.amount` is `NULL`."},
    {"nodes": ["sum"], "edges": ["lj>sum"], "token": {"edge": "lj>sum", "label": "NULL"}, "text": "`SUM` over only `NULL` values is `NULL`."},
    {"nodes": ["co"], "edges": ["sum>co"], "token": {"edge": "sum>co", "label": "NULL"}, "text": "`COALESCE(..., 0)` turns it into 0."},
    {"nodes": ["out"], "edges": ["co>out"], "token": {"edge": "co>out", "label": "0"}, "text": "March 2 still shows up with 0, so the report has no gaps."}
  ]
}
```

Two small but important details:

- The `p.status = 'success'` filter goes in `ON`, not in `WHERE`. In `WHERE`, dates without payments (where `p.status` is `NULL`) are thrown away too, and the report has gaps again (see trick 2).
- The join condition uses the range `p.created_at >= d AND p.created_at < d + 1 day`, not `DATE(p.created_at) = d`. With a range, the index on `created_at` can still be used (trick 20).

In MySQL, `WITH RECURSIVE` builds the list of dates step by step: it starts at March 1, then each round adds one day until March 31. How recursive CTEs work is explained in the [MySQL Subquery, Union & CTE chapter](#mysql--subquery-union-cte). One month needs only about 31 rounds, far below the `cte_max_recursion_depth` limit (1000 by default). If the series is longer than 1000 days, raise the limit first, for example `SET SESSION cte_max_recursion_depth = 5000;`.

For a monthly report like trick 18, the approach is the same. The series is built per month (`INTERVAL 1 MONTH` in MySQL, `INTERVAL '1 month'` in PostgreSQL), and the join condition becomes a one-month range. February then shows up with a total of 0.

Difference between MySQL and PostgreSQL:

- MySQL has no `generate_series`, so the list of dates is built with `WITH RECURSIVE`. PostgreSQL can also use `WITH RECURSIVE`, but `generate_series` is much shorter.
- `generate_series` with date inputs returns timestamps (`timestamptz`), not `date`. That is why the query writes `d::date`, so only the date is shown.
- Intervals are written differently: `INTERVAL 1 DAY` in MySQL, `INTERVAL '1 day'` in PostgreSQL.

## 20. Date filters that still use the index

**The problem:** we want every payment in March 2026 (or every payment on one date). There are several ways to write a date filter. They return the same rows but run at different speeds, and one common way actually misses data.

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 1 | 2026-01-05 09:00:00 |
| 2 | 2026-01-20 14:00:00 |
| 3 | 2026-03-02 10:00:00 |
| 4 | 2026-03-10 08:00:00 |
| 5 | 2026-03-15 11:00:00 |
| 6 | 2026-03-20 16:00:00 |
| 7 | 2026-03-31 10:00:00 |

The March payments are id 3 to 7. Id 7 happened on March 31 at 10:00.

**MySQL:**

```sql
-- slow: the column is wrapped in a function, the created_at index is not used
SELECT * FROM payments WHERE DATE(created_at) = '2026-03-02';                     -- payments on March 2
SELECT * FROM payments WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 3;   -- payments in March

-- fast: half-open range, the column is left as it is
SELECT * FROM payments WHERE created_at >= '2026-03-02' AND created_at < '2026-03-03';   -- March 2
SELECT * FROM payments WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01';   -- March

-- WRONG: id 7 (March 31 at 10:00) is missed
SELECT * FROM payments WHERE created_at BETWEEN '2026-03-01' AND '2026-03-31';
```

**PostgreSQL:**

```sql
-- slow: the column is wrapped in a function or cast, the created_at index is not used
SELECT * FROM payments WHERE created_at::date = '2026-03-02';                                          -- payments on March 2
SELECT * FROM payments WHERE EXTRACT(YEAR FROM created_at) = 2026 AND EXTRACT(MONTH FROM created_at) = 3;   -- payments in March

-- fast: half-open range, the column is left as it is
SELECT * FROM payments WHERE created_at >= '2026-03-02' AND created_at < '2026-03-03';   -- March 2
SELECT * FROM payments WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01';   -- March

-- WRONG: id 7 (March 31 at 10:00) is missed
SELECT * FROM payments WHERE created_at BETWEEN '2026-03-01' AND '2026-03-31';
```

**GORM (PostgreSQL):**

```go
// input: year, month = the month to fetch (2026 and time.March for the fast "March" SQL above)

// every payment in one month
// slow (a function on the column, the created_at index is not used):
//   db.Where("EXTRACT(YEAR FROM created_at) = ? AND EXTRACT(MONTH FROM created_at) = ?", year, int(month))

// fast: compute the date bounds in Go and leave the column as it is
start := time.Date(year, month, 1, 0, 0, 0, 0, time.Local)
end := start.AddDate(0, 1, 0) // the 1st of the next month
var payments []Payment
err := db.Where("created_at >= ? AND created_at < ?", start, end).Find(&payments).Error
```

`AddDate(0, 1, 0)` adds one month, so you do not have to think about whether the month has 28, 30, or 31 days. December is also fine: `AddDate` from December 1, 2026 gives January 1, 2027.

**Result** (the March query, other columns not shown):

| id | created_at |
| --- | --- |
| 3 | 2026-03-02 10:00:00 |
| 4 | 2026-03-10 08:00:00 |
| 5 | 2026-03-15 11:00:00 |
| 6 | 2026-03-20 16:00:00 |
| 7 | 2026-03-31 10:00:00 |

The slow and fast ways return the same rows: ids 3 to 7 for March, and only id 3 for March 2. Only the speed differs. But `BETWEEN '2026-03-01' AND '2026-03-31'` returns only ids 3, 4, 5, 6. Id 7 is **missed**.

**Why is the slow way slow?** The index on `created_at` stores the `created_at` values in sorted order. Think of a phone book sorted by full name. Finding "names that start with Budi" is easy: you open the B section. But finding "names whose third letter is d" gets no help from that order, so you have to read every page. `YEAR(created_at)` is the same: the index does not store the result of `YEAR(...)`, so the database has to compute the function for every row and check them one by one.

**The fix:** use a **half-open range**, meaning `>=` the start date and `<` the day after the end. The column is left as it is, so the database can jump straight to `2026-03-01` in the index and stop before `2026-04-01`. You also don't need to write `23:59:59` or think about how many days the month has.

**Avoid** `BETWEEN '2026-03-01' AND '2026-03-31'` for columns that hold a date and a time (`DATETIME`/`TIMESTAMP` in MySQL, `timestamp`/`timestamptz` in PostgreSQL). The upper bound is read as `2026-03-31 00:00:00`, so transactions on the 31st after 00:00 (for example at 10 a.m.) are missed.

Difference between MySQL and PostgreSQL:

- PostgreSQL has no `DATE()`, `YEAR()`, or `MONTH()` functions. The replacements are the cast `created_at::date` and `EXTRACT(YEAR FROM created_at)`. Both are just as slow, for the same reason: the column is wrapped.
- The fast form (half-open range) and the `BETWEEN` trap are exactly the same in both databases.
