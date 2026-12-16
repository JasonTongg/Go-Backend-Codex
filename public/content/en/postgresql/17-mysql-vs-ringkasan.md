This page is a quick reference. It has two parts:

1. **A MySQL vs PostgreSQL difference table.** Find the MySQL syntax you already know in the left column, then use the PostgreSQL version in the right column. Useful when moving queries from one database to the other.
2. **A PostgreSQL syntax summary.** The syntax you use most, grouped by task.

The full explanation of each row is in the earlier chapters.

## MySQL vs PostgreSQL

### Structure and client commands

| Item | MySQL | PostgreSQL |
| --- | --- | --- |
| switch database | `USE db;` | `\c db` (psql) / a new connection |
| list tables | `SHOW TABLES;` | `\dt` / `pg_tables` |
| table structure | `DESC t;` · `SHOW CREATE TABLE t;` | `\d t` |
| grouping tables | database | schema (`public` by default) |
| `#` comments | yes | no, use `--` |
| quoted identifier | `` `name` `` | `"name"` |
| string | `'...'` or `"..."` | only `'...'` |
| unquoted names | kept as written | converted to lowercase |

### Data types

| MySQL | PostgreSQL |
| --- | --- |
| `INT AUTO_INCREMENT` | `INT GENERATED ALWAYS AS IDENTITY` / `SERIAL` |
| `INT UNSIGNED` | `INT` + `CHECK (x >= 0)` or `BIGINT` |
| `TINYINT(1)` / `BOOLEAN` | `BOOLEAN` (a real one) |
| `DOUBLE` | `DOUBLE PRECISION` |
| `DECIMAL(p,s)` | `NUMERIC(p,s)` |
| `VARCHAR(n)` / `TEXT` | `TEXT` (or `VARCHAR(n)`) |
| `DATETIME` | `TIMESTAMP` |
| `TIMESTAMP` | `TIMESTAMPTZ` |
| `ENUM('a','b')` on a column | `CREATE TYPE ... AS ENUM` or `TEXT` + `CHECK` |
| `JSON` | `JSONB` |
| `BLOB` | `BYTEA` |
| – | `UUID`, arrays, `INTERVAL`, `INET`, ranges |

Short MySQL and PostgreSQL examples of the rows above:

```sql
-- MySQL: the products table with MySQL types
CREATE TABLE products (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    stock       INT UNSIGNED NOT NULL DEFAULT 0,
    is_active   TINYINT(1) NOT NULL DEFAULT 1,          -- same as BOOLEAN in MySQL
    score       DOUBLE,
    price       DECIMAL(12,2) NOT NULL,
    name        VARCHAR(100) NOT NULL,
    description TEXT,
    status      ENUM('draft','active') NOT NULL DEFAULT 'draft',
    metadata    JSON,
    photo       BLOB,
    imported_at DATETIME,                                -- no time zone
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE = InnoDB;

-- PostgreSQL: the same table
CREATE TABLE products (
    id          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,   -- replaces AUTO_INCREMENT
    stock       INT NOT NULL DEFAULT 0 CHECK (stock >= 0),      -- replaces UNSIGNED
    is_active   BOOLEAN NOT NULL DEFAULT true,                  -- a real boolean
    score       DOUBLE PRECISION,
    price       NUMERIC(12,2) NOT NULL,
    name        TEXT NOT NULL,                                  -- or VARCHAR(100) if you want a limit
    description TEXT,
    status      TEXT NOT NULL DEFAULT 'draft'
                CHECK (status IN ('draft', 'active')),          -- replaces a column ENUM
    metadata    JSONB,
    photo       BYTEA,                                          -- replaces BLOB
    imported_at TIMESTAMP,                                      -- = MySQL DATETIME
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),             -- = MySQL TIMESTAMP
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()              -- filled by a BEFORE UPDATE trigger
);
```

Watch the two time rows: MySQL `DATETIME` (no time zone) matches PostgreSQL `TIMESTAMP`, while MySQL `TIMESTAMP` (stored in UTC) is closer to `TIMESTAMPTZ`.

### DDL

| MySQL | PostgreSQL |
| --- | --- |
| `ENGINE = InnoDB` | does not exist |
| `ON UPDATE CURRENT_TIMESTAMP` | a `BEFORE UPDATE` trigger |
| `ADD COLUMN ... AFTER x` | does not exist |
| `MODIFY col BIGINT NOT NULL` | `ALTER COLUMN col TYPE ... [USING ...]` |
| `DROP FOREIGN KEY fk` | `DROP CONSTRAINT fk` |
| `DROP INDEX idx ON t` | `DROP INDEX idx` |
| automatic FK index | **no**, create it yourself |
| DDL causes an implicit commit | DDL can be rolled back |
| `TRUNCATE` resets auto increment | `TRUNCATE ... RESTART IDENTITY` |
| `FULLTEXT` + `MATCH AGAINST` | `tsvector` + `@@` + a GIN index |

Short MySQL and PostgreSQL examples of the rows above:

```sql
-- altering a table in MySQL
ALTER TABLE products ADD COLUMN sku VARCHAR(50) AFTER name;         -- new column after name
ALTER TABLE products MODIFY stock BIGINT NOT NULL;                  -- change the column type
ALTER TABLE payments DROP FOREIGN KEY fk_payment_customer;          -- drop a foreign key
DROP INDEX idx_payments_merchant ON payments;                       -- drop an index, table required
TRUNCATE TABLE payments;                                            -- empty it, auto increment resets too
ALTER TABLE products ADD FULLTEXT INDEX ft_products_name (name);    -- fulltext index
SELECT * FROM products WHERE MATCH(name) AGAINST('kripik');         -- search for the word 'kripik'

-- the same things in PostgreSQL
ALTER TABLE products ADD COLUMN sku TEXT;                           -- always added at the end
ALTER TABLE products ALTER COLUMN stock TYPE BIGINT USING stock::bigint,
                     ALTER COLUMN stock SET NOT NULL;               -- type and NOT NULL are set separately
ALTER TABLE payments DROP CONSTRAINT fk_payment_customer;           -- an FK is dropped as a constraint
DROP INDEX idx_payments_merchant;                                   -- no ON table
CREATE INDEX idx_payments_customer ON payments (customer_id);       -- create the FK index yourself
TRUNCATE payments RESTART IDENTITY;                                 -- RESTART IDENTITY resets the id
CREATE INDEX idx_products_name_fts ON products
    USING gin (to_tsvector('indonesian', name));                    -- replaces FULLTEXT
SELECT * FROM products
WHERE to_tsvector('indonesian', name) @@ plainto_tsquery('indonesian', 'kripik');  -- replaces MATCH AGAINST

-- DDL inside a transaction can be undone
BEGIN;
ALTER TABLE products ADD COLUMN tmp TEXT;
ROLLBACK;                                                           -- the tmp column is never created
```

### DML and queries

| MySQL | PostgreSQL |
| --- | --- |
| `LAST_INSERT_ID()` | `INSERT ... RETURNING id` |
| `INSERT IGNORE` | `ON CONFLICT DO NOTHING` |
| `ON DUPLICATE KEY UPDATE c = VALUES(c)` | `ON CONFLICT (k) DO UPDATE SET c = EXCLUDED.c` |
| `UPDATE a JOIN b ON ... SET` | `UPDATE a SET ... FROM b WHERE ...` |
| `DELETE a FROM a JOIN b` | `DELETE FROM a USING b WHERE ...` |
| `DELETE ... LIMIT n` | `DELETE ... WHERE id IN (SELECT ... LIMIT n)` |
| `LIMIT 20, 10` | `LIMIT 10 OFFSET 20` |
| `'a' = 'A'` is true | false, use `ILIKE` / `lower()` |
| `5 / 2` = 2.5 | `5 / 2` = 2 (whole ÷ whole, decimals dropped) |
| `IFNULL(a, b)` | `COALESCE(a, b)` |
| `IF(c, a, b)` | `CASE WHEN c THEN a ELSE b END` |
| `CONCAT(a, b)` | `a \|\| b` or `concat(a, b)` |
| `GROUP_CONCAT(x SEPARATOR ',')` | `string_agg(x, ',')` |
| `SUM(status = 'x')` | `COUNT(*) FILTER (WHERE status = 'x')` |
| `DATE_FORMAT(d, '%Y-%m')` | `to_char(d, 'YYYY-MM')` |
| `DATE_ADD(d, INTERVAL 1 DAY)` | `d + INTERVAL '1 day'` |
| `DATEDIFF(a, b)` | `a::date - b::date` |
| `NOW()` | `now()` |
| `a <=> b` | `a IS NOT DISTINCT FROM b` |
| `WITH ROLLUP` | `GROUP BY ROLLUP (...)` |
| `ROW_NUMBER` for top-1 | `DISTINCT ON (...)` |
| `WITH RECURSIVE` date series | `generate_series` |
| `col->>'$.a.b'` | `col #>> '{a,b}'` or `col->'a'->>'b'` |
| `JSON_CONTAINS(col, '"x"', '$.tags')` | `col @> '{"tags":["x"]}'` |
| `JSON_SET(col, '$.k', 'v')` | `jsonb_set(col, '{k}', '"v"')` / `col \|\| '{"k":"v"}'` |

Short MySQL and PostgreSQL examples of the rows above:

```sql
-- id of the newly inserted row
INSERT INTO categories (name) VALUES ('Minuman');                         -- MySQL
SELECT LAST_INSERT_ID();                                                  -- MySQL
INSERT INTO categories (name) VALUES ('Minuman') RETURNING id;            -- PostgreSQL

-- skip it if it already exists
INSERT IGNORE INTO categories (name) VALUES ('Makanan');                  -- MySQL
INSERT INTO categories (name) VALUES ('Makanan') ON CONFLICT DO NOTHING;  -- PostgreSQL

-- upsert: change the price if the sku exists
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON DUPLICATE KEY UPDATE price = VALUES(price);           -- MySQL (VALUES() deprecated since 8.0.20)
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE SET price = EXCLUDED.price;  -- PostgreSQL

-- update and delete using another table
UPDATE orders o JOIN users u ON u.id = o.user_id
SET o.status = 'CANCELLED' WHERE u.is_blocked = true;                     -- MySQL
UPDATE orders o SET status = 'CANCELLED'
FROM users u WHERE u.id = o.user_id AND u.is_blocked = true;              -- PostgreSQL
DELETE o FROM orders o JOIN users u ON u.id = o.user_id
WHERE u.is_blocked = true;                                                -- MySQL
DELETE FROM orders o USING users u
WHERE u.id = o.user_id AND u.is_blocked = true;                           -- PostgreSQL

-- delete in batches, 1000 rows per run
DELETE FROM user_logs WHERE created_at < '2025-01-01' LIMIT 1000;         -- MySQL
DELETE FROM user_logs WHERE id IN (SELECT id FROM user_logs
    WHERE created_at < '2025-01-01' LIMIT 1000);                          -- PostgreSQL

-- page 3, 10 rows per page
SELECT * FROM products ORDER BY id LIMIT 20, 10;                          -- MySQL
SELECT * FROM products ORDER BY id LIMIT 10 OFFSET 20;                    -- PostgreSQL

-- everyday functions: NULL, condition, text, dates
SELECT IFNULL(description, '-'), IF(stock > 0, 'in stock', 'sold out'),
       CONCAT(name, ' #', id), DATE_FORMAT(created_at, '%Y-%m'),
       DATE_ADD(created_at, INTERVAL 1 DAY), DATEDIFF(NOW(), created_at)
FROM products;                                                            -- MySQL
SELECT COALESCE(description, '-'), CASE WHEN stock > 0 THEN 'in stock' ELSE 'sold out' END,
       name || ' #' || id, to_char(created_at, 'YYYY-MM'),
       created_at + INTERVAL '1 day', now()::date - created_at::date
FROM products;                                                            -- PostgreSQL

-- aggregates: join text, count with a condition, plus a total row
SELECT merchant_id, GROUP_CONCAT(reference SEPARATOR ','), SUM(status = 'success')
FROM payments GROUP BY merchant_id WITH ROLLUP;                           -- MySQL
SELECT merchant_id, string_agg(reference, ','), COUNT(*) FILTER (WHERE status = 'success')
FROM payments GROUP BY ROLLUP (merchant_id);                              -- PostgreSQL

-- latest payment per customer (top-1 per group)
SELECT * FROM (SELECT p.*, ROW_NUMBER() OVER (PARTITION BY customer_id
                                              ORDER BY created_at DESC) AS rn
               FROM payments p) x
WHERE rn = 1;                                                             -- MySQL
SELECT DISTINCT ON (customer_id) * FROM payments
ORDER BY customer_id, created_at DESC;                                    -- PostgreSQL

-- dates from 1 to 7 March 2026
WITH RECURSIVE s AS (SELECT DATE '2026-03-01' AS d
                     UNION ALL SELECT d + INTERVAL 1 DAY FROM s WHERE d < '2026-03-07')
SELECT d FROM s;                                                          -- MySQL
SELECT generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day')::date AS d;  -- PostgreSQL

-- JSON: read a nested value, check an array, set one key
SELECT metadata->>'$.customer.city' FROM payments
WHERE JSON_CONTAINS(metadata, '"promo"', '$.tags');                       -- MySQL
UPDATE payments SET metadata = JSON_SET(metadata, '$.source', 'web');     -- MySQL
SELECT metadata #>> '{customer,city}' FROM payments
WHERE metadata @> '{"tags": ["promo"]}';                                   -- PostgreSQL
UPDATE payments SET metadata = jsonb_set(metadata, '{source}', '"web"');   -- PostgreSQL
```

### Programs and administration

| MySQL | PostgreSQL |
| --- | --- |
| `DELIMITER //` | `$$ ... $$` |
| `CREATE PROCEDURE` to return data | `CREATE FUNCTION ... RETURNS TABLE` |
| `SIGNAL SQLSTATE '45000'` | `RAISE EXCEPTION` |
| `DECLARE EXIT HANDLER` | `BEGIN ... EXCEPTION WHEN ... END` |
| trigger body in `CREATE TRIGGER` | a `RETURNS trigger` function + `EXECUTE FUNCTION` |
| `CREATE EVENT` | `pg_cron` / an external scheduler |
| `'user'@'host'` | role + `pg_hba.conf` |
| default isolation `REPEATABLE READ` | `READ COMMITTED` |
| error in a transaction: continues | transaction is broken until `ROLLBACK` |
| slow query log | `log_min_duration_statement` + `pg_stat_statements` |

Short MySQL and PostgreSQL examples of the rows above:

```sql
-- MySQL: a procedure with DELIMITER, SIGNAL and EXIT HANDLER
DELIMITER //
CREATE PROCEDURE merchant_payments(IN p_merchant BIGINT)
BEGIN
    -- on any error: roll back, then raise the error again
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    IF p_merchant <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'invalid merchant';  -- a custom error
    END IF;
    SELECT id, amount FROM payments WHERE merchant_id = p_merchant;  -- result to the client
END //
DELIMITER ;
CALL merchant_payments(1);

-- PostgreSQL: a RETURNS TABLE function, body between $$ ... $$
CREATE OR REPLACE FUNCTION merchant_payments(p_merchant BIGINT)
RETURNS TABLE (id BIGINT, amount NUMERIC) LANGUAGE plpgsql AS $$
BEGIN
    IF p_merchant <= 0 THEN
        RAISE EXCEPTION 'invalid merchant';  -- replaces SIGNAL
    END IF;
    RETURN QUERY SELECT p.id, p.amount FROM payments p WHERE p.merchant_id = p_merchant;
EXCEPTION WHEN others THEN                 -- replaces DECLARE EXIT HANDLER
    RAISE NOTICE 'failed: %', SQLERRM;     -- show the error message
    RAISE;                                 -- raise the error again
END;
$$;
SELECT * FROM merchant_payments(1);        -- called like a table

-- a scheduled job every day at 02:00
CREATE EVENT cleanup_test_payments
ON SCHEDULE EVERY 1 DAY STARTS '2026-01-01 02:00:00'
DO DELETE FROM payments WHERE reference LIKE 'TEST-%';                   -- MySQL
SELECT cron.schedule('cleanup-test-payments', '0 2 * * *',
    $$DELETE FROM payments WHERE reference LIKE 'TEST-%'$$);              -- PostgreSQL + pg_cron

-- an app user allowed only from the 10.0.0.x network
CREATE USER 'app'@'10.0.0.%' IDENTIFIED BY 'rahasia';                    -- MySQL: user and host together
CREATE ROLE app LOGIN PASSWORD 'rahasia';                                -- PostgreSQL: host is set in pg_hba.conf
-- line in pg_hba.conf: host  belajar  app  10.0.0.0/24  scram-sha-256

-- check the default isolation level
SELECT @@transaction_isolation;                -- MySQL: REPEATABLE-READ
SHOW transaction_isolation;                    -- PostgreSQL: read committed

-- PostgreSQL: log queries slower than 500 ms
ALTER SYSTEM SET log_min_duration_statement = '500ms';
SELECT pg_reload_conf();                       -- apply without a restart
```

## PostgreSQL syntax summary

### psql

Commands that start with `\` are special psql commands (PostgreSQL's command-line client), not SQL.

| Command | Purpose |
| --- | --- |
| `\l` · `\c db` · `\dn` | databases, switch database, schemas |
| `\dt` · `\d t` · `\d+ t` | tables, structure, full structure |
| `\di` · `\dv` · `\df` · `\du` | indexes, views, functions, roles |
| `\x` · `\timing` · `\i file.sql` · `\q` | vertical display, timing, run a file, quit |

Examples of the items in the table above:

```sql
-- put comments on their own line, not after a meta command
-- list databases, switch to the belajar database, list schemas
\l
\c belajar
\dn
-- list tables, structure of products, full structure of products
\dt
\d products
\d+ products
-- list indexes, views, functions, and roles
\di
\dv
\df
\du
-- toggle vertical output, toggle query timing
\x
\timing
-- run the commands in setup.sql, then quit
\i setup.sql
\q
```

### Tables

A sample table with the most commonly used column types:

```sql
-- create a sample table with the usual columns
CREATE TABLE t (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,   -- id filled in automatically
    name       TEXT NOT NULL,
    price      NUMERIC(12,2) NOT NULL CHECK (price > 0),          -- money, must be above 0
    tags       TEXT[] NOT NULL DEFAULT '{}',                      -- text array, empty at first
    metadata   JSONB NOT NULL DEFAULT '{}',                       -- free-form JSON data
    parent_id  BIGINT REFERENCES parent (id) ON DELETE CASCADE,   -- deleted along with its parent
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),                -- creation time, with time zone
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_t_parent ON t (parent_id);   -- index for the FK (not created automatically)
```

| Task | Syntax |
| --- | --- |
| add / drop a column | `ALTER TABLE t ADD COLUMN c TEXT;` · `DROP COLUMN c;` |
| change type | `ALTER TABLE t ALTER COLUMN c TYPE BIGINT USING c::bigint;` |
| default / not null | `ALTER COLUMN c SET DEFAULT 0;` · `SET NOT NULL;` |
| rename | `RENAME COLUMN a TO b;` · `ALTER TABLE a RENAME TO b;` |
| empty + reset id | `TRUNCATE t RESTART IDENTITY CASCADE;` |
| sequence | `nextval('s')` · `setval('s', n)` · `pg_get_serial_sequence('t','id')` |

### Data

| Task | Syntax |
| --- | --- |
| insert + id | `INSERT INTO t (a) VALUES (1) RETURNING id;` |
| upsert | `... ON CONFLICT (k) DO UPDATE SET a = EXCLUDED.a;` |
| update from another table | `UPDATE a SET x = b.y FROM b WHERE a.id = b.a_id;` |
| delete using another table | `DELETE FROM a USING b WHERE a.id = b.a_id;` |
| synchronize | `MERGE INTO t USING s ON ... WHEN MATCHED THEN UPDATE ... WHEN NOT MATCHED THEN INSERT ...;` |

### Queries

| Task | Syntax |
| --- | --- |
| case-insensitive | `ILIKE '%x%'` · `lower(c) = lower($1)` · `~* 'regex'` |
| list from an array | `= ANY($1)` · `<> ALL($1)` |
| NULL-safe | `IS DISTINCT FROM` · `IS NOT DISTINCT FROM` |
| NULL ordering | `ORDER BY c DESC NULLS LAST` |
| limits | `LIMIT n OFFSET m` · `FETCH FIRST n ROWS WITH TIES` |
| one per group | `SELECT DISTINCT ON (g) * FROM t ORDER BY g, x DESC;` |
| conditional aggregate | `COUNT(*) FILTER (WHERE ...)` |
| join text / array | `string_agg(x, ', ' ORDER BY x)` · `array_agg(x)` |
| cast | `x::int` · `x::date` · `x::numeric` |
| dates | `date_trunc('month', d)` · `EXTRACT(YEAR FROM d)` · `to_char(d, 'YYYY-MM')` · `d + INTERVAL '7 days'` |
| series | `generate_series(1, 10)` · `generate_series(d1, d2, INTERVAL '1 day')` |
| per left row | `CROSS JOIN LATERAL (SELECT ... LIMIT 3)` |
| writable CTE | `WITH x AS (DELETE ... RETURNING *) INSERT INTO arsip SELECT * FROM x;` |

### JSONB and arrays

| Task | Syntax |
| --- | --- |
| read | `j->'k'` (jsonb) · `j->>'k'` (text) · `j#>>'{a,b}'` |
| contains | `j @> '{"k":"v"}'` · `j ? 'k'` · `j->'tags' ? 'x'` |
| modify | `j \|\| '{"k":"v"}'` · `jsonb_set(j, '{k}', '"v"')` · `j - 'k'` |
| unpack | `jsonb_array_elements_text(j->'tags')` · `jsonb_each_text(j)` |
| index | `USING gin (j)` · `USING gin (j jsonb_path_ops)` · `((j->>'k'))` |
| array | `'x' = ANY(arr)` · `arr @> ARRAY['x']` · `arr && ARRAY[...]` · `unnest(arr)` |

### Indexes

| Task | Syntax |
| --- | --- |
| regular / composite | `CREATE INDEX idx ON t (a, b);` |
| without blocking writes | `CREATE INDEX CONCURRENTLY idx ON t (a);` |
| subset of rows | `CREATE INDEX ... ON t (a) WHERE status = 'pending';` |
| expression | `CREATE INDEX ... ON t (lower(email));` |
| covering | `CREATE INDEX ... ON t (a) INCLUDE (b, c);` |
| full-text | `CREATE INDEX ... USING gin (to_tsvector('indonesian', name));` |
| LIKE '%x%' | `CREATE EXTENSION pg_trgm;` + `USING gin (name gin_trgm_ops)` |

### Transactions and locks

| Task | Syntax |
| --- | --- |
| transaction | `BEGIN; ... COMMIT;` / `ROLLBACK;` |
| recover after an error | `SAVEPOINT sp;` · `ROLLBACK TO SAVEPOINT sp;` |
| lock rows | `FOR UPDATE` · `FOR NO KEY UPDATE` · `FOR SHARE` · `NOWAIT` · `SKIP LOCKED` |
| application lock | `pg_advisory_xact_lock(n)` · `pg_try_advisory_lock(n)` |
| timeouts | `SET lock_timeout = '5s';` · `SET statement_timeout = '30s';` |

### Functions, procedures, triggers

A short skeleton of a function, procedure, trigger, and materialized view:

```sql
-- function that returns p * 2 and rejects negative numbers
CREATE OR REPLACE FUNCTION f(p INT) RETURNS INT LANGUAGE plpgsql AS $$
DECLARE v INT := 0;                                               -- local variable, starts at 0
BEGIN
    IF p < 0 THEN RAISE EXCEPTION 'p is negative: %', p; END IF;  -- error if p is negative
    RETURN p * 2;                                                 -- the function's result
END; $$;

-- procedure: run with CALL, not inside a SELECT
CREATE OR REPLACE PROCEDURE sp(p INT) LANGUAGE plpgsql AS $$ BEGIN ... END; $$;
CALL sp(1);                                  -- run the procedure

-- trigger function that fills in updated_at automatically
CREATE OR REPLACE FUNCTION trg_fn() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END; $$;   -- set the current time, then save the row
-- attach trg_fn before every UPDATE on table t
CREATE TRIGGER trg BEFORE UPDATE ON t FOR EACH ROW EXECUTE FUNCTION trg_fn();

CREATE MATERIALIZED VIEW mv AS SELECT ...;   -- store a query result like a table
CREATE UNIQUE INDEX ON mv (id);              -- required for CONCURRENTLY
REFRESH MATERIALIZED VIEW CONCURRENTLY mv;   -- update its contents without blocking readers
```

### Roles and performance

| Task | Syntax |
| --- | --- |
| user | `CREATE ROLE app LOGIN PASSWORD '...';` |
| privileges | `GRANT USAGE ON SCHEMA public TO app;` · `GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app;` |
| new tables | `ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ... ON TABLES TO app;` |
| network access | `pg_hba.conf` + `listen_addresses` · `SELECT pg_reload_conf();` |
| plan | `EXPLAIN (ANALYZE, BUFFERS) SELECT ...;` |
| statistics | `ANALYZE t;` · `VACUUM (ANALYZE) t;` |
| heavy queries | `pg_stat_statements` · `pg_stat_activity` |

A card version, with several ways to write each query and a recommendation of which to use, is in the [Cheat Sheet](#postgresql--cheat-sheet).
