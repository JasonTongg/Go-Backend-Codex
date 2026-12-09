Bab ini membahas tiga hal:

- **Constraint**: aturan yang dijaga database supaya data tetap benar, misalnya "harga harus lebih dari 0" atau "email tidak boleh kembar". Konsepnya sama dengan MySQL.
- **Index**: struktur tambahan yang membuat pencarian data lebih cepat, seperti daftar isi di buku. Di sini PostgreSQL jauh lebih kaya: selain B-Tree (jenis index biasa), ada GIN, GiST, BRIN, Hash, partial index, expression index, dan covering index.
- **Fulltext search**: pencarian kata di dalam teks. Cara kerjanya beda dengan MySQL.

## Constraint

Contoh tabel dengan berbagai constraint:

```sql
-- tabel payments dengan PK, FK, UNIQUE, DEFAULT, dan CHECK
CREATE TABLE payments (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    merchant_id BIGINT NOT NULL REFERENCES merchants (id),   -- merchant_id wajib ada di tabel merchants
    customer_id BIGINT NOT NULL,
    reference   TEXT   NOT NULL UNIQUE,   -- nomor referensi tidak boleh kembar
    amount      NUMERIC(15,2) NOT NULL,
    fee         NUMERIC(15,2) NOT NULL DEFAULT 0,   -- kalau tidak diisi, fee otomatis 0
    CONSTRAINT fk_payment_customer FOREIGN KEY (customer_id) REFERENCES customers (id),
    CONSTRAINT chk_payment_amount  CHECK (amount > 0),   -- tolak amount nol atau negatif
    CONSTRAINT chk_payment_fee     CHECK (fee >= 0 AND fee < amount)
);

ALTER TABLE products ADD CONSTRAINT price_check CHECK (price >= 1000);   -- tambah aturan: harga minimal 1000
ALTER TABLE products DROP CONSTRAINT price_check;                        -- hapus aturan price_check
-- hapus FK (semua jenis constraint dihapus dengan DROP CONSTRAINT)
ALTER TABLE wishlist DROP CONSTRAINT fk_wishlist_product;
```

Isi contoh di atas:

- `REFERENCES merchants (id)`: **foreign key** (FK), artinya `merchant_id` harus ada di tabel `merchants`.
- `UNIQUE`: nilai `reference` tidak boleh kembar.
- `CHECK (...)`: aturan bebas, misalnya `amount > 0`, atau fee tidak boleh negatif dan harus lebih kecil dari amount.
- `CONSTRAINT nama ...`: memberi nama constraint, supaya mudah dihapus nanti.
- Semua jenis constraint dihapus dengan cara yang sama: `DROP CONSTRAINT nama`.

Perbedaan dengan MySQL:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| `CHECK` | baru benar-benar dicek sejak 8.0.16 | selalu dicek |
| index otomatis di kolom FK | **ya** | **tidak**: buat sendiri |
| hapus FK | `DROP FOREIGN KEY` | `DROP CONSTRAINT` |
| `UNIQUE` dengan banyak NULL | boleh | boleh, atau tolak dengan `UNIQUE NULLS NOT DISTINCT` (PG 15+) |
| tambah constraint tanpa langsung mengecek data lama | – | `ADD CONSTRAINT ... NOT VALID` lalu `VALIDATE CONSTRAINT` |
| constraint yang baru dicek saat commit | – | `DEFERRABLE INITIALLY DEFERRED` |
| `EXCLUDE` (mis. jadwal tidak boleh tumpang tindih) | – | ada |

> **Jebakan penting: PostgreSQL tidak membuat index untuk foreign key.** Di MySQL, index di kolom FK dibuat otomatis. Di PostgreSQL tidak. Akibatnya, kalau `order_details.order_id` tidak punya index, dua hal jadi lambat: join ke `orders`, dan menghapus order (karena database harus mencari baris anak di `order_details`). Biasakan selalu `CREATE INDEX` untuk setiap kolom FK.

### Aksi foreign key

Aksi FK menentukan apa yang terjadi pada baris anak kalau baris induknya dihapus. Pilihannya sama dengan MySQL: `NO ACTION` (default), `RESTRICT`, `CASCADE`, `SET NULL`. PostgreSQL menambah satu lagi: `SET DEFAULT`.

```sql
order_id BIGINT NOT NULL REFERENCES orders (id) ON DELETE CASCADE,   -- order dihapus, detail order-nya ikut terhapus
-- metode dihapus, kolom ini jadi NULL
payment_method_id BIGINT REFERENCES payment_methods (id) ON DELETE SET NULL
```

- `ON DELETE CASCADE`: order dihapus, maka detail order-nya ikut terhapus.
- `ON DELETE SET NULL`: metode pembayaran dihapus, maka kolom `payment_method_id` diisi NULL.

### Menambah constraint di tabel besar tanpa mengunci lama (lanjutan)

Masalahnya: menambah FK ke tabel berisi jutaan baris membuat database mengecek semua data lama. Selama pengecekan itu, tabel terkunci dan aplikasi tidak bisa menulis. Solusinya, pisahkan jadi dua langkah:

```sql
ALTER TABLE orders ADD CONSTRAINT fk_orders_users
    FOREIGN KEY (user_id) REFERENCES users (id) NOT VALID;     -- cepat, hanya berlaku untuk data baru
ALTER TABLE orders VALIDATE CONSTRAINT fk_orders_users;        -- cek data lama tanpa memblokir tulis
```

1. `NOT VALID`: constraint langsung aktif untuk data baru, tapi data lama belum dicek. Langkah ini cepat.
2. `VALIDATE CONSTRAINT`: cek data lama. Selama proses ini, aplikasi tetap bisa menulis ke tabel.

### `EXCLUDE`: tidak boleh tumpang tindih (lanjutan)

`UNIQUE` hanya bisa menolak nilai yang **sama persis**. Tapi ada kasus seperti booking ruangan: ruang A jam 09–11 dan ruang A jam 10–12 tidak sama persis, tapi **bertabrakan**. `EXCLUDE` bisa menolak hal seperti ini:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;   -- supaya kolom biasa (room_id) bisa ikut di index GiST

-- tabel booking ruangan yang menolak jadwal bertabrakan
CREATE TABLE room_bookings (
    room_id INT NOT NULL,
    during  TSTZRANGE NOT NULL,   -- rentang waktu booking, mis. 09:00 sampai 11:00
    EXCLUDE USING gist (room_id WITH =, during WITH &&)   -- ruangan sama + waktu bertabrakan = ditolak
);
```

Cara bacanya: tolak baris baru kalau `room_id`-nya sama (`=`) **dan** rentang waktunya bertabrakan (`&&`). `TSTZRANGE` adalah tipe "rentang waktu", misalnya dari jam 09:00 sampai 11:00. Extension `btree_gist` diperlukan supaya kolom biasa seperti `room_id` bisa ikut dipakai di index GiST.

## Index dasar

Cara membuat dan menghapus index:

```sql
CREATE INDEX idx_orders_status ON orders (status);   -- percepat pencarian order berdasarkan status
-- composite index: cari payment per merchant, status, dan waktu
CREATE INDEX idx_payments_merchant_status_created ON payments (merchant_id, status, created_at);
CREATE UNIQUE INDEX uq_categories_name ON categories (name);   -- index yang juga menolak nama kategori kembar
DROP INDEX idx_orders_status;              -- hapus index (tanpa ON nama_tabel)
\di                                         -- psql: tampilkan daftar index
-- lihat semua index tabel payments beserta definisinya
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'payments';
```

- Index bisa untuk satu kolom atau beberapa kolom sekaligus (**composite index**).
- `UNIQUE INDEX` juga menolak nilai kembar.
- **Beda dengan MySQL:** `DROP INDEX` ditulis tanpa `ON nama_tabel`.

Aturan *leftmost prefix* untuk composite index sama dengan MySQL (lihat bab MySQL 7). Singkatnya, index `(merchant_id, status, created_at)` bisa dipakai untuk mencari berdasarkan `merchant_id` saja, atau `merchant_id` + `status`, tapi tidak untuk `status` saja.

**Jebakan:** nama index di PostgreSQL harus unik per **schema**, bukan per tabel seperti di MySQL. Jadi dua tabel tidak boleh punya index dengan nama sama. Beri nama yang jelas, misalnya `idx_<tabel>_<kolom>`.

### `CREATE INDEX CONCURRENTLY`

Masalahnya: `CREATE INDEX` biasa **memblokir** `INSERT`/`UPDATE`/`DELETE` ke tabel itu sampai index selesai dibuat. Di tabel besar, ini bisa berarti aplikasi tidak bisa menyimpan data selama beberapa menit. Di production, pakai `CONCURRENTLY`:

```sql
-- buat index tanpa memblokir INSERT/UPDATE/DELETE ke tabel
CREATE INDEX CONCURRENTLY idx_payments_created_at ON payments (created_at);
DROP INDEX CONCURRENTLY idx_payments_created_at;   -- hapus index tanpa memblokir tulis
```

- **Kelebihannya:** tabel tetap bisa ditulis selama index dibuat.
- **Kekurangannya:** prosesnya lebih lambat.
- **Tidak boleh** dijalankan di dalam transaction.
- **Jebakan:** kalau gagal di tengah jalan, index tertinggal dengan status `INVALID`. Index itu harus di-drop lalu dibuat ulang.

## Index khusus PostgreSQL

Jenis-jenis index berikut tidak ada (atau terbatas) di MySQL.

### Partial index: hanya sebagian baris

**Partial index** hanya berisi baris yang memenuhi syarat `WHERE`. Index jadi lebih kecil dan lebih cepat.

```sql
-- index hanya untuk payment pending (kecil dan cepat)
CREATE INDEX idx_payments_pending ON payments (created_at) WHERE status = 'pending';

-- unik hanya di antara baris yang belum dihapus (soft delete)
CREATE UNIQUE INDEX uq_users_email_active ON users (email) WHERE deleted_at IS NULL;
```

- **Contoh 1:** dari jutaan payment, mungkin hanya ratusan yang `pending`. Index ini hanya berisi yang pending, jadi kecil dan cepat untuk query "ambil payment pending yang paling lama".
- **Contoh 2 (soft delete):** user yang dihapus tidak benar-benar dihapus, hanya diberi tanggal di `deleted_at`. Dengan index ini, email harus unik **di antara user yang masih aktif** saja. User yang sudah dihapus boleh punya email yang sama dengan user baru.

### Expression index

**Expression index** adalah index untuk hasil sebuah rumus, bukan kolom mentah. Contohnya index untuk `lower(email)`:

```sql
-- index hasil lower(email), untuk cari email tanpa beda huruf besar
CREATE INDEX idx_users_email_lower ON users (lower(email));
SELECT * FROM users WHERE lower(email) = 'budi@gmail.com';   -- memakai index

-- index tanggal (zona Jakarta) untuk cari payment per tanggal
CREATE INDEX idx_payments_created_date ON payments (((created_at AT TIME ZONE 'Asia/Jakarta')::date));  -- ekspresi dibungkus kurung. created_at::date saja ditolak untuk TIMESTAMPTZ (hasilnya bergantung zona waktu, tidak IMMUTABLE)
```

**Aturan:** rumus di query harus **sama persis** dengan rumus di index. Index `lower(email)` tidak dipakai kalau query-nya `WHERE email = ...`.

Tentang contoh kedua (tanggal dari `created_at`):

- Rumusnya harus dibungkus kurung tambahan.
- `created_at::date` saja **ditolak** untuk kolom `TIMESTAMPTZ`. Alasannya, tanggalnya bergantung zona waktu. Jam 23:00 di Jakarta sudah tanggal berikutnya di Tokyo. Index hanya menerima rumus yang hasilnya selalu sama (istilahnya `IMMUTABLE`). Karena itu zona waktunya ditulis jelas dengan `AT TIME ZONE 'Asia/Jakarta'`.

### Covering index: `INCLUDE`

Biasanya, setelah menemukan baris lewat index, database masih harus membaca tabel untuk mengambil kolom lainnya. **Covering index** menitipkan kolom tambahan di dalam index, supaya query bisa dijawab dari index saja.

```sql
-- index user_id yang ikut menyimpan status dan total_amount
CREATE INDEX idx_orders_user ON orders (user_id) INCLUDE (status, total_amount);
SELECT status, total_amount FROM orders WHERE user_id = 5;   -- Index Only Scan: umumnya tidak perlu membaca tabel (kecuali halaman yang belum ditandai all-visible oleh vacuum)
```

Di contoh ini, `status` dan `total_amount` ikut disimpan di index. Query yang hanya butuh kolom itu bisa memakai **Index Only Scan**, yaitu umumnya tidak perlu membaca tabel sama sekali. Pengecualiannya adalah halaman data yang belum ditandai "all-visible" oleh vacuum (proses pembersihan rutin di PostgreSQL).

### Jenis index

Saat membuat index, kita bisa memilih jenisnya dengan `USING ...`. Kalau tidak disebut, yang dipakai B-Tree.

| Jenis | Cocok untuk | Contoh |
| --- | --- | --- |
| **B-Tree** (default) | `=`, `<`, `>`, `BETWEEN`, `ORDER BY`, `LIKE 'abc%'` (dengan collation `C` atau opclass `text_pattern_ops`) | hampir semua kolom biasa |
| **GIN** | nilai yang "berisi banyak elemen": `JSONB`, array, `tsvector`, trigram | `USING gin (metadata)` |
| **GiST** | data geometri, rentang (range), `EXCLUDE`, mencari yang terdekat (nearest-neighbour) | PostGIS, `tstzrange` |
| **BRIN** | tabel sangat besar yang datanya urut secara alami (log, waktu insert) | `USING brin (created_at)`, ukurannya sangat kecil |
| **Hash** | hanya `=` | jarang dibutuhkan, B-Tree biasanya cukup |

**Gampangnya:** pakai B-Tree untuk kolom biasa. Pakai GIN untuk JSONB, array, dan pencarian teks.

## Fulltext search

Fulltext search adalah pencarian kata di dalam teks, seperti kotak pencarian di toko online.

- **Di MySQL**: buat index `FULLTEXT`, lalu cari dengan `MATCH ... AGAINST`.
- **Di PostgreSQL**: caranya beda. Ada tiga bagian:
  1. Teks diubah menjadi `tsvector`, yaitu daftar kata dasarnya.
  2. Kata yang dicari ditulis sebagai `tsquery`.
  3. Keduanya dicocokkan dengan operator `@@`.

**Kata dasar** di sini artinya kata yang imbuhannya sudah dibuang (proses ini disebut *stemming*). Contohnya, "makanan" bisa menjadi "makan". Jadi pencarian "makan" juga menemukan teks berisi "makanan".

```sql
-- konfigurasi bahasa: 'indonesian' memakai stemmer bahasa Indonesia, 'simple' tanpa stemming
-- lihat bagaimana kalimat diubah jadi tsvector
SELECT to_tsvector('indonesian', 'Kripik singkong pedas, makanan ringan');
-- hasilnya daftar kata dasar (sudah di-stemming, huruf kecil) beserta posisinya, mis. 'kripik':1 'pedas':3 ...

-- cari barang yang namanya berisi 'kripik' dan 'pedas'
SELECT * FROM barang
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'kripik & pedas');

-- input dari user (aman dari karakter khusus): semua kata harus ada
WHERE to_tsvector('indonesian', nama) @@ plainto_tsquery('indonesian', 'kripik pedas')
-- gaya Google: -manis dikecualikan, "..." dicari sebagai frasa
WHERE to_tsvector('indonesian', nama) @@ websearch_to_tsquery('indonesian', 'kripik -manis "singkong pedas"')

-- operator tsquery lainnya (lihat tabel di bawah)
-- salah satu kata ada: 'kripik' atau 'keripik'
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'kripik | keripik')
-- berisi 'kripik' tapi tidak mengandung 'manis'
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'kripik & !manis')
-- kata yang diawali 'sing', mis. 'singkong'
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'sing:*')
-- 'pedas' tepat setelah 'singkong' (pencarian frasa)
WHERE to_tsvector('indonesian', nama) @@ to_tsquery('indonesian', 'singkong <-> pedas')
```

- `'indonesian'` adalah konfigurasi bahasa: kata diolah dengan aturan bahasa Indonesia. `'simple'` artinya tanpa stemming, hanya huruf kecil.
- `to_tsquery` memakai operator khusus (seperti `&`). Kalau input-nya langsung dari user, jangan pakai ini, karena karakter aneh bisa membuat error.
- Untuk input dari user, pakai `plainto_tsquery` (semua kata harus ada) atau `websearch_to_tsquery` (mendukung gaya Google: `-kata` untuk mengecualikan, `"..."` untuk frasa). Keduanya aman dari karakter khusus.

Operator di `tsquery`:

| Operator `tsquery` | Arti | Setara di boolean mode MySQL |
| --- | --- | --- |
| `a & b` | dua-duanya ada | `+a +b` |
| `a \| b` | salah satu ada | `a b` |
| `!a` | tidak mengandung | `-a` |
| `a:*` | kata yang diawali `a` | `a*` |
| `a <-> b` | `b` tepat setelah `a` | `"a b"` |

### Index GIN untuk fulltext

Tanpa index, PostgreSQL harus mengubah setiap baris jadi `tsvector` setiap kali mencari. Itu lambat. Ada dua cara membuat index-nya:

```sql
-- cara 1: expression index (query harus memakai ekspresi yang SAMA persis)
CREATE INDEX barang_nama_search ON barang USING gin (to_tsvector('indonesian', nama));

-- cara 2: generated column (PG 12+), lebih mudah dipakai
ALTER TABLE barang ADD COLUMN search tsvector
    GENERATED ALWAYS AS (to_tsvector('indonesian', coalesce(nama, '') || ' ' || coalesce(deskripsi, ''))) STORED;
CREATE INDEX idx_barang_search ON barang USING gin (search);   -- index GIN untuk kolom search

-- cari 'kripik pedas', hasil paling cocok di atas
SELECT nama, ts_rank(search, q) AS rank
FROM barang, websearch_to_tsquery('indonesian', 'kripik pedas') q   -- q = kata kunci yang dicari
WHERE search @@ q
ORDER BY rank DESC;
```

- **Cara 1: expression index.** Index langsung untuk rumus `to_tsvector(...)`. Kekurangannya, query harus menulis rumus yang **sama persis**.
- **Cara 2: generated column (PG 12+).** Buat kolom `search` yang isinya otomatis dihitung dari `nama` dan `deskripsi`, lalu index kolom itu. Query cukup menulis `search @@ ...`. Lebih mudah dipakai.
- `ts_rank` memberi skor seberapa cocok hasilnya, supaya hasil terbaik muncul di atas.

**Jebakan:**

- Expression index fulltext **wajib** memakai `to_tsvector` dengan dua argumen, yaitu konfigurasi bahasa ditulis jelas (`'indonesian'`). Tanpa itu, hasilnya bergantung pada setting `default_text_search_config`, yang bisa berubah. Akibatnya rumus itu tidak bisa di-index.
- Index harus dibuat di database tempat tabelnya berada, bukan di database `postgres`.

### `LIKE '%kata%'` cepat dengan trigram

`LIKE '%ayam%'` (ada `%` di depan) biasanya tidak bisa memakai index biasa, jadi lambat di tabel besar. Extension `pg_trgm` menyelesaikan ini. **Trigram** artinya teks dipecah jadi potongan 3 huruf, misalnya "ayam" menjadi "aya" dan "yam". Index menyimpan potongan-potongan itu, sehingga pencarian sebagian kata bisa cepat.

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;   -- aktifkan fitur trigram
-- index trigram supaya LIKE '%...%' di nama produk cepat
CREATE INDEX idx_products_name_trgm ON products USING gin (name gin_trgm_ops);

SELECT * FROM products WHERE name ILIKE '%ayam%';                 -- cari nama berisi 'ayam', pakai index
SELECT name, similarity(name, 'ayem goreng') FROM products
WHERE name % 'ayem goreng' ORDER BY 2 DESC;                       -- pencarian yang toleran typo
```

- Query pertama: `ILIKE '%ayam%'` sekarang memakai index.
- Query kedua: pencarian yang **toleran typo**. User mengetik "ayem goreng", tetap menemukan "Ayam Goreng". `%` di sini adalah operator "mirip", dan `similarity` memberi skor seberapa mirip.

**Kapan pakai yang mana:**

| Kebutuhan | Pakai |
| --- | --- |
| cari sebagian nama atau kode produk (`'%ayam%'`), toleran typo | trigram (`pg_trgm`) |
| cari kata di dalam teks panjang (deskripsi, artikel) | fulltext search |
