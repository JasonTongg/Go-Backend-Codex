Halaman ini berisi kebiasaan kecil yang menghindari masalah besar. Tidak ada soal di sini, hanya aturan singkat yang sebaiknya selalu dipakai. Banyak di antaranya sudah dibahas lebih panjang di trik sebelumnya.

## Umum

Berlaku untuk MySQL dan PostgreSQL.

- Selalu tulis daftar kolom di `INSERT` dan di `SELECT` aplikasi (jangan `SELECT *`), supaya kode tidak rusak saat kolom ditambah.
- Uang pakai `DECIMAL` (di PostgreSQL biasa ditulis `NUMERIC`, artinya sama), bukan `FLOAT`. `FLOAT` bisa membuat angka sedikit meleset.
- Simpan harga dan nama produk saat transaksi (`price_at_purchase`), jangan dihitung ulang dari tabel produk. Harga produk bisa berubah, tapi harga di transaksi lama harus tetap.
- Ubah saldo dan stok dengan `SET balance = balance - 500` plus syarat di `WHERE`, bukan dengan angka yang dihitung di aplikasi (trik 25).
- Pakai upsert, bukan "cek dulu ada atau tidak, lalu insert" (trik 27).
- Jalankan `SELECT` dengan `WHERE` yang sama sebelum `UPDATE`/`DELETE`, dan pakai transaksi supaya bisa dibatalkan (trik 29).
- Data yang tidak boleh kembar (email, nama kategori) dijaga dengan `UNIQUE` di database, bukan hanya dicek di aplikasi (trik 28).
- `ORDER BY` di pagination harus unik. Tambahkan `id` sebagai penentu terakhir, supaya baris yang nilainya sama tidak muncul dua kali atau hilang di antara halaman (trik 23).
- Kurung kondisi `OR`: `WHERE (a OR b) AND c`. Tanpa kurung, `AND` dikerjakan lebih dulu, jadi `a OR b AND c` berarti `a OR (b AND c)`.
- Nama tabel dan kolom pakai huruf kecil `snake_case` (misalnya `order_details`).
- Teks (string) selalu pakai tanda kutip tunggal: `'Makanan'` (trik 16).
- Beri nama constraint dan index sendiri (`fk_orders_users`, `idx_orders_status`), supaya mudah di-drop dan mudah dibaca di pesan error.
- Masukkan nilai dari user lewat parameter (`?` di MySQL, `$1` di PostgreSQL), jangan disambung ke string query. Menyambung string membuka celah SQL injection.
- Jangan biarkan transaksi terbuka lama. Selama transaksi belum selesai, baris yang dikunci tetap terkunci, dan request lain harus menunggu.

## Khusus MySQL

- Di Linux, nama tabel MySQL membedakan huruf besar dan kecil (`Orders` dan `orders` dianggap tabel berbeda). Pakai huruf kecil semua supaya aman di semua sistem operasi.
- Pakai charset `utf8mb4`, bukan `utf8`. `utf8` di MySQL hanya menyimpan sampai 3 byte per karakter, jadi emoji tidak bisa disimpan. MySQL 8 sudah memakai `utf8mb4` sebagai default.
- MySQL menerima tanda kutip ganda sebagai string (`"Makanan"`), tapi tetap pakai kutip tunggal. Di PostgreSQL, kutip ganda berarti nama kolom, jadi kebiasaan kutip ganda akan error di sana.
- Tidak ada `RETURNING`. Ambil id baru dengan `LAST_INSERT_ID()` di koneksi yang sama (trik 26).
- Perubahan struktur tabel (DDL, misalnya `ALTER TABLE`) langsung di-commit dan tidak bisa di-rollback (trik 29).
- Hindari `INSERT IGNORE`. Selain melewati duplikat, ia juga mengubah error lain menjadi warning. Pakai `ON DUPLICATE KEY UPDATE` (trik 27).
- `UPDATE`/`DELETE` dengan subquery ke tabel yang sama ditolak (error 1093). Pakai `JOIN` (trik 28).
- Sebelum menjalankan migration di production, set `SET SESSION lock_wait_timeout = 5;`. Default-nya sangat lama (satu tahun), dan selama `ALTER TABLE` menunggu kunci, query lain ke tabel itu ikut tertahan.
- Saat menambah index di tabel besar, tulis `ALTER TABLE orders ADD INDEX idx_orders_status (status), ALGORITHM=INPLACE, LOCK=NONE;`. Dengan `LOCK=NONE`, tabel tetap bisa ditulis selama index dibuat, dan MySQL langsung menolak perintahnya kalau ternyata harus mengunci tabel.

## Khusus PostgreSQL

- Nama tanpa tanda kutip diubah PostgreSQL menjadi huruf kecil. Tabel yang dibuat dengan `"OrderDetails"` harus selalu ditulis dengan kutip ganda, jadi lebih baik pakai `order_details` tanpa kutip.
- Tanda kutip ganda berarti nama kolom atau tabel, bukan string (trik 16).
- Waktu kejadian pakai `TIMESTAMPTZ` (timestamp dengan zona waktu).
- Pakai `GENERATED ... AS IDENTITY` untuk id baru, dan `RETURNING` untuk mengambilnya (trik 26).
- Buat index untuk setiap foreign key. PostgreSQL tidak membuatnya otomatis, berbeda dengan InnoDB di MySQL (trik 22).
- Di production, buat index dengan `CREATE INDEX CONCURRENTLY` (tidak memblokir tulis ke tabel). Perintah ini tidak bisa dijalankan di dalam transaksi.
- Set `lock_timeout` sebelum menjalankan migration di production, misalnya `SET lock_timeout = '5s';`, supaya migration menyerah daripada menahan query lain terlalu lama.
- Jangan biarkan transaksi terbuka lama (`idle in transaction`: transaksi sudah dibuka tapi tidak melakukan apa-apa).
- Satu error di dalam transaksi membuat seluruh transaksi rusak sampai `ROLLBACK`. Pakai `ON CONFLICT` untuk duplikat (trik 27).
- Perubahan struktur tabel (DDL) ikut transaksi, jadi bisa dicoba dulu lalu di-rollback (trik 29).

## GORM

- Selalu cek `.Error`. GORM tidak mengembalikan error sebagai nilai kedua, errornya ada di field `Error` hasil query. Untuk update dan delete bersyarat, cek juga `RowsAffected` (trik 25).
- `Update`, `Updates`, dan `Delete` tanpa `Where` (dan tanpa primary key di model) ditolak dengan `gorm.ErrMissingWhereClause`, jadi tabel tidak terhapus atau terubah semua karena lupa syarat. Kalau memang mau mengubah semua baris, tulis jelas `db.Session(&gorm.Session{AllowGlobalUpdate: true})`.
- `Where` dengan struct mengabaikan field bernilai nol. `db.Where(&Order{UserID: 3, TotalAmount: 0}).Find(&orders)` menjadi `WHERE "orders"."user_id" = 3` saja. Untuk mencari nilai `0` atau `""`, pakai map (`db.Where(map[string]any{"user_id": 3, "total_amount": 0})`) atau string (`Where("total_amount = ?", 0)`).
- `Updates` dengan struct juga melewati field bernilai nol. `db.Model(&Merchant{ID: 1}).Updates(Merchant{Balance: 0})` tidak mengirim `UPDATE` sama sekali. Pakai `Updates(map[string]any{"balance": 0})` atau `Select("balance").Updates(Merchant{Balance: 0})`.
- `Save` menulis semua kolom, termasuk yang bernilai nol. `db.Save(&Merchant{ID: 1, Name: "Toko Andi"})` menjadi `UPDATE "merchants" SET "name"='Toko Andi',"balance"=0 WHERE "id" = 1`, jadi saldo ikut menjadi 0. Kalau primary key-nya nol, `Save` menjadi `INSERT`. Untuk mengubah sebagian kolom, pakai `Update` atau `Updates`.
- Ambil kolom yang dibutuhkan saja: `db.Select("id", "name").Find(&merchants)` menjadi `SELECT "id","name" FROM "merchants"`.
- `First` menambahkan `ORDER BY` primary key dan `LIMIT 1`, sedangkan `Take` hanya `LIMIT 1`. Keduanya mengembalikan `gorm.ErrRecordNotFound` kalau tidak ada baris, cek dengan `errors.Is(err, gorm.ErrRecordNotFound)`. `Find` ke slice tidak pernah mengembalikan error itu, jadi cek `len(...) == 0`.
- Masukkan nilai lewat `?` (`Where("email = ?", email)`), jangan disambung ke string. Untuk PostgreSQL, GORM mengubahnya menjadi `$1`, `$2`, dan seterusnya.
- Hitungan yang memakai nilai kolom ditulis dengan `gorm.Expr` (`gorm.Expr("stock - ?", qty)`), supaya dihitung di database (trik 25).
- Di dalam `db.Transaction(func(tx *gorm.DB) error { ... })`, semua query harus memakai `tx`. Kalau fungsinya mengembalikan error, GORM menjalankan `ROLLBACK`. Kalau `nil`, GORM menjalankan `COMMIT`.
- Untuk melihat SQL yang dibuat GORM: `db.Debug()` menulis SQL satu query ke log, dan `db.ToSQL(func(tx *gorm.DB) *gorm.DB { ... })` mengembalikan SQL-nya sebagai string tanpa menjalankannya.
