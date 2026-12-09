Ada tiga perintah untuk mengubah isi tabel:

- `INSERT`: menambah baris baru.
- `UPDATE`: mengubah baris yang sudah ada.
- `DELETE`: menghapus baris.

## `INSERT`

`INSERT` memasukkan baris baru ke tabel. Kita sebutkan kolom mana yang diisi, lalu nilainya dengan urutan yang sama.

```sql
-- satu baris, sebutkan kolomnya
INSERT INTO products (id, name, price, quantity)
VALUES ('p0001', 'Mie Ayam Original', 15000, 100);

-- banyak baris sekaligus (jauh lebih cepat daripada banyak INSERT terpisah)
INSERT INTO products (id, name, description, price, quantity) VALUES
    ('p0003', 'Nasi Goreng Spesial', 'Nasi goreng dengan telur', 18000, 500),
    ('p0004', 'Mie Goreng Jawa', 'Mie goreng dengan ayam', 17000, 450),
    ('p0005', 'Ayam Geprek', NULL, 22000, 350);
```

- Kolom yang tidak disebut akan diisi otomatis: nilai `DEFAULT`-nya, atau `NULL`, atau angka `AUTO_INCREMENT`. Tapi kalau kolom itu `NOT NULL` dan tidak punya default, insert gagal.
- **Selalu tulis daftar kolom.** `INSERT INTO products VALUES (...)` tanpa daftar kolom bergantung pada urutan kolom di tabel. Begitu ada kolom baru ditambahkan, urutannya bergeser dan query ini rusak.
- Teks (string) ditulis dengan tanda kutip tunggal `'...'`. MySQL juga menerima tanda kutip ganda secara default, tapi tanda kutip tunggal adalah standar SQL dan berlaku di semua database.

### Insert dari hasil query

Selain mengetik nilai satu per satu, kita bisa memasukkan hasil `SELECT` langsung ke tabel lain. Contoh di bawah memindahkan order lama ke tabel arsip.

```sql
-- salin order sebelum 2025 ke tabel arsip
INSERT INTO order_archive (id, user_id, total_amount)
SELECT id, user_id, total_amount
FROM orders
WHERE ordered_at < '2025-01-01';
```

### Upsert: insert atau update kalau sudah ada

**Upsert** = update + insert. Artinya: "kalau datanya belum ada, tambahkan. Kalau sudah ada, perbarui saja." Contohnya penghitung jumlah view produk: view pertama membuat baris baru, view berikutnya cukup menambah angkanya.

"Sudah ada" di sini artinya nilai primary key atau kolom `UNIQUE` sudah dipakai baris lain.

```sql
-- kalau primary key / unique key bentrok, jalankan UPDATE
INSERT INTO product_stats (product_id, view_count)
VALUES ('p0001', 1)
ON DUPLICATE KEY UPDATE view_count = view_count + 1;

-- MySQL 8.0.19+: rujuk nilai baru dengan alias
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000) AS new
ON DUPLICATE KEY UPDATE name = new.name, price = new.price;

-- p0001 sudah ada: baris ini dilewati tanpa error, view_count tetap
INSERT IGNORE INTO product_stats (product_id, view_count) VALUES ('p0001', 1);

-- p0001 lama dihapus dulu, lalu baris baru masuk: view_count jadi 1
REPLACE INTO product_stats (product_id, view_count) VALUES ('p0001', 1);
```

Pada contoh pertama: kalau `p0001` belum ada di `product_stats`, baris baru dibuat dengan `view_count = 1`. Kalau sudah ada, `view_count`-nya ditambah 1.

Ada beberapa variasi, dan bedanya ada di apa yang terjadi kalau key sudah ada:

| Variasi | Kalau key sudah ada |
| --- | --- |
| `INSERT` | error `Duplicate entry` |
| `INSERT IGNORE` | baris dilewati diam-diam (error lain juga jadi warning, hati-hati) |
| `INSERT ... ON DUPLICATE KEY UPDATE` | baris lama di-update |
| `REPLACE INTO` | baris lama **dihapus** lalu insert baru. Trigger delete dan `ON DELETE CASCADE` ikut jalan |

Pakai `ON DUPLICATE KEY UPDATE` untuk upsert. Hindari `REPLACE` di tabel yang dirujuk foreign key, karena penghapusan baris lama bisa ikut menghapus data di tabel lain.

### `AS new` di upsert

Di dalam bagian `ON DUPLICATE KEY UPDATE`, nama kolom biasa seperti `price` menunjuk ke **nilai lama** yang sudah ada di tabel. Untuk memakai **nilai baru** yang tadi mau di-insert, beri nama dulu baris barunya dengan `AS new`, lalu tulis `new.price`.

Misalnya `p0001` sudah ada dengan harga `15000`, lalu kita kirim harga `16000`:

```sql
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000) AS new
ON DUPLICATE KEY UPDATE price = new.price;  -- harga jadi 16000 (nilai baru)
```

| Isi `UPDATE` | `price` menunjuk ke | Hasil |
| --- | --- | --- |
| `price = price` | nilai lama di tabel | tetap `15000`, tidak berubah |
| `price = new.price` | nilai baru dari `VALUES` | jadi `16000` |
| `price = price + new.price` | nilai lama + nilai baru | jadi `31000` |

`AS new` tidak diperlukan kalau nilai baru tidak dipakai saat update, seperti contoh penghitung view di atas (`view_count = view_count + 1`).

`new` **bukan keyword bawaan**. Ia hanya nama alias yang kita buat sendiri lewat `AS`, dan hanya berlaku di dalam satu perintah `INSERT` itu. Tanpa `AS new`, menulis `new.price` langsung error:

```sql
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000)
ON DUPLICATE KEY UPDATE price = new.price;  -- tidak ada AS new
-- ERROR 1054: Unknown column 'new.price' in 'field list'
```

Karena hanya alias, namanya bebas, asal sama dengan yang ditulis setelah `AS`:

```sql
INSERT INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam', 16000) AS baru
ON DUPLICATE KEY UPDATE price = baru.price;  -- 'baru' sama dengan nama di AS
```

Beberapa hal yang perlu diingat:

- `AS new` butuh MySQL 8.0.19 ke atas. Cara lamanya `price = VALUES(price)`, yang masih jalan tapi sudah deprecated sejak MySQL 8.0.20.
- Jangan tertukar dengan `NEW` di trigger (bab 14). Di dalam trigger, `NEW.price` dan `OLD.price` memang keyword bawaan, jadi bisa dipakai tanpa `AS`.
- Di PostgreSQL, padanannya adalah `EXCLUDED.price` di `ON CONFLICT ... DO UPDATE`, juga tanpa perlu `AS`.

## `UPDATE`

`UPDATE` mengubah isi baris yang sudah ada. Polanya: `UPDATE tabel SET kolom = nilai_baru WHERE syarat`. Bagian `WHERE` menentukan baris mana yang diubah.

**Penting:** tanpa `WHERE`, **semua** baris di tabel ikut berubah.

```sql
-- isi kategori untuk satu produk saja (p0001)
UPDATE products
SET category = 'Makanan'
WHERE id = 'p0001';

-- beberapa kolom
UPDATE products
SET category = 'Makanan', description = 'dapat diskon'
WHERE id = 'p0002';

-- nilai baru dihitung dari nilai lama
UPDATE products
SET price = price + 1000, quantity = quantity - 1
WHERE quantity < 200;

-- banyak id sekaligus
UPDATE products SET id_category = 'c0002' WHERE id IN ('p0026', 'p0027');

-- naik 10% per kategori
UPDATE products
SET price = price + price * 10 / 100
WHERE category_id = 3;
```

Perhatikan `SET price = price + 1000`: nilai baru dihitung dari nilai lama di baris itu sendiri. Kalau harga lamanya 15000, hasilnya 16000.

### Update dengan join

Kadang syarat untuk mengubah sebuah baris ada di **tabel lain**. Contohnya: batalkan order milik user yang diblokir. Status order ada di tabel `orders`, tapi status blokir ada di tabel `users`. Dengan `JOIN`, kedua tabel bisa dipakai dalam satu `UPDATE`. (JOIN dibahas lengkap di bab 8.)

```sql
-- batalkan order PENDING milik user yang diblokir
UPDATE orders o
JOIN users u ON u.id = o.user_id   -- sambungkan order dengan pemiliknya
SET o.status = 'CANCELLED'
WHERE u.is_blocked = TRUE AND o.status = 'PENDING';
```

### `CASE` di dalam `UPDATE`

`CASE` dipakai kalau kita ingin mengubah banyak baris dengan nilai **berbeda-beda** dalam satu perintah. Bacanya: "kalau id-nya `p0001` jadikan 16000, kalau `p0002` jadikan 21000, selain itu biarkan harga lama".

```sql
-- ubah harga dua produk dengan nilai berbeda dalam satu perintah
UPDATE products
SET price = CASE id
    WHEN 'p0001' THEN 16000
    WHEN 'p0002' THEN 21000
    ELSE price          -- selain itu harga tetap (tanpa ini jadi NULL)
END
WHERE id IN ('p0001', 'p0002');
```

`ELSE price` penting. Tanpa itu, baris yang tidak cocok dengan `WHEN` mana pun akan diisi `NULL`.

## `DELETE`

`DELETE` menghapus baris. Sama seperti `UPDATE`, tanpa `WHERE` **semua** baris terhapus.

```sql
DELETE FROM products WHERE id = 'p0009'; -- hapus satu produk berdasarkan id

-- hapus status 'sudah dibaca' milik notifikasi lama (syarat di tabel lain)
DELETE nr FROM notificationread nr
JOIN notification n ON n.id = nr.notification_id  -- ambil tanggal notifikasinya
WHERE n.create_at < '2025-01-01';

-- hapus maksimal N baris (berguna untuk hapus bertahap di tabel besar)
DELETE FROM user_logs WHERE created_at < '2025-01-01' ORDER BY id LIMIT 10000;
```

`LIMIT` di `DELETE` berguna untuk tabel yang sangat besar. Menghapus jutaan baris sekaligus bisa membuat tabel terkunci lama. Lebih aman dihapus sedikit-sedikit, misalnya 10.000 baris per kali, diulang sampai habis.

## Safe update mode

MySQL Workbench menyalakan `sql_safe_updates` secara default. Ini semacam pengaman supaya kita tidak sengaja mengubah atau menghapus seluruh tabel. Dalam mode ini, `UPDATE`/`DELETE` ditolak kalau `WHERE`-nya tidak memakai kolom key (atau tidak ada `LIMIT`):

```text
Error Code: 1175. You are using safe update mode and you tried to update a table
without a WHERE that uses a KEY column.
```

Kalau memang yakin, pengamannya bisa dimatikan sebentar:

```sql
SET SQL_SAFE_UPDATES = 0; -- matikan untuk session ini
UPDATE products SET stock = 45 WHERE name = 'Kaos Polos Black'; -- WHERE bukan key
SET SQL_SAFE_UPDATES = 1; -- nyalakan lagi
```

Cara yang lebih baik: ubah query supaya memakai primary key. Cari id-nya dulu, lalu pakai `WHERE id = ...`.

## Kebiasaan aman sebelum `UPDATE`/`DELETE`

`UPDATE` dan `DELETE` yang salah sasaran sulit dibatalkan. Biasakan langkah-langkah ini:

1. Jalankan dulu `SELECT` dengan `WHERE` yang **sama persis**. Cek berapa baris yang keluar dan isinya benar atau tidak.
2. Jalankan di dalam **transaksi**. Transaksi membuat perubahan belum permanen sampai kita bilang `COMMIT`. Cek hasilnya dulu, baru `COMMIT` (atau `ROLLBACK` untuk membatalkan kalau salah).

```sql
START TRANSACTION;           -- mulai transaksi: perubahan belum permanen
DELETE FROM guestbooks WHERE email = 'eko@gmail.com'; -- hapus pesan dari email ini
SELECT * FROM guestbooks;    -- cek apakah hasilnya sudah benar
ROLLBACK;                    -- batalkan semua; pakai COMMIT kalau sudah benar
```

3. Perhatikan pesan `N row(s) affected` (jumlah baris yang kena). Kalau angkanya jauh dari perkiraan, rollback.
