MySQL punya banyak **fungsi bawaan**, yaitu fungsi yang sudah tersedia dan tinggal dipakai di query. Ada yang untuk mengolah teks, angka, dan tanggal. Ada juga fungsi untuk memilih nilai berdasarkan kondisi ("kalau begini hasilnya ini, kalau tidak hasilnya itu"), seperti `CASE`, `IF`, dan `COALESCE`.

Fungsi dijalankan **per baris**. Contohnya `UPPER(name)` di `SELECT` akan mengubah nama di setiap baris menjadi huruf besar.

## Fungsi string

Fungsi string mengolah teks: menggabungkan, memotong, mengganti, dan mengukur panjangnya.

| Fungsi | Contoh | Hasil |
| --- | --- | --- |
| `CONCAT(a, b, ...)` | `CONCAT('Customer #', 1, ': ', 'Alice')` | `Customer #1: Alice` |
| `CONCAT_WS(sep, a, b)` | `CONCAT_WS(' ', 'Joko', NULL, 'Morro')` | `Joko Morro` (melewati `NULL`) |
| `UPPER(s)` / `LOWER(s)` | `UPPER('tech')` | `TECH` |
| `LENGTH(s)` | `LENGTH('é')` | `2` (**byte**) |
| `CHAR_LENGTH(s)` | `CHAR_LENGTH('é')` | `1` (**karakter**) |
| `TRIM(s)`, `LTRIM`, `RTRIM` | `TRIM('  08 ')` | `08` |
| `SUBSTRING(s, pos, len)` | `SUBSTRING('alice@x.com', 1, 5)` | `alice` (posisi mulai dari 1, bukan 0) |
| `LEFT(s, n)` / `RIGHT(s, n)` | `RIGHT('4111222233334444', 4)` | `4444` |
| `SUBSTRING_INDEX(s, delim, n)` | `SUBSTRING_INDEX('alice@x.com', '@', -1)` | `x.com` |
| `REPLACE(s, from, to)` | `REPLACE('08-123', '-', '')` | `08123` |
| `LOCATE(sub, s)` | `LOCATE('@', 'a@b.com')` | `2` |
| `LPAD(s, n, pad)` | `LPAD(7, 4, '0')` | `0007` |
| `GROUP_CONCAT(...)` | lihat bab 6 | gabung banyak baris jadi satu string |

Penjelasan singkat beberapa yang sering membingungkan:

- `CONCAT_WS`: WS = "with separator". Argumen pertama adalah pemisah yang diselipkan di antara nilai lainnya.
- `SUBSTRING_INDEX(s, '@', -1)`: potong teks di tanda `@`. Angka positif mengambil bagian **sebelum** tanda itu, angka negatif mengambil bagian **sesudahnya**.
- `LPAD(7, 4, '0')`: tambahkan `'0'` di kiri sampai panjangnya 4.

**Jebakan dan tips:**

- `CONCAT` menghasilkan `NULL` kalau salah satu argumennya `NULL`. Contohnya `CONCAT('Halo ', NULL)` hasilnya `NULL`, bukan `'Halo '`. Pakai `CONCAT_WS`, atau bungkus nilainya dengan `COALESCE`.
- `LENGTH` menghitung **byte**, `CHAR_LENGTH` menghitung **huruf**. Huruf seperti `é` atau emoji memakai lebih dari 1 byte. Untuk mengecek panjang input dari user (yang bisa berisi huruf non-Latin atau emoji), pakai `CHAR_LENGTH`, bukan `LENGTH`.

Dua contoh pemakaian fungsi string di query sungguhan:

```sql
-- ambil domain email
SELECT email, SUBSTRING_INDEX(email, '@', -1) AS domain FROM customers;

-- samarkan nomor HP: 0811****1111
SELECT CONCAT(LEFT(phone, 4), '****', RIGHT(phone, 4)) FROM customers;
```

Contoh fungsi string lain dari tabel di atas:

```sql
-- gabung dengan pemisah spasi, NULL dilewati: 'Joko Morro'
SELECT CONCAT_WS(' ', 'Joko', NULL, 'Morro');

-- samakan huruf: email jadi huruf kecil, nama produk huruf besar
SELECT LOWER(email) FROM customers;
SELECT UPPER(name) FROM products;

-- panjang dalam byte vs dalam huruf: 2 dan 1
SELECT LENGTH('é'), CHAR_LENGTH('é');

-- buang spasi kiri+kanan, kiri saja, kanan saja: '08', '08 ', '  08'
SELECT TRIM('  08 '), LTRIM('  08 '), RTRIM('  08 ');

-- buang tanda strip di nomor HP: '08123'
SELECT REPLACE('08-123', '-', '');

-- posisi '@' di email (0 kalau tidak ada)
SELECT email, LOCATE('@', email) FROM customers;

-- nomor urut 4 digit: '0007'
SELECT LPAD(7, 4, '0');

-- semua nama produk dalam satu teks (dibahas di bab 6)
SELECT GROUP_CONCAT(name SEPARATOR ', ') FROM products;
```

## Fungsi angka

Fungsi angka dipakai untuk membulatkan, memotong desimal, sisa bagi, dan sejenisnya.

| Fungsi | Contoh | Hasil |
| --- | --- | --- |
| `ROUND(x, d)` | `ROUND(12.345, 2)` | `12.35` |
| `FLOOR(x)` / `CEIL(x)` | `CEIL(4.1)` | `5` |
| `TRUNCATE(x, d)` | `TRUNCATE(12.349, 2)` | `12.34` (dipotong, tanpa pembulatan) |
| `ABS(x)` | `ABS(-5)` | `5` |
| `a DIV b` | `17000 DIV 1000` | `17` |
| `a MOD b` / `a % b` | `10 MOD 3` | `1` |
| `GREATEST(...)` / `LEAST(...)` | `GREATEST(0, balance - 100)` | nilai terbesar dari daftar |
| `RAND()` | `RAND()` | angka acak 0–1 |

- `FLOOR` selalu membulatkan ke **bawah**, `CEIL` selalu ke **atas**, `ROUND` ke yang terdekat.
- `GREATEST(0, balance - 100)` berguna supaya hasilnya tidak pernah di bawah 0.
- `CEIL(total / ukuran)` adalah rumus jumlah halaman untuk pagination. Contohnya 95 data dengan 10 per halaman: `CEIL(95 / 10)` = `CEIL(9.5)` = 10 halaman.

Contoh pemakaian fungsi angka di atas:

```sql
SELECT ROUND(12.345, 2);       -- bulat ke terdekat: 12.35
SELECT FLOOR(4.1), CEIL(4.1);  -- ke bawah 4, ke atas 5
SELECT TRUNCATE(12.349, 2);    -- dipotong tanpa pembulatan: 12.34

-- selisih harga dari 15000, selalu positif
SELECT name, ABS(price - 15000) FROM products;

-- harga dalam ribuan dan sisanya: 17500 → 17 dan 500
SELECT price DIV 1000 AS price_k, price MOD 1000 AS remainder FROM products;
SELECT 10 % 3;                 -- sama dengan 10 MOD 3: 1

-- saldo setelah dipotong 100, tidak pernah di bawah 0
SELECT GREATEST(0, balance - 100) FROM users;
-- jumlah yang boleh dibeli: sebanyak stok, tapi maksimal 10
SELECT LEAST(quantity, 10) FROM products;

-- ambil 3 produk acak (lambat di tabel besar)
SELECT * FROM products ORDER BY RAND() LIMIT 3;
```

### Arti angka kedua di `ROUND(x, d)`

Angka kedua (`d`) adalah **jumlah angka di belakang koma** yang disimpan. Angka sesudahnya dibulatkan ke yang terdekat. Jadi `ROUND(AVG(price), 2)` artinya "hitung rata-rata harga, lalu bulatkan sampai 2 angka di belakang koma".

**Data:**

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Kopi | 10000 |
| 2 | Teh | 12500 |
| 3 | Roti | 15037 |

```sql
SELECT AVG(price)            AS rata_rata,     -- 37537 / 3
       ROUND(AVG(price), 2)  AS dua_desimal,   -- 2 angka di belakang koma
       ROUND(AVG(price))     AS tanpa_desimal, -- sama dengan ROUND(x, 0)
       ROUND(AVG(price), -3) AS ribuan         -- angka negatif: bulatkan ke kiri koma
FROM products;
```

**Hasil:**

| rata_rata | dua_desimal | tanpa_desimal | ribuan |
| --- | --- | --- | --- |
| 12512.3333 | 12512.33 | 12512 | 13000 |

- `d = 2`: sisa dua angka di belakang koma. `12512.3333` menjadi `12512.33`, karena angka ketiga (`3`) kurang dari 5, jadi dibulatkan ke bawah.
- `d = 0` atau tidak ditulis: tanpa angka di belakang koma, dibulatkan ke bilangan bulat terdekat.
- `d` negatif membulatkan ke **kiri** koma: `-1` ke puluhan, `-2` ke ratusan, `-3` ke ribuan. `12512` menjadi `13000`, karena ratusannya (`5`) dibulatkan ke atas.
- Kalau `d` lebih banyak dari angka desimal yang ada, tidak ada yang berubah. Contohnya `ROUND(12.5, 3)` tetap bernilai 12.5.

`TRUNCATE(x, d)` memakai `d` dengan arti yang sama, bedanya angka sesudahnya dibuang, bukan dibulatkan: `TRUNCATE(12512.3399, 2)` = `12512.33`.

## Fungsi tanggal dan waktu

Fungsi tanggal dipakai untuk mengambil waktu sekarang, mengambil bagian tanggal (tahun, bulan, hari), menghitung selisih, dan maju-mundur sekian hari.

```sql
SELECT NOW();            -- tanggal + jam sekarang, mis. 2026-03-01 14:30:00
SELECT CURRENT_DATE();   -- tanggal hari ini saja (sama dengan CURDATE())
SELECT CURRENT_TIME();   -- jam sekarang saja, mis. 14:30:00
SELECT UTC_TIMESTAMP();  -- waktu sekarang dalam zona UTC

-- ambil bagian-bagian tanggal (tahun, bulan, jam, ...) tiap pembayaran
SELECT YEAR(created_at), MONTH(created_at), DAY(created_at),
       HOUR(created_at), MINUTE(created_at), SECOND(created_at),
       DATE(created_at),          -- buang jam
       DAYNAME(created_at),       -- 'Monday'
       WEEKDAY(created_at)        -- 0 = Senin
FROM payments;

-- umur user dalam tahun (b dikurangi a)
SELECT TIMESTAMPDIFF(YEAR, birth_date, CURDATE()) AS age FROM users;

-- maju / mundur dari waktu sekarang
SELECT DATE_ADD(NOW(), INTERVAL 7 DAY);    -- 7 hari lagi
SELECT DATE_SUB(NOW(), INTERVAL 1 MONTH);  -- sebulan lalu
SELECT NOW() + INTERVAL 1 HOUR;            -- 1 jam lagi (cara singkat DATE_ADD)
-- pembayaran dalam 30 menit terakhir
SELECT * FROM payments WHERE created_at >= NOW() - INTERVAL 30 MINUTE;

-- teks jadi tanggal: 2026-03-01
SELECT STR_TO_DATE('01/03/2026', '%d/%m/%Y');

-- tanggal jadi epoch (detik sejak 1970), lalu dibalik lagi jadi tanggal
SELECT UNIX_TIMESTAMP(created_at) AS epoch,
       FROM_UNIXTIME(UNIX_TIMESTAMP(created_at)) AS back_to_date
FROM payments;

-- tanggal terakhir di bulan itu: 2026-02-28
SELECT LAST_DAY('2026-02-10');
```

| Fungsi | Contoh | Hasil |
| --- | --- | --- |
| `DATEDIFF(a, b)` | `DATEDIFF('2026-03-10', '2026-03-01')` | `9` (hari, a − b) |
| `TIMESTAMPDIFF(unit, a, b)` | `TIMESTAMPDIFF(YEAR, birth_date, CURDATE())` | umur dalam tahun |
| `DATE_ADD(d, INTERVAL n unit)` | `DATE_ADD(NOW(), INTERVAL 7 DAY)` | 7 hari lagi |
| `DATE_SUB(d, INTERVAL n unit)` | `DATE_SUB(NOW(), INTERVAL 1 MONTH)` | sebulan lalu |
| `d + INTERVAL n unit` | `NOW() - INTERVAL 30 MINUTE` | 30 menit lalu |
| `DATE_FORMAT(d, fmt)` | `DATE_FORMAT(created_at, '%Y-%m')` | `2026-03` |
| `STR_TO_DATE(s, fmt)` | `STR_TO_DATE('01/03/2026', '%d/%m/%Y')` | `2026-03-01` |
| `UNIX_TIMESTAMP(d)` / `FROM_UNIXTIME(n)` | ubah ke/dari epoch (jumlah detik sejak 1 Januari 1970) | |
| `LAST_DAY(d)` | `LAST_DAY('2026-02-10')` | `2026-02-28` |

Perhatikan urutan argumen: `DATEDIFF(a, b)` menghitung **a dikurangi b**, sedangkan `TIMESTAMPDIFF(unit, a, b)` menghitung **b dikurangi a**. Itu sebabnya contoh umur menaruh `birth_date` dulu, baru `CURDATE()`.

`DATE_FORMAT` mengubah tanggal menjadi teks dengan format yang kita tentukan. Kode format yang sering dipakai: `%Y` tahun 4 digit, `%m` bulan 01–12, `%d` tanggal, `%H` jam 00–23, `%i` menit, `%s` detik, `%M` nama bulan, `%W` nama hari.

`STR_TO_DATE` kebalikannya: mengubah teks menjadi tanggal.

Contoh fungsi tanggal dalam query laporan:

```sql
-- pembayaran sukses per bulan
SELECT DATE_FORMAT(created_at, '%Y-%m') AS bulan, SUM(amount) AS total
FROM payments
WHERE status = 'success'
GROUP BY bulan        -- satu baris hasil per bulan
ORDER BY bulan;

-- berapa hari sejak pembayaran dibuat
SELECT id, DATEDIFF(CURRENT_DATE, created_at) AS days_passed FROM payments;
```

## `CASE`

`CASE` adalah cara menulis "kalau ... maka ..." di SQL. Mirip `if / else if / else` di bahasa pemrograman. Hasilnya satu nilai per baris.

Bentuk **searched** (paling fleksibel, kondisinya bebas):

```sql
-- beri label ukuran (small/medium/large) ke tiap pembayaran
SELECT id, amount,
    CASE
        WHEN amount < 1000  THEN 'small'
        WHEN amount <= 2000 THEN 'medium'
        ELSE 'large'
    END AS size
FROM payments;
```

Contoh hasilnya: amount 500 → `small`, amount 1500 → `medium`, amount 5000 → `large`.

Bentuk **simple** (membandingkan satu kolom dengan beberapa nilai pakai `=`):

```sql
-- beri label teks sesuai kategori produk
SELECT id,
    CASE category
        WHEN 'Makanan' THEN 'Enak'
        WHEN 'Minuman' THEN 'Segar'
        ELSE 'Lainnya'
    END AS label
FROM products;
```

Aturan yang perlu diingat:

- `WHEN` dicek berurutan dari atas, dan berhenti di yang pertama cocok. Karena itu di baris kedua cukup `amount <= 2000`. Tidak perlu `amount >= 1000 AND amount <= 2000`, karena yang di bawah 1000 sudah "diambil" baris pertama.
- Tanpa `ELSE`, nilai yang tidak cocok dengan `WHEN` mana pun menjadi `NULL`.
- Bentuk simple tidak bisa mendeteksi `NULL` (`CASE x WHEN NULL` tidak pernah cocok, karena `x = NULL` tidak pernah benar, lihat bab 4). Pakai `CASE WHEN x IS NULL THEN ...`.
- `CASE` bisa dipakai di `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`, `UPDATE ... SET`, dan di dalam fungsi agregat (bab 6).

Contoh berguna: mengurutkan dengan urutan buatan sendiri, bukan urutan abjad.

```sql
-- urutan custom: PENDING dulu, lalu PAID, lalu CANCELLED
SELECT * FROM orders
ORDER BY CASE status WHEN 'PENDING' THEN 1 WHEN 'PAID' THEN 2 ELSE 3 END, ordered_at DESC;

-- MySQL juga punya FIELD() untuk hal yang sama
SELECT * FROM orders ORDER BY FIELD(status, 'PENDING', 'PAID', 'CANCELLED');
```

## `IF`, `IFNULL`, `COALESCE`, `NULLIF`

Fungsi-fungsi ini adalah versi pendek untuk kasus yang sering muncul: pilih satu dari dua nilai, atau ganti `NULL` dengan nilai lain.

```sql
SELECT IF(price <= 15000, 'Murah', 'Mahal') FROM products;    -- label harga: Murah atau Mahal

-- IF bersarang: lebih rapi ditulis dengan CASE
SELECT IF(price <= 15000, 'Murah', IF(price <= 20000, 'Sedang', 'Mahal')) FROM products;

SELECT IFNULL(description, 'tidak ada deskripsi') FROM products;    -- teks pengganti kalau NULL
SELECT COALESCE(phone, email, 'tidak ada kontak') FROM customers;   -- kontak pertama yang tidak NULL
-- sama, tapi phone berisi '' juga dianggap kosong
SELECT COALESCE(NULLIF(phone, ''), email, 'tidak ada kontak') FROM customers;
SELECT total / NULLIF(qty, 0) FROM report;                           -- hindari bagi 0: hasilnya NULL
```

| Fungsi | Hasil |
| --- | --- |
| `IF(cond, a, b)` | `a` kalau kondisi benar, selain itu `b` (khusus MySQL) |
| `IFNULL(x, alt)` | `alt` kalau `x` NULL (khusus MySQL) |
| `COALESCE(a, b, c, ...)` | argumen pertama yang bukan NULL (standar SQL, bisa banyak argumen) |
| `NULLIF(a, b)` | `NULL` kalau `a = b`, selain itu `a` |

Contoh `COALESCE(phone, email, 'tidak ada kontak')`. `COALESCE` memeriksa argumennya satu per satu **dari kiri ke kanan**, lalu mengembalikan nilai pertama yang tidak NULL. Jadi urutan argumen adalah urutan pilihan:

| Argumen | Fungsinya |
| --- | --- |
| 1. `phone` | pilihan utama: kalau ada, ini yang tampil |
| 2. `email` | cadangan: dipakai kalau `phone` NULL |
| 3. `'tidak ada kontak'` | nilai terakhir: dipakai kalau `phone` dan `email` dua-duanya NULL |

Hasilnya untuk tiap customer:

| phone | email | Hasil |
| --- | --- | --- |
| 0812-1111-2222 | budi@mail.com | 0812-1111-2222 (phone ada, email tidak dilihat lagi) |
| NULL | ani@mail.com | ani@mail.com |
| NULL | NULL | tidak ada kontak |

- Jumlah argumen bebas, misalnya `COALESCE(phone, whatsapp, email, 'tidak ada kontak')`.
- Argumen terakhir biasanya nilai tetap, supaya hasilnya tidak pernah NULL. Tanpa `'tidak ada kontak'`, customer yang phone dan email-nya NULL tetap menghasilkan NULL.
- String kosong `''` **bukan** NULL. Kalau phone berisi `''`, yang tampil `''` (kosong), bukan email. Supaya `''` juga dianggap kosong, ubah dulu jadi NULL dengan `NULLIF(phone, '')`, seperti baris kedua di contoh atas.

Contoh `NULLIF(qty, 0)`: membagi dengan 0 itu tidak boleh. `NULLIF` mengubah 0 menjadi `NULL`, sehingga hasil pembagiannya `NULL`, bukan error.

Pakai `COALESCE` kalau ingin query yang juga jalan di database lain seperti PostgreSQL.

## Konversi tipe

Kadang nilai perlu diubah tipenya, misalnya teks `'123'` menjadi angka 123. Untuk itu ada `CAST` dan `CONVERT`.

```sql
SELECT CAST('123' AS UNSIGNED);          -- teks '123' jadi angka 123
SELECT CAST(amount AS CHAR);             -- angka jadi teks
SELECT CAST('2026-03-01' AS DATE);       -- teks jadi tanggal
SELECT CONVERT('123', SIGNED);           -- sama seperti CAST: teks jadi angka
```

MySQL juga mengubah tipe secara otomatis kalau perlu (`'10' + 5` = `15`).

> **Jebakan:** jangan mengandalkan konversi otomatis di `WHERE` terhadap kolom yang punya index. Contohnya `WHERE phone = 81111` (angka dibandingkan dengan kolom `VARCHAR`) membuat index tidak terpakai, jadi query lambat. Tulis sesuai tipenya: `WHERE phone = '81111'`.
