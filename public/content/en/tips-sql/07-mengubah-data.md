This chapter has tricks for `INSERT`, `UPDATE`, and `DELETE`. The goal is the same in all of them: the data stays correct even when many requests arrive at once, and mistakes can be undone before they are saved.

## 25. Atomic updates for balances and stock

**The problem:** we want to take money from a merchant's balance or items from a product's stock, but only if there is enough. The balance and stock must never go negative, even when two requests arrive at the same time.

**Atomic** means one step that cannot be interrupted halfway.

**Data:**

`merchants`

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | 1200 |
| 2 | Toko Budi | 300 |
| 3 | Toko Citra | 0 |

`products`

| id | name | stock |
| --- | --- | --- |
| 1 | Keripik | 5 |
| 2 | Mouse | 3 |

**MySQL:**

```sql
-- take 500 from the balance only if enough, in one statement
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- check affected rows: 0 means the balance is not enough

-- take 2 from the stock only if enough, then read what is left
START TRANSACTION;
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2;
SELECT stock FROM products WHERE id = 1;   -- this row is still locked by the UPDATE above
COMMIT;
```

**PostgreSQL:**

```sql
-- take 500 from the balance only if enough, in one statement
UPDATE merchants SET balance = balance - 500 WHERE id = 1 AND balance >= 500;
-- check affected rows: 0 means the balance is not enough

-- take 2 from the stock only if enough, and get what is left. No row = not enough stock
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2 RETURNING stock;
```

**GORM (PostgreSQL):**

```go
// input: merchantID, amount (1 and 500 for the SQL above); productID, qty (1 and 2)

// take money from a merchant's balance only if it is enough, in one statement
res := db.Model(&Merchant{}).
	Where("id = ? AND balance >= ?", merchantID, amount).
	Update("balance", gorm.Expr("balance - ?", amount)) // computed in the database, not in Go
// res.RowsAffected == 0 means the balance is not enough (no row was changed)

// take from the stock only if it is enough, and get what is left
var p Product
res = db.Model(&p).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "stock"}}}). // the remaining stock goes into p.Stock
	Where("id = ? AND stock >= ?", productID, qty).
	Update("stock", gorm.Expr("stock - ?", qty))
// res.RowsAffected == 0 means there is not enough stock
```

`gorm.Expr` makes GORM write `SET balance = balance - 500`. If you write `Update("balance", m.Balance-amount)`, GORM sends the number computed in Go, and the race condition below can happen.

**Result:** `merchants` after taking 500 from merchant 1 (`1 row affected`):

| id | name | balance |
| --- | --- | --- |
| 1 | Toko Andi | 700 |
| 2 | Toko Budi | 300 |
| 3 | Toko Citra | 0 |

If the same statement runs for Toko Budi (`WHERE id = 2 AND balance >= 500`), the result is `0 rows affected` because the balance is only 300. It stays 300, never goes negative, and in GORM `res.RowsAffected` is 0.

Taking 2 Keripik from the stock, run three times in a row: the first run returns 3 left, the second returns 1 left, and the third changes nothing (no row comes back) because only 1 is left, which is not enough for 2.

The key is the `balance >= 500` condition placed in the `WHERE`. The database checks the condition and changes the number in one step, so there is no gap in between.

Do not read the balance into the application, calculate in code, then write the resulting number (`SET balance = 700`). If two requests come at the same time, both read the same old balance, and one of the changes gets overwritten. This is called a **race condition** (two processes "racing" to change the same data). For example, Toko Andi's balance is 1200, and request A (take 500) and request B (take 300) arrive together:

1. A reads the balance: 1200.
2. B reads the balance: 1200.
3. A writes 1200 − 500 = 700.
4. B writes 1200 − 300 = 900, overwriting A's write.

The final balance is 900, but it should be 400. A's 500 is lost. With `SET balance = balance - 500`, the second request waits for the first one to finish, then calculates from the balance that has already changed.

```anim
{
  "title": "Race condition: two requests write a number they calculated themselves",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Request A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "read balance", "id": "ar"},
    {"from": "db", "to": "a", "label": "1200", "dashed": true, "id": "ag"},
    {"from": "b", "to": "db", "label": "read balance", "id": "br"},
    {"from": "db", "to": "b", "label": "1200", "dashed": true, "id": "bg"},
    {"from": "a", "to": "db", "label": "`SET balance = 700`", "id": "aw"},
    {"from": "b", "to": "db", "label": "`SET balance = 900`", "id": "bw"},
    {"from": "db", "to": "db", "label": "balance 900", "id": "end"}
  ],
  "steps": [
    {"edges": ["ar", "ag"], "token": {"edge": "ag", "label": "1200"}, "text": "A reads the balance: 1200."},
    {"edges": ["br", "bg"], "token": {"edge": "bg", "label": "1200"}, "text": "B reads the balance: 1200."},
    {"edges": ["aw"], "token": {"edge": "aw", "label": "700"}, "text": "A writes 1200 − 500 = 700."},
    {"edges": ["bw"], "token": {"edge": "bw", "label": "900"}, "text": "B writes 1200 − 300 = 900, overwriting A's write."},
    {"nodes": ["db"], "edges": ["end"], "text": "The final balance is 900, but it should be 400; A's 500 is lost."}
  ]
}
```

```anim
{
  "title": "Atomic update: the second request waits",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Request A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`balance - 500`", "id": "au"},
    {"from": "db", "to": "db", "label": "1200 → 700", "id": "d1"},
    {"from": "b", "to": "db", "label": "`balance - 300`", "id": "bu"},
    {"from": "b", "to": "b", "label": "waits for A", "id": "bwait"},
    {"from": "db", "to": "db", "label": "700 → 400", "id": "d2"}
  ],
  "steps": [
    {"edges": ["au"], "token": {"edge": "au", "label": "- 500"}, "text": "Request A runs `SET balance = balance - 500`; the database does the math, not the application."},
    {"nodes": ["db"], "edges": ["d1"], "text": "The balance in the table changes: 1200 − 500 = 700."},
    {"edges": ["bu", "bwait"], "token": {"edge": "bu", "label": "- 300"}, "text": "Request B arrives at the same time, but waits for the first request to finish."},
    {"nodes": ["db"], "edges": ["d2"], "text": "B calculates from the balance that has already changed: 700 − 300 = 400, as it should be."}
  ]
}
```

If you need several steps (for example, take from the balance, then record a payment), use a transaction + `SELECT ... FOR UPDATE` (see the [MySQL Transaction & Locking chapter](#mysql--transaction-lock) and the [PostgreSQL Transaction, MVCC & Locking chapter](#postgresql--transaction-lock)).

**Difference between MySQL and PostgreSQL:**

- The balance statement is exactly the same in both.
- PostgreSQL can return the remaining stock right away with `RETURNING` (trick 26). MySQL has no `RETURNING`, so the remaining stock is read with a separate `SELECT` inside the same transaction. Until the transaction runs `COMMIT`, the row is still locked by the `UPDATE`, so no other request can change it between the `UPDATE` and the `SELECT`. Check affected rows first: if it is 0, there was not enough stock, and the number from the `SELECT` is the old stock that was not reduced.

## 26. `RETURNING`: get the result without an extra query

**The problem:** after an `INSERT`/`UPDATE`/`DELETE`, we often need the resulting data: the new id, the remaining stock, or the deleted rows. Without `RETURNING`, that needs an extra `SELECT`.

The examples here: create an order and get its id, and take emails from a queue while deleting them. The `UPDATE ... RETURNING` example (remaining stock) is in trick 25.

**Data:**

`orders`

| id | user_id | status | total_amount | ordered_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 | 2026-03-01 10:00 |
| 2 | 1 | PAID | 80000 | 2026-03-02 14:30 |
| 3 | 2 | PENDING | 200000 | 2026-03-03 09:15 |

`email_queue`

| id | to_email |
| --- | --- |
| 1 | andi@mail.com |
| 2 | bela@mail.com |
| 3 | cici@mail.com |

**MySQL:**

```sql
-- 1. create an order, then get its id on the same connection
INSERT INTO orders (user_id, status, total_amount, ordered_at) VALUES (2, 'PENDING', 300000, NOW());
SELECT LAST_INSERT_ID();   -- 4

-- 2. take 100 emails from the queue and delete them, in one transaction
START TRANSACTION;
-- lock 100 rows, skipping rows another worker has locked
SELECT id, to_email FROM email_queue ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED;
-- the application notes the ids it got (1, 2, 3), then deletes them
DELETE FROM email_queue WHERE id IN (1, 2, 3);
COMMIT;
```

**PostgreSQL:**

```sql
-- 1. create an order and get its id right away
INSERT INTO orders (user_id, status, total_amount, ordered_at) VALUES (2, 'PENDING', 300000, NOW())
RETURNING id;

-- 2. empty the queue and fetch its contents at the same time
DELETE FROM email_queue WHERE id IN (
    -- take 100 ids, skipping rows another worker has locked
    SELECT id FROM email_queue ORDER BY id LIMIT 100 FOR UPDATE SKIP LOCKED
) RETURNING *;
```

**GORM (PostgreSQL):**

```go
// input: userID, totalAmount (2 and 300000 for the SQL above); n = the most emails to take (100)

// create a new order and get its id right away
order := Order{UserID: userID, TotalAmount: totalAmount, OrderedAt: time.Now()}
err := db.Create(&order).Error // order.ID is filled in by GORM from RETURNING "id"

// take up to n emails from the queue and delete them at the same time
var emails []EmailQueue
sub := db.Model(&EmailQueue{}).Select("id").Order("id").Limit(n).
	Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}) // FOR UPDATE SKIP LOCKED
// RETURNING *: the deleted rows go into emails
err = db.Clauses(clause.Returning{}).
	Where("id IN (?)", sub).
	Delete(&emails).Error
```

On PostgreSQL, `db.Create` adds `RETURNING "id"` by itself, so there is no need for `clause.Returning`. The empty `Status` field is filled with `PENDING` from the `default` tag. The only difference is `ordered_at`: the SQL uses `NOW()` (the database's clock), while GORM sends `time.Now()` (the application's clock). `clause.Returning{}` without columns means `RETURNING *`. On MySQL, GORM ignores `clause.Returning` (see the [GORM MySQL vs PostgreSQL chapter](#gorm--mysql-vs-postgresql)). `clause.Locking` with `SKIP LOCKED` is explained in the [GORM Clause chapter](#gorm--clause).

**Result:** what example 2 returns (the deleted rows):

| id | to_email |
| --- | --- |
| 1 | andi@mail.com |
| 2 | bela@mail.com |
| 3 | cici@mail.com |

Afterwards `email_queue` is empty. Example 1 returns the new order's id, which is `4`.

- Example 1: create an order and get its `id` right away.
- Example 2: take up to 100 emails from the queue and delete them from the table in one go. `SKIP LOCKED` means rows locked by another worker are skipped, not waited for. So several workers can run at the same time without taking the same email.

**Difference between MySQL and PostgreSQL:**

- MySQL 8 has no `RETURNING`. The new id comes from `LAST_INSERT_ID()`. The value is kept per connection, so it is safe even when other connections are inserting too, as long as you call it on the same connection.
- For the queue, MySQL needs two statements (`SELECT ... FOR UPDATE SKIP LOCKED`, then `DELETE`) inside one transaction. The locks from `FOR UPDATE` last until `COMMIT`, so no other worker takes the same rows in between. MySQL 8 supports `SKIP LOCKED`.
- The form `DELETE ... WHERE id IN (SELECT ... FROM email_queue ... LIMIT 100)` is rejected by MySQL, because the subquery reads the table being deleted from (error 1093) and MySQL does not accept `LIMIT` in an `IN` subquery. That is why the application fetches the ids first.
- In PostgreSQL, a single `DELETE ... RETURNING` statement is already atomic, so it needs no `BEGIN`/`COMMIT` of its own.

## 27. Upsert and "insert if it does not exist"

**The problem:** we count product views per day. If today's row does not exist yet, create it. If it does, add 1. Elsewhere, we want to add a category only if its name is not there yet, without an error.

**Upsert** means "insert, but if the data already exists, update it instead".

**Data:** say today is `2026-03-10`.

`product_views` (primary key: `product_id, view_date`)

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 4 |

`categories` (`name` is unique)

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |

**MySQL:**

```sql
-- add 1 view for today; create the row if it is not there yet
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURDATE(), 1)
ON DUPLICATE KEY UPDATE views = views + 1;   -- already there: just increase views

-- add the category only if it is not there yet, with no error
INSERT INTO categories (name) VALUES ('Makanan')
ON DUPLICATE KEY UPDATE id = id;   -- already there: change nothing
```

**PostgreSQL:**

```sql
-- add 1 view for today; create the row if it is not there yet
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE SET views = product_views.views + 1;

-- add the category only if it is not there yet, with no error
INSERT INTO categories (name) VALUES ('Makanan') ON CONFLICT (name) DO NOTHING;
```

**GORM (PostgreSQL):**

```go
// input: productID (1 for the SQL above); name = the category name ("Makanan")

// add 1 view for today; create the row if it is not there yet
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{{Name: "product_id"}, {Name: "view_date"}}, // if these clash...
	DoUpdates: clause.Assignments(map[string]any{
		"views": gorm.Expr("product_views.views + 1"), // ...add 1 to the existing value
	}),
}).Create(&ProductView{
	ProductID: productID,
	ViewDate:  time.Now(), // DATE column: the time part is dropped
	Views:     1,
}).Error

// add a category only if it does not exist
res := db.Clauses(clause.OnConflict{
	Columns:   []clause.Column{{Name: "name"}},
	DoNothing: true,
}).Create(&Category{Name: name})
// res.RowsAffected: 1 if a new row was created, 0 if the category already exists
```

On PostgreSQL, `Columns` is required for `DoUpdates`, because `ON CONFLICT ... DO UPDATE` must know which unique key to check. GORM also adds `RETURNING "id"` at the end of the category `INSERT`. `time.Now()` uses the date from the application's clock, while `CURRENT_DATE` uses the database's clock. The result is the same as long as the time zones match.

**Result:** `product_views` after the view query runs with `productID = 1`, then with `productID = 2`:

| product_id | view_date | views |
| --- | --- | --- |
| 1 | 2026-03-10 | 5 |
| 2 | 2026-03-10 | 1 |

Today's row for product 1 already exists, so `views` goes from 4 to 5. There is no row for product 2 yet, so a new one is created with `views = 1`. If product 1 is viewed again tomorrow (`2026-03-11`), there is no row for that date yet, so a new row `(1, 2026-03-11, 1)` is created.

Inserting the category `Makanan` changes nothing because the name already exists, and there is no error. PostgreSQL reports `INSERT 0 0` (0 rows added), and MySQL reports `0 rows affected`.

- Upsert needs a `PRIMARY KEY` or `UNIQUE` on the checked columns (`product_id, view_date`, and `name`), so the database knows when a row counts as "already there".
- This one query replaces "check whether it exists, then insert or update". That two-step approach is prone to race conditions: two requests can both see "not there yet" and both insert.

**Difference between MySQL and PostgreSQL:**

- MySQL: `ON DUPLICATE KEY UPDATE` applies to a clash on any unique key, without naming the columns. PostgreSQL: `ON CONFLICT (column)` names the unique key to check, and it is required for `DO UPDATE`.
- In PostgreSQL, the old value is written `product_views.views` (table name in front), and the value you tried to insert is `EXCLUDED.views`. Write the table name, because plain `views` can be treated as ambiguous. In MySQL, plain `views` already means the old value.
- MySQL reports `2 rows affected` when a row is updated, `1 row affected` when a new row is created, and `0` when nothing changed.
- The MySQL equivalent of `DO NOTHING` is `ON DUPLICATE KEY UPDATE id = id` as above. There is also `INSERT IGNORE`, but be careful: `INSERT IGNORE` does not only skip duplicates. Other errors also become warnings, for example text that is too long gets cut silently, so wrong data can get in without anyone noticing.
- **Why this matters in PostgreSQL:** a plain `INSERT` that fails on a duplicate inside a transaction **breaks the whole transaction**, and every following statement is rejected until `ROLLBACK` (see the [PostgreSQL Transaction, MVCC & Locking chapter](#postgresql--transaction-lock)). `ON CONFLICT` avoids that error in the first place. In MySQL, a duplicate error only fails that one statement, and the transaction can continue.

## 28. Delete duplicate rows, keep one

**The problem:** the `guestbooks` table has several rows with the same email. We want to keep one row per email (the one with the smallest `id`) and delete the rest.

**Data:**

`guestbooks`

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |
| 3 | ani@mail.com |
| 4 | ani@mail.com |
| 5 | beni@mail.com |

**MySQL:**

```sql
-- look at the duplicates first
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- delete them, keeping the smallest id per email
DELETE g1 FROM guestbooks g1
JOIN guestbooks g2 ON g1.email = g2.email AND g1.id > g2.id;   -- g1 = the duplicate with the larger id
```

**PostgreSQL:**

```sql
-- look at the duplicates first
SELECT email, COUNT(*) FROM guestbooks GROUP BY email HAVING COUNT(*) > 1;

-- delete them, keeping the smallest id per email
DELETE FROM guestbooks g
USING guestbooks g2                -- pair the table with itself
WHERE g.email = g2.email AND g.id > g2.id;

-- without an id column: use ctid (the physical row address)
DELETE FROM guestbooks a USING guestbooks b
WHERE a.email = b.email AND a.ctid > b.ctid;
```

**GORM (PostgreSQL):**

```go
res := db.Exec(`DELETE FROM guestbooks g
	USING guestbooks g2
	WHERE g.email = g2.email AND g.id > g2.id`)
// res.RowsAffected = 3 (the number of deleted rows)
```

GORM has no method for `DELETE ... USING`, so use `Exec`. `RowsAffected` holds the number of deleted rows.

**Result:** `guestbooks` after the `DELETE` (`3 rows affected`, in PostgreSQL `DELETE 3`):

| id | email |
| --- | --- |
| 1 | ani@mail.com |
| 2 | beni@mail.com |

The duplicate `SELECT` before it shows ani@mail.com 3 times and beni@mail.com 2 times. Rows 3 and 4 have a match ani@mail.com with a smaller id (id 1), and row 5 has a match beni@mail.com (id 2). So all three are deleted.

How to read it: the `guestbooks` table is paired with itself (`g1`/`g2` in MySQL, `g`/`g2` in PostgreSQL). Delete a row if there is another row with the same email and a smaller `id`. The row with the smallest `id` has no smaller partner, so it survives.

Look at the duplicates with `SELECT` before deleting, and run the `DELETE` inside a transaction (trick 29). Once clean, add `UNIQUE (email)` so duplicates do not come back.

**Difference between MySQL and PostgreSQL:**

- MySQL uses `DELETE g1 FROM ... JOIN ...`, PostgreSQL uses `DELETE FROM ... USING ...`. The goal is the same: delete from a table that is paired with itself.
- The form that looks easier, `DELETE FROM guestbooks WHERE id NOT IN (SELECT MIN(id) FROM guestbooks GROUP BY email)`, works in PostgreSQL but MySQL rejects it with error 1093 ("You can't specify target table ... for update in FROM clause"), because the subquery reads the table being deleted from.
- If the table has no `id` column, PostgreSQL has `ctid`, the physical address every row has. MySQL has no equivalent, so the table needs an id column first.

## 29. Check the result before committing

**The problem:** we are about to run a big `UPDATE` and want to make sure the result is right before it is saved for good. Example: raise prices by 10% for every product in the Makanan category (`category_id = 1`).

**Data:**

`products`

| id | name | category_id | price |
| --- | --- | --- | --- |
| 1 | Keripik | 1 | 15000.00 |
| 2 | Mouse | 3 | 120000.00 |
| 3 | Teh Botol | 2 | NULL |
| 4 | Roti | 1 | 8000.00 |

`categories`

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |
| 3 | Elektronik |

**MySQL:**

```sql
START TRANSACTION;   -- start a transaction
-- raise prices by 10%
UPDATE products SET price = price * 1.1 WHERE category_id = 1;
-- check the result
SELECT id, name, price FROM products WHERE category_id = 1;
ROLLBACK;            -- undo everything (or COMMIT to keep it)
```

**PostgreSQL:**

```sql
BEGIN;      -- start a transaction
-- raise prices by 10% and show the changed rows
UPDATE products SET price = price * 1.1 WHERE category_id = 1 RETURNING id, name, price;
-- check the result
ROLLBACK;   -- undo everything (or COMMIT to keep it)
```

**GORM (PostgreSQL):**

```go
// input: categoryID = the category whose prices go up (1 for the SQL above)

// raise prices by 10% in one category, get the changed rows, then undo
tx := db.Begin() // BEGIN
var changed []Product
err := tx.Model(&changed).
	Clauses(clause.Returning{Columns: []clause.Column{{Name: "id"}, {Name: "name"}, {Name: "price"}}}).
	Where("category_id = ?", categoryID).
	Update("price", gorm.Expr("price * ?", 1.1)).Error // the changed rows go into changed
tx.Rollback() // ROLLBACK: undo everything (use tx.Commit() to save)
```

Every statement between `db.Begin()` and `tx.Rollback()` must use `tx`, not `db`. A statement that uses `db` runs outside the transaction, so it is not undone.

**Result:** the rows shown (`RETURNING` in PostgreSQL, `SELECT` in MySQL):

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 16500.00 |
| 4 | Roti | 8800.00 |

After `ROLLBACK`, the prices go back to 15000.00 and 8000.00, as if the `UPDATE` never ran.

Run the change inside a transaction, then look at the result. If it is wrong, `ROLLBACK` and nothing changes. If it is right, `COMMIT`.

**Difference between MySQL and PostgreSQL:**

- MySQL has no `RETURNING`, so the result is checked with a separate `SELECT` before `ROLLBACK`/`COMMIT`. Be careful if the `UPDATE` changes a column used in the `WHERE` (for example `SET category_id = 2 WHERE category_id = 1`): a `SELECT` with the same `WHERE` will not find those rows anymore. `RETURNING` in PostgreSQL always shows the rows that actually changed.
- In PostgreSQL, table structure changes (DDL, for example `ALTER TABLE`) can also be rolled back, so you can try them the same way. In MySQL, DDL commits right away by itself (an **implicit commit**): the change is saved, cannot be rolled back, and the transaction that was running is committed too. So do not run `ALTER TABLE` in the middle of a MySQL transaction you want to check first.
