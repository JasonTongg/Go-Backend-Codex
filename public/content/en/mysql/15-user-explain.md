This chapter covers two things that matter once an application is used for real (production):

- **Users and privileges**: creating separate database accounts for each purpose, and limiting what each account may do. The goal is that if one account leaks or the application has a bug, the damage is limited.
- **`EXPLAIN`**: seeing **how** MySQL will run a query, especially whether it uses an index or reads the whole table. It is the main tool for finding out why a query is slow.

## Database users

In MySQL, a user is identified by **name and host** together. The **host** is where that user may connect from (the same machine, a certain IP address, or anywhere). So `'jason'@'localhost'` and `'jason'@'%'` are **two different users**, even though the name is the same.

| Host | Meaning |
| --- | --- |
| `'localhost'` | only from the same machine as the MySQL server |
| `'%'` | from anywhere |
| `'10.0.%'` | from IP addresses starting with `10.0.` |

```sql
CREATE USER 'jason'@'localhost' IDENTIFIED BY 'strong-password';    -- only from the same machine
CREATE USER 'app'@'%' IDENTIFIED BY 'strong-password';              -- from any host
CREATE USER 'app'@'10.0.%' IDENTIFIED BY 'strong-password';         -- from the 10.0.x.x network

ALTER USER 'app'@'%' IDENTIFIED BY 'new-password';    -- change the app user's password
RENAME USER 'app'@'%' TO 'api'@'%';                    -- rename the app user to api
DROP USER 'jason'@'localhost';                         -- delete the jason user

SELECT user, host FROM mysql.user;   -- list all users with their hosts
SELECT CURRENT_USER();               -- show which user we are logged in as
```

**Gotcha:** for `DROP USER`, `SHOW GRANTS`, or `REVOKE`, the name **and** host must match exactly what was used at creation. A typo in the host (for example `'loclahost'`) gives a *no such grant* or *operation failed* error.

## `GRANT` and `REVOKE`

A new user is not allowed to do anything yet. Privileges are given with `GRANT` and taken away with `REVOKE`.

```sql
-- read-only on one database
GRANT SELECT ON belajar_mysql.* TO 'jason'@'localhost';

-- CRUD on one database
GRANT SELECT, INSERT, UPDATE, DELETE ON belajar_mysql.* TO 'app'@'%';

-- one table only
GRANT SELECT ON belajar_mysql.products TO 'report'@'%';

-- specific columns only
GRANT SELECT (id, name, price) ON belajar_mysql.products TO 'report'@'%';

-- run a procedure
GRANT EXECUTE ON PROCEDURE belajar_mysql.sp_create_new_order TO 'app'@'%';

-- all privileges on one database (for the migration user, not the application user)
GRANT ALL PRIVILEGES ON belajar_mysql.* TO 'migrator'@'%';

SHOW GRANTS FOR 'app'@'%';   -- see which privileges the app user has

REVOKE DELETE ON belajar_mysql.* FROM 'app'@'%';      -- stop the app user from deleting data
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'app'@'%';   -- take away all of the app user's privileges
```

Privileges can be given at several levels, from the widest to the narrowest:

| Level | Syntax |
| --- | --- |
| all databases | `*.*` |
| one database | `db_name.*` |
| one table | `db_name.table_name` |
| columns | `SELECT (col1, col2) ON db.table` |

Commonly used privileges: `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP`, `INDEX`, `CREATE VIEW`, `EXECUTE`, `TRIGGER`, `EVENT`.

In MySQL 8, `GRANT` **takes effect immediately**. `FLUSH PRIVILEGES` is only needed if the `mysql.user` table is changed directly with `INSERT`/`UPDATE` (which you should not do).

### Roles

A **role** is a named set of privileges. Instead of giving the same privileges one by one to many users, create one role and give that role to those users. Like a "job title": everyone with the same title has the same access.

```sql
CREATE ROLE 'read_only';                         -- create a role named read_only
GRANT SELECT ON belajar_mysql.* TO 'read_only';   -- this role may only read belajar_mysql
GRANT 'read_only' TO 'jason'@'localhost';         -- give that role to the jason user
SET DEFAULT ROLE ALL TO 'jason'@'localhost';      -- turn the role on when jason logs in
```

`SET DEFAULT ROLE` makes the role active automatically every time the user logs in.

### Principle of least privilege

It means: give each user **only** the privileges it really needs, nothing more.

- The application must not use `root`.
- The application user only needs `SELECT, INSERT, UPDATE, DELETE` (+ `EXECUTE` if it uses procedures).
- Migrations (`CREATE`, `ALTER`, `DROP`) use a separate user.
- A reporting/analytics user only needs `SELECT`, ideally connected to a replica (a read-only copy of the database).
- Restrict the host when possible; do not always use `'%'`.

For example, if the application user has no `DROP` privilege, a bug or an SQL injection attack through the application cannot delete tables.

## `EXPLAIN`

`EXPLAIN` shows MySQL's **plan** for running a query, without actually running it. Just put `EXPLAIN` in front of the query.

From the result you can tell whether MySQL uses an index, or reads every row one by one (slow for big tables).

```sql
-- see how MySQL finds this product: with an index or by reading every row
EXPLAIN SELECT * FROM products WHERE name = 'Mouse Wireless';
```

The result **before** there is an index on the `name` column:

| id | select_type | table | type | possible_keys | key | rows | Extra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIMPLE | products | ALL | NULL | NULL | 6 | Using where |

`type = ALL` and `key = NULL` mean MySQL reads **all** rows (6 rows) to find the ones whose name matches.

After `CREATE INDEX idx_products_name ON products(name)`:

| id | select_type | table | type | possible_keys | key | rows | Extra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIMPLE | products | ref | idx_products_name | idx_products_name | 1 | NULL |

Now `key` holds the index name, and `rows` is only 1. MySQL finds the row straight away through the index, like looking up a word in the index at the back of a book.

### The most important columns

| Column | Meaning |
| --- | --- |
| `type` | how the table is accessed (see the next table). The most important one |
| `possible_keys` | indexes that could be used |
| `key` | the index **actually** chosen. `NULL` = no index used |
| `key_len` | how many bytes of the index are used. Useful to see how many columns of a composite index (an index over several columns) are used |
| `rows` | estimated number of rows read |
| `filtered` | estimated percentage of rows that pass the condition |
| `Extra` | extra information |

### `type` values from best to worst

| `type` | Meaning |
| --- | --- |
| `const` / `system` | at most one row, via primary key or unique: `WHERE id = 1` |
| `eq_ref` | a join that matches exactly one row via a primary/unique key |
| `ref` | a lookup via a non-unique index: `WHERE status = 'PAID'` |
| `range` | a range via an index: `BETWEEN`, `>`, `IN`, `LIKE 'abc%'` |
| `index` | reads the **whole index** (smaller than the table, but still everything) |
| `ALL` | **full table scan**: reads every row. A warning sign on big tables |

Simply put: if you see `ALL` on a big table, it is a sign you need an index.

### `Extra` values to watch

| Value | Meaning |
| --- | --- |
| `Using index` | good: every needed column is in the index (*covering index*), so the table does not have to be read |
| `Using where` | the `WHERE` condition is filtered after reading rows |
| `Using filesort` | the result is sorted separately because `ORDER BY` cannot use an index. Slow for big data |
| `Using temporary` | needs a temporary table, usually because of `GROUP BY`/`DISTINCT`. Slow for big data |

### `EXPLAIN ANALYZE`

Available in MySQL 8.0.18+. The difference from a plain `EXPLAIN`: `EXPLAIN ANALYZE` **actually runs** the query, then shows the **real** time and row counts at every step (not estimates).

```sql
-- really run the query, then show the actual time and row counts
EXPLAIN ANALYZE
SELECT * FROM payments WHERE merchant_id = 1 AND status = 'success';
```

- `EXPLAIN ANALYZE` only supports `SELECT`, `TABLE`, and multi-table `UPDATE`/`DELETE`.
- Because the query really runs, do not use it on queries that change data in production.

## Things that stop an index from being used

You created an index, but `EXPLAIN` still shows `ALL`? It is usually one of these causes:

| Cause | Slow example | Fix |
| --- | --- | --- |
| a function on the column | `WHERE YEAR(created_at) = 2026` | `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'` |
| arithmetic on the column | `WHERE price * 1.1 > 100000` | `WHERE price > 100000 / 1.1` |
| leading wildcard | `WHERE name LIKE '%ayam'` | a fulltext index, or `LIKE 'ayam%'` if that is enough |
| type mismatch (`sku` is a `VARCHAR` column) | `WHERE sku = 1001` | `WHERE sku = '1001'` |
| the leftmost column of a composite index is not used | index `(merchant_id, status)`, query `WHERE status = ?` | add an index that starts with `status`, or include `merchant_id` |
| `OR` across different columns | `WHERE email = ? OR phone = ?` | a `UNION` of two queries that each use an index |
| index on the wrong table | an index on `merchants(id, status, created_at)` for a `payments` query | the index must be on the filtered table: `payments(merchant_id, status, created_at)` |

The general pattern: an index is stored by the **column's original values**. If the column is "processed" first (wrapped in a function, calculated, or converted to another type), MySQL cannot use the index and has to check every row.

## Steps to analyse a slow query

1. Turn on the *slow query log* (`slow_query_log = ON`, `long_query_time = 1`). MySQL will record every query that takes more than 1 second.
2. Run `EXPLAIN` on that query and look for warning signs: `type = ALL`, `key = NULL`, a large `rows`, `Using filesort`, `Using temporary`.
3. Add or change indexes to match the columns in `WHERE`, `JOIN`, and `ORDER BY`.
4. Run `EXPLAIN` again to confirm the index is used, then measure with `EXPLAIN ANALYZE`.
5. Remove unused indexes, because every index slows down inserts and updates.
