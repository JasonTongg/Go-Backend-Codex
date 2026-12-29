This chapter covers how to **store queries and logic inside the database**, so you do not have to keep rewriting them:

- **View**: a `SELECT` query saved under a name, which can then be used like a table.
- **Stored procedure**: a set of SQL statements saved under a name and run with `CALL`. Like a function in a programming language.
- **Stored function**: like a procedure, but it returns **one value** and can be used directly inside a query.

This chapter also covers `DELIMITER`, variables, control flow (`IF`, loops), and error handling.

## View

A **view** is a query saved under a name, often called a "virtual table". For example, a long join query that you use often can be written once as a view. After that, just `SELECT * FROM view_name`.

```sql
-- save the order + user join query as a view
CREATE VIEW vw_rekap_penjualan AS
SELECT
    o.id           AS order_id,
    o.ordered_at   AS order_date,
    u.name         AS name,
    o.status       AS payment_status,
    o.total_amount AS total_paid
FROM orders o
JOIN users u ON u.id = o.user_id;   -- pair each order with the user who owns it

-- read the view like a table: get the paid orders
SELECT * FROM vw_rekap_penjualan WHERE payment_status = 'PAID';
```

Other commands for managing views:

```sql
CREATE OR REPLACE VIEW vw_produk_ringkas AS      -- create or replace the definition
SELECT p.id, p.name AS product_name, p.price, p.stock, c.name AS category_name
FROM products p
JOIN categories c ON c.id = p.category_id;

ALTER VIEW vw_produk_ringkas AS SELECT ...;       -- replace the definition
DROP VIEW vw_produk_ringkas;   -- delete the view (error if it does not exist)
DROP VIEW IF EXISTS vw_produk_ringkas;   -- delete the view, no error if it does not exist
SHOW CREATE VIEW vw_produk_ringkas;   -- show the query behind the view
SHOW FULL TABLES WHERE Table_type = 'VIEW';   -- list every view in the database
```

What to know:

- A view **stores no data**. Every time the view is read, the query inside it runs again, so the data is always current.
- A view **does not make a query faster**. The indexes stay on the original tables.
- What views are good for:
  - simplifying long queries that are used often,
  - giving a user access to only some columns (`GRANT SELECT ON db.vw_x`),
  - keeping compatibility when the table structure changes (the application keeps reading a view with the same name and columns).

### Updating through a view (advanced)

A view can also be used for `UPDATE`/`INSERT`, and the change goes into the original table. The condition is that each view row must stand for exactly one row of the original table, so there can be no `GROUP BY`, `DISTINCT`, aggregates, or `UNION`.

- A view with a join can also be updated, with a limit: one statement may only change columns from one table.
- Add `WITH CHECK OPTION` so that an update which would push a row "out" of the view's filter is rejected. Example: the view only holds `PAID` orders, and someone changes a status through the view to `PENDING`. With `WITH CHECK OPTION`, that change is rejected.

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

| | CTE (`WITH`) | View |
| --- | --- | --- |
| Stored in the database | no, gone when the query finishes | yes, until `DROP VIEW` |
| Usable by other queries | no, only inside the query where it is written | yes, any query, from any application |
| Stores data | no | no, its query runs again every time it is read |
| Makes queries faster | not by itself | not by itself |
| Controls access (`GRANT`) | no | yes, for example giving access to only some columns |
| In Go code | written in the query string, changes together with the code | created once in a migration, the code just runs `SELECT ... FROM vw_...` |

When to use which:

- **CTE**: the logic is only needed in one query. For example, to break a long query into steps that are easy to read.
- **View**: the same query is reused in many places (reports, dashboards, other applications), or you want to give a user access to only some columns.
- They can be combined: a view's query may use a CTE, and a CTE may read from a view.

## `DELIMITER`

The problem: the body of a procedure, function, or trigger holds many statements, and each one ends with `;`. The `mysql` client normally treats `;` as "statement done, run it". So as soon as it meets the first `;` inside the procedure, the client thinks the `CREATE PROCEDURE` is finished, but it is not.

The fix: temporarily change the end-of-statement marker (the **delimiter**), for example to `//`. After the procedure is created, change it back to `;`.

```sql
DELIMITER //   -- for now, statements end with // (not ;)

CREATE PROCEDURE sp_contoh()   -- create a sample procedure with two SELECTs
BEGIN
    SELECT 1;   -- ; here no longer ends the CREATE PROCEDURE
    SELECT 2;   -- second statement inside the procedure
END //   -- // marks the end of CREATE PROCEDURE

DELIMITER ;   -- switch the statement end back to ;
```

- The delimiter can be anything (`//`, `$$`, `;;`), as long as it does not appear inside the procedure body.
- `DELIMITER` is a **client** command (mysql CLI, Workbench), not an SQL server statement. If a procedure is created from application code or a migration tool, you do not write `DELIMITER`.
- A procedure with only one statement needs neither `BEGIN ... END` nor `DELIMITER`.

## Stored procedure

A procedure is created once with `CREATE PROCEDURE`, then run any time with `CALL`. Example: finding products by category name and maximum price.

```sql
DELIMITER //

-- create a procedure that finds products by category and max price
CREATE PROCEDURE sp_get_products_by_category_and_price(
    IN p_category_name VARCHAR(50),   -- category name to search for
    IN p_max_price     DECIMAL(12,2)   -- highest allowed price
)
BEGIN
    -- get products in that category priced at or below the limit
    SELECT p.id, p.name, p.price, p.stock
    FROM products p
    JOIN categories c ON c.id = p.category_id   -- pair each product with its category
    WHERE c.name = p_category_name AND p.price <= p_max_price;
END //

DELIMITER ;

-- run the procedure: Elektronik products up to 200,000
CALL sp_get_products_by_category_and_price('Elektronik', 200000.00);
```

The parameter names here start with `p_` (short for parameter) so they do not get mixed up with column names.

### `IN`, `OUT`, `INOUT` parameters

Parameters have a direction. It decides whether a value goes into the procedure, comes out of it, or both.

| Mode | Direction | Example |
| --- | --- | --- |
| `IN` (default) | from the caller into the procedure | user id, filter |
| `OUT` | from the procedure back to the caller | a computed result |
| `INOUT` | goes in, is changed, then returned | a value processed in steps |

`OUT` example: the procedure counts a user's orders and total spending. The results are put into the variables `@total_orders` and `@total_amount`, then read with `SELECT`:

```sql
DELIMITER //
-- create a procedure that returns a user's order count and spending
CREATE PROCEDURE sp_get_user_shopping_stats(
    IN  p_user_id      INT,   -- the user to count for
    OUT p_total_orders INT,   -- result: number of orders
    OUT p_total_spent  DECIMAL(12,2)   -- result: total spent
)
BEGIN
    -- count orders and total spent (0 if there are no orders)
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
    INTO p_total_orders, p_total_spent   -- put the results into the OUT parameters
    FROM orders
    WHERE user_id = p_user_id;
END //
DELIMITER ;

-- run it for user id 2; the results go into two @ variables
CALL sp_get_user_shopping_stats(2, @total_orders, @total_amount);
-- read the two result variables
SELECT @total_orders AS total_transactions, @total_amount AS total_spending;
```

`INOUT` example: the value of `@price` goes in, gets discounted, and the new value is returned to the same variable. The second call uses the result of the first one (100 → 80 → 40):

```sql
DELIMITER //
-- create a procedure that cuts p_amount by p_rate percent
CREATE PROCEDURE sp_apply_discount_step(INOUT p_amount DECIMAL(12,2), IN p_rate DECIMAL(5,2))
BEGIN
    SET p_amount = p_amount - p_amount * p_rate / 100;   -- subtract the discount from the value
END //
DELIMITER ;

SET @price = 100;   -- starting value
CALL sp_apply_discount_step(@price, 20);   -- cut 20%: @price becomes 80
CALL sp_apply_discount_step(@price, 50);   -- cut 50% more: @price becomes 40
SELECT @price;   -- show the final value (40)
```

### Variables

There are three kinds of variables. They differ in how you create them and how long they last.

| Kind | How | Scope |
| --- | --- | --- |
| local variable | `DECLARE v INT DEFAULT 0;` | only inside `BEGIN ... END`. `DECLARE` must be at the start of the block |
| session variable (user variable) | `SET @v = 1;` / `SELECT ... INTO @v` | for the whole connection, no `DECLARE` |
| system variable | `@@autocommit`, `@@sql_mode` | server/session settings |

Simply put: no `@` = a local variable inside the procedure. One `@` = a variable owned by the connection. Two `@@` = a MySQL setting.

To fill a variable from a query result, use `SELECT ... INTO`:

```sql
DECLARE current_stock INT;   -- create a local variable to hold the stock
-- copy the product's stock into the variable
SELECT stock INTO current_stock FROM products WHERE id = p_product_id;
SET current_stock = current_stock - 1;   -- reduce the stock in the variable (the table is unchanged)
```

**Gotcha:** `SELECT ... INTO` must return **exactly one row**.

- Zero rows: the variable does not change, and you get a *No data* warning.
- More than one row: error.

### Control flow

Inside a procedure you can use branching (`IF`, `CASE`) and loops (`WHILE`, `REPEAT`, `LOOP`), like a normal programming language.

```sql
IF stock >= qty THEN   -- enough stock
    ...
ELSEIF stock > 0 THEN   -- some stock, but not enough
    ...
ELSE   -- out of stock
    ...
END IF;

CASE p_status   -- pick an action based on p_status
    WHEN 'PAID' THEN ...;   -- when the status is PAID
    ELSE ...;   -- for any other status
END CASE;

-- loops
WHILE i <= 10 DO   -- repeat while i is still <= 10
    SET i = i + 1;   -- increase i
END WHILE;

REPEAT   -- run the body first, then check the condition
    SET i = i + 1;   -- increase i
UNTIL i > 10 END REPEAT;   -- stop once i is > 10

my_loop: LOOP   -- repeat until we exit with LEAVE
    SET i = i + 1;   -- increase i
    IF i > 10 THEN LEAVE my_loop; END IF;   -- LEAVE = break, ITERATE = continue
END LOOP;
```

| Form | When it stops |
| --- | --- |
| `WHILE ... DO` | checks the condition **before** each round |
| `REPEAT ... UNTIL` | checks the condition **after** each round (runs at least once) |
| `LOOP` | never stops on its own, you must exit with `LEAVE` |

### Full example: creating an order inside a transaction

This procedure combines everything above: variables, a transaction, a lock (`FOR UPDATE`), a stock check, and error handling.

```sql
DELIMITER //

-- create a procedure that makes a new order and reduces stock
CREATE PROCEDURE sp_create_new_order(
    IN p_user_id    INT,   -- user placing the order
    IN p_product_id INT,   -- product being bought
    IN p_quantity   INT   -- quantity being bought
)
BEGIN
    DECLARE v_stock INT;   -- current product stock
    DECLARE v_price DECIMAL(12,2);   -- product price
    DECLARE v_order_id INT;   -- id of the new order

    DECLARE EXIT HANDLER FOR SQLEXCEPTION   -- on any error: run this block, then exit
    BEGIN
        ROLLBACK;     -- undo all changes
        RESIGNAL;     -- pass the error on to the caller
    END;

    START TRANSACTION;   -- start a transaction: all steps succeed or none do

    -- copy the product's stock and price into variables
    SELECT stock, price INTO v_stock, v_price
    FROM products WHERE id = p_product_id
    FOR UPDATE;                                 -- lock the product row so other orders cannot change it

    IF v_stock IS NULL THEN   -- product not found
        -- raise an error; the handler will roll back
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product not found';
    END IF;

    IF v_stock < p_quantity THEN   -- stock is lower than the quantity ordered
        -- raise an insufficient stock error
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Insufficient stock';
    END IF;

    -- create the new order, total = price x quantity
    INSERT INTO orders (user_id, total_amount, status) VALUES (p_user_id, v_price * p_quantity, 'PENDING');
    SET v_order_id = LAST_INSERT_ID();   -- keep the id of the order just created

    -- save the order details, including the price at purchase
    INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
    VALUES (v_order_id, p_product_id, v_price, p_quantity);

    -- reduce the stock by the quantity bought
    UPDATE products SET stock = stock - p_quantity WHERE id = p_product_id;

    COMMIT;   -- save all the changes permanently
END //

DELIMITER ;
```

The flow:

1. Get the product's stock and price, and **lock** the row at the same time (`FOR UPDATE`) so no other order changes the stock at the same moment.
2. If the product does not exist or the stock is too low, raise an error with `SIGNAL`.
3. Create the order, save its details, then reduce the stock.
4. `COMMIT`.
5. If an error happens at any step, the handler at the top runs `ROLLBACK` (cancel everything) and then `RESIGNAL` (pass the error on to the caller).

```anim
{
  "title": "The flow of the sp_create_new_order procedure",
  "layout": "flow",
  "nodes": [
    {"id": "lock", "label": "read + lock", "sub": "`FOR UPDATE`"},
    {"id": "check", "label": "check stock", "sub": "exists? enough?"},
    {"id": "write", "label": "create order", "sub": "details, reduce stock"},
    {"id": "commit", "label": "COMMIT"},
    {"id": "handler", "label": "handler", "sub": "`ROLLBACK`, `RESIGNAL`"}
  ],
  "edges": [
    {"from": "lock", "to": "check"},
    {"from": "check", "to": "write"},
    {"from": "write", "to": "commit"},
    {"from": "check", "to": "handler", "label": "`SIGNAL`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["lock"], "text": "Get the product's stock and price, and lock the row with `FOR UPDATE`."},
    {"nodes": ["check"], "edges": ["lock>check"], "text": "Check: does the product exist, and is there enough stock?"},
    {"nodes": ["write"], "edges": ["check>write"], "text": "If it passes, create the order, save its details, then reduce the stock."},
    {"nodes": ["commit"], "edges": ["write>commit"], "token": {"edge": "write>commit", "label": "COMMIT"}, "text": "`COMMIT`: all changes are saved permanently."},
    {"nodes": ["check"], "edges": ["check>handler"], "token": {"edge": "check>handler", "label": "error"}, "text": "If the product does not exist or the stock is too low, `SIGNAL` raises an error."},
    {"nodes": ["handler"], "text": "For an error at any step, the handler runs `ROLLBACK`, then `RESIGNAL` to the caller."}
  ]
}
```

What is improved compared with a simple version: the price comes from the table (not a fixed number), the stock is checked and locked **inside** the transaction with `FOR UPDATE`, and any error cancels the whole transaction.

## Errors: `SIGNAL`, handlers, `RESIGNAL`

This section answers two questions: how to **raise your own error**, and how to **catch errors** that happen inside a procedure.

**`SIGNAL`** raises your own error, for example when data breaks a business rule:

```sql
-- raise your own error. SQLSTATE '45000' = "unhandled user-defined exception"
SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Price change percentage cannot be 0';
```

A **handler** is code that runs automatically when an error or a certain condition happens. There are two kinds:

- `EXIT`: run the handler, then **leave** the `BEGIN ... END` block.
- `CONTINUE`: run the handler, then **continue** with the next statement.

```sql
-- EXIT: run the handler block, then leave the BEGIN...END
DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;

-- CONTINUE: run the handler, then continue with the next statement
DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;   -- used together with a CURSOR
DECLARE CONTINUE HANDLER FOR SQLWARNING SET has_warning = TRUE;  -- note the warning, then go on

-- catch a specific error
DECLARE EXIT HANDLER FOR 1062 BEGIN ... END;              -- duplicate entry
DECLARE EXIT HANDLER FOR SQLSTATE '23000' BEGIN ... END;  -- constraint violation
```

Conditions you can catch:

| Condition | Catches |
| --- | --- |
| `SQLEXCEPTION` | all errors |
| `SQLWARNING` | all warnings |
| `NOT FOUND` | no rows (cursor exhausted, empty `SELECT INTO`) |
| MySQL error number (`1062`) | a specific error |
| `SQLSTATE 'xxxxx'` | a standard group of errors |

**Important:** use `RESIGNAL` inside a handler to pass the original error on to the caller. Without `RESIGNAL`, the error is "swallowed" (silently lost), and the application thinks the procedure succeeded.

## Cursor (rarely used)

A **cursor** reads a query result **row by row** inside a procedure, so each row can be processed one at a time.

```sql
DECLARE done BOOLEAN DEFAULT FALSE;   -- flag: have we run out of rows?
DECLARE v_id INT;   -- holds the id of each row
-- cursor that reads PENDING order ids one at a time
DECLARE cur CURSOR FOR SELECT id FROM orders WHERE status = 'PENDING';
DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;   -- no rows left: set done to TRUE

OPEN cur;   -- run the cursor query
read_loop: LOOP   -- repeat for every row
    FETCH cur INTO v_id;   -- read the next row into v_id
    IF done THEN LEAVE read_loop; END IF;   -- leave the loop when rows run out
    -- process v_id
END LOOP;
CLOSE cur;   -- close the cursor when done
```

How it works:

1. `OPEN cur`: run the query.
2. `FETCH cur INTO v_id`: take the next row.
3. When there are no rows left, the `NOT FOUND` handler sets `done` to `TRUE`, and the loop stops with `LEAVE`.
4. `CLOSE cur`: close the cursor.

```anim
{
  "title": "A cursor: reading rows one by one",
  "layout": "flow",
  "nodes": [
    {"id": "open", "label": "`OPEN cur`"},
    {"id": "fetch", "label": "`FETCH cur`"},
    {"id": "proc", "label": "process `v_id`"},
    {"id": "close", "label": "`CLOSE cur`"}
  ],
  "edges": [
    {"from": "open", "to": "fetch"},
    {"from": "fetch", "to": "proc"},
    {"from": "proc", "to": "fetch", "dashed": true},
    {"from": "fetch", "to": "close", "label": "no rows: `LEAVE`"}
  ],
  "steps": [
    {"nodes": ["open"], "text": "`OPEN cur`: run the query."},
    {"nodes": ["fetch"], "edges": ["open>fetch"], "text": "`FETCH cur INTO v_id`: take the next row."},
    {"nodes": ["proc"], "edges": ["fetch>proc"], "token": {"edge": "fetch>proc", "label": "v_id"}, "text": "Process `v_id` inside the loop."},
    {"nodes": ["fetch"], "edges": ["proc>fetch"], "token": {"edge": "proc>fetch", "label": "next"}, "text": "Back to `FETCH` for the next row; repeat for every row."},
    {"nodes": ["fetch"], "text": "When there are no rows left, the `NOT FOUND` handler sets `done` to `TRUE`."},
    {"nodes": ["close"], "edges": ["fetch>close"], "token": {"edge": "fetch>close", "label": "done"}, "text": "The loop stops with `LEAVE`, then `CLOSE cur` closes the cursor."}
  ]
}
```

Notes:

- The `DECLARE` order is required: variables → cursor → handler.
- Usually one `UPDATE ... WHERE` is far faster than a cursor. So use a cursor only when each row needs different logic.

## Stored function

A function returns **one value** and can be used directly inside a query, just like the built-in `ROUND()` or `UPPER()`.

Example: calculating the net amount (amount minus fee):

```sql
DELIMITER //

-- create a function that calculates amount minus fee
CREATE FUNCTION fn_net_amount(p_amount DECIMAL(15,2), p_fee DECIMAL(15,2))
RETURNS DECIMAL(15,2)   -- type of the returned value
DETERMINISTIC   -- same input always gives the same output
BEGIN
    RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- return amount - fee, treating NULL as 0
END //

DELIMITER ;

-- use the function directly in a query for every payment
SELECT id, amount, fee, fn_net_amount(amount, fee) AS net FROM payments;
```

What to know:

- Function parameters are always `IN` (you do not write it).
- If binary logging is on (the default in MySQL 8) and `log_bin_trust_function_creators` = 0, a function must declare what kind it is. Otherwise you get error 1418. The choices:
  - `DETERMINISTIC`: same input → always the same output,
  - `NO SQL`: contains no SQL statements,
  - `READS SQL DATA`: only reads data, never changes it.
- A function used in `WHERE` on a column means the index is **not used**, and the function runs for every row.

### Procedure vs function

| | Procedure | Function |
| --- | --- | --- |
| Called with | `CALL sp_x(...)` | inside a query: `SELECT fn_x(...)` |
| Result | result sets, `OUT` parameters | one value via `RETURN` |
| `START TRANSACTION`/`COMMIT` allowed | yes | no |
| Good for | multi-step business processes | small reusable calculations |

## Managing procedures and functions

These commands list, show, and delete procedures and functions:

```sql
SHOW PROCEDURE STATUS WHERE Db = DATABASE();   -- list procedures in the current database
SHOW FUNCTION STATUS WHERE Db = DATABASE();   -- list functions in the current database
SHOW CREATE PROCEDURE sp_create_new_order;   -- show the full code of the procedure

DROP PROCEDURE IF EXISTS sp_create_new_order;   -- delete the procedure if it exists
DROP FUNCTION IF EXISTS fn_net_amount;   -- delete the function if it exists
```

A procedure's body **cannot be changed** with `ALTER`. To change it, `DROP PROCEDURE IF EXISTS` and then `CREATE` it again (MySQL 8 has no `CREATE OR REPLACE PROCEDURE`).

## Logic in the database or in the application?

| In a stored procedure | In application code |
| --- | --- |
| fewer network round trips | easy to test, debug, and review |
| logic sits close to the data | lives in version control with the rest of the code |
| can be shared by many different applications | easier to switch databases |

Most modern backend teams keep business logic in the application (with transactions opened from the application), and use procedures/triggers only for special cases such as auditing or batch jobs.
