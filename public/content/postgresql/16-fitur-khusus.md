Bab ini mengumpulkan fitur yang **hanya ada di PostgreSQL**, yaitu fitur yang tidak punya padanan di catatan MySQL. Materi yang juga ada di MySQL (select, join, index biasa, transaksi, dan lain-lain) tetap di bab 1–15, lengkap dengan perbedaan cara tulisnya. Jadi kalau sudah paham MySQL, bab 1–15 akan terasa familiar, dan bab ini berisi hal-hal yang benar-benar baru.

Setiap bagian berdiri sendiri, jadi boleh dibaca acak. Di bawah setiap judul ada keterangan bab mana yang berkaitan.

Isi bab ini:

- **Tipe data dan setup:** tipe khas PostgreSQL, extension, sequence, DDL di dalam transaksi
- **Menulis data:** `RETURNING`, `MERGE`
- **Query:** `DISTINCT ON`, `date_trunc`
- **Constraint dan index:** `NOT VALID`, `EXCLUDE`, `CREATE INDEX CONCURRENTLY`, partial/expression/covering index, jenis-jenis index, trigram
- **Join dan array:** `FULL OUTER JOIN`, `LATERAL`, tipe array, array sebagai pengganti tabel penghubung
- **CTE dan deret:** `MATERIALIZED`, writable CTE, `generate_series`, `ARRAY(...)` dan `VALUES`
- **Window function:** `FILTER` di window
- **Lock:** advisory lock
- **View, function, dan trigger:** materialized view, volatility, function yang mengembalikan tabel, transition table, `LISTEN`/`NOTIFY`
- **Keamanan dan perawatan:** Row Level Security, statistik dan `VACUUM`

## Tipe khas PostgreSQL

*Berkaitan dengan bab 1, Pengantar, Schema & Tipe Data.*

Tipe-tipe ini tidak ada di MySQL, atau ada tapi cara kerjanya beda.

| Tipe | Contoh | Catatan |
| --- | --- | --- |
| `BOOLEAN` | `true`, `false` | boolean sungguhan. Di MySQL, `BOOLEAN` sebenarnya angka 0/1 |
| `UUID` | `gen_random_uuid()` | ID acak 128 bit. Fungsi pembuatnya sudah bawaan sejak PG 13 |
| `JSONB` / `JSON` | `'{"a":1}'` | dibahas di bab 11 |
| array | `TEXT[]`, `INTEGER[]` | satu kolom berisi daftar nilai. Ditulis `'{promo,new}'` atau `ARRAY['promo','new']` |
| `ENUM` | `CREATE TYPE order_status AS ENUM ('PENDING','PAID')` | tipenya dibuat dulu, baru dipakai di kolom |
| `INET`, `CIDR` | `'192.168.1.10'` | alamat IP |
| `TSVECTOR` | `to_tsvector('indonesian', nama)` | untuk fulltext search, dibahas di bab 7 |
| `BYTEA` | | data biner (file, gambar, dll.) |

Contoh pemakaian dari tabel di atas:

```sql
CREATE TABLE users (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),  -- ID acak
    is_active  BOOLEAN NOT NULL DEFAULT true,   -- true / false sungguhan
    settings   JSONB NOT NULL DEFAULT '{}',     -- data JSON, bisa di-index
    raw_signup JSON,                            -- JSON disimpan apa adanya
    tags       TEXT[] NOT NULL DEFAULT '{}',    -- daftar label
    last_ip    INET,                            -- satu alamat IP
    office_net CIDR,                            -- satu jaringan IP
    search     TSVECTOR,                        -- untuk fulltext search
    avatar     BYTEA                            -- file gambar profil
);
-- isi beberapa kolom di atas
INSERT INTO users (tags, last_ip, office_net, settings)
VALUES (ARRAY['promo','new'], '192.168.1.10', '10.0.0.0/24', '{"a":1}');
```

### ENUM: cara kerjanya beda dari MySQL

- **Di MySQL**, daftar nilai ENUM ditulis langsung di kolom: `status ENUM('pending','success')`.
- **Di PostgreSQL**, ENUM adalah **tipe tersendiri**. Buat tipenya dulu dengan `CREATE TYPE`, lalu pakai nama tipe itu di kolom.

```sql
-- ENUM di PostgreSQL adalah tipe tersendiri
-- buat tipe ENUM berisi 4 status yang boleh dipakai
CREATE TYPE payment_status AS ENUM ('pending', 'success', 'failed', 'refunded');
-- kolom status memakai tipe itu, default-nya 'pending'
CREATE TABLE payments (status payment_status NOT NULL DEFAULT 'pending');
ALTER TYPE payment_status ADD VALUE 'processing';  -- tambah nilai baru ke ENUM
```

**Jebakan:** nilai `ENUM` tidak bisa dihapus tanpa membuat ulang tipenya. Mengganti nama nilai masih bisa, dengan `ALTER TYPE ... RENAME VALUE`. Karena itu banyak tim memilih `TEXT` + `CHECK (status IN (...))` daripada `ENUM`. Dengan cara itu, menambah atau menghapus nilai cukup dengan mengubah `CHECK`-nya.

## Extension

*Berkaitan dengan bab 1, Pengantar, Schema & Tipe Data.*

**Extension** adalah fitur tambahan yang bisa dipasang ke PostgreSQL, mirip plugin. Extension dipasang **per database**, jadi kalau punya dua database, pasang di masing-masing.

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;             -- index untuk LIKE '%kata%'
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;  -- statistik query (butuh setting server)
CREATE EXTENSION IF NOT EXISTS citext;              -- tipe teks tidak peka huruf besar-kecil
SELECT * FROM pg_extension;                         -- lihat extension yang sudah terpasang
```

- `pg_trgm`: membuat index yang bisa mempercepat pencarian `LIKE '%kata%'`.
- `pg_stat_statements`: mencatat statistik query (query mana yang paling lambat, paling sering, dll.). Butuh setting tambahan di server.
- `citext`: tipe teks yang tidak peka huruf besar-kecil, jadi `'Mouse'` dan `'mouse'` dianggap sama.
- `SELECT * FROM pg_extension;`: melihat extension apa saja yang sudah terpasang.

## Sequence: mesin penghasil nomor urut

*Berkaitan dengan bab 2, Membuat & Mengubah Tabel.*

Di balik layar, identity dan `SERIAL` sama-sama memakai **sequence**. Sequence adalah objek terpisah yang tugasnya memberi angka urut, seperti mesin nomor antrian di bank: setiap kali diminta, keluar nomor berikutnya.

Sequence juga bisa dibuat sendiri, misalnya untuk nomor invoice yang dimulai dari 1000:

```sql
CREATE SEQUENCE invoice_number_seq START 1000;  -- buat sequence yang mulai dari 1000
SELECT nextval('invoice_number_seq');   -- ambil nomor berikutnya: 1000, 1001, ...
SELECT currval('invoice_number_seq');   -- lihat nomor terakhir di session ini
SELECT setval('invoice_number_seq', 5000);  -- paksa sequence lompat ke 5000

-- cari nama sequence yang dipakai kolom products.id
SELECT pg_get_serial_sequence('products', 'id');
```

- `nextval`: ambil nomor berikutnya.
- `currval`: lihat nomor terakhir yang diambil **di session (koneksi) ini**.
- `setval`: paksa sequence lompat ke angka tertentu.
- `pg_get_serial_sequence`: cari nama sequence yang dipakai oleh suatu kolom.

**Mendapatkan id yang baru dibuat:** cara terbaik adalah `INSERT ... RETURNING id` (dibahas di bagian `RETURNING` di bab ini), bukan `currval`. Kalau ingin padanan langsung `LAST_INSERT_ID()` di MySQL, pakai `lastval()`.

> **Jebakan:** kalau data di-insert manual dengan id tertentu (misalnya hasil import), sequence **tidak ikut maju**. Contohnya, data import punya id 1 sampai 500, tapi sequence masih di angka 1. Insert berikutnya mendapat id 1 lagi dan error *duplicate key*. Perbaiki dengan menyamakan sequence ke id terbesar: `SELECT setval(pg_get_serial_sequence('products','id'), (SELECT MAX(id) FROM products));`.

## DDL di dalam transaksi

*Berkaitan dengan bab 2, Membuat & Mengubah Tabel.*

Ini salah satu kelebihan besar PostgreSQL dibanding MySQL.

- **Di MySQL**, perintah seperti `ALTER TABLE` langsung permanen, meskipun ada di dalam transaction. Tidak bisa dibatalkan.
- **Di PostgreSQL**, hampir semua DDL **bisa di-rollback**.

```sql
BEGIN;                                               -- mulai transaction
ALTER TABLE products ADD COLUMN sku TEXT;            -- tambah kolom sku
UPDATE products SET sku = 'SKU-' || id;              -- isi sku dari id, misalnya SKU-1
ALTER TABLE products ALTER COLUMN sku SET NOT NULL;  -- jadikan sku wajib diisi
-- ada yang salah?
ROLLBACK;   -- batalkan semua: kolom sku tidak pernah ada
```

Setelah `ROLLBACK`, semuanya kembali seperti semula, seolah kolom `sku` tidak pernah dibuat.

Kenapa ini penting? Karena membuat **migration** (script perubahan struktur database) jauh lebih aman. Kalau langkah ke-3 gagal, langkah 1 dan 2 ikut batal. Database tidak tertinggal dalam keadaan setengah jadi.

**Pengecualian:** `CREATE DATABASE`, `DROP DATABASE`, `CREATE INDEX CONCURRENTLY`, dan `VACUUM` tidak boleh dijalankan di dalam transaction.

## `RETURNING`: dapatkan hasilnya langsung

*Berkaitan dengan bab 3, Insert, Update, Delete & Upsert.*

Masalah yang diselesaikan: setelah insert, kita sering butuh id yang baru dibuat. Setelah update, kita ingin tahu nilai barunya.

- **Di MySQL**, harus menjalankan query kedua: `SELECT LAST_INSERT_ID()` untuk id baru, atau `SELECT` lagi untuk melihat hasil update.
- **Di PostgreSQL**, cukup tambahkan `RETURNING` di akhir query. Hasilnya langsung dikembalikan, seperti hasil `SELECT`.

```sql
-- tambah produk dan langsung dapat id serta created_at-nya
INSERT INTO products (name, price, stock)
VALUES ('Mouse Wireless', 150000, 20)
RETURNING id, created_at;

-- kurangi stok 2 dan langsung lihat stok barunya
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2  -- hanya kalau stok masih cukup
RETURNING id, stock;

-- hapus session kedaluwarsa dan dapat user_id-nya
DELETE FROM sessions WHERE expires_at < now()
RETURNING user_id;
```

Tiga contoh di atas:

1. **Insert**: dapat `id` dan `created_at` yang dibuat otomatis oleh database.
2. **Update**: dapat `stock` setelah dikurangi. Kalau stoknya kurang dari 2, tidak ada baris yang berubah, jadi hasilnya kosong.
3. **Delete**: dapat `user_id` dari session yang dihapus.

`RETURNING *` mengembalikan semua kolom.

## `MERGE` (PostgreSQL 15+)

*Berkaitan dengan bab 3, Insert, Update, Delete & Upsert.*

`MERGE` adalah perintah standar SQL untuk **menyinkronkan** satu tabel dengan tabel sumber. Contohnya: data produk dari supplier dimasukkan dulu ke tabel `staging_products`, lalu disamakan ke tabel `products`.

```sql
-- samakan products dengan isi staging_products
MERGE INTO products p
USING staging_products s ON p.sku = s.sku  -- cocokkan baris lewat sku
WHEN MATCHED AND s.deleted THEN DELETE  -- sudah ada tapi ditandai deleted: hapus
WHEN MATCHED THEN UPDATE SET price = s.price, stock = s.stock  -- sudah ada: update harga dan stok
-- belum ada: insert produk baru
WHEN NOT MATCHED THEN INSERT (sku, name, price, stock) VALUES (s.sku, s.name, s.price, s.stock);
```

Cara bacanya, untuk setiap baris di `staging_products`:

- kalau `sku`-nya ada di `products` dan ditandai `deleted`: hapus
- kalau `sku`-nya ada: update harga dan stok
- kalau `sku`-nya belum ada: insert baru

**Kapan pakai yang mana:** untuk upsert satu baris dari aplikasi, `ON CONFLICT` tetap lebih sederhana. `ON CONFLICT` juga aman kalau ada beberapa insert bersamaan untuk data yang sama.

## `DISTINCT ON`: satu baris per kelompok

*Berkaitan dengan bab 4, Select, ILIKE & Limit.*

Masalah yang sering muncul: "ambil payment **terakhir** dari setiap customer" atau "ambil produk **termahal** di setiap kategori". Jawabannya bukan satu angka (seperti `MAX`), tapi **satu baris utuh** per kelompok. `DISTINCT ON` adalah fitur khas PostgreSQL untuk ini.

**Analoginya:** murid dari beberapa kelas disuruh berbaris, **satu barisan per kelas**. Di dalam barisan, yang paling tinggi berdiri paling depan. Lalu guru mengambil **orang paling depan** dari setiap barisan. Hasilnya: satu murid per kelas, yaitu yang tertinggi.

- "Satu barisan per kelas" = `DISTINCT ON (kelas)`.
- "Yang tertinggi paling depan" = `ORDER BY kelas, tinggi DESC`.
- "Ambil yang paling depan" = yang dilakukan `DISTINCT ON`.

**Data:**

`payments`

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | 2026-03-01 09:00 |
| 2 | 2 | 30000 | 2026-03-01 10:00 |
| 3 | 1 | 30000 | 2026-03-03 08:00 |
| 4 | 2 | 50000 | 2026-03-03 11:00 |
| 5 | 1 | 30000 | 2026-03-04 15:00 |
| 6 | 2 | 20000 | 2026-03-04 16:00 |

```sql
-- payment terakhir setiap customer
SELECT DISTINCT ON (customer_id) customer_id, id, amount, created_at  -- satu baris per customer
FROM payments
ORDER BY customer_id, created_at DESC;  -- terbaru di atas, jadi itu yang diambil
```

**Cara kerjanya**, dua langkah:

1. **Urutkan** sesuai `ORDER BY`: kelompokkan per `customer_id`, lalu di dalam setiap customer, payment terbaru di atas.
2. **Ambil baris pertama** dari setiap `customer_id`, buang sisanya.

Setelah langkah 1, datanya terlihat seperti ini. Yang dicentang adalah yang diambil di langkah 2:

| customer_id | id | amount | created_at | diambil? |
| --- | --- | --- | --- | --- |
| 1 | 5 | 30000 | 2026-03-04 15:00 | ✅ |
| 1 | 3 | 30000 | 2026-03-03 08:00 | |
| 1 | 1 | 50000 | 2026-03-01 09:00 | |
| 2 | 6 | 20000 | 2026-03-04 16:00 | ✅ |
| 2 | 4 | 50000 | 2026-03-03 11:00 | |
| 2 | 2 | 30000 | 2026-03-01 10:00 | |

**Hasil:** dua baris yang dicentang, yaitu customer 1 → payment id 5 (30000) dan customer 2 → payment id 6 (20000).

**`ORDER BY` menentukan baris mana yang diambil.** Kalau diganti `ORDER BY customer_id, amount DESC`, yang paling depan adalah payment **terbesar**, jadi hasilnya customer 1 → id 1 (50000) dan customer 2 → id 4 (50000).

Contoh lain dengan pola yang sama:

```sql
-- produk termahal di setiap kategori
SELECT DISTINCT ON (category) category, name, price  -- satu baris per kategori
FROM products
ORDER BY category, price DESC;  -- termahal di atas, jadi itu yang diambil
```

**Bedanya dengan `DISTINCT` biasa:** `DISTINCT` membuang baris yang **sama persis di semua kolom**. `SELECT DISTINCT customer_id FROM payments` memang memberi 1 dan 2, tapi tidak bisa ikut menampilkan `id`, `amount`, dan `created_at` dari payment terakhirnya. Kalau kolom itu ditambahkan, `DISTINCT` malah mengembalikan keenam baris, karena tidak ada dua baris yang sama persis.

**Aturan dan jebakan:**

- **Kolom di `DISTINCT ON (...)` harus menjadi kolom pertama di `ORDER BY`.** Kalau tidak, PostgreSQL menolak dengan error `SELECT DISTINCT ON expressions must match initial ORDER BY expressions`.
- **Selalu tulis kolom pengurut setelahnya** (`created_at DESC`, `price DESC`). Tanpa itu, baris yang diambil dari setiap kelompok tidak bisa ditebak.
- **Kalau bisa seri**, tambahkan kolom penentu, misalnya `ORDER BY customer_id, created_at DESC, id DESC`, supaya hasilnya selalu sama.
- **Hanya satu baris per kelompok.** Untuk "3 payment terakhir per customer", pakai `ROW_NUMBER()` (bab Window Function) atau `LATERAL ... LIMIT 3` (bagian `LATERAL` di bab ini).

Di MySQL, `DISTINCT ON` tidak ada. Kasus ini ditulis dengan `ROW_NUMBER()` + subquery, jadi jauh lebih panjang. Contoh lengkap dengan solusi MySQL, PostgreSQL, dan GORM ada di [Tips & Trik SQL](#tips-sql--ranking-top-n), trik 11.

## `date_trunc` dari nol

*Berkaitan dengan bab 5, Fungsi Bawaan, Cast & CASE.*

Bayangkan kamu punya banyak struk belanja dan ingin menyimpannya **per bulan**. Kamu siapkan satu amplop untuk setiap bulan, lalu setiap amplop diberi label tanggal **awal bulannya**. Struk tanggal 17 Maret masuk ke amplop "1 Maret", struk tanggal 31 Maret juga masuk ke amplop "1 Maret".

`date_trunc` adalah tukang yang memberi label amplop itu. Dia **memotong** bagian waktu yang lebih kecil dari satuan yang kamu pilih, lalu mengisinya dengan nilai paling awal.

Cara tulisnya:

```sql
date_trunc('satuan', kolom_tanggal)
```

Satuan ditulis sebagai teks (pakai tanda kutip). Ini hasil untuk satu waktu yang sama, `2026-03-17 14:22:45` (hari Selasa), dengan satuan yang berbeda-beda:

| satuan | hasil `date_trunc` | artinya |
| --- | --- | --- |
| `'year'` | 2026-01-01 00:00:00 | awal tahun |
| `'quarter'` | 2026-01-01 00:00:00 | awal kuartal (Q1 = Jan–Mar) |
| `'month'` | 2026-03-01 00:00:00 | awal bulan |
| `'week'` | 2026-03-16 00:00:00 | hari Senin di minggu itu |
| `'day'` | 2026-03-17 00:00:00 | awal hari (jam 00:00) |
| `'hour'` | 2026-03-17 14:00:00 | awal jam |
| `'minute'` | 2026-03-17 14:22:00 | awal menit |

Polanya: semua bagian **di sebelah kanan** satuan yang dipilih di-nol-kan (bulan dan tanggal jadi 01, jam/menit/detik jadi 00).

**Kenapa ini berguna?** Karena setelah dipotong, semua waktu di bulan yang sama punya nilai yang **sama persis**, jadi bisa dikelompokkan dengan `GROUP BY`.

**Data:**

`payments`

| id | amount | created_at |
| --- | --- | --- |
| 1 | 50000 | 2026-02-10 09:00 |
| 2 | 30000 | 2026-02-25 18:30 |
| 3 | 20000 | 2026-03-01 08:15 |
| 4 | 40000 | 2026-03-17 14:22 |
| 5 | 10000 | 2026-03-31 23:59 |

```sql
-- total payment per bulan
SELECT date_trunc('month', created_at) AS bulan, SUM(amount) AS total
FROM payments
GROUP BY 1      -- 1 = kolom pertama di SELECT (bulan)
ORDER BY 1;
```

Langkah 1, setiap `created_at` dipotong ke awal bulan (diberi label amplop):

| id | created_at | `date_trunc('month', created_at)` |
| --- | --- | --- |
| 1 | 2026-02-10 09:00 | 2026-02-01 00:00 |
| 2 | 2026-02-25 18:30 | 2026-02-01 00:00 |
| 3 | 2026-03-01 08:15 | 2026-03-01 00:00 |
| 4 | 2026-03-17 14:22 | 2026-03-01 00:00 |
| 5 | 2026-03-31 23:59 | 2026-03-01 00:00 |

Langkah 2, baris dengan label yang sama dijumlahkan.

**Hasil:**

| bulan | total |
| --- | --- |
| 2026-02-01 00:00:00 | 80000 |
| 2026-03-01 00:00:00 | 70000 |

Kalau `'month'` diganti `'day'`, setiap tanggal jadi kelompok sendiri. Kalau diganti `'week'`, kelompoknya per minggu (Senin sampai Minggu).

**Supaya tampilannya rapi:** hasil `date_trunc` masih berupa timestamp lengkap dengan jam `00:00:00`. Untuk menampilkan tanggalnya saja, tambahkan `::date` (`date_trunc('month', created_at)::date` → `2026-03-01`). Untuk teks seperti `2026-03`, bungkus dengan `to_char(..., 'YYYY-MM')`.

**Hal yang perlu diingat:**

1. **Kelompokkan pakai `date_trunc`, bukan `to_char`.** Hasil `date_trunc` adalah waktu, jadi urutannya pasti benar. Hasil `to_char(created_at, 'Mon YYYY')` adalah teks, jadi diurutkan seperti kamus dan `Apr 2026` muncul sebelum `Mar 2026`.
2. **Jangan pakai `date_trunc` di `WHERE` untuk memfilter.** `WHERE date_trunc('month', created_at) = '2026-03-01'` membuat index di `created_at` tidak terpakai. Tulis rentangnya langsung: `WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'`.
3. **Bulan yang tidak punya data tidak akan muncul.** Kalau bulan kosong tetap harus tampil dengan 0, gabungkan dengan `generate_series` (lihat [Tips & Trik SQL](#tips-sql--laporan-tanggal), trik 19).
4. **Kolom `timestamptz` dipotong sesuai zona waktu sesi.** "Awal hari" di Jakarta berbeda dengan "awal hari" di UTC. Kalau perlu zona tertentu, tulis zonanya sebagai argumen ketiga: `date_trunc('day', created_at, 'Asia/Jakarta')`.

MySQL tidak punya `date_trunc`. Padanannya `DATE_FORMAT(created_at, '%Y-%m-01')` untuk awal bulan, atau `DATE(created_at)` untuk awal hari. Contoh total per bulan dengan solusi MySQL, PostgreSQL, dan GORM ada di [Tips & Trik SQL](#tips-sql--laporan-tanggal), trik 18.

## Menambah constraint di tabel besar tanpa mengunci lama (lanjutan)

*Berkaitan dengan bab 7, Constraint, Index & Fulltext.*

Masalahnya: menambah FK ke tabel berisi jutaan baris membuat database mengecek semua data lama. Selama pengecekan itu, tabel terkunci dan aplikasi tidak bisa menulis. Solusinya, pisahkan jadi dua langkah:

```sql
ALTER TABLE orders ADD CONSTRAINT fk_orders_users
    FOREIGN KEY (user_id) REFERENCES users (id) NOT VALID;     -- cepat, hanya berlaku untuk data baru
ALTER TABLE orders VALIDATE CONSTRAINT fk_orders_users;        -- cek data lama tanpa memblokir tulis
```

1. `NOT VALID`: constraint langsung aktif untuk data baru, tapi data lama belum dicek. Langkah ini cepat.
2. `VALIDATE CONSTRAINT`: cek data lama. Selama proses ini, aplikasi tetap bisa menulis ke tabel.

## `EXCLUDE`: tidak boleh tumpang tindih (lanjutan)

*Berkaitan dengan bab 7, Constraint, Index & Fulltext.*

`UNIQUE` hanya bisa menolak nilai yang **sama persis**. Tapi ada kasus seperti booking ruangan: ruang A jam 09–11 dan ruang A jam 10–12 tidak sama persis, tapi **bertabrakan**. `EXCLUDE` bisa menolak hal seperti ini:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;   -- supaya kolom biasa (room_id) bisa ikut di index GiST

-- tabel booking ruangan yang menolak jadwal bertabrakan
CREATE TABLE room_bookings (
    room_id INT NOT NULL,
    during  TSTZRANGE NOT NULL,   -- rentang waktu booking, mis. 09:00 sampai 11:00
    EXCLUDE USING gist (room_id WITH =, during WITH &&)   -- ruangan sama + waktu bertabrakan = ditolak
);
```

Cara bacanya: tolak baris baru kalau `room_id`-nya sama (`=`) **dan** rentang waktunya bertabrakan (`&&`). `TSTZRANGE` adalah tipe "rentang waktu", misalnya dari jam 09:00 sampai 11:00. Extension `btree_gist` diperlukan supaya kolom biasa seperti `room_id` bisa ikut dipakai di index GiST.

## `CREATE INDEX CONCURRENTLY`

*Berkaitan dengan bab 7, Constraint, Index & Fulltext.*

Masalahnya: `CREATE INDEX` biasa **memblokir** `INSERT`/`UPDATE`/`DELETE` ke tabel itu sampai index selesai dibuat. Di tabel besar, ini bisa berarti aplikasi tidak bisa menyimpan data selama beberapa menit. Di production, pakai `CONCURRENTLY`:

```sql
-- buat index tanpa memblokir INSERT/UPDATE/DELETE ke tabel
CREATE INDEX CONCURRENTLY idx_payments_created_at ON payments (created_at);
DROP INDEX CONCURRENTLY idx_payments_created_at;   -- hapus index tanpa memblokir tulis
```

- **Kelebihannya:** tabel tetap bisa ditulis selama index dibuat.
- **Kekurangannya:** prosesnya lebih lambat.
- **Tidak boleh** dijalankan di dalam transaction.
- **Jebakan:** kalau gagal di tengah jalan, index tertinggal dengan status `INVALID`. Index itu harus di-drop lalu dibuat ulang.

## Index khusus PostgreSQL

*Berkaitan dengan bab 7, Constraint, Index & Fulltext.*

Jenis-jenis index berikut tidak ada (atau terbatas) di MySQL.

### Partial index: hanya sebagian baris

**Partial index** hanya berisi baris yang memenuhi syarat `WHERE`. Index jadi lebih kecil dan lebih cepat.

```sql
-- index hanya untuk payment pending (kecil dan cepat)
CREATE INDEX idx_payments_pending ON payments (created_at) WHERE status = 'pending';

-- unik hanya di antara baris yang belum dihapus (soft delete)
CREATE UNIQUE INDEX uq_users_email_active ON users (email) WHERE deleted_at IS NULL;
```

- **Contoh 1:** dari jutaan payment, mungkin hanya ratusan yang `pending`. Index ini hanya berisi yang pending, jadi kecil dan cepat untuk query "ambil payment pending yang paling lama".
- **Contoh 2 (soft delete):** user yang dihapus tidak benar-benar dihapus, hanya diberi tanggal di `deleted_at`. Dengan index ini, email harus unik **di antara user yang masih aktif** saja. User yang sudah dihapus boleh punya email yang sama dengan user baru.

### Expression index

**Expression index** adalah index untuk hasil sebuah rumus, bukan kolom mentah. Contohnya index untuk `lower(email)`:

```sql
-- index hasil lower(email), untuk cari email tanpa beda huruf besar
CREATE INDEX idx_users_email_lower ON users (lower(email));
SELECT * FROM users WHERE lower(email) = 'budi@gmail.com';   -- memakai index

-- index tanggal (zona Jakarta) untuk cari payment per tanggal
CREATE INDEX idx_payments_created_date ON payments (((created_at AT TIME ZONE 'Asia/Jakarta')::date));  -- ekspresi dibungkus kurung. created_at::date saja ditolak untuk TIMESTAMPTZ (hasilnya bergantung zona waktu, tidak IMMUTABLE)
```

**Aturan:** rumus di query harus **sama persis** dengan rumus di index. Index `lower(email)` tidak dipakai kalau query-nya `WHERE email = ...`.

Tentang contoh kedua (tanggal dari `created_at`):

- Rumusnya harus dibungkus kurung tambahan.
- `created_at::date` saja **ditolak** untuk kolom `TIMESTAMPTZ`. Alasannya, tanggalnya bergantung zona waktu. Jam 23:00 di Jakarta sudah tanggal berikutnya di Tokyo. Index hanya menerima rumus yang hasilnya selalu sama (istilahnya `IMMUTABLE`). Karena itu zona waktunya ditulis jelas dengan `AT TIME ZONE 'Asia/Jakarta'`.

### Covering index: `INCLUDE`

Biasanya, setelah menemukan baris lewat index, database masih harus membaca tabel untuk mengambil kolom lainnya. **Covering index** menitipkan kolom tambahan di dalam index, supaya query bisa dijawab dari index saja.

```sql
-- index user_id yang ikut menyimpan status dan total_amount
CREATE INDEX idx_orders_user ON orders (user_id) INCLUDE (status, total_amount);
SELECT status, total_amount FROM orders WHERE user_id = 5;   -- Index Only Scan: umumnya tidak perlu membaca tabel (kecuali halaman yang belum ditandai all-visible oleh vacuum)
```

Di contoh ini, `status` dan `total_amount` ikut disimpan di index. Query yang hanya butuh kolom itu bisa memakai **Index Only Scan**, yaitu umumnya tidak perlu membaca tabel sama sekali. Pengecualiannya adalah halaman data yang belum ditandai "all-visible" oleh vacuum (proses pembersihan rutin di PostgreSQL).

### Jenis index

Saat membuat index, kita bisa memilih jenisnya dengan `USING ...`. Kalau tidak disebut, yang dipakai B-Tree.

| Jenis | Cocok untuk | Contoh |
| --- | --- | --- |
| **B-Tree** (default) | `=`, `<`, `>`, `BETWEEN`, `ORDER BY`, `LIKE 'abc%'` (dengan collation `C` atau opclass `text_pattern_ops`) | hampir semua kolom biasa |
| **GIN** | nilai yang "berisi banyak elemen": `JSONB`, array, `tsvector`, trigram | `USING gin (metadata)` |
| **GiST** | data geometri, rentang (range), `EXCLUDE`, mencari yang terdekat (nearest-neighbour) | PostGIS, `tstzrange` |
| **BRIN** | tabel sangat besar yang datanya urut secara alami (log, waktu insert) | `USING brin (created_at)`, ukurannya sangat kecil |
| **Hash** | hanya `=` | jarang dibutuhkan, B-Tree biasanya cukup |

**Gampangnya:** pakai B-Tree untuk kolom biasa. Pakai GIN untuk JSONB, array, dan pencarian teks.

## `LIKE '%kata%'` cepat dengan trigram

*Berkaitan dengan bab 7, Constraint, Index & Fulltext.*

`LIKE '%ayam%'` (ada `%` di depan) biasanya tidak bisa memakai index biasa, jadi lambat di tabel besar. Extension `pg_trgm` menyelesaikan ini. **Trigram** artinya teks dipecah jadi potongan 3 huruf, misalnya "ayam" menjadi "aya" dan "yam". Index menyimpan potongan-potongan itu, sehingga pencarian sebagian kata bisa cepat.

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;   -- aktifkan fitur trigram
-- index trigram supaya LIKE '%...%' di nama produk cepat
CREATE INDEX idx_products_name_trgm ON products USING gin (name gin_trgm_ops);

SELECT * FROM products WHERE name ILIKE '%ayam%';                 -- cari nama berisi 'ayam', pakai index
SELECT name, similarity(name, 'ayem goreng') FROM products
WHERE name % 'ayem goreng' ORDER BY 2 DESC;                       -- pencarian yang toleran typo
```

- Query pertama: `ILIKE '%ayam%'` sekarang memakai index.
- Query kedua: pencarian yang **toleran typo**. User mengetik "ayem goreng", tetap menemukan "Ayam Goreng". `%` di sini adalah operator "mirip", dan `similarity` memberi skor seberapa mirip.

**Kapan pakai yang mana:**

| Kebutuhan | Pakai |
| --- | --- |
| cari sebagian nama atau kode produk (`'%ayam%'`), toleran typo | trigram (`pg_trgm`) |
| cari kata di dalam teks panjang (deskripsi, artikel) | fulltext search |

## `FULL OUTER JOIN`

*Berkaitan dengan bab 8, Relasi & Join.*

`FULL OUTER JOIN` menampilkan semua baris dari **kedua** tabel. Kalau sebuah baris tidak punya pasangan, kolom dari tabel satunya diisi NULL.

- **Di MySQL**, fitur ini tidak ada. Hasil yang sama harus dibuat dengan `LEFT JOIN UNION RIGHT JOIN`.
- **Di PostgreSQL**, tinggal tulis `FULL OUTER JOIN`.

Contoh nyata: membandingkan stok di sistem dengan hasil stock opname (hitung fisik di gudang). Ada produk yang hanya ada di sistem, ada yang hanya ditemukan saat opname, dan ada yang ada di keduanya tapi jumlahnya beda.

```sql
-- bandingkan stok sistem dengan hasil stock opname
SELECT COALESCE(s.product_id, o.product_id) AS product_id,
       s.stock AS stok_sistem,
       o.counted AS stok_fisik
FROM system_stock s
FULL OUTER JOIN opname o ON o.product_id = s.product_id   -- ambil produk dari kedua sisi, ada pasangan atau tidak
WHERE s.stock IS DISTINCT FROM o.counted;   -- hanya yang selisih (termasuk yang hanya ada di satu sisi)
```

- `COALESCE(s.product_id, o.product_id)`: ambil id produk dari sisi mana pun yang tidak NULL.
- `WHERE s.stock IS DISTINCT FROM o.counted`: tampilkan hanya yang selisih. Ini juga menangkap produk yang hanya ada di satu sisi, karena NULL dibanding angka dianggap "berbeda" (kalau pakai `<>` biasa, baris itu malah terlewat).

## `LATERAL`: subquery per baris

*Berkaitan dengan bab 8, Relasi & Join.*

Masalah yang sering muncul: "ambil 3 payment terbesar untuk **setiap** merchant". `GROUP BY` tidak bisa melakukan ini, karena `GROUP BY` hanya memberi satu baris per kelompok.

`LATERAL` menyelesaikannya. Biasanya subquery di `FROM` tidak boleh memakai kolom dari tabel lain di query yang sama. Dengan `LATERAL`, subquery boleh memakai kolom dari tabel di sebelah kirinya. Cara kerjanya seperti loop: "untuk setiap merchant, jalankan query ini".

```sql
-- 3 payment terbesar untuk SETIAP merchant
SELECT m.name, top.reference, top.amount
FROM merchants m
CROSS JOIN LATERAL (   -- jalankan subquery ini untuk setiap merchant
    SELECT p.reference, p.amount
    FROM payments p
    WHERE p.merchant_id = m.id   -- pakai merchant dari baris luar
    ORDER BY p.amount DESC
    LIMIT 3   -- ambil 3 teratas saja
) AS top;

-- LEFT JOIN LATERAL ... ON true: merchant tanpa payment tetap tampil
SELECT m.name, last_p.created_at AS last_payment
FROM merchants m
LEFT JOIN LATERAL (   -- ambil waktu payment terakhir tiap merchant
    SELECT created_at FROM payments p
    WHERE p.merchant_id = m.id
    ORDER BY created_at DESC LIMIT 1
) last_p ON true;   -- tanpa syarat join tambahan
```

Cara baca contoh pertama:

1. Ambil setiap merchant `m`.
2. Untuk merchant itu, jalankan subquery: payment milik `m.id`, urut dari terbesar, ambil 3.
3. Gabungkan hasilnya.

```anim
{
  "title": "LATERAL: subquery dijalankan untuk setiap merchant",
  "layout": "flow",
  "nodes": [
    {"id": "m", "label": "`merchants m`"},
    {"id": "sub", "label": "subquery `LATERAL`", "sub": "`LIMIT 3`"},
    {"id": "r", "label": "hasil"}
  ],
  "edges": [
    {"from": "m", "to": "sub", "label": "`m.id`"},
    {"from": "sub", "to": "r", "label": "3 teratas"}
  ],
  "steps": [
    {"nodes": ["m"], "text": "Ambil setiap merchant `m`."},
    {"nodes": ["sub"], "edges": ["m>sub"], "token": {"edge": "m>sub", "label": "m.id"}, "text": "Untuk merchant itu, jalankan subquery; subquery boleh memakai `m.id` dari tabel di sebelah kirinya."},
    {"nodes": ["sub"], "text": "Subquery mengambil payment milik `m.id`, urut dari terbesar, lalu ambil 3."},
    {"nodes": ["r"], "edges": ["sub>r"], "token": {"edge": "sub>r", "label": "3 baris"}, "text": "Hasilnya digabungkan dengan merchant itu."},
    {"edges": ["m>sub"], "token": {"edge": "m>sub", "label": "merchant berikut"}, "text": "Lalu ulangi untuk merchant berikutnya, seperti loop."},
    {"nodes": ["r"], "text": "`CROSS JOIN LATERAL`: merchant tanpa payment tidak muncul; `LEFT JOIN LATERAL ... ON true`: tetap muncul dengan NULL."}
  ]
}
```

Dua versi:

- **`CROSS JOIN LATERAL`**: merchant yang tidak punya payment **tidak muncul**.
- **`LEFT JOIN LATERAL ... ON true`**: merchant yang tidak punya payment **tetap muncul**, dengan nilai NULL. `ON true` artinya tidak ada syarat join tambahan, karena syaratnya sudah ada di dalam subquery.

Kalau ada index `payments (merchant_id, amount DESC)`, pola `LATERAL` + `LIMIT` ini sangat cepat untuk "top-N per kelompok". Untuk setiap merchant, database hanya membaca beberapa baris pertama di index.

MySQL 8.0.14+ juga mendukung `LATERAL`, tapi di PostgreSQL pola ini jauh lebih umum dipakai.

## Array

*Berkaitan dengan bab 11, JSONB.*

Selain JSON, PostgreSQL juga punya tipe **array**: satu kolom berisi daftar nilai, misalnya `tags TEXT[]` berisi `{promo,new}`. MySQL tidak punya tipe ini.

Contoh array sebagai pengganti tabel penghubung ada di bagian berikutnya. Ringkasan operatornya:

| Operator / fungsi | Contoh | Arti |
| --- | --- | --- |
| `ARRAY[...]`, `'{a,b}'` | `ARRAY['promo','new']` | membuat array |
| `arr[1]` | `tags[1]` | elemen pertama (indeks mulai **1**) |
| `= ANY(arr)` | `'promo' = ANY(tags)` | berisi elemen ini |
| `@>` | `tags @> ARRAY['promo']` | berisi semua elemen ini |
| `&&` | `tags && ARRAY['promo','vip']` | punya minimal satu elemen yang sama |
| `\|\|` | `tags \|\| 'baru'::text` · `array_append(tags, 'baru')` | tambah elemen |
| `array_length(arr, 1)`, `cardinality(arr)` | | jumlah elemen |
| `unnest(arr)` | | array → baris |
| `array_agg(x)` | | baris → array |

Contoh pemakaian dari tabel di atas:

```sql
-- kolom tags TEXT[] di tabel products (lihat bagian berikutnya)
SELECT ARRAY['promo', 'new'];                                 -- buat array dengan ARRAY[...]
SELECT '{promo,new}'::text[];                                 -- buat array dari teks '{a,b}'
SELECT id, tags[1] AS first_tag FROM products;                -- elemen pertama (indeks mulai 1)
SELECT * FROM products WHERE 'promo' = ANY(tags);             -- punya tag promo
SELECT * FROM products WHERE tags @> ARRAY['promo'];          -- punya SEMUA tag yang disebut
SELECT * FROM products WHERE tags && ARRAY['promo', 'vip'];   -- punya minimal satu tag yang sama
UPDATE products SET tags = tags || 'baru'::text WHERE id = 5; -- tambah elemen di akhir array
SELECT id, array_length(tags, 1), cardinality(tags) FROM products;  -- jumlah elemen; array kosong memberi NULL dan 0
SELECT id, unnest(tags) AS tag FROM products;                 -- array jadi baris, satu baris per tag
SELECT array_agg(name ORDER BY name) FROM products;           -- baris jadi satu array nama produk
```

**Jebakan:** indeks array dimulai dari **1** (`tags[1]` = elemen pertama), sedangkan indeks array di dalam JSONB dimulai dari **0** (`metadata -> 'tags' -> 0` = elemen pertama).

## Array sebagai alternatif tabel penghubung

*Berkaitan dengan bab 8, Relasi & Join.*

Untuk data sederhana seperti tag produk ("promo", "pedas", "baru"), membuat tabel penghubung terasa berlebihan. PostgreSQL bisa menyimpan **array** (daftar nilai) langsung di satu kolom:

```sql
ALTER TABLE products ADD COLUMN tags TEXT[] NOT NULL DEFAULT '{}';   -- tambah kolom daftar tag, awalnya kosong

UPDATE products SET tags = ARRAY['promo', 'pedas'] WHERE id = 5;       -- isi tag produk 5
UPDATE products SET tags = array_append(tags, 'baru') WHERE id = 5;    -- tambah tag 'baru'
UPDATE products SET tags = array_remove(tags, 'promo') WHERE id = 5;   -- hapus tag 'promo'

SELECT * FROM products WHERE 'promo' = ANY(tags);        -- punya tag promo
SELECT * FROM products WHERE tags @> ARRAY['promo','pedas'];  -- punya SEMUA tag ini
SELECT * FROM products WHERE tags && ARRAY['promo','baru'];   -- punya SALAH SATU

CREATE INDEX idx_products_tags ON products USING gin (tags);  -- percepat pencarian @> dan &&

-- pecah array jadi baris
SELECT id, unnest(tags) AS tag FROM products;   -- satu baris per tag
-- hitung jumlah produk per tag
SELECT tag, COUNT(*) FROM products, unnest(tags) AS tag GROUP BY tag;
```

Penjelasan:

- `TEXT[]`: kolom berisi daftar teks. `'{}'` adalah array kosong.
- `array_append` / `array_remove`: tambah / hapus satu tag.
- `'promo' = ANY(tags)`: produk yang punya tag `promo`.
- `tags @> ARRAY[...]`: produk yang punya **semua** tag yang disebut (`@>` artinya "berisi").
- `tags && ARRAY[...]`: produk yang punya **salah satu** tag yang disebut (`&&` artinya "ada yang sama").
- Index GIN membuat pencarian dengan `@>` dan `&&` cepat.
- `unnest(tags)`: pecah array jadi baris, satu baris per tag. Berguna untuk menghitung berapa produk per tag.

**Kapan pakai array, kapan pakai tabel penghubung:**

| Pakai array | Pakai tabel penghubung |
| --- | --- |
| nilainya sederhana, tanpa data tambahan (tag, role) | relasinya punya data sendiri (`price_at_purchase`, `created_at`) |
| tidak butuh foreign key | butuh FK ke tabel lain |
| selalu dibaca bersama baris induknya | sering dicari dari arah sebaliknya |

**Jebakan:**

- Isi array tidak bisa diberi foreign key. Jadi database tidak bisa memastikan tag-nya valid.
- Nomor urut array di PostgreSQL dimulai dari **1**, bukan 0. Elemen pertama adalah `tags[1]`.

## `MATERIALIZED` / `NOT MATERIALIZED` (lanjutan, boleh dilewati dulu)

*Berkaitan dengan bab 9, Subquery, Union & CTE.*

Ada dua cara database menjalankan CTE:

- **Disimpan dulu (materialized):** CTE dihitung sekali, hasilnya disimpan sementara, lalu dipakai query utama.
- **Dileburkan (inlined):** CTE "ditempel" langsung ke query utama, seolah ditulis sebagai subquery. Keuntungannya, filter dari query utama dan index tetap bisa dipakai untuk mempercepat.

Sejak PostgreSQL 12, CTE yang hanya dipakai **sekali** otomatis dileburkan. Kalau perlu, bisa diatur sendiri:

```sql
WITH totals AS MATERIALIZED (...)      -- hitung sekali, simpan hasilnya (seperti PG ≤ 11)
WITH totals AS NOT MATERIALIZED (...)  -- paksa dileburkan ke query utama
```

`MATERIALIZED` berguna dalam dua kasus:

- CTE-nya berat dihitung dan dipakai berkali-kali di query utama, jadi lebih baik dihitung sekali saja.
- Untuk "memagari" optimizer, yaitu mencegah database mengubah cara menjalankan bagian itu.

## Writable CTE: mengubah data di dalam `WITH`

*Berkaitan dengan bab 9, Subquery, Union & CTE.*

Ini fitur khas PostgreSQL. `INSERT`/`UPDATE`/`DELETE` yang memakai `RETURNING` bisa dijadikan CTE. Baris yang dikembalikan lalu dipakai di query berikutnya. Semuanya terjadi dalam **satu perintah atomik**, artinya berhasil semua atau gagal semua.

```sql
-- pindahkan log lama ke arsip dalam satu perintah
WITH moved AS (
    DELETE FROM user_logs
    WHERE created_at < now() - INTERVAL '90 days'
    RETURNING *   -- kembalikan baris yang baru dihapus
)
INSERT INTO user_logs_archive SELECT * FROM moved;

-- buat order lalu detailnya, memakai id order yang baru dibuat
WITH new_order AS (
    INSERT INTO orders (user_id, total_amount, status)
    VALUES (2, 300000, 'PENDING')
    RETURNING id   -- kembalikan id order baru
)
INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
SELECT id, 5, 150000, 2 FROM new_order;   -- pakai id order baru itu
```

**Contoh 1: memindahkan log lama ke arsip.**

1. `DELETE` menghapus log yang lebih tua dari 90 hari, dan `RETURNING *` mengembalikan baris yang dihapus.
2. `INSERT` memasukkan baris-baris itu ke `user_logs_archive`.

Karena satu perintah, tidak mungkin terjadi "sudah dihapus tapi belum masuk arsip".

```anim
{
  "title": "Memindahkan log lama ke arsip dalam satu perintah",
  "layout": "flow",
  "nodes": [
    {"id": "logs", "label": "`user_logs`"},
    {"id": "moved", "label": "`moved`", "sub": "`RETURNING *`"},
    {"id": "arch", "label": "`user_logs_archive`"}
  ],
  "edges": [
    {"from": "logs", "to": "moved", "label": "`DELETE`"},
    {"from": "moved", "to": "arch", "label": "`INSERT`"}
  ],
  "steps": [
    {"nodes": ["logs"], "text": "`DELETE` menghapus log yang lebih tua dari 90 hari."},
    {"nodes": ["moved"], "edges": ["logs>moved"], "token": {"edge": "logs>moved", "label": "log lama"}, "text": "`RETURNING *` mengembalikan baris yang dihapus, dan baris itu jadi isi CTE `moved`."},
    {"nodes": ["arch"], "edges": ["moved>arch"], "token": {"edge": "moved>arch", "label": "log lama"}, "text": "`INSERT` memasukkan baris-baris itu ke `user_logs_archive`."},
    {"nodes": ["logs", "moved", "arch"], "text": "Semuanya satu perintah atomik, jadi tidak mungkin terjadi \"sudah dihapus tapi belum masuk arsip\"."}
  ]
}
```

**Contoh 2: membuat order lalu detailnya.**

1. `INSERT` membuat order baru, dan `RETURNING id` mengembalikan id-nya.
2. `INSERT` kedua memakai id itu untuk membuat detail order.

Di MySQL, ini butuh dua query terpisah dan `LAST_INSERT_ID()` di antaranya.

## `generate_series`: deret tanpa rekursi

*Berkaitan dengan bab 9, Subquery, Union & CTE.*

`generate_series` membuat deret angka atau tanggal. Di MySQL, hal yang sama butuh `WITH RECURSIVE` yang lebih panjang.

```sql
SELECT generate_series(1, 5);                                            -- buat deret angka 1 sampai 5
-- buat daftar tanggal 1 sampai 7 Maret 2026
SELECT generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day')::date AS d;

-- revenue harian tanpa tanggal bolong
SELECT d::date AS tanggal, COALESCE(SUM(o.total_amount), 0) AS revenue
FROM generate_series('2026-03-01'::date, '2026-03-07', INTERVAL '1 day') AS d
LEFT JOIN orders o   -- hari tanpa order tetap muncul
       ON o.ordered_at >= d AND o.ordered_at < d + INTERVAL '1 day'   -- ambil order di hari itu saja
      AND o.status = 'PAID'
GROUP BY d
ORDER BY d;

-- data dummy 100 ribu baris untuk testing
INSERT INTO products (name, price, stock)
SELECT 'Produk ' || i, (random() * 100000)::int + 1000, (random() * 500)::int
FROM generate_series(1, 100000) AS i;
```

Tiga pemakaian yang sering:

1. **Deret angka atau tanggal:** `1..5`, atau setiap hari dari 1 sampai 7 Maret.
2. **Laporan harian tanpa tanggal bolong.** Masalahnya, kalau hari tertentu tidak ada order, `GROUP BY` biasa tidak menampilkan hari itu sama sekali. Grafik jadi bolong. Solusinya, buat dulu daftar semua tanggal dengan `generate_series`, lalu `LEFT JOIN` ke `orders`. Hari tanpa order tetap muncul dengan revenue 0.
3. **Data dummy untuk testing:** membuat 100 ribu produk dengan nama, harga, dan stok acak dalam satu query.

## Subquery `ARRAY(...)` dan `VALUES`

*Berkaitan dengan bab 9, Subquery, Union & CTE.*

Dua trik singkat lagi: mengubah hasil subquery jadi array, dan membuat tabel kecil dengan `VALUES`.

```sql
-- tiap order beserta daftar product_id-nya dalam satu array
SELECT o.id, ARRAY(SELECT product_id FROM order_details od WHERE od.order_id = o.id) AS products
FROM orders o;

-- tabel kecil berisi status + nomor urut, tanpa CREATE TABLE
SELECT * FROM (VALUES ('pending', 1), ('success', 2), ('failed', 3)) AS s(status, urutan);
```

- **`ARRAY(subquery)`:** hasil subquery langsung dijadikan satu array. Contohnya, untuk setiap order, daftar `product_id`-nya dalam satu kolom, misalnya `{1,2,5}`.
- **`VALUES` sebagai tabel kecil:** membuat tabel sementara langsung di query, tanpa `CREATE TABLE`. Contohnya, daftar status dengan nomor urutnya, yang bisa di-join untuk mengurutkan status.

## `FILTER` di window

*Berkaitan dengan bab 10, Window Function.*

`FILTER (WHERE ...)` artinya "hanya hitung baris yang memenuhi syarat ini". Fitur ini tidak ada di MySQL. Contoh di bawah menampilkan setiap payment, plus berapa payment `failed` yang dimiliki merchant-nya:

```sql
-- tiap payment + jumlah payment gagal di merchant yang sama
SELECT id, merchant_id, status, amount,
       COUNT(*) FILTER (WHERE status = 'failed') OVER (PARTITION BY merchant_id) AS merchant_failed_count
FROM payments;
```

## Advisory lock

*Berkaitan dengan bab 12, Transaction, MVCC & Locking.*

**Advisory lock** adalah kunci berdasarkan **angka bebas** yang kita pilih sendiri, tidak terikat ke baris atau tabel mana pun. PostgreSQL hanya menjaga aturan "satu angka hanya boleh dipegang satu proses". Arti angkanya ditentukan oleh aplikasi.

Analogi: seperti kunci kamar mandi kantor yang digantung di meja resepsionis. Kunci itu tidak mengunci pintu apa pun secara otomatis, tapi semua orang sepakat "yang pegang kunci, dia yang boleh masuk".

Gunanya untuk memastikan **hanya satu proses** yang menjalankan suatu tugas di satu waktu:

```sql
-- ambil kunci 12345 (tunggu kalau dipegang); lepas otomatis saat COMMIT/ROLLBACK
SELECT pg_advisory_xact_lock(12345);

-- coba ambil kunci bernama, tanpa menunggu: hasilnya true/false
SELECT pg_try_advisory_lock(hashtext('cron:daily-report'));
SELECT pg_advisory_unlock(hashtext('cron:daily-report'));   -- lepas kunci setelah tugas selesai
```

Cara membaca contoh di atas:

- `pg_advisory_xact_lock(12345)`: ambil kunci nomor 12345. Kalau sedang dipegang proses lain, **tunggu**. Dilepas otomatis saat `COMMIT`/`ROLLBACK`.
- `pg_try_advisory_lock(...)`: **coba** ambil kunci, tanpa menunggu. Hasilnya `true` (dapat) atau `false` (sedang dipegang orang lain).
- `hashtext('cron:daily-report')`: mengubah teks menjadi angka, supaya kuncinya bisa diberi nama yang mudah dibaca.
- `pg_advisory_unlock(...)`: lepas kunci. Kunci yang diambil dengan `pg_try_advisory_lock` (versi tanpa `xact`) tidak dilepas saat transaksi selesai, jadi harus dilepas manual (atau lepas sendiri saat koneksi ditutup).

Contoh pemakaian nyata: aplikasi berjalan di 3 server. Setiap server punya cron "kirim laporan harian" jam 08.00. Tanpa kunci, laporan terkirim 3 kali. Dengan `pg_try_advisory_lock`, hanya server yang mendapat `true` yang mengirim. Cara yang sama dipakai untuk mencegah dua instance aplikasi menjalankan migration bersamaan.

```anim
{
  "title": "Tiga server, satu laporan",
  "layout": "sequence",
  "nodes": [
    {"id": "s1", "label": "server 1"},
    {"id": "s2", "label": "server 2"},
    {"id": "s3", "label": "server 3"},
    {"id": "pg", "label": "database"}
  ],
  "edges": [
    {"from": "s1", "to": "pg", "label": "coba ambil kunci", "id": "t1"},
    {"from": "pg", "to": "s1", "label": "`true`", "dashed": true, "id": "ok1"},
    {"from": "s2", "to": "pg", "label": "coba ambil kunci", "id": "t2"},
    {"from": "pg", "to": "s2", "label": "`false`", "dashed": true, "id": "no2"},
    {"from": "s3", "to": "pg", "label": "coba", "id": "t3"},
    {"from": "pg", "to": "s3", "label": "`false`", "dashed": true, "id": "no3"},
    {"from": "s1", "to": "s1", "label": "kirim laporan", "id": "send"},
    {"from": "s1", "to": "pg", "label": "lepas kunci", "id": "unlock"}
  ],
  "steps": [
    {"nodes": ["s1", "s2", "s3"], "text": "Jam 08.00, cron \"kirim laporan harian\" jalan di ketiga server."},
    {"edges": ["t1", "ok1"], "token": {"edge": "ok1", "label": "true"}, "text": "Misalnya server 1 lebih dulu: `pg_try_advisory_lock` mengembalikan `true`."},
    {"edges": ["t2", "no2"], "token": {"edge": "no2", "label": "false"}, "text": "Server 2 mencoba tanpa menunggu dan mendapat `false`, karena kunci sedang dipegang."},
    {"edges": ["t3", "no3"], "token": {"edge": "no3", "label": "false"}, "text": "Server 3 juga mendapat `false`."},
    {"nodes": ["s1"], "edges": ["send"], "text": "Hanya server yang mendapat `true` yang mengirim, jadi laporan tidak terkirim 3 kali."},
    {"edges": ["unlock"], "token": {"edge": "unlock", "label": "unlock"}, "text": "Setelah tugas selesai, kunci dilepas dengan `pg_advisory_unlock`."}
  ]
}
```

Di MySQL, fungsi yang mirip adalah `GET_LOCK()`.

## Materialized view

*Berkaitan dengan bab 13, View, Function & Procedure (PL/pgSQL).*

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

```anim
{
  "title": "Materialized view: simpan sekali, baca cepat, refresh manual",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "aplikasi"},
    {"id": "mv", "label": "view", "sub": "materialized"},
    {"id": "t", "label": "tabel asli"}
  ],
  "edges": [
    {"from": "app", "to": "mv", "label": "`CREATE`", "id": "create"},
    {"from": "mv", "to": "t", "label": "query berat", "id": "run1"},
    {"from": "t", "to": "mv", "label": "hasil disimpan", "dashed": true, "id": "store"},
    {"from": "app", "to": "mv", "label": "`SELECT`", "id": "sel"},
    {"from": "mv", "to": "app", "label": "hasil tersimpan", "dashed": true, "id": "selr"},
    {"from": "t", "to": "t", "label": "payment baru", "id": "newp"},
    {"from": "app", "to": "mv", "label": "`REFRESH`", "id": "refresh"},
    {"from": "mv", "to": "t", "label": "jalankan ulang", "id": "run2"},
    {"from": "mv", "to": "mv", "label": "pembaca menunggu", "id": "wait"}
  ],
  "steps": [
    {"edges": ["create", "run1", "store"], "token": {"edge": "store", "label": "hasil"}, "text": "`CREATE MATERIALIZED VIEW` menjalankan query beratnya sekali dan menyimpan hasilnya."},
    {"edges": ["sel", "selr"], "token": {"edge": "selr", "label": "cepat"}, "text": "`SELECT` cukup membaca hasil yang tersimpan, jadi cepat."},
    {"nodes": ["t"], "edges": ["newp"], "text": "Ada payment baru di tabel aslinya."},
    {"nodes": ["mv"], "text": "Isi materialized view tidak ikut berubah; payment baru itu belum terlihat."},
    {"edges": ["refresh", "run2"], "token": {"edge": "refresh", "label": "REFRESH"}, "text": "`REFRESH MATERIALIZED VIEW` menjalankan ulang query untuk memperbarui hasilnya."},
    {"nodes": ["mv"], "edges": ["wait"], "text": "Selama refresh, pembaca harus menunggu; `REFRESH ... CONCURRENTLY` tidak memblokir pembaca, asal ada unique index."}
  ]
}
```

## Volatility

*Berkaitan dengan bab 13, View, Function & Procedure (PL/pgSQL).*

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

## Function yang mengembalikan tabel

*Berkaitan dengan bab 13, View, Function & Procedure (PL/pgSQL).*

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

## Trigger per statement dengan transition table (lanjutan)

*Berkaitan dengan bab 14, Trigger & Tugas Terjadwal.*

`FOR EACH ROW` menjalankan function sekali **per baris**. Kalau satu `UPDATE` mengubah 100.000 baris, function jalan 100.000 kali. Untuk operasi massal seperti itu, `FOR EACH STATEMENT` lebih ringan: function jalan **sekali per perintah**.

Masalahnya, trigger per statement tidak punya `NEW`/`OLD` per baris. Solusinya **transition table**: `REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows` membuat semua baris lama dan baru bisa dibaca seperti tabel biasa.

```sql
-- function yang mencatat semua perubahan harga dari satu UPDATE sekaligus
CREATE OR REPLACE FUNCTION log_bulk_price_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- salin harga lama & baru dari transition table ke riwayat
    INSERT INTO price_history (product_id, old_price, new_price)
    SELECT n.id, o.price, n.price
    FROM new_rows n JOIN old_rows o ON o.id = n.id   -- pasangkan baris baru dengan baris lamanya
    WHERE n.price IS DISTINCT FROM o.price;          -- hanya yang harganya berubah
    RETURN NULL;   -- AFTER: nilai diabaikan
END;
$$;

-- pasang trigger yang jalan sekali per perintah UPDATE
CREATE TRIGGER trg_products_bulk_price
AFTER UPDATE ON products
REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows   -- beri nama tabel baris lama & baru
FOR EACH STATEMENT EXECUTE FUNCTION log_bulk_price_change();
```

## `LISTEN` / `NOTIFY` (bonus, boleh dilewati dulu)

*Berkaitan dengan bab 14, Trigger & Tugas Terjadwal.*

**Masalahnya:** aplikasi ingin tahu begitu status payment berubah. Cara biasa adalah polling, yaitu bertanya ke database setiap beberapa detik "ada yang berubah?". Itu boros.

Dengan `NOTIFY`, database yang **memberi tahu** aplikasi. Trigger mengirim pesan ke sebuah "saluran" (channel), dan aplikasi yang sedang `LISTEN` ke saluran itu langsung menerimanya:

```sql
-- di trigger function: kirim id & status baru ke channel payment_status
PERFORM pg_notify('payment_status', json_build_object('id', NEW.id, 'status', NEW.status)::text);

-- di aplikasi / psql
LISTEN payment_status;   -- mulai menerima pesan dari channel itu
```

Batasannya:

- Notifikasi baru terkirim saat transaksi **di-commit**. Kalau transaksinya di-rollback, notifikasi tidak terkirim.
- Notifikasi **hilang** kalau saat itu tidak ada yang sedang `LISTEN`. Tidak ada yang menyimpannya.

```anim
{
  "title": "LISTEN / NOTIFY: database yang memberi tahu aplikasi",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "aplikasi"},
    {"id": "pg", "label": "PostgreSQL"},
    {"id": "tx", "label": "transaksi"}
  ],
  "edges": [
    {"from": "app", "to": "pg", "label": "`LISTEN payment_status`", "id": "listen"},
    {"from": "tx", "to": "pg", "label": "ubah status payment", "id": "upd"},
    {"from": "pg", "to": "pg", "label": "trigger: `pg_notify`", "id": "notify"},
    {"from": "tx", "to": "pg", "label": "`COMMIT`", "id": "commit"},
    {"from": "pg", "to": "app", "label": "pesan", "dashed": true, "id": "deliver"}
  ],
  "steps": [
    {"edges": ["listen"], "token": {"edge": "listen", "label": "LISTEN"}, "text": "Aplikasi menjalankan `LISTEN payment_status` untuk mulai menerima pesan dari channel itu."},
    {"edges": ["upd"], "token": {"edge": "upd", "label": "UPDATE"}, "text": "Sebuah transaksi mengubah status payment."},
    {"nodes": ["pg"], "edges": ["notify"], "text": "Trigger mengirim id dan status baru ke channel `payment_status` dengan `pg_notify`."},
    {"edges": ["commit"], "token": {"edge": "commit", "label": "COMMIT"}, "text": "Notifikasi baru terkirim saat transaksi di-commit; kalau di-rollback, notifikasi tidak terkirim."},
    {"edges": ["deliver"], "token": {"edge": "deliver", "label": "id, status"}, "text": "Aplikasi yang sedang `LISTEN` langsung menerimanya; kalau saat itu tidak ada yang `LISTEN`, pesannya hilang."}
  ]
}
```

Jadi untuk antrian yang tidak boleh hilang, tetap simpan datanya ke tabel. `NOTIFY` cukup dipakai sebagai "colekan" bahwa ada data baru.

## Row Level Security (bonus, boleh dilewati dulu)

*Berkaitan dengan bab 15, Role, pg_hba.conf & EXPLAIN.*

**Row Level Security (RLS)** membatasi **baris mana** yang boleh dilihat setiap user. Contohnya, user 5 hanya boleh melihat order miliknya sendiri, walaupun query-nya `SELECT * FROM orders` tanpa `WHERE`. PostgreSQL otomatis menambahkan filter dari policy.

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;   -- aktifkan pembatasan per baris di orders
-- policy: user hanya melihat order dengan user_id miliknya
CREATE POLICY orders_owner ON orders
    USING (user_id = current_setting('app.user_id', true)::bigint);  -- true: NULL kalau belum di-set, bukan error
-- aplikasi menjalankan: SET app.user_id = '5'; lalu SELECT * FROM orders hanya melihat order user 5
-- catatan: pemilik tabel dan superuser melewati policy, kecuali ALTER TABLE orders FORCE ROW LEVEL SECURITY
```

## Statistik dan perawatan

*Berkaitan dengan bab 15, Role, pg_hba.conf & EXPLAIN.*

PostgreSQL memilih rencana berdasarkan **statistik**, yaitu ringkasan isi tabel (berapa baris, nilai apa yang sering muncul). Statistik yang basi bisa membuat PostgreSQL memilih rencana yang buruk. Perintah di bawah memperbarui statistik, membersihkan versi baris mati (lihat MVCC di bab 12), dan mencari index yang tidak pernah dipakai:

```sql
ANALYZE payments;                  -- perbarui statistik untuk optimizer (autovacuum juga melakukannya)
VACUUM (ANALYZE) payments;         -- bersihkan versi baris mati + statistik
-- tabel dengan baris mati terbanyak, dan kapan terakhir di-vacuum
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum
FROM pg_stat_user_tables ORDER BY n_dead_tup DESC;

-- index yang tidak pernah dipakai
SELECT relname, indexrelname, idx_scan
FROM pg_stat_user_indexes WHERE idx_scan = 0;
```

Index dengan `idx_scan = 0` tidak pernah dipakai sejak statistik terakhir di-reset. Index seperti itu cuma memperlambat `INSERT`/`UPDATE` dan memakan tempat, jadi bisa dipertimbangkan untuk dihapus.
