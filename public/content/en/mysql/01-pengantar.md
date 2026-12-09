**MySQL** is a **relational database** (RDBMS). That means data is stored in **tables** made of rows and columns, a bit like an Excel sheet. One table can be linked to another through a connecting column called a **key**. To read and change the data, we use a language called **SQL**.

These notes use **MySQL 8** with **InnoDB**. InnoDB is a **storage engine**, the "engine" inside MySQL that actually writes the data to disk. InnoDB has been the default since MySQL 5.5, so you usually don't need to set it.

**Used for:** almost any backend application whose data is well-structured and must always be correct. For example users, products, orders, payments, and balances.

## SQL command groups

There are many SQL commands, but they can be grouped by what they do. These group names show up a lot in articles and docs, so it is enough to know what they mean.

| Group | Stands for | Commands | Used for |
| --- | --- | --- | --- |
| DDL | Data Definition Language | `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME` | setting the **shape**: databases, tables, indexes |
| DML | Data Manipulation Language | `INSERT`, `UPDATE`, `DELETE` | changing the **contents** |
| DQL | Data Query Language | `SELECT` | reading data |
| DCL | Data Control Language | `GRANT`, `REVOKE` | access rights (who may do what) |
| TCL | Transaction Control Language | `START TRANSACTION`, `COMMIT`, `ROLLBACK`, `SAVEPOINT` | transactions |

In short: DDL takes care of the "container", DML and DQL take care of what is "inside".

## Connecting to MySQL

Before running SQL, you need to log in (connect) to the MySQL server from a terminal. `-u` is the user name, `-p` means you will be asked for the password, `-h` is the server address, and `-P` is the port number.

```bash
mysql -u root -p                     # local, prompts for the password
mysql -h 127.0.0.1 -P 3306 -u root -p belajar_mysql  # open belajar_mysql right away
docker exec -it mysql mysql -u root -p  # log in to MySQL inside a Docker container
```

## Databases

One MySQL server can hold many **databases**. A database is a group of tables for one application, for example `belajar_mysql`. Before creating tables, pick which database to use with `USE`.

```sql
SHOW DATABASES;        -- list all databases on the server

CREATE DATABASE belajar_mysql;   -- create a new database
-- create it only if missing, so no error if it already exists
CREATE DATABASE IF NOT EXISTS belajar_mysql
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;  -- can store every character + emoji

USE belajar_mysql;      -- select the active database
SELECT DATABASE();      -- check the active database

DROP DATABASE belajar_mysql;           -- deletes it along with ALL its tables
DROP DATABASE IF EXISTS belajar_mysql; -- delete it, but no error if it doesn't exist
```

**Careful:** `DROP DATABASE` deletes the database together with **all** its tables and data.

**Use `utf8mb4`, not `utf8`.** `CHARACTER SET` decides which characters can be stored. In MySQL, `utf8` uses only 3 bytes per character, so it cannot store emoji. `utf8mb4` uses up to 4 bytes and can store everything. In MySQL 8, `utf8mb4` is already the default.

## Looking at the structure

These commands let you "peek" inside a database: which tables exist, what columns they have, and what indexes they have.

```sql
SHOW TABLES;                -- list the tables in the active database
DESCRIBE products;          -- see the columns and their types (same as DESC products;)
SHOW COLUMNS FROM products; -- same as DESCRIBE
SHOW CREATE TABLE products; -- the full CREATE statement, including constraints and indexes
SHOW INDEX FROM products;   -- see which indexes this table has
```

`SHOW CREATE TABLE` is most useful when you need the name of a constraint that MySQL generated automatically. For example before dropping a foreign key, because you have to drop it by name.

## Common data types

Every column needs a **data type**, the kind of value it is allowed to hold: numbers, text, dates, and so on. Picking the right type saves space and makes wrong data harder to store.

### Numbers

| Type | Size | Range / notes |
| --- | --- | --- |
| `TINYINT` | 1 byte | -128 to 127 (`UNSIGNED`: 0–255) |
| `INT` | 4 bytes | about ±2.1 billion (`UNSIGNED`: 0–4.2 billion) |
| `BIGINT` | 8 bytes | very large, good for IDs in big tables and money amounts in the smallest unit |
| `DECIMAL(p,s)` | varies | **exact** numbers. `p` = total digits, `s` = digits after the decimal point. `DECIMAL(15,2)` → 13 digits + 2 decimals |
| `FLOAT`, `DOUBLE` | 4 / 8 bytes | approximate numbers (floating point), can be slightly off |

Examples of these as column types (a piece of a `CREATE TABLE`, covered in chapter 2):

```sql
-- number columns in the products table
id        BIGINT UNSIGNED,  -- product id, fits very large numbers
min_order TINYINT UNSIGNED, -- minimum order: 0–255 is enough
quantity  INT UNSIGNED,     -- product stock, cannot be negative
price     DECIMAL(15,2),    -- exact price: 13 digits + 2 decimals
rating    FLOAT,            -- average review score, may be slightly off
weight_kg DOUBLE            -- approximate weight, more precise than FLOAT
```

`UNSIGNED` means "no minus sign": the number cannot be negative, and in exchange its upper limit doubles. Good for IDs, stock, and prices.

> **Always use `DECIMAL` or `BIGINT` for money** (in the smallest unit, such as cents), **never `FLOAT`/`DOUBLE`**. Floating point stores numbers approximately. For example `0.1 + 0.2` is not exactly `0.3`. For money, even a tiny difference is a problem.

### Text

| Type | Max length | Notes |
| --- | --- | --- |
| `CHAR(n)` | n characters, always padded to full length | good for values that are always the same length: country codes, a card's `last_four` |
| `VARCHAR(n)` | n characters | the most common: names, emails |
| `TEXT` | about 64 KB | descriptions, article bodies. Cannot have a normal `DEFAULT` |
| `MEDIUMTEXT`, `LONGTEXT` | 16 MB / 4 GB | very long content |
| `ENUM('a','b')` | one value from a list | status: `ENUM('pending','success','failed')` |

Examples:

```sql
-- text columns in the products table
origin_country CHAR(2),        -- country of origin, always 2 letters: 'ID'
name           VARCHAR(100),   -- product name, the most common text type
description    TEXT,           -- product description
detail_page    MEDIUMTEXT,     -- a very long detail page
raw_import     LONGTEXT,       -- raw imported data, up to 4 GB
status         ENUM('active','inactive') -- only one of these values
```

In short: when in doubt, use `VARCHAR`. Use `TEXT` only for long writing.

### Date and time

| Type | Example | Notes |
| --- | --- | --- |
| `DATE` | `2026-03-01` | date only |
| `TIME` | `14:30:00` | time only |
| `DATETIME` | `2026-03-01 14:30:00` | stored as is, no time zone |
| `TIMESTAMP` | `2026-03-01 14:30:00` | stored as UTC, then converted to the reading connection's time zone (`time_zone`) when read. Only goes up to the year 2038 |
| `YEAR` | `2026` | year only |

Examples:

```sql
-- date and time columns in the merchants table
joined_date  DATE,       -- join date only: '2026-03-01'
open_time    TIME,       -- opening time only: '08:00:00'
verified_at  DATETIME,   -- stored as is, no time zone
created_at   TIMESTAMP,  -- stored as UTC, read in the connection's time_zone
founded_year YEAR        -- founding year only: 2026
```

The difference between `DATETIME` and `TIMESTAMP`: `DATETIME` is like writing a time on paper, what you write is what you read. `TIMESTAMP` adjusts to the time zone, so a connection using Jakarta time and a connection using London time will see different clock times for the same moment.

### Others

| Type | Notes |
| --- | --- |
| `BOOLEAN` / `BOOL` | actually `TINYINT(1)`. `TRUE` = 1, `FALSE` = 0 |
| `JSON` | a JSON document whose format is checked first. Covered in chapter 11 |
| `BLOB` | binary data (file contents). Large files are better kept in object storage, with the database storing only the URL |

Examples:

```sql
-- other columns in the users table
is_active BOOLEAN,  -- TRUE / FALSE, stored as 1 / 0
married   BOOL,     -- another name for BOOLEAN
settings  JSON,     -- user settings in JSON format (chapter 11)
avatar    BLOB      -- a small image. Large files: store only the URL
```

## Comments

Comments are notes inside SQL that are not run.

```sql
-- single-line comment (a space after -- is required)
# MySQL-style single-line comment
/* multi-line
   comment */
```

## Upper and lower case

In MySQL, some things care about upper/lower case and some don't. This often confuses people, so here is the list:

- **SQL keywords don't care.** `SELECT` is the same as `select`.
- **Table and database names do care on Linux**, but not on Windows and macOS (controlled by the `lower_case_table_names` setting). Example of the problem: a table `Categories` is created on Windows, then moved to a Linux server. A query that writes `categories` (lowercase) will not find the table. To be safe, keep table names all lowercase in `snake_case` (words separated by underscores).
- **Column names don't care.**
- **Text comparisons usually don't care.** The reason is the **collation**, the rule for comparing and sorting text. The default collation ends in `_ci` (case insensitive = ignores upper/lower case). So `WHERE language = 'in_id'` still matches `'in_ID'`.

## Common naming conventions

MySQL does not force any naming. But consistent names make things easier to read, especially once you have dozens of tables.

| Object | Example |
| --- | --- |
| table | `orders`, `order_details` (plural or singular, just be consistent) |
| primary key | `id` |
| foreign key | `user_id`, `product_id` |
| FK constraint | `fk_orders_users` |
| index | `idx_orders_status`, `idx_payments_merchant_status` |
| view | `vw_rekap_penjualan` |
| procedure / function / trigger | `sp_create_order`, `fn_net_amount`, `trg_log_price_change` |
