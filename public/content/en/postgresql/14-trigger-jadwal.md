A **trigger** is code that **runs automatically** every time an `INSERT`, `UPDATE`, or `DELETE` happens on a table. For example: every time a product price changes, record the old and new price in a history table. We don't have to remember to call it from the application, the database runs it.

The main difference from MySQL: in PostgreSQL, a trigger is created in **two steps**:

1. Create a **function** that holds the logic (a special function that `RETURNS trigger`).
2. Create a **trigger** that decides when that function is called.

This chapter also covers **scheduled tasks** (for example, deleting old data every day at 2 a.m.). PostgreSQL has no built-in event scheduler like MySQL's `CREATE EVENT`, so scheduled tasks use the `pg_cron` extension or a scheduler outside the database.

The PostgreSQL-only features related to this chapter, namely statement-level triggers with transition tables, and `LISTEN`/`NOTIFY`, are covered in chapter 16 (PostgreSQL-Only Features).

## Step 1: the trigger function

This function holds **what to do**. For example, reject products whose price is 0 or negative:

```sql
-- function that rejects products with a price of 0 or below
CREATE OR REPLACE FUNCTION validate_product_price() RETURNS trigger
LANGUAGE plpgsql AS $$   -- the function body (PL/pgSQL) goes between $$ ... $$
BEGIN
    IF NEW.price <= 0 THEN   -- check the price of the row about to be saved
        -- cancel the statement and show an error message
        RAISE EXCEPTION 'Product price must be greater than 0 (given: %)', NEW.price;
    END IF;
    RETURN NEW;          -- REQUIRED in a BEFORE ... FOR EACH ROW trigger
END;
$$;
```

`NEW` is the row about to be saved. `RETURN NEW` means "go ahead, save this row". The "`RETURN` values" section below explains why this line is required.

## Step 2: the trigger

The trigger holds **when** the function is called. The example below means: "before an `INSERT`, or before an `UPDATE` of the `price` column, on the `products` table, for each row, call `validate_product_price()`".

```sql
-- attach the trigger: check the price before an insert or price update
CREATE TRIGGER trigger_validate_product_price
BEFORE INSERT OR UPDATE OF price ON products
FOR EACH ROW
EXECUTE FUNCTION validate_product_price();
```

The general form:

```text
CREATE TRIGGER name
{BEFORE | AFTER | INSTEAD OF} {INSERT | UPDATE [OF column] | DELETE | TRUNCATE} [OR ...]
ON table
[FOR EACH ROW | FOR EACH STATEMENT]
[WHEN (condition)]
EXECUTE FUNCTION function_name();
```

| Part | Options |
| --- | --- |
| when | `BEFORE` (before saving, can change or reject the data), `AFTER` (after saving, good for logging), `INSTEAD OF` (views only) |
| event | `INSERT`, `UPDATE`, `UPDATE OF column` (only when that column changes), `DELETE`, `TRUNCATE`, can be combined with `OR` |
| how often | `FOR EACH ROW` (once per row) or `FOR EACH STATEMENT` (once per statement) |
| condition | `WHEN (condition)`: the trigger only runs if the condition is true |

Common mistakes when writing it (as seen when trying it in pgAdmin):

```sql
create trigger trg() before insert ...                -- WRONG: the trigger name takes no ()
create trigger trg before insert for each row ...     -- WRONG: missing ON table_name
create trigger trg before insert products ...         -- WRONG: missing the ON keyword
create trigger trg before insert on products for each row execute function validate_product_price();  -- CORRECT
```

Compared with MySQL:

| MySQL | PostgreSQL |
| --- | --- |
| the trigger body is written directly in `CREATE TRIGGER` | the body is written in a separate function; the trigger only calls it |
| one event per trigger | `INSERT OR UPDATE OR DELETE` in one trigger |
| always `FOR EACH ROW` | `FOR EACH ROW` or `FOR EACH STATEMENT` |
| – | `UPDATE OF column`, `WHEN (...)` condition |
| `SET NEW.col = ...` | `NEW.col := ...;` then `RETURN NEW;` |
| `SIGNAL SQLSTATE '45000'` | `RAISE EXCEPTION` |
| replace a trigger: drop then create | `CREATE OR REPLACE TRIGGER` (PG 14+) |

The benefit of a separate function: one function can be used by many triggers on many tables (see the audit example below).

## `RETURN` values

This part often confuses people, but it matters. The value a trigger function `RETURN`s **decides what happens to the row**, especially in a `BEFORE ... FOR EACH ROW` trigger.

Think of a guard at a warehouse door. A `BEFORE` trigger checks the goods **before** they enter the warehouse:

- `RETURN NEW`: "come in" (with any changes made to `NEW`).
- `RETURN NULL`: "you can't come in". The goods are rejected **without any notice**, no error.

An `AFTER` trigger runs **after** the goods are already inside. So whatever it returns changes nothing.

| Trigger type | `RETURN NEW` | `RETURN NULL` |
| --- | --- | --- |
| `BEFORE INSERT/UPDATE ... FOR EACH ROW` | the row is saved (with the changes in `NEW`) | the operation for this row is **silently skipped** |
| `BEFORE DELETE ... FOR EACH ROW` | use `RETURN OLD` so the delete goes through | the delete is silently skipped |
| `AFTER ... ` | value is ignored | value is ignored (usually written as `RETURN NULL`) |

```anim
{
  "title": "The RETURN value decides the row's fate",
  "layout": "flow",
  "nodes": [
    {"id": "cmd", "label": "`INSERT` / `UPDATE`"},
    {"id": "trg", "label": "`BEFORE` trigger", "sub": "the inspector at the door"},
    {"id": "tbl", "label": "table", "sub": "the warehouse"}
  ],
  "edges": [
    {"from": "cmd", "to": "trg"},
    {"from": "trg", "to": "tbl", "label": "`RETURN NEW`"}
  ],
  "steps": [
    {"nodes": ["trg"], "edges": ["cmd>trg"], "token": {"edge": "cmd>trg", "label": "NEW"}, "text": "A `BEFORE ... FOR EACH ROW` trigger inspects the row (`NEW`) before it enters the warehouse."},
    {"nodes": ["tbl"], "edges": ["trg>tbl"], "token": {"edge": "trg>tbl", "label": "NEW"}, "text": "`RETURN NEW`: \"come in\"; the row is saved with the changes in `NEW`."},
    {"nodes": ["trg"], "text": "`RETURN NULL`: \"you cannot come in\"; the operation for this row is silently skipped, with no error."},
    {"nodes": ["trg", "tbl"], "text": "Trap: a function from an `AFTER` trigger (ending in `RETURN NULL`) is used for `BEFORE`, so the data is not saved, with no error at all."}
  ]
}
```

Examples of the items in the table above:

```sql
-- BEFORE INSERT/UPDATE: change NEW then RETURN NEW, the row is saved
CREATE OR REPLACE FUNCTION trim_product_name() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.name := trim(NEW.name);   -- remove spaces at the start/end of the name
    RETURN NEW;                   -- save the changed row
END;
$$;

-- attach: tidy the name before insert or update
CREATE TRIGGER trg_products_trim_name
BEFORE INSERT OR UPDATE ON products
FOR EACH ROW EXECUTE FUNCTION trim_product_name();

-- BEFORE DELETE: RETURN OLD = delete, RETURN NULL = silently skip
CREATE OR REPLACE FUNCTION skip_delete_in_stock() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.stock > 0 THEN
        RETURN NULL;   -- product still has stock: delete is skipped, no error
    END IF;
    RETURN OLD;        -- go on with the delete (NEW is empty on DELETE)
END;
$$;

-- attach: check the stock before delete
CREATE TRIGGER trg_products_skip_delete
BEFORE DELETE ON products
FOR EACH ROW EXECUTE FUNCTION skip_delete_in_stock();
```

Why does `BEFORE DELETE` use `RETURN OLD`? Because a delete has no new row, so `NEW` is empty (`NULL`). Writing `RETURN NEW` would be the same as `RETURN NULL`, and the delete would be cancelled.

**The most common trap:** copying a trigger function from an `AFTER` trigger (which ends with `RETURN NULL`) and using it for a `BEFORE` trigger. The insert/update looks successful, but the data is **not saved, with no error at all**.

If `RETURN` is left out entirely, PL/pgSQL raises the error `control reached end of trigger procedure without RETURN`. That one is easy to spot, because there is an error.

## Special variables in a trigger function

Inside a trigger function, PostgreSQL automatically provides some variables:

| Variable | Contents |
| --- | --- |
| `NEW` | the new row (`INSERT`, `UPDATE`) |
| `OLD` | the old row (`UPDATE`, `DELETE`) |
| `TG_OP` | `'INSERT'`, `'UPDATE'`, `'DELETE'`, `'TRUNCATE'` |
| `TG_TABLE_NAME`, `TG_TABLE_SCHEMA` | the table that fired the trigger |
| `TG_WHEN` | `'BEFORE'` / `'AFTER'` / `'INSTEAD OF'` |
| `TG_ARGV[]` | arguments written in `EXECUTE FUNCTION f('arg')` |

Examples of the items in the table above:

```sql
-- function that prints the trigger variables (for learning/debugging)
CREATE OR REPLACE FUNCTION debug_trigger() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- RAISE NOTICE only prints a message, the statement still runs
    RAISE NOTICE 'op=% table=%.% when=% arg=%',
        TG_OP, TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_WHEN, TG_ARGV[0];   -- TG_ARGV starts at index 0
    IF TG_OP = 'UPDATE' THEN
        RAISE NOTICE 'price % -> %', OLD.price, NEW.price;   -- OLD and NEW both exist on UPDATE
    END IF;
    RETURN NULL;   -- AFTER: value is ignored
END;
$$;

-- 'products-debug' goes into TG_ARGV[0]
CREATE TRIGGER trg_products_debug
AFTER INSERT OR UPDATE OR DELETE ON products
FOR EACH ROW EXECUTE FUNCTION debug_trigger('products-debug');
```

Example: for `UPDATE products SET price = 120 WHERE id = 1` (old price 100), `OLD.price` is `100`, `NEW.price` is `120`, and `TG_OP` is `'UPDATE'`.

## Trigger patterns

### Logging price changes (`AFTER UPDATE` + `WHEN`)

Every time a product price changes, save the old and new price to `price_history`. We use `AFTER`, because we only record, we don't change the data.

```sql
-- table that stores the history of price changes
CREATE TABLE price_history (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id BIGINT NOT NULL,
    old_price  NUMERIC(12,2),
    new_price  NUMERIC(12,2),
    changed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- function that records the old and new price in price_history
CREATE OR REPLACE FUNCTION log_price_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- save one history row: product id, old price, new price
    INSERT INTO price_history (product_id, old_price, new_price)
    VALUES (NEW.id, OLD.price, NEW.price);
    RETURN NULL;   -- AFTER: value is ignored
END;
$$;

-- attach the trigger: log every update of the price column
CREATE TRIGGER trigger_log_price_change
AFTER UPDATE OF price ON products
FOR EACH ROW
WHEN (OLD.price IS DISTINCT FROM NEW.price)       -- only when the price actually changes
EXECUTE FUNCTION log_price_change();
```

`WHEN (OLD.price IS DISTINCT FROM NEW.price)` makes the trigger run only when the price **really changes**. If an `UPDATE` sets the price to the same value, nothing is logged. `IS DISTINCT FROM` is used (not `<>`) because it still works correctly when one of the values is `NULL`.

If you run `CREATE TRIGGER` again with the same name, you get the error `trigger "..." for relation "products" already exists`. Use `CREATE OR REPLACE TRIGGER` (PG 14+) or run `DROP TRIGGER IF EXISTS ... ON products` first.

The function itself can be replaced at any time with `CREATE OR REPLACE FUNCTION`, and the trigger automatically uses the latest version. The trigger doesn't need to be recreated.

### Generic audit for many tables

One function that records every change across many tables. The old and new rows are saved as JSONB, so this function doesn't need to know which columns each table has.

```sql
-- log table for every change across many tables
CREATE TABLE audit_log (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    table_name TEXT NOT NULL,
    operation  TEXT NOT NULL,
    old_data   JSONB,
    new_data   JSONB,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    changed_by TEXT NOT NULL DEFAULT current_user   -- filled in with the user who made the change
);

-- generic audit function: record the table, operation, old and new data
CREATE OR REPLACE FUNCTION audit_trigger() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- write one log row for this change
    INSERT INTO audit_log (table_name, operation, old_data, new_data)
    VALUES (TG_TABLE_NAME, TG_OP,
            CASE WHEN TG_OP <> 'INSERT' THEN to_jsonb(OLD) END,   -- old data, except on INSERT
            CASE WHEN TG_OP <> 'DELETE' THEN to_jsonb(NEW) END);  -- new data, except on DELETE
    RETURN NULL;   -- AFTER: value is ignored
END;
$$;

-- attach the audit function to the payments table
CREATE TRIGGER trg_payments_audit AFTER INSERT OR UPDATE OR DELETE ON payments
FOR EACH ROW EXECUTE FUNCTION audit_trigger();
-- attach the same function to the merchants table
CREATE TRIGGER trg_merchants_audit AFTER INSERT OR UPDATE OR DELETE ON merchants
FOR EACH ROW EXECUTE FUNCTION audit_trigger();
```

How it works: `TG_TABLE_NAME` holds the table name, `TG_OP` holds the kind of operation. An `INSERT` has no old row, so `old_data` is left `NULL`. A `DELETE` has no new row, so `new_data` is left `NULL`.

### A final status must not change

A payment that is already `success` or `failed` must not have its status changed again. A `BEFORE UPDATE` trigger rejects it with an error:

```sql
-- function that rejects changes to a status that is already final
CREATE OR REPLACE FUNCTION prevent_terminal_status_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- is the old status final and the new status different?
    IF OLD.status IN ('success', 'failed') AND NEW.status IS DISTINCT FROM OLD.status THEN
        RAISE EXCEPTION 'Payment % status is already final (%)', OLD.id, OLD.status;  -- cancel the UPDATE
    END IF;
    RETURN NEW;   -- the status may change: save the row
END;
$$;

-- attach the trigger: check before the status column is updated
CREATE TRIGGER trg_payments_terminal BEFORE UPDATE OF status ON payments
FOR EACH ROW EXECUTE FUNCTION prevent_terminal_status_change();
```

### Automatic `updated_at`

See chapter 2 (Creating & Altering Tables): the `set_updated_at()` function + a `BEFORE UPDATE` trigger.

## Triggers and transactions

The basics are the same as in MySQL. Read it in [MySQL chapter 14, Triggers & Events](#mysql--trigger-event), section *Triggers and transactions*.

What is different in PostgreSQL:

- A trigger **can** modify the same table that fired it. MySQL forbids this.
- Watch out for infinite recursion. Example: an `AFTER UPDATE` trigger on `products` runs `UPDATE products`. That statement fires the same trigger again, and so on.

## Managing triggers

Commands to view, temporarily disable, and drop triggers:

```sql
\d products                                     -- psql: triggers are listed at the bottom
-- list the user-created triggers on the products table
SELECT tgname FROM pg_trigger WHERE tgrelid = 'products'::regclass AND NOT tgisinternal;
ALTER TABLE products DISABLE TRIGGER trigger_log_price_change;   -- turn off temporarily (e.g. during an import)
ALTER TABLE products ENABLE TRIGGER trigger_log_price_change;    -- turn it back on
DROP TRIGGER IF EXISTS trigger_log_price_change ON products;      -- the table name is required
```

- `DISABLE TRIGGER` is useful during a big data import, so the trigger doesn't run for every row. Don't forget to `ENABLE` it again.
- `DROP TRIGGER` **must name the table** (`ON products`), because in PostgreSQL a trigger name is only unique per table.

## Scheduled tasks (replacing `CREATE EVENT`)

**The problem:** some jobs must run regularly, such as deleting test data every day at 2 a.m., or refreshing a report every 15 minutes. MySQL has `CREATE EVENT`. PostgreSQL **does not** have this feature. There are two options:

**1. The `pg_cron` extension** (available on many cloud services: AWS RDS, Supabase, Azure, Google Cloud SQL):

```sql
CREATE EXTENSION pg_cron;   -- requires shared_preload_libraries = 'pg_cron' in the server config

-- schedule deleting old test payments every day at 02:00
SELECT cron.schedule('cleanup-test-payments', '0 2 * * *', $$
    DELETE FROM payments WHERE reference LIKE 'TEST-%' AND created_at < now() - INTERVAL '7 days'
$$);

-- refresh the merchant summary every 15 minutes
-- CONCURRENTLY needs a unique index on the materialized view (chapter 16)
SELECT cron.schedule('refresh-merchant-summary', '*/15 * * * *',
    'REFRESH MATERIALIZED VIEW CONCURRENTLY mv_merchant_summary');

SELECT * FROM cron.job;                                              -- list the schedules
SELECT * FROM cron.job_run_details ORDER BY start_time DESC LIMIT 10;  -- last 10 runs
SELECT cron.unschedule('cleanup-test-payments');                       -- remove the cleanup schedule
```

The schedule format is the same as Linux cron: minute, hour, day of month, month, day of week.

| Schedule | Meaning |
| --- | --- |
| `'0 2 * * *'` | every day at 02:00 |
| `'*/15 * * * *'` | every 15 minutes |

`cron.job` holds the list of schedules, `cron.job_run_details` holds the run history (succeeded or failed).

**2. A scheduler outside the database:** Linux cron / Windows Task Scheduler running `psql -c "..."`, a Kubernetes CronJob, or a job scheduler in the application. The advantage: easier to monitor, log, and alert on when something fails.

The safeguards for cleanup in production are the same as in MySQL:

- the `WHERE` must be specific,
- test it first with `SELECT COUNT(*)` using the same `WHERE`,
- delete in batches (a little at a time), not all at once,
- the columns used in the filter have an index,
- record the results (how many rows were deleted).
