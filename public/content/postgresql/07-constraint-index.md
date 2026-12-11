Bab ini membahas tiga hal:

- **Constraint**: aturan yang dijaga database supaya data tetap benar, misalnya "harga harus lebih dari 0" atau "email tidak boleh kembar". Konsepnya sama dengan MySQL.
- **Index**: struktur tambahan yang membuat pencarian data lebih cepat, seperti daftar isi di buku. Di sini PostgreSQL jauh lebih kaya: selain B-Tree (jenis index biasa), ada GIN, GiST, BRIN, Hash, partial index, expression index, dan covering index.
- **Fulltext search**: pencarian kata di dalam teks. Cara kerjanya beda dengan MySQL.

Fitur khusus PostgreSQL yang berkaitan dengan bab ini, yaitu `NOT VALID`, `EXCLUDE`, `CREATE INDEX CONCURRENTLY`, partial index, expression index, `INCLUDE`, jenis index (GIN, GiST, BRIN), dan index trigram, dibahas di bab 16 (Fitur Khusus PostgreSQL).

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
