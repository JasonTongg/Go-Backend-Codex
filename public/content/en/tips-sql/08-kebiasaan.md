This page lists small habits that prevent big problems. There are no exercises here, just short rules worth following every time. Many of them are covered in more detail in the earlier tricks.

## General

These apply to both MySQL and PostgreSQL.

- Always list the columns in `INSERT` and in the application's `SELECT` (do not use `SELECT *`), so the code does not break when a column is added.
- Use `DECIMAL` for money (in PostgreSQL it is usually written `NUMERIC`, which means the same), not `FLOAT`. `FLOAT` can make numbers slightly off.
- Store the product's price and name at transaction time (`price_at_purchase`); do not recompute them from the products table. Product prices can change, but the price on an old transaction must stay the same.
- Change balances and stock with `SET balance = balance - 500` plus a condition in the `WHERE`, not with a number computed in the application (trick 25).
- Use upsert, not "check whether it exists, then insert" (trick 27).
- Run a `SELECT` with the same `WHERE` before an `UPDATE`/`DELETE`, and use a transaction so it can be undone (trick 29).
- Protect data that must not repeat (emails, category names) with `UNIQUE` in the database, not only with a check in the application (trick 28).
- The `ORDER BY` in pagination must be unique. Add `id` as the final tie-breaker, so rows with the same value do not show up twice or go missing between pages (trick 23).
- Put parentheses around `OR` conditions: `WHERE (a OR b) AND c`. Without parentheses, `AND` runs first, so `a OR b AND c` means `a OR (b AND c)`.
- Use lowercase `snake_case` for table and column names (for example `order_details`).
- Always put text (strings) in single quotes: `'Makanan'` (trick 16).
- Name your own constraints and indexes (`fk_orders_users`, `idx_orders_status`), so they are easy to drop and easy to read in error messages.
- Pass user values as parameters (`?` in MySQL, `$1` in PostgreSQL); do not glue them into the query string. Gluing strings opens the door to SQL injection.
- Don't leave transactions open for a long time. Until the transaction ends, the rows it locked stay locked, and other requests have to wait.

## MySQL only

- On Linux, MySQL table names are case-sensitive (`Orders` and `orders` are different tables). Use all lowercase so it is safe on every operating system.
- Use the `utf8mb4` charset, not `utf8`. MySQL's `utf8` stores at most 3 bytes per character, so emoji cannot be stored. MySQL 8 already uses `utf8mb4` as the default.
- MySQL accepts double quotes as strings (`"Makanan"`), but still use single quotes. In PostgreSQL, double quotes mean a column name, so the double-quote habit will fail there.
- There is no `RETURNING`. Get the new id with `LAST_INSERT_ID()` on the same connection (trick 26).
- Table structure changes (DDL, for example `ALTER TABLE`) are committed right away and cannot be rolled back (trick 29).
- Avoid `INSERT IGNORE`. Besides skipping duplicates, it also turns other errors into warnings. Use `ON DUPLICATE KEY UPDATE` (trick 27).
- An `UPDATE`/`DELETE` with a subquery on the same table is rejected (error 1093). Use a `JOIN` (trick 28).
- Before running a migration in production, set `SET SESSION lock_wait_timeout = 5;`. The default is very long (one year), and while an `ALTER TABLE` waits for its lock, other queries on that table are held up too.
- When adding an index to a big table, write `ALTER TABLE orders ADD INDEX idx_orders_status (status), ALGORITHM=INPLACE, LOCK=NONE;`. With `LOCK=NONE`, the table stays writable while the index is built, and MySQL rejects the statement right away if it would have to lock the table.

## PostgreSQL only

- PostgreSQL turns names without quotes into lowercase. A table created as `"OrderDetails"` must always be written with double quotes, so it is better to use `order_details` without quotes.
- Double quotes mean a column or table name, not a string (trick 16).
- Use `TIMESTAMPTZ` (timestamp with time zone) for event times.
- Use `GENERATED ... AS IDENTITY` for new ids, and `RETURNING` to get them (trick 26).
- Create an index for every foreign key. PostgreSQL does not create it automatically, unlike InnoDB in MySQL (trick 22).
- In production, create indexes with `CREATE INDEX CONCURRENTLY` (it doesn't block writes to the table). This statement cannot run inside a transaction.
- Set `lock_timeout` before running migrations in production, for example `SET lock_timeout = '5s';`, so the migration gives up instead of holding up other queries for too long.
- Don't leave transactions open for a long time (`idle in transaction`: a transaction that is open but doing nothing).
- One error inside a transaction breaks the whole transaction until `ROLLBACK`. Use `ON CONFLICT` for duplicates (trick 27).
- Table structure changes (DDL) are part of the transaction, so you can try them and then roll back (trick 29).

## GORM

- Always check `.Error`. GORM does not return the error as a second value; it is in the `Error` field of the query result. For conditional updates and deletes, also check `RowsAffected` (trick 25).
- `Update`, `Updates`, and `Delete` without a `Where` (and without a primary key in the model) are rejected with `gorm.ErrMissingWhereClause`, so a forgotten condition does not delete or change the whole table. If you really want to change every row, say so with `db.Session(&gorm.Session{AllowGlobalUpdate: true})`.
- `Where` with a struct ignores zero-value fields. `db.Where(&Order{UserID: 3, TotalAmount: 0}).Find(&orders)` becomes just `WHERE "orders"."user_id" = 3`. To search for `0` or `""`, use a map (`db.Where(map[string]any{"user_id": 3, "total_amount": 0})`) or a string (`Where("total_amount = ?", 0)`).
- `Updates` with a struct also skips zero-value fields. `db.Model(&Merchant{ID: 1}).Updates(Merchant{Balance: 0})` sends no `UPDATE` at all. Use `Updates(map[string]any{"balance": 0})` or `Select("balance").Updates(Merchant{Balance: 0})`.
- `Save` writes every column, including zero-value ones. `db.Save(&Merchant{ID: 1, Name: "Toko Andi"})` becomes `UPDATE "merchants" SET "name"='Toko Andi',"balance"=0 WHERE "id" = 1`, so the balance becomes 0 too. If the primary key is zero, `Save` becomes an `INSERT`. To change only some columns, use `Update` or `Updates`.
- Fetch only the columns you need: `db.Select("id", "name").Find(&merchants)` becomes `SELECT "id","name" FROM "merchants"`.
- `First` adds `ORDER BY` primary key and `LIMIT 1`, while `Take` only adds `LIMIT 1`. Both return `gorm.ErrRecordNotFound` when there is no row; check it with `errors.Is(err, gorm.ErrRecordNotFound)`. `Find` into a slice never returns that error, so check `len(...) == 0`.
- Pass values through `?` (`Where("email = ?", email)`); do not glue them into the string. For PostgreSQL, GORM turns them into `$1`, `$2`, and so on.
- Calculations that use a column's value are written with `gorm.Expr` (`gorm.Expr("stock - ?", qty)`), so they run in the database (trick 25).
- Inside `db.Transaction(func(tx *gorm.DB) error { ... })`, every query must use `tx`. If the function returns an error, GORM runs `ROLLBACK`. If it returns `nil`, GORM runs `COMMIT`.
- To see the SQL GORM builds: `db.Debug()` writes the SQL of one query to the log, and `db.ToSQL(func(tx *gorm.DB) *gorm.DB { ... })` returns the SQL as a string without running it.
