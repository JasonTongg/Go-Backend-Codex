Bab ini membahas dua hal yang berbeda cukup jauh dari MySQL:

1. **Keamanan akses**: siapa boleh masuk ke database, dari mana, dan boleh melakukan apa. PostgreSQL mengelola user sebagai **role**, mengatur siapa boleh konek lewat file `pg_hba.conf`, dan butuh hak akses di level schema dan sequence yang tidak ada di MySQL.
2. **`EXPLAIN`**: cara melihat bagaimana PostgreSQL menjalankan sebuah query, supaya tahu kenapa query lambat.

## Role

Di PostgreSQL, **user dan group sama-sama disebut role**. Bedanya cuma satu: user adalah role yang punya hak `LOGIN` (boleh masuk). Role tanpa `LOGIN` dipakai sebagai "group", yaitu wadah kumpulan hak akses yang bisa diberikan ke banyak user sekaligus.

Analogi: role `readonly` seperti jabatan "staf laporan" di kantor. Jabatan itu sendiri tidak bisa login. Tapi siapa pun yang diberi jabatan itu otomatis mendapat semua hak aksesnya.

```sql
CREATE ROLE app LOGIN PASSWORD 'password-kuat';     -- buat user app yang boleh login
CREATE USER app PASSWORD 'password-kuat';           -- sama dengan baris di atas (LOGIN otomatis)
CREATE ROLE readonly NOLOGIN;                        -- role "group" untuk dikumpulkan hak aksesnya

ALTER ROLE app PASSWORD 'password-baru';             -- ganti password
ALTER ROLE app VALID UNTIL '2027-01-01';             -- password tidak berlaku lagi setelah tanggal ini
ALTER ROLE app CONNECTION LIMIT 20;                  -- maksimal 20 koneksi bersamaan
DROP ROLE app;                                       -- hapus role

\du                                                  -- psql: daftar role
SELECT rolname, rolsuper, rolcanlogin FROM pg_roles; -- semua role: superuser? boleh login?
SELECT current_user;                                 -- role yang sedang dipakai sekarang
```

**Beda dengan MySQL:** di MySQL, user terikat ke host, misalnya `'app'@'%'` dan `'app'@'localhost'` bisa jadi dua user berbeda. Di PostgreSQL, role **tidak** terikat ke host. Pengaturan "boleh konek dari mana" dipindah ke file `pg_hba.conf`.

## `pg_hba.conf`: siapa boleh konek dari mana

**Masalah yang diselesaikan:** walaupun user dan password-nya benar, kita mungkin tidak ingin semua orang dari semua alamat IP bisa mencoba konek. `pg_hba.conf` adalah "daftar tamu" di pintu depan database: siapa, ke database mana, dari alamat mana, dan dengan cara verifikasi apa.

Analogi: seperti satpam gedung yang memegang daftar. "Karyawan kantor A dari lantai 3 boleh masuk dengan kartu. Tamu dari luar ditolak."

Lokasi file ini ada di folder data, misalnya:

- Windows: `C:\Program Files\PostgreSQL\18\data\pg_hba.conf`
- Debian/Ubuntu: `/etc/postgresql/18/main/pg_hba.conf` (di sana file konfigurasi dipisah dari folder data)

Untuk tahu lokasi pastinya, jalankan `SHOW hba_file;`.

Setiap baris adalah satu aturan. Aturan dibaca **dari atas ke bawah**, dan **aturan pertama yang cocok** yang dipakai. Aturan di bawahnya tidak dilihat lagi.

```text
# TYPE   DATABASE   USER     ADDRESS          METHOD
local    all        all                       scram-sha-256   # mesin yang sama: pakai password
host     all        all      127.0.0.1/32     scram-sha-256   # localhost IPv4: pakai password
host     all        all      ::1/128          scram-sha-256   # localhost IPv6: pakai password
host     belajar    app      10.0.0.0/24      scram-sha-256   # app dari jaringan internal
host     all        all      0.0.0.0/0        reject          # selain itu: tolak
```

Cara membaca contoh di atas, baris per baris:

1. Koneksi lewat socket lokal (di mesin yang sama): semua database, semua user, pakai password.
2. Koneksi TCP dari `127.0.0.1` (localhost IPv4): pakai password.
3. Koneksi TCP dari `::1` (localhost IPv6): pakai password.
4. User `app` ke database `belajar` dari jaringan `10.0.0.0/24` (alamat `10.0.0.0` sampai `10.0.0.255`): pakai password.
5. Semua koneksi lain dari mana pun: **tolak**.

| Kolom | Isi |
| --- | --- |
| TYPE | `local` (unix socket, koneksi dari mesin yang sama), `host` (TCP, lewat jaringan), `hostssl` (TCP wajib SSL) |
| DATABASE / USER | nama, `all`, atau beberapa dipisah koma |
| ADDRESS | rentang IP dalam format CIDR (`127.0.0.1/32` = satu alamat, `0.0.0.0/0` = semua alamat) |
| METHOD | `scram-sha-256` (password, disarankan), `md5` (lama), `trust` (**tanpa password**, jangan di server), `reject` (tolak), `peer` (user OS di Linux) |

Supaya PostgreSQL bisa diakses dari luar mesin (misalnya dari container Docker atau WSL), **dua** hal harus diatur:

1. `postgresql.conf`: `listen_addresses = '*'`. Default-nya hanya `localhost`, jadi PostgreSQL bahkan tidak "mendengar" koneksi dari luar. Perubahan ini butuh **restart**.
2. `pg_hba.conf`: tambah baris `host` untuk alamat klien. Cukup **reload** (tanpa restart): `SELECT pg_reload_conf();`.

Kalau aturannya belum ada, error yang biasa muncul:

```text
no pg_hba.conf entry for host "172.17.0.2", user "app", database "belajar"
```

Artinya: "tidak ada baris di daftar tamu yang cocok untuk kombinasi alamat, user, dan database ini".

## Hak akses

Di MySQL, `GRANT SELECT ON db.* TO user` biasanya sudah cukup. Di PostgreSQL ada **beberapa lapis pintu**, dan user harus punya kunci di setiap lapis:

| Urutan | Hak | Di tingkat | Ibarat |
| --- | --- | --- | --- |
| 1 | `CONNECT` | database | pintu gedung |
| 2 | `USAGE` | schema | pintu lantai |
| 3 | `SELECT`, `INSERT`, ... | tabel dan sequence | pintu ruangan |

Kalau satu lapis tidak diberi, user tetap ditolak walaupun lapis lain sudah diberi. Contohnya, punya `SELECT` di tabel tapi tidak punya `USAGE` di schema-nya: tetap `permission denied`.

```sql
-- user aplikasi: CRUD di schema public
GRANT CONNECT ON DATABASE belajar TO app;                  -- boleh konek ke database belajar
GRANT USAGE ON SCHEMA public TO app;                       -- boleh masuk ke schema public
-- boleh baca, tambah, ubah, hapus data di semua tabel yang ada sekarang
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app;      -- perlu untuk kolom SERIAL
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO app;    -- boleh memanggil semua function

-- tabel yang dibuat NANTI juga otomatis dapat hak akses
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app;   -- untuk tabel baru
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO app;                 -- untuk sequence baru

-- role read-only, lalu berikan ke user
GRANT USAGE ON SCHEMA public TO readonly;                  -- role readonly boleh masuk schema
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly;   -- dan hanya boleh membaca tabel
GRANT readonly TO report_user;                             -- report_user dapat semua hak readonly

-- kolom tertentu
GRANT SELECT (id, name, price) ON products TO report_user;  -- hanya boleh baca 3 kolom ini

REVOKE DELETE ON ALL TABLES IN SCHEMA public FROM app;      -- cabut hak hapus dari app
\dp products                                        -- psql: lihat hak akses tabel
```

Hal yang sering terlewat saat pindah dari MySQL:

- **`GRANT ... ON ALL TABLES` hanya berlaku untuk tabel yang sudah ada saat itu.** Tabel baru yang dibuat migration nanti **tidak ikut**. Supaya tabel baru otomatis dapat hak akses, atur dengan `ALTER DEFAULT PRIVILEGES`. Catatan: default privileges hanya berlaku untuk objek yang dibuat oleh role yang menjalankan perintah itu (atau role yang disebut dengan `FOR ROLE`). Jadi kalau migration dijalankan oleh role `migrator`, `ALTER DEFAULT PRIVILEGES` juga harus dijalankan oleh `migrator` (atau memakai `FOR ROLE migrator`).
- **Kolom `SERIAL` butuh hak di sequence-nya.** `SERIAL` mengambil nomor berikutnya dari sebuah sequence (penghitung nomor urut). Kalau user tidak punya hak di sequence itu, insert gagal dengan `permission denied for sequence products_id_seq`. Kolom identity (`GENERATED ... AS IDENTITY`) tidak butuh hak ini.
- **Sejak PostgreSQL 15, user biasa tidak bisa membuat tabel di schema `public`**, kecuali diberi `GRANT CREATE ON SCHEMA public`.
- **Pemilik objek (owner) selalu punya semua hak** atas objek itu. Biasakan tabel dimiliki role migration, bukan role aplikasi. Dengan begitu, kalau aplikasi diretas, penyerang tidak bisa `DROP TABLE`.

### Row Level Security (bonus, boleh dilewati dulu)

**Row Level Security (RLS)** membatasi **baris mana** yang boleh dilihat setiap user. Contohnya, user 5 hanya boleh melihat order miliknya sendiri, walaupun query-nya `SELECT * FROM orders` tanpa `WHERE`. PostgreSQL otomatis menambahkan filter dari policy.

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;   -- aktifkan pembatasan per baris di orders
-- policy: user hanya melihat order dengan user_id miliknya
CREATE POLICY orders_owner ON orders
    USING (user_id = current_setting('app.user_id', true)::bigint);  -- true: NULL kalau belum di-set, bukan error
-- aplikasi menjalankan: SET app.user_id = '5'; lalu SELECT * FROM orders hanya melihat order user 5
-- catatan: pemilik tabel dan superuser melewati policy, kecuali ALTER TABLE orders FORCE ROW LEVEL SECURITY
```

## `EXPLAIN`

**Untuk apa:** saat query lambat, kita perlu tahu **bagaimana** PostgreSQL menjalankannya. Apakah membaca seluruh tabel? Apakah memakai index? `EXPLAIN` menampilkan "rencana kerja" PostgreSQL untuk sebuah query.

Beda dengan MySQL: `EXPLAIN` di MySQL menampilkan **tabel**. `EXPLAIN` di PostgreSQL menampilkan **pohon rencana** (plan tree): langkah-langkah yang bersarang, ditandai dengan indentasi. Cara membacanya: mulai dari bagian yang **paling menjorok ke dalam**, karena langkah itu yang dikerjakan lebih dulu, lalu hasilnya naik ke langkah di atasnya.

```sql
EXPLAIN SELECT * FROM products WHERE name = 'Mouse Wireless';  -- lihat rencana, query tidak dijalankan
```

Hasilnya adalah rencana kerja PostgreSQL untuk query itu:

```text
Seq Scan on products  (cost=0.00..1.07 rows=1 width=72)
  Filter: (name = 'Mouse Wireless'::text)
```

`Seq Scan` artinya PostgreSQL membaca tabel `products` dari baris pertama sampai terakhir, lalu mengecek `name` di setiap baris. Mirip mencari nama di buku telepon dengan membaca halaman satu per satu.

Setelah `CREATE INDEX idx_products_name ON products (name);` dan tabelnya cukup besar:

```text
Index Scan using idx_products_name on products  (cost=0.29..8.30 rows=1 width=72)
  Index Cond: (name = 'Mouse Wireless'::text)
```

Sekarang PostgreSQL memakai index, seperti langsung membuka buku telepon di huruf "M".

| Bagian | Arti |
| --- | --- |
| `cost=0.29..8.30` | perkiraan biaya: sampai baris pertama .. sampai selesai (satuan relatif, bukan milidetik) |
| `rows=1` | perkiraan jumlah baris |
| `width=72` | perkiraan ukuran baris (byte) |
| `Filter:` | kondisi yang dicek setelah baris dibaca |
| `Index Cond:` | kondisi yang dicari lewat index |

Angka `cost` tidak punya satuan waktu. Gunanya untuk **membandingkan**: rencana dengan cost lebih kecil diperkirakan lebih cepat.

### `EXPLAIN ANALYZE`

`EXPLAIN` biasa hanya menampilkan **perkiraan**. `EXPLAIN ANALYZE` menjalankan query-nya sungguhan lalu menampilkan **angka nyata** (waktu dan jumlah baris yang sebenarnya). `BUFFERS` menambahkan info berapa halaman data yang dibaca.

```sql
-- jalankan query sungguhan, tampilkan waktu, jumlah baris, dan halaman yang dibaca
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM payments WHERE merchant_id = 1 AND status = 'success';
```

Contoh hasilnya, berisi angka perkiraan dan angka nyata:

```text
Index Scan using idx_payments_merchant_status on payments
    (cost=0.42..12.50 rows=10 width=96) (actual time=0.020..0.045 rows=12 loops=1)
  Index Cond: ((merchant_id = 1) AND (status = 'success'::text))
  Buffers: shared hit=5
Planning Time: 0.110 ms
Execution Time: 0.070 ms
```

Cara membacanya:

- `actual time=0.020..0.045`: waktu nyata (milidetik) sampai baris pertama dan sampai selesai.
- `rows=12` di bagian `actual`: jumlah baris yang sebenarnya. Bandingkan dengan perkiraan `rows=10`.
- `Buffers: shared hit=5`: 5 halaman data dibaca, semuanya sudah ada di memori (`hit`).
- `Execution Time`: total waktu menjalankan query.

Hal yang perlu diperhatikan:

- **`ANALYZE` benar-benar menjalankan query.** Untuk `UPDATE`/`DELETE`, datanya benar-benar berubah. Jadi bungkus dengan `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` supaya perubahannya dibatalkan.
- **Bandingkan `rows` perkiraan dengan `rows` actual.** Kalau jauh berbeda (misalnya perkiraan 10, kenyataannya 100.000), statistik tabel kemungkinan sudah basi, dan PostgreSQL bisa memilih rencana yang salah. Jalankan `ANALYZE nama_tabel;` untuk memperbaruinya.
- **Di PostgreSQL 18**, `EXPLAIN ANALYZE` otomatis menyertakan `BUFFERS`, dan formatnya sedikit berbeda (misalnya `rows=12.00`).

### Jenis node yang sering muncul

Setiap langkah di pohon rencana disebut **node**. Tabel ini menjelaskan node yang paling sering muncul:

| Node | Arti |
| --- | --- |
| `Seq Scan` | membaca seluruh tabel (setara `type = ALL` MySQL). Wajar untuk tabel kecil atau kalau sebagian besar baris memang dibutuhkan |
| `Index Scan` | cari lewat index, lalu baca baris dari tabel |
| `Index Only Scan` | semua kolom yang dibutuhkan ada di index (covering), jadi tabel hampir tidak perlu dibaca. Tabel hanya dibaca untuk halaman yang belum ditandai all-visible (`Heap Fetches`) |
| `Bitmap Index Scan` + `Bitmap Heap Scan` | kumpulkan dulu daftar lokasi baris dari index, lalu baca tabel berurutan. Dipakai untuk hasil yang sedang sampai banyak, atau gabungan beberapa index |
| `Nested Loop` | join: untuk setiap baris kiri, cari pasangannya di kanan. Cepat kalau sisi kiri sedikit dan sisi kanan ber-index |
| `Hash Join` | join: buat hash table (semacam daftar cari cepat) dari satu sisi, lalu cocokkan sisi lainnya. Bagus untuk data besar tanpa index |
| `Merge Join` | join dua input yang sudah terurut, seperti menggabungkan dua daftar nama yang sama-sama sudah urut abjad |
| `Sort` | pengurutan. Kalau muncul `Sort Method: external merge Disk`, artinya memori `work_mem` tidak cukup dan pengurutan memakai disk, lambat |
| `HashAggregate` / `GroupAggregate` | `GROUP BY` |
| `Limit` | `LIMIT` |

**Seq Scan tidak selalu masalah.** Optimizer PostgreSQL bisa memilih `Seq Scan` walaupun ada index, kalau menurut statistik itu lebih murah. Contohnya, kalau query mengambil 90% isi tabel, membaca seluruh tabel memang lebih cepat daripada bolak-balik lewat index. Yang perlu diwaspadai adalah `Seq Scan` di **tabel besar** yang hasil `rows`-nya **kecil**. Itu tanda index yang cocok belum ada atau tidak terpakai.

## Statistik dan perawatan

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

## Menemukan query lambat

Ada tiga alat utama:

- Extension **`pg_stat_statements`**: mengumpulkan statistik semua query (total waktu, rata-rata, jumlah panggilan). Query di bawah menampilkan 10 query yang paling banyak menghabiskan waktu secara total.

```sql
-- 10 query yang total waktunya paling besar, beserta rata-ratanya
SELECT query, calls, round(mean_exec_time::numeric, 2) AS avg_ms, round(total_exec_time::numeric) AS total_ms
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

- `log_min_duration_statement = 1000` di `postgresql.conf`: catat ke log setiap query yang berjalan lebih dari 1 detik (setara slow query log MySQL).
- `SELECT * FROM pg_stat_activity WHERE state <> 'idle';`: lihat query yang sedang berjalan sekarang.

Hal yang membuat index tidak terpakai sama dengan MySQL:

- ada fungsi di kolom (misalnya `WHERE lower(email) = ...`),
- wildcard di depan (`LIKE '%kata'`),
- tipe data tidak cocok,
- kolom paling kiri dari composite index tidak dipakai di `WHERE` (walaupun PostgreSQL 18 bisa *skip scan* kalau kolom kirinya hanya punya sedikit variasi nilai).

Bedanya, PostgreSQL punya solusi untuk dua di antaranya: fungsi di kolom bisa diatasi dengan **expression index**, dan `LIKE '%kata%'` bisa diatasi dengan **trigram index** (bab 7, Constraint, Index & Fulltext).
