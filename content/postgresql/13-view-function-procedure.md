Bab ini membahas tiga cara menyimpan logika SQL di dalam database, supaya tidak perlu ditulis ulang di setiap query:

- **View**: query `SELECT` yang disimpan dengan nama, lalu dipakai seperti tabel.
- **Function**: kode yang menerima input dan mengembalikan hasil, bisa dipanggil di dalam `SELECT`.
- **Procedure**: kode yang dijalankan dengan `CALL`, biasanya untuk proses yang mengubah data.

View di PostgreSQL mirip MySQL, plus ada **materialized view** (view yang hasilnya disimpan). Function dan procedure ditulis dengan bahasa **PL/pgSQL** (bahasa pemrograman bawaan PostgreSQL, punya `IF`, loop, variabel) atau dengan SQL biasa. Isinya dibungkus `$$ ... $$`, jadi tidak perlu `DELIMITER` seperti di MySQL.

## View

**View** adalah query yang disimpan dengan nama. Setelah dibuat, `SELECT * FROM vw_rekap_penjualan` sama saja dengan menjalankan query join di dalamnya. Datanya tidak disimpan, query aslinya dijalankan ulang setiap kali view dibaca.

```sql
CREATE VIEW vw_rekap_penjualan AS
SELECT o.id AS order_id, o.ordered_at, u.name, o.status, o.total_amount
FROM orders o JOIN users u ON u.id = o.user_id;

CREATE OR REPLACE VIEW vw_rekap_penjualan AS ...;   -- hanya boleh MENAMBAH kolom di akhir
DROP VIEW IF EXISTS vw_rekap_penjualan;
DROP VIEW vw_rekap_penjualan CASCADE;               -- ikut hapus view lain yang bergantung
```

Hal yang berbeda atau perlu diperhatikan di PostgreSQL:

- **`CREATE OR REPLACE VIEW` terbatas.** Perintah ini hanya boleh **menambah kolom di akhir**. Tidak boleh menghapus kolom, mengganti nama kolom, atau mengubah tipe kolom. Untuk perubahan seperti itu, jalankan `DROP VIEW` lalu `CREATE VIEW` lagi. Lakukan di dalam transaksi supaya aman (ingat, di PostgreSQL DDL bisa di-rollback).
- **Tabel di bawah view ikut "terkunci" strukturnya.** Selama view masih ada, tabel yang dipakainya tidak bisa di-drop, dan tipe kolom yang dipakai view tidak bisa diubah. Errornya: `cannot alter type of a column used by a view or rule`. Solusinya: drop view-nya dulu, ubah tabel, lalu buat ulang view.
- **View sederhana bisa diubah langsung.** View yang hanya mengambil dari satu tabel tanpa join/agregat otomatis bisa di-`UPDATE`/`INSERT`/`DELETE`, dan perubahannya masuk ke tabel aslinya. `WITH CHECK OPTION` (menolak perubahan yang membuat baris keluar dari filter view) juga tersedia.

## Materialized view

**Masalahnya:** ada laporan yang query-nya berat, misalnya rekap total transaksi semua merchant. Kalau dijalankan setiap kali halaman dibuka, database jadi berat.

**Materialized view** adalah view yang **hasilnya disimpan** seperti tabel. Query beratnya dijalankan sekali, hasilnya disimpan, lalu pembacaan berikutnya cukup membaca hasil itu. Cocok untuk laporan yang tidak harus real-time (boleh telat beberapa menit atau jam). MySQL tidak punya fitur ini.

```sql
CREATE MATERIALIZED VIEW mv_merchant_summary AS
SELECT m.id, m.name,
       COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,
       COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_total
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id;

SELECT * FROM mv_merchant_summary ORDER BY success_total DESC;   -- cepat, membaca hasil tersimpan

REFRESH MATERIALIZED VIEW mv_merchant_summary;                    -- hitung ulang (memblokir pembaca)

CREATE UNIQUE INDEX ON mv_merchant_summary (id);                  -- syarat untuk CONCURRENTLY
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_merchant_summary;       -- pembaca tidak terblokir
```

Urutan pakainya:

1. `CREATE MATERIALIZED VIEW`: jalankan query dan simpan hasilnya.
2. `SELECT`: baca hasil yang tersimpan, cepat.
3. `REFRESH MATERIALIZED VIEW`: jalankan ulang query untuk memperbarui hasilnya. Selama refresh, pembaca harus **menunggu**.
4. `REFRESH ... CONCURRENTLY`: refresh tanpa memblokir pembaca. Syaratnya, materialized view harus punya **unique index**.

**Jebakan:** isi materialized view **tidak** ikut berubah saat tabel aslinya berubah. Kalau ada payment baru, hasilnya baru terlihat setelah refresh. Refresh biasanya dijadwalkan (cron, `pg_cron`) atau dipanggil dari aplikasi.

## Struktur function PL/pgSQL

**Function** menerima input, menjalankan logika, lalu mengembalikan hasil. Bisa dipakai langsung di `SELECT`, seperti fungsi bawaan `round()` atau `upper()`.

Contoh function yang menghitung nominal bersih (amount dikurangi fee):

```sql
CREATE OR REPLACE FUNCTION fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)
RETURNS NUMERIC
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);
END;
$$;

SELECT id, amount, fee, fn_net_amount(amount, fee) AS net FROM payments;
```

Bagian-bagiannya:

| Bagian | Artinya |
| --- | --- |
| `fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)` | nama function dan parameternya |
| `RETURNS NUMERIC` | tipe hasilnya |
| `LANGUAGE plpgsql` | bahasa yang dipakai di dalamnya |
| `IMMUTABLE` | "input sama selalu menghasilkan output sama" (dijelaskan di bagian Volatility) |
| `AS $$ ... $$` | isi function |

Catatan:

- **`$$ ... $$` (dollar quoting).** Semua tulisan di antara `$$` dianggap satu string. Jadi tanda `;` di dalamnya tidak dianggap akhir perintah, dan tidak perlu `DELIMITER`. Kalau isinya sendiri mengandung `$$`, beri label: `$fn$ ... $fn$`.
- **`CREATE OR REPLACE FUNCTION`** mengganti isi function tanpa harus di-drop dulu. Pengecualian: kalau tipe hasilnya (return type) berubah, harus `DROP FUNCTION` dulu.
- **Function yang isinya cuma satu query** cukup ditulis dengan `LANGUAGE sql`, tanpa `BEGIN`/`END`:

```sql
CREATE OR REPLACE FUNCTION fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)
RETURNS NUMERIC LANGUAGE sql IMMUTABLE
RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- bentuk singkat PG 14+
```

### Volatility

**Volatility** adalah "janji" kita ke PostgreSQL tentang seberapa stabil hasil function. PostgreSQL memakai janji ini untuk optimasi, misalnya menyimpan hasil atau memakai function di index.

| Kategori | Arti | Contoh |
| --- | --- | --- |
| `IMMUTABLE` | input sama → hasil selalu sama, tidak membaca database | hitungan matematika. **Syarat** untuk dipakai di index |
| `STABLE` | hasil sama selama satu query, boleh membaca tabel | lookup kurs dari tabel |
| `VOLATILE` (default) | bisa berubah setiap dipanggil atau mengubah data | `random()`, insert log |

Contoh mudahnya: `fn_net_amount(1000, 50)` hasilnya selalu `950`, kapan pun dipanggil, jadi `IMMUTABLE`. Function yang mengambil kurs dari tabel `kurs` bisa berubah besok kalau tabelnya di-update, jadi `STABLE`.

**Jebakan:** jangan menandai `IMMUTABLE` pada function yang membaca tabel. PostgreSQL akan percaya janji itu. Kalau function itu dipakai di index, lalu isi tabelnya berubah, index-nya tetap menyimpan hasil lama dan isinya jadi salah.

### Function yang mengembalikan tabel

Function juga bisa mengembalikan **banyak baris**, bukan cuma satu nilai. Caranya dengan `RETURNS TABLE (...)`:

```sql
CREATE OR REPLACE FUNCTION fn_products_by_category(p_category TEXT, p_max_price NUMERIC DEFAULT 1e12)
RETURNS TABLE (id BIGINT, name TEXT, price NUMERIC, stock INT)
LANGUAGE sql STABLE
AS $$
    SELECT p.id, p.name, p.price, p.stock
    FROM products p JOIN categories c ON c.id = p.category_id
    WHERE c.name = p_category AND p.price <= p_max_price;
$$;

SELECT * FROM fn_products_by_category('Elektronik', 200000);
SELECT * FROM fn_products_by_category(p_category => 'Elektronik');   -- named argument, pakai default
```

Function seperti ini menggantikan stored procedure MySQL yang tugasnya mengembalikan hasil query. Kelebihannya, hasilnya bisa dipakai seperti tabel biasa: di-`JOIN`, difilter dengan `WHERE`, diurutkan dengan `ORDER BY`.

Baris terakhir contoh di atas memakai **named argument** (`p_category => 'Elektronik'`): parameter disebut namanya, dan `p_max_price` yang tidak diisi memakai nilai default-nya (`1e12`, yaitu 1 triliun).

### Parameter `OUT` dan `INOUT`

Cara lain mengembalikan beberapa nilai sekaligus adalah parameter `OUT`. Setiap parameter `OUT` menjadi satu kolom di hasil:

```sql
CREATE OR REPLACE FUNCTION fn_user_stats(p_user_id BIGINT, OUT total_orders BIGINT, OUT total_spent NUMERIC)
LANGUAGE sql STABLE
AS $$
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0) FROM orders WHERE user_id = p_user_id;
$$;

SELECT * FROM fn_user_stats(2);      -- total_orders | total_spent
```

Beda dengan MySQL: PostgreSQL tidak punya session variable `@x`. Di MySQL, hasil `OUT` ditampung ke `@x` lalu di-`SELECT`. Di PostgreSQL, hasil `OUT` langsung muncul sebagai kolom.

## Isi PL/pgSQL

Bagian ini membahas "bahasa" di dalam function: variabel, `IF`, loop. Contoh di bawah memakai `DO $$ ... $$`, yaitu blok sekali jalan tanpa perlu membuat function. Berguna untuk mencoba-coba.

```sql
DO $$                                          -- blok anonim: jalankan tanpa membuat function
DECLARE
    v_stock  INTEGER;
    v_total  NUMERIC := 0;                     -- := untuk assignment
    r        RECORD;
BEGIN
    SELECT stock INTO v_stock FROM products WHERE id = 1;
    IF NOT FOUND THEN                          -- FOUND = apakah query terakhir mengenai baris
        RAISE EXCEPTION 'Produk % tidak ditemukan', 1;
    END IF;

    IF v_stock >= 10 THEN
        RAISE NOTICE 'stok aman: %', v_stock;  -- pesan info (tampil di tab Messages pgAdmin)
    ELSIF v_stock > 0 THEN                     -- ELSIF (ejaan umum; ELSEIF juga diterima)
        RAISE NOTICE 'stok menipis';
    ELSE
        RAISE NOTICE 'habis';
    END IF;

    FOR r IN SELECT id, price FROM products WHERE stock > 0 LOOP   -- loop hasil query, tanpa cursor manual
        v_total := v_total + r.price;
    END LOOP;

    FOR i IN 1..5 LOOP
        CONTINUE WHEN i = 3;
        EXIT WHEN i = 5;
    END LOOP;
END;
$$;
```

Hal-hal penting dari contoh di atas:

- **Variabel dideklarasikan di bagian `DECLARE`, sebelum `BEGIN`.** Mengisi nilai memakai `:=`.
- **`SELECT ... INTO v_stock`** menyimpan hasil query ke variabel.
- **`FOUND`** bernilai `true` kalau query terakhir menemukan atau mengubah minimal satu baris. Dipakai untuk mengecek "datanya ada atau tidak".
- **`RAISE NOTICE`** menampilkan pesan info (seperti `print` untuk debugging). **`RAISE EXCEPTION`** melempar error dan menghentikan proses.
- **`FOR r IN SELECT ... LOOP`** mengulang setiap baris hasil query. Di MySQL, ini butuh cursor dan handler manual. Di PL/pgSQL cukup satu baris.

Perbandingan dengan MySQL:

| MySQL | PL/pgSQL |
| --- | --- |
| `DELIMITER //` ... `END //` | `AS $$ ... $$;` |
| `DECLARE v INT;` di dalam `BEGIN` | bagian `DECLARE` **sebelum** `BEGIN` |
| `SET v = 1;` | `v := 1;` |
| `ELSEIF` | `ELSIF` (`ELSEIF` juga diterima) |
| `SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '...'` | `RAISE EXCEPTION '...'` |
| cursor + `CONTINUE HANDLER FOR NOT FOUND` | `FOR r IN SELECT ... LOOP` |
| `@session_var` | tidak ada (pakai parameter `OUT` atau tabel) |

## Error handling

Ada dua hal: **melempar** error (menghentikan proses dengan pesan), dan **menangkap** error (menangani error supaya proses tidak berhenti).

```sql
-- lempar error, % diganti argumen
RAISE EXCEPTION 'Stok produk % tidak mencukupi (sisa %)', p_product_id, v_stock
    USING ERRCODE = 'P0001', HINT = 'Kurangi jumlah pesanan';

-- tangkap error
BEGIN
    INSERT INTO categories (name) VALUES (p_name);
EXCEPTION
    WHEN unique_violation THEN
        RAISE NOTICE 'kategori % sudah ada', p_name;
    WHEN OTHERS THEN
        RAISE;                   -- lempar ulang (setara RESIGNAL)
END;
```

- Di `RAISE EXCEPTION`, setiap `%` diganti dengan argumen setelahnya, berurutan. Jadi `'Stok produk % tidak mencukupi (sisa %)', 5, 1` menjadi `Stok produk 5 tidak mencukupi (sisa 1)`.
- Blok `BEGIN ... EXCEPTION ... END` mirip `try ... catch`. Kalau ada error di bagian `BEGIN`, PostgreSQL loncat ke bagian `EXCEPTION` dan mencari `WHEN` yang cocok.
- Saat error tertangkap, perubahan yang dibuat **di dalam blok itu** otomatis dibatalkan (PostgreSQL diam-diam memakai savepoint). Tidak perlu `ROLLBACK` manual.
- `RAISE;` tanpa pesan artinya "lempar ulang error yang sama" (setara `RESIGNAL` di MySQL).

Nama kondisi error yang sering dipakai: `unique_violation`, `foreign_key_violation`, `check_violation`, `not_null_violation`, `division_by_zero`, `no_data_found`, `OTHERS` (semua error lain).

## Stored procedure (PostgreSQL 11+)

Apa bedanya function dan procedure di PostgreSQL?

| | Function | Procedure |
| --- | --- | --- |
| Cara memanggil | di dalam `SELECT` | `CALL nama(...)` |
| Boleh `COMMIT`/`ROLLBACK` di dalamnya | tidak | **ya** |
| Mengembalikan data | ya (nilai atau tabel) | lewat parameter `INOUT` (atau `OUT` sejak PG 14) |

Contoh procedure membuat order: cek stok, buat order, buat detail, kurangi stok.

```sql
CREATE OR REPLACE PROCEDURE sp_create_order(
    p_user_id    BIGINT,
    p_product_id BIGINT,
    p_quantity   INT,
    INOUT p_order_id BIGINT DEFAULT NULL
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_price NUMERIC;
    v_stock INT;
BEGIN
    SELECT price, stock INTO v_price, v_stock
    FROM products WHERE id = p_product_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Produk % tidak ditemukan', p_product_id;
    END IF;
    IF v_stock < p_quantity THEN
        RAISE EXCEPTION 'Stok tidak mencukupi';
    END IF;

    INSERT INTO orders (user_id, total_amount, status)
    VALUES (p_user_id, v_price * p_quantity, 'PENDING')
    RETURNING id INTO p_order_id;                         -- RETURNING ... INTO, tanpa LAST_INSERT_ID

    INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
    VALUES (p_order_id, p_product_id, v_price, p_quantity);

    UPDATE products SET stock = stock - p_quantity WHERE id = p_product_id;
END;
$$;

CALL sp_create_order(2, 5, 2);     -- hasil INOUT tampil sebagai baris: p_order_id
```

Catatan:

- **Tidak perlu `START TRANSACTION` di dalamnya.** `CALL` sudah otomatis berjalan di dalam transaksi. Kalau ada `RAISE EXCEPTION`, semua perubahan yang dibuat procedure itu dibatalkan.
- **`RETURNING id INTO p_order_id`** mengambil id order yang baru dibuat langsung dari `INSERT`. Tidak perlu `LAST_INSERT_ID()` seperti di MySQL.
- **`COMMIT` di dalam procedure** berguna untuk batch besar, misalnya commit setiap 10.000 baris supaya transaksinya tidak terlalu besar. Tapi ini tidak bisa dipakai kalau `CALL` dijalankan di dalam `BEGIN` dari luar.
- **Untuk logika yang mengembalikan data**, function (`RETURNS TABLE`) biasanya lebih praktis daripada procedure.

## Mengelola function dan procedure

Perintah untuk melihat, membaca isi, dan menghapus function:

```sql
\df                                         -- psql: daftar function
SELECT proname FROM pg_proc WHERE pronamespace = 'public'::regnamespace;
SELECT pg_get_functiondef('fn_net_amount'::regproc);

DROP FUNCTION IF EXISTS fn_net_amount(NUMERIC, NUMERIC);   -- sertakan tipe parameter
DROP PROCEDURE IF EXISTS sp_create_order;
```

**Kenapa `DROP FUNCTION` kadang perlu menyebut tipe parameter?** PostgreSQL mendukung **overloading**: beberapa function boleh punya nama sama asalkan parameternya berbeda. Misalnya `fn_net_amount(NUMERIC, NUMERIC)` dan `fn_net_amount(INT, INT)` bisa ada bersamaan. Supaya jelas mana yang dihapus, sebutkan tipe parameternya.
