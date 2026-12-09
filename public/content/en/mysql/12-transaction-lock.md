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

```text
Request A: SELECT stock → 1
Request B: SELECT stock → 1
Request A: stock 1 >= 1, UPDATE stock = 0, create order
Request B: stock 1 >= 1, UPDATE stock = 0, create order   ← item sold twice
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

```text
Request A: SELECT ... FOR UPDATE → stock 1, row locked
Request B: SELECT ... FOR UPDATE → waits (A holds the lock)
Request A: UPDATE stock, create order, COMMIT → lock released
Request B: continues, reads stock 0 → not enough stock, reject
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

```text
Transaction A: locks row 1, then waits for row 2
Transaction B: locks row 2, then waits for row 1
→ A waits for B, B waits for A, forever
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

## Summary

| Need | Use |
| --- | --- |
| several statements must all succeed or all be cancelled | `START TRANSACTION` ... `COMMIT` / `ROLLBACK` |
| read, then change based on that value (stock, balance, coupon) | `SELECT ... FOR UPDATE` inside a transaction |
| reduce stock/balance with a simple condition | one `UPDATE ... WHERE stock >= n`, check affected rows |
| many workers picking different jobs | `FOR UPDATE SKIP LOCKED` |
| avoiding deadlocks | lock in the same order, short transactions, be ready to retry |
