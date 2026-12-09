Halaman ini adalah contekan cepat. Isinya dua bagian:

1. **Tabel perbedaan MySQL vs PostgreSQL.** Cari syntax MySQL yang sudah dikenal di kolom kiri, lalu pakai versi PostgreSQL di kolom kanan. Berguna saat memindahkan query dari satu database ke yang lain.
2. **Cheat sheet PostgreSQL.** Syntax yang paling sering dipakai, dikelompokkan per kebutuhan.

Penjelasan lengkap setiap baris ada di bab-bab sebelumnya.

## MySQL vs PostgreSQL

### Struktur dan perintah client

| Hal | MySQL | PostgreSQL |
| --- | --- | --- |
| pindah database | `USE db;` | `\c db` (psql) / koneksi baru |
| daftar tabel | `SHOW TABLES;` | `\dt` / `pg_tables` |
| struktur tabel | `DESC t;` · `SHOW CREATE TABLE t;` | `\d t` |
| pengelompokan tabel | database | schema (`public` default) |
| komentar `#` | ya | tidak, pakai `--` |
| identifier dengan kutip | `` `nama` `` | `"nama"` |
| string | `'...'` atau `"..."` | hanya `'...'` |
| nama tanpa kutip | dipertahankan | dijadikan huruf kecil |

### Tipe data

| MySQL | PostgreSQL |
| --- | --- |
| `INT AUTO_INCREMENT` | `INT GENERATED ALWAYS AS IDENTITY` / `SERIAL` |
| `INT UNSIGNED` | `INT` + `CHECK (x >= 0)` atau `BIGINT` |
| `TINYINT(1)` / `BOOLEAN` | `BOOLEAN` (sungguhan) |
| `DOUBLE` | `DOUBLE PRECISION` |
| `DECIMAL(p,s)` | `NUMERIC(p,s)` |
| `VARCHAR(n)` / `TEXT` | `TEXT` (atau `VARCHAR(n)`) |
| `DATETIME` | `TIMESTAMP` |
| `TIMESTAMP` | `TIMESTAMPTZ` |
| `ENUM('a','b')` di kolom | `CREATE TYPE ... AS ENUM` atau `TEXT` + `CHECK` |
| `JSON` | `JSONB` |
| `BLOB` | `BYTEA` |
| – | `UUID`, array, `INTERVAL`, `INET`, range |

Perhatikan dua baris waktu: `DATETIME` MySQL (tanpa zona waktu) setara `TIMESTAMP` PostgreSQL, sedangkan `TIMESTAMP` MySQL (disimpan dalam UTC) lebih dekat ke `TIMESTAMPTZ`.

### DDL

| MySQL | PostgreSQL |
| --- | --- |
| `ENGINE = InnoDB` | tidak ada |
| `ON UPDATE CURRENT_TIMESTAMP` | trigger `BEFORE UPDATE` |
| `ADD COLUMN ... AFTER x` | tidak ada |
| `MODIFY col BIGINT NOT NULL` | `ALTER COLUMN col TYPE ... [USING ...]` |
| `DROP FOREIGN KEY fk` | `DROP CONSTRAINT fk` |
| `DROP INDEX idx ON t` | `DROP INDEX idx` |
| index FK otomatis | **tidak**, buat sendiri |
| DDL implicit commit | DDL bisa di-rollback |
| `TRUNCATE` reset auto increment | `TRUNCATE ... RESTART IDENTITY` |
| `FULLTEXT` + `MATCH AGAINST` | `tsvector` + `@@` + index GIN |

### DML dan query

| MySQL | PostgreSQL |
| --- | --- |
| `LAST_INSERT_ID()` | `INSERT ... RETURNING id` |
| `INSERT IGNORE` | `ON CONFLICT DO NOTHING` |
| `ON DUPLICATE KEY UPDATE c = VALUES(c)` | `ON CONFLICT (k) DO UPDATE SET c = EXCLUDED.c` |
| `UPDATE a JOIN b ON ... SET` | `UPDATE a SET ... FROM b WHERE ...` |
| `DELETE a FROM a JOIN b` | `DELETE FROM a USING b WHERE ...` |
| `DELETE ... LIMIT n` | `DELETE ... WHERE id IN (SELECT ... LIMIT n)` |
| `LIMIT 20, 10` | `LIMIT 10 OFFSET 20` |
| `'a' = 'A'` true | false, pakai `ILIKE` / `lower()` |
| `5 / 2` = 2.5 | `5 / 2` = 2 (bulat dibagi bulat, koma dibuang) |
| `IFNULL(a, b)` | `COALESCE(a, b)` |
| `IF(c, a, b)` | `CASE WHEN c THEN a ELSE b END` |
| `CONCAT(a, b)` | `a \|\| b` atau `concat(a, b)` |
| `GROUP_CONCAT(x SEPARATOR ',')` | `string_agg(x, ',')` |
| `SUM(status = 'x')` | `COUNT(*) FILTER (WHERE status = 'x')` |
| `DATE_FORMAT(d, '%Y-%m')` | `to_char(d, 'YYYY-MM')` |
| `DATE_ADD(d, INTERVAL 1 DAY)` | `d + INTERVAL '1 day'` |
| `DATEDIFF(a, b)` | `a::date - b::date` |
| `NOW()` | `now()` |
| `a <=> b` | `a IS NOT DISTINCT FROM b` |
| `WITH ROLLUP` | `GROUP BY ROLLUP (...)` |
| `ROW_NUMBER` untuk top-1 | `DISTINCT ON (...)` |
| `WITH RECURSIVE` deret tanggal | `generate_series` |
| `col->>'$.a.b'` | `col #>> '{a,b}'` atau `col->'a'->>'b'` |
| `JSON_CONTAINS(col, '"x"', '$.tags')` | `col @> '{"tags":["x"]}'` |
| `JSON_SET(col, '$.k', 'v')` | `jsonb_set(col, '{k}', '"v"')` / `col \|\| '{"k":"v"}'` |

### Program dan administrasi

| MySQL | PostgreSQL |
| --- | --- |
| `DELIMITER //` | `$$ ... $$` |
| `CREATE PROCEDURE` untuk mengembalikan data | `CREATE FUNCTION ... RETURNS TABLE` |
| `SIGNAL SQLSTATE '45000'` | `RAISE EXCEPTION` |
| `DECLARE EXIT HANDLER` | `BEGIN ... EXCEPTION WHEN ... END` |
| isi trigger di `CREATE TRIGGER` | function `RETURNS trigger` + `EXECUTE FUNCTION` |
| `CREATE EVENT` | `pg_cron` / scheduler luar |
| `'user'@'host'` | role + `pg_hba.conf` |
| default isolation `REPEATABLE READ` | `READ COMMITTED` |
| error di transaksi: lanjut | transaksi rusak sampai `ROLLBACK` |
| slow query log | `log_min_duration_statement` + `pg_stat_statements` |

## Cheat sheet PostgreSQL

### psql

Perintah yang diawali `\` adalah perintah khusus psql (client command line PostgreSQL), bukan SQL.

| Perintah | Fungsi |
| --- | --- |
| `\l` · `\c db` · `\dn` | database, pindah database, schema |
| `\dt` · `\d t` · `\d+ t` | tabel, struktur, struktur lengkap |
| `\di` · `\dv` · `\df` · `\du` | index, view, function, role |
| `\x` · `\timing` · `\i file.sql` · `\q` | tampilan vertikal, durasi, jalankan file, keluar |

### Tabel

Contoh tabel dengan tipe kolom yang paling sering dipakai:

```sql
-- buat tabel contoh dengan kolom-kolom yang umum
CREATE TABLE t (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,   -- id terisi otomatis
    name       TEXT NOT NULL,
    price      NUMERIC(12,2) NOT NULL CHECK (price > 0),          -- uang, wajib lebih dari 0
    tags       TEXT[] NOT NULL DEFAULT '{}',                      -- array teks, awalnya kosong
    metadata   JSONB NOT NULL DEFAULT '{}',                       -- data JSON bebas
    parent_id  BIGINT REFERENCES parent (id) ON DELETE CASCADE,   -- ikut terhapus bersama parent
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),                -- waktu dibuat, dengan zona waktu
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_t_parent ON t (parent_id);   -- index untuk FK (tidak dibuat otomatis)
```

| Kebutuhan | Syntax |
| --- | --- |
| tambah / hapus kolom | `ALTER TABLE t ADD COLUMN c TEXT;` · `DROP COLUMN c;` |
| ganti tipe | `ALTER TABLE t ALTER COLUMN c TYPE BIGINT USING c::bigint;` |
| default / not null | `ALTER COLUMN c SET DEFAULT 0;` · `SET NOT NULL;` |
| ganti nama | `RENAME COLUMN a TO b;` · `ALTER TABLE a RENAME TO b;` |
| kosongkan + reset id | `TRUNCATE t RESTART IDENTITY CASCADE;` |
| sequence | `nextval('s')` · `setval('s', n)` · `pg_get_serial_sequence('t','id')` |

### Data

| Kebutuhan | Syntax |
| --- | --- |
| insert + id | `INSERT INTO t (a) VALUES (1) RETURNING id;` |
| upsert | `... ON CONFLICT (k) DO UPDATE SET a = EXCLUDED.a;` |
| update dari tabel lain | `UPDATE a SET x = b.y FROM b WHERE a.id = b.a_id;` |
| delete dari tabel lain | `DELETE FROM a USING b WHERE a.id = b.a_id;` |
| sinkronisasi | `MERGE INTO t USING s ON ... WHEN MATCHED THEN UPDATE ... WHEN NOT MATCHED THEN INSERT ...;` |

### Query

| Kebutuhan | Syntax |
| --- | --- |
| tidak peka huruf | `ILIKE '%x%'` · `lower(c) = lower($1)` · `~* 'regex'` |
| daftar dari array | `= ANY($1)` · `<> ALL($1)` |
| NULL-safe | `IS DISTINCT FROM` · `IS NOT DISTINCT FROM` |
| urutan NULL | `ORDER BY c DESC NULLS LAST` |
| batas | `LIMIT n OFFSET m` · `FETCH FIRST n ROWS WITH TIES` |
| satu per kelompok | `SELECT DISTINCT ON (g) * FROM t ORDER BY g, x DESC;` |
| agregat bersyarat | `COUNT(*) FILTER (WHERE ...)` |
| gabung teks / array | `string_agg(x, ', ' ORDER BY x)` · `array_agg(x)` |
| cast | `x::int` · `x::date` · `x::numeric` |
| tanggal | `date_trunc('month', d)` · `EXTRACT(YEAR FROM d)` · `to_char(d, 'YYYY-MM')` · `d + INTERVAL '7 days'` |
| deret | `generate_series(1, 10)` · `generate_series(d1, d2, INTERVAL '1 day')` |
| per baris kiri | `CROSS JOIN LATERAL (SELECT ... LIMIT 3)` |
| writable CTE | `WITH x AS (DELETE ... RETURNING *) INSERT INTO arsip SELECT * FROM x;` |

### JSONB dan array

| Kebutuhan | Syntax |
| --- | --- |
| baca | `j->'k'` (jsonb) · `j->>'k'` (text) · `j#>>'{a,b}'` |
| berisi | `j @> '{"k":"v"}'` · `j ? 'k'` · `j->'tags' ? 'x'` |
| ubah | `j \|\| '{"k":"v"}'` · `jsonb_set(j, '{k}', '"v"')` · `j - 'k'` |
| bongkar | `jsonb_array_elements_text(j->'tags')` · `jsonb_each_text(j)` |
| index | `USING gin (j)` · `USING gin (j jsonb_path_ops)` · `((j->>'k'))` |
| array | `'x' = ANY(arr)` · `arr @> ARRAY['x']` · `arr && ARRAY[...]` · `unnest(arr)` |

### Index

| Kebutuhan | Syntax |
| --- | --- |
| biasa / composite | `CREATE INDEX idx ON t (a, b);` |
| tanpa memblokir tulis | `CREATE INDEX CONCURRENTLY idx ON t (a);` |
| sebagian baris | `CREATE INDEX ... ON t (a) WHERE status = 'pending';` |
| ekspresi | `CREATE INDEX ... ON t (lower(email));` |
| covering | `CREATE INDEX ... ON t (a) INCLUDE (b, c);` |
| fulltext | `CREATE INDEX ... USING gin (to_tsvector('indonesian', name));` |
| LIKE '%x%' | `CREATE EXTENSION pg_trgm;` + `USING gin (name gin_trgm_ops)` |

### Transaksi dan lock

| Kebutuhan | Syntax |
| --- | --- |
| transaksi | `BEGIN; ... COMMIT;` / `ROLLBACK;` |
| pulihkan setelah error | `SAVEPOINT sp;` · `ROLLBACK TO SAVEPOINT sp;` |
| kunci baris | `FOR UPDATE` · `FOR NO KEY UPDATE` · `FOR SHARE` · `NOWAIT` · `SKIP LOCKED` |
| lock aplikasi | `pg_advisory_xact_lock(n)` · `pg_try_advisory_lock(n)` |
| batas waktu | `SET lock_timeout = '5s';` · `SET statement_timeout = '30s';` |

### Function, procedure, trigger

Kerangka singkat function, procedure, trigger, dan materialized view:

```sql
-- function yang mengembalikan p * 2 dan menolak angka negatif
CREATE OR REPLACE FUNCTION f(p INT) RETURNS INT LANGUAGE plpgsql AS $$
DECLARE v INT := 0;                                           -- variabel lokal, nilai awal 0
BEGIN
    IF p < 0 THEN RAISE EXCEPTION 'p negatif: %', p; END IF;  -- error kalau p negatif
    RETURN p * 2;                                             -- hasil function
END; $$;

-- procedure: dijalankan dengan CALL, bukan di dalam SELECT
CREATE OR REPLACE PROCEDURE sp(p INT) LANGUAGE plpgsql AS $$ BEGIN ... END; $$;
CALL sp(1);                                  -- jalankan procedure

-- trigger function yang mengisi updated_at otomatis
CREATE OR REPLACE FUNCTION trg_fn() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END; $$;   -- isi waktu sekarang, lalu simpan baris
-- pasang trg_fn sebelum setiap UPDATE di tabel t
CREATE TRIGGER trg BEFORE UPDATE ON t FOR EACH ROW EXECUTE FUNCTION trg_fn();

CREATE MATERIALIZED VIEW mv AS SELECT ...;   -- simpan hasil query seperti tabel
CREATE UNIQUE INDEX ON mv (id);              -- syarat CONCURRENTLY
REFRESH MATERIALIZED VIEW CONCURRENTLY mv;   -- perbarui isinya tanpa memblokir pembaca
```

### Role dan performa

| Kebutuhan | Syntax |
| --- | --- |
| user | `CREATE ROLE app LOGIN PASSWORD '...';` |
| hak akses | `GRANT USAGE ON SCHEMA public TO app;` · `GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app;` |
| tabel baru | `ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ... ON TABLES TO app;` |
| akses jaringan | `pg_hba.conf` + `listen_addresses` · `SELECT pg_reload_conf();` |
| rencana | `EXPLAIN (ANALYZE, BUFFERS) SELECT ...;` |
| statistik | `ANALYZE t;` · `VACUUM (ANALYZE) t;` |
| query berat | `pg_stat_statements` · `pg_stat_activity` |
