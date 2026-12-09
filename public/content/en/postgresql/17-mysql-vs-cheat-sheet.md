This page is a quick reference. It has two parts:

1. **A MySQL vs PostgreSQL difference table.** Find the MySQL syntax you already know in the left column, then use the PostgreSQL version in the right column. Useful when moving queries from one database to the other.
2. **A PostgreSQL cheat sheet.** The syntax you use most, grouped by task.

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

## PostgreSQL cheat sheet

### psql

Commands that start with `\` are special psql commands (PostgreSQL's command-line client), not SQL.

| Command | Purpose |
| --- | --- |
| `\l` · `\c db` · `\dn` | databases, switch database, schemas |
| `\dt` · `\d t` · `\d+ t` | tables, structure, full structure |
| `\di` · `\dv` · `\df` · `\du` | indexes, views, functions, roles |
| `\x` · `\timing` · `\i file.sql` · `\q` | vertical display, timing, run a file, quit |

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
