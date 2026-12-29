Query yang benar belum tentu cepat. Halaman ini membahas index yang tepat untuk sebuah query, index untuk foreign key, pagination yang tetap cepat di halaman belakang, dan cara mengecek "ada atau tidak" tanpa menghitung semua baris.

## 21. Composite index harus di tabel yang difilter

**Masalahnya:** query "payment sukses milik merchant 1 sejak 1 Januari 2026" sering dijalankan dan mulai lambat. Kita ingin membuat **composite index** (satu index yang berisi beberapa kolom sekaligus) supaya query ini cepat.

**Data:**

`payments`

| id | merchant_id | status | created_at |
| --- | --- | --- | --- |
| 1 | 1 | success | 2025-12-30 10:00:00 |
| 2 | 1 | success | 2026-01-05 09:00:00 |
| 3 | 1 | failed | 2026-01-06 11:00:00 |
| 4 | 2 | success | 2026-01-07 08:00:00 |
| 5 | 1 | success | 2026-02-10 14:00:00 |

**MySQL:**

```sql
-- SALAH: index di tabel merchants (id sudah primary key, dan yang dicari adalah payments)
ALTER TABLE merchants ADD INDEX idx_x (id, status, created_at);

-- BENAR: index di tabel yang difilter; kolom "=" di depan, kolom rentang di belakang
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);

-- cek apakah query ini memakai index yang baru dibuat
EXPLAIN
SELECT * FROM payments
WHERE merchant_id = 1 AND status = 'success' AND created_at >= '2026-01-01';
```

**PostgreSQL:**

```sql
-- SALAH: index di tabel merchants (id sudah primary key, dan yang dicari adalah payments)
CREATE INDEX idx_x ON merchants (id, status, created_at);

-- BENAR: index di tabel yang difilter; kolom "=" di depan, kolom rentang di belakang
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);

-- cek apakah query ini memakai index yang baru dibuat
EXPLAIN
SELECT * FROM payments
WHERE merchant_id = 1 AND status = 'success' AND created_at >= '2026-01-01';
```

**GORM (PostgreSQL):**

```go
// index ditulis di tag struct; field dengan nama index yang sama digabung jadi satu index
type Payment struct {
	ID         int64
	MerchantID int64  `gorm:"index:idx_payments_merchant_status_created,priority:1"`
	CustomerID *int64 // pointer karena boleh NULL (tamu tanpa akun)
	Amount     int64
	Status     string    `gorm:"index:idx_payments_merchant_status_created,priority:2"`
	CreatedAt  time.Time `gorm:"index:idx_payments_merchant_status_created,priority:3"`
}

// buat index ini saja (AutoMigrate juga membuatnya kalau belum ada)
err := db.Migrator().CreateIndex(&Payment{}, "idx_payments_merchant_status_created")
// CREATE INDEX IF NOT EXISTS "idx_payments_merchant_status_created" ON "payments" ("merchant_id","status","created_at")

// query yang dibantu index di atas
// input: merchantID, status, since (1, PaymentSuccess, dan 1 Januari 2026 untuk SQL di atas; PaymentSuccess = "success")
var payments []Payment
err = db.Where("merchant_id = ? AND status = ? AND created_at >= ?", merchantID, status, since).
	Find(&payments).Error
```

`priority` menentukan urutan kolom di index (1 = kolom pertama). Di PostgreSQL, GORM membuat field `string` sebagai kolom `text`, dan kolom `text` bisa langsung dijadikan index, jadi tidak perlu tag `size`.

**Hasil** (query `SELECT` di atas, tanpa `EXPLAIN`):

| id | merchant_id | status | created_at |
| --- | --- | --- | --- |
| 2 | 1 | success | 2026-01-05 09:00:00 |
| 5 | 1 | success | 2026-02-10 14:00:00 |

Id 1 terlalu lama (2025), id 3 `failed`, dan id 4 milik merchant 2. Index tidak mengubah hasil, hanya mempercepat cara database menemukannya.

**Index harus dibuat di tabel yang ada di `FROM`/`WHERE` query-nya**, dalam contoh ini `payments`, bukan `merchants`. Index di `merchants` tidak membantu mencari baris di `payments`. Kolom `merchants.id` juga sudah primary key, jadi sudah punya index. Di model kita, `merchants` bahkan tidak punya kolom `status` dan `created_at`, jadi perintah yang salah itu langsung error. Kesalahan ini sering muncul karena soalnya menyebut "query payment per merchant", lalu kata "merchant" membuat kita membuka tabel yang salah.

**Cara kerja composite index:** di dalam index, baris diurutkan dulu per `merchant_id`, lalu per `status` di dalam merchant yang sama, lalu per `created_at`. Mirip buku telepon yang diurutkan per kota, lalu per nama. Untuk `merchant_id = 1` dan `status = 'success'`, semua barisnya berdekatan dan sudah urut berdasarkan `created_at`. Database langsung lompat ke `2026-01-01`, lalu membaca sampai habis.

```anim
{
  "title": "Mencari lewat index (merchant_id, status, created_at)",
  "layout": "flow",
  "nodes": [
    {"id": "m", "label": "`merchant_id = 1`"},
    {"id": "s", "label": "`status = 'success'`"},
    {"id": "c", "label": "`created_at`", "sub": "mulai 2026-01-01"},
    {"id": "r", "label": "hasil", "sub": "id 2, 5"}
  ],
  "edges": [
    {"from": "m", "to": "s"},
    {"from": "s", "to": "c"},
    {"from": "c", "to": "r"}
  ],
  "steps": [
    {"nodes": ["m"], "text": "Di dalam index, baris diurutkan dulu per `merchant_id`, seperti buku telepon yang diurutkan per kota."},
    {"nodes": ["s"], "edges": ["m>s"], "text": "Lalu per `status` di dalam merchant yang sama, jadi semua baris merchant 1 yang `success` berdekatan."},
    {"nodes": ["c"], "edges": ["s>c"], "token": {"edge": "s>c", "label": "lompat"}, "text": "Baris-baris itu sudah urut per `created_at`, jadi database langsung lompat ke `2026-01-01`."},
    {"nodes": ["r"], "edges": ["c>r"], "token": {"edge": "c>r", "label": "baca"}, "text": "Lalu membaca sampai habis: id 2 dan 5."}
  ]
}
```

**Urutan kolom:** kolom yang dibandingkan dengan `=` di depan, kolom yang memakai rentang (`>=`, `<`) di belakang. Kalau `created_at` ditaruh di depan, baris milik merchant 1 tersebar di seluruh rentang tanggal, dan database harus memeriksa lebih banyak baris.

Index ini juga terpakai untuk query yang hanya memfilter `merchant_id`, atau `merchant_id` + `status`, karena kolom itu ada di depan. Untuk query yang hanya memfilter `status`, index ini tidak bisa dipakai dengan efisien.

**Membaca `EXPLAIN`:** `EXPLAIN` menampilkan rencana database untuk menjalankan query, tanpa menjalankannya. Di tabel sekecil contoh ini, database bisa saja tetap memilih membaca seluruh tabel karena itu lebih cepat. Index baru terasa manfaatnya di tabel besar.

Bedanya MySQL dan PostgreSQL:

- MySQL menerima `ALTER TABLE ... ADD INDEX` dan `CREATE INDEX`. PostgreSQL hanya punya `CREATE INDEX`.
- Tampilan `EXPLAIN` berbeda. MySQL menampilkan tabel; lihat kolom `key`, isinya nama index yang dipakai (atau `NULL` kalau tidak ada). PostgreSQL menampilkan rencana berupa baris-baris teks bertingkat; cari baris seperti `Index Scan using idx_payments_merchant_status_created` atau `Bitmap Index Scan on idx_payments_merchant_status_created`. Kalau yang muncul `Seq Scan on payments`, seluruh tabel dibaca. Penjelasan lengkapnya ada di [bab EXPLAIN MySQL](#mysql--user-explain) dan [bab EXPLAIN PostgreSQL](#postgresql--role-explain).
- Di PostgreSQL, `CREATE INDEX` biasa menahan `INSERT`, `UPDATE`, dan `DELETE` ke tabel itu sampai index selesai dibuat. Untuk tabel besar yang sedang dipakai, ada `CREATE INDEX CONCURRENTLY`, yang tidak menahan tulis tapi lebih lama dan tidak bisa dijalankan di dalam transaksi.

## 22. Index untuk setiap foreign key

**Masalahnya:** **foreign key** adalah kolom yang menunjuk ke baris di tabel lain, misalnya `payments.customer_id` yang menunjuk ke `customers.id`. PostgreSQL **tidak** otomatis membuat index untuk kolom foreign key (MySQL/InnoDB membuatnya otomatis). Tanpa index, `JOIN` lewat kolom itu jadi lambat. `DELETE` di tabel induk juga lambat, karena PostgreSQL harus mencari baris anak di seluruh tabel anak. Kita ingin mencari foreign key yang belum punya index, lalu membuatnya.

**Data:**

`payments` (foreign key dan index yang sudah ada)

| kolom | foreign key ke | index yang diawali kolom ini |
| --- | --- | --- |
| merchant_id | merchants.id | ada: `idx_payments_merchant_status_created` (trik 21) |
| customer_id | customers.id | belum ada |

**MySQL:**

```sql
-- InnoDB otomatis membuat index saat foreign key dibuat (kalau belum ada index yang diawali kolom itu)
ALTER TABLE payments
  ADD CONSTRAINT fk_payments_customer FOREIGN KEY (customer_id) REFERENCES customers (id);

-- lihat daftar index payments: index untuk customer_id sudah ada
SHOW INDEX FROM payments;
```

**PostgreSQL:**

```sql
-- 1) cari FK yang belum punya index (versi sederhana: kolom pertama FK)
SELECT c.conrelid::regclass AS table_name, a.attname AS fk_column
FROM pg_constraint c
JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
WHERE c.contype = 'f'          -- hanya constraint foreign key
  AND NOT EXISTS (              -- yang tidak punya index diawali kolom itu
      SELECT 1 FROM pg_index i
      WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1]
  );

-- 2) buat index untuk FK yang muncul di hasil
CREATE INDEX idx_payments_customer_id ON payments (customer_id);
```

**GORM (PostgreSQL):**

```go
// tag index di setiap field foreign key; nama index dibuat GORM: idx_payments_merchant_id, idx_payments_customer_id
type Payment struct {
	ID         int64
	MerchantID int64  `gorm:"index"`
	CustomerID *int64 `gorm:"index"` // pointer karena boleh NULL (tamu tanpa akun)
	Amount     int64
	Status     string
	CreatedAt  time.Time
}

// buat index customer_id saja; nama field juga bisa dipakai untuk menunjuk index-nya
err := db.Migrator().CreateIndex(&Payment{}, "CustomerID")
// CREATE INDEX IF NOT EXISTS "idx_payments_customer_id" ON "payments" ("customer_id")
```

`AutoMigrate` membuat constraint foreign key kalau relasinya ditulis di struct (misalnya field `Payments []Payment` di `Merchant`), tapi index hanya dibuat untuk field yang punya tag `index` atau `uniqueIndex`. Jadi di PostgreSQL, kolom foreign key tetap tanpa index kalau tag-nya tidak ditulis. Kalau composite index dari trik 21 sudah ada, tag `index` di `MerchantID` tidak perlu, karena index itu sudah diawali `merchant_id`.

**Hasil** (query pencari di PostgreSQL, sebelum index dibuat):

| table_name | fk_column |
| --- | --- |
| payments | customer_id |

`merchant_id` tidak muncul, karena sudah ada index yang diawali kolom itu. Setelah `CREATE INDEX idx_payments_customer_id` dijalankan, query pencari tidak mengembalikan baris lagi. Di MySQL, `SHOW INDEX FROM payments` sudah menampilkan index untuk `customer_id` sejak foreign key dibuat. Biasanya nama index-nya sama dengan nama constraint, di contoh ini `fk_payments_customer`.

**Kenapa index foreign key penting?**

- **JOIN dan filter.** Query seperti `JOIN payments p ON p.customer_id = c.id` atau `WHERE customer_id = 5` mencari baris lewat kolom ini. Tanpa index, seluruh tabel `payments` dibaca.
- **DELETE di tabel induk.** Saat `DELETE FROM customers WHERE id = 5`, database harus mengecek apakah masih ada payment dengan `customer_id = 5` (untuk menolak hapus, atau ikut menghapus kalau memakai `ON DELETE CASCADE`). Tanpa index, pengecekan ini membaca seluruh tabel `payments` untuk setiap customer yang dihapus.

**Cara membaca query pencari:**

- `pg_constraint` berisi semua constraint. `contype = 'f'` berarti foreign key.
- `conkey` adalah daftar nomor kolom foreign key. `conkey[1]` adalah kolom pertama, karena array PostgreSQL mulai dari 1.
- `pg_attribute` dipakai untuk mengubah nomor kolom menjadi nama kolom.
- `pg_index.indkey` adalah daftar nomor kolom sebuah index. `indkey[0]` adalah kolom pertama, karena tipe ini mulai dari 0.

Query ini versi sederhana: hanya mengecek kolom pertama dari setiap foreign key, dan hanya mengecek apakah kolom itu menjadi kolom pertama sebuah index.

Bedanya MySQL dan PostgreSQL:

- MySQL/InnoDB membutuhkan index di kolom foreign key, jadi index itu dibuat otomatis kalau belum ada. PostgreSQL tidak membuatnya, jadi kita yang harus ingat.

## 23. Pagination cepat untuk tabel besar (keyset)

**Masalahnya:** kita ingin menampilkan payment terbaru per halaman. **Pagination** adalah membagi hasil menjadi halaman-halaman, misalnya 20 baris per halaman. Cara biasa dengan `LIMIT ... OFFSET ...` makin lambat di halaman belakang.

**Pahami dulu dengan contoh kecil.** Tabel `payments` berisi 7 baris. Kita tampilkan yang terbaru dulu (`ORDER BY id DESC`), 3 baris per halaman.

`payments`

| id |
| --- |
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |
| 6 |
| 7 |

**Cara biasa, `OFFSET`:** halaman ke-n artinya "lewati (n - 1) × 3 baris, lalu ambil 3".

```sql
SELECT * FROM payments ORDER BY id DESC LIMIT 3 OFFSET 0;  -- halaman 1
SELECT * FROM payments ORDER BY id DESC LIMIT 3 OFFSET 3;  -- halaman 2
SELECT * FROM payments ORDER BY id DESC LIMIT 3 OFFSET 6;  -- halaman 3
```

**Keyset:** ingat id terakhir yang sudah tampil, lalu minta baris setelahnya.

```sql
SELECT * FROM payments ORDER BY id DESC LIMIT 3;               -- halaman 1
SELECT * FROM payments WHERE id < 5 ORDER BY id DESC LIMIT 3;  -- halaman 2: 5 = id terakhir di halaman 1
SELECT * FROM payments WHERE id < 2 ORDER BY id DESC LIMIT 3;  -- halaman 3: 2 = id terakhir di halaman 2
```

**Hasil** (sama untuk kedua cara):

| halaman | id |
| --- | --- |
| 1 | 7, 6, 5 |
| 2 | 4, 3, 2 |
| 3 | 1 |

Isinya sama. Bedanya ada di cara database mencarinya:

1. **`OFFSET 6`**: database membaca 7, 6, 5, 4, 3, 2, membuang keenamnya, baru mengambil 1. Makin belakang halamannya, makin banyak baris yang dibaca lalu dibuang. Untuk halaman ke-5.001 dengan 20 baris per halaman, yang dibuang 100.000 baris.
2. **`WHERE id < 2`**: database memakai index (di sini primary key `id`) untuk langsung loncat ke posisi id 2, lalu mengambil baris sesudahnya. Kecepatannya sama, di halaman 1 maupun halaman 5.001.

```anim
{
  "title": "Halaman 3: OFFSET 6 vs keyset",
  "layout": "flow",
  "nodes": [
    {"id": "st", "label": "awal"},
    {"id": "p1", "label": "7, 6, 5"},
    {"id": "p2", "label": "4, 3, 2"},
    {"id": "p3", "label": "1"}
  ],
  "edges": [
    {"from": "st", "to": "p1"},
    {"from": "p1", "to": "p2"},
    {"from": "p2", "to": "p3"},
    {"from": "st", "to": "p3", "label": "`WHERE id < 2`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["p1"], "edges": ["st>p1"], "token": {"edge": "st>p1", "label": "baca"}, "text": "`OFFSET 6`: database mulai dari awal dan membaca 7, 6, 5."},
    {"nodes": ["p2"], "edges": ["p1>p2"], "token": {"edge": "p1>p2", "label": "baca"}, "text": "Lalu membaca 4, 3, 2, dan membuang keenamnya."},
    {"nodes": ["p3"], "edges": ["p2>p3"], "token": {"edge": "p2>p3", "label": "ambil"}, "text": "Baru mengambil 1."},
    {"nodes": ["p1", "p2"], "text": "Makin belakang halamannya, makin banyak yang dibaca lalu dibuang: di halaman 5.001 (20 baris per halaman), 100.000 baris."},
    {"nodes": ["p3"], "edges": ["st>p3"], "token": {"edge": "st>p3", "label": "id < 2"}, "text": "Keyset `WHERE id < 2`: database memakai index untuk langsung loncat ke posisi id 2, lalu mengambil baris sesudahnya."},
    {"nodes": ["p3"], "text": "Kecepatannya sama di halaman 1 maupun 5.001, seperti memakai pembatas buku."}
  ]
}
```

Mirip membaca buku. `OFFSET` seperti menghitung lembar dari halaman pertama setiap kali mau lanjut membaca. Keyset seperti memakai pembatas buku.

`OFFSET` juga punya masalah kedua: **datanya bisa bergeser**. Misalnya user sedang melihat halaman 1 (7, 6, 5), lalu payment baru dengan id 8 masuk. Saat user membuka halaman 2, `OFFSET 3` melewati 8, 7, 6, jadi hasilnya 5, 4, 3, dan payment 5 tampil dua kali. Sebaliknya, kalau payment 6 dihapus, halaman 2 menjadi 3, 2, 1, dan payment 4 tidak pernah tampil. Keyset `WHERE id < 5` tetap menghasilkan 4, 3, 2, karena patokannya id terakhir, bukan nomor urut baris.

Nilai yang diingat (di sini id terakhir) disebut **cursor**. Server mengirim cursor bersama isi halaman, lalu client mengirimkannya kembali saat meminta halaman berikutnya, misalnya `GET /payments?cursor=5`. Karena itu keyset juga disebut *cursor pagination*. Kalau urutannya naik (`ORDER BY id`), tandanya dibalik menjadi `WHERE id > id_terakhir`, seperti query `id > 100020` di bawah.

```anim
{
  "title": "Cursor pagination: cursor bolak-balik antara client dan server",
  "layout": "sequence",
  "nodes": [
    {"id": "cl", "label": "client"},
    {"id": "sv", "label": "server"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "cl", "to": "sv", "label": "`GET /payments`", "id": "g1"},
    {"from": "sv", "to": "db", "label": "`LIMIT 3`", "id": "q1"},
    {"from": "db", "to": "sv", "label": "7, 6, 5", "dashed": true, "id": "r1"},
    {"from": "sv", "to": "cl", "label": "7, 6, 5 + cursor 5", "dashed": true, "id": "s1"},
    {"from": "cl", "to": "sv", "label": "`?cursor=5`", "id": "g2"},
    {"from": "sv", "to": "db", "label": "`WHERE id < 5`", "id": "q2"},
    {"from": "db", "to": "sv", "label": "4, 3, 2", "dashed": true, "id": "r2"},
    {"from": "sv", "to": "cl", "label": "4, 3, 2 + cursor 2", "dashed": true, "id": "s2"}
  ],
  "steps": [
    {"edges": ["g1"], "token": {"edge": "g1", "label": "halaman 1"}, "text": "Client meminta halaman pertama."},
    {"edges": ["q1", "r1"], "token": {"edge": "r1", "label": "7, 6, 5"}, "text": "Server menjalankan `ORDER BY id DESC LIMIT 3` dan mendapat 7, 6, 5."},
    {"edges": ["s1"], "token": {"edge": "s1", "label": "cursor 5"}, "text": "Server mengirim isi halaman bersama cursor, yaitu id terakhir: 5."},
    {"edges": ["g2"], "token": {"edge": "g2", "label": "cursor 5"}, "text": "Client mengirim cursor itu kembali saat meminta halaman berikutnya: `GET /payments?cursor=5`."},
    {"edges": ["q2", "r2"], "token": {"edge": "r2", "label": "4, 3, 2"}, "text": "Server menjalankan `WHERE id < 5 ORDER BY id DESC LIMIT 3` dan mendapat 4, 3, 2."},
    {"edges": ["s2"], "token": {"edge": "s2", "label": "cursor 2"}, "text": "Halaman 2 dikirim bersama cursor baru: 2."}
  ]
}
```

Contoh utama di bawah memakai urutan `created_at` terbaru. Beberapa payment bisa punya `created_at` yang sama persis, jadi posisi terakhir diingat sebagai **pasangan** `(created_at, id)`.

**Data:**

`payments`

| id | created_at |
| --- | --- |
| 529 | 2026-03-01 09:00:00 |
| 530 | 2026-03-01 11:00:00 |
| 531 | 2026-03-01 10:00:00 |
| 532 | 2026-03-01 10:00:00 |
| 533 | 2026-03-01 10:00:00 |

Tiga baris punya waktu yang sama persis (10:00). Dengan `ORDER BY created_at DESC, id DESC` dan 3 baris per halaman, halaman 1 berisi 530, 533, 532. Baris terakhirnya `(10:00, 532)`, dan itulah nilai yang dipakai untuk meminta halaman 2.

**MySQL:**

```sql
-- index untuk urutan halaman (bisa dibaca maju maupun mundur)
CREATE INDEX idx_payments_created_id ON payments (created_at, id);

-- OFFSET besar lambat: MySQL tetap membaca lalu membuang 100.000 baris pertama
SELECT * FROM payments ORDER BY id LIMIT 20 OFFSET 100000;

-- keyset: lanjut dari id terakhir halaman sebelumnya
SELECT * FROM payments WHERE id > 100020 ORDER BY id LIMIT 20;

-- urut created_at terbaru (tidak unik): pakai pasangan (created_at, id) sebagai penentu
SELECT * FROM payments
WHERE created_at < '2026-03-01 10:00:00'                     -- lebih lama dari baris terakhir
   OR (created_at = '2026-03-01 10:00:00' AND id < 532)      -- waktu sama: lanjut dari id terakhir
ORDER BY created_at DESC, id DESC
LIMIT 3;   -- 3 baris per halaman, sesuai data contoh
```

**PostgreSQL:**

```sql
-- index untuk urutan halaman (bisa dibaca maju maupun mundur)
CREATE INDEX idx_payments_created_id ON payments (created_at, id);

-- OFFSET besar lambat: PostgreSQL tetap membaca lalu membuang 100.000 baris pertama
SELECT * FROM payments ORDER BY id LIMIT 20 OFFSET 100000;

-- keyset: lanjut dari id terakhir halaman sebelumnya
SELECT * FROM payments WHERE id > 100020 ORDER BY id LIMIT 20;

-- urut created_at terbaru (tidak unik): bandingkan pasangan (created_at, id) sekaligus
SELECT * FROM payments
WHERE (created_at, id) < ('2026-03-01 10:00:00', 532)        -- lebih lama dari baris terakhir
ORDER BY created_at DESC, id DESC
LIMIT 3;   -- 3 baris per halaman, sesuai data contoh
```

**GORM (PostgreSQL):**

```go
// input: lastID, lastAt = id dan created_at baris terakhir halaman sebelumnya, limit = jumlah baris per halaman

// halaman berikutnya, urut id: lanjut dari id terakhir halaman sebelumnya
var pageByID []Payment
err := db.Where("id > ?", lastID).Order("id").Limit(limit).Find(&pageByID).Error

// halaman berikutnya, urut created_at terbaru: pasangan (created_at, id)
var pageByTime []Payment
err = db.Where("(created_at, id) < (?, ?)", lastAt, lastID).
	Order("created_at DESC, id DESC").
	Limit(limit).
	Find(&pageByTime).Error
```

`lastID` dan `lastAt` diambil dari baris terakhir halaman sebelumnya, misalnya `pageByTime[len(pageByTime)-1]`. Biasanya nilainya dikirim ke client sebagai "cursor", lalu client mengirimkannya kembali untuk meminta halaman berikutnya.

**Hasil** (halaman 2, query terakhir):

| id | created_at |
| --- | --- |
| 531 | 2026-03-01 10:00:00 |
| 529 | 2026-03-01 09:00:00 |

533 dan 532 jamnya sama dengan baris terakhir, tapi sudah tampil di halaman 1. 531 jamnya sama dan id-nya lebih kecil dari 532, jadi ikut. 529 lebih lama, jadi ikut. Tidak ada baris yang terlewat atau muncul dua kali.

Kalau hanya memakai `created_at < '2026-03-01 10:00:00'`, baris 531 akan **terlewat**, karena waktunya sama dengan baris terakhir halaman 1.

Kalau urutannya berdasarkan kolom yang tidak unik (misalnya `created_at`), pakai pasangan (kolom, id) supaya tidak ada baris yang terlewat atau dobel. `id` menjadi penentu kalau ada beberapa payment dengan waktu yang sama.

`(created_at, id) < ('2026-03-01 10:00:00', 532)` adalah perbandingan dua kolom sekaligus. Artinya: `created_at` lebih kecil, **atau** `created_at` sama tapi `id` lebih kecil. Maknanya sama persis dengan bentuk `OR` di versi MySQL.

Kekurangan keyset: tidak bisa loncat langsung ke halaman tertentu (misalnya halaman 50). Tapi cocok untuk infinite scroll dan API "load more".

Bedanya MySQL dan PostgreSQL:

- PostgreSQL bisa memakai composite index `(created_at, id)` untuk perbandingan baris `(a, b) < (x, y)`, jadi bentuk ini ringkas sekaligus cepat. MySQL juga menerima tulisan ini, tapi tidak selalu bisa memakai index untuknya, jadi di MySQL lebih aman ditulis dengan `OR`.

## 24. Cek "ada atau tidak" dan `COUNT(*)` di tabel besar

**Masalahnya:** ada dua soal yang mirip:

1. Mengecek apakah user 5 punya order. Sering ditulis dengan `COUNT(*)` lalu dicek apakah hasilnya lebih dari 0.
2. Menampilkan jumlah seluruh payment di dashboard. `SELECT COUNT(*) FROM payments` terasa lambat di tabel berisi jutaan baris.

**Data:**

`orders`

| id | user_id |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 1 |
| 5 | 2 |

User 1 punya 3 order, user 2 punya 2 order, dan user 5 tidak punya order.

**MySQL:**

```sql
-- membaca semua baris yang cocok hanya untuk tahu > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- lebih baik: berhenti di baris pertama yang cocok
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;

-- jumlah tepat seluruh tabel: lambat di tabel besar
SELECT COUNT(*) FROM payments;

-- perkiraan jumlah baris (kasar untuk InnoDB), hasilnya instan
SELECT TABLE_ROWS AS estimate
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payments';
```

**PostgreSQL:**

```sql
-- membaca semua baris yang cocok hanya untuk tahu > 0
SELECT COUNT(*) FROM orders WHERE user_id = 5;

-- lebih baik: berhenti di baris pertama yang cocok
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5) AS has_order;

-- jumlah tepat seluruh tabel: lambat di tabel besar
SELECT COUNT(*) FROM payments;

-- perkiraan jumlah baris dari statistik, hasilnya instan
SELECT reltuples::bigint AS estimate FROM pg_class WHERE oid = 'payments'::regclass;
```

**GORM (PostgreSQL):**

```go
// input: userID = user yang dicek (5 untuk SQL EXISTS di atas)

// apakah user sudah pernah order?
var has bool
err := db.Raw("SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = ?)", userID).Scan(&has).Error

var total int64 // jumlah tepat: SELECT count(*), lambat di tabel besar
err = db.Model(&Payment{}).Count(&total).Error

var estimate int64 // perkiraan dari statistik, instan
err = db.Raw("SELECT reltuples::bigint AS estimate FROM pg_class WHERE oid = 'payments'::regclass").Scan(&estimate).Error
```

Query builder GORM tidak punya method untuk `SELECT EXISTS (...)`, jadi dipakai `Raw`. Hindari `db.Model(&Order{}).Where("user_id = ?", userID).Count(&n)` hanya untuk cek ada atau tidak, karena `Count` menjalankan `SELECT count(*)` yang membaca semua baris yang cocok.

**Hasil** (query `EXISTS` untuk user 5):

| has_order |
| --- |
| 0 |

Di PostgreSQL hasilnya `false`, karena `EXISTS` mengembalikan boolean. Di GORM, nilai itu masuk ke `has` sebagai `false`.

`COUNT(*)` untuk user 5 juga menghasilkan 0, jadi untuk user yang tidak punya order keduanya sama-sama membaca sampai yakin tidak ada. Bedanya terasa untuk user yang punya banyak order. Untuk user 1, `COUNT(*)` membaca ketiga order lalu menjawab 3, sedangkan `EXISTS` berhenti di order pertama dan langsung menjawab 1 (`true` di PostgreSQL). Kalau user itu punya 50.000 order, `COUNT(*)` membaca 50.000 baris, `EXISTS` tetap satu.

**Kenapa `COUNT(*)` seluruh tabel lambat?** Penyebabnya MVCC: setiap transaksi bisa melihat versi data yang berbeda. Transaksi A mungkin sudah melihat payment baru, transaksi B belum. Jadi tidak ada satu angka total yang benar untuk semua orang, dan database harus memeriksa setiap baris, apakah baris itu terlihat oleh transaksi ini. Ini berlaku di PostgreSQL dan juga di InnoDB (MySQL). Penjelasan MVCC ada di [bab Transaction, MVCC & Locking PostgreSQL](#postgresql--transaction-lock).

Kalau cukup angka **perkiraan** (misalnya "sekitar 1,2 juta transaksi" di dashboard), ambil dari statistik:

- PostgreSQL: `pg_class.reltuples`. Angka ini diperbarui oleh `VACUUM` dan `ANALYZE` (termasuk autovacuum), jadi bisa sedikit tertinggal. Untuk tabel yang belum pernah di-`ANALYZE`, nilainya `-1`.
- MySQL: `information_schema.TABLES.TABLE_ROWS`. Untuk InnoDB, angka ini hanya perkiraan kasar dan bisa meleset cukup jauh dari jumlah sebenarnya.

Bedanya MySQL dan PostgreSQL:

- `EXISTS` di MySQL menghasilkan angka `1`/`0`, di PostgreSQL menghasilkan boolean `true`/`false`.
- Sumber angka perkiraan berbeda: `information_schema.TABLES` di MySQL, `pg_class` di PostgreSQL.
