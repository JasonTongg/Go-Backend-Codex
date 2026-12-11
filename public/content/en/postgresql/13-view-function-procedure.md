This chapter covers three ways to store SQL logic inside the database, so you don't have to rewrite it in every query:

- **View**: a `SELECT` query saved under a name, then used like a table.
- **Function**: code that takes input and returns a result, and can be called inside a `SELECT`.
- **Procedure**: code run with `CALL`, usually for processes that change data.

Views in PostgreSQL are similar to MySQL, plus there are **materialized views** (views whose result is stored, covered in chapter 16). Functions and procedures are written in **PL/pgSQL** (PostgreSQL's built-in programming language, with `IF`, loops, and variables) or in plain SQL. The body is wrapped in `$$ ... $$`, so you don't need `DELIMITER` like in MySQL.

The PostgreSQL-only features related to this chapter, namely materialized views, volatility, and functions that return a table, are covered in chapter 16 (PostgreSQL-Only Features).

## Views

A **view** is a query saved under a name. Once created, `SELECT * FROM vw_rekap_penjualan` is the same as running the join query inside it. The data is not stored. The original query runs again every time the view is read.

How to create, change, and drop a view:

```sql
-- save the "orders + buyer name" query as a view
CREATE VIEW vw_rekap_penjualan AS
SELECT o.id AS order_id, o.ordered_at, u.name, o.status, o.total_amount
FROM orders o JOIN users u ON u.id = o.user_id;   -- pair each order with the user who placed it

CREATE OR REPLACE VIEW vw_rekap_penjualan AS ...;   -- change view; may only ADD columns at the end
DROP VIEW IF EXISTS vw_rekap_penjualan;             -- drop the view, no error if it doesn't exist
DROP VIEW vw_rekap_penjualan CASCADE;               -- also drops other views that depend on it
```

Things that are different or worth watching in PostgreSQL:

- **`CREATE OR REPLACE VIEW` is limited.** It may only **add columns at the end**. It can't remove columns, rename columns, or change column types. For changes like that, run `DROP VIEW` and then `CREATE VIEW` again. Do it inside a transaction to be safe (remember, in PostgreSQL DDL can be rolled back).
- **The tables under a view get their structure "locked" too.** While the view exists, the tables it uses can't be dropped, and the column types it uses can't be changed. The error is: `cannot alter type of a column used by a view or rule`. The fix: drop the view first, change the table, then create the view again.
- **Simple views can be changed directly.** A view that reads from a single table with no joins/aggregates is automatically updatable with `UPDATE`/`INSERT`/`DELETE`, and the changes go into the original table. `WITH CHECK OPTION` (rejects changes that would make a row fall outside the view's filter) is also available.

## View vs CTE (`WITH`)

Both **give a name to a query**, and that name is then used like a table. The difference is **how long the name lives**.

- A **CTE** is like scratch paper while solving one problem. When the problem is done, the paper is thrown away.
- A **view** is like a formula pinned to the wall. Anyone can use it at any time, until it is taken down (`DROP VIEW`).

```sql
-- CTE: exists only while this query runs
WITH paid AS (
    SELECT * FROM orders WHERE status = 'PAID'   -- orders that are paid
)
SELECT COUNT(*) FROM paid;   -- the next query no longer knows "paid"

-- View: stored in the database, any query can use it
CREATE VIEW vw_paid_orders AS
SELECT * FROM orders WHERE status = 'PAID';      -- orders that are paid

SELECT COUNT(*) FROM vw_paid_orders;             -- used now
SELECT * FROM vw_paid_orders WHERE user_id = 7;  -- tomorrow, from another app, still works
```

| | CTE (`WITH`) | View | Materialized view |
| --- | --- | --- | --- |
| Stored in the database | no, gone when the query finishes | yes, until `DROP VIEW` | yes, until `DROP MATERIALIZED VIEW` |
| Usable by other queries | no, only inside the query where it is written | yes | yes |
| Stores data | no | no, its query runs again every time it is read | **yes**, the result is stored |
| Data always up to date | yes | yes | no, only after `REFRESH` |
| Makes queries faster | not by itself | not by itself | yes, it just reads the stored result |
| Controls access (`GRANT`) | no | yes | yes |
| In Go code | written in the query string, changes together with the code | created once in a migration | created in a migration, then refresh is scheduled |

When to use which:

- **CTE**: the logic is only needed in one query. For example, to break a long query into steps that are easy to read.
- **View**: the same query is reused in many places (reports, dashboards, other applications), or you want to give a user access to only some columns.
- **Materialized view**: the query is heavy and the data may be a little late, for example a daily report.
- They can all be combined: a view's query may use a CTE, and a CTE may read from a view.

## PL/pgSQL function structure

A **function** takes input, runs some logic, then returns a result. You can use it directly in a `SELECT`, like the built-in functions `round()` or `upper()`.

An example function that calculates the net amount (amount minus fee):

```sql
-- create a net-amount function: amount minus fee
CREATE OR REPLACE FUNCTION fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)
RETURNS NUMERIC
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- treat NULL as 0, then subtract
END;
$$;

-- use the function in a query: show the net amount of each payment
SELECT id, amount, fee, fn_net_amount(amount, fee) AS net FROM payments;
```

Its parts:

| Part | Meaning |
| --- | --- |
| `fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)` | the function name and its parameters |
| `RETURNS NUMERIC` | the type of the result |
| `LANGUAGE plpgsql` | the language used inside |
| `IMMUTABLE` | "the same input always gives the same output" (explained in chapter 16, in the Volatility section) |
| `AS $$ ... $$` | the function body |

Notes:

- **`$$ ... $$` (dollar quoting).** Everything between the `$$` marks is treated as one string. So a `;` inside it is not treated as the end of the statement, and you don't need `DELIMITER`. If the body itself contains `$$`, add a tag: `$fn$ ... $fn$`.
- **`CREATE OR REPLACE FUNCTION`** replaces the function body without dropping it first. Exception: if the result type (return type) changes, you must `DROP FUNCTION` first.
- **A function whose body is just one query** can be written with `LANGUAGE sql`, without `BEGIN`/`END`:

```sql
-- the same function, written in plain SQL
CREATE OR REPLACE FUNCTION fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)
RETURNS NUMERIC LANGUAGE sql IMMUTABLE
RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- return the result directly (PG 14+)
```

### `OUT` and `INOUT` parameters

Another way to return several values at once is with `OUT` parameters. Each `OUT` parameter becomes one column in the result:

```sql
-- a function that returns one user's order count and total spent
CREATE OR REPLACE FUNCTION fn_user_stats(p_user_id BIGINT, OUT total_orders BIGINT, OUT total_spent NUMERIC)
LANGUAGE sql STABLE
AS $$
    -- the first column goes into total_orders, the second into total_spent
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0) FROM orders WHERE user_id = p_user_id;
$$;

SELECT * FROM fn_user_stats(2);      -- stats for user 2: columns total_orders | total_spent
```

The difference from MySQL: PostgreSQL has no `@x` session variables. In MySQL, an `OUT` result is put into `@x` and then selected. In PostgreSQL, `OUT` results appear directly as columns.

## PL/pgSQL body

This section covers the "language" inside a function: variables, `IF`, loops. The example below uses `DO $$ ... $$`, a run-once block that doesn't need a function. Handy for trying things out.

```sql
DO $$                                          -- anonymous block: run without creating a function
DECLARE
    v_stock  INTEGER;                          -- holds the product's stock
    v_total  NUMERIC := 0;                     -- running total, starts at 0 (:= assigns a value)
    r        RECORD;                           -- holds one row during the loop
BEGIN
    SELECT stock INTO v_stock FROM products WHERE id = 1;   -- put product 1's stock into v_stock
    IF NOT FOUND THEN                          -- product missing? (FOUND = query got a row)
        RAISE EXCEPTION 'Product % not found', 1;   -- stop with an error
    END IF;

    IF v_stock >= 10 THEN                      -- stock of 10 or more
        RAISE NOTICE 'stock OK: %', v_stock;   -- info message (shown in the pgAdmin Messages tab)
    ELSIF v_stock > 0 THEN                     -- stock 1 to 9 (ELSEIF also works)
        RAISE NOTICE 'stock running low';      -- warn that stock is low
    ELSE                                       -- otherwise: out of stock
        RAISE NOTICE 'out of stock';           -- report that stock is gone
    END IF;

    FOR r IN SELECT id, price FROM products WHERE stock > 0 LOOP   -- loop over query results, no manual cursor
        v_total := v_total + r.price;          -- add up each product's price
    END LOOP;

    FOR i IN 1..5 LOOP                         -- repeat for i = 1 to 5
        CONTINUE WHEN i = 3;                   -- skip the round where i = 3
        EXIT WHEN i = 5;                       -- leave the loop when i = 5
    END LOOP;
END;
$$;
```

Key points from the example above:

- **Variables are declared in the `DECLARE` section, before `BEGIN`.** You assign values with `:=`.
- **`SELECT ... INTO v_stock`** stores the query result in a variable.
- **`FOUND`** is `true` if the last query found or changed at least one row. Use it to check "does the data exist or not".
- **`RAISE NOTICE`** shows an info message (like `print` for debugging). **`RAISE EXCEPTION`** throws an error and stops the process.
- **`FOR r IN SELECT ... LOOP`** repeats for every row of a query result. In MySQL this needs a cursor and a handler written by hand. In PL/pgSQL it takes one line.

Compared with MySQL:

| MySQL | PL/pgSQL |
| --- | --- |
| `DELIMITER //` ... `END //` | `AS $$ ... $$;` |
| `DECLARE v INT;` inside `BEGIN` | `DECLARE` section **before** `BEGIN` |
| `SET v = 1;` | `v := 1;` |
| `ELSEIF` | `ELSIF` (`ELSEIF` is also accepted) |
| `SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '...'` | `RAISE EXCEPTION '...'` |
| cursor + `CONTINUE HANDLER FOR NOT FOUND` | `FOR r IN SELECT ... LOOP` |
| `@session_var` | none (use `OUT` parameters or a table) |

## Error handling

There are two sides: **throwing** an error (stopping the process with a message), and **catching** an error (handling it so the process doesn't stop).

```sql
-- raise an error, % is replaced by the arguments
RAISE EXCEPTION 'Insufficient stock for product % (remaining %)', p_product_id, v_stock
    USING ERRCODE = 'P0001', HINT = 'Reduce the order quantity';   -- add an error code and a hint

-- catch an error
BEGIN
    INSERT INTO categories (name) VALUES (p_name);   -- try to add a new category
EXCEPTION                                            -- if anything above fails, jump here
    WHEN unique_violation THEN                       -- error because the name already exists
        RAISE NOTICE 'category % already exists', p_name;   -- just report it, keep going
    WHEN OTHERS THEN                                 -- any other error
        RAISE;                   -- re-raise (equivalent to RESIGNAL)
END;
```

- In `RAISE EXCEPTION`, each `%` is replaced by the arguments after it, in order. So `'Insufficient stock for product % (remaining %)', 5, 1` becomes `Insufficient stock for product 5 (remaining 1)`.
- A `BEGIN ... EXCEPTION ... END` block is like `try ... catch`. If an error happens in the `BEGIN` part, PostgreSQL jumps to the `EXCEPTION` part and looks for a matching `WHEN`.
- When an error is caught, the changes made **inside that block** are undone automatically (PostgreSQL quietly uses a savepoint). No manual `ROLLBACK` is needed.
- `RAISE;` with no message means "throw the same error again" (the same as `RESIGNAL` in MySQL).

Common error condition names: `unique_violation`, `foreign_key_violation`, `check_violation`, `not_null_violation`, `division_by_zero`, `no_data_found`, `OTHERS` (every other error).

## Stored procedures (PostgreSQL 11+)

What is the difference between a function and a procedure in PostgreSQL?

| | Function | Procedure |
| --- | --- | --- |
| How it is called | inside a `SELECT` | `CALL name(...)` |
| May `COMMIT`/`ROLLBACK` inside | no | **yes** |
| Returns data | yes (a value or a table) | through `INOUT` parameters (or `OUT` since PG 14) |

An example procedure that creates an order: check stock, create the order, create the detail, reduce stock.

```sql
-- create a procedure: order one product and reduce its stock
CREATE OR REPLACE PROCEDURE sp_create_order(
    p_user_id    BIGINT,
    p_product_id BIGINT,
    p_quantity   INT,
    INOUT p_order_id BIGINT DEFAULT NULL    -- the new order id is returned through this
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_price NUMERIC;    -- product price
    v_stock INT;        -- current product stock
BEGIN
    -- get the product's price and stock
    SELECT price, stock INTO v_price, v_stock
    FROM products WHERE id = p_product_id
    FOR UPDATE;                        -- lock the row so other transactions can't change the stock

    IF NOT FOUND THEN                  -- product doesn't exist
        RAISE EXCEPTION 'Product % not found', p_product_id;   -- stop with an error
    END IF;
    IF v_stock < p_quantity THEN       -- stock is less than the quantity ordered
        RAISE EXCEPTION 'Insufficient stock';   -- stop, all changes are cancelled
    END IF;

    -- create the order and store its id in p_order_id
    INSERT INTO orders (user_id, total_amount, status)
    VALUES (p_user_id, v_price * p_quantity, 'PENDING')
    RETURNING id INTO p_order_id;                         -- RETURNING ... INTO, no LAST_INSERT_ID

    -- save the details of the item bought
    INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
    VALUES (p_order_id, p_product_id, v_price, p_quantity);

    UPDATE products SET stock = stock - p_quantity WHERE id = p_product_id;   -- reduce stock
END;
$$;

CALL sp_create_order(2, 5, 2);     -- user 2 orders 2 of product 5; the order id is in the result

-- COMMIT and ROLLBACK inside a procedure (not allowed in a function)
CREATE OR REPLACE PROCEDURE sp_cancel_blocked_user_orders(p_dry_run BOOLEAN DEFAULT false)
LANGUAGE plpgsql
AS $$
BEGIN
    LOOP
        -- cancel up to 10,000 PENDING orders of blocked users
        UPDATE orders SET status = 'CANCELLED'
        WHERE id IN (
            SELECT o.id FROM orders o JOIN users u ON u.id = o.user_id
            WHERE o.status = 'PENDING' AND u.is_blocked = true
            LIMIT 10000
        );
        EXIT WHEN NOT FOUND;   -- nothing left to change: done
        IF p_dry_run THEN
            ROLLBACK;          -- test mode: undo this batch's changes
            EXIT;              -- then stop
        END IF;
        COMMIT;                -- save this batch, then go on in a new transaction
    END LOOP;
END;
$$;

CALL sp_cancel_blocked_user_orders(true);   -- test run: nothing is saved
CALL sp_cancel_blocked_user_orders();       -- real run, commits every 10,000 rows
```

Notes:

- **No `START TRANSACTION` is needed inside it.** `CALL` already runs inside a transaction automatically. If there is a `RAISE EXCEPTION`, all changes made by the procedure are undone.
- **`RETURNING id INTO p_order_id`** gets the id of the new order straight from the `INSERT`. No need for `LAST_INSERT_ID()` like in MySQL.
- **`COMMIT` inside a procedure** is useful for large batches, e.g. committing every 10,000 rows so the transaction doesn't get too big. But it can't be used if the `CALL` runs inside a `BEGIN` from outside.
- **For logic that returns data**, a function (`RETURNS TABLE`) is usually more practical than a procedure.

## Managing functions and procedures

Commands to list functions, read their code, and delete them:

```sql
\df                                         -- psql: list functions
-- list function names in the public schema, using plain SQL
SELECT proname FROM pg_proc WHERE pronamespace = 'public'::regnamespace;
SELECT pg_get_functiondef('fn_net_amount'::regproc);   -- show the function's full CREATE code

DROP FUNCTION IF EXISTS fn_net_amount(NUMERIC, NUMERIC);   -- drop a function; include parameter types
DROP PROCEDURE IF EXISTS sp_create_order;                  -- drop the procedure if it exists
```

**Why does `DROP FUNCTION` sometimes need the parameter types?** PostgreSQL supports **overloading**: several functions may share a name as long as their parameters differ. For example, `fn_net_amount(NUMERIC, NUMERIC)` and `fn_net_amount(INT, INT)` can exist at the same time. To make clear which one to delete, give the parameter types.
