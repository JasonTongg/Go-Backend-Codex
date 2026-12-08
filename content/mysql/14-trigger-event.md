Bab ini membahas kode yang berjalan **sendiri**, tanpa dipanggil:

- **Trigger**: kode yang otomatis jalan saat ada baris yang di-insert, di-update, atau di-delete di sebuah tabel. Contoh: setiap kali harga produk berubah, catat harga lama dan baru ke tabel log.
- **Event**: kode yang otomatis jalan **sesuai jadwal**. Contoh: setiap jam 2 pagi, hapus data tes yang sudah lama.

## Membuat trigger

Contoh: setiap kali harga produk diubah, simpan harga lama dan harga baru ke tabel `price_logs`.

```sql
DELIMITER //

CREATE TRIGGER trg_log_perubahan_harga
BEFORE UPDATE ON products
FOR EACH ROW
BEGIN
    IF NEW.price <> OLD.price THEN
        INSERT INTO price_logs (product_id, old_price, new_price)
        VALUES (NEW.id, OLD.price, NEW.price);
    END IF;
END //

DELIMITER ;
```

Bagian-bagiannya:

| Bagian | Pilihan |
| --- | --- |
| waktu | `BEFORE` (sebelum baris disimpan) atau `AFTER` (sesudah) |
| kejadian | `INSERT`, `UPDATE`, `DELETE` |
| tabel | tabel yang dipantau |
| `FOR EACH ROW` | wajib di MySQL: trigger berjalan **sekali per baris** yang terkena |

Jadi contoh di atas dibaca: "**sebelum** setiap baris di tabel `products` di-**update**, jalankan kode ini".

**Perhatikan:** trigger jalan sekali **per baris**. `UPDATE products SET price = price * 1.1` yang mengenai 1.000 baris akan menjalankan trigger 1.000 kali.

## `NEW` dan `OLD`

Di dalam trigger, ada dua "baris" khusus untuk melihat data:

- **`OLD`**: isi baris **sebelum** perubahan.
- **`NEW`**: isi baris **sesudah** perubahan.

Misalnya harga diubah dari 10000 menjadi 12000, maka `OLD.price` = 10000 dan `NEW.price` = 12000.

| Kejadian | `OLD` | `NEW` |
| --- | --- | --- |
| `INSERT` | tidak ada | baris yang akan/baru dimasukkan |
| `UPDATE` | nilai sebelum diubah | nilai sesudah diubah |
| `DELETE` | baris yang dihapus | tidak ada |

- Di trigger `BEFORE`, `NEW.kolom` boleh **diubah**, misalnya `SET NEW.price = ROUND(NEW.price, 2);`. Nilai yang diubah inilah yang nanti disimpan. Di `AFTER`, `NEW` hanya bisa dibaca, karena barisnya sudah tersimpan.
- Untuk mengecek apakah nilai berubah, pakai `<>` atau `!=`.
- **Jebakan NULL:** untuk kolom yang bisa NULL, pakai `NOT (NEW.x <=> OLD.x)`. Alasannya, `NULL <> 'a'` hasilnya NULL (bukan TRUE), jadi perubahan dari atau ke NULL dianggap "tidak berubah". Operator `<=>` membandingkan dengan aman walaupun ada NULL.

## Pola-pola trigger

Tiga pemakaian trigger yang paling umum.

### 1. Audit log (`AFTER UPDATE`)

**Audit log** adalah catatan riwayat perubahan: siapa/apa berubah, dari apa ke apa, kapan. Contoh: setiap kali status payment berubah, catat status lama dan baru.

```sql
CREATE TABLE payment_status_audit (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    payment_id BIGINT UNSIGNED NOT NULL,
    old_status VARCHAR(20) NOT NULL,
    new_status VARCHAR(20) NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_audit_payment_id (payment_id)
);

DELIMITER //
CREATE TRIGGER trg_payment_status_audit
AFTER UPDATE ON payments
FOR EACH ROW
BEGIN
    IF OLD.status <> NEW.status THEN
        INSERT INTO payment_status_audit (payment_id, old_status, new_status)
        VALUES (NEW.id, OLD.status, NEW.status);
    END IF;
END //
DELIMITER ;
```

Dipakai `AFTER` karena kita hanya mencatat setelah perubahan benar-benar terjadi.

### 2. Validasi aturan bisnis (`BEFORE` + `SIGNAL`)

Trigger `BEFORE` bisa **menolak** perubahan dengan melempar error lewat `SIGNAL`. Kalau error dilempar, insert/update/delete-nya batal.

```sql
DELIMITER //
CREATE TRIGGER trg_check_product_price
BEFORE INSERT ON products
FOR EACH ROW
BEGIN
    IF NEW.price <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Harga produk harus lebih dari 0';
    END IF;
END //

-- status final tidak boleh diubah lagi
CREATE TRIGGER trg_before_payment_status_update
BEFORE UPDATE ON payments
FOR EACH ROW
BEGIN
    IF OLD.status IN ('success', 'failed') AND OLD.status <> NEW.status THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Cannot modify status of a terminal payment';
    END IF;
END //

-- user yang punya transaksi tidak boleh dihapus
CREATE TRIGGER trg_prevent_user_delete
BEFORE DELETE ON users
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM orders WHERE user_id = OLD.id) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'User tidak bisa dihapus karena memiliki riwayat transaksi';
    END IF;
END //
DELIMITER ;
```

Tiga contoh di atas:

- Harga produk harus lebih dari 0.
- Payment yang statusnya sudah final (`success` atau `failed`) tidak boleh diubah lagi.
- User yang punya riwayat order tidak boleh dihapus.

**Tapi cek dulu, mungkin tidak perlu trigger:**

- Untuk aturan sederhana seperti "harga > 0", `CHECK (price > 0)` lebih ringan daripada trigger.
- Untuk "user dengan order tidak boleh dihapus", foreign key `ON DELETE RESTRICT` sudah menjamin hal yang sama.
- Trigger berguna kalau aturannya butuh nilai lama (`OLD`) atau data dari tabel lain, seperti contoh status final.

### 3. Menjaga data turunan (stok)

**Data turunan** adalah data yang nilainya bergantung pada data lain. Contoh: stok produk berkurang setiap ada item order baru, dan bertambah lagi kalau item order dihapus.

```sql
DELIMITER //
CREATE TRIGGER trg_reduce_stock_after_order
AFTER INSERT ON order_details
FOR EACH ROW
BEGIN
    UPDATE products SET stock = stock - NEW.quantity WHERE id = NEW.product_id;
END //

CREATE TRIGGER trg_restore_stock_after_delete
AFTER DELETE ON order_details
FOR EACH ROW
BEGIN
    UPDATE products SET stock = stock + OLD.quantity WHERE id = OLD.product_id;
END //
DELIMITER ;
```

**Hati-hati:** kalau procedure atau kode aplikasi **juga** mengurangi stok, stok akan terpotong dua kali. Pilih satu tempat saja untuk logika ini.

## Trigger dan transaksi

- Trigger berjalan di dalam **transaksi yang sama** dengan perintah yang memicunya. Kalau transaksi di-rollback, perubahan dari trigger ikut di-rollback.
- Kalau trigger gagal (error atau `SIGNAL`), perintah pemicunya juga gagal. Error di trigger `AFTER` juga membatalkan perubahan baris tersebut.
- Trigger tidak boleh memakai `START TRANSACTION`, `COMMIT`, atau `ROLLBACK`.
- Trigger tidak boleh mengubah tabel yang sama dengan yang memicunya (misalnya `UPDATE products` di dalam trigger milik `products`). Untuk mengubah baris itu sendiri, pakai `SET NEW.kolom = ...` di trigger `BEFORE`.

## Mengelola trigger

```sql
SHOW TRIGGERS;
SHOW TRIGGERS LIKE 'products';
SHOW CREATE TRIGGER trg_log_perubahan_harga;
DROP TRIGGER IF EXISTS trg_log_perubahan_harga;
```

- Trigger tidak bisa di-`ALTER`. Untuk mengubah, drop lalu buat ulang.
- Satu tabel boleh punya beberapa trigger untuk waktu dan kejadian yang sama (misalnya dua trigger `BEFORE UPDATE`). Urutan jalannya diatur dengan `FOLLOWS` / `PRECEDES`.

## Kelebihan dan kekurangan trigger

| Kelebihan | Kekurangan |
| --- | --- |
| tidak bisa dilewati: semua aplikasi dan query manual ikut kena | "tersembunyi": developer yang membaca kode aplikasi tidak tahu ada efek samping |
| cocok untuk audit log | memperlambat setiap insert/update/delete |
| | sulit dites dan di-debug |
| | logika tersebar di dua tempat |

**Gampangnya:** trigger bagus untuk audit log. Untuk logika bisnis lain, biasanya lebih jelas kalau ditaruh di kode aplikasi.

## Event: tugas terjadwal

**Event** adalah tugas yang dijalankan MySQL sendiri sesuai jadwal. Yang menjalankannya adalah **event scheduler** di dalam MySQL, mirip cron di Linux (alarm yang menjalankan perintah pada jam tertentu).

Pertama, pastikan event scheduler menyala:

```sql
SHOW VARIABLES LIKE 'event_scheduler';
SET GLOBAL event_scheduler = ON;   -- default MySQL 8 sudah ON; perintah ini untuk menyalakan kalau dimatikan (butuh hak admin)
```

Ada dua jenis jadwal:

- **Berulang** (`EVERY`): misalnya setiap hari jam 02:00.
- **Sekali jalan** (`AT`): pada waktu tertentu saja.

```sql
DELIMITER //

-- berulang: setiap hari jam 02:00
CREATE EVENT ev_cleanup_test_payments
ON SCHEDULE EVERY 1 DAY
STARTS '2026-03-01 02:00:00'
DO
BEGIN
    DELETE FROM payments
    WHERE reference LIKE 'TEST-%'
      AND created_at < NOW() - INTERVAL 7 DAY
    LIMIT 10000;
END //

DELIMITER ;

-- sekali jalan
CREATE EVENT ev_expire_promo
ON SCHEDULE AT '2026-04-01 00:00:00'
DO UPDATE promos SET active = FALSE WHERE code = 'RAMADAN';
```

Contoh pertama menghapus payment tes (referensi diawali `TEST-`) yang umurnya lebih dari 7 hari, maksimal 10.000 baris setiap kali jalan. Contoh kedua mematikan promo tepat pada 1 April 2026.

Mengelola event:

```sql
SHOW EVENTS;
ALTER EVENT ev_cleanup_test_payments DISABLE;
ALTER EVENT ev_cleanup_test_payments ENABLE;
DROP EVENT IF EXISTS ev_cleanup_test_payments;
```

Event sekali jalan otomatis terhapus setelah dijalankan, kecuali ditulis `ON COMPLETION PRESERVE`.

### Pengaman untuk cleanup di production

Event yang menghapus data otomatis itu berbahaya kalau salah tulis, karena berjalan sendiri tanpa ada yang mengawasi. Beberapa pengaman:

- Buat kondisi `WHERE` sangat spesifik (prefix referensi, umur data), dan tes dulu dengan `SELECT COUNT(*)` untuk melihat berapa baris yang akan terhapus.
- Hapus bertahap dengan `LIMIT`, supaya tidak mengunci tabel terlalu lama dan tidak membuat replikasi (salinan database di server lain) tertinggal.
- Pastikan kolom di `WHERE` punya index.
- Catat hasilnya ke tabel log, supaya tahu kapan event jalan dan berapa baris yang terhapus.
- Pertimbangkan scheduler di aplikasi (cron, worker). Biasanya lebih mudah dipantau dan diberi alert kalau gagal.
