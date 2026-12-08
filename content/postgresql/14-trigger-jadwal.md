**Trigger** adalah kode yang **jalan otomatis** setiap kali terjadi `INSERT`, `UPDATE`, atau `DELETE` di sebuah tabel. Contohnya: setiap harga produk diubah, catat harga lama dan baru ke tabel riwayat. Kita tidak perlu ingat memanggilnya dari aplikasi, database yang menjalankannya.

Beda utama dengan MySQL: di PostgreSQL, trigger dibuat dalam **dua langkah**:

1. Buat **function** berisi logikanya (function khusus yang `RETURNS trigger`).
2. Buat **trigger** yang menentukan kapan function itu dipanggil.

Bab ini juga membahas **tugas terjadwal** (misalnya hapus data lama setiap jam 2 pagi). PostgreSQL tidak punya event scheduler bawaan seperti `CREATE EVENT` di MySQL, jadi tugas terjadwal memakai extension `pg_cron` atau scheduler di luar database.

## Langkah 1: trigger function

Function ini berisi **apa yang dilakukan**. Contohnya, tolak produk yang harganya 0 atau minus:

```sql
CREATE OR REPLACE FUNCTION validate_product_price() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.price <= 0 THEN
        RAISE EXCEPTION 'Harga produk harus lebih dari 0 (diberikan: %)', NEW.price;
    END IF;
    RETURN NEW;          -- WAJIB di trigger BEFORE ... FOR EACH ROW
END;
$$;
```

`NEW` adalah baris yang akan disimpan. `RETURN NEW` artinya "lanjutkan, simpan baris ini". Bagian "Nilai `RETURN`" di bawah menjelaskan kenapa baris ini wajib.

## Langkah 2: trigger

Trigger berisi **kapan** function dipanggil. Contoh di bawah artinya: "sebelum `INSERT`, atau sebelum `UPDATE` kolom `price`, di tabel `products`, untuk setiap baris, panggil `validate_product_price()`".

```sql
CREATE TRIGGER trigger_validate_product_price
BEFORE INSERT OR UPDATE OF price ON products
FOR EACH ROW
EXECUTE FUNCTION validate_product_price();
```

Bentuk umumnya:

```text
CREATE TRIGGER nama
{BEFORE | AFTER | INSTEAD OF} {INSERT | UPDATE [OF kolom] | DELETE | TRUNCATE} [OR ...]
ON tabel
[FOR EACH ROW | FOR EACH STATEMENT]
[WHEN (kondisi)]
EXECUTE FUNCTION nama_function();
```

| Bagian | Pilihan |
| --- | --- |
| kapan | `BEFORE` (sebelum disimpan, bisa mengubah atau menolak data), `AFTER` (setelah disimpan, cocok untuk log), `INSTEAD OF` (khusus view) |
| kejadian | `INSERT`, `UPDATE`, `UPDATE OF kolom` (hanya kalau kolom itu diubah), `DELETE`, `TRUNCATE`, bisa digabung dengan `OR` |
| berapa kali | `FOR EACH ROW` (sekali per baris) atau `FOR EACH STATEMENT` (sekali per perintah) |
| syarat | `WHEN (kondisi)`: trigger hanya jalan kalau kondisi terpenuhi |

Kesalahan umum saat menulisnya (seperti percobaan di pgAdmin):

```sql
create trigger trg() before insert ...                -- SALAH: nama trigger tanpa ()
create trigger trg before insert for each row ...     -- SALAH: lupa ON nama_tabel
create trigger trg before insert products ...         -- SALAH: kurang kata ON
create trigger trg before insert on products for each row execute function validate_product_price();  -- BENAR
```

Perbandingan dengan MySQL:

| MySQL | PostgreSQL |
| --- | --- |
| isi trigger ditulis langsung di `CREATE TRIGGER` | isi ditulis di function terpisah, trigger hanya memanggil |
| satu kejadian per trigger | `INSERT OR UPDATE OR DELETE` dalam satu trigger |
| selalu `FOR EACH ROW` | `FOR EACH ROW` atau `FOR EACH STATEMENT` |
| – | `UPDATE OF kolom`, kondisi `WHEN (...)` |
| `SET NEW.col = ...` | `NEW.col := ...;` lalu `RETURN NEW;` |
| `SIGNAL SQLSTATE '45000'` | `RAISE EXCEPTION` |
| ganti trigger: drop lalu create | `CREATE OR REPLACE TRIGGER` (PG 14+) |

Keuntungan function terpisah: satu function bisa dipakai oleh banyak trigger di banyak tabel (lihat contoh audit di bawah).

## Nilai `RETURN`

Bagian ini sering membingungkan, tapi penting. Nilai yang di-`RETURN` oleh trigger function **menentukan nasib baris**, khususnya di trigger `BEFORE ... FOR EACH ROW`.

Analoginya seperti petugas pemeriksa di pintu gudang. Trigger `BEFORE` memeriksa barang **sebelum** masuk gudang:

- `RETURN NEW`: "silakan masuk" (dengan perubahan yang dibuat di `NEW`, kalau ada).
- `RETURN NULL`: "tidak boleh masuk". Barangnya ditolak **tanpa pemberitahuan**, tidak ada error.

Trigger `AFTER` jalan **setelah** barang masuk gudang. Jadi apa pun yang di-`RETURN` tidak mengubah apa-apa.

| Jenis trigger | `RETURN NEW` | `RETURN NULL` |
| --- | --- | --- |
| `BEFORE INSERT/UPDATE ... FOR EACH ROW` | baris disimpan (dengan perubahan di `NEW`) | operasi untuk baris ini **dibatalkan diam-diam** |
| `BEFORE DELETE ... FOR EACH ROW` | pakai `RETURN OLD` supaya delete jalan | delete dibatalkan diam-diam |
| `AFTER ... ` | nilai diabaikan | nilai diabaikan (biasa ditulis `RETURN NULL`) |

Kenapa `BEFORE DELETE` memakai `RETURN OLD`? Karena saat delete tidak ada baris baru, `NEW` kosong (`NULL`). Kalau ditulis `RETURN NEW`, sama saja dengan `RETURN NULL`, dan delete-nya batal.

**Jebakan paling sering:** menyalin trigger function dari trigger `AFTER` (yang berakhir `RETURN NULL`) lalu memakainya untuk trigger `BEFORE`. Hasilnya, insert/update terlihat sukses tapi datanya **tidak tersimpan, tanpa error sama sekali**.

Kalau `RETURN` lupa ditulis sama sekali, PL/pgSQL memberi error `control reached end of trigger procedure without RETURN`. Yang ini masih mudah ketahuan karena ada error.

## Variabel khusus di trigger function

Di dalam trigger function, PostgreSQL otomatis menyediakan beberapa variabel:

| Variabel | Isi |
| --- | --- |
| `NEW` | baris baru (`INSERT`, `UPDATE`) |
| `OLD` | baris lama (`UPDATE`, `DELETE`) |
| `TG_OP` | `'INSERT'`, `'UPDATE'`, `'DELETE'`, `'TRUNCATE'` |
| `TG_TABLE_NAME`, `TG_TABLE_SCHEMA` | tabel pemicu |
| `TG_WHEN` | `'BEFORE'` / `'AFTER'` / `'INSTEAD OF'` |
| `TG_ARGV[]` | argumen yang ditulis di `EXECUTE FUNCTION f('arg')` |

Contoh: saat `UPDATE products SET price = 120 WHERE id = 1` (harga lama 100), `OLD.price` berisi `100`, `NEW.price` berisi `120`, dan `TG_OP` berisi `'UPDATE'`.

## Pola-pola trigger

### Log perubahan harga (`AFTER UPDATE` + `WHEN`)

Setiap harga produk berubah, simpan harga lama dan baru ke `price_history`. Dipakai `AFTER`, karena kita hanya mencatat, tidak mengubah datanya.

```sql
CREATE TABLE price_history (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id BIGINT NOT NULL,
    old_price  NUMERIC(12,2),
    new_price  NUMERIC(12,2),
    changed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION log_price_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO price_history (product_id, old_price, new_price)
    VALUES (NEW.id, OLD.price, NEW.price);
    RETURN NULL;   -- AFTER: nilai diabaikan
END;
$$;

CREATE TRIGGER trigger_log_price_change
AFTER UPDATE OF price ON products
FOR EACH ROW
WHEN (OLD.price IS DISTINCT FROM NEW.price)       -- hanya kalau harga benar-benar berubah
EXECUTE FUNCTION log_price_change();
```

`WHEN (OLD.price IS DISTINCT FROM NEW.price)` membuat trigger hanya jalan kalau harganya **benar-benar berubah**. Kalau ada `UPDATE` yang mengisi harga dengan nilai yang sama, tidak dicatat. `IS DISTINCT FROM` dipakai (bukan `<>`) karena tetap benar kalau salah satu nilainya `NULL`.

Kalau `CREATE TRIGGER` dijalankan ulang dengan nama yang sama, muncul error `trigger "..." for relation "products" already exists`. Pakai `CREATE OR REPLACE TRIGGER` (PG 14+) atau `DROP TRIGGER IF EXISTS ... ON products` dulu.

Function-nya sendiri bisa diganti kapan saja dengan `CREATE OR REPLACE FUNCTION`, dan trigger otomatis memakai versi terbaru. Trigger tidak perlu dibuat ulang.

### Audit generik untuk banyak tabel

Satu function untuk mencatat semua perubahan di banyak tabel. Isi baris lama dan baru disimpan sebagai JSONB, jadi function ini tidak perlu tahu kolom apa saja yang ada di setiap tabel.

```sql
CREATE TABLE audit_log (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    table_name TEXT NOT NULL,
    operation  TEXT NOT NULL,
    old_data   JSONB,
    new_data   JSONB,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    changed_by TEXT NOT NULL DEFAULT current_user
);

CREATE OR REPLACE FUNCTION audit_trigger() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO audit_log (table_name, operation, old_data, new_data)
    VALUES (TG_TABLE_NAME, TG_OP,
            CASE WHEN TG_OP <> 'INSERT' THEN to_jsonb(OLD) END,
            CASE WHEN TG_OP <> 'DELETE' THEN to_jsonb(NEW) END);
    RETURN NULL;
END;
$$;

CREATE TRIGGER trg_payments_audit AFTER INSERT OR UPDATE OR DELETE ON payments
FOR EACH ROW EXECUTE FUNCTION audit_trigger();
CREATE TRIGGER trg_merchants_audit AFTER INSERT OR UPDATE OR DELETE ON merchants
FOR EACH ROW EXECUTE FUNCTION audit_trigger();
```

Cara kerjanya: `TG_TABLE_NAME` berisi nama tabel, `TG_OP` berisi jenis operasi. Untuk `INSERT` tidak ada baris lama, jadi `old_data` dibiarkan `NULL`. Untuk `DELETE` tidak ada baris baru, jadi `new_data` dibiarkan `NULL`.

### Status final tidak boleh berubah

Payment yang sudah `success` atau `failed` tidak boleh diubah statusnya lagi. Trigger `BEFORE UPDATE` menolaknya dengan error:

```sql
CREATE OR REPLACE FUNCTION prevent_terminal_status_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.status IN ('success', 'failed') AND NEW.status IS DISTINCT FROM OLD.status THEN
        RAISE EXCEPTION 'Status payment % sudah final (%)', OLD.id, OLD.status;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_payments_terminal BEFORE UPDATE OF status ON payments
FOR EACH ROW EXECUTE FUNCTION prevent_terminal_status_change();
```

### `updated_at` otomatis

Lihat bab 2 (Membuat & Mengubah Tabel): function `set_updated_at()` + trigger `BEFORE UPDATE`.

### Trigger per statement dengan transition table (lanjutan)

`FOR EACH ROW` menjalankan function sekali **per baris**. Kalau satu `UPDATE` mengubah 100.000 baris, function jalan 100.000 kali. Untuk operasi massal seperti itu, `FOR EACH STATEMENT` lebih ringan: function jalan **sekali per perintah**.

Masalahnya, trigger per statement tidak punya `NEW`/`OLD` per baris. Solusinya **transition table**: `REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows` membuat semua baris lama dan baru bisa dibaca seperti tabel biasa.

```sql
CREATE OR REPLACE FUNCTION log_bulk_price_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO price_history (product_id, old_price, new_price)
    SELECT n.id, o.price, n.price
    FROM new_rows n JOIN old_rows o ON o.id = n.id
    WHERE n.price IS DISTINCT FROM o.price;
    RETURN NULL;
END;
$$;

CREATE TRIGGER trg_products_bulk_price
AFTER UPDATE ON products
REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows
FOR EACH STATEMENT EXECUTE FUNCTION log_bulk_price_change();
```

## Trigger dan transaksi

Sama dengan MySQL:

- Trigger berjalan di **transaksi yang sama** dengan perintah yang memicunya.
- Error di trigger **membatalkan** perintah pemicunya juga.
- Trigger function tidak boleh `COMMIT`.

Bedanya: trigger di PostgreSQL **boleh** mengubah tabel yang sama dengan tabel yang memicunya (MySQL melarang ini). Hati-hati dengan rekursi tanpa akhir: misalnya trigger `AFTER UPDATE` di `products` yang menjalankan `UPDATE products`, yang memicu trigger itu lagi, dan seterusnya.

## Mengelola trigger

```sql
\d products                                     -- psql: trigger tampil di bagian bawah
SELECT tgname FROM pg_trigger WHERE tgrelid = 'products'::regclass AND NOT tgisinternal;
ALTER TABLE products DISABLE TRIGGER trigger_log_price_change;   -- matikan sementara (mis. saat import)
ALTER TABLE products ENABLE TRIGGER trigger_log_price_change;
DROP TRIGGER IF EXISTS trigger_log_price_change ON products;      -- wajib sebut tabel
```

- `DISABLE TRIGGER` berguna saat import data besar, supaya trigger tidak jalan untuk setiap baris. Jangan lupa `ENABLE` lagi.
- `DROP TRIGGER` **wajib menyebut tabelnya** (`ON products`), karena di PostgreSQL nama trigger hanya unik per tabel.

## Tugas terjadwal (pengganti `CREATE EVENT`)

**Masalahnya:** ada pekerjaan yang harus jalan rutin, misalnya hapus data test setiap jam 2 pagi, atau refresh laporan setiap 15 menit. Di MySQL ada `CREATE EVENT`. PostgreSQL **tidak punya** fitur ini. Ada dua pilihan:

**1. Extension `pg_cron`** (tersedia di banyak layanan cloud: AWS RDS, Supabase, Azure, Google Cloud SQL):

```sql
CREATE EXTENSION pg_cron;   -- butuh shared_preload_libraries = 'pg_cron' di konfigurasi server

SELECT cron.schedule('cleanup-test-payments', '0 2 * * *', $$
    DELETE FROM payments WHERE reference LIKE 'TEST-%' AND created_at < now() - INTERVAL '7 days'
$$);

-- CONCURRENTLY butuh unique index di materialized view (bab 13)
SELECT cron.schedule('refresh-merchant-summary', '*/15 * * * *',
    'REFRESH MATERIALIZED VIEW CONCURRENTLY mv_merchant_summary');

SELECT * FROM cron.job;
SELECT * FROM cron.job_run_details ORDER BY start_time DESC LIMIT 10;
SELECT cron.unschedule('cleanup-test-payments');
```

Format jadwalnya sama dengan cron Linux: menit, jam, tanggal, bulan, hari dalam minggu.

```text
'0 2 * * *'     → setiap hari jam 02:00
'*/15 * * * *'  → setiap 15 menit
```

`cron.job` berisi daftar jadwal, `cron.job_run_details` berisi riwayat jalannya (berhasil atau gagal).

**2. Scheduler di luar database:** cron Linux / Windows Task Scheduler yang menjalankan `psql -c "..."`, Kubernetes CronJob, atau job scheduler di aplikasi. Kelebihannya: lebih mudah dipantau, dicatat log-nya, dan diberi alert kalau gagal.

Pengaman untuk cleanup di production tetap sama dengan MySQL:

- `WHERE` harus spesifik,
- tes dulu dengan `SELECT COUNT(*)` memakai `WHERE` yang sama,
- hapus bertahap (sedikit demi sedikit), bukan sekaligus,
- kolom yang dipakai di filter punya index,
- catat hasilnya (berapa baris terhapus).

## `LISTEN` / `NOTIFY` (bonus, boleh dilewati dulu)

**Masalahnya:** aplikasi ingin tahu begitu status payment berubah. Cara biasa adalah polling, yaitu bertanya ke database setiap beberapa detik "ada yang berubah?". Itu boros.

Dengan `NOTIFY`, database yang **memberi tahu** aplikasi. Trigger mengirim pesan ke sebuah "saluran" (channel), dan aplikasi yang sedang `LISTEN` ke saluran itu langsung menerimanya:

```sql
-- di trigger function
PERFORM pg_notify('payment_status', json_build_object('id', NEW.id, 'status', NEW.status)::text);

-- di aplikasi / psql
LISTEN payment_status;
```

Batasannya:

- Notifikasi baru terkirim saat transaksi **di-commit**. Kalau transaksinya di-rollback, notifikasi tidak terkirim.
- Notifikasi **hilang** kalau saat itu tidak ada yang sedang `LISTEN`. Tidak ada yang menyimpannya.

Jadi untuk antrian yang tidak boleh hilang, tetap simpan datanya ke tabel. `NOTIFY` cukup dipakai sebagai "colekan" bahwa ada data baru.
