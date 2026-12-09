Bab ini membahas dua hal yang penting saat aplikasi mulai dipakai sungguhan (production):

- **User dan hak akses**: membuat akun database terpisah untuk setiap keperluan, dan membatasi apa yang boleh dilakukan setiap akun. Tujuannya, kalau satu akun bocor atau aplikasinya punya bug, kerusakannya terbatas.
- **`EXPLAIN`**: melihat **bagaimana** MySQL akan menjalankan sebuah query, terutama apakah query itu memakai index atau membaca seluruh tabel. Ini alat utama untuk mencari tahu kenapa query lambat.

## User database

Di MySQL, user dikenali dari **nama dan host** sekaligus. **Host** adalah dari mana user itu boleh terhubung (komputer yang sama, alamat IP tertentu, atau dari mana saja). Jadi `'jason'@'localhost'` dan `'jason'@'%'` adalah **dua user yang berbeda**, walaupun namanya sama.

| Host | Artinya |
| --- | --- |
| `'localhost'` | hanya dari komputer yang sama dengan server MySQL |
| `'%'` | dari mana saja |
| `'10.0.%'` | dari alamat IP yang diawali `10.0.` |

```sql
CREATE USER 'jason'@'localhost' IDENTIFIED BY 'password-kuat';    -- hanya dari mesin yang sama
CREATE USER 'app'@'%' IDENTIFIED BY 'password-kuat';              -- dari host mana saja
CREATE USER 'app'@'10.0.%' IDENTIFIED BY 'password-kuat';         -- dari jaringan 10.0.x.x

ALTER USER 'app'@'%' IDENTIFIED BY 'password-baru';   -- ganti password user app
RENAME USER 'app'@'%' TO 'api'@'%';                    -- ganti nama user app menjadi api
DROP USER 'jason'@'localhost';                         -- hapus user jason

SELECT user, host FROM mysql.user;   -- lihat daftar semua user beserta host-nya
SELECT CURRENT_USER();               -- lihat user yang sedang kita pakai
```

**Jebakan:** saat `DROP USER`, `SHOW GRANTS`, atau `REVOKE`, nama **dan** host harus sama persis dengan saat user dibuat. Salah ketik host (misalnya `'loclahost'`) menghasilkan error *no such grant* atau *operation failed*.

## `GRANT` dan `REVOKE`

User baru belum boleh melakukan apa-apa. Hak akses diberikan dengan `GRANT` dan dicabut dengan `REVOKE`.

```sql
-- hanya baca di satu database
GRANT SELECT ON belajar_mysql.* TO 'jason'@'localhost';

-- CRUD di satu database
GRANT SELECT, INSERT, UPDATE, DELETE ON belajar_mysql.* TO 'app'@'%';

-- satu tabel saja
GRANT SELECT ON belajar_mysql.products TO 'report'@'%';

-- kolom tertentu saja
GRANT SELECT (id, name, price) ON belajar_mysql.products TO 'report'@'%';

-- menjalankan procedure
GRANT EXECUTE ON PROCEDURE belajar_mysql.sp_create_new_order TO 'app'@'%';

-- semua hak di satu database (untuk user migration, bukan user aplikasi)
GRANT ALL PRIVILEGES ON belajar_mysql.* TO 'migrator'@'%';

SHOW GRANTS FOR 'app'@'%';   -- lihat hak apa saja yang dimiliki user app

REVOKE DELETE ON belajar_mysql.* FROM 'app'@'%';      -- cabut hak hapus data dari user app
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'app'@'%';   -- cabut semua hak user app
```

Hak akses bisa diberikan di beberapa tingkat, dari yang paling luas sampai paling sempit:

| Level | Penulisan |
| --- | --- |
| semua database | `*.*` |
| satu database | `nama_db.*` |
| satu tabel | `nama_db.nama_tabel` |
| kolom | `SELECT (kol1, kol2) ON db.tabel` |

Hak akses yang sering dipakai: `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP`, `INDEX`, `CREATE VIEW`, `EXECUTE`, `TRIGGER`, `EVENT`.

Di MySQL 8, `GRANT` **langsung berlaku**. `FLUSH PRIVILEGES` hanya diperlukan kalau tabel `mysql.user` diubah langsung dengan `INSERT`/`UPDATE` (dan itu sebaiknya tidak dilakukan).

### Role

**Role** adalah kumpulan hak akses yang diberi nama. Daripada memberi hak yang sama satu per satu ke banyak user, buat satu role, lalu berikan role itu ke user-user tersebut. Mirip "jabatan": semua orang dengan jabatan yang sama punya akses yang sama.

```sql
CREATE ROLE 'read_only';                         -- buat role bernama read_only
GRANT SELECT ON belajar_mysql.* TO 'read_only';   -- role ini hanya boleh membaca belajar_mysql
GRANT 'read_only' TO 'jason'@'localhost';         -- berikan role itu ke user jason
SET DEFAULT ROLE ALL TO 'jason'@'localhost';      -- aktifkan role otomatis saat jason login
```

`SET DEFAULT ROLE` membuat role itu langsung aktif setiap kali user login.

### Prinsip hak akses minimum

Artinya: beri setiap user **hanya** hak yang benar-benar dibutuhkan, tidak lebih.

- Aplikasi jangan memakai `root`.
- User aplikasi cukup `SELECT, INSERT, UPDATE, DELETE` (+ `EXECUTE` kalau memakai procedure).
- Migration (`CREATE`, `ALTER`, `DROP`) memakai user terpisah.
- User untuk laporan/analitik cukup `SELECT`, sebaiknya terhubung ke replica (salinan database khusus baca).
- Batasi host kalau bisa, jangan selalu `'%'`.

Contohnya, kalau user aplikasi tidak punya hak `DROP`, maka bug atau serangan SQL injection lewat aplikasi tidak bisa menghapus tabel.

## `EXPLAIN`

`EXPLAIN` menampilkan **rencana** MySQL untuk menjalankan sebuah query, tanpa benar-benar menjalankannya. Cukup tambahkan `EXPLAIN` di depan query.

Dari hasilnya kita bisa tahu: apakah MySQL memakai index, atau membaca semua baris satu per satu (lambat untuk tabel besar).

```sql
-- lihat cara MySQL mencari produk ini: pakai index atau baca semua baris
EXPLAIN SELECT * FROM products WHERE name = 'Mouse Wireless';
```

Hasil **sebelum** ada index di kolom `name`:

| id | select_type | table | type | possible_keys | key | rows | Extra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIMPLE | products | ALL | NULL | NULL | 6 | Using where |

`type = ALL` dan `key = NULL` artinya MySQL membaca **semua** baris (6 baris) untuk mencari yang namanya cocok.

Setelah `CREATE INDEX idx_products_name ON products(name)`:

| id | select_type | table | type | possible_keys | key | rows | Extra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIMPLE | products | ref | idx_products_name | idx_products_name | 1 | NULL |

Sekarang `key` berisi nama index, dan `rows` hanya 1. MySQL langsung menemukan barisnya lewat index, seperti mencari kata lewat indeks di belakang buku.

### Kolom yang paling penting

| Kolom | Arti |
| --- | --- |
| `type` | cara mengakses tabel (lihat tabel berikut). Paling penting |
| `possible_keys` | index yang mungkin dipakai |
| `key` | index yang **benar-benar** dipilih. `NULL` = tidak pakai index |
| `key_len` | berapa byte index yang dipakai. Berguna untuk tahu berapa kolom composite index (index gabungan beberapa kolom) yang terpakai |
| `rows` | perkiraan jumlah baris yang dibaca |
| `filtered` | perkiraan persen baris yang lolos kondisi |
| `Extra` | info tambahan |

### Nilai `type` dari terbaik ke terburuk

| `type` | Arti |
| --- | --- |
| `const` / `system` | paling banyak satu baris, lewat primary key atau unique: `WHERE id = 1` |
| `eq_ref` | join yang mencocokkan tepat satu baris lewat primary/unique key |
| `ref` | pencarian lewat index non-unik: `WHERE status = 'PAID'` |
| `range` | rentang lewat index: `BETWEEN`, `>`, `IN`, `LIKE 'abc%'` |
| `index` | membaca **seluruh index** (lebih kecil dari tabel, tapi tetap semua) |
| `ALL` | **full table scan**: membaca semua baris. Tanda bahaya di tabel besar |

Gampangnya: kalau melihat `ALL` di tabel yang besar, itu tanda perlu index.

### `Extra` yang perlu diperhatikan

| Nilai | Arti |
| --- | --- |
| `Using index` | bagus: semua kolom yang dibutuhkan ada di index (*covering index*), tidak perlu membaca tabel |
| `Using where` | kondisi `WHERE` difilter setelah membaca baris |
| `Using filesort` | hasil diurutkan terpisah karena `ORDER BY` tidak bisa memakai index. Lambat untuk data besar |
| `Using temporary` | butuh tabel sementara, biasanya karena `GROUP BY`/`DISTINCT`. Lambat untuk data besar |

### `EXPLAIN ANALYZE`

Ada di MySQL 8.0.18+. Bedanya dengan `EXPLAIN` biasa: `EXPLAIN ANALYZE` **benar-benar menjalankan** query, lalu menampilkan waktu dan jumlah baris **sebenarnya** di setiap langkah (bukan perkiraan).

```sql
-- jalankan query sungguhan, lalu tampilkan waktu dan jumlah baris aslinya
EXPLAIN ANALYZE
SELECT * FROM payments WHERE merchant_id = 1 AND status = 'success';
```

- `EXPLAIN ANALYZE` hanya mendukung `SELECT`, `TABLE`, dan `UPDATE`/`DELETE` multi-tabel.
- Karena query benar-benar dijalankan, jangan memakainya untuk query yang mengubah data di production.

## Hal yang membuat index tidak terpakai

Index sudah dibuat, tapi `EXPLAIN` tetap menunjukkan `ALL`? Biasanya karena salah satu penyebab ini:

| Penyebab | Contoh lambat | Perbaikan |
| --- | --- | --- |
| fungsi di kolom | `WHERE YEAR(created_at) = 2026` | `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'` |
| hitungan di kolom | `WHERE price * 1.1 > 100000` | `WHERE price > 100000 / 1.1` |
| wildcard di depan | `WHERE name LIKE '%ayam'` | fulltext index, atau `LIKE 'ayam%'` kalau cukup |
| tipe tidak cocok (kolom `sku` bertipe `VARCHAR`) | `WHERE sku = 1001` | `WHERE sku = '1001'` |
| kolom kiri composite index tidak dipakai | index `(merchant_id, status)`, query `WHERE status = ?` | tambah index yang dimulai dengan `status`, atau sertakan `merchant_id` |
| `OR` antar kolom berbeda | `WHERE email = ? OR phone = ?` | `UNION` dari dua query yang masing-masing memakai index |
| index salah tabel | index di `merchants(id, status, created_at)` untuk query `payments` | index harus di tabel yang difilter: `payments(merchant_id, status, created_at)` |

Pola umumnya: index tersimpan berdasarkan **nilai asli kolom**. Kalau kolomnya "diolah" dulu (dibungkus fungsi, dihitung, atau diubah tipenya), MySQL tidak bisa memakai index itu dan harus memeriksa setiap baris.

## Langkah menganalisis query lambat

1. Aktifkan *slow query log* (`slow_query_log = ON`, `long_query_time = 1`). MySQL akan mencatat setiap query yang butuh lebih dari 1 detik.
2. Jalankan `EXPLAIN` untuk query itu, lalu cari tanda bahaya: `type = ALL`, `key = NULL`, `rows` yang besar, `Using filesort`, `Using temporary`.
3. Tambah atau ubah index sesuai kolom di `WHERE`, `JOIN`, dan `ORDER BY`.
4. Jalankan `EXPLAIN` lagi untuk memastikan index terpakai, lalu ukur dengan `EXPLAIN ANALYZE`.
5. Hapus index yang tidak terpakai, karena setiap index memperlambat insert dan update.
