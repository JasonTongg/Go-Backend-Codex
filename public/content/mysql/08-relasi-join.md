Di database relasional, data sengaja **dipecah** ke beberapa tabel yang saling terhubung. Contohnya, data merchant disimpan sekali di tabel `merchants`, dan tabel `payments` cukup menyimpan `merchant_id`. Dengan begitu, nama merchant tidak perlu ditulis ulang di setiap pembayaran.

Saat membaca data, potongan-potongan itu perlu digabung lagi. Contohnya: "tampilkan pembayaran beserta **nama** merchant-nya". Untuk itulah ada `JOIN`.

## Jenis relasi

**Relasi** adalah hubungan antar tabel. Ada tiga jenis:

| Relasi | Contoh | Cara membuat |
| --- | --- | --- |
| **One-to-one** (satu ke satu) | satu customer punya satu wallet | FK di tabel anak + `UNIQUE` di kolom FK |
| **One-to-many** (satu ke banyak) | satu kategori punya banyak produk | FK di tabel "banyak" (`products.category_id`) |
| **Many-to-many** (banyak ke banyak) | user menyukai banyak produk, produk disukai banyak user | tabel penghubung dengan dua FK |

Cara membedakannya, tanyakan dua arah. "Satu kategori punya berapa produk?" Banyak. "Satu produk masuk berapa kategori?" Satu. Berarti one-to-many. Kalau dua-duanya "banyak", berarti many-to-many.

Contoh tabel untuk relasi one-to-one dan many-to-many:

```sql
-- one-to-one: UNIQUE membuat satu customer maksimal punya satu wallet
CREATE TABLE wallet (
    id          INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    id_customer INT NOT NULL,
    balance     INT NOT NULL DEFAULT 0,
    UNIQUE KEY uq_wallet_customer (id_customer),
    CONSTRAINT fk_wallet_customer FOREIGN KEY (id_customer) REFERENCES customers (id)
);

-- many-to-many: tabel penghubung dengan composite primary key
CREATE TABLE user_like_product (
    user_id    VARCHAR(100) NOT NULL,
    product_id VARCHAR(100) NOT NULL,
    PRIMARY KEY (user_id, product_id),    -- user tidak bisa suka produk yang sama dua kali
    FOREIGN KEY (user_id)    REFERENCES users (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);
```

- **One-to-one**: tanpa `UNIQUE`, satu customer bisa punya banyak wallet (jadi one-to-many). `UNIQUE` di `id_customer` membatasinya jadi maksimal satu.
- **Many-to-many**: tidak bisa dibuat langsung dengan satu kolom FK. Kita butuh **tabel penghubung** (`user_like_product`) yang setiap barisnya berarti "user X suka produk Y".

Tabel penghubung juga bisa membawa data sendiri. `order_details (order_id, product_id, price_at_purchase, quantity)` adalah many-to-many antara order dan produk, ditambah harga dan jumlah barangnya.

## Jenis `JOIN`

`JOIN` menempelkan baris dari dua tabel berdasarkan kolom penghubung. Bedanya ada di apa yang terjadi pada baris yang **tidak punya pasangan**.

| Jenis | Baris yang muncul |
| --- | --- |
| `A INNER JOIN B` | hanya baris yang punya pasangan di kedua tabel |
| `A LEFT JOIN B` | semua baris A, kolom B diisi `NULL` kalau tidak ada pasangan |
| `A RIGHT JOIN B` | kebalikan `LEFT JOIN` (jarang dipakai, tukar urutan tabel saja) |
| `A CROSS JOIN B` | semua kombinasi (jumlah A × jumlah B baris) |

Contoh dengan data kecil:

Tabel `merchants`:

| id | name |
| --- | --- |
| 1 | Toko A |
| 2 | Toko B |
| 3 | Toko C |

Tabel `payments`:

| id | merchant_id | amount |
| --- | --- | --- |
| 10 | 1 | 1000 |
| 11 | 1 | 2000 |
| 12 | 2 | 1500 |

Hasil `merchants INNER JOIN payments` (Toko C tidak muncul karena tidak punya payment):

| name | amount |
| --- | --- |
| Toko A | 1000 |
| Toko A | 2000 |
| Toko B | 1500 |

Hasil `merchants LEFT JOIN payments` (Toko C tetap muncul, `amount`-nya `NULL`):

| name | amount |
| --- | --- |
| Toko A | 1000 |
| Toko A | 2000 |
| Toko B | 1500 |
| Toko C | NULL |

Toko C belum punya pembayaran. Di `INNER JOIN` dia hilang, di `LEFT JOIN` dia tetap muncul dengan kolom dari `payments` berisi `NULL`.

Perhatikan juga: Toko A muncul **dua kali** karena punya dua pembayaran. JOIN menghasilkan satu baris untuk setiap pasangan yang cocok.

```anim
{
  "title": "Cara JOIN memasangkan merchants dengan payments",
  "layout": "sequence",
  "nodes": [
    {"id": "m", "label": "merchants"},
    {"id": "p", "label": "payments"},
    {"id": "h", "label": "hasil JOIN"}
  ],
  "edges": [
    {"from": "m", "to": "p", "label": "Toko A (id 1)", "id": "ma"},
    {"from": "p", "to": "p", "label": "cocok: 10, 11", "id": "pa"},
    {"from": "p", "to": "h", "label": "Toko A · 1000, Toko A · 2000", "id": "ha"},
    {"from": "m", "to": "p", "label": "Toko B (id 2)", "id": "mb"},
    {"from": "p", "to": "p", "label": "cocok: 12", "id": "pb"},
    {"from": "p", "to": "h", "label": "Toko B · 1500", "id": "hb"},
    {"from": "m", "to": "p", "label": "Toko C (id 3)", "id": "mc"},
    {"from": "p", "to": "p", "label": "tidak ada pasangan", "id": "pc"},
    {"from": "m", "to": "h", "label": "LEFT JOIN: Toko C · NULL", "dashed": true, "id": "hc"}
  ],
  "steps": [
    {"edges": ["ma"], "token": {"edge": "ma", "label": "id 1"}, "text": "Toko A (id 1) dicarikan pasangan di `payments`: yang `merchant_id`-nya 1 (`ON m.id = p.merchant_id`)."},
    {"nodes": ["p"], "edges": ["pa"], "text": "Ada dua yang cocok: payment 10 dan 11."},
    {"nodes": ["h"], "edges": ["ha"], "token": {"edge": "ha", "label": "2 baris"}, "text": "JOIN menghasilkan satu baris untuk setiap pasangan, jadi Toko A muncul dua kali."},
    {"edges": ["mb", "pb"], "token": {"edge": "mb", "label": "id 2"}, "text": "Toko B (id 2) cocok dengan payment 12."},
    {"nodes": ["h"], "edges": ["hb"], "token": {"edge": "hb", "label": "1 baris"}, "text": "Satu pasangan, satu baris: Toko B · 1500."},
    {"edges": ["mc", "pc"], "token": {"edge": "mc", "label": "id 3"}, "text": "Toko C (id 3) belum punya pembayaran, jadi tidak ada pasangan."},
    {"nodes": ["m", "h"], "text": "Di `INNER JOIN`, Toko C hilang dari hasil."},
    {"nodes": ["h"], "edges": ["hc"], "token": {"edge": "hc", "label": "NULL"}, "text": "Di `LEFT JOIN`, Toko C tetap muncul, dengan kolom dari `payments` berisi `NULL`."}
  ]
}
```

### `INNER JOIN` (`JOIN`)

Menampilkan hanya baris yang punya pasangan di kedua tabel. Menulis `JOIN` saja sama dengan `INNER JOIN`.

`ON` berisi syarat pasangannya: baris `payments` dipasangkan dengan baris `merchants` yang `id`-nya sama dengan `merchant_id`.

```sql
-- tampilkan pembayaran beserta nama merchant-nya
SELECT p.reference, p.amount, p.status, m.name AS merchant
FROM payments p
JOIN merchants m ON m.id = p.merchant_id;
```

### Join banyak tabel

JOIN bisa disambung terus. Setiap `JOIN` berikutnya menempelkan satu tabel lagi ke hasil sebelumnya. Contoh di bawah: order → user pemiliknya → detail order → produk di setiap detail.

```sql
-- isi lengkap order 1: pemesan, produk, harga, jumlah, subtotal
SELECT
    o.id                    AS order_id,
    u.name                  AS customer,
    pr.name                 AS product,
    od.price_at_purchase,
    od.quantity,
    od.price_at_purchase * od.quantity AS subtotal
FROM orders o
JOIN users u          ON u.id = o.user_id          -- user pemilik order
JOIN order_details od ON od.order_id = o.id        -- item-item di order
JOIN products pr      ON pr.id = od.product_id     -- produk di tiap item
WHERE o.id = 1;
```

### `LEFT JOIN`

Dipakai saat kita ingin menampilkan **semua** baris dari tabel kiri, baik yang punya pasangan maupun tidak. Contohnya "semua merchant beserta jumlah pembayarannya, termasuk yang masih 0".

```sql
-- semua merchant, termasuk yang belum punya payment
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id, m.name;
```

Hal penting di `LEFT JOIN`:

- Hitung dengan `COUNT(p.id)`, bukan `COUNT(*)`. Merchant tanpa payment tetap punya satu baris hasil join (dengan semua kolom `p.*` berisi NULL). `COUNT(*)` menghitung baris itu sehingga hasilnya 1, bukan 0. `COUNT(p.id)` melewati NULL sehingga hasilnya 0 (bab 6).
- Tabel "utama" (yang semua barisnya ingin ditampilkan) harus ditaruh di **kiri**, yaitu tepat setelah `FROM`.

### Kondisi di `ON` vs di `WHERE` pada `LEFT JOIN`

Ini perbedaan yang paling sering bikin hasil salah. Kedua query di bawah terlihat mirip, tapi hasilnya beda:

```sql
-- (A) filter di ON: SEMUA user tetap muncul, hanya order PAID yang dihitung
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'
GROUP BY u.id, u.name;

-- (B) filter di WHERE: user tanpa order PAID HILANG dari hasil
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.status = 'PAID'
GROUP BY u.id, u.name;
```

Kenapa (B) salah? Ikuti langkahnya:

1. `LEFT JOIN` jalan dulu. User yang tidak punya order tetap muncul, dengan `o.status = NULL`.
2. Lalu `WHERE o.status = 'PAID'` jalan. Untuk user tadi, `NULL = 'PAID'` hasilnya bukan "benar" (bab 4), jadi barisnya dibuang.
3. Akibatnya semua user tanpa order PAID hilang. `LEFT JOIN`-nya jadi sama saja dengan `INNER JOIN`.

```anim
{
  "title": "Query (B): kenapa user tanpa order PAID hilang",
  "layout": "flow",
  "nodes": [
    {"id": "u", "label": "users", "sub": "tabel kiri"},
    {"id": "lj", "label": "LEFT JOIN", "sub": "`orders`"},
    {"id": "w", "label": "WHERE", "sub": "`o.status = 'PAID'`"},
    {"id": "r", "label": "hasil"}
  ],
  "edges": [
    {"from": "u", "to": "lj"},
    {"from": "lj", "to": "w"},
    {"from": "w", "to": "r"}
  ],
  "steps": [
    {"nodes": ["lj"], "edges": ["u>lj"], "token": {"edge": "u>lj", "label": "user tanpa order"}, "text": "`LEFT JOIN` jalan dulu: user tanpa order tetap muncul, dengan `o.status = NULL`."},
    {"nodes": ["w"], "edges": ["lj>w"], "token": {"edge": "lj>w", "label": "o.status NULL"}, "text": "Lalu `WHERE o.status = 'PAID'` jalan: `NULL = 'PAID'` bukan \"benar\", jadi barisnya dibuang."},
    {"nodes": ["r"], "edges": ["w>r"], "text": "Semua user tanpa order PAID hilang; `LEFT JOIN`-nya jadi sama saja dengan `INNER JOIN`."},
    {"nodes": ["lj"], "text": "Di (A), syarat `o.status = 'PAID'` ada di `ON`, jadi hanya menentukan pasangan; user tetap muncul dengan `paid_orders = 0`."}
  ]
}
```

Di (A), syarat `o.status = 'PAID'` ikut menentukan **pasangan** saat join, bukan menyaring hasil akhir. User tanpa order PAID tetap muncul, hanya saja tidak punya pasangan (jadi `paid_orders = 0`).

Aturan praktis: **kondisi untuk tabel kanan ditaruh di `ON`**, kondisi untuk tabel kiri ditaruh di `WHERE`.

### Anti-join: data yang tidak punya pasangan

Anti-join mencari baris yang **tidak** punya pasangan. Contohnya "customer yang belum pernah bayar".

Caranya: `LEFT JOIN`, lalu ambil hanya baris yang kolom kanannya `NULL`. Baris yang `p.id`-nya NULL pasti tidak punya pasangan, karena `p.id` adalah primary key yang tidak mungkin NULL kalau pasangannya ada.

```sql
-- customer yang belum pernah bayar
SELECT c.*
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;    -- ambil yang tidak punya pasangan pembayaran
```

Cara lain dengan `NOT EXISTS` ada di bab 9.

### `CROSS JOIN` (jarang dipakai)

Memasangkan **setiap** baris kiri dengan **setiap** baris kanan, tanpa syarat. Kalau ada 3 ukuran dan 4 warna, hasilnya 3 × 4 = 12 baris.

```sql
-- semua kombinasi ukuran × warna
SELECT s.name AS size, c.name AS color FROM sizes s CROSS JOIN colors c;
```

### Self join

Self join adalah menggabungkan tabel dengan **dirinya sendiri**. Contohnya tabel `employees` yang kolom `manager_id`-nya menunjuk ke karyawan lain di tabel yang sama. Karena tabelnya dipakai dua kali, alias wajib dipakai supaya MySQL tahu mana yang "karyawan" (`e`) dan mana yang "atasan" (`m`).

```sql
-- karyawan dan atasannya
SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON m.id = e.manager_id;
```

Dipakai `LEFT JOIN` supaya karyawan yang tidak punya atasan (misalnya direktur) tetap muncul, dengan `manager` berisi NULL.

### `USING`

Cara singkat menulis `ON` kalau nama kolom penghubung di kedua tabel sama persis:

```sql
-- gabung order dengan detailnya lewat kolom order_id
SELECT * FROM orders JOIN order_details USING (order_id); -- sama dengan ON orders.order_id = order_details.order_id
```

## Pola desain tabel dari studi kasus

Bagian ini berisi beberapa pola yang sering muncul saat merancang tabel untuk aplikasi nyata.

### Notifikasi untuk satu user atau semua user

Kasusnya: ada notifikasi pribadi (untuk satu user) dan notifikasi umum seperti promo (untuk semua user). Solusinya, satu tabel saja. Kalau `user_id` diisi, notifikasi itu untuk user tersebut. Kalau `user_id` NULL, untuk semua user.

```sql
-- notifikasi untuk eko, terbaru dulu (user_id NULL = untuk semua user)
SELECT n.*
FROM notification n
WHERE (n.user_id = 'eko' OR n.user_id IS NULL)
ORDER BY n.create_at DESC;
```

Status "sudah dibaca" disimpan per user di tabel terpisah. Alasannya, satu notifikasi umum dibaca oleh banyak user, jadi tidak bisa hanya memakai satu kolom `is_read` di tabel `notification`.

```sql
-- catat notifikasi mana yang sudah dibaca oleh user mana
CREATE TABLE notification_read (
    notification_id INT NOT NULL,
    user_id         VARCHAR(100) NOT NULL,
    read_at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (notification_id, user_id)    -- satu catatan baca per user
);

-- jumlah notifikasi yang BELUM dibaca eko
SELECT COUNT(*)
FROM notification n
LEFT JOIN notification_read r
       ON r.notification_id = n.id AND r.user_id = 'eko'   -- filter user di ON
WHERE (n.user_id = 'eko' OR n.user_id IS NULL)
  AND r.notification_id IS NULL;    -- belum ada catatan baca = belum dibaca
```

Query terakhir adalah anti-join: notifikasi yang tidak punya pasangan di `notification_read` milik eko berarti belum dibaca eko.

Filter `r.user_id = 'eko'` **harus** di `ON`. Kalau ditaruh di `WHERE` sebagai `(r.user_id = 'eko' OR r.user_id IS NULL)`, ada kasus yang salah: notifikasi umum yang sudah dibaca user **lain** (misalnya budi) akan berpasangan dengan baris milik budi. Baris itu tidak cocok dengan `r.user_id = 'eko'` dan juga tidak cocok dengan `r.user_id IS NULL`, jadi dibuang. Akibatnya notifikasi itu hilang dari daftar eko, padahal eko belum membacanya.

### Multi bahasa

Kasusnya: nama dan deskripsi kategori harus tersedia dalam beberapa bahasa.

```sql
-- data kategori yang tidak tergantung bahasa
CREATE TABLE categories (
    id       VARCHAR(100) PRIMARY KEY,
    position INT NOT NULL
);

-- teks kategori, satu baris per bahasa
CREATE TABLE category_translations (
    category_id VARCHAR(100) NOT NULL,
    language    VARCHAR(10)  NOT NULL,   -- kode bahasa, mis. 'id_ID', 'en_US'
    name        VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    PRIMARY KEY (category_id, language),    -- satu terjemahan per bahasa
    FOREIGN KEY (category_id) REFERENCES categories (id)
);

-- daftar kategori dalam bahasa Indonesia, sesuai urutan tampil
SELECT c.id, t.name, t.description
FROM categories c
JOIN category_translations t ON t.category_id = c.id AND t.language = 'id_ID'
ORDER BY c.position;
```

Cara membaginya:

- Data yang **tidak** tergantung bahasa (urutan, harga, status) disimpan di tabel utama.
- Teks yang diterjemahkan disimpan di tabel `*_translations`, satu baris per bahasa, dengan primary key `(id, language)`.

Saat membaca, join ke tabel terjemahan dan pilih bahasanya di `ON`.

### Riwayat order: simpan snapshot

Kasusnya: harga dan nama produk bisa berubah setelah order dibuat. Kalau order hanya menyimpan `product_id`, riwayat order lama akan ikut menampilkan harga **baru**, dan itu salah.

```sql
-- detail order yang ikut menyimpan nama dan harga saat dibeli
CREATE TABLE order_details (
    order_id          INT NOT NULL,
    product_id        INT NOT NULL,
    product_name      VARCHAR(250) NOT NULL,   -- salinan saat order dibuat
    price_at_purchase DECIMAL(12,2) NOT NULL,  -- harga saat order dibuat
    quantity          INT NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
```

Solusinya, nilai **saat transaksi** disalin ke tabel order (disebut **snapshot**, seperti foto yang diambil pada satu momen). Ini contoh **denormalisasi** yang disengaja, yaitu menyimpan data yang sama di dua tempat. Biasanya dihindari, tapi di sini memang diperlukan karena data riwayat tidak boleh ikut berubah.

## Normalisasi (singkat)

**Normalisasi** adalah aturan merancang tabel supaya data tidak dobel. Data yang dobel berbahaya karena bisa tidak sinkron. Contohnya, email user disimpan di tabel `users` dan juga di `orders`. Saat user ganti email, satu tempat diperbarui dan tempat lain lupa.

| Bentuk | Aturan | Contoh pelanggaran |
| --- | --- | --- |
| 1NF | satu sel satu nilai, tidak ada kolom berulang | kolom `phones = '0811,0812'` atau `phone1, phone2, phone3` |
| 2NF | kolom bergantung pada **seluruh** primary key | `order_details(order_id, product_id, product_category)`: kategori hanya bergantung pada produk, bukan pada order |
| 3NF | kolom tidak bergantung pada kolom non-key lain | `orders(user_id, user_email)`: email bergantung pada user, bukan pada order |

Gampangnya: setiap fakta disimpan **di satu tempat saja**. Denormalisasi (seperti snapshot order) boleh dilakukan dengan sengaja demi histori atau performa.
