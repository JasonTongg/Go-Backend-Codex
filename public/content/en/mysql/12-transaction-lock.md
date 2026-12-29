This chapter covers two things that keep data correct when many things happen at once:

- **Transaction**: groups several statements into one package. There are only two possible outcomes: **everything succeeds**, or **nothing is saved at all**.
- **Lock**: stops two transactions from changing the same data at the same time and breaking it. The classic example: two people buying the last item in the same second.

## Why transactions are needed

Take a transfer of 100 from merchant 1 to merchant 2. There are two steps:

```text
1. subtract 100 from merchant 1's balance
2. add 100 to merchant 2's balance
```

If the server crashes after step 1 but before step 2, the 100 simply disappears. With a transaction, both steps are treated as one package: if step 2 fails, step 1 is cancelled too.

## ACID

ACID is the four properties a transaction guarantees. No need to memorise them, but the term comes up a lot.

| Property | Meaning | Example |
| --- | --- | --- |
| **Atomicity** | all or nothing | deduct the buyer's balance **and** add to the seller's balance. If either fails, both are cancelled |
| **Consistency** | data always satisfies the rules (constraints) | the balance is never negative if there is a `CHECK (balance >= 0)` |
| **Isolation** | transactions running at the same time do not interfere with each other | two checkouts do not read the same stock and both sell it |
| **Durability** | committed data is not lost even if the server crashes | after `COMMIT`, the data is safe on disk |

## Basic commands

The three main commands:

- `START TRANSACTION` (or `BEGIN`): start the package.
- `COMMIT`: save all changes permanently.
- `ROLLBACK`: cancel all changes since `START TRANSACTION`.

```sql
START TRANSACTION;   -- start the transaction package (or BEGIN)

UPDATE merchants SET balance = balance - 100 WHERE id = 1;  -- take 100 from merchant 1
UPDATE merchants SET balance = balance + 100 WHERE id = 2;  -- give 100 to merchant 2

COMMIT;              -- save permanently
-- or
ROLLBACK;            -- undo everything since START TRANSACTION
```

Try it yourself: insert data, look at it, then cancel.

```sql
-- try an insert, then undo it
START TRANSACTION;  -- start a transaction
-- add one test payment
INSERT INTO payments (merchant_id, customer_id, reference, amount) VALUES (1, 1, 'PAY-TEST', 1000);
SELECT * FROM payments WHERE reference = 'PAY-TEST'; -- check: new row visible in this session
ROLLBACK;           -- undo the insert
SELECT * FROM payments WHERE reference = 'PAY-TEST'; -- check again: the row is gone
```

Until it is committed, the new data is only visible in the session (connection) that created it. After `ROLLBACK`, it is gone as if it never existed.

## Autocommit

By default `autocommit = 1`. That means every statement written **outside** `START TRANSACTION` is committed on its own right away. So a normal `UPDATE` without a transaction is saved permanently at once and cannot be rolled back.

```sql
SELECT @@autocommit;  -- see the autocommit setting: 1 = on, 0 = off
SET autocommit = 0;  -- every statement waits for a manual COMMIT/ROLLBACK (rarely used)
```

## Savepoint (rarely used)

A **savepoint** is a checkpoint in the middle of a transaction, like a "save game". If something goes wrong, you can go back to that point without cancelling the whole transaction.

```sql
START TRANSACTION;                                              -- start a transaction
INSERT INTO orders (user_id, total_amount) VALUES (2, 100000);  -- create a new order
SAVEPOINT after_order;                                          -- mark a checkpoint here

INSERT INTO order_details (...) VALUES (...);  -- e.g. it fails / is wrong
ROLLBACK TO SAVEPOINT after_order;              -- undo only the details

COMMIT;                                          -- the order is still saved
```

In this example the order stays saved; only the details are cancelled.

## Statements that cannot be rolled back

**DDL** is the statements that change table structure, such as `CREATE TABLE`, `ALTER TABLE`, `DROP`, `TRUNCATE`, and `CREATE INDEX`. They do an **implicit commit** (an automatic commit you did not ask for):

- The running transaction is committed right then.
- The DDL statement itself cannot be undone either.

So do not mix DDL into the middle of a data transaction.

## Locks in InnoDB

InnoDB (MySQL's default storage engine) locks **per row** (row-level lock), not the whole table. So two transactions changing different rows can run at the same time.

| Situation | Result |
| --- | --- |
| Session A `UPDATE`s row id=1 (not committed), session B `UPDATE`s row id=1 | B **waits** until A commits/rolls back |
| Session A `UPDATE`s row id=1, session B `UPDATE`s row id=2 | both run, no waiting |
| Session A `UPDATE`s row id=1, session B does a plain `SELECT` of row id=1 | B does not wait; it reads the version **before** A's change (snapshot) |

The **snapshot** in the last row means a "photo" of the data at some moment. A plain `SELECT` reads the latest committed photo, so it does not have to wait for the lock.

If B waits too long, you get the error `Lock wait timeout exceeded` (the limit is set by `innodb_lock_wait_timeout`, default 50 seconds).

Important: row locks use indexes. If the column in `WHERE` has no index, for example `UPDATE ... WHERE column_without_index = ...`, MySQL has to check many rows and may lock far more rows than needed.

## `SELECT ... FOR UPDATE`

A plain `SELECT` **locks nothing**. Adding `FOR UPDATE` **locks the rows it reads until the transaction ends**. Other transactions that want to change those rows, or also `FOR UPDATE` the same rows, must wait.

### The problem: two people buying the last item

Only 1 item is left in stock. Two people click "Buy" in the same second. Without a lock, this can happen (called a *lost update*):

```anim
{
  "title": "Without a lock: two requests buy the last item",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Request A"},
    {"id": "db", "label": "MySQL"},
    {"id": "b", "label": "Request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`SELECT stock`", "id": "a-read"},
    {"from": "db", "to": "a", "label": "1", "dashed": true, "id": "a-got"},
    {"from": "b", "to": "db", "label": "`SELECT stock`", "id": "b-read"},
    {"from": "db", "to": "b", "label": "1", "dashed": true, "id": "b-got"},
    {"from": "a", "to": "db", "label": "`UPDATE stock = 0`", "id": "a-upd"},
    {"from": "b", "to": "db", "label": "`UPDATE stock = 0`", "id": "b-upd"},
    {"from": "db", "to": "db", "label": "sold twice", "id": "twice"}
  ],
  "steps": [
    {"edges": ["a-read", "a-got"], "token": {"edge": "a-got", "label": "stock 1"}, "text": "Only 1 item is left; Request A reads the stock and gets 1."},
    {"edges": ["b-read", "b-got"], "token": {"edge": "b-got", "label": "stock 1"}, "text": "Request B reads the stock before A has reduced it, so B also gets 1."},
    {"edges": ["a-upd"], "token": {"edge": "a-upd", "label": "UPDATE"}, "text": "Request A: stock 1 >= 1, so A runs `UPDATE stock = 0` and creates an order."},
    {"edges": ["b-upd"], "token": {"edge": "b-upd", "label": "UPDATE"}, "text": "Request B also thinks there is enough stock (1 >= 1), so B also runs `UPDATE stock = 0` and creates an order."},
    {"nodes": ["db"], "edges": ["twice"], "text": "The item is sold twice; this is called a lost update."}
  ]
}
```

Both requests read stock 1 before either had a chance to reduce it, so both think there is enough stock.

### The fix: lock the row when reading it

Wrap the read-check-change steps in one transaction, and read the stock with `FOR UPDATE`:

```sql
START TRANSACTION;  -- start a transaction

-- read the stock and lock the row until COMMIT
SELECT stock FROM products WHERE id = 1 FOR UPDATE;   -- the second request waits here

-- the application checks: stock >= quantity?
UPDATE products SET stock = stock - 2 WHERE id = 1;  -- reduce the stock
INSERT INTO orders (...) VALUES (...);               -- record the order

COMMIT;  -- lock released, only now does the second request read the reduced stock
```

Now the order is:

```anim
{
  "title": "With FOR UPDATE: the second request waits",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Request A"},
    {"id": "db", "label": "MySQL"},
    {"id": "b", "label": "Request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`SELECT ... FOR UPDATE`", "id": "a-lock"},
    {"from": "db", "to": "a", "label": "stock 1", "dashed": true, "id": "a-got"},
    {"from": "db", "to": "db", "label": "row locked by A", "id": "locked"},
    {"from": "b", "to": "db", "label": "`SELECT ... FOR UPDATE`", "id": "b-lock"},
    {"from": "b", "to": "b", "label": "waits", "id": "b-wait"},
    {"from": "a", "to": "db", "label": "`UPDATE`, order, `COMMIT`", "id": "a-commit"},
    {"from": "db", "to": "db", "label": "lock released", "id": "free"},
    {"from": "db", "to": "b", "label": "stock 0", "dashed": true, "id": "b-got"},
    {"from": "b", "to": "b", "label": "not enough stock, reject", "id": "b-no"}
  ],
  "steps": [
    {"edges": ["a-lock"], "token": {"edge": "a-lock", "label": "FOR UPDATE"}, "text": "Request A reads the stock with `SELECT ... FOR UPDATE` inside a transaction."},
    {"nodes": ["db"], "edges": ["a-got", "locked"], "token": {"edge": "a-got", "label": "stock 1"}, "text": "The stock is 1, and the row is locked until A's transaction ends."},
    {"edges": ["b-lock", "b-wait"], "token": {"edge": "b-lock", "label": "FOR UPDATE"}, "text": "Request B also runs `SELECT ... FOR UPDATE` on the same row, so B waits because A holds the lock."},
    {"edges": ["a-commit"], "token": {"edge": "a-commit", "label": "COMMIT"}, "text": "Request A reduces the stock, creates the order, then runs `COMMIT`."},
    {"nodes": ["db"], "edges": ["free"], "text": "After `COMMIT`, the lock is released."},
    {"edges": ["b-got"], "token": {"edge": "b-got", "label": "stock 0"}, "text": "Only now does Request B continue, and it reads the reduced stock: 0."},
    {"nodes": ["b"], "edges": ["b-no"], "text": "Not enough stock, so B rejects the order; like a queue at a checkout, one person is served at a time."}
  ]
}
```

Like a queue at a checkout: only one person is served at a time for the same item.

Other uses: deducting a wallet balance, using a coupon that can only be used once, generating sequential invoice numbers.

### Kinds of locks

| Clause | Effect |
| --- | --- |
| `FOR UPDATE` | exclusive lock: other transactions cannot change or lock that row |
| `FOR SHARE` (formerly `LOCK IN SHARE MODE`) | shared lock: others may read with `FOR SHARE`, but not change it |
| `FOR UPDATE NOWAIT` | errors immediately if the row is locked, without waiting |
| `FOR UPDATE SKIP LOCKED` | skips locked rows. Good for job queues: many workers pick different jobs |

Examples of the items in the table above (all run inside a transaction):

```sql
START TRANSACTION;  -- start the transaction

-- shared lock: others may read with FOR SHARE, but not change it
SELECT stock FROM products WHERE id = 1 FOR SHARE;

-- same as FOR SHARE, old syntax (before MySQL 8.0)
SELECT stock FROM products WHERE id = 1 LOCK IN SHARE MODE;

-- don't wait: error right away if the row is locked
SELECT stock FROM products WHERE id = 1 FOR UPDATE NOWAIT;

COMMIT;  -- release all locks
```

`SKIP LOCKED` example: a `jobs` table holds work to be processed, and several workers (processing programs) run at the same time. Each worker takes a job that is **not locked** by another worker, so no job is done twice:

```sql
-- a worker takes 1 job not yet taken by another worker
START TRANSACTION;  -- start a transaction
-- take the oldest pending job, skipping jobs locked by other workers
SELECT id FROM jobs WHERE status = 'pending' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED;
UPDATE jobs SET status = 'processing' WHERE id = ?;  -- mark that job as being processed
COMMIT;             -- save and release the lock
```

### An alternative without `SELECT ... FOR UPDATE`: a conditional update

For simple cases, one `UPDATE` with a condition is enough. A single `UPDATE` statement is already atomic (it cannot be interrupted halfway):

```sql
-- reduce stock by 2, but only if there is still enough
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2;
-- affected rows = 1 → success; 0 → not enough stock
```

Check the **affected rows** (the number of rows changed) in the application. If it is 0, the `stock >= 2` condition was not met, so there was not enough stock.

## Deadlock

A **deadlock** is a waiting loop that never ends:

```anim
{
  "title": "Deadlock: A and B wait for each other",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaction A"},
    {"id": "db", "label": "InnoDB"},
    {"id": "b", "label": "Transaction B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "lock row 1", "id": "a1"},
    {"from": "b", "to": "db", "label": "lock row 2", "id": "b2"},
    {"from": "a", "to": "db", "label": "wants row 2", "id": "a2"},
    {"from": "a", "to": "a", "label": "waits for B", "id": "a-wait"},
    {"from": "b", "to": "db", "label": "wants row 1", "id": "b1"},
    {"from": "b", "to": "b", "label": "waits for A", "id": "b-wait"},
    {"from": "db", "to": "db", "label": "deadlock: one transaction cancelled", "id": "detect"}
  ],
  "steps": [
    {"edges": ["a1"], "token": {"edge": "a1", "label": "lock"}, "text": "Transaction A locks row 1."},
    {"edges": ["b2"], "token": {"edge": "b2", "label": "lock"}, "text": "Transaction B locks row 2."},
    {"edges": ["a2", "a-wait"], "text": "A then waits for row 2, which B has locked."},
    {"edges": ["b1", "b-wait"], "text": "B then waits for row 1, which A has locked."},
    {"nodes": ["a", "b"], "text": "A waits for B and B waits for A, forever; like two cars facing each other on a narrow road."},
    {"nodes": ["db"], "edges": ["detect"], "text": "InnoDB detects this and cancels one of the transactions with the error `Deadlock found when trying to get lock`."}
  ]
}
```

Like two cars facing each other on a narrow road where neither will back up. InnoDB detects this and cancels one of the transactions with the error:

```text
Deadlock found when trying to get lock; try restarting transaction
```

How to reduce deadlocks:

- Lock rows in the **same order** in all code. For example, when transferring balance between two accounts, always lock the smaller id first.
- Keep transactions as short as possible. Do not call external APIs or wait for user input in the middle of a transaction.
- The application must be ready to **retry** a transaction that failed because of a deadlock.
- `SHOW ENGINE INNODB STATUS` shows the last deadlock for analysis.

## Isolation levels (advanced)

The **isolation level** controls how much one transaction can "see" of changes from other transactions running at the same time. The stricter the level, the fewer read problems, but the more waiting.

The three read problems that can happen:

- **Dirty read**: reading data another transaction has **not committed yet**. If that transaction then rolls back, we have read data that never really existed.
- **Non-repeatable read**: reading the same row twice in one transaction and getting **different** results (because another transaction changed it and committed in between).
- **Phantom read**: running the same query twice and getting a **different number of rows** (because another transaction added or deleted rows).

| Level | Dirty read | Non-repeatable read | Phantom read |
| --- | --- | --- | --- |
| `READ UNCOMMITTED` | possible | possible | possible |
| `READ COMMITTED` | no | possible | possible |
| `REPEATABLE READ` (**InnoDB default**) | no | no | mostly prevented |
| `SERIALIZABLE` | no | no | no |

```anim
{
  "title": "Dirty read: reading uncommitted data",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaction A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Transaction B"}
  ],
  "edges": [
    {"from": "b", "to": "db", "label": "change data, no commit yet", "id": "b-upd"},
    {"from": "a", "to": "db", "label": "read that data", "id": "a-read"},
    {"from": "db", "to": "a", "label": "not committed", "dashed": true, "id": "a-got"},
    {"from": "b", "to": "db", "label": "`ROLLBACK`", "id": "b-rb"},
    {"from": "a", "to": "a", "label": "data that never existed", "id": "a-note"}
  ],
  "steps": [
    {"edges": ["b-upd"], "token": {"edge": "b-upd", "label": "UPDATE"}, "text": "Transaction B changes data but has not committed yet."},
    {"edges": ["a-read", "a-got"], "token": {"edge": "a-got", "label": "uncommitted"}, "text": "Transaction A reads that uncommitted data: a dirty read."},
    {"edges": ["b-rb"], "token": {"edge": "b-rb", "label": "ROLLBACK"}, "text": "Transaction B then rolls back, so its change is cancelled."},
    {"nodes": ["a"], "edges": ["a-note"], "text": "A has read data that never really existed; only `READ UNCOMMITTED` allows this."}
  ]
}
```

```anim
{
  "title": "Non-repeatable read: same row, different result",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaction A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Transaction B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "read the row", "id": "a-r1"},
    {"from": "db", "to": "a", "label": "old value", "dashed": true, "id": "a-g1"},
    {"from": "b", "to": "db", "label": "change it, `COMMIT`", "id": "b-upd"},
    {"from": "a", "to": "db", "label": "read again", "id": "a-r2"},
    {"from": "db", "to": "a", "label": "different value", "dashed": true, "id": "a-g2"}
  ],
  "steps": [
    {"edges": ["a-r1", "a-g1"], "token": {"edge": "a-g1", "label": "old value"}, "text": "Transaction A reads a row."},
    {"edges": ["b-upd"], "token": {"edge": "b-upd", "label": "COMMIT"}, "text": "In between, transaction B changes that row and commits."},
    {"edges": ["a-r2", "a-g2"], "token": {"edge": "a-g2", "label": "different value"}, "text": "A reads the same row again in the same transaction and gets a different result."},
    {"nodes": ["a"], "text": "This can happen under `READ COMMITTED`; `REPEATABLE READ` (the InnoDB default) prevents it."}
  ]
}
```

```anim
{
  "title": "Phantom read: same query, different row count",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaction A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Transaction B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "run the query", "id": "a-q1"},
    {"from": "db", "to": "a", "label": "some rows", "dashed": true, "id": "a-n1"},
    {"from": "b", "to": "db", "label": "add a row, `COMMIT`", "id": "b-ins"},
    {"from": "a", "to": "db", "label": "the same query", "id": "a-q2"},
    {"from": "db", "to": "a", "label": "different row count", "dashed": true, "id": "a-n2"}
  ],
  "steps": [
    {"edges": ["a-q1", "a-n1"], "token": {"edge": "a-n1", "label": "rows"}, "text": "Transaction A runs a query and gets some rows."},
    {"edges": ["b-ins"], "token": {"edge": "b-ins", "label": "INSERT"}, "text": "Transaction B adds (or deletes) rows and commits."},
    {"edges": ["a-q2", "a-n2"], "token": {"edge": "a-n2", "label": "rows"}, "text": "A runs the same query again and gets a different number of rows."},
    {"nodes": ["a"], "text": "`REPEATABLE READ` prevents most of it; `SERIALIZABLE` prevents it completely."}
  ]
}
```

How to see and change the isolation level for the current connection:

```sql
SELECT @@transaction_isolation;                          -- see the isolation level in use now
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;  -- switch this connection to READ COMMITTED

-- the other levels from the table above
SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;  -- may read data not yet committed
SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;      -- strictest, the most waiting
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;   -- back to the InnoDB default
```

**What to remember about the default level (`REPEATABLE READ`):** inside one transaction, a plain `SELECT` always sees the same snapshot (photo), taken when the first `SELECT` ran. Changes committed by other transactions after that are not visible.

So if you want to **change data based on a value you read** (for example check stock, then reduce it), read it with `FOR UPDATE`. That way you get the latest value, and the row is locked at the same time.

## Trying locks with two sessions

The easiest way to understand locks is to try them. Open two tabs in MySQL Workbench (or two `mysql` terminals) and run these in turn:

```sql
-- Session A
START TRANSACTION;                                         -- start a transaction
UPDATE merchants SET balance = balance + 10 WHERE id = 1;  -- change balance; row id=1 is now locked
-- not committed yet

-- Session B
UPDATE merchants SET balance = balance + 20 WHERE id = 1;  -- same row: hangs (waiting)

-- Session A
COMMIT;    -- save and release the lock; session B continues immediately
```

Notice: the `UPDATE` in session B does not finish (it hangs) until session A runs `COMMIT`.

```anim
{
  "title": "Two sessions change the same row",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Session A"},
    {"id": "db", "label": "MySQL"},
    {"id": "b", "label": "Session B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`UPDATE ... id = 1`", "id": "a-upd"},
    {"from": "db", "to": "db", "label": "row id=1 locked", "id": "locked"},
    {"from": "b", "to": "db", "label": "`UPDATE ... id = 1`", "id": "b-upd"},
    {"from": "b", "to": "b", "label": "hangs", "id": "b-hang"},
    {"from": "a", "to": "db", "label": "`COMMIT`", "id": "a-commit"},
    {"from": "db", "to": "b", "label": "continues", "dashed": true, "id": "b-go"}
  ],
  "steps": [
    {"edges": ["a-upd"], "token": {"edge": "a-upd", "label": "UPDATE"}, "text": "Session A starts a transaction and runs `UPDATE` on row id=1, but does not commit yet."},
    {"nodes": ["db"], "edges": ["locked"], "text": "Row id=1 is now locked."},
    {"edges": ["b-upd", "b-hang"], "token": {"edge": "b-upd", "label": "UPDATE"}, "text": "Session B runs `UPDATE` on the same row, so the command hangs (waits)."},
    {"edges": ["a-commit"], "token": {"edge": "a-commit", "label": "COMMIT"}, "text": "Session A runs `COMMIT`: the change is saved and the lock is released."},
    {"nodes": ["b"], "edges": ["b-go"], "token": {"edge": "b-go", "label": "go"}, "text": "Session B continues immediately, and its `UPDATE` finishes."}
  ]
}
```

## Summary

| Need | Use |
| --- | --- |
| several statements must all succeed or all be cancelled | `START TRANSACTION` ... `COMMIT` / `ROLLBACK` |
| read, then change based on that value (stock, balance, coupon) | `SELECT ... FOR UPDATE` inside a transaction |
| reduce stock/balance with a simple condition | one `UPDATE ... WHERE stock >= n`, check affected rows |
| many workers picking different jobs | `FOR UPDATE SKIP LOCKED` |
| avoiding deadlocks | lock in the same order, short transactions, be ready to retry |
