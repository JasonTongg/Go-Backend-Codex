**PostgreSQL** (sering disingkat **Postgres**) adalah database relasional yang open source, sama seperti MySQL. Bedanya, PostgreSQL terkenal **ketat mengikuti standar SQL** dan punya banyak fitur tambahan, misalnya:

- tipe data `JSONB` (menyimpan JSON dan bisa dicari dengan cepat), array, dan `UUID`
- fulltext search (pencarian kata di dalam teks)
- index jenis lain selain yang biasa, yaitu GIN dan GiST
- extension (fitur tambahan yang bisa dipasang)
- DDL yang bisa di-rollback. DDL adalah perintah yang mengubah struktur, seperti `CREATE TABLE` atau `ALTER TABLE`. Di PostgreSQL, perintah ini bisa dibatalkan kalau ada di dalam transaction.

Catatan ini memakai **PostgreSQL 16–18**. Setiap bab membandingkannya dengan MySQL: "di MySQL begini, di PostgreSQL begini".

**Cocok dipakai untuk:**

- aplikasi backend yang datanya harus selalu konsisten dan benar
- query analitik yang rumit (laporan, statistik)
- data yang bentuknya tidak tetap (disimpan sebagai JSONB)
- data lokasi/peta (dengan extension PostGIS)
- sistem yang butuh fitur tambahan lewat extension

Fitur khusus PostgreSQL yang berkaitan dengan bab ini, yaitu tipe data khas PostgreSQL (`BOOLEAN`, `UUID`, array, `ENUM`, dan lainnya) dan extension, dibahas di bab 16 (Fitur Khusus PostgreSQL).

## Struktur: cluster → database → schema → tabel

Bagian ini menjelaskan cara PostgreSQL mengelompokkan tabel. Ada satu tingkat tambahan yang tidak ada di MySQL, yaitu **schema**.

**Schema** adalah "folder" di dalam database untuk mengelompokkan tabel. Setiap database punya schema bawaan bernama `public`. Kalau kita membuat tabel tanpa menyebut schema, tabelnya masuk ke `public`.

```anim
{
  "title": "Struktur PostgreSQL: cluster → database → schema → tabel",
  "layout": "graph",
  "nodes": [
    {"id": "srv", "label": "server", "sub": "cluster"},
    {"id": "db", "label": "database", "sub": "`belajar`"},
    {"id": "pub", "label": "schema `public`", "sub": "default"},
    {"id": "aud", "label": "schema `audit`"},
    {"id": "prod", "label": "`products`", "sub": "tabel", "kind": "end"},
    {"id": "ord", "label": "`orders`", "sub": "tabel", "kind": "end"},
    {"id": "ph", "label": "`price_history`", "sub": "tabel", "kind": "end"}
  ],
  "edges": [
    {"from": "srv", "to": "db"},
    {"from": "db", "to": "pub"},
    {"from": "db", "to": "aud"},
    {"from": "pub", "to": "prod"},
    {"from": "pub", "to": "ord"},
    {"from": "aud", "to": "ph"}
  ],
  "steps": [
    {"nodes": ["srv", "db"], "edges": ["srv>db"], "text": "Satu server (cluster) berisi database `belajar`."},
    {"nodes": ["pub", "aud"], "edges": ["db>pub", "db>aud"], "text": "Di dalam database ada schema, \"folder\" untuk mengelompokkan tabel. Schema bawaan bernama `public`."},
    {"nodes": ["prod", "ord"], "edges": ["pub>prod", "pub>ord"], "text": "Tabel yang dibuat tanpa menyebut schema masuk ke `public`: di sini `products` dan `orders`."},
    {"nodes": ["ph"], "edges": ["aud>ph"], "text": "Schema `audit` berisi `price_history`. Dari database yang sama, query ke schema lain bisa langsung: `audit.price_history`."}
  ]
}
```

Di contoh ini, satu server berisi database `belajar`. Di dalamnya ada dua schema: `public` (berisi `products` dan `orders`) dan `audit` (berisi `price_history`).

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Tingkatan | server → database → tabel | server → database → **schema** → tabel |
| "Database" di MySQL kira-kira sama dengan | – | **schema** (kelompok tabel yang bisa dipakai dalam satu koneksi) |
| Query ke database lain | bisa: `db_lain.tabel` | **tidak bisa** langsung. Yang bisa adalah ke schema lain: `audit.price_history` |
| Pindah database | `USE belajar;` | tidak ada `USE`. Harus buka koneksi baru ke database itu (`\c belajar` di psql) |

Jadi kalau di MySQL kita biasa membuat banyak database lalu query lintas database, di PostgreSQL yang setara adalah **banyak schema di dalam satu database**.

Ini juga alasan `USE belajar;` di pgAdmin menghasilkan error. Di pgAdmin, cara memilih database adalah membuka Query Tool dari database yang diinginkan.

## Masuk dengan `psql`

`psql` adalah aplikasi command line resmi untuk terhubung ke PostgreSQL, mirip `mysql` di MySQL. Beberapa cara memakainya:

```bash
psql -U postgres                          # login sebagai postgres, database = nama user
psql -h 127.0.0.1 -p 5432 -U postgres -d belajar  # login ke host, port, dan database tertentu
psql "postgresql://postgres:secret@localhost:5432/belajar"  # login pakai satu connection string
docker exec -it postgres psql -U postgres  # buka psql di dalam container Docker
```

- Baris pertama: login sebagai user `postgres`. Kalau database tidak disebut, yang dibuka adalah database yang namanya sama dengan nama user.
- Baris kedua: sebut host, port, user, dan database satu per satu.
- Baris ketiga: semua info digabung dalam satu alamat (connection string).
- Baris keempat: masuk ke PostgreSQL yang jalan di container Docker bernama `postgres`.

### Perintah meta `psql`

Perintah yang diawali backslash (`\`) disebut **perintah meta**. Perintah ini hanya ada di aplikasi `psql`. Ini bukan SQL, jadi tidak jalan di pgAdmin atau dari kode aplikasi.

| Perintah | Fungsi | Setara di MySQL |
| --- | --- | --- |
| `\l` | daftar database | `SHOW DATABASES;` |
| `\c belajar` | pindah ke database `belajar` | `USE belajar;` |
| `\dn` | daftar schema | – |
| `\dt` | daftar tabel | `SHOW TABLES;` |
| `\d products` | struktur tabel, index, dan constraint | `DESC` + `SHOW CREATE TABLE` |
| `\di`, `\dv`, `\df` | daftar index, view, function | |
| `\du` | daftar role/user | |
| `\x` | tampilkan hasil secara vertikal (enak dibaca kalau kolomnya banyak) | `\G` |
| `\timing` | tampilkan lama query berjalan | |
| `\i file.sql` | jalankan isi file SQL | `source file.sql` |
| `\q` | keluar | `exit` |

Contoh sesi `psql` yang memakai perintah di tabel atas:

```sql
-- komentar ditulis di baris sendiri, jangan di belakang perintah meta
-- daftar database, lalu pindah ke database belajar
\l
\c belajar
-- daftar schema dan tabel
\dn
\dt
-- struktur lengkap tabel products
\d products
-- daftar index, view, dan function
\di
\dv
\df
-- daftar role/user
\du
-- hasil vertikal on/off, tampilkan lama query on/off
\x
\timing
-- jalankan isi file SQL, lalu keluar
\i file.sql
\q
```

Kalau butuh info yang sama lewat SQL biasa (yang juga jalan di pgAdmin dan dari kode), pakai query ini:

```sql
SELECT datname FROM pg_database;                                  -- daftar database
SELECT current_database();                                        -- database aktif
SELECT tablename FROM pg_tables WHERE schemaname = 'public';      -- daftar tabel
SELECT column_name, data_type FROM information_schema.columns
WHERE table_name = 'products';                                    -- kolom tabel products
```

## Database dan schema

Bagian ini berisi perintah untuk membuat dan menghapus database dan schema.

```sql
CREATE DATABASE belajar;            -- buat database baru
-- buat database ber-encoding UTF-8 dari template bawaan yang bersih
CREATE DATABASE belajar ENCODING 'UTF8' TEMPLATE template0;
DROP DATABASE belajar;              -- hapus database (gagal kalau masih dipakai koneksi)
DROP DATABASE IF EXISTS belajar;    -- hapus hanya kalau ada, tanpa error

CREATE SCHEMA audit;                -- buat schema baru bernama audit
CREATE TABLE audit.price_history (...);  -- buat tabel di dalam schema audit
SHOW search_path;                   -- lihat urutan schema yang dicari (default: "$user", public)
SET search_path TO audit, public;   -- tabel tanpa prefix dicari di audit dulu, lalu public
```

Penjelasan singkat:

- `ENCODING 'UTF8' TEMPLATE template0` membuat database baru dengan encoding UTF-8, berdasarkan template bawaan yang masih bersih.
- Database yang sedang dipakai oleh suatu koneksi **tidak bisa dihapus**. Tutup dulu koneksinya.
- `search_path` adalah daftar schema yang dicari, berurutan, kalau kita menulis nama tabel **tanpa** nama schema di depannya. Defaultnya `"$user", public`: cari dulu schema yang namanya sama dengan nama user, lalu `public`. Setelah `SET search_path TO audit, public;`, query `SELECT * FROM price_history` akan menemukan tabel di schema `audit`.

**Jebakan:** `CREATE DATABASE` tidak bisa dijalankan di dalam transaction. Di pgAdmin, jalankan perintah ini sendirian, jangan bersama perintah lain.

## Tipe data

Sebagian besar tipe data mirip MySQL. Bagian ini fokus ke yang berbeda.

### Angka

| Tipe | Ukuran | Catatan |
| --- | --- | --- |
| `SMALLINT` | 2 byte | sampai ±32 ribu |
| `INTEGER` / `INT` | 4 byte | sampai ±2,1 miliar |
| `BIGINT` | 8 byte | untuk ID tabel yang besar |
| `NUMERIC(p,s)` / `DECIMAL(p,s)` | bervariasi | angka pasti tanpa pembulatan, pakai untuk **uang** |
| `REAL`, `DOUBLE PRECISION` | 4 / 8 byte | angka desimal (floating point), bisa sedikit tidak pas |
| `SERIAL`, `BIGSERIAL` | 4 / 8 byte | integer yang nomornya otomatis naik (cara lama) |
| `GENERATED ALWAYS AS IDENTITY` | – | auto increment sesuai standar SQL (**disarankan**) |

Contoh pemakaian dari tabel di atas:

```sql
CREATE TABLE products (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- id otomatis
    stock     INTEGER NOT NULL DEFAULT 0,     -- bilangan bulat biasa
    min_order SMALLINT NOT NULL DEFAULT 1,    -- angka kecil, cukup 2 byte
    weight_g  INT,                            -- INT = INTEGER
    price     NUMERIC(12,2) NOT NULL,         -- uang: angka pasti, 2 desimal
    discount  DECIMAL(5,2),                   -- DECIMAL sama dengan NUMERIC
    rating    REAL,                           -- desimal 4 byte, bisa tidak pas
    score     DOUBLE PRECISION                -- desimal 8 byte
);

-- cara lama: SERIAL / BIGSERIAL
CREATE TABLE categories (id SERIAL PRIMARY KEY, name TEXT);         -- id INTEGER
CREATE TABLE product_views (id BIGSERIAL PRIMARY KEY, views INT);  -- id BIGINT
```

Dua hal yang tidak ada di PostgreSQL:

- **Tidak ada `UNSIGNED`.** Di MySQL, `INT UNSIGNED` artinya tidak boleh negatif. Di PostgreSQL, tulis aturannya sendiri: `CHECK (stock >= 0)`.
- **Tidak ada `TINYINT`.** Pakai `SMALLINT`.

### Teks

| Tipe | Catatan |
| --- | --- |
| `TEXT` | panjang bebas, dan **tidak lebih lambat** dari `VARCHAR`. Ini pilihan default di PostgreSQL |
| `VARCHAR(n)` | teks dengan batas maksimal n karakter |
| `CHAR(n)` | panjangnya selalu n, sisanya diisi spasi. Jarang dipakai |

Contoh pemakaian dari tabel di atas:

```sql
CREATE TABLE merchants (
    name         TEXT NOT NULL,          -- panjang bebas, pilihan default
    phone        VARCHAR(15),            -- maksimal 15 karakter
    country_code CHAR(2) DEFAULT 'ID'    -- selalu 2 karakter
);
```

Perbedaannya dengan MySQL:

- **Di MySQL**, `TEXT` punya batasan: tidak bisa diberi `DEFAULT`, dan index-nya terbatas. Karena itu orang MySQL terbiasa memakai `VARCHAR(255)`.
- **Di PostgreSQL**, `TEXT` adalah tipe biasa. Bisa di-index dan bisa diberi default. Jadi pakai saja `TEXT`, kecuali memang ingin membatasi panjangnya.

### Waktu

| Tipe | Catatan |
| --- | --- |
| `DATE`, `TIME` | tanggal saja, jam saja |
| `TIMESTAMP` | tanggal + jam **tanpa** zona waktu |
| `TIMESTAMPTZ` | tanggal + jam **dengan** zona waktu. Disimpan dalam UTC, lalu ditampilkan sesuai setting `TimeZone` di session (koneksi) yang sedang dipakai. **Disarankan** untuk mencatat kapan sesuatu terjadi |
| `INTERVAL` | lama waktu (durasi), misalnya `'2 days 3 hours'` atau `'30 minutes'` |

Contoh pemakaian dari tabel di atas:

```sql
CREATE TABLE orders (
    delivery_date DATE,                 -- tanggal kirim, tanpa jam
    delivery_time TIME,                 -- jam kirim, tanpa tanggal
    imported_at   TIMESTAMP,            -- tanggal + jam tanpa zona waktu
    ordered_at    TIMESTAMPTZ NOT NULL DEFAULT now(),  -- kapan order dibuat
    pay_within    INTERVAL NOT NULL DEFAULT '30 minutes'  -- batas waktu bayar
);
-- waktu order + durasi = batas akhir pembayaran
SELECT ordered_at + pay_within AS pay_deadline FROM orders;
```

Contoh `TIMESTAMPTZ`: order dibuat pukul 10:00 WIB. Yang disimpan adalah 03:00 UTC. User yang session-nya memakai zona `Asia/Jakarta` melihat 10:00, user dengan zona `Asia/Makassar` melihat 11:00. Waktu kejadiannya sama, hanya tampilannya menyesuaikan.

Di MySQL, `TIMESTAMP` hanya bisa sampai tahun 2038. **PostgreSQL tidak punya batas tahun 2038** seperti itu.

## Huruf besar-kecil dan tanda kutip

Ini perbedaan yang **paling sering bikin bingung** saat pindah dari MySQL. Ada empat aturan:

1. **Nama tabel/kolom tanpa tanda kutip otomatis jadi huruf kecil.** `CREATE TABLE Products` sebenarnya membuat tabel bernama `products`.
2. **Tanda kutip ganda `"..."` dipakai untuk nama (identifier), dan membuat nama itu peka huruf besar-kecil.** `CREATE TABLE "Products"` membuat tabel yang **selamanya** harus ditulis `"Products"` lengkap dengan kutipnya. Hindari ini.
3. **String (teks) hanya boleh pakai tanda kutip tunggal `'...'`.** Kalau menulis `WHERE name = "Mouse"`, PostgreSQL menganggap `"Mouse"` sebagai **nama kolom**, bukan teks. Hasilnya error `column "Mouse" does not exist`.
4. **Perbandingan teks peka huruf besar-kecil.** `'Mouse' = 'mouse'` hasilnya `false`, dan `LIKE` juga peka. Kalau ingin tidak peka, pakai `ILIKE` atau `lower()` (dibahas di bab 4).

| | MySQL | PostgreSQL |
| --- | --- | --- |
| `"teks"` | string (secara default) | **identifier** (nama kolom/tabel) |
| `` `nama` `` (backtick) | identifier | tidak dikenal |
| `'a' = 'A'` | true (karena collation `_ci`, artinya tidak peka huruf besar-kecil) | **false** |
| nama tabel huruf besar tanpa kutip | dipertahankan (di Linux jadi peka huruf besar-kecil) | diubah jadi huruf kecil |

Contoh aturan di atas:

```sql
SELECT * FROM products WHERE name = 'Mouse';  -- benar: kutip tunggal = teks
SELECT * FROM products WHERE name = "Mouse";  -- error: "Mouse" dianggap kolom
SELECT "name" FROM Products;                  -- jalan: sama dengan name, products
SELECT 'a' = 'A';                             -- false: peka huruf besar-kecil
```

**Gampangnya:** tulis semua nama tabel dan kolom dengan huruf kecil (`snake_case`), dan selalu pakai kutip tunggal untuk teks.

## Komentar

Dasarnya sama dengan MySQL. Baca di [MySQL bab 1, Pengantar, Database & Tipe Data](#mysql--pengantar), bagian *Komentar*.

Yang berbeda di PostgreSQL:

- `#` **bukan** komentar. Di MySQL `#` boleh dipakai, di PostgreSQL tidak. Pakai `--` atau `/* ... */`.
