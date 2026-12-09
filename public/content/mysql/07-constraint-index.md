Bab ini membahas dua hal yang ditempel ke tabel:

- **Constraint**: aturan yang menjaga data tetap benar. Contohnya email tidak boleh dobel, order tidak boleh merujuk user yang tidak ada (data "yatim"), dan jumlah bayar tidak boleh negatif. Kalau ada data yang melanggar, MySQL langsung menolaknya.
- **Index**: struktur tambahan yang membuat pencarian jadi cepat.

## Primary key

**Primary key** adalah kolom (atau gabungan kolom) yang menjadi tanda pengenal unik setiap baris. Mirip NIK: setiap orang punya satu, dan tidak ada dua orang dengan NIK yang sama.

```sql
-- satu kolom: id angka yang naik otomatis jadi pengenal baris
id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY

-- composite primary key: kombinasi kolom harus unik
CREATE TABLE order_details (
    order_id   INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
```

- Satu tabel hanya punya satu primary key. Nilainya unik dan tidak boleh NULL.
- **Composite primary key** artinya primary key yang terdiri dari beberapa kolom. Yang harus unik adalah **kombinasinya**. Di contoh `order_details`, order 1 boleh punya produk 5 dan produk 7, tapi tidak boleh ada dua baris (order 1, produk 5). Cocok untuk tabel penghubung (many-to-many, bab 8) dan detail order.
- Di InnoDB, data tabel **disimpan berurutan menurut primary key**. Ini disebut **clustered index**. Akibatnya, primary key yang pendek dan selalu naik (`AUTO_INCREMENT`) membuat insert cepat, karena baris baru tinggal ditaruh di paling belakang. UUID acak sebagai primary key membuat insert lebih lambat di tabel besar, karena baris baru harus diselipkan di tengah-tengah.

## `UNIQUE`

`UNIQUE` memastikan nilai di suatu kolom tidak dobel. Bedanya dengan primary key: satu tabel boleh punya banyak `UNIQUE`, dan kolomnya boleh NULL. Contoh paling umum: email user.

```sql
-- tabel customers dengan email yang tidak boleh dobel
CREATE TABLE customers (
    id    INT NOT NULL AUTO_INCREMENT,
    email VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY email_unique (email)    -- tolak email yang sudah terdaftar
);

email VARCHAR(150) NOT NULL UNIQUE              -- versi singkat: UNIQUE langsung di kolom
-- tambah aturan unik ke tabel yang sudah ada
ALTER TABLE customers ADD CONSTRAINT email_unique UNIQUE (email);
-- nama kategori tidak boleh dobel (lewat index unik)
CREATE UNIQUE INDEX idx_categories_name_unique ON categories(name);
```

- `UNIQUE` boleh berisi banyak NULL. Alasannya, NULL artinya "tidak diketahui", dan dua hal yang tidak diketahui tidak dianggap sama (lihat bab 4).
- Unique beberapa kolom: `UNIQUE (user_id, product_id)` artinya **kombinasinya** yang unik. Contohnya satu user tidak bisa memasukkan produk yang sama dua kali ke wishlist, tapi tetap boleh memasukkan produk lain.
- `UNIQUE` otomatis membuat index juga, jadi pencarian berdasarkan kolom itu cepat.

## `CHECK`

`CHECK` adalah aturan bebas yang harus dipenuhi setiap baris. Contohnya `amount > 0` supaya tidak ada pembayaran bernilai nol atau negatif.

```sql
-- tolak pembayaran dengan amount 0/negatif atau fee negatif
CREATE TABLE payments (
    amount DECIMAL(15,2) NOT NULL,
    fee    DECIMAL(15,2) NOT NULL DEFAULT 0,
    CONSTRAINT chk_payment_amount CHECK (amount > 0),    -- amount harus lebih dari 0
    CONSTRAINT chk_payment_fee    CHECK (fee >= 0)       -- fee tidak boleh negatif
);

-- tambah aturan: harga produk minimal 1000
ALTER TABLE products ADD CONSTRAINT price_check CHECK (price >= 1000);
ALTER TABLE products DROP CHECK price_check;    -- hapus aturan price_check
```

> **Perhatikan versi:** `CHECK` baru benar-benar dijalankan sejak **MySQL 8.0.16**. Di versi yang lebih lama, `CHECK` boleh ditulis tapi **diabaikan diam-diam**, jadi data yang melanggar tetap masuk.

## Foreign key

**Foreign key** (FK) adalah kolom yang menunjuk ke baris di tabel lain. Foreign key memastikan nilai di tabel anak benar-benar ada di tabel induk.

Contoh: tabel `wishlist` punya kolom `customer_id` yang menunjuk ke `customers.id`. Di sini `customers` adalah **induk** (parent), `wishlist` adalah **anak** (child). Dengan foreign key, kita tidak bisa memasukkan wishlist untuk `customer_id = 99` kalau customer 99 tidak ada.

```sql
-- wishlist hanya boleh merujuk produk dan customer yang benar-benar ada
CREATE TABLE wishlist (
    id          INT NOT NULL AUTO_INCREMENT,
    id_product  VARCHAR(10) NOT NULL,
    customer_id INT NOT NULL,
    PRIMARY KEY (id),
    -- id_product harus ada di products, customer_id harus ada di customers
    CONSTRAINT fk_wishlist_product  FOREIGN KEY (id_product)  REFERENCES products (id),
    CONSTRAINT fk_wishlist_customer FOREIGN KEY (customer_id) REFERENCES customers (id)
) ENGINE = InnoDB;

-- tambah FK: produk dihapus/diubah, wishlist-nya ikut dihapus/diubah
ALTER TABLE wishlist
ADD CONSTRAINT fk_wishlist_product FOREIGN KEY (id_product) REFERENCES products (id)
    ON DELETE CASCADE ON UPDATE CASCADE;

-- hapus foreign key (MySQL 8.0.19+: DROP CONSTRAINT juga bisa)
ALTER TABLE wishlist DROP FOREIGN KEY fk_wishlist_product;
```

Syarat supaya foreign key bisa dibuat:

- Tipe kolom FK harus cocok dengan kolom yang dirujuk. Untuk angka, ukuran dan `UNSIGNED` harus sama: `INT` yang merujuk `BIGINT UNSIGNED` akan error. Untuk teks, charset dan collation harus sama, tapi panjangnya boleh berbeda.
- Kolom yang dirujuk harus primary key atau punya index unik.
- MySQL otomatis membuat index di kolom FK kalau belum ada.
- Hanya InnoDB yang mendukung foreign key.

### Aksi saat data induk dihapus atau diubah

Pertanyaannya: kalau baris induk dihapus, apa yang terjadi pada baris anak yang menunjuk ke sana? Jawabannya kita tentukan sendiri lewat `ON DELETE` dan `ON UPDATE`.

| Aksi | Saat baris induk dihapus/diubah | Contoh pemakaian |
| --- | --- | --- |
| `RESTRICT` / `NO ACTION` (default) | **ditolak** kalau masih ada anak | produk yang pernah dibeli tidak boleh dihapus |
| `CASCADE` | anak ikut dihapus / diubah | hapus order → detail order ikut terhapus |
| `SET NULL` | kolom FK di anak jadi NULL (kolomnya harus boleh NULL) | hapus metode pembayaran → payment tetap ada, `payment_method_id` jadi NULL |

Contoh ketiga aksi itu ditulis di dalam `CREATE TABLE`:

```sql
-- hapus order → detail order-nya ikut terhapus
CONSTRAINT fk_order_details_orders   FOREIGN KEY (order_id)   REFERENCES orders(id)   ON DELETE CASCADE,
-- produk yang masih ada di detail order tidak bisa dihapus
CONSTRAINT fk_order_details_products FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
-- merchant yang masih punya payment tidak bisa dihapus (= RESTRICT)
CONSTRAINT fk_payment_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE NO ACTION,
-- hapus metode pembayaran → payment_method_id di payment jadi NULL
CONSTRAINT fk_payment_method FOREIGN KEY (payment_method_id) REFERENCES payment_methods(id) ON DELETE SET NULL
```

> **Hati-hati dengan `CASCADE` berantai.** Menghapus satu user bisa ikut menghapus order-nya, lalu detail order-nya, review-nya, dan seterusnya, tanpa peringatan apa pun. Untuk data keuangan, lebih aman pakai `RESTRICT` ditambah soft delete (`deleted_at`, bab 2).

Error yang sering muncul, dan artinya:

```text
Cannot add or update a child row: a foreign key constraint fails   -- id induk tidak ada
Cannot delete or update a parent row: a foreign key constraint fails -- masih ada anak (RESTRICT)
```

- Error pertama: kita insert/update anak dengan id induk yang tidak ada.
- Error kedua: kita menghapus/mengubah induk yang masih punya anak, dan aksinya `RESTRICT`.

## Index

Tanpa index, MySQL harus membaca **seluruh** tabel baris demi baris untuk menemukan data yang dicari. Untuk tabel jutaan baris, ini lambat.

**Index** mirip daftar isi di belakang buku: daripada membaca buku dari halaman pertama, kita lihat daftar isinya dan langsung lompat ke halaman yang tepat. Di MySQL, index disimpan dalam struktur bernama B-Tree (pohon data yang selalu urut). Index membantu `WHERE`, `JOIN`, dan `ORDER BY`.

Imbalannya: setiap insert/update jadi sedikit lebih lambat (index juga harus diperbarui), dan index butuh ruang disk.

Cara membuat, melihat, dan menghapus index:

```sql
CREATE INDEX idx_orders_status ON orders(status);      -- percepat cari order per status
ALTER TABLE products ADD INDEX name_index (name);      -- cara lain: index untuk cari produk per nama

-- di dalam CREATE TABLE: index untuk filter/urut per tanggal
INDEX idx_payment_created_at (created_at)

SHOW INDEX FROM orders;                    -- lihat daftar index tabel orders
DROP INDEX idx_orders_status ON orders;    -- hapus index yang tidak dipakai lagi
```

### Composite index dan aturan leftmost prefix

**Composite index** adalah satu index yang berisi beberapa kolom sekaligus, dengan urutan tertentu.

```sql
-- satu index untuk filter merchant + status + rentang tanggal
CREATE INDEX idx_payments_merchant_status_created
ON payments (merchant_id, status, created_at);
```

Analoginya buku telepon yang diurutkan berdasarkan **nama belakang**, lalu **nama depan**. Mencari "semua yang nama belakangnya Tan" itu mudah. Mencari "Tan bernama depan Budi" juga mudah. Tapi mencari "semua yang nama depannya Budi" tidak terbantu sama sekali, karena buku itu tidak diurutkan berdasarkan nama depan. Itulah aturan **leftmost prefix**: index hanya bisa dipakai mulai dari kolom paling kiri.

Index `(a, b, c)` bisa dipakai untuk filter:

| Filter | Index terpakai? |
| --- | --- |
| `a = ?` | ya |
| `a = ? AND b = ?` | ya |
| `a = ? AND b = ? AND c > ?` | ya, penuh |
| `a = ? AND c > ?` | sebagian (hanya `a`) |
| `b = ?` atau `c > ?` saja | **tidak**, karena kolom paling kiri tidak dipakai |
| `a > ? AND b = ?` | `a` saja. Setelah kolom yang difilter dengan range (rentang), kolom berikutnya tidak dipakai untuk filter |

Dengan index contoh di atas `(merchant_id, status, created_at)`: query `WHERE merchant_id = 1 AND status = 'success' AND created_at > '2026-01-01'` memakai index penuh. Query `WHERE status = 'success'` saja tidak bisa memakai index ini.

Panduan menyusun urutan kolom: kolom yang difilter dengan `=` taruh di depan. Kolom yang difilter dengan range (`>`, `<`, `BETWEEN`) atau dipakai di `ORDER BY` taruh di belakang.

### Kapan membuat index

- Kolom yang sering muncul di `WHERE`, `JOIN ... ON`, dan `ORDER BY`.
- Kolom foreign key (di MySQL dibuat otomatis).
- **Tidak perlu** untuk kolom yang hampir tidak pernah dicari, atau tabel yang sangat kecil.
- Index tunggal di kolom yang nilainya sedikit variasi (misalnya `status` yang hanya punya 3 nilai) jarang membantu kalau sendirian, karena setiap nilai cocok dengan banyak sekali baris. Lebih berguna sebagai bagian dari composite index.
- Index di kolom yang sudah jadi primary key tidak berguna, karena primary key sudah otomatis jadi index.

Cara memastikan index benar-benar terpakai: `EXPLAIN` (bab 15).

## Fulltext index

Fulltext index dipakai untuk mencari **kata** di teks panjang, misalnya nama dan deskripsi produk. Lebih cepat dan lebih pintar daripada `LIKE '%kata%'` (yang tidak bisa memakai index biasa, lihat bab 4).

```sql
-- buat index pencarian kata di nama dan deskripsi produk
ALTER TABLE products ADD FULLTEXT product_search (name, description);

-- natural language: diurutkan berdasarkan relevansi
SELECT * FROM products
WHERE MATCH(name, description) AGAINST('sayuran' IN NATURAL LANGUAGE MODE);

-- boolean mode: + wajib ada, - tidak boleh ada, * wildcard di akhir kata
SELECT * FROM products
WHERE MATCH(name, description) AGAINST('+mie -bakso' IN BOOLEAN MODE);

-- cari kata yang diawali 'ayam' (ayam, ayamnya, ...)
SELECT * FROM products
WHERE MATCH(name, description) AGAINST('ayam*' IN BOOLEAN MODE);

-- tampilkan skor relevansi
SELECT name, MATCH(name, description) AGAINST('ayam goreng') AS score
FROM products ORDER BY score DESC;
```

Dua mode pencarian:

- **Natural language mode**: ketik kata seperti di mesin pencari, hasilnya diurutkan dari yang paling relevan.
- **Boolean mode**: pakai tanda khusus. `+` = kata wajib ada, `-` = kata tidak boleh ada, `*` di akhir kata = awalan kata (`ayam*` cocok dengan "ayam", "ayamnya", dan seterusnya).

Catatan:

- Kolom di `MATCH(...)` harus sama persis dengan kolom di fulltext index.
- Kata yang terlalu pendek (default InnoDB: kurang dari 3 karakter) dan *stopword* bahasa Inggris (kata umum seperti `the`, `and`, …) diabaikan.
- Untuk pencarian yang sangat kompleks (salah ketik, sinonim, bahasa Indonesia), biasanya dipakai search engine terpisah seperti Elasticsearch atau Meilisearch.
