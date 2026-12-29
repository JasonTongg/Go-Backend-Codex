A correct query is not always a fast one. This page covers the right index for a query, indexes for foreign keys, pagination that stays fast on later pages, and how to check "exists or not" without counting every row.

## 21. A composite index must be on the filtered table

**The problem:** the query "successful payments of merchant 1 since January 1, 2026" runs often and is getting slow. We want to create a **composite index** (one index that holds several columns at once) to make this query fast.

**Data:**

`payments`

| id | merchant_id | status | created_at |
| --- | --- | --- | --- |
| 1 | 1 | success | 2025-12-30 10:00:00 |
| 2 | 1 | success | 2026-01-05 09:00:00 |
| 3 | 1 | failed | 2026-01-06 11:00:00 |
| 4 | 2 | success | 2026-01-07 08:00:00 |
| 5 | 1 | success | 2026-02-10 14:00:00 |

**MySQL:**

```sql
-- WRONG: the index is on the merchants table (id is already the primary key, and the search is on payments)
ALTER TABLE merchants ADD INDEX idx_x (id, status, created_at);

-- RIGHT: the index is on the filtered table; "=" columns first, the range column last
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);

-- check whether this query uses the new index
EXPLAIN
SELECT * FROM payments
WHERE merchant_id = 1 AND status = 'success' AND created_at >= '2026-01-01';
```

**PostgreSQL:**

```sql
-- WRONG: the index is on the merchants table (id is already the primary key, and the search is on payments)
CREATE INDEX idx_x ON merchants (id, status, created_at);

-- RIGHT: the index is on the filtered table; "=" columns first, the range column last
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);

-- check whether this query uses the new index
EXPLAIN
SELECT * FROM payments
WHERE merchant_id = 1 AND status = 'success' AND created_at >= '2026-01-01';
```

**GORM (PostgreSQL):**

```go
// the index is written in the struct tags; fields with the same index name are combined into one index
type Payment struct {
	ID         int64
	MerchantID int64  `gorm:"index:idx_payments_merchant_status_created,priority:1"`
	CustomerID *int64 // pointer because it can be NULL (guest without an account)
	Amount     int64
	Status     string    `gorm:"index:idx_payments_merchant_status_created,priority:2"`
	CreatedAt  time.Time `gorm:"index:idx_payments_merchant_status_created,priority:3"`
}

// create just this index (AutoMigrate also creates it if it is missing)
err := db.Migrator().CreateIndex(&Payment{}, "idx_payments_merchant_status_created")
// CREATE INDEX IF NOT EXISTS "idx_payments_merchant_status_created" ON "payments" ("merchant_id","status","created_at")

// the query that the index above helps
// input: merchantID, status, since (1, PaymentSuccess, and January 1, 2026 for the SQL above; PaymentSuccess = "success")
var payments []Payment
err = db.Where("merchant_id = ? AND status = ? AND created_at >= ?", merchantID, status, since).
	Find(&payments).Error
```

`priority` sets the column order in the index (1 = first column). In PostgreSQL, GORM creates a `string` field as a `text` column, and a `text` column can be indexed directly, so no `size` tag is needed.

**Result** (the `SELECT` query above, without `EXPLAIN`):

| id | merchant_id | status | created_at |
| --- | --- | --- | --- |
| 2 | 1 | success | 2026-01-05 09:00:00 |
| 5 | 1 | success | 2026-02-10 14:00:00 |

Id 1 is too old (2025), id 3 is `failed`, and id 4 belongs to merchant 2. The index does not change the result. It only speeds up how the database finds it.

**The index must be created on the table in the query's `FROM`/`WHERE`**, in this example `payments`, not `merchants`. An index on `merchants` does not help find rows in `payments`. The `merchants.id` column is also already the primary key, so it already has an index. In our model, `merchants` does not even have `status` and `created_at` columns, so the wrong statement fails right away. This mistake often happens because the task says "payment query per merchant", and the word "merchant" makes us open the wrong table.

**How a composite index works:** inside the index, rows are sorted first by `merchant_id`, then by `status` within the same merchant, then by `created_at`. It is like a phone book sorted by city, then by name. For `merchant_id = 1` and `status = 'success'`, all the rows sit next to each other and are already sorted by `created_at`. The database jumps straight to `2026-01-01` and reads until the end of that group.

```anim
{
  "title": "Searching with the index (merchant_id, status, created_at)",
  "layout": "flow",
  "nodes": [
    {"id": "m", "label": "`merchant_id = 1`"},
    {"id": "s", "label": "`status = 'success'`"},
    {"id": "c", "label": "`created_at`", "sub": "from 2026-01-01"},
    {"id": "r", "label": "result", "sub": "id 2, 5"}
  ],
  "edges": [
    {"from": "m", "to": "s"},
    {"from": "s", "to": "c"},
    {"from": "c", "to": "r"}
  ],
  "steps": [
    {"nodes": ["m"], "text": "Inside the index, rows are sorted first by `merchant_id`, like a phone book sorted by city."},
    {"nodes": ["s"], "edges": ["m>s"], "text": "Then by `status` within the same merchant, so all of merchant 1's `success` rows sit next to each other."},
    {"nodes": ["c"], "edges": ["s>c"], "token": {"edge": "s>c", "label": "jump"}, "text": "Those rows are already sorted by `created_at`, so the database jumps straight to `2026-01-01`."},
    {"nodes": ["r"], "edges": ["c>r"], "token": {"edge": "c>r", "label": "read"}, "text": "Then it reads to the end of that group: ids 2 and 5."}
  ]
}
```

**Column order:** columns compared with `=` go first, columns used with a range (`>=`, `<`) go last. If `created_at` goes first, the rows of merchant 1 are spread across the whole date range, and the database has to check more rows.

This index is also used by queries that filter only on `merchant_id`, or on `merchant_id` + `status`, because those columns are at the front. For a query that filters only on `status`, this index cannot be used efficiently.

**Reading `EXPLAIN`:** `EXPLAIN` shows the database's plan for running a query, without running it. On a table as small as this example, the database may still choose to read the whole table because that is faster. The benefit of an index shows on large tables.

Difference between MySQL and PostgreSQL:

- MySQL accepts both `ALTER TABLE ... ADD INDEX` and `CREATE INDEX`. PostgreSQL only has `CREATE INDEX`.
- `EXPLAIN` looks different. MySQL shows a table; look at the `key` column, which holds the name of the index used (or `NULL` if none). PostgreSQL shows the plan as indented lines of text; look for a line like `Index Scan using idx_payments_merchant_status_created` or `Bitmap Index Scan on idx_payments_merchant_status_created`. If you see `Seq Scan on payments`, the whole table is read. The details are in the [MySQL EXPLAIN chapter](#mysql--user-explain) and the [PostgreSQL EXPLAIN chapter](#postgresql--role-explain).
- In PostgreSQL, a plain `CREATE INDEX` blocks `INSERT`, `UPDATE`, and `DELETE` on that table until the index is built. For a large table that is in use, there is `CREATE INDEX CONCURRENTLY`, which does not block writes but takes longer and cannot run inside a transaction.

## 22. An index for every foreign key

**The problem:** a **foreign key** is a column that points to a row in another table, for example `payments.customer_id`, which points to `customers.id`. PostgreSQL does **not** automatically create an index for foreign key columns (MySQL/InnoDB does). Without an index, a `JOIN` on that column is slow. A `DELETE` on the parent table is slow too, because PostgreSQL has to search the whole child table for child rows. We want to find the foreign keys that have no index yet, then create one.

**Data:**

`payments` (existing foreign keys and indexes)

| column | foreign key to | index that starts with this column |
| --- | --- | --- |
| merchant_id | merchants.id | yes: `idx_payments_merchant_status_created` (trick 21) |
| customer_id | customers.id | not yet |

**MySQL:**

```sql
-- InnoDB creates an index automatically when the foreign key is created (if no index starts with that column yet)
ALTER TABLE payments
  ADD CONSTRAINT fk_payments_customer FOREIGN KEY (customer_id) REFERENCES customers (id);

-- list the indexes of payments: the index for customer_id is already there
SHOW INDEX FROM payments;
```

**PostgreSQL:**

```sql
-- 1) find FKs that have no index (simple version: the first FK column)
SELECT c.conrelid::regclass AS table_name, a.attname AS fk_column
FROM pg_constraint c
JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
WHERE c.contype = 'f'          -- only foreign key constraints
  AND NOT EXISTS (              -- with no index that starts with that column
      SELECT 1 FROM pg_index i
      WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1]
  );

-- 2) create an index for each FK in the result
CREATE INDEX idx_payments_customer_id ON payments (customer_id);
```

**GORM (PostgreSQL):**

```go
// an index tag on every foreign key field; GORM names the indexes idx_payments_merchant_id, idx_payments_customer_id
type Payment struct {
	ID         int64
	MerchantID int64  `gorm:"index"`
	CustomerID *int64 `gorm:"index"` // pointer because it can be NULL (guest without an account)
	Amount     int64
	Status     string
	CreatedAt  time.Time
}

// create just the customer_id index; the field name can also be used to point at its index
err := db.Migrator().CreateIndex(&Payment{}, "CustomerID")
// CREATE INDEX IF NOT EXISTS "idx_payments_customer_id" ON "payments" ("customer_id")
```

`AutoMigrate` creates a foreign key constraint when the relationship is written in the struct (for example a `Payments []Payment` field on `Merchant`), but it creates indexes only for fields with an `index` or `uniqueIndex` tag. So in PostgreSQL, a foreign key column stays without an index if the tag is missing. If the composite index from trick 21 already exists, the `index` tag on `MerchantID` is not needed, because that index already starts with `merchant_id`.

**Result** (the finder query in PostgreSQL, before the index is created):

| table_name | fk_column |
| --- | --- |
| payments | customer_id |

`merchant_id` does not appear, because an index that starts with that column already exists. After `CREATE INDEX idx_payments_customer_id` runs, the finder query returns no rows. In MySQL, `SHOW INDEX FROM payments` already lists an index for `customer_id` since the foreign key was created. Its name is usually the constraint name, `fk_payments_customer` in this example.

**Why does an index on a foreign key matter?**

- **JOINs and filters.** Queries like `JOIN payments p ON p.customer_id = c.id` or `WHERE customer_id = 5` find rows through this column. Without an index, the whole `payments` table is read.
- **DELETE on the parent table.** On `DELETE FROM customers WHERE id = 5`, the database has to check whether there are still payments with `customer_id = 5` (to reject the delete, or to delete them too with `ON DELETE CASCADE`). Without an index, this check reads the whole `payments` table for every deleted customer.

**How to read the finder query:**

- `pg_constraint` holds every constraint. `contype = 'f'` means foreign key.
- `conkey` is the list of column numbers in the foreign key. `conkey[1]` is the first column, because PostgreSQL arrays start at 1.
- `pg_attribute` is used to turn a column number into a column name.
- `pg_index.indkey` is the list of column numbers in an index. `indkey[0]` is the first column, because this type starts at 0.

This query is a simple version: it only checks the first column of each foreign key, and only checks whether that column is the first column of some index.

Difference between MySQL and PostgreSQL:

- MySQL/InnoDB needs an index on a foreign key column, so it creates one automatically if it is missing. PostgreSQL does not create it, so we have to remember.

## 23. Fast pagination for big tables (keyset)

**The problem:** we want to show the newest payments page by page. **Pagination** means splitting results into pages, for example 20 rows per page. The usual `LIMIT ... OFFSET ...` gets slower on later pages.

**Start with a small example.** The `payments` table has 7 rows. We show the newest first (`ORDER BY id DESC`), 3 rows per page.

`payments`

| id |
| --- |
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |
| 6 |
| 7 |

**The usual way, `OFFSET`:** page n means "skip (n - 1) × 3 rows, then take 3".

```sql
SELECT * FROM payments ORDER BY id DESC LIMIT 3 OFFSET 0;  -- page 1
SELECT * FROM payments ORDER BY id DESC LIMIT 3 OFFSET 3;  -- page 2
SELECT * FROM payments ORDER BY id DESC LIMIT 3 OFFSET 6;  -- page 3
```

**Keyset:** remember the last id already shown, then ask for the rows after it.

```sql
SELECT * FROM payments ORDER BY id DESC LIMIT 3;               -- page 1
SELECT * FROM payments WHERE id < 5 ORDER BY id DESC LIMIT 3;  -- page 2: 5 = last id on page 1
SELECT * FROM payments WHERE id < 2 ORDER BY id DESC LIMIT 3;  -- page 3: 2 = last id on page 2
```

**Result** (the same for both ways):

| page | id |
| --- | --- |
| 1 | 7, 6, 5 |
| 2 | 4, 3, 2 |
| 3 | 1 |

The pages are the same. The difference is how the database finds them:

1. **`OFFSET 6`**: the database reads 7, 6, 5, 4, 3, 2, throws all six away, and only then takes 1. The later the page, the more rows are read and thrown away. For page 5,001 with 20 rows per page, 100,000 rows are thrown away.
2. **`WHERE id < 2`**: the database uses an index (here the primary key `id`) to jump straight to id 2, then takes the rows after it. It is just as fast on page 1 as on page 5,001.

```anim
{
  "title": "Page 3: OFFSET 6 vs keyset",
  "layout": "flow",
  "nodes": [
    {"id": "st", "label": "start"},
    {"id": "p1", "label": "7, 6, 5"},
    {"id": "p2", "label": "4, 3, 2"},
    {"id": "p3", "label": "1"}
  ],
  "edges": [
    {"from": "st", "to": "p1"},
    {"from": "p1", "to": "p2"},
    {"from": "p2", "to": "p3"},
    {"from": "st", "to": "p3", "label": "`WHERE id < 2`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["p1"], "edges": ["st>p1"], "token": {"edge": "st>p1", "label": "read"}, "text": "`OFFSET 6`: the database starts at the beginning and reads 7, 6, 5."},
    {"nodes": ["p2"], "edges": ["p1>p2"], "token": {"edge": "p1>p2", "label": "read"}, "text": "Then it reads 4, 3, 2, and throws all six away."},
    {"nodes": ["p3"], "edges": ["p2>p3"], "token": {"edge": "p2>p3", "label": "take"}, "text": "Only then does it take 1."},
    {"nodes": ["p1", "p2"], "text": "The later the page, the more rows are read and thrown away: on page 5,001 (20 rows per page), 100,000 rows."},
    {"nodes": ["p3"], "edges": ["st>p3"], "token": {"edge": "st>p3", "label": "id < 2"}, "text": "Keyset `WHERE id < 2`: the database uses an index to jump straight to id 2, then takes the rows after it."},
    {"nodes": ["p3"], "text": "It is just as fast on page 1 as on page 5,001, like using a bookmark."}
  ]
}
```

It is like reading a book. `OFFSET` is counting pages from the first page every time you want to continue. Keyset is using a bookmark.

`OFFSET` has a second problem: **the data can shift**. Say a user is looking at page 1 (7, 6, 5), and a new payment with id 8 arrives. When the user opens page 2, `OFFSET 3` skips 8, 7, 6, so the result is 5, 4, 3, and payment 5 is shown twice. The other way around, if payment 6 is deleted, page 2 becomes 3, 2, 1, and payment 4 is never shown. Keyset `WHERE id < 5` still returns 4, 3, 2, because it goes by the last id, not by the row's position.

The remembered value (here the last id) is called the **cursor**. The server sends the cursor together with the page, and the client sends it back when asking for the next page, for example `GET /payments?cursor=5`. That is why keyset is also called *cursor pagination*. If the order is ascending (`ORDER BY id`), the sign flips to `WHERE id > last_id`, like the `id > 100020` query below.

```anim
{
  "title": "Cursor pagination: the cursor goes back and forth",
  "layout": "sequence",
  "nodes": [
    {"id": "cl", "label": "client"},
    {"id": "sv", "label": "server"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "cl", "to": "sv", "label": "`GET /payments`", "id": "g1"},
    {"from": "sv", "to": "db", "label": "`LIMIT 3`", "id": "q1"},
    {"from": "db", "to": "sv", "label": "7, 6, 5", "dashed": true, "id": "r1"},
    {"from": "sv", "to": "cl", "label": "7, 6, 5 + cursor 5", "dashed": true, "id": "s1"},
    {"from": "cl", "to": "sv", "label": "`?cursor=5`", "id": "g2"},
    {"from": "sv", "to": "db", "label": "`WHERE id < 5`", "id": "q2"},
    {"from": "db", "to": "sv", "label": "4, 3, 2", "dashed": true, "id": "r2"},
    {"from": "sv", "to": "cl", "label": "4, 3, 2 + cursor 2", "dashed": true, "id": "s2"}
  ],
  "steps": [
    {"edges": ["g1"], "token": {"edge": "g1", "label": "page 1"}, "text": "The client asks for the first page."},
    {"edges": ["q1", "r1"], "token": {"edge": "r1", "label": "7, 6, 5"}, "text": "The server runs `ORDER BY id DESC LIMIT 3` and gets 7, 6, 5."},
    {"edges": ["s1"], "token": {"edge": "s1", "label": "cursor 5"}, "text": "The server sends the page together with the cursor, the last id: 5."},
    {"edges": ["g2"], "token": {"edge": "g2", "label": "cursor 5"}, "text": "The client sends that cursor back when it asks for the next page: `GET /payments?cursor=5`."},
    {"edges": ["q2", "r2"], "token": {"edge": "r2", "label": "4, 3, 2"}, "text": "The server runs `WHERE id < 5 ORDER BY id DESC LIMIT 3` and gets 4, 3, 2."},
    {"edges": ["s2"], "token": {"edge": "s2", "label": "cursor 2"}, "text": "Page 2 goes out with a new cursor: 2."}
  ]
}
```

The main example below sorts by newest `created_at`. Several payments can have exactly the same `created_at`, so the last position is remembered as a **pair** `(created_at, id)`.

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 529 | 2026-03-01 09:00:00 |
| 530 | 2026-03-01 11:00:00 |
| 531 | 2026-03-01 10:00:00 |
| 532 | 2026-03-01 10:00:00 |
| 533 | 2026-03-01 10:00:00 |

Three rows have exactly the same time (10:00). With `ORDER BY created_at DESC, id DESC` and 3 rows per page, page 1 holds 530, 533, 532. Its last row is `(10:00, 532)`, and those are the values used to ask for page 2.

**MySQL:**

```sql
-- index for the page order (can be read forward or backward)
CREATE INDEX idx_payments_created_id ON payments (created_at, id);

-- a large OFFSET is slow: MySQL still reads and then throws away the first 100,000 rows
SELECT * FROM payments ORDER BY id LIMIT 20 OFFSET 100000;

-- keyset: continue from the last id of the previous page
SELECT * FROM payments WHERE id > 100020 ORDER BY id LIMIT 20;

-- newest created_at first (not unique): use the pair (created_at, id) as a tiebreaker
SELECT * FROM payments
WHERE created_at < '2026-03-01 10:00:00'                     -- older than the last row
   OR (created_at = '2026-03-01 10:00:00' AND id < 532)      -- same time: continue after the last id
ORDER BY created_at DESC, id DESC
LIMIT 3;   -- 3 rows per page, to match the sample data
```

**PostgreSQL:**

```sql
-- index for the page order (can be read forward or backward)
CREATE INDEX idx_payments_created_id ON payments (created_at, id);

-- a large OFFSET is slow: PostgreSQL still reads and then throws away the first 100,000 rows
SELECT * FROM payments ORDER BY id LIMIT 20 OFFSET 100000;

-- keyset: continue from the last id of the previous page
SELECT * FROM payments WHERE id > 100020 ORDER BY id LIMIT 20;

-- newest created_at first (not unique): compare the pair (created_at, id) at once
SELECT * FROM payments
WHERE (created_at, id) < ('2026-03-01 10:00:00', 532)        -- older than the last row
ORDER BY created_at DESC, id DESC
LIMIT 3;   -- 3 rows per page, to match the sample data
```

**GORM (PostgreSQL):**

```go
// input: lastID, lastAt = id and created_at of the last row of the previous page, limit = rows per page

// next page sorted by id: continue from the last id of the previous page
var pageByID []Payment
err := db.Where("id > ?", lastID).Order("id").Limit(limit).Find(&pageByID).Error

// next page sorted by newest created_at: use the (created_at, id) pair
var pageByTime []Payment
err = db.Where("(created_at, id) < (?, ?)", lastAt, lastID).
	Order("created_at DESC, id DESC").
	Limit(limit).
	Find(&pageByTime).Error
```

`lastID` and `lastAt` come from the last row of the previous page, for example `pageByTime[len(pageByTime)-1]`. They are usually sent to the client as a "cursor", and the client sends them back to ask for the next page.

**Result** (page 2, the last query):

| id | created_at |
| --- | --- |
| 531 | 2026-03-01 10:00:00 |
| 529 | 2026-03-01 09:00:00 |

533 and 532 have the same time as the last row, but they were already on page 1. 531 has the same time and an id smaller than 532, so it is included. 529 is older, so it is included. No row is skipped or shown twice.

With only `created_at < '2026-03-01 10:00:00'`, row 531 would be **skipped**, because its time is the same as the last row of page 1.

If the order is by a non-unique column (for example `created_at`), use the pair (column, id) so no row is skipped or repeated. `id` is the tiebreaker when several payments have the same time.

`(created_at, id) < ('2026-03-01 10:00:00', 532)` compares two columns at once. It means: `created_at` is smaller, **or** `created_at` is equal but `id` is smaller. It means exactly the same as the `OR` form in the MySQL version.

The downside of keyset: it cannot jump straight to a specific page (for example page 50). But it fits infinite scroll and "load more" APIs.

Difference between MySQL and PostgreSQL:

- PostgreSQL can use the composite index `(created_at, id)` for a row comparison `(a, b) < (x, y)`, so this form is both short and fast. MySQL also accepts this syntax, but cannot always use an index for it, so in MySQL it is safer to write it with `OR`.

## 24. Checking "exists or not" and `COUNT(*)` on big tables

**The problem:** there are two similar tasks:

1. Checking whether user 5 has any order. This is often written with `COUNT(*)`, then checking whether the result is more than 0.
2. Showing the total number of payments on a dashboard. `SELECT COUNT(*) FROM payments` feels slow on a table with millions of rows.

**Data:**

`orders`

| id | user_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 1 |
| 5 | 2 |

User 1 has 3 orders, user 2 has 2 orders, and user 5 has none.

**MySQL:**

```sql
-- reads every matching row just to know whether it is > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- better: stops at the first matching row
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;

-- exact count of the whole table: slow on a big table
SELECT COUNT(*) FROM payments;

-- estimated row count (rough for InnoDB), returns instantly
SELECT TABLE_ROWS AS estimate
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payments';
```

**PostgreSQL:**

```sql
-- reads every matching row just to know whether it is > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- better: stops at the first matching row
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;

-- exact count of the whole table: slow on a big table
SELECT COUNT(*) FROM payments;

-- estimated row count from the statistics, returns instantly
SELECT reltuples::bigint AS estimate FROM pg_class WHERE oid = 'payments'::regclass;
```

**GORM (PostgreSQL):**

```go
// input: userID = the user to check (5 for the EXISTS SQL above)

// has the user ever placed an order?
var has bool
err := db.Raw("SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = ?)", userID).Scan(&has).Error

var total int64 // exact count: SELECT count(*), slow on a big table
err = db.Model(&Payment{}).Count(&total).Error

var estimate int64 // estimate from the statistics, instant
err = db.Raw("SELECT reltuples::bigint AS estimate FROM pg_class WHERE oid = 'payments'::regclass").Scan(&estimate).Error
```

GORM's query builder has no method for `SELECT EXISTS (...)`, so `Raw` is used. Avoid `db.Model(&Order{}).Where("user_id = ?", userID).Count(&n)` just to check whether something exists, because `Count` runs `SELECT count(*)`, which reads every matching row.

**Result** (the `EXISTS` query for user 5):

| has_order |
| --- |
| 0 |

In PostgreSQL the result is `false`, because `EXISTS` returns a boolean. In GORM, that value lands in `has` as `false`.

`COUNT(*)` for user 5 also gives 0, so for a user with no orders both have to read until they are sure there is nothing. The difference shows for a user with many orders. For user 1, `COUNT(*)` reads all three orders and answers 3, while `EXISTS` stops at the first order and answers 1 (`true` in PostgreSQL) right away. If that user had 50,000 orders, `COUNT(*)` would read 50,000 rows, while `EXISTS` still reads one.

**Why is `COUNT(*)` on a whole table slow?** The cause is MVCC: each transaction may see a different version of the data. Transaction A may already see a new payment while transaction B does not yet. So there is no single total that is right for everyone, and the database has to check every row to see whether it is visible to this transaction. This applies to PostgreSQL and also to InnoDB (MySQL). MVCC is explained in the [PostgreSQL Transaction, MVCC & Locking chapter](#postgresql--transaction-lock).

If an **approximate** number is enough (for example "about 1.2 million transactions" on a dashboard), take it from the statistics:

- PostgreSQL: `pg_class.reltuples`. This number is updated by `VACUUM` and `ANALYZE` (including autovacuum), so it can lag a little. For a table that has never been analyzed, the value is `-1`.
- MySQL: `information_schema.TABLES.TABLE_ROWS`. For InnoDB, this number is only a rough estimate and can be quite far from the real count.

Difference between MySQL and PostgreSQL:

- `EXISTS` in MySQL returns the number `1`/`0`; in PostgreSQL it returns the boolean `true`/`false`.
- The estimate comes from different places: `information_schema.TABLES` in MySQL, `pg_class` in PostgreSQL.
