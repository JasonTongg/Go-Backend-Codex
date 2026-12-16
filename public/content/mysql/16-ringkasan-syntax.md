Ringkasan syntax MySQL dari semua bab, dalam bentuk tabel. Halaman ini untuk **mencari cepat** saat lupa cara menulis sesuatu. Penjelasannya ada di bab masing-masing.

Cara membaca: `t`, `a`, `b` = nama tabel, `c`, `col`, `x` = nama kolom, `db` = nama database. Ganti dengan nama milikmu sendiri. Tanda `·` memisahkan beberapa cara atau perintah yang berbeda.

## Database dan tabel

| Kebutuhan | Syntax |
| --- | --- |
| buat / pilih / hapus database | `CREATE DATABASE db;` · `USE db;` · `DROP DATABASE db;` |
| lihat tabel / struktur | `SHOW TABLES;` · `DESC t;` · `SHOW CREATE TABLE t;` |
| buat tabel | `CREATE TABLE t (id INT AUTO_INCREMENT PRIMARY KEY, ...) ENGINE=InnoDB;` |
| tambah kolom | `ALTER TABLE t ADD COLUMN c VARCHAR(50) AFTER x;` |
| ubah tipe | `ALTER TABLE t MODIFY c BIGINT NOT NULL;` |
| ganti nama kolom | `ALTER TABLE t RENAME COLUMN a TO b;` |
| hapus kolom | `ALTER TABLE t DROP COLUMN c;` |
| ganti nama tabel | `RENAME TABLE a TO b;` |
| kosongkan / hapus tabel | `TRUNCATE TABLE t;` · `DROP TABLE IF EXISTS t;` |
| salin struktur / data | `CREATE TABLE b LIKE a;` · `INSERT INTO b SELECT * FROM a;` |

## Kolom waktu standar

Tiga kolom waktu yang biasa ditaruh di setiap tabel:

```sql
-- waktu baris dibuat, terisi otomatis saat insert
created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
-- waktu terakhir diubah, diperbarui otomatis setiap update
updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
deleted_at TIMESTAMP NULL  -- soft delete: NULL = belum dihapus
```

## CRUD

| Kebutuhan | Syntax |
| --- | --- |
| insert | `INSERT INTO t (a, b) VALUES (1, 'x'), (2, 'y');` |
| insert dari query | `INSERT INTO t (a, b) SELECT a, b FROM s WHERE ...;` |
| upsert | `INSERT ... ON DUPLICATE KEY UPDATE c = c + 1;` |
| id terakhir | `SELECT LAST_INSERT_ID();` |
| update | `UPDATE t SET a = a + 1 WHERE id = 1;` |
| update dengan join | `UPDATE a JOIN b ON ... SET a.x = b.y WHERE ...;` |
| delete | `DELETE FROM t WHERE id = 1;` |
| delete dengan join | `DELETE a FROM a JOIN b ON ... WHERE ...;` |
| matikan safe update | `SET SQL_SAFE_UPDATES = 0;` |

## Select

| Kebutuhan | Syntax |
| --- | --- |
| alias | `SELECT price AS harga FROM products p` |
| filter | `WHERE a = 1 AND (b > 2 OR c IS NULL)` |
| daftar / rentang | `IN ('a','b')` · `BETWEEN 1 AND 10` |
| pola | `LIKE 'abc%'` · `LIKE '%abc%'` · `LIKE 'a_c'` |
| urut | `ORDER BY a DESC, id ASC` |
| batasi | `LIMIT 10 OFFSET 20` · `LIMIT 20, 10` |
| unik | `SELECT DISTINCT a FROM t` · `COUNT(DISTINCT a)` |
| fulltext | `MATCH(name, description) AGAINST('+mie -bakso' IN BOOLEAN MODE)` |

## Fungsi

| Kelompok | Fungsi |
| --- | --- |
| string | `CONCAT`, `CONCAT_WS`, `UPPER`, `LOWER`, `LENGTH`, `CHAR_LENGTH`, `TRIM`, `SUBSTRING`, `LEFT`, `RIGHT`, `SUBSTRING_INDEX`, `REPLACE`, `LPAD` |
| angka | `ROUND`, `FLOOR`, `CEIL`, `TRUNCATE`, `ABS`, `DIV`, `MOD`, `GREATEST`, `LEAST` |
| tanggal | `NOW`, `CURDATE`, `DATE`, `YEAR`, `MONTH`, `DAY`, `DATEDIFF`, `TIMESTAMPDIFF`, `DATE_ADD`, `DATE_SUB`, `DATE_FORMAT`, `STR_TO_DATE`, `LAST_DAY` |
| kontrol | `CASE WHEN ... THEN ... ELSE ... END`, `IF`, `IFNULL`, `COALESCE`, `NULLIF` |
| konversi | `CAST(x AS UNSIGNED)`, `CAST(x AS DATE)`, `CONVERT(x, CHAR)` |

## Agregat

| Kebutuhan | Syntax |
| --- | --- |
| ringkasan | `COUNT(*)`, `COUNT(col)`, `SUM`, `AVG`, `MIN`, `MAX` |
| per kelompok | `GROUP BY a, b` |
| filter kelompok | `HAVING SUM(x) > 100` |
| hitung bersyarat | `SUM(status = 'success')` · `COUNT(CASE WHEN ... THEN 1 END)` |
| gabung string | `GROUP_CONCAT(name ORDER BY name SEPARATOR ', ')` |
| subtotal | `GROUP BY a, b WITH ROLLUP` |

## Constraint dan index

| Kebutuhan | Syntax |
| --- | --- |
| primary key gabungan | `PRIMARY KEY (order_id, product_id)` |
| unique | `UNIQUE KEY uq_email (email)` |
| check | `CONSTRAINT chk_amount CHECK (amount > 0)` |
| foreign key | `CONSTRAINT fk_a_b FOREIGN KEY (b_id) REFERENCES b(id) ON DELETE CASCADE` |
| aksi FK | `NO ACTION`/`RESTRICT` (default) · `CASCADE` · `SET NULL` |
| hapus FK | `ALTER TABLE t DROP FOREIGN KEY fk_name;` |
| index | `CREATE INDEX idx_t_a_b ON t (a, b);` |
| unique index | `CREATE UNIQUE INDEX uq_t_a ON t (a);` |
| fulltext | `ALTER TABLE t ADD FULLTEXT ft_t (name, description);` |
| lihat / hapus index | `SHOW INDEX FROM t;` · `DROP INDEX idx ON t;` |

## Join, subquery, CTE

| Kebutuhan | Syntax |
| --- | --- |
| inner join | `FROM a JOIN b ON b.a_id = a.id` |
| semua dari kiri | `FROM a LEFT JOIN b ON b.a_id = a.id AND b.status = 'x'` |
| tanpa pasangan | `LEFT JOIN b ON ... WHERE b.id IS NULL` · `WHERE NOT EXISTS (SELECT 1 ...)` |
| semua kombinasi | `CROSS JOIN` |
| scalar subquery | `WHERE price > (SELECT AVG(price) FROM products)` |
| derived table | `FROM (SELECT ...) AS t` |
| gabung hasil | `UNION` (tanpa duplikat) · `UNION ALL` |
| CTE | `WITH x AS (SELECT ...) SELECT * FROM x;` |
| rekursif | `WITH RECURSIVE x AS (anchor UNION ALL SELECT ... FROM x WHERE ...)` |

## Window function

| Kebutuhan | Syntax |
| --- | --- |
| nomor urut | `ROW_NUMBER() OVER (PARTITION BY a ORDER BY b)` |
| peringkat | `RANK()` (loncat) · `DENSE_RANK()` (tidak loncat) |
| total kelompok | `SUM(x) OVER (PARTITION BY a)` |
| running total | `SUM(x) OVER (PARTITION BY a ORDER BY t, id)` |
| persentase | `x / SUM(x) OVER () * 100` · `COUNT(*) / SUM(COUNT(*)) OVER ()` |
| baris sebelum / sesudah | `LAG(x) OVER (...)` · `LEAD(x) OVER (...)` |
| moving average | `AVG(x) OVER (ORDER BY d ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` |
| top-N per kelompok | `WITH r AS (SELECT ..., ROW_NUMBER() OVER (...) rn ...) SELECT * FROM r WHERE rn <= N` |

## JSON

| Kebutuhan | Syntax |
| --- | --- |
| baca nilai | `col->>'$.key'` · `JSON_UNQUOTE(JSON_EXTRACT(col, '$.key'))` |
| array berisi | `JSON_CONTAINS(col, '"promo"', '$.tags')` · `'promo' MEMBER OF (col->'$.tags')` |
| key | `JSON_KEYS(col)` · `JSON_CONTAINS_PATH(col, 'one', '$.k')` |
| ubah | `UPDATE t SET col = JSON_SET(col, '$.k', 'v') WHERE id = 1;` |
| hapus key | `JSON_REMOVE(col, '$.k')` |
| buat | `JSON_OBJECT('k', 'v')` · `JSON_ARRAY(1, 2)` |
| index | `ADD COLUMN k VARCHAR(20) GENERATED ALWAYS AS (col->>'$.k') VIRTUAL, ADD INDEX (k)` |

## Transaksi dan lock

| Kebutuhan | Syntax |
| --- | --- |
| transaksi | `START TRANSACTION; ... COMMIT;` / `ROLLBACK;` |
| savepoint | `SAVEPOINT s1;` · `ROLLBACK TO SAVEPOINT s1;` |
| kunci baris | `SELECT ... FOR UPDATE;` · `FOR SHARE` |
| antrian job | `SELECT ... FOR UPDATE SKIP LOCKED;` |
| isolation | `SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;` |
| deadlock terakhir | `SHOW ENGINE INNODB STATUS;` |

## View, procedure, function, trigger, event

| Kebutuhan | Syntax |
| --- | --- |
| view | `CREATE OR REPLACE VIEW vw_x AS SELECT ...;` · `DROP VIEW vw_x;` |
| ganti delimiter | `DELIMITER //` ... `DELIMITER ;` |
| procedure | `CREATE PROCEDURE sp_x(IN a INT, OUT b INT) BEGIN ... END //` |
| panggil | `CALL sp_x(1, @hasil); SELECT @hasil;` |
| variabel | `DECLARE v INT DEFAULT 0;` · `SET v = 1;` · `SELECT c INTO v FROM ...;` |
| lempar error | `SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '...';` |
| tangkap error | `DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;` |
| function | `CREATE FUNCTION fn_x(a INT) RETURNS INT DETERMINISTIC BEGIN RETURN a * 2; END //` |
| trigger | `CREATE TRIGGER trg_x BEFORE UPDATE ON t FOR EACH ROW BEGIN ... END //` |
| nilai lama / baru | `OLD.kolom` · `NEW.kolom` |
| event | `CREATE EVENT ev_x ON SCHEDULE EVERY 1 DAY DO ...;` |
| lihat | `SHOW PROCEDURE STATUS WHERE Db = DATABASE();` · `SHOW TRIGGERS;` · `SHOW EVENTS;` |

## User dan performa

| Kebutuhan | Syntax |
| --- | --- |
| buat user | `CREATE USER 'app'@'%' IDENTIFIED BY 'pass';` |
| beri hak | `GRANT SELECT, INSERT, UPDATE, DELETE ON db.* TO 'app'@'%';` |
| cabut hak | `REVOKE DELETE ON db.* FROM 'app'@'%';` |
| lihat hak | `SHOW GRANTS FOR 'app'@'%';` |
| hapus user | `DROP USER 'app'@'%';` |
| rencana query | `EXPLAIN SELECT ...;` · `EXPLAIN ANALYZE SELECT ...;` |
| `type` EXPLAIN (kiri = terbaik, `ALL` = baca semua baris) | `const` > `eq_ref` > `ref` > `range` > `index` > `ALL` |

Versi kartu, dengan beberapa cara menulis setiap query dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#mysql--cheat-sheet).
