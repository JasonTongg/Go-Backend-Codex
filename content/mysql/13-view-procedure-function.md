Bab ini membahas cara **menyimpan query dan logika di dalam database**, supaya tidak perlu ditulis ulang terus:

- **View**: query `SELECT` yang disimpan dengan nama, lalu bisa dipakai seperti tabel.
- **Stored procedure**: kumpulan perintah SQL yang disimpan dengan nama, lalu dijalankan dengan `CALL`. Mirip fungsi di bahasa pemrograman.
- **Stored function**: mirip procedure, tapi mengembalikan **satu nilai** dan bisa dipakai langsung di dalam query.

Bab ini juga membahas `DELIMITER`, variabel, kontrol alur (`IF`, perulangan), dan penanganan error.

## View

**View** adalah query yang disimpan dengan nama, sering disebut "tabel virtual". Contohnya, query join panjang yang sering dipakai cukup ditulis sekali sebagai view. Setelah itu, cukup `SELECT * FROM nama_view`.

```sql
CREATE VIEW vw_rekap_penjualan AS
SELECT
    o.id           AS order_id,
    o.ordered_at   AS tanggal_order,
    u.name         AS nama,
    o.status       AS status_pembayaran,
    o.total_amount AS total_bayar
FROM orders o
JOIN users u ON u.id = o.user_id;

SELECT * FROM vw_rekap_penjualan WHERE status_pembayaran = 'PAID';
```

Perintah lain untuk mengelola view:

```sql
CREATE OR REPLACE VIEW vw_produk_ringkas AS      -- buat atau ganti definisi
SELECT p.id, p.name AS product_name, p.price, p.stock, c.name AS category_name
FROM products p
JOIN categories c ON c.id = p.category_id;

ALTER VIEW vw_produk_ringkas AS SELECT ...;       -- ganti definisi
DROP VIEW vw_produk_ringkas;
DROP VIEW IF EXISTS vw_produk_ringkas;
SHOW CREATE VIEW vw_produk_ringkas;
SHOW FULL TABLES WHERE Table_type = 'VIEW';
```

Yang perlu diketahui:

- View **tidak menyimpan data**. Setiap kali view dibaca, query di dalamnya dijalankan ulang, jadi datanya selalu terbaru.
- View **tidak membuat query lebih cepat**. Index tetap ada di tabel aslinya.
- Kegunaan view:
  - menyederhanakan query panjang yang sering dipakai,
  - memberi user akses ke sebagian kolom saja (`GRANT SELECT ON db.vw_x`),
  - menjaga kompatibilitas saat struktur tabel berubah (aplikasi tetap membaca view dengan nama dan kolom yang sama).

### Update lewat view (lanjutan)

View juga bisa dipakai untuk `UPDATE`/`INSERT`, dan perubahannya masuk ke tabel aslinya. Syaratnya, setiap baris view harus mewakili tepat satu baris tabel asli, jadi tidak boleh ada `GROUP BY`, `DISTINCT`, agregat, atau `UNION`.

- View dengan join juga bisa di-update, dengan batasan: satu perintah hanya boleh mengubah kolom dari satu tabel.
- Tambahkan `WITH CHECK OPTION` supaya update yang membuat baris "keluar" dari filter view ditolak. Contoh: view hanya berisi order `PAID`, lalu ada yang mengubah status lewat view menjadi `PENDING`. Dengan `WITH CHECK OPTION`, perubahan itu ditolak.

## `DELIMITER`

Masalahnya: isi procedure, function, dan trigger berisi banyak perintah, dan setiap perintah diakhiri `;`. Client `mysql` biasanya menganggap `;` sebagai "perintah selesai, jalankan". Jadi begitu bertemu `;` pertama di dalam procedure, client mengira `CREATE PROCEDURE`-nya sudah selesai, padahal belum.

Solusinya: ganti tanda akhir perintah (**delimiter**) sementara, misalnya menjadi `//`. Setelah procedure selesai dibuat, kembalikan lagi ke `;`.

```sql
DELIMITER //

CREATE PROCEDURE sp_contoh()
BEGIN
    SELECT 1;
    SELECT 2;
END //

DELIMITER ;
```

- Delimiter boleh apa saja (`//`, `$$`, `;;`), asal tidak muncul di dalam isi procedure.
- `DELIMITER` adalah perintah **client** (mysql CLI, Workbench), bukan perintah SQL server. Kalau procedure dibuat lewat kode aplikasi atau tool migration, `DELIMITER` tidak ditulis.
- Procedure yang isinya hanya satu perintah tidak butuh `BEGIN ... END` maupun `DELIMITER`.

## Stored procedure

Procedure dibuat sekali dengan `CREATE PROCEDURE`, lalu dijalankan kapan saja dengan `CALL`. Contoh: mencari produk berdasarkan nama kategori dan harga maksimal.

```sql
DELIMITER //

CREATE PROCEDURE sp_get_products_by_category_and_price(
    IN p_category_name VARCHAR(50),
    IN p_max_price     DECIMAL(12,2)
)
BEGIN
    SELECT p.id, p.name, p.price, p.stock
    FROM products p
    JOIN categories c ON c.id = p.category_id
    WHERE c.name = p_category_name AND p.price <= p_max_price;
END //

DELIMITER ;

CALL sp_get_products_by_category_and_price('Elektronik', 200000.00);
```

Nama parameter di sini diawali `p_` (singkatan parameter), supaya tidak tertukar dengan nama kolom.

### Parameter `IN`, `OUT`, `INOUT`

Parameter punya arah. Arah ini menentukan apakah nilai masuk ke procedure, keluar dari procedure, atau keduanya.

| Mode | Arah | Contoh |
| --- | --- | --- |
| `IN` (default) | dari pemanggil ke procedure | id user, filter |
| `OUT` | dari procedure ke pemanggil | hasil hitungan |
| `INOUT` | masuk, diubah, lalu dikembalikan | nilai yang diproses bertahap |

Contoh `OUT`: procedure menghitung jumlah order dan total belanja seorang user. Hasilnya ditaruh ke variabel `@total_order` dan `@total_nominal`, lalu dibaca dengan `SELECT`:

```sql
DELIMITER //
CREATE PROCEDURE sp_get_user_shopping_stats(
    IN  p_user_id      INT,
    OUT p_total_orders INT,
    OUT p_total_spent  DECIMAL(12,2)
)
BEGIN
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
    INTO p_total_orders, p_total_spent
    FROM orders
    WHERE user_id = p_user_id;
END //
DELIMITER ;

CALL sp_get_user_shopping_stats(2, @total_order, @total_nominal);
SELECT @total_order AS total_transaksi, @total_nominal AS total_pengeluaran;
```

Contoh `INOUT`: nilai `@harga` masuk, dipotong diskon, lalu nilai barunya dikembalikan ke variabel yang sama. Pemanggilan kedua memakai hasil pemanggilan pertama (100 → 80 → 40):

```sql
DELIMITER //
CREATE PROCEDURE sp_apply_discount_step(INOUT p_amount DECIMAL(12,2), IN p_rate DECIMAL(5,2))
BEGIN
    SET p_amount = p_amount - p_amount * p_rate / 100;
END //
DELIMITER ;

SET @harga = 100;
CALL sp_apply_discount_step(@harga, 20);   -- 80
CALL sp_apply_discount_step(@harga, 50);   -- 40
SELECT @harga;
```

### Variabel

Ada tiga jenis variabel. Bedanya ada di cara membuat dan berapa lama variabelnya berlaku.

| Jenis | Cara | Berlaku |
| --- | --- | --- |
| variabel lokal | `DECLARE v INT DEFAULT 0;` | di dalam `BEGIN ... END` saja. `DECLARE` harus di awal blok |
| variabel session (user variable) | `SET @v = 1;` / `SELECT ... INTO @v` | selama koneksi, tanpa `DECLARE` |
| variabel sistem | `@@autocommit`, `@@sql_mode` | pengaturan server/session |

Gampangnya: tanpa `@` = variabel lokal di dalam procedure. Satu `@` = variabel milik koneksi. Dua `@@` = pengaturan MySQL.

Mengisi variabel dari hasil query memakai `SELECT ... INTO`:

```sql
DECLARE current_stock INT;
SELECT stock INTO current_stock FROM products WHERE id = p_product_id;
SET current_stock = current_stock - 1;
```

**Jebakan:** `SELECT ... INTO` harus menghasilkan **tepat satu baris**.

- Nol baris: variabel tidak berubah, dan muncul warning *No data*.
- Lebih dari satu baris: error.

### Kontrol alur

Di dalam procedure, kita bisa memakai percabangan (`IF`, `CASE`) dan perulangan (`WHILE`, `REPEAT`, `LOOP`), mirip bahasa pemrograman biasa.

```sql
IF stok >= qty THEN
    ...
ELSEIF stok > 0 THEN
    ...
ELSE
    ...
END IF;

CASE p_status
    WHEN 'PAID' THEN ...;
    ELSE ...;
END CASE;

-- perulangan
WHILE i <= 10 DO
    SET i = i + 1;
END WHILE;

REPEAT
    SET i = i + 1;
UNTIL i > 10 END REPEAT;

my_loop: LOOP
    SET i = i + 1;
    IF i > 10 THEN LEAVE my_loop; END IF;   -- LEAVE = break, ITERATE = continue
END LOOP;
```

| Bentuk | Kapan berhenti |
| --- | --- |
| `WHILE ... DO` | cek syarat **sebelum** setiap putaran |
| `REPEAT ... UNTIL` | cek syarat **setelah** setiap putaran (minimal jalan sekali) |
| `LOOP` | tidak berhenti sendiri, harus keluar dengan `LEAVE` |

### Contoh lengkap: membuat order di dalam transaksi

Procedure ini menggabungkan semua yang dibahas di atas: variabel, transaksi, lock (`FOR UPDATE`), pengecekan stok, dan penanganan error.

```sql
DELIMITER //

CREATE PROCEDURE sp_create_new_order(
    IN p_user_id    INT,
    IN p_product_id INT,
    IN p_quantity   INT
)
BEGIN
    DECLARE v_stock INT;
    DECLARE v_price DECIMAL(12,2);
    DECLARE v_order_id INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;     -- batalkan semua perubahan
        RESIGNAL;     -- teruskan error ke pemanggil
    END;

    START TRANSACTION;

    SELECT stock, price INTO v_stock, v_price
    FROM products WHERE id = p_product_id
    FOR UPDATE;                                 -- kunci baris produk

    IF v_stock IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Produk tidak ditemukan';
    END IF;

    IF v_stock < p_quantity THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Stok barang tidak mencukupi';
    END IF;

    INSERT INTO orders (user_id, total_amount, status) VALUES (p_user_id, v_price * p_quantity, 'PENDING');
    SET v_order_id = LAST_INSERT_ID();

    INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
    VALUES (v_order_id, p_product_id, v_price, p_quantity);

    UPDATE products SET stock = stock - p_quantity WHERE id = p_product_id;

    COMMIT;
END //

DELIMITER ;
```

Alurnya:

1. Ambil stok dan harga produk, sekaligus **kunci** barisnya (`FOR UPDATE`) supaya tidak ada order lain yang mengubah stok di saat yang sama.
2. Kalau produk tidak ada atau stok kurang, lempar error dengan `SIGNAL`.
3. Buat order, simpan detailnya, lalu kurangi stok.
4. `COMMIT`.
5. Kalau ada error di langkah mana pun, handler di atas menjalankan `ROLLBACK` (batalkan semua) lalu `RESIGNAL` (teruskan error ke pemanggil).

Yang diperbaiki dibanding versi sederhana: harga diambil dari tabel (bukan angka tetap), stok dicek dan dikunci di **dalam** transaksi dengan `FOR UPDATE`, dan error apa pun membatalkan seluruh transaksi.

## Error: `SIGNAL`, handler, `RESIGNAL`

Bagian ini menjawab dua pertanyaan: bagaimana **melempar error sendiri**, dan bagaimana **menangkap error** yang terjadi di dalam procedure.

**`SIGNAL`** melempar error buatan sendiri, misalnya saat data tidak sesuai aturan bisnis:

```sql
-- lempar error sendiri. SQLSTATE '45000' = "unhandled user-defined exception"
SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Persentase perubahan harga tidak boleh 0';
```

**Handler** adalah kode yang otomatis dijalankan saat terjadi error atau kondisi tertentu. Ada dua jenis:

- `EXIT`: jalankan handler, lalu **keluar** dari blok `BEGIN ... END`.
- `CONTINUE`: jalankan handler, lalu **lanjut** ke perintah berikutnya.

```sql
-- EXIT: jalankan blok handler lalu keluar dari BEGIN...END
DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;

-- CONTINUE: jalankan handler lalu lanjut ke perintah berikutnya
DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;   -- dipakai bersama CURSOR

-- tangkap error tertentu
DECLARE EXIT HANDLER FOR 1062 BEGIN ... END;              -- duplicate entry
DECLARE EXIT HANDLER FOR SQLSTATE '23000' BEGIN ... END;  -- pelanggaran constraint
```

Kondisi yang bisa ditangkap:

| Kondisi | Menangkap |
| --- | --- |
| `SQLEXCEPTION` | semua error |
| `SQLWARNING` | semua warning |
| `NOT FOUND` | tidak ada baris (cursor habis, `SELECT INTO` kosong) |
| nomor error MySQL (`1062`) | error tertentu |
| `SQLSTATE 'xxxxx'` | kelompok error standar |

**Penting:** pakai `RESIGNAL` di dalam handler untuk meneruskan error asli ke pemanggil. Tanpa `RESIGNAL`, error "ditelan" (hilang diam-diam), dan aplikasi mengira procedure berhasil.

## Cursor (jarang dipakai)

**Cursor** dipakai untuk membaca hasil query **baris per baris** di dalam procedure, lalu memproses setiap baris satu per satu.

```sql
DECLARE done BOOLEAN DEFAULT FALSE;
DECLARE v_id INT;
DECLARE cur CURSOR FOR SELECT id FROM orders WHERE status = 'PENDING';
DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

OPEN cur;
read_loop: LOOP
    FETCH cur INTO v_id;
    IF done THEN LEAVE read_loop; END IF;
    -- proses v_id
END LOOP;
CLOSE cur;
```

Cara kerjanya:

1. `OPEN cur`: jalankan query-nya.
2. `FETCH cur INTO v_id`: ambil satu baris berikutnya.
3. Kalau baris sudah habis, handler `NOT FOUND` mengubah `done` menjadi `TRUE`, lalu loop berhenti dengan `LEAVE`.
4. `CLOSE cur`: tutup cursor.

Catatan:

- Urutan `DECLARE` wajib: variabel → cursor → handler.
- Biasanya satu `UPDATE ... WHERE` jauh lebih cepat daripada cursor. Jadi cursor hanya dipakai kalau setiap baris butuh logika yang berbeda.

## Stored function

Function mengembalikan **satu nilai** dan bisa dipakai langsung di dalam query, sama seperti fungsi bawaan `ROUND()` atau `UPPER()`.

Contoh: menghitung nominal bersih (amount dikurangi fee):

```sql
DELIMITER //

CREATE FUNCTION fn_net_amount(p_amount DECIMAL(15,2), p_fee DECIMAL(15,2))
RETURNS DECIMAL(15,2)
DETERMINISTIC
BEGIN
    RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);
END //

DELIMITER ;

SELECT id, amount, fee, fn_net_amount(amount, fee) AS net FROM payments;
```

Yang perlu diketahui:

- Parameter function selalu `IN` (tidak perlu ditulis).
- Kalau binary log aktif (default di MySQL 8) dan `log_bin_trust_function_creators` = 0, function wajib menyatakan sifatnya. Kalau tidak, muncul error 1418. Pilihannya:
  - `DETERMINISTIC`: input sama → output selalu sama,
  - `NO SQL`: tidak berisi perintah SQL,
  - `READS SQL DATA`: hanya membaca data, tidak mengubah.
- Function yang dipakai di `WHERE` atas kolom membuat index **tidak terpakai**, dan function-nya dijalankan untuk setiap baris.

### Procedure vs function

| | Procedure | Function |
| --- | --- | --- |
| Dipanggil dengan | `CALL sp_x(...)` | di dalam query: `SELECT fn_x(...)` |
| Hasil | result set, parameter `OUT` | satu nilai lewat `RETURN` |
| Boleh `START TRANSACTION`/`COMMIT` | ya | tidak |
| Cocok untuk | proses bisnis berlangkah banyak | perhitungan kecil yang dipakai ulang |

## Mengelola procedure dan function

```sql
SHOW PROCEDURE STATUS WHERE Db = DATABASE();
SHOW FUNCTION STATUS WHERE Db = DATABASE();
SHOW CREATE PROCEDURE sp_create_new_order;

DROP PROCEDURE IF EXISTS sp_create_new_order;
DROP FUNCTION IF EXISTS fn_net_amount;
```

Isi procedure **tidak bisa diubah** dengan `ALTER`. Untuk mengubahnya, `DROP PROCEDURE IF EXISTS` lalu `CREATE` lagi (MySQL 8 tidak punya `CREATE OR REPLACE PROCEDURE`).

## Logika di database atau di aplikasi?

| Di stored procedure | Di kode aplikasi |
| --- | --- |
| lebih sedikit bolak-balik jaringan | mudah dites, di-debug, dan di-review |
| logika dekat dengan data | ada di version control bersama kode lain |
| bisa dipakai banyak aplikasi berbeda | mudah pindah database |

Kebanyakan tim backend modern menaruh logika bisnis di aplikasi (dengan transaksi yang dibuka dari aplikasi), dan memakai procedure/trigger hanya untuk kasus khusus seperti audit atau batch job.
