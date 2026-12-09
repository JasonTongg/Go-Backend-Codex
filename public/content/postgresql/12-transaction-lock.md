**Transaction** adalah sekumpulan perintah yang dianggap satu paket: semuanya berhasil, atau semuanya dibatalkan. Contoh klasiknya transfer saldo: kurangi saldo merchant A dan tambah saldo merchant B. Kalau langkah kedua gagal, langkah pertama juga harus dibatalkan, supaya uang tidak "hilang".

Konsep dasarnya sama dengan MySQL: ACID, `COMMIT`/`ROLLBACK`, savepoint, `SELECT ... FOR UPDATE`, dan deadlock. Tapi ada beberapa perilaku dasar yang berbeda dan sering mengejutkan orang yang pindah dari MySQL:

- default isolation level-nya berbeda,
- perubahan struktur tabel (DDL) bisa dibatalkan,
- satu error membuat seluruh transaksi "rusak".

Bab ini membahas semua perbedaan itu.

## Perintah dasar

- `BEGIN` memulai transaksi.
- `COMMIT` menyimpan semua perubahan. `ROLLBACK` membatalkan semuanya.
- `SAVEPOINT` adalah "titik simpan" di tengah transaksi, seperti save point di game. `ROLLBACK TO SAVEPOINT` membatalkan perubahan sampai titik itu saja, bukan seluruh transaksi.

```sql
BEGIN;                -- mulai transaksi (bisa juga START TRANSACTION)
UPDATE merchants SET balance = balance - 100 WHERE id = 1;   -- kurangi saldo merchant 1
UPDATE merchants SET balance = balance + 100 WHERE id = 2;   -- tambah saldo merchant 2
COMMIT;               -- simpan kedua perubahan (ROLLBACK untuk membatalkan)

BEGIN;                                  -- mulai transaksi baru
SAVEPOINT sebelum_detail;               -- buat titik simpan di tengah transaksi
-- ... (perintah-perintah lain di sini)
ROLLBACK TO SAVEPOINT sebelum_detail;   -- batalkan perubahan sejak titik simpan saja
RELEASE SAVEPOINT sebelum_detail;       -- hapus titik simpan yang sudah tidak dipakai
COMMIT;                                 -- simpan perubahan yang tersisa
```

Tanpa `BEGIN`, setiap perintah berjalan sebagai transaksinya sendiri dan langsung disimpan. Ini disebut **autocommit**.

## Perbedaan penting dengan MySQL

| | MySQL (InnoDB) | PostgreSQL |
| --- | --- | --- |
| Default isolation | `REPEATABLE READ` | **`READ COMMITTED`** |
| DDL di transaksi | implicit commit (otomatis di-commit), tidak bisa di-rollback | **bisa di-rollback** |
| Satu perintah error di tengah transaksi | perintah itu gagal, transaksi tetap jalan | **seluruh transaksi rusak** sampai `ROLLBACK` |
| `SELECT ... FOR SHARE` | ada | ada, plus `FOR NO KEY UPDATE` dan `FOR KEY SHARE` |
| Lock aplikasi | `GET_LOCK()` | advisory lock |
| Membersihkan versi baris lama | purge otomatis | **VACUUM** (autovacuum) |

Arti baris "DDL di transaksi": DDL adalah perintah yang mengubah struktur, misalnya `CREATE TABLE` atau `ALTER TABLE`. Di MySQL, perintah seperti ini langsung tersimpan permanen dan tidak bisa dibatalkan. Di PostgreSQL, kalau `ALTER TABLE` dijalankan di dalam `BEGIN` lalu di-`ROLLBACK`, tabelnya kembali seperti semula. Ini sangat membantu untuk migration: kalau satu langkah gagal, semua langkah sebelumnya ikut batal.

Baris-baris lain di tabel ini dijelaskan di bagian-bagian berikutnya.

### Transaksi rusak setelah error

Di MySQL, kalau satu perintah di tengah transaksi gagal, perintah berikutnya tetap bisa jalan. Di PostgreSQL **tidak**. Begitu ada satu error, transaksi dianggap rusak, dan semua perintah berikutnya ditolak:

```sql
BEGIN;                                              -- mulai transaksi
INSERT INTO categories (name) VALUES ('Makanan');   -- misalnya gagal: duplicate key
INSERT INTO categories (name) VALUES ('Minuman');   -- ditolak, karena transaksi sudah rusak
-- ERROR: current transaction is aborted, commands ignored until end of transaction block
ROLLBACK;                                           -- satu-satunya jalan keluar: batalkan semua
```

Setelah error, satu-satunya yang bisa dilakukan adalah `ROLLBACK`. Kalau ingin transaksi tetap lanjut walaupun satu perintah gagal, pasang savepoint sebelum perintah yang mungkin gagal. Kalau gagal, kembali ke savepoint itu, dan transaksi pulih:

```sql
BEGIN;                                              -- mulai transaksi
SAVEPOINT sp;                                       -- titik simpan sebelum perintah yang bisa gagal
INSERT INTO categories (name) VALUES ('Makanan');   -- gagal
ROLLBACK TO SAVEPOINT sp;                           -- kembali ke titik simpan, transaksi pulih
INSERT INTO categories (name) VALUES ('Minuman');   -- jalan
COMMIT;                                             -- simpan 'Minuman'
```

Untuk kasus data duplikat seperti contoh ini, sebenarnya `ON CONFLICT DO NOTHING` lebih tepat. Perintahnya tidak error, baris duplikat cukup dilewati.

**Jebakan di aplikasi:** kalau kode menangkap error lalu tetap menjalankan query berikutnya di transaksi yang sama, semua query itu akan gagal dengan pesan `current transaction is aborted`. Error yang sebenarnya adalah error **pertama**.

## MVCC

**Masalah yang diselesaikan:** banyak orang membaca dan mengubah data yang sama di waktu yang sama. Kalau setiap pembaca harus menunggu penulis selesai (dan sebaliknya), aplikasi jadi lambat.

PostgreSQL memakai **MVCC** (*Multi-Version Concurrency Control*, artinya "mengatur akses bersamaan dengan menyimpan beberapa versi data"). Cara kerjanya: `UPDATE` **tidak menimpa** baris lama. PostgreSQL membuat **versi baru** baris itu, lalu menandai versi lama sebagai "mati".

Analogi: seperti dokumen yang direvisi dengan membuat salinan baru, bukan dengan mencoret dokumen lama. Orang yang sedang membaca versi lama tetap bisa membacanya sampai selesai. Orang yang datang belakangan melihat versi baru.

Gambaran di bawah menunjukkan isi tabel sebelum dan sesudah satu `UPDATE`:

```text
UPDATE products SET stock = 8 WHERE id = 1;   -- ubah stok produk 1 menjadi 8

sebelum:  [id=1, stock=10]  ← versi hidup
sesudah:  [id=1, stock=10]  ← versi mati (masih bisa dilihat transaksi lama)
          [id=1, stock=8]   ← versi hidup yang baru
```

Akibatnya:

- **Pembaca tidak pernah menunggu penulis, dan penulis tidak menunggu pembaca.** `SELECT` tetap jalan walaupun ada `UPDATE` di baris yang sama.
- **Versi mati menumpuk** dan harus dibersihkan. Tugas ini dikerjakan oleh **autovacuum**, proses yang berjalan otomatis di belakang. Tabel yang sangat sering di-update bisa membengkak (*bloat*, ukurannya jauh lebih besar dari datanya) kalau autovacuum kalah cepat.
- **Transaksi yang dibiarkan terbuka lama menghalangi pembersihan.** Misalnya ada kode yang menjalankan `BEGIN` lalu lupa `COMMIT`. Selama transaksi itu terbuka, versi mati tidak boleh dibuang (siapa tahu transaksi itu masih butuh), jadi bloat makin besar. Cek dengan `SELECT * FROM pg_stat_activity WHERE state = 'idle in transaction';`.

## Isolation level

**Isolation level** menentukan seberapa banyak satu transaksi bisa "melihat" perubahan dari transaksi lain yang berjalan bersamaan. Makin tinggi level-nya, makin terisolasi (aman), tapi makin sering terjadi bentrok yang harus diulang.

Cara melihat dan mengganti isolation level:

```sql
SHOW transaction_isolation;                     -- lihat isolation level yang sedang dipakai
BEGIN ISOLATION LEVEL REPEATABLE READ;          -- mulai transaksi dengan level REPEATABLE READ
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;   -- ganti level transaksi ini (harus perintah pertama)

-- level default untuk transaksi berikutnya di koneksi ini
-- READ UNCOMMITTED diterima, tapi berjalan seperti READ COMMITTED
SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
```

| Level | Perilaku di PostgreSQL |
| --- | --- |
| `READ UNCOMMITTED` | diperlakukan sama dengan `READ COMMITTED` (dirty read, yaitu membaca data yang belum di-commit, tidak pernah terjadi) |
| `READ COMMITTED` (**default**) | setiap **perintah** melihat data yang sudah di-commit saat perintah itu mulai |
| `REPEATABLE READ` | seluruh transaksi melihat snapshot (potret data) yang sama dari awal sampai akhir. Kalau baris yang mau diubah sudah diubah transaksi lain: error `could not serialize access due to concurrent update` |
| `SERIALIZABLE` | seperti `REPEATABLE READ` + deteksi anomali (SSI). Hasilnya dijamin seolah transaksi berjalan satu per satu. Aplikasi **wajib mengulang** transaksi yang gagal |

Contoh beda `READ COMMITTED` dan `REPEATABLE READ`. Transaksi A membaca stok dua kali. Di antaranya, transaksi B mengubah stok dan commit:

```text
A: BEGIN;
A: SELECT stock ... → 10
B: UPDATE stock = 8; COMMIT;
A: SELECT stock ... → READ COMMITTED: 8   |   REPEATABLE READ: tetap 10
```

**Penting:** karena default-nya `READ COMMITTED`, dua `SELECT` yang sama di satu transaksi bisa memberi hasil berbeda. Jadi pola "baca stok → cek cukup → kurangi stok" **tidak aman** hanya dengan transaksi. Dua request bisa sama-sama membaca stok 10 lalu sama-sama mengurangi. Pola seperti ini tetap butuh `FOR UPDATE` atau update bersyarat (dibahas di bawah).

## Row lock

**Row lock** adalah kunci di satu baris. Selama baris itu dikunci oleh satu transaksi, transaksi lain yang ingin mengunci atau mengubah baris yang sama harus **menunggu**, sampai transaksi pertama `COMMIT` atau `ROLLBACK`.

Analogi: seperti kamar pas di toko baju. Kalau sedang dipakai, orang berikutnya antre di depan pintu.

Contoh mengunci baris produk sebelum mengurangi stoknya:

```sql
BEGIN;                                                -- mulai transaksi
SELECT stock FROM products WHERE id = 1 FOR UPDATE;   -- baca stok dan kunci barisnya sampai COMMIT
UPDATE products SET stock = stock - 2 WHERE id = 1;   -- kurangi stok selagi baris masih terkunci
COMMIT;                                               -- simpan perubahan dan lepas kuncinya
```

PostgreSQL punya beberapa tingkat kunci. Yang paling sering dipakai adalah `FOR UPDATE`, sisanya jarang ditulis manual:

| Klausa | Mengunci dari |
| --- | --- |
| `FOR UPDATE` | semua perubahan dan semua lock lain di baris itu |
| `FOR NO KEY UPDATE` | seperti `FOR UPDATE`, tapi tetap mengizinkan insert ke tabel anak yang merujuk baris ini (dipakai otomatis oleh `UPDATE` yang tidak mengubah key) |
| `FOR SHARE` | perubahan. Transaksi lain tetap boleh `FOR SHARE` (banyak pembaca boleh mengunci bersamaan) |
| `FOR KEY SHARE` | hanya penghapusan dan perubahan key (dipakai otomatis oleh pengecekan foreign key) |
| `NOWAIT` | jangan menunggu: langsung error kalau barisnya sedang terkunci |
| `SKIP LOCKED` | lewati baris yang sedang terkunci, ambil baris berikutnya (cocok untuk antrian job) |

Contoh pemakaian dari tabel di atas:

```sql
BEGIN;  -- mulai transaksi
-- seperti FOR UPDATE, tapi insert ke tabel anak tetap boleh
SELECT stock FROM products WHERE id = 1 FOR NO KEY UPDATE;
-- lock bersama: yang lain boleh FOR SHARE juga, tapi tidak boleh ubah
SELECT stock FROM products WHERE id = 1 FOR SHARE;
-- hanya cegah hapus dan ubah key (seperti cek foreign key)
SELECT id FROM categories WHERE id = 1 FOR KEY SHARE;
-- jangan menunggu: langsung error kalau baris sedang terkunci
SELECT stock FROM products WHERE id = 1 FOR UPDATE NOWAIT;
COMMIT;  -- simpan dan lepas semua lock
```

Contoh pemakaian `SKIP LOCKED`: beberapa worker mengambil job dari tabel `jobs`. Kalau worker 1 sedang mengunci job #1, worker 2 tidak perlu menunggu. Worker 2 langsung melewati job #1 dan mengambil job #2.

```sql
-- worker mengambil satu job pending dan menandainya 'processing'
UPDATE jobs SET status = 'processing', started_at = now()
WHERE id = (
    SELECT id FROM jobs WHERE status = 'pending'   -- cari job yang belum dikerjakan
    ORDER BY id LIMIT 1                            -- ambil satu, yang paling lama (id terkecil)
    FOR UPDATE SKIP LOCKED                         -- kunci job itu, lewati yang dikunci worker lain
)
RETURNING *;   -- kembalikan data job yang didapat worker
```

Satu perintah ini mengambil job sekaligus menandainya `processing` secara atomik (tidak bisa disela di tengah jalan). Dua worker tidak akan pernah mendapat job yang sama.

### Update bersyarat + `RETURNING`

Untuk kasus sederhana seperti mengurangi stok, sering tidak perlu `SELECT ... FOR UPDATE`. Masukkan syaratnya langsung ke `UPDATE`. Database mengecek dan mengubah dalam satu langkah, jadi tidak ada celah untuk request lain menyela:

```sql
-- kurangi stok 2 hanya kalau stoknya cukup
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2   -- syarat dicek bersamaan dengan perubahan
RETURNING stock;   -- tidak ada baris = stok tidak cukup
```

Kalau stok kurang dari 2, tidak ada baris yang diubah dan `RETURNING` tidak mengembalikan apa-apa. Aplikasi tinggal mengecek: tidak ada baris berarti stok tidak cukup.

## Advisory lock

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

Di MySQL, fungsi yang mirip adalah `GET_LOCK()`.

## Lock tabel dan timeout

Selain kunci baris, ada juga kunci untuk seluruh tabel. Kunci tabel jarang perlu ditulis manual. Yang lebih penting diketahui adalah **timeout**, yaitu batas waktu menunggu:

```sql
LOCK TABLE products IN SHARE MODE;       -- cegah perubahan ke seluruh tabel (jarang diperlukan)

SET lock_timeout = '5s';                 -- jangan menunggu lock lebih dari 5 detik
SET statement_timeout = '30s';           -- batalkan query yang lebih dari 30 detik
SET idle_in_transaction_session_timeout = '60s';   -- putus transaksi yang diam > 60 detik
```

| Setting | Artinya |
| --- | --- |
| `lock_timeout` | maksimal waktu menunggu kunci. Lewat dari itu, perintahnya error |
| `statement_timeout` | maksimal waktu satu query berjalan. Lewat dari itu, query dibatalkan |
| `idle_in_transaction_session_timeout` | batas waktu transaksi yang terbuka tapi tidak melakukan apa-apa (misalnya lupa `COMMIT`). Lewat dari itu, koneksinya diputus |

**Jebakan migration di production:** kebanyakan bentuk `ALTER TABLE` (tambah/hapus kolom, ganti tipe) mengambil kunci paling kuat, `ACCESS EXCLUSIVE`. Kunci ini memblokir **semua** query ke tabel itu, termasuk `SELECT`.

Masalahnya bertingkat seperti antrian:

```text
1. Transaksi lama sedang memakai tabel products (belum selesai)
2. ALTER TABLE products ... menunggu transaksi 1 selesai
3. Semua SELECT/UPDATE baru ke products ikut antre di belakang ALTER
   → aplikasi terlihat "hang"
```

Karena itu, migration di production biasanya diawali `SET lock_timeout = '3s'`. Kalau dalam 3 detik kuncinya tidak didapat, `ALTER` menyerah (antrian di belakangnya bebas lagi), lalu dicoba ulang nanti.

## Deadlock dan melihat lock

**Deadlock** terjadi saat dua transaksi saling menunggu. Transaksi A memegang baris 1 dan menunggu baris 2. Transaksi B memegang baris 2 dan menunggu baris 1. Keduanya tidak akan pernah selesai. PostgreSQL mendeteksi ini dan membatalkan salah satunya dengan error:

```text
ERROR: deadlock detected
DETAIL: Process 123 waits for ShareLock on transaction 456; blocked by process 789.
```

Cara mencegahnya sama dengan MySQL:

- kunci baris dalam **urutan yang sama** di semua kode (misalnya selalu dari id terkecil),
- buat transaksi **sesingkat** mungkin,
- siapkan kode untuk **mengulang** transaksi yang gagal karena deadlock.

Kalau ada query yang terlihat macet, query di bawah menunjukkan proses mana yang memblokir proses mana, dan cara menghentikannya:

```sql
-- siapa memblokir siapa
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;   -- hanya proses yang sedang menunggu

SELECT pg_cancel_backend(789);      -- batalkan query di proses itu
SELECT pg_terminate_backend(789);   -- putuskan koneksinya
```

`pg_cancel_backend` hanya membatalkan query yang sedang berjalan (koneksinya tetap hidup). `pg_terminate_backend` lebih keras: koneksinya diputus, dan transaksinya otomatis di-rollback.
