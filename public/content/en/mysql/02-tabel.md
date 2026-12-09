This chapter covers how to create a table, change its shape, empty it, and drop it.

## `CREATE TABLE`

`CREATE TABLE` makes a new table. Inside the brackets you list the columns. Each column has a name, a data type, and then extra attributes (for example whether it must be filled).

```sql
-- create a products table: code, name, description, price, stock, created time
CREATE TABLE products (
    id          VARCHAR(10)   NOT NULL,
    name        VARCHAR(100)  NOT NULL,
    description TEXT,
    price       INT UNSIGNED  NOT NULL,
    quantity    INT UNSIGNED  NOT NULL DEFAULT 0,
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE = InnoDB;
```

How to read the example above:

- `id VARCHAR(10) NOT NULL`: column `id`, holds text up to 10 characters, must be filled.
- `description TEXT`: there is no `NOT NULL`, so it may be empty.
- `quantity ... DEFAULT 0`: if it is not given on insert, it becomes 0 automatically.
- `PRIMARY KEY (id)`: column `id` becomes the **primary key**, the unique identifier of each row (like an ID card number). It cannot repeat and cannot be empty.
- `ENGINE = InnoDB`: use the InnoDB storage engine (it is already the default anyway).

The primary key can also be written right next to its column:

```sql
-- create a categories table whose id is filled in automatically
CREATE TABLE categories (
    id   INT NOT NULL AUTO_INCREMENT PRIMARY KEY,  -- id counts up by itself: 1, 2, 3, ...
    name VARCHAR(50) NOT NULL
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS categories (...); -- no error if the table already exists
```

## Column attributes

Attributes are extra rules attached to a column. These are the most common:

| Attribute | Purpose |
| --- | --- |
| `NOT NULL` | the column must be filled |
| `NULL` | may be empty (this is the default if you write nothing) |
| `DEFAULT value` | automatic value when the column is not given on insert |
| `AUTO_INCREMENT` | a number that goes up automatically (1, 2, 3, ...). The column must have an index (usually the primary key), and only one per table |
| `UNSIGNED` | the number cannot be negative |
| `UNIQUE` | values cannot repeat |
| `PRIMARY KEY` | the row's identifier: unique and `NOT NULL` |
| `DEFAULT CURRENT_TIMESTAMP` | filled with the current time on insert |
| `ON UPDATE CURRENT_TIMESTAMP` | set to the current time automatically every time the row is updated |
| `COMMENT 'text'` | a note for the column |

Several of these attributes in one table:

```sql
-- admin table: automatic id, unique email, a column note
CREATE TABLE admin (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY, -- 1, 2, 3, ...
    first_name  VARCHAR(50)  NOT NULL,          -- required
    last_name   VARCHAR(50)  NULL,              -- may be empty
    email       VARCHAR(100) NULL UNIQUE,       -- no duplicates
    -- never negative, starts at 0, has a note
    login_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'login count'
) ENGINE = InnoDB;
```

A very common pattern for time columns. Almost every table has these three:

```sql
created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, -- when the row was created, filled automatically
-- when it was last changed, updates itself on every row update
updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
deleted_at TIMESTAMP NULL -- soft delete: NULL = not deleted yet
```

- `created_at`: when the row was created, filled automatically.
- `updated_at`: when it was last changed, updates itself on every update.
- `deleted_at`: used for **soft delete**, "deleting" without really deleting. The row stays, it just gets a timestamp. While it is `NULL`, the row is not deleted.

## `AUTO_INCREMENT` and `LAST_INSERT_ID()`

With `AUTO_INCREMENT`, you don't have to fill in `id` yourself. The catch is that after an insert you often need to know which id was just created (for example to save order details). That is what `LAST_INSERT_ID()` is for.

```sql
INSERT INTO admin (first_name, last_name) VALUES ('jason', 'tong'); -- id is generated automatically
SELECT LAST_INSERT_ID(); -- the id just created by THIS connection
```

- `LAST_INSERT_ID()` is tracked **per connection**. So even if other users are inserting at the same time, you still get the id from your own insert.
- When inserting many rows at once, it returns the id of the **first row** of that batch.
- Numbers already used by a failed or rolled-back insert are not reused. So ids can "skip", for example 1, 2, 5. That is normal, not a bug.

## `ALTER TABLE`

`ALTER TABLE` changes the shape of an existing table without rebuilding it from scratch. For example adding a column, dropping a column, or renaming.

```sql
-- add a column (at the end, after a given column, or at the very front)
ALTER TABLE products ADD COLUMN category ENUM('Makanan','Minuman','Lain-Lain'); -- at the end
ALTER TABLE products ADD COLUMN category VARCHAR(50) AFTER name; -- after the name column
ALTER TABLE products ADD COLUMN code VARCHAR(10) FIRST;           -- at the very front

-- several changes in one statement (faster for large tables)
ALTER TABLE users
    ADD COLUMN email      VARCHAR(100),
    ADD COLUMN balance    INT DEFAULT 0,
    ADD COLUMN birth_date DATE,
    ADD COLUMN married    BOOLEAN DEFAULT FALSE;

-- drop a column
ALTER TABLE products DROP COLUMN category;

-- change a column's type / attributes (the full definition must be rewritten)
ALTER TABLE user_logs MODIFY created_at BIGINT NOT NULL;

-- rename a column
ALTER TABLE users RENAME COLUMN name TO first_name;              -- name only, type unchanged
ALTER TABLE users CHANGE name first_name VARCHAR(100) NOT NULL; -- rename + change type

-- rename a table
ALTER TABLE user RENAME TO users;
RENAME TABLE user TO users;       -- another way, same result

-- add a primary key to a table that has none
ALTER TABLE category ADD PRIMARY KEY (id);

-- add / drop a constraint (details in chapter 7)
ALTER TABLE products ADD CONSTRAINT price_check CHECK (price >= 1000); -- price min. 1000
ALTER TABLE products DROP CONSTRAINT price_check; -- remove that rule (MySQL 8.0.19+)

-- add / drop an index (details in chapter 7)
ALTER TABLE products ADD INDEX name_index (name); -- faster product search by name
ALTER TABLE products DROP INDEX name_index;       -- remove that index again
```

| Clause | Purpose |
| --- | --- |
| `ADD COLUMN` | add a column |
| `DROP COLUMN` | drop a column and its data |
| `MODIFY` | change type/attributes, keep the name |
| `CHANGE old new type` | change name and type at once |
| `RENAME COLUMN a TO b` | change the name only (MySQL 8) |
| `ADD CONSTRAINT`, `DROP CONSTRAINT` | constraints (chapter 7) |
| `ADD INDEX`, `DROP INDEX` | indexes (chapter 7) |

A note on `MODIFY`: you must write the **full** column definition again. If it was `BIGINT NOT NULL` and you write only `BIGINT`, the `NOT NULL` is lost.

> **Gotcha:** a `MODIFY` that makes a type smaller can cut off or corrupt existing data. For example `VARCHAR(100)` to `VARCHAR(20)` (long text gets cut), or `TIMESTAMP` to `BIGINT`. In strict mode, MySQL refuses if the old data does not fit. Check the data first, or empty the table.

## Deleting data vs dropping a table

There are several ways to "delete", and their effects are very different. Tell apart deleting the **contents** of a table from deleting the **table itself**.

| Command | Effect | Can be rolled back? | `AUTO_INCREMENT` |
| --- | --- | --- | --- |
| `DELETE FROM t;` | deletes every row one by one, `DELETE` triggers run | yes | continues from the last number |
| `DELETE FROM t WHERE ...;` | deletes only the matching rows | yes | continues |
| `TRUNCATE TABLE t;` | empties the table by recreating it. Very fast, triggers do not run | **no** (saved permanently right away, called an implicit commit) | **back to 1** |
| `DROP TABLE t;` | removes the table, its shape and its data | **no** | – |

Example: a table has rows with ids 1 to 10. After `DELETE FROM t;`, the next insert gets id 11. After `TRUNCATE TABLE t;`, the next insert gets id 1.

`TRUNCATE` is refused if this table is referenced by a foreign key from another table.

## Temporary tables and copies

Sometimes you need a helper table for a short while, or want a backup before changing a lot of data.

- **Temporary table**: a table that only lives as long as this connection. When the connection closes, the table disappears by itself.
- **Table copy**: `LIKE` copies only the shape (no data), then `INSERT ... SELECT` copies the data.

```sql
-- save each user's total spending into a helper table
-- lives only for this connection, disappears automatically
CREATE TEMPORARY TABLE tmp_report AS
SELECT user_id, SUM(total_amount) AS total FROM orders GROUP BY user_id;

-- copy the structure only (including indexes)
CREATE TABLE products_backup LIKE products;

-- copy the data
INSERT INTO products_backup SELECT * FROM products;
```

`CREATE TABLE ... LIKE` + `INSERT ... SELECT` is a quick way to make a backup before running a big change.
