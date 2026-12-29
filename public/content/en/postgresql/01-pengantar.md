**PostgreSQL** (often shortened to **Postgres**) is an open source relational database, just like MySQL. The difference is that PostgreSQL is known for **following the SQL standard strictly** and for having many extra features, for example:

- the `JSONB` data type (stores JSON and can be searched quickly), arrays, and `UUID`
- fulltext search (searching for words inside text)
- extra index types besides the usual one, namely GIN and GiST
- extensions (add-on features you can install)
- DDL that can be rolled back. DDL means commands that change structure, like `CREATE TABLE` or `ALTER TABLE`. In PostgreSQL, these can be undone when they run inside a transaction.

These notes use **PostgreSQL 16–18**. Every chapter compares it with MySQL: "in MySQL it works like this, in PostgreSQL it works like this".

**Good for:**

- backend applications whose data must always be consistent and correct
- complex analytical queries (reports, statistics)
- data whose shape is not fixed (stored as JSONB)
- location/map data (with the PostGIS extension)
- systems that need extra features through extensions

The PostgreSQL-only features related to this chapter, namely PostgreSQL-specific data types (`BOOLEAN`, `UUID`, arrays, `ENUM`, and more) and extensions, are covered in chapter 16 (PostgreSQL-Only Features).

## Structure: cluster → database → schema → table

This section explains how PostgreSQL groups tables. There is one extra level that MySQL does not have: the **schema**.

A **schema** is a "folder" inside a database for grouping tables. Every database has a built-in schema called `public`. If you create a table without naming a schema, it goes into `public`.

```anim
{
  "title": "PostgreSQL structure: cluster → database → schema → table",
  "layout": "graph",
  "nodes": [
    {"id": "srv", "label": "server", "sub": "cluster"},
    {"id": "db", "label": "database", "sub": "`belajar`"},
    {"id": "pub", "label": "schema `public`", "sub": "default"},
    {"id": "aud", "label": "schema `audit`"},
    {"id": "prod", "label": "`products`", "sub": "table", "kind": "end"},
    {"id": "ord", "label": "`orders`", "sub": "table", "kind": "end"},
    {"id": "ph", "label": "`price_history`", "sub": "table", "kind": "end"}
  ],
  "edges": [
    {"from": "srv", "to": "db"},
    {"from": "db", "to": "pub"},
    {"from": "db", "to": "aud"},
    {"from": "pub", "to": "prod"},
    {"from": "pub", "to": "ord"},
    {"from": "aud", "to": "ph"}
  ],
  "steps": [
    {"nodes": ["srv", "db"], "edges": ["srv>db"], "text": "One server (cluster) holds the database `belajar`."},
    {"nodes": ["pub", "aud"], "edges": ["db>pub", "db>aud"], "text": "Inside the database there are schemas, \"folders\" for grouping tables. The built-in schema is called `public`."},
    {"nodes": ["prod", "ord"], "edges": ["pub>prod", "pub>ord"], "text": "A table created without naming a schema goes into `public`: here `products` and `orders`."},
    {"nodes": ["ph"], "edges": ["aud>ph"], "text": "The schema `audit` holds `price_history`. From the same database, a query to another schema works directly: `audit.price_history`."}
  ]
}
```

In this example, one server holds the database `belajar`. Inside it there are two schemas: `public` (with `products` and `orders`) and `audit` (with `price_history`).

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Levels | server → database → table | server → database → **schema** → table |
| A MySQL "database" is roughly the same as | – | a **schema** (a group of tables usable within one connection) |
| Query another database | possible: `other_db.table` | **not possible** directly. What works is another schema: `audit.price_history` |
| Switch database | `USE belajar;` | there is no `USE`. Open a new connection to that database (`\c belajar` in psql) |

So where in MySQL you would create many databases and query across them, in PostgreSQL the equivalent is **many schemas inside one database**.

That is also why `USE belajar;` in pgAdmin gives an error. In pgAdmin, you choose a database by opening the Query Tool from the database you want.

## Logging in with `psql`

`psql` is the official command line app for connecting to PostgreSQL, similar to `mysql` for MySQL. Some ways to use it:

```bash
psql -U postgres                          # log in as postgres, database = user name
psql -h 127.0.0.1 -p 5432 -U postgres -d belajar  # log in to a specific host, port, and database
psql "postgresql://postgres:secret@localhost:5432/belajar"  # log in with one connection string
docker exec -it postgres psql -U postgres  # open psql inside the Docker container
```

- Line one: log in as the `postgres` user. If no database is given, it opens the database with the same name as the user.
- Line two: give the host, port, user, and database one by one.
- Line three: all the info combined into one address (a connection string).
- Line four: enter PostgreSQL running in a Docker container named `postgres`.

### `psql` meta commands

Commands that start with a backslash (`\`) are called **meta commands**. They only exist in the `psql` app. They are not SQL, so they do not work in pgAdmin or from application code.

| Command | What it does | MySQL equivalent |
| --- | --- | --- |
| `\l` | list databases | `SHOW DATABASES;` |
| `\c belajar` | switch to the `belajar` database | `USE belajar;` |
| `\dn` | list schemas | – |
| `\dt` | list tables | `SHOW TABLES;` |
| `\d products` | table structure, indexes, and constraints | `DESC` + `SHOW CREATE TABLE` |
| `\di`, `\dv`, `\df` | list indexes, views, functions | |
| `\du` | list roles/users | |
| `\x` | show results vertically (easier to read when there are many columns) | `\G` |
| `\timing` | show how long a query took | |
| `\i file.sql` | run the contents of an SQL file | `source file.sql` |
| `\q` | quit | `exit` |

A sample `psql` session using the commands in the table above:

```sql
-- put comments on their own line, not after a meta command
-- list databases, then switch to the belajar database
\l
\c belajar
-- list schemas and tables
\dn
\dt
-- full structure of the products table
\d products
-- list indexes, views, and functions
\di
\dv
\df
-- list roles/users
\du
-- toggle vertical output, toggle query timing
\x
\timing
-- run an SQL file, then quit
\i file.sql
\q
```

If you need the same info through plain SQL (which also works in pgAdmin and from code), use these queries:

```sql
SELECT datname FROM pg_database;                                  -- list databases
SELECT current_database();                                        -- current database
SELECT tablename FROM pg_tables WHERE schemaname = 'public';      -- list tables
SELECT column_name, data_type FROM information_schema.columns
WHERE table_name = 'products';                                    -- products table columns
```

## Databases and schemas

This section has the commands for creating and dropping databases and schemas.

```sql
CREATE DATABASE belajar;            -- create a new database
-- create a UTF-8 database from the clean built-in template
CREATE DATABASE belajar ENCODING 'UTF8' TEMPLATE template0;
DROP DATABASE belajar;              -- drop the database (fails while a connection uses it)
DROP DATABASE IF EXISTS belajar;    -- drop only if it exists, no error otherwise

CREATE SCHEMA audit;                -- create a new schema called audit
CREATE TABLE audit.price_history (...);  -- create a table inside the audit schema
SHOW search_path;                   -- show the schema search order (default: "$user", public)
SET search_path TO audit, public;   -- unprefixed tables are looked up in audit first, then public
```

Quick explanation:

- `ENCODING 'UTF8' TEMPLATE template0` creates the new database with UTF-8 encoding, based on the clean built-in template.
- A database that a connection is currently using **cannot be dropped**. Close that connection first.
- `search_path` is the list of schemas searched, in order, when you write a table name **without** a schema name in front. The default is `"$user", public`: first look for a schema with the same name as the user, then `public`. After `SET search_path TO audit, public;`, the query `SELECT * FROM price_history` finds the table in the `audit` schema.

**Gotcha:** `CREATE DATABASE` cannot run inside a transaction. In pgAdmin, run it on its own, not together with other commands.

## Data types

Most data types are similar to MySQL. This section focuses on the ones that differ.

### Numbers

| Type | Size | Notes |
| --- | --- | --- |
| `SMALLINT` | 2 bytes | up to ±32 thousand |
| `INTEGER` / `INT` | 4 bytes | up to ±2.1 billion |
| `BIGINT` | 8 bytes | for IDs of big tables |
| `NUMERIC(p,s)` / `DECIMAL(p,s)` | varies | exact numbers with no rounding, use for **money** |
| `REAL`, `DOUBLE PRECISION` | 4 / 8 bytes | decimal numbers (floating point), can be slightly off |
| `SERIAL`, `BIGSERIAL` | 4 / 8 bytes | an integer whose number goes up automatically (the old way) |
| `GENERATED ALWAYS AS IDENTITY` | – | auto increment following the SQL standard (**recommended**) |

Examples of the types in the table above:

```sql
CREATE TABLE products (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- automatic id
    stock     INTEGER NOT NULL DEFAULT 0,     -- a normal whole number
    min_order SMALLINT NOT NULL DEFAULT 1,    -- a small number, 2 bytes is enough
    weight_g  INT,                            -- INT = INTEGER
    price     NUMERIC(12,2) NOT NULL,         -- money: exact number, 2 decimals
    discount  DECIMAL(5,2),                   -- DECIMAL is the same as NUMERIC
    rating    REAL,                           -- 4-byte decimal, can be slightly off
    score     DOUBLE PRECISION                -- 8-byte decimal
);

-- the old way: SERIAL / BIGSERIAL
CREATE TABLE categories (id SERIAL PRIMARY KEY, name TEXT);         -- INTEGER id
CREATE TABLE product_views (id BIGSERIAL PRIMARY KEY, views INT);  -- BIGINT id
```

Two things PostgreSQL does not have:

- **No `UNSIGNED`.** In MySQL, `INT UNSIGNED` means it cannot be negative. In PostgreSQL, write the rule yourself: `CHECK (stock >= 0)`.
- **No `TINYINT`.** Use `SMALLINT`.

### Text

| Type | Notes |
| --- | --- |
| `TEXT` | any length, and **not slower** than `VARCHAR`. This is the default choice in PostgreSQL |
| `VARCHAR(n)` | text with a maximum of n characters |
| `CHAR(n)` | always n long, padded with spaces. Rarely used |

Examples of the types in the table above:

```sql
CREATE TABLE merchants (
    name         TEXT NOT NULL,          -- any length, the default choice
    phone        VARCHAR(15),            -- at most 15 characters
    country_code CHAR(2) DEFAULT 'ID'    -- always 2 characters
);
```

How it differs from MySQL:

- **In MySQL**, `TEXT` has limits: it cannot have a `DEFAULT`, and indexing it is limited. That is why MySQL users are used to `VARCHAR(255)`.
- **In PostgreSQL**, `TEXT` is a normal type. It can be indexed and given a default. So just use `TEXT`, unless you really want to limit the length.

### Time

| Type | Notes |
| --- | --- |
| `DATE`, `TIME` | date only, time only |
| `TIMESTAMP` | date + time **without** a time zone |
| `TIMESTAMPTZ` | date + time **with** a time zone. Stored in UTC, then shown according to the `TimeZone` setting of the current session (connection). **Recommended** for recording when something happened |
| `INTERVAL` | a length of time (duration), e.g. `'2 days 3 hours'` or `'30 minutes'` |

Examples of the types in the table above:

```sql
CREATE TABLE orders (
    delivery_date DATE,                 -- delivery date, no time
    delivery_time TIME,                 -- delivery time, no date
    imported_at   TIMESTAMP,            -- date + time without a time zone
    ordered_at    TIMESTAMPTZ NOT NULL DEFAULT now(),  -- when the order was made
    pay_within    INTERVAL NOT NULL DEFAULT '30 minutes'  -- time allowed to pay
);
-- order time + duration = payment deadline
SELECT ordered_at + pay_within AS pay_deadline FROM orders;
```

A `TIMESTAMPTZ` example: an order is created at 10:00 Jakarta time (WIB). What is stored is 03:00 UTC. A user whose session uses `Asia/Jakarta` sees 10:00, a user with `Asia/Makassar` sees 11:00. It is the same moment, only the display changes.

In MySQL, `TIMESTAMP` only goes up to the year 2038. **PostgreSQL has no 2038 limit** like that.

## Upper/lower case and quotes

This is the difference that **confuses people most** when moving from MySQL. There are four rules:

1. **Table/column names without quotes automatically become lowercase.** `CREATE TABLE Products` actually creates a table named `products`.
2. **Double quotes `"..."` are for names (identifiers), and they make the name case-sensitive.** `CREATE TABLE "Products"` creates a table that must **forever** be written `"Products"` with the quotes. Avoid this.
3. **Strings (text) can only use single quotes `'...'`.** If you write `WHERE name = "Mouse"`, PostgreSQL treats `"Mouse"` as a **column name**, not text. The result is the error `column "Mouse" does not exist`.
4. **Text comparison is case-sensitive.** `'Mouse' = 'mouse'` is `false`, and `LIKE` is case-sensitive too. To ignore case, use `ILIKE` or `lower()` (covered in chapter 4).

| | MySQL | PostgreSQL |
| --- | --- | --- |
| `"text"` | a string (by default) | an **identifier** (column/table name) |
| `` `name` `` (backtick) | identifier | not recognised |
| `'a' = 'A'` | true (because of a `_ci` collation, meaning case-insensitive) | **false** |
| uppercase table name without quotes | kept (case-sensitive on Linux) | turned into lowercase |

Examples of the rules above:

```sql
SELECT * FROM products WHERE name = 'Mouse';  -- correct: single quotes = text
SELECT * FROM products WHERE name = "Mouse";  -- error: "Mouse" is a column name
SELECT "name" FROM Products;                  -- works: same as name, products
SELECT 'a' = 'A';                             -- false: case-sensitive
```

**In short:** write all table and column names in lowercase (`snake_case`), and always use single quotes for text.

## Comments

The basics are the same as in MySQL. Read it in [MySQL chapter 1, Introduction, Databases & Data Types](#mysql--pengantar), section *Comments*.

What is different in PostgreSQL:

- `#` is **not** a comment. MySQL allows `#`, PostgreSQL does not. Use `--` or `/* ... */`.
