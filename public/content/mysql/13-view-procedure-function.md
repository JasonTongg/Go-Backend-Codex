Bab ini membahas cara **menyimpan query dan logika di dalam database**, supaya tidak perlu ditulis ulang terus:

- **View**: query `SELECT` yang disimpan dengan nama, lalu bisa dipakai seperti tabel.
- **Stored procedure**: kumpulan perintah SQL yang disimpan dengan nama, lalu dijalankan dengan `CALL`. Mirip fungsi di bahasa pemrograman.
- **Stored function**: mirip procedure, tapi mengembalikan **satu nilai** dan bisa dipakai langsung di dalam query.

Bab ini juga membahas `DELIMITER`, variabel, kontrol alur (`IF`, perulangan), dan penanganan error.

## View

**View** adalah query yang disimpan dengan nama, sering disebut "tabel virtual". Contohnya, query join panjang yang sering dipakai cukup ditulis sekali sebagai view. Setelah itu, cukup `SELECT * FROM nama_view`.

```sql
-- simpan query join order + user sebagai view
CREATE VIEW vw_rekap_penjualan AS
SELECT
    o.id           AS order_id,
    o.ordered_at   AS tanggal_order,
    u.name         AS nama,
    o.status       AS status_pembayaran,
    o.total_amount AS total_bayar
FROM orders o
JOIN users u ON u.id = o.user_id;   -- pasangkan order dengan user pemiliknya

-- baca view seperti tabel: ambil order yang sudah dibayar
SELECT * FROM vw_rekap_penjualan WHERE status_pembayaran = 'PAID';
```

Perintah lain untuk mengelola view:

```sql
CREATE OR REPLACE VIEW vw_produk_ringkas AS      -- buat atau ganti definisi
SELECT p.id, p.name AS product_name, p.price, p.stock, c.name AS category_name
FROM products p
JOIN categories c ON c.id = p.category_id;

ALTER VIEW vw_produk_ringkas AS SELECT ...;       -- ganti definisi
DROP VIEW vw_produk_ringkas;   -- hapus view (error kalau view tidak ada)
DROP VIEW IF EXISTS vw_produk_ringkas;   -- hapus view, tanpa error kalau tidak ada
SHOW CREATE VIEW vw_produk_ringkas;   -- lihat query asli di balik view
SHOW FULL TABLES WHERE Table_type = 'VIEW';   -- tampilkan semua view di database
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

## View vs CTE (`WITH`)

Keduanya sama-sama **memberi nama pada sebuah query**, lalu nama itu dipakai seperti tabel. Bedanya ada di **berapa lama nama itu hidup**.

- **CTE** seperti coretan di kertas buram saat mengerjakan satu soal. Soalnya selesai, kertasnya dibuang.
- **View** seperti rumus yang ditempel di dinding. Siapa saja bisa memakainya kapan saja, sampai dicopot (`DROP VIEW`).

```sql
-- CTE: hanya ada selama query ini berjalan
WITH paid AS (
    SELECT * FROM orders WHERE status = 'PAID'   -- order yang sudah dibayar
)
SELECT COUNT(*) FROM paid;   -- query berikutnya sudah tidak kenal "paid"

-- View: disimpan di database, bisa dipakai query mana saja
CREATE VIEW vw_paid_orders AS
SELECT * FROM orders WHERE status = 'PAID';      -- order yang sudah dibayar

SELECT COUNT(*) FROM vw_paid_orders;             -- dipakai sekarang
SELECT * FROM vw_paid_orders WHERE user_id = 7;  -- besok, dari aplikasi lain, tetap bisa
```

| | CTE (`WITH`) | View |
| --- | --- | --- |
| Disimpan di database | tidak, hilang setelah query selesai | ya, sampai di-`DROP VIEW` |
| Bisa dipakai query lain | tidak, hanya di query tempat ia ditulis | ya, query mana saja, dari aplikasi mana saja |
| Menyimpan data | tidak | tidak, query aslinya dijalankan ulang setiap kali dibaca |
| Membuat query lebih cepat | tidak otomatis | tidak otomatis |
| Mengatur hak akses (`GRANT`) | tidak bisa | bisa, misalnya hanya memberi akses ke sebagian kolom |
| Di kode Go | ditulis di string query, ikut berubah bersama kode | dibuat sekali lewat migration, kode cukup `SELECT ... FROM vw_...` |

Kapan pakai yang mana:

- **CTE**: logikanya hanya dibutuhkan di satu query. Misalnya untuk memecah query panjang jadi langkah-langkah yang mudah dibaca.
- **View**: query yang sama dipakai berulang di banyak tempat (laporan, dashboard, aplikasi lain), atau ingin memberi user akses ke sebagian kolom saja.
- Keduanya bisa digabung: isi view boleh memakai CTE, dan CTE boleh membaca dari view.

## `DELIMITER`

Masalahnya: isi procedure, function, dan trigger berisi banyak perintah, dan setiap perintah diakhiri `;`. Client `mysql` biasanya menganggap `;` sebagai "perintah selesai, jalankan". Jadi begitu bertemu `;` pertama di dalam procedure, client mengira `CREATE PROCEDURE`-nya sudah selesai, padahal belum.

Solusinya: ganti tanda akhir perintah (**delimiter**) sementara, misalnya menjadi `//`. Setelah procedure selesai dibuat, kembalikan lagi ke `;`.

```sql
DELIMITER //   -- sementara, perintah diakhiri // (bukan ;)

CREATE PROCEDURE sp_contoh()   -- buat procedure contoh berisi dua SELECT
BEGIN
    SELECT 1;   -- ; di sini tidak lagi mengakhiri CREATE PROCEDURE
    SELECT 2;   -- perintah kedua di dalam procedure
END //   -- // menandai CREATE PROCEDURE selesai

DELIMITER ;   -- kembalikan tanda akhir perintah ke ;
```

- Delimiter boleh apa saja (`//`, `$$`, `;;`), asal tidak muncul di dalam isi procedure.
- `DELIMITER` adalah perintah **client** (mysql CLI, Workbench), bukan perintah SQL server. Kalau procedure dibuat lewat kode aplikasi atau tool migration, `DELIMITER` tidak ditulis.
- Procedure yang isinya hanya satu perintah tidak butuh `BEGIN ... END` maupun `DELIMITER`.

## Stored procedure

Procedure dibuat sekali dengan `CREATE PROCEDURE`, lalu dijalankan kapan saja dengan `CALL`. Contoh: mencari produk berdasarkan nama kategori dan harga maksimal.

```sql
DELIMITER //

-- buat procedure untuk mencari produk per kategori dan harga maksimal
CREATE PROCEDURE sp_get_products_by_category_and_price(
    IN p_category_name VARCHAR(50),   -- nama kategori yang dicari
    IN p_max_price     DECIMAL(12,2)   -- batas harga tertinggi
)
BEGIN
    -- ambil produk dari kategori itu yang harganya tidak lebih dari batas
    SELECT p.id, p.name, p.price, p.stock
    FROM products p
    JOIN categories c ON c.id = p.category_id   -- pasangkan produk dengan kategorinya
    WHERE c.name = p_category_name AND p.price <= p_max_price;
END //

DELIMITER ;

-- jalankan procedure: produk Elektronik dengan harga maks 200.000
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
-- buat procedure yang mengembalikan jumlah order dan total belanja user
CREATE PROCEDURE sp_get_user_shopping_stats(
    IN  p_user_id      INT,   -- user yang dihitung
    OUT p_total_orders INT,   -- hasil: jumlah order
    OUT p_total_spent  DECIMAL(12,2)   -- hasil: total belanja
)
BEGIN
    -- hitung jumlah order dan total belanja (0 kalau belum ada order)
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
    INTO p_total_orders, p_total_spent   -- taruh hasilnya ke parameter OUT
    FROM orders
    WHERE user_id = p_user_id;
END //
DELIMITER ;

-- jalankan untuk user id 2, hasilnya masuk ke dua variabel @
CALL sp_get_user_shopping_stats(2, @total_order, @total_nominal);
-- baca isi kedua variabel hasil
SELECT @total_order AS total_transaksi, @total_nominal AS total_pengeluaran;
```

Contoh `INOUT`: nilai `@harga` masuk, dipotong diskon, lalu nilai barunya dikembalikan ke variabel yang sama. Pemanggilan kedua memakai hasil pemanggilan pertama (100 → 80 → 40):

```sql
DELIMITER //
-- buat procedure yang memotong p_amount sebesar p_rate persen
CREATE PROCEDURE sp_apply_discount_step(INOUT p_amount DECIMAL(12,2), IN p_rate DECIMAL(5,2))
BEGIN
    SET p_amount = p_amount - p_amount * p_rate / 100;   -- kurangi nilai dengan diskonnya
END //
DELIMITER ;

SET @harga = 100;   -- nilai awal
CALL sp_apply_discount_step(@harga, 20);   -- potong 20%: @harga jadi 80
CALL sp_apply_discount_step(@harga, 50);   -- potong 50% lagi: @harga jadi 40
SELECT @harga;   -- lihat nilai akhir (40)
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
DECLARE current_stock INT;   -- buat variabel lokal untuk menampung stok
-- ambil stok produk ke dalam variabel
SELECT stock INTO current_stock FROM products WHERE id = p_product_id;
SET current_stock = current_stock - 1;   -- kurangi stok di variabel (tabel tidak berubah)
```

**Jebakan:** `SELECT ... INTO` harus menghasilkan **tepat satu baris**.

- Nol baris: variabel tidak berubah, dan muncul warning *No data*.
- Lebih dari satu baris: error.

### Kontrol alur

Di dalam procedure, kita bisa memakai percabangan (`IF`, `CASE`) dan perulangan (`WHILE`, `REPEAT`, `LOOP`), mirip bahasa pemrograman biasa.

```sql
IF stok >= qty THEN   -- stok cukup
    ...
ELSEIF stok > 0 THEN   -- stok ada tapi kurang
    ...
ELSE   -- stok habis
    ...
END IF;

CASE p_status   -- pilih aksi berdasarkan nilai p_status
    WHEN 'PAID' THEN ...;   -- kalau statusnya PAID
    ELSE ...;   -- untuk status lainnya
END CASE;

-- perulangan
WHILE i <= 10 DO   -- ulangi selama i masih <= 10
    SET i = i + 1;   -- naikkan i
END WHILE;

REPEAT   -- jalankan isi dulu, baru cek syarat
    SET i = i + 1;   -- naikkan i
UNTIL i > 10 END REPEAT;   -- berhenti kalau i sudah > 10

my_loop: LOOP   -- ulang terus sampai keluar dengan LEAVE
    SET i = i + 1;   -- naikkan i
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

-- buat procedure yang membuat order baru dan mengurangi stok
CREATE PROCEDURE sp_create_new_order(
    IN p_user_id    INT,   -- user yang memesan
    IN p_product_id INT,   -- produk yang dibeli
    IN p_quantity   INT   -- jumlah yang dibeli
)
BEGIN
    DECLARE v_stock INT;   -- stok produk saat ini
    DECLARE v_price DECIMAL(12,2);   -- harga produk
    DECLARE v_order_id INT;   -- id order yang baru dibuat

    DECLARE EXIT HANDLER FOR SQLEXCEPTION   -- kalau ada error: jalankan blok ini lalu keluar
    BEGIN
        ROLLBACK;     -- batalkan semua perubahan
        RESIGNAL;     -- teruskan error ke pemanggil
    END;

    START TRANSACTION;   -- mulai transaksi: berhasil semua atau batal semua

    -- ambil stok dan harga produk ke variabel
    SELECT stock, price INTO v_stock, v_price
    FROM products WHERE id = p_product_id
    FOR UPDATE;                                 -- kunci baris produk agar stok tidak diubah order lain

    IF v_stock IS NULL THEN   -- produk tidak ditemukan
        -- lempar error, handler akan membatalkan transaksi
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Produk tidak ditemukan';
    END IF;

    IF v_stock < p_quantity THEN   -- stok kurang dari jumlah pesanan
        -- lempar error stok kurang
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Stok barang tidak mencukupi';
    END IF;

    -- buat order baru, total = harga x jumlah
    INSERT INTO orders (user_id, total_amount, status) VALUES (p_user_id, v_price * p_quantity, 'PENDING');
    SET v_order_id = LAST_INSERT_ID();   -- simpan id order yang baru dibuat

    -- simpan detail order, termasuk harga saat beli
    INSERT INTO order_details (order_id, product_id, price_at_purchase, quantity)
    VALUES (v_order_id, p_product_id, v_price, p_quantity);

    -- kurangi stok sesuai jumlah yang dibeli
    UPDATE products SET stock = stock - p_quantity WHERE id = p_product_id;

    COMMIT;   -- simpan semua perubahan secara permanen
END //

DELIMITER ;
```

Alurnya:

1. Ambil stok dan harga produk, sekaligus **kunci** barisnya (`FOR UPDATE`) supaya tidak ada order lain yang mengubah stok di saat yang sama.
2. Kalau produk tidak ada atau stok kurang, lempar error dengan `SIGNAL`.
3. Buat order, simpan detailnya, lalu kurangi stok.
4. `COMMIT`.
5. Kalau ada error di langkah mana pun, handler di atas menjalankan `ROLLBACK` (batalkan semua) lalu `RESIGNAL` (teruskan error ke pemanggil).

```anim
{
  "title": "Alur procedure sp_create_new_order",
  "layout": "flow",
  "nodes": [
    {"id": "lock", "label": "ambil + kunci", "sub": "`FOR UPDATE`"},
    {"id": "check", "label": "cek stok", "sub": "ada? cukup?"},
    {"id": "write", "label": "buat order", "sub": "detail, kurangi stok"},
    {"id": "commit", "label": "COMMIT"},
    {"id": "handler", "label": "handler", "sub": "`ROLLBACK`, `RESIGNAL`"}
  ],
  "edges": [
    {"from": "lock", "to": "check"},
    {"from": "check", "to": "write"},
    {"from": "write", "to": "commit"},
    {"from": "check", "to": "handler", "label": "`SIGNAL`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["lock"], "text": "Ambil stok dan harga produk, sekaligus kunci barisnya dengan `FOR UPDATE`."},
    {"nodes": ["check"], "edges": ["lock>check"], "text": "Cek: produknya ada, dan stoknya cukup?"},
    {"nodes": ["write"], "edges": ["check>write"], "text": "Kalau lolos, buat order, simpan detailnya, lalu kurangi stok."},
    {"nodes": ["commit"], "edges": ["write>commit"], "token": {"edge": "write>commit", "label": "COMMIT"}, "text": "`COMMIT`: semua perubahan disimpan permanen."},
    {"nodes": ["check"], "edges": ["check>handler"], "token": {"edge": "check>handler", "label": "error"}, "text": "Kalau produk tidak ada atau stok kurang, `SIGNAL` melempar error."},
    {"nodes": ["handler"], "text": "Untuk error di langkah mana pun, handler menjalankan `ROLLBACK` lalu `RESIGNAL` ke pemanggil."}
  ]
}
```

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
DECLARE CONTINUE HANDLER FOR SQLWARNING SET has_warning = TRUE;  -- catat ada warning, lalu lanjut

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
DECLARE done BOOLEAN DEFAULT FALSE;   -- penanda: apakah baris sudah habis
DECLARE v_id INT;   -- menampung id dari setiap baris
-- cursor untuk membaca id order PENDING satu per satu
DECLARE cur CURSOR FOR SELECT id FROM orders WHERE status = 'PENDING';
DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;   -- baris habis: ubah done jadi TRUE

OPEN cur;   -- jalankan query cursor
read_loop: LOOP   -- ulangi untuk setiap baris
    FETCH cur INTO v_id;   -- ambil baris berikutnya ke v_id
    IF done THEN LEAVE read_loop; END IF;   -- keluar dari loop kalau baris sudah habis
    -- proses v_id
END LOOP;
CLOSE cur;   -- tutup cursor setelah selesai
```

Cara kerjanya:

1. `OPEN cur`: jalankan query-nya.
2. `FETCH cur INTO v_id`: ambil satu baris berikutnya.
3. Kalau baris sudah habis, handler `NOT FOUND` mengubah `done` menjadi `TRUE`, lalu loop berhenti dengan `LEAVE`.
4. `CLOSE cur`: tutup cursor.

```anim
{
  "title": "Cursor: membaca baris satu per satu",
  "layout": "flow",
  "nodes": [
    {"id": "open", "label": "`OPEN cur`"},
    {"id": "fetch", "label": "`FETCH cur`"},
    {"id": "proc", "label": "proses `v_id`"},
    {"id": "close", "label": "`CLOSE cur`"}
  ],
  "edges": [
    {"from": "open", "to": "fetch"},
    {"from": "fetch", "to": "proc"},
    {"from": "proc", "to": "fetch", "dashed": true},
    {"from": "fetch", "to": "close", "label": "habis: `LEAVE`"}
  ],
  "steps": [
    {"nodes": ["open"], "text": "`OPEN cur`: jalankan query-nya."},
    {"nodes": ["fetch"], "edges": ["open>fetch"], "text": "`FETCH cur INTO v_id`: ambil satu baris berikutnya."},
    {"nodes": ["proc"], "edges": ["fetch>proc"], "token": {"edge": "fetch>proc", "label": "v_id"}, "text": "Proses `v_id` di dalam loop."},
    {"nodes": ["fetch"], "edges": ["proc>fetch"], "token": {"edge": "proc>fetch", "label": "berikutnya"}, "text": "Kembali ke `FETCH` untuk baris berikutnya; ulangi untuk setiap baris."},
    {"nodes": ["fetch"], "text": "Kalau baris sudah habis, handler `NOT FOUND` mengubah `done` menjadi `TRUE`."},
    {"nodes": ["close"], "edges": ["fetch>close"], "token": {"edge": "fetch>close", "label": "done"}, "text": "Loop berhenti dengan `LEAVE`, lalu `CLOSE cur` menutup cursor."}
  ]
}
```

Catatan:

- Urutan `DECLARE` wajib: variabel → cursor → handler.
- Biasanya satu `UPDATE ... WHERE` jauh lebih cepat daripada cursor. Jadi cursor hanya dipakai kalau setiap baris butuh logika yang berbeda.

## Stored function

Function mengembalikan **satu nilai** dan bisa dipakai langsung di dalam query, sama seperti fungsi bawaan `ROUND()` atau `UPPER()`.

Contoh: menghitung nominal bersih (amount dikurangi fee):

```sql
DELIMITER //

-- buat function yang menghitung amount dikurangi fee
CREATE FUNCTION fn_net_amount(p_amount DECIMAL(15,2), p_fee DECIMAL(15,2))
RETURNS DECIMAL(15,2)   -- tipe nilai yang dikembalikan
DETERMINISTIC   -- input sama selalu menghasilkan output sama
BEGIN
    RETURN COALESCE(p_amount, 0) - COALESCE(p_fee, 0);   -- kembalikan amount - fee, NULL dianggap 0
END //

DELIMITER ;

-- pakai function langsung di query untuk setiap payment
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

Perintah berikut dipakai untuk melihat, membaca isi, dan menghapus procedure atau function:

```sql
SHOW PROCEDURE STATUS WHERE Db = DATABASE();   -- daftar procedure di database aktif
SHOW FUNCTION STATUS WHERE Db = DATABASE();   -- daftar function di database aktif
SHOW CREATE PROCEDURE sp_create_new_order;   -- lihat kode lengkap procedure

DROP PROCEDURE IF EXISTS sp_create_new_order;   -- hapus procedure kalau ada
DROP FUNCTION IF EXISTS fn_net_amount;   -- hapus function kalau ada
```

Isi procedure **tidak bisa diubah** dengan `ALTER`. Untuk mengubahnya, `DROP PROCEDURE IF EXISTS` lalu `CREATE` lagi (MySQL 8 tidak punya `CREATE OR REPLACE PROCEDURE`).

## Logika di database atau di aplikasi?

| Di stored procedure | Di kode aplikasi |
| --- | --- |
| lebih sedikit bolak-balik jaringan | mudah dites, di-debug, dan di-review |
| logika dekat dengan data | ada di version control bersama kode lain |
| bisa dipakai banyak aplikasi berbeda | mudah pindah database |

Kebanyakan tim backend modern menaruh logika bisnis di aplikasi (dengan transaksi yang dibuka dari aplikasi), dan memakai procedure/trigger hanya untuk kasus khusus seperti audit atau batch job.
