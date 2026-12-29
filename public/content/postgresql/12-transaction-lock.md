**Transaction** adalah sekumpulan perintah yang dianggap satu paket: semuanya berhasil, atau semuanya dibatalkan. Contoh klasiknya transfer saldo: kurangi saldo merchant A dan tambah saldo merchant B. Kalau langkah kedua gagal, langkah pertama juga harus dibatalkan, supaya uang tidak "hilang".

Konsep dasarnya sama dengan MySQL: ACID, `COMMIT`/`ROLLBACK`, savepoint, `SELECT ... FOR UPDATE`, dan deadlock. Tapi ada beberapa perilaku dasar yang berbeda dan sering mengejutkan orang yang pindah dari MySQL:

- default isolation level-nya berbeda,
- perubahan struktur tabel (DDL) bisa dibatalkan,
- satu error membuat seluruh transaksi "rusak".

Bab ini membahas semua perbedaan itu.

Fitur khusus PostgreSQL yang berkaitan dengan bab ini, yaitu advisory lock, dibahas di bab 16 (Fitur Khusus PostgreSQL).

## Perintah dasar

Sama dengan MySQL. Baca di [MySQL bab 12, Transaction & Locking](#mysql--transaction-lock), bagian *Perintah dasar*. Isinya `BEGIN`/`START TRANSACTION`, `COMMIT`, `ROLLBACK`, savepoint, dan autocommit.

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

```anim
{
  "title": "Satu error membuat seluruh transaksi rusak",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "aplikasi"},
    {"id": "pg", "label": "PostgreSQL"}
  ],
  "edges": [
    {"from": "app", "to": "pg", "label": "`BEGIN`", "id": "begin"},
    {"from": "app", "to": "pg", "label": "`INSERT 'Makanan'`", "id": "i1"},
    {"from": "pg", "to": "app", "label": "duplicate key", "dashed": true, "id": "e1"},
    {"from": "pg", "to": "pg", "label": "transaksi rusak", "id": "broken"},
    {"from": "app", "to": "pg", "label": "`INSERT 'Minuman'`", "id": "i2"},
    {"from": "pg", "to": "app", "label": "ditolak", "dashed": true, "id": "e2"},
    {"from": "app", "to": "pg", "label": "`ROLLBACK`", "id": "rb"}
  ],
  "steps": [
    {"edges": ["begin"], "token": {"edge": "begin", "label": "BEGIN"}, "text": "`BEGIN` memulai transaksi."},
    {"edges": ["i1", "e1"], "token": {"edge": "e1", "label": "error"}, "text": "`INSERT 'Makanan'` gagal, misalnya karena duplicate key."},
    {"nodes": ["pg"], "edges": ["broken"], "text": "Begitu ada satu error, transaksi dianggap rusak."},
    {"edges": ["i2", "e2"], "token": {"edge": "e2", "label": "ERROR"}, "text": "`INSERT 'Minuman'` ditolak: `current transaction is aborted`."},
    {"edges": ["rb"], "token": {"edge": "rb", "label": "ROLLBACK"}, "text": "Satu-satunya jalan keluar adalah `ROLLBACK`; error yang sebenarnya adalah error pertama."}
  ]
}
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

```anim
{
  "title": "MVCC: satu UPDATE membuat versi baru",
  "layout": "flow",
  "nodes": [
    {"id": "v10", "label": "`stock=10`", "sub": "versi lama"},
    {"id": "v8", "label": "`stock=8`", "sub": "versi baru"},
    {"id": "vac", "label": "autovacuum"}
  ],
  "edges": [
    {"from": "v10", "to": "v8", "label": "`UPDATE`"},
    {"from": "vac", "to": "v10", "label": "bersihkan", "dashed": true}
  ],
  "steps": [
    {"nodes": ["v10"], "text": "Sebelum `UPDATE`: hanya ada satu versi hidup, `[id=1, stock=10]`."},
    {"edges": ["v10>v8"], "token": {"edge": "v10>v8", "label": "UPDATE"}, "text": "`UPDATE products SET stock = 8 WHERE id = 1` tidak menimpa baris lama, tapi membuat versi baru."},
    {"nodes": ["v8"], "text": "`[id=1, stock=8]` menjadi versi hidup yang baru; orang yang datang belakangan melihat versi ini."},
    {"nodes": ["v10"], "text": "Versi lama ditandai mati, tapi masih bisa dilihat transaksi lama yang sedang membacanya."},
    {"nodes": ["vac"], "edges": ["vac>v10"], "token": {"edge": "vac>v10", "label": "bersihkan"}, "text": "Versi mati menumpuk, lalu dibersihkan oleh autovacuum, proses yang berjalan otomatis di belakang."}
  ]
}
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

```anim
{
  "title": "A membaca stok dua kali, B mengubahnya di antaranya",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaksi A"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "b", "label": "Transaksi B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`BEGIN`", "id": "begin"},
    {"from": "a", "to": "db", "label": "`SELECT stock`", "id": "r1"},
    {"from": "db", "to": "a", "label": "10", "dashed": true, "id": "g1"},
    {"from": "b", "to": "db", "label": "`UPDATE stock = 8; COMMIT`", "id": "bupd"},
    {"from": "a", "to": "db", "label": "`SELECT stock`", "id": "r2"},
    {"from": "db", "to": "a", "label": "`READ COMMITTED`: 8", "dashed": true, "id": "rc"},
    {"from": "db", "to": "a", "label": "`REPEATABLE READ`: 10", "dashed": true, "id": "rr"}
  ],
  "steps": [
    {"edges": ["begin"], "token": {"edge": "begin", "label": "BEGIN"}, "text": "A memulai transaksi dengan `BEGIN`."},
    {"edges": ["r1", "g1"], "token": {"edge": "g1", "label": "10"}, "text": "A membaca stok: 10."},
    {"edges": ["bupd"], "token": {"edge": "bupd", "label": "COMMIT"}, "text": "Di antaranya, B mengubah stok menjadi 8 dan commit."},
    {"edges": ["r2"], "token": {"edge": "r2", "label": "SELECT"}, "text": "A membaca stok lagi di transaksi yang sama."},
    {"edges": ["rc"], "token": {"edge": "rc", "label": "8"}, "text": "`READ COMMITTED` (default): setiap perintah melihat data yang sudah di-commit saat perintah itu mulai, jadi A mendapat 8."},
    {"edges": ["rr"], "token": {"edge": "rr", "label": "10"}, "text": "`REPEATABLE READ`: seluruh transaksi melihat snapshot yang sama, jadi A tetap mendapat 10."}
  ]
}
```

**Penting:** karena default-nya `READ COMMITTED`, dua `SELECT` yang sama di satu transaksi bisa memberi hasil berbeda. Jadi pola "baca stok → cek cukup → kurangi stok" **tidak aman** hanya dengan transaksi. Dua request bisa sama-sama membaca stok 10 lalu sama-sama mengurangi. Pola seperti ini tetap butuh `FOR UPDATE` atau update bersyarat (dibahas di bawah).

## Row lock

Dasarnya sama dengan MySQL. Baca di [MySQL bab 12, Transaction & Locking](#mysql--transaction-lock), bagian *`SELECT ... FOR UPDATE`* dan *Jenis-jenis kunci*.

Yang berbeda di PostgreSQL:

- `FOR UPDATE`, `FOR SHARE`, `NOWAIT`, dan `SKIP LOCKED` sama dengan MySQL. PostgreSQL punya dua tingkat kunci tambahan. Keduanya jarang ditulis manual:
  - `FOR NO KEY UPDATE`: seperti `FOR UPDATE`, tapi insert ke tabel anak yang merujuk baris ini tetap boleh. Dipakai otomatis oleh `UPDATE` yang tidak mengubah key.
  - `FOR KEY SHARE`: hanya mencegah penghapusan dan perubahan key. Dipakai otomatis oleh pengecekan foreign key.
- Antrian job dengan `SKIP LOCKED` bisa ditulis dalam **satu perintah**. Perintah ini mengambil job sekaligus menandainya `processing` secara atomik (tidak bisa disela di tengah jalan). Dua worker tidak akan pernah mendapat job yang sama.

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

### Cara kerja antrian job: `SKIP LOCKED` dan `RETURNING`

**Masalahnya:** ada tabel `jobs` berisi pekerjaan (kirim email, buat laporan), dan ada beberapa worker yang jalan **bersamaan**. Setiap worker harus mengambil job yang **berbeda**. Jangan sampai dua worker mengirim email yang sama dua kali.

**Analoginya:** antrean pesanan di dapur restoran. Koki A mengambil kertas pesanan paling atas dan menempelkan tanda "sedang dimasak". Koki B datang di detik yang sama, melihat kertas itu sudah ditandai, jadi dia **tidak menunggu** dan langsung mengambil kertas berikutnya.

- `FOR UPDATE` = menempelkan tanda "sedang dipegang" di job itu (mengunci barisnya).
- `SKIP LOCKED` = kalau job sudah dipegang worker lain, **lewati**, ambil job berikutnya.
- `RETURNING *` = setelah job ditandai, langsung **kembalikan isi job itu** ke worker, supaya worker tahu job mana yang dia dapat.

**Data:**

`jobs`

| id | status | payload |
| --- | --- | --- |
| 1 | pending | kirim email ke Budi |
| 2 | pending | kirim email ke Sari |
| 3 | pending | buat laporan harian |

Worker A dan Worker B menjalankan query di atas **di saat yang sama**:

```anim
{
  "title": "Dua worker mengambil job di saat yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "wa", "label": "Worker A"},
    {"id": "db", "label": "tabel `jobs`"},
    {"id": "wb", "label": "Worker B"}
  ],
  "edges": [
    {"from": "wa", "to": "db", "label": "cari `pending`", "id": "afind"},
    {"from": "db", "to": "db", "label": "id 1 dikunci A", "id": "alock"},
    {"from": "wb", "to": "db", "label": "cari `pending`", "id": "bfind"},
    {"from": "db", "to": "db", "label": "id 1 dilewati, id 2 dikunci B", "id": "block"},
    {"from": "wa", "to": "db", "label": "id 1 → `processing`", "id": "aupd"},
    {"from": "wb", "to": "db", "label": "id 2 → `processing`", "id": "bupd"},
    {"from": "db", "to": "wa", "label": "`RETURNING`: job 1", "dashed": true, "id": "aret"},
    {"from": "db", "to": "wb", "label": "`RETURNING`: job 2", "dashed": true, "id": "bret"}
  ],
  "steps": [
    {"edges": ["afind"], "token": {"edge": "afind", "label": "SKIP LOCKED"}, "text": "Worker A mencari job `pending` paling awal: id 1."},
    {"nodes": ["db"], "edges": ["alock"], "text": "Worker A mengunci job 1 (`FOR UPDATE`)."},
    {"edges": ["bfind"], "token": {"edge": "bfind", "label": "SKIP LOCKED"}, "text": "Di saat yang sama, Worker B juga mencari job `pending` paling awal."},
    {"nodes": ["db"], "edges": ["block"], "text": "Id 1 sedang dikunci A, jadi dilewati (`SKIP LOCKED`); B mengambil id 2 lalu menguncinya."},
    {"edges": ["aupd", "bupd"], "text": "Masing-masing mengubah job-nya menjadi `processing`."},
    {"edges": ["aret"], "token": {"edge": "aret", "label": "job 1"}, "text": "`RETURNING` mengembalikan job 1 ke Worker A."},
    {"edges": ["bret"], "token": {"edge": "bret", "label": "job 2"}, "text": "`RETURNING` mengembalikan job 2 ke Worker B; job 3 tetap `pending`."}
  ]
}
```

**Hasil** yang diterima Worker A:

| id | status | payload | started_at |
| --- | --- | --- | --- |
| 1 | processing | kirim email ke Budi | 2026-03-01 10:00:00 |

Worker B menerima job 2. Job 3 tetap `pending` dan menunggu worker berikutnya. Kalau tidak ada job lagi, query mengembalikan 0 baris, artinya worker boleh istirahat sebentar lalu mencoba lagi.

**Kalau `SKIP LOCKED` tidak ditulis:** Worker B melihat id 1 sedang dikunci, lalu **menunggu** sampai Worker A selesai. Worker jadi antre satu per satu, padahal job 2 dan 3 menganggur. Setelah Worker A commit, PostgreSQL memeriksa ulang id 1. Karena id 1 sudah bukan `pending`, baris itu dilewati dan Worker B tetap mendapat job 2. Jadi hasilnya benar, tapi Worker B membuang waktu menunggu. Dalam percobaan dengan Worker A yang commit setelah 2 detik, Worker B tertahan sekitar 1,5 detik sebelum mendapat job 2.

```anim
{
  "title": "Tanpa SKIP LOCKED: Worker B menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "wa", "label": "Worker A"},
    {"id": "db", "label": "tabel `jobs`"},
    {"id": "wb", "label": "Worker B"}
  ],
  "edges": [
    {"from": "wa", "to": "db", "label": "kunci id 1", "id": "alock"},
    {"from": "wb", "to": "db", "label": "minta id 1", "id": "bwant"},
    {"from": "wb", "to": "wb", "label": "menunggu", "id": "bwait"},
    {"from": "wa", "to": "db", "label": "`COMMIT`", "id": "acommit"},
    {"from": "db", "to": "db", "label": "id 1 bukan `pending` lagi", "id": "recheck"},
    {"from": "db", "to": "wb", "label": "job 2", "dashed": true, "id": "bgot"}
  ],
  "steps": [
    {"edges": ["alock"], "token": {"edge": "alock", "label": "FOR UPDATE"}, "text": "Worker A mengunci job 1."},
    {"edges": ["bwant", "bwait"], "text": "Tanpa `SKIP LOCKED`, Worker B melihat id 1 sedang dikunci lalu menunggu, padahal job 2 dan 3 menganggur."},
    {"edges": ["acommit"], "token": {"edge": "acommit", "label": "COMMIT"}, "text": "Dalam percobaan, Worker A commit setelah 2 detik."},
    {"nodes": ["db"], "edges": ["recheck"], "text": "PostgreSQL memeriksa ulang id 1; karena sudah bukan `pending`, baris itu dilewati."},
    {"edges": ["bgot"], "token": {"edge": "bgot", "label": "job 2"}, "text": "Worker B tetap mendapat job 2, tapi sudah tertahan sekitar 1,5 detik."}
  ]
}
```

**Kalau `RETURNING` tidak ditulis:** `UPDATE` hanya melaporkan "1 baris berubah". Worker tidak tahu **job mana** yang dia dapat, karena id-nya dipilih di dalam subquery. Dia harus menebak dengan `SELECT` lagi, dan di antara dua query itu worker lain bisa ikut mengubah data.

Di MySQL, pola ini harus ditulis dalam transaksi berisi dua langkah: `SELECT ... FOR UPDATE SKIP LOCKED` untuk mendapat id, lalu `UPDATE ... WHERE id = ?`. Alasannya, MySQL tidak punya `RETURNING` dan tidak boleh memakai subquery ke tabel yang sedang di-`UPDATE`. Di PostgreSQL cukup satu perintah di atas. `RETURNING` sendiri dibahas lengkap di bab 16.

### Update bersyarat + `RETURNING`

Dasarnya sama dengan MySQL. Baca di [MySQL bab 12, Transaction & Locking](#mysql--transaction-lock), bagian *Alternatif tanpa `SELECT ... FOR UPDATE`: update bersyarat*.

Yang berbeda di PostgreSQL:

- Tambahkan `RETURNING stock` di akhir `UPDATE`. Kalau berhasil, sisa stok langsung dikembalikan.
- Kalau tidak ada baris yang dikembalikan, berarti stok tidak cukup.

```sql
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2   -- syarat dicek bersamaan dengan perubahan
RETURNING stock;              -- tidak ada baris = stok tidak cukup
```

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

```anim
{
  "title": "ALTER TABLE menunggu, semua query lain ikut antre",
  "layout": "flow",
  "nodes": [
    {"id": "old", "label": "transaksi lama", "sub": "belum selesai"},
    {"id": "alter", "label": "`ALTER TABLE`", "sub": "`ACCESS EXCLUSIVE`"},
    {"id": "q", "label": "query baru", "sub": "`SELECT` / `UPDATE`"}
  ],
  "edges": [
    {"from": "alter", "to": "old", "label": "menunggu"},
    {"from": "q", "to": "alter", "label": "antre"}
  ],
  "steps": [
    {"nodes": ["old"], "text": "Transaksi lama sedang memakai tabel `products` dan belum selesai."},
    {"nodes": ["alter"], "edges": ["alter>old"], "text": "`ALTER TABLE products ...` butuh kunci `ACCESS EXCLUSIVE`, jadi menunggu transaksi itu selesai."},
    {"nodes": ["q"], "edges": ["q>alter"], "text": "Semua `SELECT`/`UPDATE` baru ke `products` ikut antre di belakang `ALTER`."},
    {"nodes": ["old", "alter", "q"], "text": "Akibatnya aplikasi terlihat \"hang\"."},
    {"nodes": ["alter"], "text": "Dengan `SET lock_timeout = '3s'`, `ALTER` menyerah kalau kuncinya tidak didapat dalam 3 detik, dan antrian di belakangnya bebas lagi."}
  ]
}
```

Karena itu, migration di production biasanya diawali `SET lock_timeout = '3s'`. Kalau dalam 3 detik kuncinya tidak didapat, `ALTER` menyerah (antrian di belakangnya bebas lagi), lalu dicoba ulang nanti.

## Deadlock dan melihat lock

Dasarnya sama dengan MySQL. Baca di [MySQL bab 12, Transaction & Locking](#mysql--transaction-lock), bagian *Deadlock*.

Yang berbeda di PostgreSQL:

Pesan errornya seperti ini:

```text
ERROR: deadlock detected
DETAIL: Process 123 waits for ShareLock on transaction 456; blocked by process 789.
```

Kalau ada query yang terlihat macet, pakai `pg_stat_activity` dan `pg_blocking_pids` untuk melihat proses mana yang memblokir proses mana:

```sql
-- siapa memblokir siapa
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;   -- hanya proses yang sedang menunggu

SELECT pg_cancel_backend(789);      -- batalkan query di proses itu
SELECT pg_terminate_backend(789);   -- putuskan koneksinya
```

- `pg_cancel_backend` hanya membatalkan query yang sedang berjalan. Koneksinya tetap hidup.
- `pg_terminate_backend` lebih keras. Koneksinya diputus, dan transaksinya otomatis di-rollback.
