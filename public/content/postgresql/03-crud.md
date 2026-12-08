Cara menulis `INSERT`, `UPDATE`, dan `DELETE` di PostgreSQL hampir sama dengan MySQL. Bedanya, PostgreSQL punya dua fitur yang sangat berguna dan tidak ada di MySQL:

- **`RETURNING`**: setelah insert/update/delete, langsung kembalikan baris yang berubah. Tidak perlu `SELECT` lagi.
- **`ON CONFLICT`**: untuk **upsert**, yaitu "insert kalau belum ada, update kalau sudah ada".

## `INSERT`

Menambah data baru. Cara tulisnya sama seperti di MySQL:

```sql
INSERT INTO products (name, price, stock, category)
VALUES ('Mouse', 250000, 20, 'Mouse');

INSERT INTO products (name, price, stock, category) VALUES
    ('Keyboard Mechanical', 450000, 10, 'Keyboard'),
    ('Kaos Polos Black',     75000, 50, 'Pakaian');

-- dari hasil query
INSERT INTO order_archive (id, user_id, total_amount)
SELECT id, user_id, total_amount FROM orders WHERE ordered_at < '2025-01-01';

-- semua kolom memakai default
INSERT INTO counters DEFAULT VALUES;
```

- Bisa satu baris atau banyak baris sekaligus.
- Bisa mengambil data dari hasil `SELECT` (contoh: memindahkan order lama ke tabel arsip).
- `DEFAULT VALUES` artinya semua kolom diisi nilai default-nya.

**Jebakan:** teks **wajib** pakai tanda kutip tunggal. `VALUES ("Mouse", ...)` akan error, karena `"Mouse"` (kutip ganda) dibaca sebagai nama kolom, bukan teks.

## `RETURNING`: dapatkan hasilnya langsung

Masalah yang diselesaikan: setelah insert, kita sering butuh id yang baru dibuat. Setelah update, kita ingin tahu nilai barunya.

- **Di MySQL**, harus menjalankan query kedua: `SELECT LAST_INSERT_ID()` untuk id baru, atau `SELECT` lagi untuk melihat hasil update.
- **Di PostgreSQL**, cukup tambahkan `RETURNING` di akhir query. Hasilnya langsung dikembalikan, seperti hasil `SELECT`.

```sql
-- id dan default yang baru dibuat, tanpa query tambahan
INSERT INTO products (name, price, stock)
VALUES ('Mouse Wireless', 150000, 20)
RETURNING id, created_at;

-- baris setelah diubah
UPDATE products SET stock = stock - 2
WHERE id = 1 AND stock >= 2
RETURNING id, stock;

-- baris yang dihapus
DELETE FROM sessions WHERE expires_at < now()
RETURNING user_id;
```

Tiga contoh di atas:

1. **Insert**: dapat `id` dan `created_at` yang dibuat otomatis oleh database.
2. **Update**: dapat `stock` setelah dikurangi. Kalau stoknya kurang dari 2, tidak ada baris yang berubah, jadi hasilnya kosong.
3. **Delete**: dapat `user_id` dari session yang dihapus.

`RETURNING *` mengembalikan semua kolom.

## Upsert: `ON CONFLICT`

**Upsert** artinya: coba insert, tapi kalau datanya sudah ada (bentrok dengan kolom `UNIQUE`), lakukan hal lain. Pilihannya: abaikan saja (`DO NOTHING`), atau update baris yang sudah ada (`DO UPDATE`).

Contoh nyata: tabel produk dengan kolom `sku` yang unik. Import produk `P-001`. Kalau `P-001` belum ada, buat baru. Kalau sudah ada, update harganya.

```sql
-- contoh di bawah menganggap products punya kolom: sku TEXT UNIQUE
-- abaikan kalau sudah ada (setara INSERT IGNORE, tapi hanya untuk konflik unique)
INSERT INTO categories (name) VALUES ('Makanan')
ON CONFLICT (name) DO NOTHING;

-- update kalau sudah ada. EXCLUDED = baris yang gagal di-insert
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE
SET name = EXCLUDED.name,
    price = EXCLUDED.price;

-- counter
INSERT INTO product_views (product_id, view_date, views) VALUES (1, CURRENT_DATE, 1)
ON CONFLICT (product_id, view_date) DO UPDATE
SET views = product_views.views + 1;

-- update hanya kalau memenuhi syarat
INSERT INTO products (sku, name, price) VALUES ('P-001', 'Mie Ayam', 16000)
ON CONFLICT (sku) DO UPDATE SET price = EXCLUDED.price
WHERE products.price <> EXCLUDED.price;

-- nama constraint juga bisa
ON CONFLICT ON CONSTRAINT products_sku_key DO NOTHING
```

Penjelasan setiap contoh:

- **`DO NOTHING`**: kalau kategori `Makanan` sudah ada, insert dilewati tanpa error.
- **`DO UPDATE SET ... EXCLUDED`**: `EXCLUDED` adalah baris yang **tadinya mau di-insert** tapi gagal karena bentrok. Jadi `EXCLUDED.price` = harga baru (16000), sedangkan `products.price` = harga lama yang sudah tersimpan.
- **Counter**: kalau baris untuk produk 1 hari ini belum ada, buat dengan `views = 1`. Kalau sudah ada, tambah 1.
- **Dengan `WHERE`**: update hanya kalau harganya memang berubah. Kalau sama, tidak ada yang ditulis.
- **`ON CONSTRAINT`**: bisa juga menyebut nama constraint-nya, bukan nama kolom.

| MySQL | PostgreSQL |
| --- | --- |
| `INSERT IGNORE` | `ON CONFLICT DO NOTHING` |
| `ON DUPLICATE KEY UPDATE c = VALUES(c)` | `ON CONFLICT (kolom) DO UPDATE SET c = EXCLUDED.c` |
| `REPLACE INTO` | tidak ada, pakai `ON CONFLICT DO UPDATE` |

Catatan: `INSERT IGNORE` di MySQL mengabaikan banyak jenis error. `ON CONFLICT DO NOTHING` hanya mengabaikan bentrok di kolom unique.

**Jebakan:** kolom yang ditulis di `ON CONFLICT (...)` harus punya `UNIQUE` constraint atau unique index yang **cocok persis**. Kalau tidak ada, query-nya error.

## `MERGE` (PostgreSQL 15+)

`MERGE` adalah perintah standar SQL untuk **menyinkronkan** satu tabel dengan tabel sumber. Contohnya: data produk dari supplier dimasukkan dulu ke tabel `staging_products`, lalu disamakan ke tabel `products`.

```sql
MERGE INTO products p
USING staging_products s ON p.sku = s.sku
WHEN MATCHED AND s.deleted THEN DELETE
WHEN MATCHED THEN UPDATE SET price = s.price, stock = s.stock
WHEN NOT MATCHED THEN INSERT (sku, name, price, stock) VALUES (s.sku, s.name, s.price, s.stock);
```

Cara bacanya, untuk setiap baris di `staging_products`:

- kalau `sku`-nya ada di `products` dan ditandai `deleted`: hapus
- kalau `sku`-nya ada: update harga dan stok
- kalau `sku`-nya belum ada: insert baru

**Kapan pakai yang mana:** untuk upsert satu baris dari aplikasi, `ON CONFLICT` tetap lebih sederhana. `ON CONFLICT` juga aman kalau ada beberapa insert bersamaan untuk data yang sama.

## `UPDATE`

Mengubah data yang sudah ada. Cara tulisnya sama seperti MySQL:

```sql
UPDATE products SET category = 'Makanan' WHERE id = 1;

UPDATE products
SET price = price * 1.10, updated_at = now()
WHERE category = 'Makanan';

UPDATE products SET category = 'Minuman' WHERE id IN (26, 27);
UPDATE products SET category = 'Minuman' WHERE id = ANY(ARRAY[26, 27]);  -- array, enak dari aplikasi
```

Baris terakhir memakai `= ANY(ARRAY[...])`, artinya "id sama dengan salah satu isi array". Hasilnya sama dengan `IN (26, 27)`, tapi enak dipakai dari aplikasi: cukup kirim satu parameter berisi daftar id, bukan menyusun `IN (?, ?, ?)` sendiri.

### Update dengan tabel lain: `UPDATE ... FROM`

Dipakai kalau syarat update bergantung pada tabel lain. Contoh: batalkan semua order `PENDING` milik user yang diblokir.

- **Di MySQL**: `UPDATE orders o JOIN users u ON ... SET ...`
- **Di PostgreSQL**: tabel lain ditulis di `FROM`, syarat join-nya di `WHERE`.

```sql
-- MySQL: UPDATE orders o JOIN users u ON ... SET ...
UPDATE orders o
SET status = 'CANCELLED'
FROM users u
WHERE u.id = o.user_id
  AND u.is_blocked = true
  AND o.status = 'PENDING';
```

**Jebakan:** tabel yang di-update (`orders`) **tidak** ditulis lagi di `FROM`. Yang ditulis di `FROM` hanya tabel lain (`users`).

### Banyak baris dengan nilai berbeda

Contoh: produk 1 harganya jadi 16000, produk 2 jadi 21000, dalam satu query. Caranya, buat "tabel kecil" dari `VALUES`, lalu update dengan `FROM`:

```sql
UPDATE products AS p
SET price = v.price
FROM (VALUES (1, 16000), (2, 21000)) AS v(id, price)
WHERE p.id = v.id;
```

`(VALUES (1, 16000), (2, 21000)) AS v(id, price)` adalah tabel sementara berisi dua baris dengan kolom `id` dan `price`.

## `DELETE`

Menghapus data:

```sql
DELETE FROM products WHERE id = 9;

-- hapus berdasarkan tabel lain: DELETE ... USING
DELETE FROM notification_read nr
USING notification n
WHERE n.id = nr.notification_id AND n.created_at < '2025-01-01';
```

Untuk menghapus berdasarkan tabel lain, PostgreSQL memakai `DELETE ... USING`. Cara kerjanya sama dengan `UPDATE ... FROM`: tabel lain di `USING`, syarat join di `WHERE`. Contoh di atas menghapus catatan "sudah dibaca" untuk notifikasi yang dibuat sebelum 2025.

**`DELETE ... LIMIT` tidak ada** di PostgreSQL. Padahal menghapus jutaan baris sekaligus bisa membuat database berat. Cara menghapus sedikit-sedikit (misalnya 10.000 baris sekali jalan) adalah dengan subquery:

```sql
DELETE FROM user_logs
WHERE id IN (
    SELECT id FROM user_logs
    WHERE created_at < '2025-01-01'
    ORDER BY id
    LIMIT 10000
);
```

Jalankan berulang sampai tidak ada baris yang terhapus lagi.

## Tidak ada safe update mode

- **Di MySQL** ada `SQL_SAFE_UPDATES`, yang menolak `UPDATE`/`DELETE` tanpa `WHERE` yang memakai key.
- **Di PostgreSQL**, pengaman seperti itu **tidak ada**. `UPDATE products SET price = 0;` tanpa `WHERE` langsung mengubah **semua** baris.

Kebiasaan aman: jalankan perubahan di dalam transaction, lihat hasilnya, baru putuskan.

```sql
BEGIN;
UPDATE products SET price = price * 1.1 WHERE category = 'Makanan' RETURNING id, price;  -- lihat hasilnya
ROLLBACK;   -- atau COMMIT kalau sudah benar
```

Langkahnya:

1. `BEGIN` memulai transaction.
2. `UPDATE ... RETURNING` menampilkan persis baris mana yang berubah dan nilai barunya.
3. Kalau ada yang salah, `ROLLBACK` (batal). Kalau sudah benar, `COMMIT` (simpan).

Di `psql`, ada dua kebiasaan yang juga membantu: jalankan semua perubahan di dalam `BEGIN`, dan pasang `\set ON_ERROR_ROLLBACK interactive`. Setting ini membuat satu perintah yang error tidak menggagalkan seluruh transaction, jadi kita bisa memperbaiki perintahnya dan lanjut.
