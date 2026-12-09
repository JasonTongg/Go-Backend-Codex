Bab ini membahas cara membuat tabel, mengubah bentuknya, mengosongkan isinya, dan menghapusnya.

## `CREATE TABLE`

`CREATE TABLE` membuat tabel baru. Di dalam kurung kita tulis daftar kolom. Setiap kolom punya nama, tipe data, lalu atribut tambahan (misalnya wajib diisi atau tidak).

```sql
-- buat tabel produk: kode, nama, deskripsi, harga, stok, waktu dibuat
CREATE TABLE products (
    id          VARCHAR(10)   NOT NULL,
    name        VARCHAR(100)  NOT NULL,
    description TEXT,
    price       INT UNSIGNED  NOT NULL,
    quantity    INT UNSIGNED  NOT NULL DEFAULT 0,
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE = InnoDB;
```

Cara membaca contoh di atas:

- `id VARCHAR(10) NOT NULL`: kolom `id`, berisi teks maksimal 10 karakter, wajib diisi.
- `description TEXT`: tidak ada `NOT NULL`, jadi boleh kosong.
- `quantity ... DEFAULT 0`: kalau tidak diisi saat insert, otomatis bernilai 0.
- `PRIMARY KEY (id)`: kolom `id` menjadi **primary key**, yaitu tanda pengenal unik setiap baris (seperti NIK di KTP). Tidak boleh dobel dan tidak boleh kosong.
- `ENGINE = InnoDB`: memakai storage engine InnoDB (sebenarnya sudah default).

Primary key juga bisa ditulis langsung di samping kolomnya:

```sql
-- buat tabel kategori dengan id yang terisi otomatis
CREATE TABLE categories (
    id   INT NOT NULL AUTO_INCREMENT PRIMARY KEY,  -- id naik sendiri: 1, 2, 3, ...
    name VARCHAR(50) NOT NULL
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS categories (...); -- tidak error kalau tabel sudah ada
```

## Atribut kolom

Atribut adalah aturan tambahan yang ditempel ke kolom. Ini yang paling sering dipakai:

| Atribut | Fungsi |
| --- | --- |
| `NOT NULL` | kolom wajib diisi |
| `NULL` | boleh kosong (ini default kalau tidak ditulis apa-apa) |
| `DEFAULT nilai` | nilai otomatis kalau kolom tidak diisi saat insert |
| `AUTO_INCREMENT` | angka naik otomatis (1, 2, 3, ...). Kolomnya harus punya index (biasanya primary key), dan hanya boleh satu per tabel |
| `UNSIGNED` | angka tidak boleh negatif |
| `UNIQUE` | nilai tidak boleh dobel |
| `PRIMARY KEY` | tanda pengenal baris: unik dan `NOT NULL` |
| `DEFAULT CURRENT_TIMESTAMP` | diisi waktu sekarang saat insert |
| `ON UPDATE CURRENT_TIMESTAMP` | diperbarui otomatis ke waktu sekarang setiap baris di-update |
| `COMMENT 'teks'` | catatan untuk kolom |

Contoh beberapa atribut itu dalam satu tabel:

```sql
-- tabel admin: id otomatis, email unik, ada catatan kolom
CREATE TABLE admin (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY, -- 1, 2, 3, ...
    first_name  VARCHAR(50)  NOT NULL,          -- wajib diisi
    last_name   VARCHAR(50)  NULL,              -- boleh kosong
    email       VARCHAR(100) NULL UNIQUE,       -- tidak boleh dobel
    -- tidak bisa negatif, mulai dari 0, diberi catatan
    login_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'jumlah login'
) ENGINE = InnoDB;
```

Pola kolom waktu yang sangat umum. Hampir setiap tabel punya tiga kolom ini:

```sql
created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, -- waktu baris dibuat, terisi sendiri
-- waktu terakhir diubah, ikut berubah setiap kali baris di-update
updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
deleted_at TIMESTAMP NULL -- soft delete: NULL = belum dihapus
```

- `created_at`: kapan baris dibuat, terisi sendiri.
- `updated_at`: kapan terakhir diubah, ikut berubah sendiri setiap ada update.
- `deleted_at`: dipakai untuk **soft delete**, yaitu "menghapus" tanpa benar-benar menghapus. Barisnya tetap ada, hanya diberi tanda waktu. Selama `NULL`, artinya belum dihapus.

## `AUTO_INCREMENT` dan `LAST_INSERT_ID()`

Dengan `AUTO_INCREMENT`, kita tidak perlu mengisi `id` sendiri. Masalahnya, setelah insert kita sering perlu tahu id berapa yang baru dibuat (misalnya untuk menyimpan detail order). Untuk itu ada `LAST_INSERT_ID()`.

```sql
INSERT INTO admin (first_name, last_name) VALUES ('jason', 'tong'); -- id dibuat otomatis
SELECT LAST_INSERT_ID(); -- id yang baru dibuat oleh KONEKSI ini
```

- `LAST_INSERT_ID()` dihitung **per koneksi**. Jadi walaupun user lain juga sedang insert di saat yang sama, kita tetap mendapat id milik insert kita sendiri.
- Kalau insert banyak baris sekaligus, hasilnya adalah id **baris pertama** dari kumpulan itu.
- Angka yang sudah terpakai oleh insert yang gagal atau di-rollback tidak dipakai ulang. Jadi id bisa "loncat", misalnya 1, 2, 5. Itu normal, bukan bug.

## `ALTER TABLE`

`ALTER TABLE` mengubah bentuk tabel yang sudah ada, tanpa membuat ulang dari nol. Contohnya menambah kolom, menghapus kolom, atau mengganti nama.

```sql
-- tambah kolom (di akhir, setelah kolom tertentu, atau paling depan)
ALTER TABLE products ADD COLUMN category ENUM('Makanan','Minuman','Lain-Lain'); -- di akhir
ALTER TABLE products ADD COLUMN category VARCHAR(50) AFTER name; -- setelah kolom name
ALTER TABLE products ADD COLUMN code VARCHAR(10) FIRST;           -- paling depan

-- beberapa perubahan dalam satu perintah (lebih cepat untuk tabel besar)
ALTER TABLE users
    ADD COLUMN email      VARCHAR(100),
    ADD COLUMN balance    INT DEFAULT 0,
    ADD COLUMN birth_date DATE,
    ADD COLUMN married    BOOLEAN DEFAULT FALSE;

-- hapus kolom
ALTER TABLE products DROP COLUMN category;

-- ganti tipe / atribut kolom (definisi lengkap harus ditulis ulang)
ALTER TABLE user_logs MODIFY created_at BIGINT NOT NULL;

-- ganti nama kolom
ALTER TABLE users RENAME COLUMN name TO first_name;              -- nama saja, tipe tetap
ALTER TABLE users CHANGE name first_name VARCHAR(100) NOT NULL; -- ganti nama + tipe

-- ganti nama tabel
ALTER TABLE user RENAME TO users;
RENAME TABLE user TO users;       -- cara lain, hasilnya sama

-- tambah primary key ke tabel yang belum punya
ALTER TABLE category ADD PRIMARY KEY (id);

-- tambah / hapus constraint (detail di bab 7)
ALTER TABLE products ADD CONSTRAINT price_check CHECK (price >= 1000); -- harga min. 1000
ALTER TABLE products DROP CONSTRAINT price_check; -- hapus aturan itu (MySQL 8.0.19+)

-- tambah / hapus index (detail di bab 7)
ALTER TABLE products ADD INDEX name_index (name); -- percepat cari produk per nama
ALTER TABLE products DROP INDEX name_index;       -- hapus index itu lagi
```

| Klausa | Fungsi |
| --- | --- |
| `ADD COLUMN` | tambah kolom |
| `DROP COLUMN` | hapus kolom beserta datanya |
| `MODIFY` | ubah tipe/atribut, nama tetap |
| `CHANGE old new tipe` | ubah nama dan tipe sekaligus |
| `RENAME COLUMN a TO b` | ubah nama saja (MySQL 8) |
| `ADD CONSTRAINT`, `DROP CONSTRAINT` | constraint (bab 7) |
| `ADD INDEX`, `DROP INDEX` | index (bab 7) |

Catatan untuk `MODIFY`: definisi kolom harus ditulis **lengkap** lagi. Kalau aslinya `BIGINT NOT NULL` dan kita hanya menulis `BIGINT`, maka `NOT NULL`-nya hilang.

> **Jebakan:** `MODIFY` yang mengecilkan tipe bisa memotong atau merusak data lama. Contohnya `VARCHAR(100)` ke `VARCHAR(20)` (teks panjang terpotong), atau `TIMESTAMP` ke `BIGINT`. Di strict mode, MySQL akan menolak kalau data lama tidak muat. Cek dulu datanya, atau kosongkan tabel.

## Menghapus data vs menghapus tabel

Ada beberapa cara "menghapus", dan efeknya beda jauh. Bedakan antara menghapus **isi** tabel dan menghapus **tabelnya**.

| Perintah | Efek | Bisa di-rollback? | `AUTO_INCREMENT` |
| --- | --- | --- | --- |
| `DELETE FROM t;` | hapus semua baris satu per satu, trigger `DELETE` jalan | ya | lanjut dari angka terakhir |
| `DELETE FROM t WHERE ...;` | hapus baris yang cocok saja | ya | lanjut |
| `TRUNCATE TABLE t;` | kosongkan tabel dengan cara membuat ulang. Sangat cepat, trigger tidak jalan | **tidak** (langsung tersimpan permanen, disebut implicit commit) | **kembali ke 1** |
| `DROP TABLE t;` | hapus tabel beserta bentuk dan datanya | **tidak** | – |

Contoh: tabel berisi baris dengan id 1 sampai 10. Setelah `DELETE FROM t;`, insert berikutnya mendapat id 11. Setelah `TRUNCATE TABLE t;`, insert berikutnya mendapat id 1.

`TRUNCATE` ditolak kalau tabel ini dirujuk oleh foreign key dari tabel lain.

## Tabel sementara dan salinan

Kadang kita butuh tabel bantuan untuk sementara, atau ingin membuat cadangan sebelum mengubah data besar-besaran.

- **Temporary table**: tabel yang hanya hidup selama koneksi ini. Saat koneksi ditutup, tabelnya hilang sendiri.
- **Salinan tabel**: `LIKE` menyalin bentuknya saja (tanpa data), lalu `INSERT ... SELECT` menyalin datanya.

```sql
-- simpan total belanja per user ke tabel bantuan
-- hanya hidup selama koneksi ini, hilang otomatis
CREATE TEMPORARY TABLE tmp_report AS
SELECT user_id, SUM(total_amount) AS total FROM orders GROUP BY user_id;

-- salin struktur saja (termasuk index)
CREATE TABLE products_backup LIKE products;

-- salin data
INSERT INTO products_backup SELECT * FROM products;
```

`CREATE TABLE ... LIKE` + `INSERT ... SELECT` adalah cara cepat membuat backup sebelum menjalankan perubahan besar.
