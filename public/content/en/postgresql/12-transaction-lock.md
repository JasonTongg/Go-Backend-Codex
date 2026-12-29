A **transaction** is a group of statements treated as one package: either all of them succeed, or all of them are cancelled. The classic example is a balance transfer: subtract from merchant A's balance and add to merchant B's balance. If the second step fails, the first step must be cancelled too, so the money doesn't "vanish".

The basic concepts are the same as in MySQL: ACID, `COMMIT`/`ROLLBACK`, savepoints, `SELECT ... FOR UPDATE`, and deadlocks. But a few basic behaviors are different and often surprise people coming from MySQL:

- the default isolation level is different,
- changes to table structure (DDL) can be undone,
- one error makes the whole transaction "broken".

This chapter covers all of those differences.

The PostgreSQL-only features related to this chapter, namely advisory locks, are covered in chapter 16 (PostgreSQL-Only Features).

## Basic commands

Same as in MySQL. Read it in [MySQL chapter 12, Transactions & Locking](#mysql--transaction-lock), section *Basic commands*. It covers `BEGIN`/`START TRANSACTION`, `COMMIT`, `ROLLBACK`, savepoints, and autocommit.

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

```anim
{
  "title": "One error breaks the whole transaction",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "application"},
    {"id": "pg", "label": "PostgreSQL"}
  ],
  "edges": [
    {"from": "app", "to": "pg", "label": "`BEGIN`", "id": "begin"},
    {"from": "app", "to": "pg", "label": "`INSERT 'Makanan'`", "id": "i1"},
    {"from": "pg", "to": "app", "label": "duplicate key", "dashed": true, "id": "e1"},
    {"from": "pg", "to": "pg", "label": "transaction broken", "id": "broken"},
    {"from": "app", "to": "pg", "label": "`INSERT 'Minuman'`", "id": "i2"},
    {"from": "pg", "to": "app", "label": "rejected", "dashed": true, "id": "e2"},
    {"from": "app", "to": "pg", "label": "`ROLLBACK`", "id": "rb"}
  ],
  "steps": [
    {"edges": ["begin"], "token": {"edge": "begin", "label": "BEGIN"}, "text": "`BEGIN` starts a transaction."},
    {"edges": ["i1", "e1"], "token": {"edge": "e1", "label": "error"}, "text": "`INSERT 'Makanan'` fails, for example with a duplicate key."},
    {"nodes": ["pg"], "edges": ["broken"], "text": "As soon as there is one error, the transaction is treated as broken."},
    {"edges": ["i2", "e2"], "token": {"edge": "e2", "label": "ERROR"}, "text": "`INSERT 'Minuman'` is rejected: `current transaction is aborted`."},
    {"edges": ["rb"], "token": {"edge": "rb", "label": "ROLLBACK"}, "text": "The only way out is `ROLLBACK`; the real error is the first one."}
  ]
}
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

```anim
{
  "title": "MVCC: one UPDATE makes a new version",
  "layout": "flow",
  "nodes": [
    {"id": "v10", "label": "`stock=10`", "sub": "old version"},
    {"id": "v8", "label": "`stock=8`", "sub": "new version"},
    {"id": "vac", "label": "autovacuum"}
  ],
  "edges": [
    {"from": "v10", "to": "v8", "label": "`UPDATE`"},
    {"from": "vac", "to": "v10", "label": "clean up", "dashed": true}
  ],
  "steps": [
    {"nodes": ["v10"], "text": "Before the `UPDATE`: there is one live version, `[id=1, stock=10]`."},
    {"edges": ["v10>v8"], "token": {"edge": "v10>v8", "label": "UPDATE"}, "text": "`UPDATE products SET stock = 8 WHERE id = 1` does not overwrite the old row; it makes a new version."},
    {"nodes": ["v8"], "text": "`[id=1, stock=8]` becomes the new live version; whoever comes later sees this one."},
    {"nodes": ["v10"], "text": "The old version is marked dead, but older transactions that are reading it can still see it."},
    {"nodes": ["vac"], "edges": ["vac>v10"], "token": {"edge": "vac>v10", "label": "clean up"}, "text": "Dead versions pile up and are cleaned up by autovacuum, a process that runs automatically in the background."}
  ]
}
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

```anim
{
  "title": "A reads the stock twice, B changes it in between",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaction A"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "b", "label": "Transaction B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`BEGIN`", "id": "begin"},
    {"from": "a", "to": "db", "label": "`SELECT stock`", "id": "r1"},
    {"from": "db", "to": "a", "label": "10", "dashed": true, "id": "g1"},
    {"from": "b", "to": "db", "label": "`UPDATE stock = 8; COMMIT`", "id": "bupd"},
    {"from": "a", "to": "db", "label": "`SELECT stock`", "id": "r2"},
    {"from": "db", "to": "a", "label": "`READ COMMITTED`: 8", "dashed": true, "id": "rc"},
    {"from": "db", "to": "a", "label": "`REPEATABLE READ`: 10", "dashed": true, "id": "rr"}
  ],
  "steps": [
    {"edges": ["begin"], "token": {"edge": "begin", "label": "BEGIN"}, "text": "A starts a transaction with `BEGIN`."},
    {"edges": ["r1", "g1"], "token": {"edge": "g1", "label": "10"}, "text": "A reads the stock: 10."},
    {"edges": ["bupd"], "token": {"edge": "bupd", "label": "COMMIT"}, "text": "In between, B changes the stock to 8 and commits."},
    {"edges": ["r2"], "token": {"edge": "r2", "label": "SELECT"}, "text": "A reads the stock again in the same transaction."},
    {"edges": ["rc"], "token": {"edge": "rc", "label": "8"}, "text": "`READ COMMITTED` (the default): each statement sees data committed when it started, so A gets 8."},
    {"edges": ["rr"], "token": {"edge": "rr", "label": "10"}, "text": "`REPEATABLE READ`: the whole transaction sees the same snapshot, so A still gets 10."}
  ]
}
```

**Important:** because the default is `READ COMMITTED`, two identical `SELECT`s in one transaction can return different results. So the pattern "read stock → check it is enough → subtract stock" is **not safe** with a transaction alone. Two requests can both read a stock of 10 and both subtract. This pattern still needs `FOR UPDATE` or a conditional update (covered below).

## Row locks

The basics are the same as in MySQL. Read it in [MySQL chapter 12, Transactions & Locking](#mysql--transaction-lock), sections *`SELECT ... FOR UPDATE`* and *Kinds of locks*.

What is different in PostgreSQL:

- `FOR UPDATE`, `FOR SHARE`, `NOWAIT`, and `SKIP LOCKED` are the same as in MySQL. PostgreSQL has two extra lock strengths. Both are rarely written by hand:
  - `FOR NO KEY UPDATE`: like `FOR UPDATE`, but inserts into child tables that reference this row are still allowed. Used automatically by an `UPDATE` that does not change the key.
  - `FOR KEY SHARE`: only blocks deletes and key changes. Used automatically by foreign key checks.
- A `SKIP LOCKED` job queue can be written as **one statement**. It takes a job and marks it `processing` atomically (it can't be interrupted halfway). Two workers will never get the same job.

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

### How a job queue works: `SKIP LOCKED` and `RETURNING`

**The problem:** a `jobs` table holds work to do (send an email, build a report), and several workers run **at the same time**. Each worker must take a **different** job. Two workers must never send the same email twice.

**The analogy:** the order queue in a restaurant kitchen. Cook A takes the top order slip and sticks a "being cooked" note on it. Cook B arrives at the same second, sees the slip already has a note, so he **doesn't wait** and takes the next slip right away.

- `FOR UPDATE` = sticking a "taken" note on that job (locking its row).
- `SKIP LOCKED` = if another worker already holds the job, **skip it** and take the next one.
- `RETURNING *` = once the job is marked, **send the job's data straight back** to the worker, so the worker knows which job it got.

**Data:**

`jobs`

| id | status | payload |
| --- | --- | --- |
| 1 | pending | send email to Budi |
| 2 | pending | send email to Sari |
| 3 | pending | build the daily report |

Worker A and Worker B run the query above **at the same moment**:

```anim
{
  "title": "Two workers take a job at the same moment",
  "layout": "sequence",
  "nodes": [
    {"id": "wa", "label": "Worker A"},
    {"id": "db", "label": "`jobs` table"},
    {"id": "wb", "label": "Worker B"}
  ],
  "edges": [
    {"from": "wa", "to": "db", "label": "find `pending`", "id": "afind"},
    {"from": "db", "to": "db", "label": "id 1 locked by A", "id": "alock"},
    {"from": "wb", "to": "db", "label": "find `pending`", "id": "bfind"},
    {"from": "db", "to": "db", "label": "id 1 skipped, id 2 locked by B", "id": "block"},
    {"from": "wa", "to": "db", "label": "id 1 → `processing`", "id": "aupd"},
    {"from": "wb", "to": "db", "label": "id 2 → `processing`", "id": "bupd"},
    {"from": "db", "to": "wa", "label": "`RETURNING`: job 1", "dashed": true, "id": "aret"},
    {"from": "db", "to": "wb", "label": "`RETURNING`: job 2", "dashed": true, "id": "bret"}
  ],
  "steps": [
    {"edges": ["afind"], "token": {"edge": "afind", "label": "SKIP LOCKED"}, "text": "Worker A looks for the earliest `pending` job: id 1."},
    {"nodes": ["db"], "edges": ["alock"], "text": "Worker A locks job 1 (`FOR UPDATE`)."},
    {"edges": ["bfind"], "token": {"edge": "bfind", "label": "SKIP LOCKED"}, "text": "At the same moment, Worker B also looks for the earliest `pending` job."},
    {"nodes": ["db"], "edges": ["block"], "text": "Id 1 is locked by A, so it is skipped (`SKIP LOCKED`); B takes id 2 and locks it."},
    {"edges": ["aupd", "bupd"], "text": "Each one changes its job to `processing`."},
    {"edges": ["aret"], "token": {"edge": "aret", "label": "job 1"}, "text": "`RETURNING` sends job 1 back to Worker A."},
    {"edges": ["bret"], "token": {"edge": "bret", "label": "job 2"}, "text": "`RETURNING` sends job 2 back to Worker B; job 3 stays `pending`."}
  ]
}
```

**Result** received by Worker A:

| id | status | payload | started_at |
| --- | --- | --- | --- |
| 1 | processing | send email to Budi | 2026-03-01 10:00:00 |

Worker B receives job 2. Job 3 stays `pending` and waits for the next worker. When there are no jobs left, the query returns 0 rows, which means the worker can rest for a moment and try again.

**Without `SKIP LOCKED`:** Worker B sees that id 1 is locked, then **waits** until Worker A is done. The workers end up queuing one by one, while jobs 2 and 3 sit idle. Once Worker A commits, PostgreSQL re-checks id 1. Since id 1 is no longer `pending`, that row is skipped and Worker B still gets job 2. So the result is correct, but Worker B wastes time waiting. In a test where Worker A committed after 2 seconds, Worker B was held for about 1.5 seconds before getting job 2.

```anim
{
  "title": "Without SKIP LOCKED: Worker B waits",
  "layout": "sequence",
  "nodes": [
    {"id": "wa", "label": "Worker A"},
    {"id": "db", "label": "`jobs` table"},
    {"id": "wb", "label": "Worker B"}
  ],
  "edges": [
    {"from": "wa", "to": "db", "label": "lock id 1", "id": "alock"},
    {"from": "wb", "to": "db", "label": "wants id 1", "id": "bwant"},
    {"from": "wb", "to": "wb", "label": "waits", "id": "bwait"},
    {"from": "wa", "to": "db", "label": "`COMMIT`", "id": "acommit"},
    {"from": "db", "to": "db", "label": "id 1 no longer `pending`", "id": "recheck"},
    {"from": "db", "to": "wb", "label": "job 2", "dashed": true, "id": "bgot"}
  ],
  "steps": [
    {"edges": ["alock"], "token": {"edge": "alock", "label": "FOR UPDATE"}, "text": "Worker A locks job 1."},
    {"edges": ["bwant", "bwait"], "text": "Without `SKIP LOCKED`, Worker B sees id 1 is locked and waits, while jobs 2 and 3 sit idle."},
    {"edges": ["acommit"], "token": {"edge": "acommit", "label": "COMMIT"}, "text": "In the test, Worker A commits after 2 seconds."},
    {"nodes": ["db"], "edges": ["recheck"], "text": "PostgreSQL re-checks id 1; since it is no longer `pending`, that row is skipped."},
    {"edges": ["bgot"], "token": {"edge": "bgot", "label": "job 2"}, "text": "Worker B still gets job 2, but it was held for about 1.5 seconds."}
  ]
}
```

**Without `RETURNING`:** the `UPDATE` only reports "1 row changed". The worker doesn't know **which job** it got, because the id was picked inside the subquery. It would have to guess with another `SELECT`, and between those two queries another worker could change the data.

In MySQL, this pattern has to be a transaction with two steps: `SELECT ... FOR UPDATE SKIP LOCKED` to get the id, then `UPDATE ... WHERE id = ?`. The reason is that MySQL has no `RETURNING` and does not allow a subquery on the table being `UPDATE`d. In PostgreSQL, the single statement above is enough. `RETURNING` itself is covered fully in chapter 16.

### Conditional update + `RETURNING`

The basics are the same as in MySQL. Read it in [MySQL chapter 12, Transactions & Locking](#mysql--transaction-lock), section *An alternative without `SELECT ... FOR UPDATE`: a conditional update*.

What is different in PostgreSQL:

- Add `RETURNING stock` at the end of the `UPDATE`. If it works, the remaining stock comes back right away.
- If no row comes back, there is not enough stock.

```sql
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2   -- the check happens together with the change
RETURNING stock;              -- no rows = not enough stock
```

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

```anim
{
  "title": "ALTER TABLE waits, and every other query queues behind it",
  "layout": "flow",
  "nodes": [
    {"id": "old", "label": "long transaction", "sub": "not finished"},
    {"id": "alter", "label": "`ALTER TABLE`", "sub": "`ACCESS EXCLUSIVE`"},
    {"id": "q", "label": "new queries", "sub": "`SELECT` / `UPDATE`"}
  ],
  "edges": [
    {"from": "alter", "to": "old", "label": "waits"},
    {"from": "q", "to": "alter", "label": "queue"}
  ],
  "steps": [
    {"nodes": ["old"], "text": "A long transaction is using the `products` table and has not finished."},
    {"nodes": ["alter"], "edges": ["alter>old"], "text": "`ALTER TABLE products ...` needs the `ACCESS EXCLUSIVE` lock, so it waits for that transaction to finish."},
    {"nodes": ["q"], "edges": ["q>alter"], "text": "Every new `SELECT`/`UPDATE` on `products` queues up behind the `ALTER`."},
    {"nodes": ["old", "alter", "q"], "text": "So the application looks \"hung\"."},
    {"nodes": ["alter"], "text": "With `SET lock_timeout = '3s'`, `ALTER` gives up if it cannot get the lock within 3 seconds, and the queue behind it is free again."}
  ]
}
```

That is why production migrations usually start with `SET lock_timeout = '3s'`. If the lock isn't obtained within 3 seconds, the `ALTER` gives up (freeing the queue behind it), and it is retried later.

## Deadlocks and inspecting locks

The basics are the same as in MySQL. Read it in [MySQL chapter 12, Transactions & Locking](#mysql--transaction-lock), section *Deadlock*.

What is different in PostgreSQL:

The error message looks like this:

```text
ERROR: deadlock detected
DETAIL: Process 123 waits for ShareLock on transaction 456; blocked by process 789.
```

If a query looks stuck, use `pg_stat_activity` and `pg_blocking_pids` to see which process is blocking which:

```sql
-- who is blocking whom
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;   -- only processes that are waiting

SELECT pg_cancel_backend(789);      -- cancel the query in that process
SELECT pg_terminate_backend(789);   -- terminate its connection
```

- `pg_cancel_backend` only cancels the running query. The connection stays alive.
- `pg_terminate_backend` is harsher. The connection is closed, and its transaction is rolled back automatically.
