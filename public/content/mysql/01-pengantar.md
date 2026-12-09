**MySQL** adalah **database relasional** (RDBMS). Artinya, data disimpan di **tabel** yang terdiri dari baris dan kolom, mirip lembar Excel. Tabel yang satu bisa terhubung ke tabel lain lewat kolom penghubung yang disebut **key**. Untuk membaca dan mengubah data, kita memakai bahasa bernama **SQL**.

Catatan ini memakai **MySQL 8** dengan **InnoDB**. InnoDB adalah **storage engine**, yaitu "mesin" di dalam MySQL yang benar-benar menyimpan data ke disk. InnoDB sudah jadi default sejak MySQL 5.5, jadi biasanya tidak perlu diatur.

**Dipakai untuk:** hampir semua aplikasi backend yang datanya rapi dan harus selalu benar. Contohnya data user, produk, order, pembayaran, dan saldo.

## Kelompok perintah SQL

Perintah SQL banyak, tapi bisa dikelompokkan menurut tugasnya. Nama kelompok ini sering muncul di artikel dan dokumentasi, jadi cukup tahu artinya.

| Kelompok | Kepanjangan | Perintah | Untuk |
| --- | --- | --- | --- |
| DDL | Data Definition Language | `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME` | mengatur **bentuk**: database, tabel, index |
| DML | Data Manipulation Language | `INSERT`, `UPDATE`, `DELETE` | mengubah **isi** data |
| DQL | Data Query Language | `SELECT` | membaca data |
| DCL | Data Control Language | `GRANT`, `REVOKE` | hak akses (siapa boleh apa) |
| TCL | Transaction Control Language | `START TRANSACTION`, `COMMIT`, `ROLLBACK`, `SAVEPOINT` | transaksi |

Gampangnya: DDL mengurus "wadahnya", DML dan DQL mengurus "isinya".

## Masuk ke MySQL

Sebelum menjalankan SQL, kita perlu masuk (connect) ke server MySQL lewat terminal. `-u` adalah nama user, `-p` artinya password akan ditanya, `-h` alamat server, dan `-P` nomor port.

```bash
mysql -u root -p                     # lokal, password ditanya
mysql -h 127.0.0.1 -P 3306 -u root -p belajar_mysql  # langsung buka belajar_mysql
docker exec -it mysql mysql -u root -p  # masuk ke MySQL di container Docker
```

## Database

Satu server MySQL bisa berisi banyak **database**. Satu database adalah kumpulan tabel untuk satu aplikasi, misalnya `belajar_mysql`. Sebelum membuat tabel, pilih dulu database mana yang dipakai dengan `USE`.

```sql
SHOW DATABASES;        -- lihat semua database di server

CREATE DATABASE belajar_mysql;   -- buat database baru
-- buat hanya kalau belum ada, jadi tidak error kalau sudah ada
CREATE DATABASE IF NOT EXISTS belajar_mysql
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;  -- bisa simpan semua huruf + emoji

USE belajar_mysql;      -- pilih database aktif
SELECT DATABASE();      -- cek database aktif

DROP DATABASE belajar_mysql;           -- hapus beserta SEMUA tabelnya
DROP DATABASE IF EXISTS belajar_mysql; -- hapus, tapi tidak error kalau tidak ada
```

**Hati-hati:** `DROP DATABASE` menghapus database beserta **semua** tabel dan datanya.

**Pakai `utf8mb4`, bukan `utf8`.** `CHARACTER SET` menentukan huruf apa saja yang bisa disimpan. Di MySQL, `utf8` hanya memakai 3 byte per karakter, jadi tidak bisa menyimpan emoji. `utf8mb4` memakai sampai 4 byte dan bisa menyimpan semuanya. Di MySQL 8, `utf8mb4` sudah menjadi default.

## Melihat struktur

Perintah-perintah ini dipakai untuk "mengintip" isi database: tabel apa saja yang ada, kolomnya apa, dan index-nya apa.

```sql
SHOW TABLES;                -- daftar tabel di database aktif
DESCRIBE products;          -- lihat kolom dan tipenya (sama dengan DESC products;)
SHOW COLUMNS FROM products; -- sama seperti DESCRIBE
SHOW CREATE TABLE products; -- perintah CREATE lengkap, termasuk constraint dan index
SHOW INDEX FROM products;   -- lihat index apa saja di tabel ini
```

`SHOW CREATE TABLE` paling berguna saat butuh nama constraint yang dibuat otomatis oleh MySQL. Contohnya sebelum menghapus foreign key, karena menghapusnya harus pakai nama.

## Tipe data yang sering dipakai

Setiap kolom harus punya **tipe data**, yaitu jenis isi yang boleh disimpan: angka, teks, tanggal, dan seterusnya. Memilih tipe yang pas membuat data lebih hemat tempat dan lebih sulit salah isi.

### Angka

| Tipe | Ukuran | Rentang / catatan |
| --- | --- | --- |
| `TINYINT` | 1 byte | -128 s/d 127 (`UNSIGNED`: 0–255) |
| `INT` | 4 byte | sekitar ±2,1 miliar (`UNSIGNED`: 0–4,2 miliar) |
| `BIGINT` | 8 byte | sangat besar, cocok untuk ID tabel besar dan nominal rupiah dalam satuan terkecil |
| `DECIMAL(p,s)` | bervariasi | angka **pasti**. `p` = jumlah digit total, `s` = jumlah digit di belakang koma. `DECIMAL(15,2)` → 13 digit + 2 desimal |
| `FLOAT`, `DOUBLE` | 4 / 8 byte | angka perkiraan (floating point), bisa sedikit meleset |

Contoh pemakaiannya sebagai tipe kolom (potongan isi `CREATE TABLE`, dibahas di bab 2):

```sql
-- kolom angka di tabel products
id        BIGINT UNSIGNED,  -- id produk, muat angka sangat besar
min_order TINYINT UNSIGNED, -- minimal beli: 0–255 sudah cukup
quantity  INT UNSIGNED,     -- stok produk, tidak bisa negatif
price     DECIMAL(15,2),    -- harga pasti: 13 digit + 2 desimal
rating    FLOAT,            -- rata-rata ulasan, boleh sedikit meleset
weight_kg DOUBLE            -- berat perkiraan, lebih teliti dari FLOAT
```

`UNSIGNED` artinya "tanpa tanda minus": angka tidak bisa negatif, dan sebagai gantinya batas atasnya jadi dua kali lipat. Cocok untuk ID, stok, dan harga.

> **Uang selalu pakai `DECIMAL` atau `BIGINT`** (dalam satuan terkecil, misalnya sen), **jangan `FLOAT`/`DOUBLE`**. Floating point menyimpan angka secara perkiraan. Contohnya `0.1 + 0.2` hasilnya bukan tepat `0.3`. Untuk uang, selisih sekecil apa pun tetap masalah.

### Teks

| Tipe | Panjang maksimal | Catatan |
| --- | --- | --- |
| `CHAR(n)` | n karakter, selalu diisi penuh | cocok untuk panjang yang selalu sama: kode negara, `last_four` kartu |
| `VARCHAR(n)` | n karakter | paling umum: nama, email |
| `TEXT` | sekitar 64 KB | deskripsi, isi artikel. Tidak bisa punya `DEFAULT` biasa |
| `MEDIUMTEXT`, `LONGTEXT` | 16 MB / 4 GB | konten sangat panjang |
| `ENUM('a','b')` | satu nilai dari daftar | status: `ENUM('pending','success','failed')` |

Contoh pemakaiannya:

```sql
-- kolom teks di tabel products
origin_country CHAR(2),        -- kode negara asal, selalu 2 huruf: 'ID'
name           VARCHAR(100),   -- nama produk, tipe teks paling umum
description    TEXT,           -- deskripsi produk
detail_page    MEDIUMTEXT,     -- isi halaman detail yang sangat panjang
raw_import     LONGTEXT,       -- data mentah hasil impor, sampai 4 GB
status         ENUM('active','inactive') -- hanya boleh salah satu nilai ini
```

Gampangnya: kalau ragu, pakai `VARCHAR`. Pakai `TEXT` hanya untuk tulisan panjang.

### Waktu

| Tipe | Contoh | Catatan |
| --- | --- | --- |
| `DATE` | `2026-03-01` | tanggal saja |
| `TIME` | `14:30:00` | jam saja |
| `DATETIME` | `2026-03-01 14:30:00` | disimpan apa adanya, tanpa zona waktu |
| `TIMESTAMP` | `2026-03-01 14:30:00` | disimpan sebagai UTC, lalu saat dibaca diubah ke zona waktu (`time_zone`) koneksi yang membaca. Hanya sampai tahun 2038 |
| `YEAR` | `2026` | tahun saja |

Contoh pemakaiannya:

```sql
-- kolom waktu di tabel merchants
joined_date  DATE,       -- tanggal gabung saja: '2026-03-01'
open_time    TIME,       -- jam buka toko saja: '08:00:00'
verified_at  DATETIME,   -- disimpan apa adanya, tanpa zona waktu
created_at   TIMESTAMP,  -- disimpan UTC, dibaca sesuai time_zone koneksi
founded_year YEAR        -- tahun berdiri saja: 2026
```

Bedanya `DATETIME` dan `TIMESTAMP`: `DATETIME` seperti mencatat jam di kertas, apa yang ditulis itulah yang dibaca. `TIMESTAMP` menyesuaikan zona waktu, jadi koneksi yang memakai zona waktu Jakarta dan koneksi yang memakai zona waktu London akan melihat jam yang berbeda untuk momen yang sama.

### Lainnya

| Tipe | Catatan |
| --- | --- |
| `BOOLEAN` / `BOOL` | sebenarnya `TINYINT(1)`. `TRUE` = 1, `FALSE` = 0 |
| `JSON` | dokumen JSON yang dicek dulu formatnya. Dibahas di bab 11 |
| `BLOB` | data biner (isi file). File besar lebih baik disimpan di object storage, database cukup menyimpan URL-nya |

Contoh pemakaiannya:

```sql
-- kolom lain di tabel users
is_active BOOLEAN,  -- TRUE / FALSE, disimpan sebagai 1 / 0
married   BOOL,     -- nama lain BOOLEAN
settings  JSON,     -- pengaturan user dalam format JSON (bab 11)
avatar    BLOB      -- gambar kecil. File besar: simpan URL-nya saja
```

## Komentar

Komentar adalah catatan di dalam SQL yang tidak dijalankan.

```sql
-- komentar satu baris (wajib ada spasi setelah --)
# komentar satu baris gaya MySQL
/* komentar
   beberapa baris */
```

## Huruf besar-kecil

Di MySQL, ada yang peka huruf besar-kecil dan ada yang tidak. Ini sering bikin bingung, jadi berikut daftarnya:

- **Keyword SQL tidak peka.** `SELECT` sama dengan `select`.
- **Nama tabel dan database peka di Linux**, tapi tidak di Windows dan macOS (diatur oleh setting `lower_case_table_names`). Contoh masalahnya: tabel `Categories` dibuat di Windows, lalu dipindah ke server Linux. Query yang menulis `categories` (huruf kecil) tidak akan menemukan tabelnya. Supaya aman, biasakan nama tabel huruf kecil semua dengan `snake_case` (kata dipisah garis bawah).
- **Nama kolom tidak peka.**
- **Perbandingan teks biasanya tidak peka.** Penyebabnya **collation**, yaitu aturan cara membandingkan dan mengurutkan teks. Collation default berakhiran `_ci` (case insensitive = tidak peduli huruf besar-kecil). Jadi `WHERE language = 'in_id'` tetap cocok dengan `'in_ID'`.

## Konvensi penamaan yang umum

MySQL tidak mewajibkan nama tertentu. Tapi nama yang konsisten memudahkan membaca, apalagi saat tabel sudah puluhan.

| Objek | Contoh |
| --- | --- |
| tabel | `orders`, `order_details` (jamak atau tunggal, asal konsisten) |
| primary key | `id` |
| foreign key | `user_id`, `product_id` |
| constraint FK | `fk_orders_users` |
| index | `idx_orders_status`, `idx_payments_merchant_status` |
| view | `vw_rekap_penjualan` |
| procedure / function / trigger | `sp_create_order`, `fn_net_amount`, `trg_log_price_change` |
