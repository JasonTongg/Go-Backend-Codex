A **transaction** is a group of statements treated as one package: either all of them succeed, or all of them are cancelled. The classic example is a balance transfer: subtract from merchant A's balance and add to merchant B's balance. If the second step fails, the first step must be cancelled too, so the money doesn't "vanish".

The basic concepts are the same as in MySQL: ACID, `COMMIT`/`ROLLBACK`, savepoints, `SELECT ... FOR UPDATE`, and deadlocks. But a few basic behaviors are different and often surprise people coming from MySQL:

- the default isolation level is different,
- changes to table structure (DDL) can be undone,
- one error makes the whole transaction "broken".

This chapter covers all of those differences.

## Basic commands

- `BEGIN` starts a transaction.
- `COMMIT` saves all changes. `ROLLBACK` cancels all of them.
- `SAVEPOINT` is a "save point" in the middle of a transaction, like a save point in a game. `ROLLBACK TO SAVEPOINT` cancels changes back to that point only, not the whole transaction.

```sql
BEGIN;                -- start a transaction (START TRANSACTION also works)
UPDATE merchants SET balance = balance - 100 WHERE id = 1;   -- take 100 from merchant 1
UPDATE merchants SET balance = balance + 100 WHERE id = 2;   -- give 100 to merchant 2
COMMIT;               -- save both changes (ROLLBACK to cancel them)

BEGIN;                                 -- start a new transaction
SAVEPOINT before_detail;               -- mark a save point mid-transaction
-- ... (other statements here)
ROLLBACK TO SAVEPOINT before_detail;   -- undo only the changes since the save point
RELEASE SAVEPOINT before_detail;       -- drop the save point once it's no longer needed
COMMIT;                                -- save the remaining changes
```

Without `BEGIN`, each statement runs as its own transaction and is saved right away. This is called **autocommit**.

## Key differences from MySQL

| | MySQL (InnoDB) | PostgreSQL |
| --- | --- | --- |
| Default isolation | `REPEATABLE READ` | **`READ COMMITTED`** |
| DDL in a transaction | implicit commit (committed automatically), cannot be rolled back | **can be rolled back** |
| One statement fails mid-transaction | that statement fails, the transaction continues | **the whole transaction is broken** until `ROLLBACK` |
| `SELECT ... FOR SHARE` | available | available, plus `FOR NO KEY UPDATE` and `FOR KEY SHARE` |
| Application locks | `GET_LOCK()` | advisory locks |
| Cleaning up old row versions | automatic purge | **VACUUM** (autovacuum) |

What the "DDL in a transaction" row means: DDL is a statement that changes structure, such as `CREATE TABLE` or `ALTER TABLE`. In MySQL, such a statement is saved permanently right away and cannot be undone. In PostgreSQL, if you run `ALTER TABLE` inside `BEGIN` and then `ROLLBACK`, the table goes back to how it was. This helps a lot with migrations: if one step fails, all the steps before it are cancelled too.

The other rows of this table are explained in the sections below.

### A broken transaction after an error

In MySQL, if one statement fails in the middle of a transaction, the next statements can still run. In PostgreSQL they **can't**. As soon as there is one error, the transaction is considered broken, and every following statement is rejected:

```sql
BEGIN;                                              -- start a transaction
INSERT INTO categories (name) VALUES ('Makanan');   -- say it fails: duplicate key
INSERT INTO categories (name) VALUES ('Minuman');   -- rejected, the transaction is already broken
-- ERROR: current transaction is aborted, commands ignored until end of transaction block
ROLLBACK;                                           -- the only way out: cancel everything
```

After an error, the only thing you can do is `ROLLBACK`. If you want the transaction to keep going even when one statement fails, set a savepoint before the statement that might fail. If it fails, go back to that savepoint, and the transaction recovers:

```sql
BEGIN;                                              -- start a transaction
SAVEPOINT sp;                                       -- save point before the statement that may fail
INSERT INTO categories (name) VALUES ('Makanan');   -- fails
ROLLBACK TO SAVEPOINT sp;                           -- back to the save point, transaction recovers
INSERT INTO categories (name) VALUES ('Minuman');   -- runs
COMMIT;                                             -- save 'Minuman'
```

For duplicate data like this example, `ON CONFLICT DO NOTHING` is actually a better fit. The statement doesn't fail, the duplicate row is simply skipped.

**Gotcha in application code:** if your code catches an error and still runs the next queries in the same transaction, all of those queries fail with the message `current transaction is aborted`. The real error is the **first** one.

## MVCC

**The problem it solves:** many people read and change the same data at the same time. If every reader had to wait for writers to finish (and the other way around), the application would be slow.

PostgreSQL uses **MVCC** (*Multi-Version Concurrency Control*, meaning "handling simultaneous access by keeping several versions of the data"). How it works: `UPDATE` **does not overwrite** the old row. PostgreSQL creates a **new version** of that row and marks the old version as "dead".

Analogy: it is like revising a document by making a new copy, not by scribbling on the old one. Someone who is reading the old version can finish reading it. Someone who comes later sees the new version.

The picture below shows the table contents before and after one `UPDATE`:

```text
UPDATE products SET stock = 8 WHERE id = 1;   -- change product 1's stock to 8

before:  [id=1, stock=10]  ← live version
after:   [id=1, stock=10]  ← dead version (older transactions can still see it)
         [id=1, stock=8]   ← new live version
```

As a result:

- **Readers never wait for writers, and writers don't wait for readers.** A `SELECT` still runs even when there is an `UPDATE` on the same row.
- **Dead versions pile up** and must be cleaned up. This is done by **autovacuum**, a process that runs automatically in the background. Tables that are updated very often can swell (*bloat*, becoming much bigger than their data) if autovacuum can't keep up.
- **A transaction left open for a long time blocks the cleanup.** For example, some code runs `BEGIN` and forgets to `COMMIT`. While that transaction is open, dead versions can't be removed (that transaction might still need them), so bloat keeps growing. Check with `SELECT * FROM pg_stat_activity WHERE state = 'idle in transaction';`.

## Isolation levels

The **isolation level** decides how much one transaction can "see" of changes made by other transactions running at the same time. The higher the level, the more isolated (safer) it is, but the more often clashes happen that have to be retried.

How to check and change the isolation level:

```sql
SHOW transaction_isolation;                     -- see which isolation level is in use
BEGIN ISOLATION LEVEL REPEATABLE READ;          -- start a transaction at REPEATABLE READ
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;   -- change this transaction's level (must come first)

-- default level for the next transactions on this connection
-- READ UNCOMMITTED is accepted, but it runs like READ COMMITTED
SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
```

| Level | Behavior in PostgreSQL |
| --- | --- |
| `READ UNCOMMITTED` | treated the same as `READ COMMITTED` (dirty reads, i.e. reading data that is not yet committed, never happen) |
| `READ COMMITTED` (**default**) | each **statement** sees data committed as of the moment that statement starts |
| `REPEATABLE READ` | the whole transaction sees the same snapshot (picture of the data) from start to finish. If a row you want to change has already been changed by another transaction: error `could not serialize access due to concurrent update` |
| `SERIALIZABLE` | like `REPEATABLE READ` + anomaly detection (SSI). The result is guaranteed to be as if transactions ran one at a time. The application **must retry** failed transactions |

An example of the difference between `READ COMMITTED` and `REPEATABLE READ`. Transaction A reads the stock twice. In between, transaction B changes the stock and commits:

```text
A: BEGIN;
A: SELECT stock ... → 10
B: UPDATE stock = 8; COMMIT;
A: SELECT stock ... → READ COMMITTED: 8   |   REPEATABLE READ: still 10
```

**Important:** because the default is `READ COMMITTED`, two identical `SELECT`s in one transaction can return different results. So the pattern "read stock → check it is enough → subtract stock" is **not safe** with a transaction alone. Two requests can both read a stock of 10 and both subtract. This pattern still needs `FOR UPDATE` or a conditional update (covered below).

## Row locks

A **row lock** is a lock on one row. While one transaction holds the lock, other transactions that want to lock or change the same row must **wait** until the first transaction does `COMMIT` or `ROLLBACK`.

Analogy: it is like a fitting room in a clothing store. If it is in use, the next person waits in line at the door.

An example that locks a product row before reducing its stock:

```sql
BEGIN;                                                -- start a transaction
SELECT stock FROM products WHERE id = 1 FOR UPDATE;   -- read the stock and lock the row until COMMIT
UPDATE products SET stock = stock - 2 WHERE id = 1;   -- reduce stock while the row is still locked
COMMIT;                                               -- save the change and release the lock
```

PostgreSQL has several lock strengths. The one you use most is `FOR UPDATE`. The rest are rarely written by hand:

| Clause | Locks out |
| --- | --- |
| `FOR UPDATE` | all changes and all other locks on that row |
| `FOR NO KEY UPDATE` | like `FOR UPDATE`, but still allows inserts into child tables that reference this row (used automatically by an `UPDATE` that does not change the key) |
| `FOR SHARE` | changes. Other transactions may still take `FOR SHARE` (many readers can lock at the same time) |
| `FOR KEY SHARE` | only deletes and key changes (used automatically by foreign key checks) |
| `NOWAIT` | don't wait: fail immediately if the row is locked |
| `SKIP LOCKED` | skip rows that are locked and take the next one (good for job queues) |

Examples of the items in the table above:

```sql
BEGIN;  -- start the transaction
-- like FOR UPDATE, but inserts into child tables are still allowed
SELECT stock FROM products WHERE id = 1 FOR NO KEY UPDATE;
-- shared lock: others may FOR SHARE too, but not change it
SELECT stock FROM products WHERE id = 1 FOR SHARE;
-- only block deletes and key changes (like a foreign key check)
SELECT id FROM categories WHERE id = 1 FOR KEY SHARE;
-- don't wait: error right away if the row is locked
SELECT stock FROM products WHERE id = 1 FOR UPDATE NOWAIT;
COMMIT;  -- save and release all locks
```

An example of `SKIP LOCKED`: several workers take jobs from a `jobs` table. If worker 1 is locking job #1, worker 2 doesn't need to wait. Worker 2 skips job #1 and takes job #2.

```sql
-- a worker takes one pending job and marks it 'processing'
UPDATE jobs SET status = 'processing', started_at = now()
WHERE id = (
    SELECT id FROM jobs WHERE status = 'pending'   -- find jobs not started yet
    ORDER BY id LIMIT 1                            -- take one, the oldest (smallest id)
    FOR UPDATE SKIP LOCKED                         -- lock it, skip jobs other workers have locked
)
RETURNING *;   -- return the job the worker got
```

This single statement takes a job and marks it `processing` atomically (it can't be interrupted halfway). Two workers will never get the same job.

### Conditional update + `RETURNING`

For simple cases like reducing stock, you often don't need `SELECT ... FOR UPDATE`. Put the condition directly in the `UPDATE`. The database checks and changes in one step, so there is no gap for another request to slip in:

```sql
-- take 2 from stock only if there is enough
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2   -- the check happens together with the change
RETURNING stock;   -- no rows = not enough stock
```

If the stock is less than 2, no row is changed and `RETURNING` returns nothing. The application just checks: no row means not enough stock.

## Advisory locks

An **advisory lock** is a lock based on **any number you choose**, not tied to any row or table. PostgreSQL only enforces the rule "one number can be held by only one process". What the number means is up to the application.

Analogy: it is like the office bathroom key hanging at the reception desk. The key doesn't lock any door by itself, but everyone agrees "whoever holds the key may go in".

It is used to make sure **only one process** runs a given task at a time:

```sql
-- take lock 12345 (wait if held); released automatically on COMMIT/ROLLBACK
SELECT pg_advisory_xact_lock(12345);

-- try to take a named lock, without waiting: returns true/false
SELECT pg_try_advisory_lock(hashtext('cron:daily-report'));
SELECT pg_advisory_unlock(hashtext('cron:daily-report'));   -- release the lock when the task is done
```

How to read the example above:

- `pg_advisory_xact_lock(12345)`: take lock number 12345. If another process holds it, **wait**. It is released automatically on `COMMIT`/`ROLLBACK`.
- `pg_try_advisory_lock(...)`: **try** to take the lock, without waiting. The result is `true` (got it) or `false` (someone else holds it).
- `hashtext('cron:daily-report')`: turns text into a number, so the lock can have a readable name.
- `pg_advisory_unlock(...)`: release the lock. A lock taken with `pg_try_advisory_lock` (the version without `xact`) is not released when the transaction ends, so it must be released by hand (or it is released when the connection closes).

A real example: the application runs on 3 servers. Each server has a "send daily report" cron job at 08:00. Without a lock, the report is sent 3 times. With `pg_try_advisory_lock`, only the server that gets `true` sends it. The same trick is used to stop two application instances from running a migration at the same time.

In MySQL, the similar function is `GET_LOCK()`.

## Table locks and timeouts

Besides row locks, there are also locks on a whole table. You rarely need to write table locks by hand. What matters more is the **timeouts**, i.e. limits on how long to wait:

```sql
LOCK TABLE products IN SHARE MODE;       -- block changes to the whole table (rarely needed)

SET lock_timeout = '5s';                 -- don't wait for a lock longer than 5 seconds
SET statement_timeout = '30s';           -- cancel queries that run longer than 30 seconds
SET idle_in_transaction_session_timeout = '60s';   -- end transactions idle for over 60 seconds
```

| Setting | Meaning |
| --- | --- |
| `lock_timeout` | the longest time to wait for a lock. After that, the statement fails |
| `statement_timeout` | the longest time one query may run. After that, the query is cancelled |
| `idle_in_transaction_session_timeout` | the time limit for a transaction that is open but doing nothing (e.g. a forgotten `COMMIT`). After that, the connection is closed |

**Production migration gotcha:** most forms of `ALTER TABLE` (adding/dropping columns, changing types) take the strongest lock, `ACCESS EXCLUSIVE`. This lock blocks **all** queries on that table, including `SELECT`.

The problem stacks up like a queue:

```text
1. A long transaction is using the products table (not finished yet)
2. ALTER TABLE products ... waits for transaction 1 to finish
3. Every new SELECT/UPDATE on products queues up behind the ALTER
   → the application looks "hung"
```

That is why production migrations usually start with `SET lock_timeout = '3s'`. If the lock isn't obtained within 3 seconds, the `ALTER` gives up (freeing the queue behind it), and it is retried later.

## Deadlocks and inspecting locks

A **deadlock** happens when two transactions wait for each other. Transaction A holds row 1 and waits for row 2. Transaction B holds row 2 and waits for row 1. Neither will ever finish. PostgreSQL detects this and cancels one of them with an error:

```text
ERROR: deadlock detected
DETAIL: Process 123 waits for ShareLock on transaction 456; blocked by process 789.
```

Prevention is the same as in MySQL:

- lock rows in **the same order** in all code (e.g. always from the smallest id),
- keep transactions as **short** as possible,
- make your code ready to **retry** a transaction that failed because of a deadlock.

If a query looks stuck, the queries below show which process is blocking which, and how to stop it:

```sql
-- who is blocking whom
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;   -- only processes that are waiting

SELECT pg_cancel_backend(789);      -- cancel the query in that process
SELECT pg_terminate_backend(789);   -- terminate its connection
```

`pg_cancel_backend` only cancels the running query (the connection stays alive). `pg_terminate_backend` is harsher: the connection is closed, and its transaction is rolled back automatically.
