A summary of MySQL syntax from every chapter, in table form. This page is for **quick lookup** when you forget how to write something. The explanations are in each chapter.

How to read it: `t`, `a`, `b` = table names, `c`, `col`, `x` = column names, `db` = database name. Replace them with your own names. The `·` sign separates different ways or different commands.

## Databases and tables

| Need | Syntax |
| --- | --- |
| create / select / drop a database | `CREATE DATABASE db;` · `USE db;` · `DROP DATABASE db;` |
| list tables / show structure | `SHOW TABLES;` · `DESC t;` · `SHOW CREATE TABLE t;` |
| create a table | `CREATE TABLE t (id INT AUTO_INCREMENT PRIMARY KEY, ...) ENGINE=InnoDB;` |
| add a column | `ALTER TABLE t ADD COLUMN c VARCHAR(50) AFTER x;` |
| change the type | `ALTER TABLE t MODIFY c BIGINT NOT NULL;` |
| rename a column | `ALTER TABLE t RENAME COLUMN a TO b;` |
| drop a column | `ALTER TABLE t DROP COLUMN c;` |
| rename a table | `RENAME TABLE a TO b;` |
| empty / drop a table | `TRUNCATE TABLE t;` · `DROP TABLE IF EXISTS t;` |
| copy structure / data | `CREATE TABLE b LIKE a;` · `INSERT INTO b SELECT * FROM a;` |

## Standard timestamp columns

Three time columns that usually go in every table:

```sql
-- when the row was created, filled in automatically on insert
created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
-- when the row was last changed, updated automatically on every update
updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
deleted_at TIMESTAMP NULL  -- soft delete: NULL = not deleted yet
```

## CRUD

| Need | Syntax |
| --- | --- |
| insert | `INSERT INTO t (a, b) VALUES (1, 'x'), (2, 'y');` |
| insert from a query | `INSERT INTO t (a, b) SELECT a, b FROM s WHERE ...;` |
| upsert | `INSERT ... ON DUPLICATE KEY UPDATE c = c + 1;` |
| last id | `SELECT LAST_INSERT_ID();` |
| update | `UPDATE t SET a = a + 1 WHERE id = 1;` |
| update with a join | `UPDATE a JOIN b ON ... SET a.x = b.y WHERE ...;` |
| delete | `DELETE FROM t WHERE id = 1;` |
| delete with a join | `DELETE a FROM a JOIN b ON ... WHERE ...;` |
| turn off safe updates | `SET SQL_SAFE_UPDATES = 0;` |

## Select

| Need | Syntax |
| --- | --- |
| alias | `SELECT price AS product_price FROM products p` |
| filter | `WHERE a = 1 AND (b > 2 OR c IS NULL)` |
| list / range | `IN ('a','b')` · `BETWEEN 1 AND 10` |
| pattern | `LIKE 'abc%'` · `LIKE '%abc%'` · `LIKE 'a_c'` |
| sort | `ORDER BY a DESC, id ASC` |
| limit | `LIMIT 10 OFFSET 20` · `LIMIT 20, 10` |
| unique | `SELECT DISTINCT a FROM t` · `COUNT(DISTINCT a)` |
| fulltext | `MATCH(name, description) AGAINST('+mie -bakso' IN BOOLEAN MODE)` |

## Functions

| Group | Functions |
| --- | --- |
| string | `CONCAT`, `CONCAT_WS`, `UPPER`, `LOWER`, `LENGTH`, `CHAR_LENGTH`, `TRIM`, `SUBSTRING`, `LEFT`, `RIGHT`, `SUBSTRING_INDEX`, `REPLACE`, `LPAD` |
| number | `ROUND`, `FLOOR`, `CEIL`, `TRUNCATE`, `ABS`, `DIV`, `MOD`, `GREATEST`, `LEAST` |
| date | `NOW`, `CURDATE`, `DATE`, `YEAR`, `MONTH`, `DAY`, `DATEDIFF`, `TIMESTAMPDIFF`, `DATE_ADD`, `DATE_SUB`, `DATE_FORMAT`, `STR_TO_DATE`, `LAST_DAY` |
| control flow | `CASE WHEN ... THEN ... ELSE ... END`, `IF`, `IFNULL`, `COALESCE`, `NULLIF` |
| conversion | `CAST(x AS UNSIGNED)`, `CAST(x AS DATE)`, `CONVERT(x, CHAR)` |

## Aggregates

| Need | Syntax |
| --- | --- |
| summary | `COUNT(*)`, `COUNT(col)`, `SUM`, `AVG`, `MIN`, `MAX` |
| per group | `GROUP BY a, b` |
| filter groups | `HAVING SUM(x) > 100` |
| conditional count | `SUM(status = 'success')` · `COUNT(CASE WHEN ... THEN 1 END)` |
| join strings | `GROUP_CONCAT(name ORDER BY name SEPARATOR ', ')` |
| subtotals | `GROUP BY a, b WITH ROLLUP` |

## Constraints and indexes

| Need | Syntax |
| --- | --- |
| composite primary key | `PRIMARY KEY (order_id, product_id)` |
| unique | `UNIQUE KEY uq_email (email)` |
| check | `CONSTRAINT chk_amount CHECK (amount > 0)` |
| foreign key | `CONSTRAINT fk_a_b FOREIGN KEY (b_id) REFERENCES b(id) ON DELETE CASCADE` |
| FK actions | `NO ACTION`/`RESTRICT` (default) · `CASCADE` · `SET NULL` |
| drop an FK | `ALTER TABLE t DROP FOREIGN KEY fk_name;` |
| index | `CREATE INDEX idx_t_a_b ON t (a, b);` |
| unique index | `CREATE UNIQUE INDEX uq_t_a ON t (a);` |
| fulltext | `ALTER TABLE t ADD FULLTEXT ft_t (name, description);` |
| show / drop an index | `SHOW INDEX FROM t;` · `DROP INDEX idx ON t;` |

## Joins, subqueries, CTEs

| Need | Syntax |
| --- | --- |
| inner join | `FROM a JOIN b ON b.a_id = a.id` |
| everything from the left | `FROM a LEFT JOIN b ON b.a_id = a.id AND b.status = 'x'` |
| rows without a match | `LEFT JOIN b ON ... WHERE b.id IS NULL` · `WHERE NOT EXISTS (SELECT 1 ...)` |
| every combination | `CROSS JOIN` |
| scalar subquery | `WHERE price > (SELECT AVG(price) FROM products)` |
| derived table | `FROM (SELECT ...) AS t` |
| combine results | `UNION` (no duplicates) · `UNION ALL` |
| CTE | `WITH x AS (SELECT ...) SELECT * FROM x;` |
| recursive | `WITH RECURSIVE x AS (anchor UNION ALL SELECT ... FROM x WHERE ...)` |

## Window functions

| Need | Syntax |
| --- | --- |
| row number | `ROW_NUMBER() OVER (PARTITION BY a ORDER BY b)` |
| rank | `RANK()` (with gaps) · `DENSE_RANK()` (no gaps) |
| group total | `SUM(x) OVER (PARTITION BY a)` |
| running total | `SUM(x) OVER (PARTITION BY a ORDER BY t, id)` |
| percentage | `x / SUM(x) OVER () * 100` · `COUNT(*) / SUM(COUNT(*)) OVER ()` |
| previous / next row | `LAG(x) OVER (...)` · `LEAD(x) OVER (...)` |
| moving average | `AVG(x) OVER (ORDER BY d ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` |
| top-N per group | `WITH r AS (SELECT ..., ROW_NUMBER() OVER (...) rn ...) SELECT * FROM r WHERE rn <= N` |

## JSON

| Need | Syntax |
| --- | --- |
| read a value | `col->>'$.key'` · `JSON_UNQUOTE(JSON_EXTRACT(col, '$.key'))` |
| array contains | `JSON_CONTAINS(col, '"promo"', '$.tags')` · `'promo' MEMBER OF (col->'$.tags')` |
| keys | `JSON_KEYS(col)` · `JSON_CONTAINS_PATH(col, 'one', '$.k')` |
| modify | `UPDATE t SET col = JSON_SET(col, '$.k', 'v') WHERE id = 1;` |
| remove a key | `JSON_REMOVE(col, '$.k')` |
| build | `JSON_OBJECT('k', 'v')` · `JSON_ARRAY(1, 2)` |
| index | `ADD COLUMN k VARCHAR(20) GENERATED ALWAYS AS (col->>'$.k') VIRTUAL, ADD INDEX (k)` |

## Transactions and locks

| Need | Syntax |
| --- | --- |
| transaction | `START TRANSACTION; ... COMMIT;` / `ROLLBACK;` |
| savepoint | `SAVEPOINT s1;` · `ROLLBACK TO SAVEPOINT s1;` |
| lock rows | `SELECT ... FOR UPDATE;` · `FOR SHARE` |
| job queue | `SELECT ... FOR UPDATE SKIP LOCKED;` |
| isolation | `SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;` |
| latest deadlock | `SHOW ENGINE INNODB STATUS;` |

## Views, procedures, functions, triggers, events

| Need | Syntax |
| --- | --- |
| view | `CREATE OR REPLACE VIEW vw_x AS SELECT ...;` · `DROP VIEW vw_x;` |
| change the delimiter | `DELIMITER //` ... `DELIMITER ;` |
| procedure | `CREATE PROCEDURE sp_x(IN a INT, OUT b INT) BEGIN ... END //` |
| call | `CALL sp_x(1, @result); SELECT @result;` |
| variables | `DECLARE v INT DEFAULT 0;` · `SET v = 1;` · `SELECT c INTO v FROM ...;` |
| raise an error | `SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '...';` |
| catch errors | `DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;` |
| function | `CREATE FUNCTION fn_x(a INT) RETURNS INT DETERMINISTIC BEGIN RETURN a * 2; END //` |
| trigger | `CREATE TRIGGER trg_x BEFORE UPDATE ON t FOR EACH ROW BEGIN ... END //` |
| old / new value | `OLD.column` · `NEW.column` |
| event | `CREATE EVENT ev_x ON SCHEDULE EVERY 1 DAY DO ...;` |
| list | `SHOW PROCEDURE STATUS WHERE Db = DATABASE();` · `SHOW TRIGGERS;` · `SHOW EVENTS;` |

## Users and performance

| Need | Syntax |
| --- | --- |
| create a user | `CREATE USER 'app'@'%' IDENTIFIED BY 'pass';` |
| grant privileges | `GRANT SELECT, INSERT, UPDATE, DELETE ON db.* TO 'app'@'%';` |
| revoke privileges | `REVOKE DELETE ON db.* FROM 'app'@'%';` |
| show privileges | `SHOW GRANTS FOR 'app'@'%';` |
| drop a user | `DROP USER 'app'@'%';` |
| query plan | `EXPLAIN SELECT ...;` · `EXPLAIN ANALYZE SELECT ...;` |
| EXPLAIN `type` (left = best, `ALL` = reads every row) | `const` > `eq_ref` > `ref` > `range` > `index` > `ALL` |

A card version, with several ways to write each query and a recommendation of which to use, is in the [Cheat Sheet](#mysql--cheat-sheet).
