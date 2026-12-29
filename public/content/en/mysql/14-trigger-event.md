This chapter covers code that runs **by itself**, without being called:

- **Trigger**: code that runs automatically when a row is inserted, updated, or deleted in a table. Example: every time a product's price changes, record the old and new price in a log table.
- **Event**: code that runs automatically **on a schedule**. Example: every day at 2 a.m., delete old test data.

## Creating a trigger

Example: every time a product's price is changed, save the old price and the new price into the `price_logs` table.

```sql
-- end statements with // for now, so the ; inside the trigger does not cut it off
DELIMITER //

-- create a trigger that records every product price change
CREATE TRIGGER trg_log_perubahan_harga
BEFORE UPDATE ON products   -- runs before a products row is updated
FOR EACH ROW                -- runs once for every changed row
BEGIN
    IF NEW.price <> OLD.price THEN   -- only if the price really changed
        -- save the old and new price into the log table
        INSERT INTO price_logs (product_id, old_price, new_price)
        VALUES (NEW.id, OLD.price, NEW.price);
    END IF;
END //

DELIMITER ;   -- switch the statement end back to ;
```

The parts:

| Part | Options |
| --- | --- |
| timing | `BEFORE` (before the row is saved) or `AFTER` (after) |
| event | `INSERT`, `UPDATE`, `DELETE` |
| table | the table being watched |
| `FOR EACH ROW` | required in MySQL: the trigger runs **once per affected row** |

So the example above reads: "**before** each row in the `products` table is **updated**, run this code".

**Note:** a trigger runs once **per row**. An `UPDATE products SET price = price * 1.1` that touches 1,000 rows runs the trigger 1,000 times.

## `NEW` and `OLD`

Inside a trigger there are two special "rows" for looking at the data:

- **`OLD`**: the row's contents **before** the change.
- **`NEW`**: the row's contents **after** the change.

For example, if the price changes from 10000 to 12000, then `OLD.price` = 10000 and `NEW.price` = 12000.

```anim
{
  "title": "A trigger logs a price change",
  "layout": "sequence",
  "nodes": [
    {"id": "cmd", "label": "command", "sub": "`UPDATE`"},
    {"id": "trg", "label": "trigger", "sub": "`BEFORE UPDATE`"},
    {"id": "log", "label": "`price_logs`"}
  ],
  "edges": [
    {"from": "cmd", "to": "trg", "label": "price 10000 → 12000", "id": "c-t"},
    {"from": "trg", "to": "trg", "label": "`NEW.price <> OLD.price`", "id": "t-check"},
    {"from": "trg", "to": "log", "label": "`INSERT`", "id": "t-log"},
    {"from": "cmd", "to": "cmd", "label": "`products` row saved", "id": "c-p"}
  ],
  "steps": [
    {"edges": ["c-t"], "token": {"edge": "c-t", "label": "UPDATE"}, "text": "A product's price changes from 10000 to 12000; before the row is saved, the trigger runs."},
    {"nodes": ["trg"], "text": "Inside the trigger, `OLD.price` = 10000 and `NEW.price` = 12000."},
    {"edges": ["t-check"], "text": "The price really changed (`NEW.price <> OLD.price`)."},
    {"nodes": ["log"], "edges": ["t-log"], "token": {"edge": "t-log", "label": "10000, 12000"}, "text": "The trigger saves the old price and the new price to `price_logs`."},
    {"nodes": ["cmd"], "edges": ["c-p"], "text": "After that the `products` row is saved; this trigger runs once for every changed row."}
  ]
}
```

| Event | `OLD` | `NEW` |
| --- | --- | --- |
| `INSERT` | none | the row being/just inserted |
| `UPDATE` | the values before the change | the values after the change |
| `DELETE` | the deleted row | none |

Examples of `NEW` and `OLD` for each event (a one-statement trigger needs no `DELIMITER` or `BEGIN ... END`):

```sql
-- INSERT: only NEW exists, and in BEFORE it can be changed
CREATE TRIGGER trg_round_price_insert BEFORE INSERT ON products
FOR EACH ROW SET NEW.price = ROUND(NEW.price, 2);   -- round the new price to 2 decimals

-- UPDATE: OLD (old values) and NEW (new values) both exist
CREATE TRIGGER trg_keep_price_update BEFORE UPDATE ON products
FOR EACH ROW SET NEW.price = IF(NEW.price <= 0, OLD.price, NEW.price);  -- price 0 or negative? keep the old price

-- DELETE: only OLD exists (the deleted row)
CREATE TRIGGER trg_remember_deleted_product AFTER DELETE ON products
FOR EACH ROW SET @last_deleted_product_id = OLD.id;   -- keep the deleted product's id in a session variable
```

- In a `BEFORE` trigger, `NEW.column` can be **changed**, for example `SET NEW.price = ROUND(NEW.price, 2);`. The changed value is what gets saved. In `AFTER`, `NEW` is read-only, because the row is already saved.
- To check whether a value changed, use `<>` or `!=`.
- **NULL gotcha:** for nullable columns, use `NOT (NEW.x <=> OLD.x)`. The reason is that `NULL <> 'a'` gives NULL (not TRUE), so a change from or to NULL is treated as "no change". The `<=>` operator compares safely even when NULL is involved.

## Trigger patterns

The three most common uses of triggers.

### 1. Audit log (`AFTER UPDATE`)

An **audit log** is a history of changes: what changed, from what to what, and when. Example: every time a payment's status changes, record the old and new status.

```sql
-- table that stores the history of payment status changes
CREATE TABLE payment_status_audit (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    payment_id BIGINT UNSIGNED NOT NULL,
    old_status VARCHAR(20) NOT NULL,
    new_status VARCHAR(20) NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,   -- time of the change, filled automatically
    INDEX idx_audit_payment_id (payment_id)           -- find one payment's history quickly
);

DELIMITER //
-- record the old and new status every time a payment's status changes
CREATE TRIGGER trg_payment_status_audit
AFTER UPDATE ON payments   -- runs after a payments row has been updated
FOR EACH ROW
BEGIN
    IF OLD.status <> NEW.status THEN   -- only if the status changed
        -- write one history row into the audit table
        INSERT INTO payment_status_audit (payment_id, old_status, new_status)
        VALUES (NEW.id, OLD.status, NEW.status);
    END IF;
END //
DELIMITER ;
```

`AFTER` is used because we only want to record the change once it has really happened.

### 2. Validating business rules (`BEFORE` + `SIGNAL`)

A `BEFORE` trigger can **reject** a change by raising an error with `SIGNAL`. When the error is raised, the insert/update/delete is cancelled.

```sql
DELIMITER //
-- reject new products with a price of 0 or less
CREATE TRIGGER trg_check_product_price
BEFORE INSERT ON products   -- runs before a new product is saved
FOR EACH ROW
BEGIN
    IF NEW.price <= 0 THEN   -- price is 0 or negative?
        -- raise an error: the insert is cancelled with this message
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product price must be greater than 0';
    END IF;
END //

-- a final status must not be changed again
CREATE TRIGGER trg_before_payment_status_update
BEFORE UPDATE ON payments
FOR EACH ROW
BEGIN
    -- the old status is already final, but someone wants to change it?
    IF OLD.status IN ('success', 'failed') AND OLD.status <> NEW.status THEN
        SIGNAL SQLSTATE '45000'   -- reject the update with an error
            SET MESSAGE_TEXT = 'Cannot modify status of a terminal payment';
    END IF;
END //

-- a user with transactions must not be deleted
CREATE TRIGGER trg_prevent_user_delete
BEFORE DELETE ON users
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM orders WHERE user_id = OLD.id) THEN   -- does this user have orders?
        SIGNAL SQLSTATE '45000'   -- reject the delete with an error
            SET MESSAGE_TEXT = 'User cannot be deleted because they have a transaction history';
    END IF;
END //
DELIMITER ;
```

The three examples above:

- A product's price must be greater than 0.
- A payment whose status is already final (`success` or `failed`) cannot be changed again.
- A user with an order history cannot be deleted.

**But check first, you may not need a trigger:**

- For a simple rule like "price > 0", `CHECK (price > 0)` is lighter than a trigger.
- For "a user with orders cannot be deleted", a foreign key with `ON DELETE RESTRICT` already guarantees the same thing.
- Triggers are useful when the rule needs the old value (`OLD`) or data from another table, like the final-status example.

### 3. Keeping derived data in sync (stock)

**Derived data** is data whose value depends on other data. Example: a product's stock goes down whenever a new order item is added, and goes back up if the order item is deleted.

```sql
DELIMITER //
-- runs every time a new order item is added
CREATE TRIGGER trg_reduce_stock_after_order
AFTER INSERT ON order_details
FOR EACH ROW
BEGIN
    -- reduce the product's stock by the ordered quantity
    UPDATE products SET stock = stock - NEW.quantity WHERE id = NEW.product_id;
END //

-- runs every time an order item is deleted
CREATE TRIGGER trg_restore_stock_after_delete
AFTER DELETE ON order_details
FOR EACH ROW
BEGIN
    -- give back the stock of the deleted item
    UPDATE products SET stock = stock + OLD.quantity WHERE id = OLD.product_id;
END //
DELIMITER ;
```

**Careful:** if a procedure or the application code **also** reduces stock, the stock gets reduced twice. Pick only one place for this logic.

## Triggers and transactions

- A trigger runs inside the **same transaction** as the statement that fired it. If the transaction is rolled back, the trigger's changes are rolled back too.
- If the trigger fails (an error or `SIGNAL`), the statement that fired it fails too. An error in an `AFTER` trigger also cancels the change to that row.
- A trigger cannot use `START TRANSACTION`, `COMMIT`, or `ROLLBACK`.
- A trigger cannot change the same table that fired it (for example `UPDATE products` inside a trigger on `products`). To change the row itself, use `SET NEW.column = ...` in a `BEFORE` trigger.

## Managing triggers

Commands to list triggers, read their code, and delete them:

```sql
SHOW TRIGGERS;                                    -- list all triggers in this database
SHOW TRIGGERS LIKE 'products';                    -- list only the triggers on products
SHOW CREATE TRIGGER trg_log_perubahan_harga;      -- show this trigger's full code
DROP TRIGGER IF EXISTS trg_log_perubahan_harga;   -- delete the trigger (no error if missing)
```

- Triggers cannot be `ALTER`ed. To change one, drop it and create it again.
- A table may have several triggers for the same timing and event (for example two `BEFORE UPDATE` triggers). Their order is set with `FOLLOWS` / `PRECEDES`.

## Pros and cons of triggers

| Pros | Cons |
| --- | --- |
| cannot be bypassed: every application and manual query is covered | "hidden": a developer reading the application code does not know there are side effects |
| good for audit logs | slows down every insert/update/delete |
| | hard to test and debug |
| | logic is spread over two places |

**Simply put:** triggers are good for audit logs. Other business logic is usually clearer in the application code.

## Events: scheduled tasks

An **event** is a task MySQL runs by itself on a schedule. It is run by the **event scheduler** inside MySQL, similar to cron on Linux (an alarm that runs a command at a set time).

First, make sure the event scheduler is on:

```sql
SHOW VARIABLES LIKE 'event_scheduler';   -- check whether the event scheduler is on
SET GLOBAL event_scheduler = ON;   -- ON by default in MySQL 8; use this to turn it back on if it was disabled (needs admin privileges)
```

There are two kinds of schedule:

- **Recurring** (`EVERY`): for example every day at 02:00.
- **One-off** (`AT`): only at one specific time.

```sql
DELIMITER //

-- recurring: every day at 02:00, clean up old test payments
CREATE EVENT ev_cleanup_test_payments
ON SCHEDULE EVERY 1 DAY          -- repeat once a day
STARTS '2026-03-01 02:00:00'     -- first run at this time
DO
BEGIN
    -- delete test payments older than 7 days
    DELETE FROM payments
    WHERE reference LIKE 'TEST-%'
      AND created_at < NOW() - INTERVAL 7 DAY
    LIMIT 10000;   -- at most 10,000 rows per run
END //

DELIMITER ;

-- one-time: turn off a promo at a set time
CREATE EVENT ev_expire_promo
ON SCHEDULE AT '2026-04-01 00:00:00'   -- runs only once, at this time
DO UPDATE promos SET active = FALSE WHERE code = 'RAMADAN';   -- deactivate the RAMADAN promo
```

The first example deletes test payments (reference starting with `TEST-`) older than 7 days, at most 10,000 rows each run. The second example turns off a promo exactly on 1 April 2026.

Managing events:

```sql
SHOW EVENTS;                                      -- list all events in this database
ALTER EVENT ev_cleanup_test_payments DISABLE;     -- pause this event
ALTER EVENT ev_cleanup_test_payments ENABLE;      -- resume the paused event
DROP EVENT IF EXISTS ev_cleanup_test_payments;    -- delete the event (no error if missing)
```

A one-off event is deleted automatically after it runs, unless you write `ON COMPLETION PRESERVE`.

### Safety measures for production cleanup

An event that deletes data automatically is dangerous if written wrong, because it runs on its own with nobody watching. Some safety measures:

- Make the `WHERE` condition very specific (reference prefix, data age), and test it first with `SELECT COUNT(*)` to see how many rows would be deleted.
- Delete in batches with `LIMIT`, so the table is not locked for too long and replication (copies of the database on other servers) does not fall behind.
- Make sure the columns in `WHERE` are indexed.
- Record the result in a log table, so you know when the event ran and how many rows were deleted.
- Consider a scheduler in the application (cron, worker). It is usually easier to monitor and to alert on when it fails.
