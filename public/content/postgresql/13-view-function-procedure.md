Bab ini membahas tiga cara menyimpan logika SQL di dalam database, supaya tidak perlu ditulis ulang di setiap query:

- **View**: query `SELECT` yang disimpan dengan nama, lalu dipakai seperti tabel.
- **Function**: kode yang menerima input dan mengembalikan hasil, bisa dipanggil di dalam `SELECT`.
- **Procedure**: kode yang dijalankan dengan `CALL`, biasanya untuk proses yang mengubah data.

View di PostgreSQL mirip MySQL, plus ada **materialized view** (view yang hasilnya disimpan). Function dan procedure ditulis dengan bahasa **PL/pgSQL** (bahasa pemrograman bawaan PostgreSQL, punya `IF`, loop, variabel) atau dengan SQL biasa. Isinya dibungkus `$$ ... $$`, jadi tidak perlu `DELIMITER` seperti di MySQL.

## View

**View** adalah query yang disimpan dengan nama. Setelah dibuat, `SELECT * FROM vw_rekap_penjualan` sama saja dengan menjalankan query join di dalamnya. Datanya tidak disimpan, query aslinya dijalankan ulang setiap kali view dibaca.

Cara membuat, mengubah, dan menghapus view:

```sql
-- simpan query rekap order + nama pembeli sebagai view
CREATE VIEW vw_rekap_penjualan AS
SELECT o.id AS order_id, o.ordered_at, u.name, o.status, o.total_amount
FROM orders o JOIN users u ON u.id = o.user_id;   -- pasangkan order dengan user pemiliknya

CREATE OR REPLACE VIEW vw_rekap_penjualan AS ...;   -- ubah view; hanya boleh MENAMBAH kolom di akhir
DROP VIEW IF EXISTS vw_rekap_penjualan;             -- hapus view, tanpa error kalau tidak ada
DROP VIEW vw_rekap_penjualan CASCADE;               -- ikut hapus view lain yang bergantung
```

Hal yang berbeda atau perlu diperhatikan di PostgreSQL:

- **`CREATE OR REPLACE VIEW` terbatas.** Perintah ini hanya boleh **menambah kolom di akhir**. Tidak boleh menghapus kolom, mengganti nama kolom, atau mengubah tipe kolom. Untuk perubahan seperti itu, jalankan `DROP VIEW` lalu `CREATE VIEW` lagi. Lakukan di dalam transaksi supaya aman (ingat, di PostgreSQL DDL bisa di-rollback).
- **Tabel di bawah view ikut "terkunci" strukturnya.** Selama view masih ada, tabel yang dipakainya tidak bisa di-drop, dan tipe kolom yang dipakai view tidak bisa diubah. Errornya: `cannot alter type of a column used by a view or rule`. Solusinya: drop view-nya dulu, ubah tabel, lalu buat ulang view.
- **View sederhana bisa diubah langsung.** View yang hanya mengambil dari satu tabel tanpa join/agregat otomatis bisa di-`UPDATE`/`INSERT`/`DELETE`, dan perubahannya masuk ke tabel aslinya. `WITH CHECK OPTION` (menolak perubahan yang membuat baris keluar dari filter view) juga tersedia.

## Materialized view

**Masalahnya:** ada laporan yang query-nya berat, misalnya rekap total transaksi semua merchant. Kalau dijalankan setiap kali halaman dibuka, database jadi berat.

**Materialized view** adalah view yang **hasilnya disimpan** seperti tabel. Query beratnya dijalankan sekali, hasilnya disimpan, lalu pembacaan berikutnya cukup membaca hasil itu. Cocok untuk laporan yang tidak harus real-time (boleh telat beberapa menit atau jam). MySQL tidak punya fitur ini.

Contoh membuat, membaca, dan me-refresh materialized view:

```sql
-- hitung payment sukses per merchant sekali, lalu simpan hasilnya
CREATE MATERIALIZED VIEW mv_merchant_summary AS
SELECT m.id, m.name,
       COUNT(*) FILTER (WHERE p.status = 'success') AS success_count,   -- hitung yang sukses saja
       -- total nominal yang sukses; 0 kalau merchant belum punya payment
       COALESCE(SUM(p.amount) FILTER (WHERE p.status = 'success'), 0) AS success_total
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id   -- merchant tanpa payment tetap ikut
GROUP BY m.id;                                 -- satu baris per merchant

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

## View vs CTE (`WITH`)

Keduanya sama-sama **memberi nama pada sebuah query**, lalu nama itu dipakai seperti tabel. Bedanya ada di **berapa lama nama itu hidup**.

- **CTE** seperti coretan di kertas buram saat mengerjakan satu soal. Soalnya selesai, kertasnya dibuang.
- **View** seperti rumus yang ditempel di dinding. Siapa saja bisa memakainya kapan saja, sampai dicopot (`DROP VIEW`).

```sql
-- CTE: hanya ada selama query ini berjalan
WITH paid AS (
    SELECT * FROM orders WHERE status = 'PAID'   -- order yang sudah dibayar
)
SELECT COUNT(*) FROM paid;   -- query berikutnya sudah tidak kenal "paid"

-- View: disimpan di database, bisa dipakai query mana saja
CREATE VIEW vw_paid_orders AS
SELECT * FROM orders WHERE status = 'PAID';      -- order yang sudah dibayar

SELECT COUNT(*) FROM vw_paid_orders;             -- dipakai sekarang
SELECT * FROM vw_paid_orders WHERE user_id = 7;  -- besok, dari aplikasi lain, tetap bisa
```

| | CTE (`WITH`) | View | Materialized view |
| --- | --- | --- | --- |
| Disimpan di database | tidak, hilang setelah query selesai | ya, sampai di-`DROP VIEW` | ya, sampai di-`DROP MATERIALIZED VIEW` |
| Bisa dipakai query lain | tidak, hanya di query tempat ia ditulis | ya | ya |
| Menyimpan data | tidak | tidak, query aslinya dijalankan ulang setiap kali dibaca | **ya**, hasilnya disimpan |
| Datanya selalu terbaru | ya | ya | tidak, baru terbaru setelah `REFRESH` |
| Membuat query lebih cepat | tidak otomatis | tidak otomatis | ya, karena cukup membaca hasil tersimpan |
| Mengatur hak akses (`GRANT`) | tidak bisa | bisa | bisa |
| Di kode Go | ditulis di string query, ikut berubah bersama kode | dibuat sekali lewat migration | dibuat lewat migration, lalu refresh dijadwalkan |

Kapan pakai yang mana:

- **CTE**: logikanya hanya dibutuhkan di satu query. Misalnya untuk memecah query panjang jadi langkah-langkah yang mudah dibaca.
- **View**: query yang sama dipakai berulang di banyak tempat (laporan, dashboard, aplikasi lain), atau ingin memberi user akses ke sebagian kolom saja.
- **Materialized view**: query-nya berat dan datanya boleh telat sebentar, misalnya laporan harian.
- Semuanya bisa digabung: isi view boleh memakai CTE, dan CTE boleh membaca dari view.

## Struktur function PL/pgSQL

**Function** menerima input, menjalankan logika, lalu mengembalikan hasil. Bisa dipakai langsung di `SELECT`, seperti fungsi bawaan `round()` atau `upper()`.

Contoh function yang menghitung nominal bersih (amount dikurangi fee):

```sql
-- buat function nominal bersih: amount dikurangi fee
CREATE OR REPLACE FUNCTION fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)
RETURNS NUMERIC
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- NULL dianggap 0, lalu kurangi
END;
$$;

-- pakai function di query: tampilkan nominal bersih setiap payment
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
-- function yang sama, ditulis dengan SQL biasa
CREATE OR REPLACE FUNCTION fn_net_amount(p_amount NUMERIC, p_fee NUMERIC)
RETURNS NUMERIC LANGUAGE sql IMMUTABLE
RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- langsung kembalikan hasil (PG 14+)
```

### Volatility

**Volatility** adalah "janji" kita ke PostgreSQL tentang seberapa stabil hasil function. PostgreSQL memakai janji ini untuk optimasi, misalnya menyimpan hasil atau memakai function di index.

| Kategori | Arti | Contoh |
| --- | --- | --- |
| `IMMUTABLE` | input sama → hasil selalu sama, tidak membaca database | hitungan matematika. **Syarat** untuk dipakai di index |
| `STABLE` | hasil sama selama satu query, boleh membaca tabel | lookup kurs dari tabel |
| `VOLATILE` (default) | bisa berubah setiap dipanggil atau mengubah data | `random()`, insert log |

Contoh function `VOLATILE`:

```sql
-- VOLATILE: hasilnya bisa beda setiap kali dipanggil
CREATE OR REPLACE FUNCTION fn_random_discount()
RETURNS NUMERIC LANGUAGE sql VOLATILE
RETURN round((random() * 10)::numeric, 2);   -- diskon acak 0 sampai 10 (persen)

SELECT fn_random_discount();   -- dipanggil dua kali, hasilnya bisa berbeda
```

Contoh mudahnya: `fn_net_amount(1000, 50)` hasilnya selalu `950`, kapan pun dipanggil, jadi `IMMUTABLE`. Function yang mengambil kurs dari tabel `kurs` bisa berubah besok kalau tabelnya di-update, jadi `STABLE`.

**Jebakan:** jangan menandai `IMMUTABLE` pada function yang membaca tabel. PostgreSQL akan percaya janji itu. Kalau function itu dipakai di index, lalu isi tabelnya berubah, index-nya tetap menyimpan hasil lama dan isinya jadi salah.

### Function yang mengembalikan tabel

Function juga bisa mengembalikan **banyak baris**, bukan cuma satu nilai. Caranya dengan `RETURNS TABLE (...)`:

```sql
-- function yang mengembalikan produk satu kategori, dengan batas harga
CREATE OR REPLACE FUNCTION fn_products_by_category(p_category TEXT, p_max_price NUMERIC DEFAULT 1e12)
RETURNS TABLE (id BIGINT, name TEXT, price NUMERIC, stock INT)   -- kolom-kolom hasilnya
LANGUAGE sql STABLE
AS $$
    SELECT p.id, p.name, p.price, p.stock
    FROM products p JOIN categories c ON c.id = p.category_id   -- ambil nama kategori produk
    WHERE c.name = p_category AND p.price <= p_max_price;       -- saring kategori dan harga
$$;

SELECT * FROM fn_products_by_category('Elektronik', 200000);   -- produk Elektronik <= 200.000
SELECT * FROM fn_products_by_category(p_category => 'Elektronik');   -- named argument, pakai default
```

Function seperti ini menggantikan stored procedure MySQL yang tugasnya mengembalikan hasil query. Kelebihannya, hasilnya bisa dipakai seperti tabel biasa: di-`JOIN`, difilter dengan `WHERE`, diurutkan dengan `ORDER BY`.

Baris terakhir contoh di atas memakai **named argument** (`p_category => 'Elektronik'`): parameter disebut namanya, dan `p_max_price` yang tidak diisi memakai nilai default-nya (`1e12`, yaitu 1 triliun).

### Parameter `OUT` dan `INOUT`

Cara lain mengembalikan beberapa nilai sekaligus adalah parameter `OUT`. Setiap parameter `OUT` menjadi satu kolom di hasil:

```sql
-- function yang mengembalikan jumlah order dan total belanja satu user
CREATE OR REPLACE FUNCTION fn_user_stats(p_user_id BIGINT, OUT total_orders BIGINT, OUT total_spent NUMERIC)
LANGUAGE sql STABLE
AS $$
    -- kolom pertama masuk ke total_orders, kolom kedua ke total_spent
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0) FROM orders WHERE user_id = p_user_id;
$$;

SELECT * FROM fn_user_stats(2);      -- statistik user 2: kolom total_orders | total_spent
```

Beda dengan MySQL: PostgreSQL tidak punya session variable `@x`. Di MySQL, hasil `OUT` ditampung ke `@x` lalu di-`SELECT`. Di PostgreSQL, hasil `OUT` langsung muncul sebagai kolom.

## Isi PL/pgSQL

Bagian ini membahas "bahasa" di dalam function: variabel, `IF`, loop. Contoh di bawah memakai `DO $$ ... $$`, yaitu blok sekali jalan tanpa perlu membuat function. Berguna untuk mencoba-coba.

```sql
DO $$                                          -- blok anonim: jalankan tanpa membuat function
DECLARE
    v_stock  INTEGER;                          -- tempat menyimpan stok produk
    v_total  NUMERIC := 0;                     -- penampung total, mulai dari 0 (:= untuk mengisi)
    r        RECORD;                           -- menampung satu baris saat loop
BEGIN
    SELECT stock INTO v_stock FROM products WHERE id = 1;   -- simpan stok produk 1 ke v_stock
    IF NOT FOUND THEN                          -- produk tidak ada? (FOUND = query dapat baris)
        RAISE EXCEPTION 'Produk % tidak ditemukan', 1;   -- hentikan dengan error
    END IF;

    IF v_stock >= 10 THEN                      -- stok 10 ke atas
        RAISE NOTICE 'stok aman: %', v_stock;  -- pesan info (tampil di tab Messages pgAdmin)
    ELSIF v_stock > 0 THEN                     -- stok 1 sampai 9 (ELSEIF juga diterima)
        RAISE NOTICE 'stok menipis';           -- beri peringatan stok menipis
    ELSE                                       -- selain itu: stok habis
        RAISE NOTICE 'habis';                  -- beri info stok habis
    END IF;

    FOR r IN SELECT id, price FROM products WHERE stock > 0 LOOP   -- loop hasil query, tanpa cursor manual
        v_total := v_total + r.price;          -- jumlahkan harga setiap produk
    END LOOP;

    FOR i IN 1..5 LOOP                         -- ulangi untuk i = 1 sampai 5
        CONTINUE WHEN i = 3;                   -- lewati putaran saat i = 3
        EXIT WHEN i = 5;                       -- keluar dari loop saat i = 5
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
    USING ERRCODE = 'P0001', HINT = 'Kurangi jumlah pesanan';   -- tambah kode error dan saran

-- tangkap error
BEGIN
    INSERT INTO categories (name) VALUES (p_name);   -- coba tambah kategori baru
EXCEPTION                                            -- kalau ada error di atas, lompat ke sini
    WHEN unique_violation THEN                       -- error karena nama sudah ada
        RAISE NOTICE 'kategori % sudah ada', p_name;   -- cukup beri info, proses lanjut
    WHEN OTHERS THEN                                 -- error jenis lain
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
-- buat procedure: pesan satu produk dan kurangi stoknya
CREATE OR REPLACE PROCEDURE sp_create_order(
    p_user_id    BIGINT,
    p_product_id BIGINT,
    p_quantity   INT,
    INOUT p_order_id BIGINT DEFAULT NULL    -- id order baru dikembalikan lewat sini
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_price NUMERIC;    -- harga produk
    v_stock INT;        -- stok produk saat ini
BEGIN
    -- ambil harga dan stok produk
    SELECT price, stock INTO v_price, v_stock
    FROM products WHERE id = p_product_id
    FOR UPDATE;                        -- kunci baris supaya stok tidak diubah transaksi lain

    IF NOT FOUND THEN                  -- produk tidak ada
        RAISE EXCEPTION 'Produk % tidak ditemukan', p_product_id;   -- hentikan dengan error
    END IF;
    IF v_stock < p_quantity THEN       -- stok kurang dari jumlah pesanan
        RAISE EXCEPTION 'Stok tidak mencukupi';   -- hentikan, semua perubahan batal
    END IF;

    -- buat order baru dan simpan id-nya ke p_order_id
    INSERT INTO orders (user_id, total_amount, status)
    VALUES (p_user_id, v_price * p_quantity, 'PENDING')
    RETURNING id INTO p_order_id;                         -- RETURNING ... INTO, tanpa LAST_INSERT_ID

    -- simpan detail barang yang dibeli
    INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
    VALUES (p_order_id, p_product_id, v_price, p_quantity);

    UPDATE products SET stock = stock - p_quantity WHERE id = p_product_id;   -- kurangi stok
END;
$$;

CALL sp_create_order(2, 5, 2);     -- user 2 pesan 2 buah produk 5; id order tampil di hasil

-- COMMIT dan ROLLBACK di dalam procedure (tidak boleh di function)
CREATE OR REPLACE PROCEDURE sp_cancel_blocked_user_orders(p_dry_run BOOLEAN DEFAULT false)
LANGUAGE plpgsql
AS $$
BEGIN
    LOOP
        -- batalkan maksimal 10.000 order PENDING user yang diblokir
        UPDATE orders SET status = 'CANCELLED'
        WHERE id IN (
            SELECT o.id FROM orders o JOIN users u ON u.id = o.user_id
            WHERE o.status = 'PENDING' AND u.is_blocked = true
            LIMIT 10000
        );
        EXIT WHEN NOT FOUND;   -- tidak ada lagi yang diubah: selesai
        IF p_dry_run THEN
            ROLLBACK;          -- mode uji: batalkan perubahan batch ini
            EXIT;              -- lalu berhenti
        END IF;
        COMMIT;                -- simpan batch ini, lalu lanjut di transaksi baru
    END LOOP;
END;
$$;

CALL sp_cancel_blocked_user_orders(true);   -- uji coba: tidak ada yang tersimpan
CALL sp_cancel_blocked_user_orders();       -- jalan sungguhan, commit setiap 10.000 baris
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
-- daftar nama function di schema public, lewat SQL biasa
SELECT proname FROM pg_proc WHERE pronamespace = 'public'::regnamespace;
SELECT pg_get_functiondef('fn_net_amount'::regproc);   -- lihat kode CREATE lengkap function itu

DROP FUNCTION IF EXISTS fn_net_amount(NUMERIC, NUMERIC);   -- hapus function; sertakan tipe parameter
DROP PROCEDURE IF EXISTS sp_create_order;                  -- hapus procedure kalau ada
```

**Kenapa `DROP FUNCTION` kadang perlu menyebut tipe parameter?** PostgreSQL mendukung **overloading**: beberapa function boleh punya nama sama asalkan parameternya berbeda. Misalnya `fn_net_amount(NUMERIC, NUMERIC)` dan `fn_net_amount(INT, INT)` bisa ada bersamaan. Supaya jelas mana yang dihapus, sebutkan tipe parameternya.
