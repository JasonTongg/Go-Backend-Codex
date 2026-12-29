`SELECT` dipakai untuk **membaca** data. Bab ini membahas cara memilih kolom, memberi nama lain (alias), menyaring baris dengan `WHERE`, mengurutkan, dan membatasi jumlah hasil.

## Memilih kolom dan alias

Setelah `SELECT`, tulis kolom yang ingin ditampilkan. `*` artinya semua kolom.

**Alias** adalah nama sementara untuk kolom atau tabel, hanya berlaku di query itu. Ditulis dengan `AS`.

- **Alias kolom** mengganti judul kolom di hasil, misalnya `price` tampil sebagai `Harga Jual`.
- **Alias tabel** memperpendek nama tabel, misalnya `products` cukup ditulis `p`. Ini wajib kalau satu tabel dipakai dua kali dalam satu query (join ke dirinya sendiri, bab 8).

```sql
SELECT * FROM products;                        -- semua kolom
SELECT id, name, price FROM products;          -- kolom tertentu

-- alias kolom dengan AS (tanda kutip kalau ada spasi)
SELECT id AS kode, name AS nama, price AS "Harga Jual" FROM products;

-- alias tabel: memperpendek query, wajib saat join tabel yang sama
SELECT p.id, p.name FROM products AS p WHERE p.id = 'p0001';
SELECT p.id, p.name FROM products p;           -- AS boleh dihilangkan
```

Di aplikasi, hindari `SELECT *`. Alasannya: kolom yang tidak dipakai tetap dibaca dan dikirim lewat jaringan (boros), dan kode bisa rusak kalau nanti ada kolom baru.

## Ekspresi di `SELECT`

Kolom di `SELECT` tidak harus kolom asli. Bisa juga hasil hitungan, misalnya `amount - fee`. Hasilnya dihitung per baris dan diberi nama dengan alias.

```sql
SELECT amount, fee, amount - fee AS net_amount FROM payments; -- uang bersih setelah biaya
SELECT id, price DIV 1000 AS price_in_k FROM products;  -- pembagian bulat
SELECT id, price / 1000 AS price_k_decimal FROM products; -- pembagian biasa, desimal tetap
SELECT 10 MOD 3;                                        -- sisa bagi: 1
SELECT NOW(), 1 + 1;                                    -- tanpa tabel juga boleh: waktu sekarang dan 2
```

Beda `DIV` dan `/`: `DIV` membuang angka di belakang koma (15500 `DIV` 1000 = 15), sedangkan `/` tetap menyimpan desimalnya (15.5).

## `WHERE`: operator perbandingan

`WHERE` menyaring baris: hanya baris yang memenuhi syarat yang ikut di hasil. Syaratnya ditulis dengan operator berikut:

| Operator | Contoh |
| --- | --- |
| `=`, `!=` / `<>` | `status = 'success'`, `status != 'CANCELLED'` |
| `>`, `>=`, `<`, `<=` | `quantity > 100` |
| `BETWEEN a AND b` | `amount BETWEEN 500 AND 2500` (500 dan 2500 ikut terhitung) |
| `IN (...)` | `status IN ('pending', 'failed')` |
| `NOT IN (...)` | `status NOT IN ('CANCELLED')` |
| `LIKE` | `name LIKE 'A%'` |
| `IS NULL`, `IS NOT NULL` | `phone IS NULL` |

Contoh pemakaian operator di atas:

```sql
SELECT * FROM payments WHERE status = 'success' AND amount >= 1000; -- sukses, min. 1000
SELECT * FROM payments WHERE amount BETWEEN 500 AND 2500;     -- 500 s/d 2500, ujungnya ikut
SELECT * FROM payments WHERE status IN ('pending', 'failed'); -- salah satu dari daftar
SELECT * FROM orders WHERE status NOT IN ('CANCELLED');       -- selain yang dibatalkan
SELECT * FROM products WHERE name LIKE 'A%';                  -- nama diawali huruf A
SELECT * FROM customers WHERE phone IS NULL;                  -- belum punya nomor HP
SELECT * FROM customers WHERE phone IS NOT NULL;              -- sudah punya nomor HP
```

`IN (...)` adalah cara singkat menulis banyak `OR`. `status IN ('pending', 'failed')` sama dengan `status = 'pending' OR status = 'failed'`.

## `AND`, `OR`, dan tanda kurung

- `AND`: **semua** syarat harus benar.
- `OR`: **salah satu** syarat cukup.

```sql
SELECT * FROM products WHERE quantity > 100 AND price > 20000;  -- stok > 100 DAN harga > 20rb
SELECT * FROM products WHERE quantity > 500 OR price > 1000000; -- stok > 500 ATAU harga > 1 juta

-- AND dihitung lebih dulu daripada OR. Pakai kurung supaya maksudnya jelas:
SELECT * FROM products
WHERE (category = 'Makanan' OR quantity > 500) AND price > 100000;
```

Jebakannya: `AND` dihitung lebih dulu daripada `OR`, mirip perkalian yang dihitung lebih dulu daripada penjumlahan. Jadi tanpa kurung, `a OR b AND c` dibaca `a OR (b AND c)`.

Ini sumber bug yang sangat umum. Contohnya filter "notifikasi milik user ini" yang tidak sengaja ikut menampilkan data lain:

```sql
-- SALAH: notifikasi global (user_id NULL) dari kategori mana pun ikut tampil
WHERE user_id = 'eko' OR user_id IS NULL AND category_id = 'PROMO'

-- BENAR: hanya PROMO, baik milik eko maupun global
WHERE (user_id = 'eko' OR user_id IS NULL) AND category_id = 'PROMO'
```

Pada versi SALAH, MySQL membacanya sebagai `user_id = 'eko' OR (user_id IS NULL AND category_id = 'PROMO')`. Akibatnya semua notifikasi milik `eko` tampil dari kategori apa saja, bukan hanya `PROMO`.

Gampangnya: kalau mencampur `AND` dan `OR`, **selalu pakai kurung**.

## `LIKE`: pencarian pola

`LIKE` dipakai untuk mencari teks yang "mirip", bukan yang sama persis. Ada dua karakter khusus:

- `%` = nol atau lebih karakter apa saja.
- `_` = tepat satu karakter apa saja.

| Pola | Cocok dengan |
| --- | --- |
| `'ayam%'` | diawali "ayam" |
| `'%ayam'` | diakhiri "ayam" |
| `'%ayam%'` | mengandung "ayam" di mana saja (termasuk di awal dan akhir) |
| `'p00_1'` | `_` = tepat satu karakter apa saja: `p0001`, `p0011`, … |
| `'%\_%'` | mengandung karakter `_` asli (diberi `\` supaya tidak dianggap karakter khusus, disebut escape) |

Contoh pemakaiannya:

```sql
SELECT * FROM products WHERE name LIKE 'ayam%';        -- diawali "ayam", mis. Ayam Geprek
SELECT * FROM products WHERE description LIKE '%ayam'; -- deskripsi diakhiri "ayam"
SELECT * FROM products WHERE name LIKE '%ayam%';       -- mengandung "ayam" di mana saja
SELECT * FROM products WHERE id LIKE 'p00_1';          -- p0001, p0011, p0021, ...
SELECT * FROM products WHERE name LIKE '%\_%';         -- nama yang berisi karakter _
```

- `'%ayam%'` sudah mencakup `'ayam%'` dan `'%ayam'`, jadi tidak perlu menulis ketiganya dengan `OR`.
- Dengan collation default (`_ci`), `LIKE` tidak peka huruf besar-kecil: `'%ayam%'` cocok dengan "Mie Ayam".
- `LIKE 'abc%'` masih bisa memakai index (bab 7), jadi tetap cepat. `LIKE '%abc'` dan `LIKE '%abc%'` tidak bisa, jadi lambat di tabel besar. Analoginya kamus: mencari kata yang **diawali** "ab" itu mudah, tapi mencari kata yang **mengandung** "ab" harus membaca seluruh kamus. Untuk pencarian teks, pakai fulltext index (bab 7).

## `NULL`

`NULL` artinya "tidak ada nilai" atau "tidak diketahui". `NULL` **bukan** teks kosong `''` dan **bukan** angka 0. Contohnya, produk yang deskripsinya belum diisi sama sekali punya `description` bernilai `NULL`.

Untuk mencari `NULL`, pakai `IS NULL`, bukan `= NULL`:

```sql
SELECT * FROM products WHERE description IS NULL;      -- produk yang deskripsinya kosong
SELECT * FROM products WHERE description IS NOT NULL;  -- produk yang deskripsinya terisi

SELECT * FROM products WHERE description = NULL;  -- SALAH: selalu kosong
```

Kenapa `= NULL` selalu kosong? Karena MySQL menganggap `NULL` sebagai "tidak tahu". Pertanyaan "apakah deskripsi ini sama dengan sesuatu yang tidak diketahui?" jawabannya juga "tidak tahu" (`NULL`), bukan "ya". Dan `WHERE` hanya meloloskan baris yang jawabannya "ya".

Jadi perbandingan apa pun dengan `NULL` hasilnya `NULL`, dan barisnya tidak lolos filter. Ini juga berlaku untuk `!=`: `WHERE phone != '0812'` tidak menampilkan baris yang `phone`-nya `NULL`.

Selalu pakai `IS NULL` / `IS NOT NULL`, atau operator `<=>` (disebut null-safe equal) yang menganggap dua `NULL` itu sama:

```sql
SELECT NULL = NULL;   -- hasilnya NULL (tidak tahu)
SELECT NULL <=> NULL; -- hasilnya 1 (dianggap sama)
```

## `ORDER BY`

`ORDER BY` mengurutkan hasil. `ASC` = dari kecil ke besar (default), `DESC` = dari besar ke kecil.

```sql
SELECT * FROM products ORDER BY price;              -- ASC (kecil → besar) default
SELECT * FROM products ORDER BY price DESC;         -- besar → kecil
SELECT * FROM products ORDER BY price DESC, id ASC; -- urutan kedua kalau harga sama
SELECT name, price * quantity AS nilai FROM products ORDER BY nilai DESC; -- urut pakai alias
```

- Kolom kedua (`id ASC`) hanya dipakai untuk baris yang nilai kolom pertamanya sama. Contohnya dua produk sama-sama berharga 20000, maka yang id-nya lebih kecil tampil duluan.
- Tanpa `ORDER BY`, urutan hasil **tidak dijamin**, walaupun sering terlihat urut berdasarkan id. Jangan bergantung pada urutan itu.
- Di `ASC`, nilai `NULL` muncul paling awal. Di `DESC`, paling akhir.

## `LIMIT` dan `OFFSET`

`LIMIT` membatasi jumlah baris yang diambil. `OFFSET` melewati sejumlah baris dulu. Keduanya dipakai untuk **pagination**, yaitu membagi hasil per halaman.

```sql
SELECT * FROM payments ORDER BY amount DESC LIMIT 3;          -- 3 teratas

SELECT * FROM payments ORDER BY id LIMIT 3 OFFSET 3;          -- lewati 3, ambil 3
SELECT * FROM payments ORDER BY id LIMIT 3, 3;                -- sama: LIMIT offset, jumlah
```

Rumus pagination: `LIMIT ukuran OFFSET (halaman - 1) * ukuran`. Contoh dengan 10 baris per halaman:

| Halaman | Query | Baris yang diambil |
| --- | --- | --- |
| 1 | `LIMIT 10 OFFSET 0` | 1–10 |
| 2 | `LIMIT 10 OFFSET 10` | 11–20 |
| 3 | `LIMIT 10 OFFSET 20` | 21–30 |

Selalu pakai `ORDER BY` dengan kolom yang unik (misalnya `id`). Kalau urutannya tidak pasti, baris bisa muncul dua kali atau malah terlewat di halaman berikutnya. Untuk tabel besar, lihat *keyset pagination* di bab 16.

## `DISTINCT`

`DISTINCT` membuang baris yang dobel di hasil, jadi setiap baris hanya muncul sekali.

```sql
SELECT DISTINCT price FROM products ORDER BY price; -- daftar harga tanpa dobel
SELECT DISTINCT category_id, price FROM products; -- unik untuk KOMBINASI kolom
SELECT COUNT(DISTINCT customer_id) FROM payments; -- jumlah customer unik
```

`DISTINCT` berlaku untuk **seluruh baris hasil**, bukan hanya kolom pertama. Pada `SELECT DISTINCT category_id, price`, baris dianggap dobel hanya kalau `category_id` **dan** `price`-nya sama-sama sama.

`SELECT DISTINCT * ...` hampir tidak pernah berguna, karena setiap baris sudah pasti unik berkat primary key.

`COUNT(DISTINCT kolom)` artinya "buang yang dobel dulu, baru hitung". Contoh lengkap dengan tabel ada di bab Aggregate, Group By & Having.

## Urutan penulisan vs urutan eksekusi

Bagian ini menjelaskan kenapa alias kadang bisa dipakai dan kadang tidak.

Query ditulis dalam urutan ini:

```sql
-- urutan menulis bagian-bagian query
SELECT ... FROM ... JOIN ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT ...
```

Tapi MySQL memprosesnya (secara logika) dalam urutan:

```anim
{
  "title": "Urutan MySQL memproses query (secara logika)",
  "layout": "flow",
  "nodes": [
    {"id": "from", "label": "FROM / JOIN"},
    {"id": "where", "label": "WHERE"},
    {"id": "group", "label": "GROUP BY"},
    {"id": "having", "label": "HAVING"},
    {"id": "select", "label": "SELECT"},
    {"id": "distinct", "label": "DISTINCT"},
    {"id": "order", "label": "ORDER BY"},
    {"id": "limit", "label": "LIMIT"}
  ],
  "edges": [
    {"from": "from", "to": "where"},
    {"from": "where", "to": "group"},
    {"from": "group", "to": "having"},
    {"from": "having", "to": "select"},
    {"from": "select", "to": "distinct"},
    {"from": "distinct", "to": "order"},
    {"from": "order", "to": "limit"}
  ],
  "steps": [
    {"nodes": ["from"], "text": "`FROM` / `JOIN` jalan pertama: ambil bahan dulu."},
    {"nodes": ["where"], "edges": ["from>where"], "token": {"edge": "from>where", "label": "baris"}, "text": "`WHERE`: buang yang busuk; alias dari `SELECT` belum dibuat di sini."},
    {"nodes": ["group"], "edges": ["where>group"], "token": {"edge": "where>group", "label": "baris"}, "text": "`GROUP BY`: kelompokkan."},
    {"nodes": ["having"], "edges": ["group>having"], "token": {"edge": "group>having", "label": "kelompok"}, "text": "Lalu `HAVING`, sesudah `GROUP BY`."},
    {"nodes": ["select"], "edges": ["having>select"], "token": {"edge": "having>select", "label": "kelompok"}, "text": "`SELECT`: baru disajikan dan diberi label; alias dibuat di sini."},
    {"nodes": ["distinct"], "edges": ["select>distinct"], "token": {"edge": "select>distinct", "label": "hasil"}, "text": "`DISTINCT` jalan setelah `SELECT`."},
    {"nodes": ["order"], "edges": ["distinct>order"], "token": {"edge": "distinct>order", "label": "hasil"}, "text": "`ORDER BY`: disusun; alias dari `SELECT` sudah bisa dipakai di sini."},
    {"nodes": ["limit"], "edges": ["order>limit"], "token": {"edge": "order>limit", "label": "hasil"}, "text": "`LIMIT`: ambil sebagian."}
  ]
}
```

Bayangkan seperti memasak: ambil bahan dulu (`FROM`), buang yang busuk (`WHERE`), kelompokkan (`GROUP BY`), baru disajikan dan diberi label (`SELECT`), lalu disusun (`ORDER BY`) dan diambil sebagian (`LIMIT`).

Karena itu alias dari `SELECT` **tidak bisa** dipakai di `WHERE` (saat `WHERE` jalan, aliasnya belum dibuat), tapi bisa dipakai di `ORDER BY`. MySQL juga mengizinkan alias di `HAVING`.
