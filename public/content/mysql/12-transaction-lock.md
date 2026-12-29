Bab ini membahas dua hal yang menjaga data tetap benar saat banyak hal terjadi sekaligus:

- **Transaction (transaksi)**: menggabungkan beberapa perintah menjadi satu paket. Hasilnya cuma dua kemungkinan: **semuanya berhasil**, atau **tidak ada yang tersimpan sama sekali**.
- **Lock (kunci)**: mencegah dua transaksi mengubah data yang sama di waktu yang sama sampai datanya rusak. Contoh klasik: dua orang membeli barang terakhir di detik yang sama.

## Kenapa butuh transaksi

Contoh transfer saldo 100 dari merchant 1 ke merchant 2. Ada dua langkah:

```text
1. kurangi saldo merchant 1 sebesar 100
2. tambah saldo merchant 2 sebesar 100
```

Kalau server mati setelah langkah 1 tapi sebelum langkah 2, uang 100 itu hilang begitu saja. Dengan transaksi, kedua langkah dianggap satu paket: kalau langkah 2 gagal, langkah 1 ikut dibatalkan.

## ACID

ACID adalah empat sifat yang dijamin oleh transaksi. Tidak perlu dihafal, tapi istilah ini sering muncul.

| Sifat | Arti | Contoh |
| --- | --- | --- |
| **Atomicity** | semua atau tidak sama sekali | potong saldo pembeli **dan** tambah saldo penjual. Kalau salah satu gagal, keduanya batal |
| **Consistency** | data selalu memenuhi aturan (constraint) | saldo tidak pernah negatif kalau ada `CHECK (balance >= 0)` |
| **Isolation** | transaksi yang berjalan bersamaan tidak saling mengganggu | dua checkout tidak membaca stok yang sama lalu sama-sama menjualnya |
| **Durability** | yang sudah di-commit tidak hilang walaupun server mati | setelah `COMMIT`, data aman di disk |

## Perintah dasar

Tiga perintah utama:

- `START TRANSACTION` (atau `BEGIN`): mulai paket.
- `COMMIT`: simpan semua perubahan secara permanen.
- `ROLLBACK`: batalkan semua perubahan sejak `START TRANSACTION`.

```sql
START TRANSACTION;   -- mulai paket transaksi (atau BEGIN)

UPDATE merchants SET balance = balance - 100 WHERE id = 1;  -- kurangi saldo merchant 1
UPDATE merchants SET balance = balance + 100 WHERE id = 2;  -- tambah saldo merchant 2

COMMIT;              -- simpan permanen
-- atau
ROLLBACK;            -- batalkan semua sejak START TRANSACTION
```

Coba sendiri: insert data, lihat hasilnya, lalu batalkan.

```sql
-- coba insert lalu batalkan
START TRANSACTION;  -- mulai transaksi
-- tambah satu pembayaran percobaan
INSERT INTO payments (merchant_id, customer_id, reference, amount) VALUES (1, 1, 'PAY-TEST', 1000);
SELECT * FROM payments WHERE reference = 'PAY-TEST'; -- cek: baris baru terlihat di session ini
ROLLBACK;           -- batalkan insert tadi
SELECT * FROM payments WHERE reference = 'PAY-TEST'; -- cek lagi: barisnya sudah hilang
```

Selama belum di-commit, data baru hanya terlihat di session (koneksi) yang membuatnya. Setelah `ROLLBACK`, data itu hilang seperti tidak pernah ada.

## Autocommit

Secara default `autocommit = 1`. Artinya, setiap perintah yang ditulis **di luar** `START TRANSACTION` langsung di-commit sendiri. Jadi `UPDATE` biasa tanpa transaksi langsung tersimpan permanen dan tidak bisa di-rollback.

```sql
SELECT @@autocommit;  -- lihat status autocommit: 1 = nyala, 0 = mati
SET autocommit = 0;  -- semua perintah menunggu COMMIT/ROLLBACK manual (jarang dipakai)
```

## Savepoint (jarang dipakai)

**Savepoint** adalah titik simpan di tengah transaksi, mirip "save game". Kalau ada yang salah, kita bisa kembali ke titik itu tanpa membatalkan seluruh transaksi.

```sql
START TRANSACTION;                                              -- mulai transaksi
INSERT INTO orders (user_id, total_amount) VALUES (2, 100000);  -- buat order baru
SAVEPOINT setelah_order;                                        -- tandai titik simpan di sini

INSERT INTO order_details (...) VALUES (...);  -- misalnya gagal / salah
ROLLBACK TO SAVEPOINT setelah_order;            -- batalkan hanya detail

COMMIT;                                          -- order tetap tersimpan
```

Di contoh ini, order tetap tersimpan, hanya detail yang dibatalkan.

## Perintah yang tidak bisa di-rollback

**DDL** adalah perintah yang mengubah struktur tabel, seperti `CREATE TABLE`, `ALTER TABLE`, `DROP`, `TRUNCATE`, dan `CREATE INDEX`. Perintah ini melakukan **implicit commit** (commit otomatis tanpa diminta):

- Transaksi yang sedang berjalan langsung di-commit saat itu juga.
- Perintah DDL itu sendiri juga tidak bisa dibatalkan.

Jadi jangan mencampur DDL di tengah transaksi data.

## Lock di InnoDB

InnoDB (mesin penyimpanan bawaan MySQL) mengunci **per baris** (row-level lock), bukan seluruh tabel. Jadi dua transaksi yang mengubah baris berbeda bisa jalan bersamaan.

| Situasi | Hasil |
| --- | --- |
| Session A `UPDATE` baris id=1 (belum commit), session B `UPDATE` baris id=1 | B **menunggu** sampai A commit/rollback |
| Session A `UPDATE` baris id=1, session B `UPDATE` baris id=2 | keduanya jalan, tidak saling tunggu |
| Session A `UPDATE` baris id=1, session B `SELECT` biasa baris id=1 | B tidak menunggu, membaca versi **sebelum** perubahan A (snapshot) |

**Snapshot** di baris terakhir artinya "foto" data pada suatu waktu. `SELECT` biasa membaca foto terakhir yang sudah di-commit, jadi tidak perlu menunggu lock.

Kalau B menunggu terlalu lama, muncul error `Lock wait timeout exceeded` (batas waktunya diatur `innodb_lock_wait_timeout`, default 50 detik).

Penting: lock baris memakai index. Kalau kolom di `WHERE` tidak punya index, misalnya `UPDATE ... WHERE kolom_tanpa_index = ...`, MySQL harus memeriksa banyak baris, dan bisa mengunci jauh lebih banyak baris dari yang diperlukan.

## `SELECT ... FOR UPDATE`

`SELECT` biasa **tidak mengunci** apa pun. Tambahan `FOR UPDATE` membuat baris yang dibaca **dikunci sampai transaksi selesai**. Transaksi lain yang ingin mengubah baris itu, atau ikut `FOR UPDATE` baris yang sama, harus menunggu.

### Masalahnya: dua orang membeli barang terakhir

Stok tinggal 1. Dua orang klik "Beli" di detik yang sama. Tanpa lock, ini bisa terjadi (disebut *lost update*, perubahan yang hilang):

```anim
{
  "title": "Tanpa lock: dua request membeli barang terakhir",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Request A"},
    {"id": "db", "label": "MySQL"},
    {"id": "b", "label": "Request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`SELECT stock`", "id": "a-read"},
    {"from": "db", "to": "a", "label": "1", "dashed": true, "id": "a-got"},
    {"from": "b", "to": "db", "label": "`SELECT stock`", "id": "b-read"},
    {"from": "db", "to": "b", "label": "1", "dashed": true, "id": "b-got"},
    {"from": "a", "to": "db", "label": "`UPDATE stock = 0`", "id": "a-upd"},
    {"from": "b", "to": "db", "label": "`UPDATE stock = 0`", "id": "b-upd"},
    {"from": "db", "to": "db", "label": "terjual dua kali", "id": "twice"}
  ],
  "steps": [
    {"edges": ["a-read", "a-got"], "token": {"edge": "a-got", "label": "stok 1"}, "text": "Stok tinggal 1; Request A membaca stok dan mendapat 1."},
    {"edges": ["b-read", "b-got"], "token": {"edge": "b-got", "label": "stok 1"}, "text": "Request B membaca stok sebelum A sempat mengurangi, jadi B juga mendapat 1."},
    {"edges": ["a-upd"], "token": {"edge": "a-upd", "label": "UPDATE"}, "text": "Request A: stok 1 >= 1, jadi A menjalankan `UPDATE stock = 0` dan membuat order."},
    {"edges": ["b-upd"], "token": {"edge": "b-upd", "label": "UPDATE"}, "text": "Request B juga merasa stoknya cukup (1 >= 1), jadi B ikut `UPDATE stock = 0` dan membuat order."},
    {"nodes": ["db"], "edges": ["twice"], "text": "Barang terjual dua kali; ini disebut lost update (perubahan yang hilang)."}
  ]
}
```

Kedua request membaca stok 1 sebelum ada yang sempat mengurangi, jadi keduanya merasa stoknya cukup.

### Solusinya: kunci baris saat dibaca

Bungkus langkah baca-cek-ubah dalam satu transaksi, dan baca stoknya dengan `FOR UPDATE`:

```sql
START TRANSACTION;  -- mulai transaksi

-- baca stok sambil mengunci barisnya sampai COMMIT
SELECT stock FROM products WHERE id = 1 FOR UPDATE;   -- request kedua menunggu di sini

-- aplikasi cek: stock >= quantity?
UPDATE products SET stock = stock - 2 WHERE id = 1;  -- kurangi stok
INSERT INTO orders (...) VALUES (...);               -- catat order-nya

COMMIT;  -- lock dilepas, request kedua baru membaca stok yang sudah berkurang
```

Urutannya sekarang:

```anim
{
  "title": "Dengan FOR UPDATE: request kedua menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Request A"},
    {"id": "db", "label": "MySQL"},
    {"id": "b", "label": "Request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`SELECT ... FOR UPDATE`", "id": "a-lock"},
    {"from": "db", "to": "a", "label": "stok 1", "dashed": true, "id": "a-got"},
    {"from": "db", "to": "db", "label": "baris dikunci A", "id": "locked"},
    {"from": "b", "to": "db", "label": "`SELECT ... FOR UPDATE`", "id": "b-lock"},
    {"from": "b", "to": "b", "label": "menunggu", "id": "b-wait"},
    {"from": "a", "to": "db", "label": "`UPDATE`, order, `COMMIT`", "id": "a-commit"},
    {"from": "db", "to": "db", "label": "kunci dilepas", "id": "free"},
    {"from": "db", "to": "b", "label": "stok 0", "dashed": true, "id": "b-got"},
    {"from": "b", "to": "b", "label": "stok tidak cukup, tolak", "id": "b-no"}
  ],
  "steps": [
    {"edges": ["a-lock"], "token": {"edge": "a-lock", "label": "FOR UPDATE"}, "text": "Request A membaca stok dengan `SELECT ... FOR UPDATE` di dalam transaksi."},
    {"nodes": ["db"], "edges": ["a-got", "locked"], "token": {"edge": "a-got", "label": "stok 1"}, "text": "Stoknya 1, dan baris itu dikunci sampai transaksi A selesai."},
    {"edges": ["b-lock", "b-wait"], "token": {"edge": "b-lock", "label": "FOR UPDATE"}, "text": "Request B ikut `SELECT ... FOR UPDATE` baris yang sama, jadi B menunggu karena baris sedang dikunci A."},
    {"edges": ["a-commit"], "token": {"edge": "a-commit", "label": "COMMIT"}, "text": "Request A mengurangi stok, membuat order, lalu `COMMIT`."},
    {"nodes": ["db"], "edges": ["free"], "text": "Setelah `COMMIT`, kunci dilepas."},
    {"edges": ["b-got"], "token": {"edge": "b-got", "label": "stok 0"}, "text": "Request B baru lanjut dan membaca stok yang sudah berkurang: 0."},
    {"nodes": ["b"], "edges": ["b-no"], "text": "Stok tidak cukup, jadi B menolak pesanan; seperti antrian di kasir, satu orang dilayani dalam satu waktu."}
  ]
}
```

Seperti antrian di kasir: hanya satu orang dilayani dalam satu waktu untuk barang yang sama.

Kegunaan lain: memotong saldo wallet, memakai kupon yang hanya boleh dipakai sekali, membuat nomor urut invoice.

### Jenis-jenis kunci

| Klausa | Efek |
| --- | --- |
| `FOR UPDATE` | lock eksklusif: transaksi lain tidak bisa mengubah atau mengunci baris itu |
| `FOR SHARE` (dulu `LOCK IN SHARE MODE`) | lock bersama: yang lain boleh membaca dengan `FOR SHARE`, tapi tidak boleh mengubah |
| `FOR UPDATE NOWAIT` | langsung error kalau baris sedang dikunci, tidak menunggu |
| `FOR UPDATE SKIP LOCKED` | lewati baris yang sedang dikunci. Cocok untuk antrian job: banyak worker mengambil job berbeda |

Contoh pemakaian dari tabel di atas (semuanya dijalankan di dalam transaksi):

```sql
START TRANSACTION;  -- mulai transaksi

-- lock bersama: yang lain boleh baca dengan FOR SHARE, tidak boleh ubah
SELECT stock FROM products WHERE id = 1 FOR SHARE;

-- sama dengan FOR SHARE, sintaks lama (sebelum MySQL 8.0)
SELECT stock FROM products WHERE id = 1 LOCK IN SHARE MODE;

-- jangan menunggu: langsung error kalau baris sedang dikunci
SELECT stock FROM products WHERE id = 1 FOR UPDATE NOWAIT;

COMMIT;  -- lepas semua lock
```

Contoh `SKIP LOCKED`: ada tabel `jobs` berisi pekerjaan yang harus diproses, dan beberapa worker (program pemroses) berjalan bersamaan. Setiap worker mengambil job yang **belum dikunci** worker lain, jadi tidak ada job yang dikerjakan dua kali:

```sql
-- worker mengambil 1 job yang belum diambil worker lain
START TRANSACTION;  -- mulai transaksi
-- ambil 1 job pending tertua, lewati job yang sedang dikunci worker lain
SELECT id FROM jobs WHERE status = 'pending' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED;
UPDATE jobs SET status = 'processing' WHERE id = ?;  -- tandai job itu sedang diproses
COMMIT;             -- simpan dan lepas kunci
```

### Alternatif tanpa `SELECT ... FOR UPDATE`: update bersyarat

Untuk kasus sederhana, cukup satu `UPDATE` dengan syarat. Satu perintah `UPDATE` sudah atomik (tidak bisa disela di tengah jalan):

```sql
-- kurangi stok 2, tapi hanya kalau stoknya masih cukup
UPDATE products SET stock = stock - 2 WHERE id = 1 AND stock >= 2;
-- affected rows = 1 → berhasil; 0 → stok tidak cukup
```

Cek **affected rows** (jumlah baris yang berubah) di aplikasi. Kalau 0, berarti syarat `stock >= 2` tidak terpenuhi, jadi stoknya tidak cukup.

## Deadlock

**Deadlock** adalah kondisi saling tunggu yang tidak akan pernah selesai:

```anim
{
  "title": "Deadlock: A dan B saling menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaksi A"},
    {"id": "db", "label": "InnoDB"},
    {"id": "b", "label": "Transaksi B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "kunci baris 1", "id": "a1"},
    {"from": "b", "to": "db", "label": "kunci baris 2", "id": "b2"},
    {"from": "a", "to": "db", "label": "minta baris 2", "id": "a2"},
    {"from": "a", "to": "a", "label": "menunggu B", "id": "a-wait"},
    {"from": "b", "to": "db", "label": "minta baris 1", "id": "b1"},
    {"from": "b", "to": "b", "label": "menunggu A", "id": "b-wait"},
    {"from": "db", "to": "db", "label": "deadlock: satu transaksi dibatalkan", "id": "detect"}
  ],
  "steps": [
    {"edges": ["a1"], "token": {"edge": "a1", "label": "kunci"}, "text": "Transaksi A mengunci baris 1."},
    {"edges": ["b2"], "token": {"edge": "b2", "label": "kunci"}, "text": "Transaksi B mengunci baris 2."},
    {"edges": ["a2", "a-wait"], "text": "A lalu menunggu baris 2, yang sedang dikunci B."},
    {"edges": ["b1", "b-wait"], "text": "B lalu menunggu baris 1, yang sedang dikunci A."},
    {"nodes": ["a", "b"], "text": "A menunggu B, B menunggu A, selamanya; seperti dua mobil berhadapan di jalan sempit."},
    {"nodes": ["db"], "edges": ["detect"], "text": "InnoDB mendeteksi kondisi ini dan membatalkan salah satu transaksi dengan error `Deadlock found when trying to get lock`."}
  ]
}
```

Seperti dua mobil yang berhadapan di jalan sempit dan tidak ada yang mau mundur. InnoDB mendeteksi kondisi ini dan membatalkan salah satu transaksi dengan error:

```text
Deadlock found when trying to get lock; try restarting transaction
```

Cara mengurangi:

- Kunci baris dalam **urutan yang sama** di semua kode. Misalnya saat transfer saldo antar dua akun, selalu kunci id yang lebih kecil dulu.
- Buat transaksi sesingkat mungkin. Jangan memanggil API eksternal atau menunggu input user di tengah transaksi.
- Aplikasi harus siap **mengulang** transaksi yang gagal karena deadlock.
- `SHOW ENGINE INNODB STATUS` menampilkan deadlock terakhir untuk dianalisis.

## Isolation level (lanjutan)

**Isolation level** mengatur seberapa banyak satu transaksi bisa "melihat" perubahan dari transaksi lain yang berjalan bersamaan. Makin ketat levelnya, makin sedikit masalah baca, tapi makin banyak yang harus saling menunggu.

Tiga masalah baca yang mungkin terjadi:

- **Dirty read**: membaca data yang **belum di-commit** transaksi lain. Kalau transaksi itu lalu di-rollback, kita sudah membaca data yang sebenarnya tidak pernah ada.
- **Non-repeatable read**: membaca baris yang sama dua kali dalam satu transaksi, hasilnya **berbeda** (karena transaksi lain mengubahnya dan commit di antaranya).
- **Phantom read**: menjalankan query yang sama dua kali, **jumlah barisnya berbeda** (karena transaksi lain menambah atau menghapus baris).

| Level | Dirty read | Non-repeatable read | Phantom read |
| --- | --- | --- | --- |
| `READ UNCOMMITTED` | bisa | bisa | bisa |
| `READ COMMITTED` | tidak | bisa | bisa |
| `REPEATABLE READ` (**default InnoDB**) | tidak | tidak | sebagian besar dicegah |
| `SERIALIZABLE` | tidak | tidak | tidak |

```anim
{
  "title": "Dirty read: membaca data yang belum di-commit",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaksi A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Transaksi B"}
  ],
  "edges": [
    {"from": "b", "to": "db", "label": "ubah data, belum commit", "id": "b-upd"},
    {"from": "a", "to": "db", "label": "baca data itu", "id": "a-read"},
    {"from": "db", "to": "a", "label": "belum di-commit", "dashed": true, "id": "a-got"},
    {"from": "b", "to": "db", "label": "`ROLLBACK`", "id": "b-rb"},
    {"from": "a", "to": "a", "label": "data yang tidak pernah ada", "id": "a-note"}
  ],
  "steps": [
    {"edges": ["b-upd"], "token": {"edge": "b-upd", "label": "UPDATE"}, "text": "Transaksi B mengubah data, tapi belum di-commit."},
    {"edges": ["a-read", "a-got"], "token": {"edge": "a-got", "label": "belum commit"}, "text": "Transaksi A membaca data yang belum di-commit itu: dirty read."},
    {"edges": ["b-rb"], "token": {"edge": "b-rb", "label": "ROLLBACK"}, "text": "Transaksi B lalu di-rollback, jadi perubahannya batal."},
    {"nodes": ["a"], "edges": ["a-note"], "text": "A sudah membaca data yang sebenarnya tidak pernah ada; hanya `READ UNCOMMITTED` yang membiarkan ini."}
  ]
}
```

```anim
{
  "title": "Non-repeatable read: baris yang sama, hasil berbeda",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaksi A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Transaksi B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "baca baris", "id": "a-r1"},
    {"from": "db", "to": "a", "label": "nilai lama", "dashed": true, "id": "a-g1"},
    {"from": "b", "to": "db", "label": "ubah baris, `COMMIT`", "id": "b-upd"},
    {"from": "a", "to": "db", "label": "baca lagi", "id": "a-r2"},
    {"from": "db", "to": "a", "label": "nilai berbeda", "dashed": true, "id": "a-g2"}
  ],
  "steps": [
    {"edges": ["a-r1", "a-g1"], "token": {"edge": "a-g1", "label": "nilai lama"}, "text": "Transaksi A membaca satu baris."},
    {"edges": ["b-upd"], "token": {"edge": "b-upd", "label": "COMMIT"}, "text": "Di antaranya, transaksi B mengubah baris itu dan commit."},
    {"edges": ["a-r2", "a-g2"], "token": {"edge": "a-g2", "label": "nilai berbeda"}, "text": "A membaca baris yang sama lagi di transaksi yang sama, hasilnya berbeda."},
    {"nodes": ["a"], "text": "Ini bisa terjadi di `READ COMMITTED`; `REPEATABLE READ` (default InnoDB) mencegahnya."}
  ]
}
```

```anim
{
  "title": "Phantom read: query sama, jumlah baris berbeda",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Transaksi A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "Transaksi B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "jalankan query", "id": "a-q1"},
    {"from": "db", "to": "a", "label": "sejumlah baris", "dashed": true, "id": "a-n1"},
    {"from": "b", "to": "db", "label": "tambah baris, `COMMIT`", "id": "b-ins"},
    {"from": "a", "to": "db", "label": "query yang sama", "id": "a-q2"},
    {"from": "db", "to": "a", "label": "jumlah baris beda", "dashed": true, "id": "a-n2"}
  ],
  "steps": [
    {"edges": ["a-q1", "a-n1"], "token": {"edge": "a-n1", "label": "baris"}, "text": "Transaksi A menjalankan sebuah query dan mendapat sejumlah baris."},
    {"edges": ["b-ins"], "token": {"edge": "b-ins", "label": "INSERT"}, "text": "Transaksi B menambah (atau menghapus) baris lalu commit."},
    {"edges": ["a-q2", "a-n2"], "token": {"edge": "a-n2", "label": "baris"}, "text": "A menjalankan query yang sama lagi, jumlah barisnya berbeda."},
    {"nodes": ["a"], "text": "`REPEATABLE READ` sebagian besar mencegahnya; `SERIALIZABLE` mencegahnya sepenuhnya."}
  ]
}
```

Cara melihat dan mengganti isolation level untuk koneksi saat ini:

```sql
SELECT @@transaction_isolation;                          -- lihat isolation level saat ini
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;  -- ganti ke READ COMMITTED untuk koneksi ini

-- level lain dari tabel di atas
SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;  -- boleh baca data yang belum commit
SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;      -- paling ketat, paling banyak menunggu
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;   -- kembali ke default InnoDB
```

**Yang perlu diingat dari level default (`REPEATABLE READ`):** di dalam satu transaksi, `SELECT` biasa selalu melihat snapshot (foto) yang sama, yaitu foto saat `SELECT` pertama dijalankan. Perubahan yang di-commit transaksi lain setelah itu tidak terlihat.

Karena itu, kalau kita mau **mengubah data berdasarkan nilai yang dibaca** (misalnya cek stok lalu kurangi), bacanya harus pakai `FOR UPDATE`. Dengan begitu kita mendapat nilai terbaru, dan barisnya sekaligus terkunci.

## Mencoba lock dengan dua session

Cara paling mudah memahami lock adalah mencobanya. Buka dua tab di MySQL Workbench (atau dua terminal `mysql`), lalu jalankan bergantian:

```sql
-- Session A
START TRANSACTION;                                         -- mulai transaksi
UPDATE merchants SET balance = balance + 10 WHERE id = 1;  -- ubah saldo, baris id=1 ikut terkunci
-- belum commit

-- Session B
UPDATE merchants SET balance = balance + 20 WHERE id = 1;  -- baris sama: menggantung (menunggu)

-- Session A
COMMIT;    -- simpan dan lepas kunci, session B langsung lanjut
```

Perhatikan: `UPDATE` di session B tidak selesai (menggantung) sampai session A menjalankan `COMMIT`.

```anim
{
  "title": "Dua session mengubah baris yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "Session A"},
    {"id": "db", "label": "MySQL"},
    {"id": "b", "label": "Session B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "label": "`UPDATE ... id = 1`", "id": "a-upd"},
    {"from": "db", "to": "db", "label": "baris id=1 terkunci", "id": "locked"},
    {"from": "b", "to": "db", "label": "`UPDATE ... id = 1`", "id": "b-upd"},
    {"from": "b", "to": "b", "label": "menggantung", "id": "b-hang"},
    {"from": "a", "to": "db", "label": "`COMMIT`", "id": "a-commit"},
    {"from": "db", "to": "b", "label": "lanjut", "dashed": true, "id": "b-go"}
  ],
  "steps": [
    {"edges": ["a-upd"], "token": {"edge": "a-upd", "label": "UPDATE"}, "text": "Session A memulai transaksi dan meng-`UPDATE` baris id=1, tapi belum commit."},
    {"nodes": ["db"], "edges": ["locked"], "text": "Baris id=1 sekarang ikut terkunci."},
    {"edges": ["b-upd", "b-hang"], "token": {"edge": "b-upd", "label": "UPDATE"}, "text": "Session B meng-`UPDATE` baris yang sama, jadi perintahnya menggantung (menunggu)."},
    {"edges": ["a-commit"], "token": {"edge": "a-commit", "label": "COMMIT"}, "text": "Session A menjalankan `COMMIT`: perubahan disimpan dan kunci dilepas."},
    {"nodes": ["b"], "edges": ["b-go"], "token": {"edge": "b-go", "label": "lanjut"}, "text": "Session B langsung lanjut, dan `UPDATE`-nya selesai."}
  ]
}
```

## Ringkasan

| Kebutuhan | Pakai |
| --- | --- |
| beberapa perintah harus berhasil semua atau batal semua | `START TRANSACTION` ... `COMMIT` / `ROLLBACK` |
| baca lalu ubah berdasarkan nilai itu (stok, saldo, kupon) | `SELECT ... FOR UPDATE` di dalam transaksi |
| kurangi stok/saldo dengan syarat sederhana | satu `UPDATE ... WHERE stock >= n`, cek affected rows |
| banyak worker mengambil job berbeda | `FOR UPDATE SKIP LOCKED` |
| menghindari deadlock | kunci dengan urutan yang sama, transaksi singkat, siap mengulang |
