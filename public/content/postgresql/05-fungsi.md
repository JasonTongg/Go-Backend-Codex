Banyak fungsi di PostgreSQL namanya sama dengan MySQL. Tapi beberapa yang paling sering dipakai ternyata berbeda:

- menggabungkan teks pakai `||`
- mengubah tipe data (cast) pakai `::`
- mengolah tanggal pakai `date_trunc`, `EXTRACT`, dan `to_char`
- **tidak ada** `IF()` dan `IFNULL()`

## Cast: `::`

**Cast** artinya mengubah nilai dari satu tipe ke tipe lain, misalnya teks `'123'` menjadi angka `123`. Di PostgreSQL, cara singkatnya adalah menulis `::` lalu nama tipenya.

```sql
SELECT '123'::INTEGER;            -- teks '123' jadi angka 123
SELECT '2026-03-01'::DATE;        -- teks jadi tanggal
SELECT now()::DATE;               -- buang jam
SELECT price::TEXT FROM products;  -- angka harga jadi teks
SELECT CAST('123' AS INTEGER);    -- standar SQL, sama saja
```

`::` dan `CAST(... AS ...)` hasilnya sama. `::` hanya cara tulis yang lebih pendek.

Kenapa cast lebih sering dibutuhkan di PostgreSQL?

- **Di MySQL**, tipe data sering diubah otomatis. Angka dan teks bisa dicampur begitu saja.
- **Di PostgreSQL**, aturan tipe jauh lebih ketat. `WHERE id = '5'` masih diterima, karena `'5'` di situ belum punya tipe pasti, jadi PostgreSQL menyesuaikan. Tapi menggabungkan angka dengan teks, atau membandingkan dua tipe berbeda, sering harus di-cast secara eksplisit (ditulis sendiri).

## Fungsi string

Fungsi untuk mengolah teks:

| Fungsi | Contoh | Hasil |
| --- | --- | --- |
| `a \|\| b` | `'Customer #' \|\| 1 \|\| ': ' \|\| name` | `Customer #1: Alice` |
| `concat(a, b, ...)` | `concat('a', NULL, 'b')` | `ab` (NULL diabaikan) |
| `concat_ws(sep, ...)` | `concat_ws(' ', first, middle, last)` | gabung dengan pemisah |
| `upper`, `lower`, `initcap` | `initcap('joko morro')` | `Joko Morro` |
| `length(s)` / `char_length(s)` | `length('é')` | `1` (jumlah **karakter**, beda dengan MySQL) |
| `octet_length(s)` | `octet_length('é')` | `2` (jumlah byte) |
| `trim`, `ltrim`, `rtrim`, `btrim` | `trim('  08 ')` | `08` |
| `substring(s from 1 for 5)` / `substr(s, 1, 5)` | | ambil sebagian teks |
| `left(s, n)`, `right(s, n)` | `right('4111222233334444', 4)` | `4444` |
| `split_part(s, delim, n)` | `split_part('alice@x.com', '@', 2)` | `x.com` |
| `replace(s, a, b)` | | ganti teks a dengan b |
| `position(sub in s)` / `strpos(s, sub)` | `strpos('a@b.com', '@')` | `2` |
| `lpad(s, n, pad)` | `lpad('7', 4, '0')` | `0007` |
| `regexp_replace(s, pola, ganti, 'g')` | `regexp_replace('08-12 3', '\D', '', 'g')` | `08123` |
| `string_agg(col, sep)` | bab 6 | setara `GROUP_CONCAT` |
| `format('%s: %s', a, b)` | | seperti `sprintf` |

Contoh pemakaian dari tabel di atas:

```sql
-- gabung teks
SELECT concat('a', NULL, 'b');                    -- ab (NULL diabaikan)
SELECT concat_ws(' ', 'Budi', NULL, 'Santoso');   -- Budi Santoso
-- huruf besar/kecil
SELECT upper('mie ayam'), lower('MIE'), initcap('joko morro');  -- MIE AYAM, mie, Joko Morro
-- panjang teks: karakter vs byte
SELECT length('é'), char_length('é'), octet_length('é');  -- 1, 1, 2
-- buang spasi (atau karakter lain) di pinggir
SELECT trim('  08 '), ltrim('  08 '), rtrim('  08 ');  -- '08', '08 ', '  08'
SELECT btrim('xx08xx', 'x');                      -- 08
-- ambil sebagian teks
SELECT substring('Mie Ayam Bakso' from 1 for 8);  -- Mie Ayam
SELECT substr('Mie Ayam Bakso', 5, 4);            -- Ayam
SELECT left('4111222233334444', 4), right('4111222233334444', 4);  -- 4111, 4444
SELECT split_part('alice@x.com', '@', 2);         -- x.com
-- cari dan ganti
SELECT replace('Mie Ayam', 'Ayam', 'Bakso');      -- Mie Bakso
SELECT position('@' in 'a@b.com'), strpos('a@b.com', '@');  -- 2, 2
SELECT lpad('7', 4, '0');                         -- 0007
SELECT regexp_replace('08-12 3', '\D', '', 'g');  -- 08123
-- semua nama produk jadi satu teks, dipisah koma
SELECT string_agg(name, ', ') FROM products;
-- teks dengan placeholder, misalnya 'Mie Ayam: 16000.00'
SELECT format('%s: %s', name, price) FROM products;
```

Beberapa contoh di tabel dijelaskan:

- `split_part('alice@x.com', '@', 2)`: potong teks di setiap `@`, lalu ambil potongan ke-2.
- `regexp_replace(..., '\D', '', 'g')`: hapus semua yang **bukan** angka (`\D`). `'g'` artinya ganti semua, bukan hanya yang pertama.

Tiga perbedaan dengan MySQL yang perlu diingat:

1. **`||` dengan NULL hasilnya NULL.** `'a' || NULL` = NULL. Kalau ingin NULL diabaikan, pakai `concat()`.
2. **Arti `||` berbeda.** Di MySQL, `||` adalah `OR` (logika "atau"), kecuali di mode tertentu. Di PostgreSQL, `||` adalah penggabung teks.
3. **`length` menghitung karakter.** Di PostgreSQL, `length('é')` = 1. Di MySQL, `LENGTH` menghitung byte, jadi hasilnya 2.

## Fungsi angka

| Fungsi | Contoh | Catatan |
| --- | --- | --- |
| `round(x, d)` | `round(12.345::numeric, 2)` | `round(double, d)` **tidak ada**: cast ke `numeric` dulu |
| `floor`, `ceil`, `trunc(x, d)`, `abs` | | bulatkan ke bawah, ke atas, potong desimal, nilai mutlak |
| `div(a, b)` | `div(17000, 1000)` | `17` (hasil bagi bulat) |
| `a % b` / `mod(a, b)` | `10 % 3` | `1` (sisa bagi) |
| `greatest`, `least` | `greatest(0, balance - 100)` | nilai terbesar / terkecil dari daftar |
| `random()` | | angka acak 0–1 |

**Jebakan:** `round(nilai, 2)` hanya bisa untuk tipe `numeric`. Kalau nilainya `double precision` (angka desimal biasa), cast dulu ke `numeric`.

```sql
SELECT round(AVG(price), 2) FROM products;                  -- AVG integer → numeric, aman
SELECT round((total::numeric / count) * 100, 2) FROM ...;   -- cast supaya tidak dibagi bulat

-- fungsi angka lain dari tabel di atas
SELECT floor(12.7), ceil(12.1), trunc(12.345, 2), abs(-5);  -- 12, 13, 12.34, 5
SELECT div(17000, 1000), mod(10, 3), 10 % 3;                 -- 17, 1, 1
SELECT greatest(0, balance - 100) FROM users;    -- saldo dikurangi 100, minimal 0
SELECT least(price, 50000) FROM products;        -- harga, paling tinggi 50000
SELECT * FROM products ORDER BY random() LIMIT 3;  -- ambil 3 produk acak
```

- Baris pertama aman, karena `AVG` dari kolom integer hasilnya sudah `numeric`.
- Baris kedua: `total` di-cast ke `numeric` supaya pembagiannya tidak dibulatkan (ingat, di PostgreSQL integer dibagi integer hasilnya integer).

## Tanggal dan waktu

Bagian ini berisi cara mengambil waktu sekarang, mengambil bagian tanggal (tahun, bulan, hari), dan menghitung dengan tanggal.

```sql
SELECT now();                -- timestamptz: awal transaksi
SELECT CURRENT_DATE;         -- tanpa tanda kurung
SELECT CURRENT_TIMESTAMP;    -- sama dengan now()
SELECT clock_timestamp();    -- waktu nyata saat dipanggil (berubah di dalam transaksi)

-- ambil bagian-bagian tanggal dari created_at
SELECT EXTRACT(YEAR FROM created_at),       -- tahun
       EXTRACT(MONTH FROM created_at),      -- bulan (1-12)
       EXTRACT(DOW FROM created_at),        -- hari dalam minggu, 0 = Minggu
       date_part('day', created_at),        -- tanggal dalam bulan (1-31)
       created_at::date                     -- tanggal saja, jam dibuang
FROM payments;

-- hitung dengan tanggal (padanan MySQL ada di tabel di bawah)
SELECT now() + INTERVAL '7 days', now() - INTERVAL '30 minutes';  -- 7 hari lagi, 30 menit lalu
SELECT date '2026-03-10' - date '2026-03-01';    -- 9 (jumlah hari)
SELECT now() - created_at FROM payments;         -- hasilnya interval
SELECT age(birth_date) FROM users;               -- misalnya 25 years 3 mons
-- teks atau epoch jadi tanggal, dan tanggal jadi epoch
SELECT to_date('01/03/2026', 'DD/MM/YYYY');      -- 2026-03-01
SELECT to_timestamp(1772323200);                 -- 2026-03-01 00:00 UTC
SELECT EXTRACT(EPOCH FROM created_at) FROM payments;  -- detik sejak 1970
-- akhir bulan dan deret tanggal
SELECT (date_trunc('month', created_at) + INTERVAL '1 month - 1 day')::date FROM payments;
SELECT generate_series('2026-03-01'::date, '2026-03-07', '1 day');  -- 7 baris
```

Perbedaan `now()` dan `clock_timestamp()`:

- `now()` (dan `CURRENT_TIMESTAMP`) memberi waktu **saat transaction dimulai**. Dipanggil berkali-kali di transaction yang sama, hasilnya tetap sama.
- `clock_timestamp()` memberi waktu **saat itu juga**, jadi bisa berubah walaupun masih di transaction yang sama.

`EXTRACT(... FROM ...)` mengambil satu bagian dari tanggal. Untuk `DOW` (day of week, hari dalam minggu), 0 = Minggu.

Tabel padanan dengan MySQL:

| Kebutuhan | PostgreSQL | MySQL |
| --- | --- | --- |
| tambah waktu | `now() + INTERVAL '7 days'` | `DATE_ADD(NOW(), INTERVAL 7 DAY)` |
| kurangi waktu | `now() - INTERVAL '30 minutes'` | `NOW() - INTERVAL 30 MINUTE` |
| selisih hari (date) | `date '2026-03-10' - date '2026-03-01'` → `9` | `DATEDIFF(a, b)` |
| selisih timestamp | `a - b` → `interval` | `TIMESTAMPDIFF` |
| umur | `age(birth_date)` → `25 years 3 mons` | `TIMESTAMPDIFF(YEAR, ...)` |
| awal bulan/hari | `date_trunc('month', created_at)` | `DATE_FORMAT(x, '%Y-%m-01')` |
| format | `to_char(created_at, 'YYYY-MM')` | `DATE_FORMAT(x, '%Y-%m')` |
| ubah teks jadi tanggal (parse) | `to_date('01/03/2026', 'DD/MM/YYYY')`, `to_timestamp(...)` | `STR_TO_DATE` |
| epoch (jumlah detik sejak 1970) | `EXTRACT(EPOCH FROM ts)`, `to_timestamp(1772323200)` | `UNIX_TIMESTAMP`, `FROM_UNIXTIME` |
| akhir bulan | `(date_trunc('month', d) + INTERVAL '1 month - 1 day')::date` | `LAST_DAY` |
| deret tanggal | `generate_series('2026-03-01'::date, '2026-03-07', '1 day')` | `WITH RECURSIVE` |

Hal yang enak di PostgreSQL: tanggal bisa langsung dijumlah dan dikurangi dengan operator biasa (`+`, `-`). Tanggal dikurangi tanggal hasilnya jumlah hari. Timestamp dikurangi timestamp hasilnya `interval` (lama waktu).

Kode format `to_char` yang sering dipakai:

| Kode | Arti | Contoh |
| --- | --- | --- |
| `YYYY` | tahun | 2026 |
| `MM` | bulan (angka) | 03 |
| `DD` | tanggal | 01 |
| `HH24` | jam (00–23) | 14 |
| `MI` | menit | 05 |
| `SS` | detik | 09 |
| `Mon`, `Month` | nama bulan (singkat, panjang) | Mar, March |
| `Day` | nama hari | Sunday |

Contoh pemakaian:

```sql
-- total sukses per bulan
SELECT date_trunc('month', created_at) AS bulan, SUM(amount)  -- bulatkan ke awal bulan
FROM payments
WHERE status = 'success'  -- hanya pembayaran sukses
GROUP BY 1          -- 1 = kolom pertama di SELECT
ORDER BY 1;         -- urutkan per bulan

-- berapa hari sejak dibuat
SELECT id, CURRENT_DATE - created_at::date AS days_passed FROM payments;

-- tampilkan tanggal sebagai teks dengan kode format to_char
SELECT to_char(created_at, 'YYYY-MM-DD HH24:MI:SS') FROM payments;  -- 2026-03-01 14:05:09
SELECT to_char(created_at, 'DD Mon YYYY') FROM payments;   -- 01 Mar 2026
-- nama hari dan bulan (diisi spasi di kanan sampai 9 huruf)
SELECT to_char(created_at, 'Day'), to_char(created_at, 'Month') FROM payments;
```

- `GROUP BY 1` dan `ORDER BY 1` artinya "kelompokkan/urutkan berdasarkan kolom pertama di `SELECT`", supaya tidak perlu menulis ulang `date_trunc(...)`.
- `CURRENT_DATE - created_at::date`: tanggal dikurangi tanggal, hasilnya jumlah hari.

**Kapan pakai `date_trunc`, kapan `to_char`:**

- `date_trunc` membulatkan waktu ke awal bulan/hari dan hasilnya tetap **timestamp** (misalnya `2026-03-01 00:00:00`). Cocok untuk dikelompokkan dan diurutkan.
- `to_char` hasilnya **teks** (misalnya `'2026-03'`). Cocok untuk ditampilkan.

### `date_trunc` dari nol

Bayangkan kamu punya banyak struk belanja dan ingin menyimpannya **per bulan**. Kamu siapkan satu amplop untuk setiap bulan, lalu setiap amplop diberi label tanggal **awal bulannya**. Struk tanggal 17 Maret masuk ke amplop "1 Maret", struk tanggal 31 Maret juga masuk ke amplop "1 Maret".

`date_trunc` adalah tukang yang memberi label amplop itu. Dia **memotong** bagian waktu yang lebih kecil dari satuan yang kamu pilih, lalu mengisinya dengan nilai paling awal.

Cara tulisnya:

```sql
date_trunc('satuan', kolom_tanggal)
```

Satuan ditulis sebagai teks (pakai tanda kutip). Ini hasil untuk satu waktu yang sama, `2026-03-17 14:22:45` (hari Selasa), dengan satuan yang berbeda-beda:

| satuan | hasil `date_trunc` | artinya |
| --- | --- | --- |
| `'year'` | 2026-01-01 00:00:00 | awal tahun |
| `'quarter'` | 2026-01-01 00:00:00 | awal kuartal (Q1 = Jan–Mar) |
| `'month'` | 2026-03-01 00:00:00 | awal bulan |
| `'week'` | 2026-03-16 00:00:00 | hari Senin di minggu itu |
| `'day'` | 2026-03-17 00:00:00 | awal hari (jam 00:00) |
| `'hour'` | 2026-03-17 14:00:00 | awal jam |
| `'minute'` | 2026-03-17 14:22:00 | awal menit |

Polanya: semua bagian **di sebelah kanan** satuan yang dipilih di-nol-kan (bulan dan tanggal jadi 01, jam/menit/detik jadi 00).

**Kenapa ini berguna?** Karena setelah dipotong, semua waktu di bulan yang sama punya nilai yang **sama persis**, jadi bisa dikelompokkan dengan `GROUP BY`.

**Data:**

`payments`

| id | amount | created_at |
| --- | --- | --- |
| 1 | 50000 | 2026-02-10 09:00 |
| 2 | 30000 | 2026-02-25 18:30 |
| 3 | 20000 | 2026-03-01 08:15 |
| 4 | 40000 | 2026-03-17 14:22 |
| 5 | 10000 | 2026-03-31 23:59 |

```sql
-- total payment per bulan
SELECT date_trunc('month', created_at) AS bulan, SUM(amount) AS total
FROM payments
GROUP BY 1      -- 1 = kolom pertama di SELECT (bulan)
ORDER BY 1;
```

Langkah 1, setiap `created_at` dipotong ke awal bulan (diberi label amplop):

| id | created_at | `date_trunc('month', created_at)` |
| --- | --- | --- |
| 1 | 2026-02-10 09:00 | 2026-02-01 00:00 |
| 2 | 2026-02-25 18:30 | 2026-02-01 00:00 |
| 3 | 2026-03-01 08:15 | 2026-03-01 00:00 |
| 4 | 2026-03-17 14:22 | 2026-03-01 00:00 |
| 5 | 2026-03-31 23:59 | 2026-03-01 00:00 |

Langkah 2, baris dengan label yang sama dijumlahkan.

**Hasil:**

| bulan | total |
| --- | --- |
| 2026-02-01 00:00:00 | 80000 |
| 2026-03-01 00:00:00 | 70000 |

Kalau `'month'` diganti `'day'`, setiap tanggal jadi kelompok sendiri. Kalau diganti `'week'`, kelompoknya per minggu (Senin sampai Minggu).

**Supaya tampilannya rapi:** hasil `date_trunc` masih berupa timestamp lengkap dengan jam `00:00:00`. Untuk menampilkan tanggalnya saja, tambahkan `::date` (`date_trunc('month', created_at)::date` → `2026-03-01`). Untuk teks seperti `2026-03`, bungkus dengan `to_char(..., 'YYYY-MM')`.

**Hal yang perlu diingat:**

1. **Kelompokkan pakai `date_trunc`, bukan `to_char`.** Hasil `date_trunc` adalah waktu, jadi urutannya pasti benar. Hasil `to_char(created_at, 'Mon YYYY')` adalah teks, jadi diurutkan seperti kamus dan `Apr 2026` muncul sebelum `Mar 2026`.
2. **Jangan pakai `date_trunc` di `WHERE` untuk memfilter.** `WHERE date_trunc('month', created_at) = '2026-03-01'` membuat index di `created_at` tidak terpakai. Tulis rentangnya langsung: `WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'`.
3. **Bulan yang tidak punya data tidak akan muncul.** Kalau bulan kosong tetap harus tampil dengan 0, gabungkan dengan `generate_series` (lihat bab Tips & Trik Query, trik 13).
4. **Kolom `timestamptz` dipotong sesuai zona waktu sesi.** "Awal hari" di Jakarta berbeda dengan "awal hari" di UTC. Kalau perlu zona tertentu, tulis zonanya sebagai argumen ketiga: `date_trunc('day', created_at, 'Asia/Jakarta')`.

MySQL tidak punya `date_trunc`. Padanannya `DATE_FORMAT(created_at, '%Y-%m-01')` untuk awal bulan, atau `DATE(created_at)` untuk awal hari. Versi GORM dari contoh total per bulan ada di bab Tips & Trik Query, trik 14.

## `CASE`, `COALESCE`, `NULLIF`

`CASE` adalah "if-else" di dalam SQL. Cara tulisnya sama persis dengan MySQL (bentuk `CASE WHEN ...` maupun `CASE kolom WHEN ...`).

```sql
-- beri label ukuran untuk setiap pembayaran
SELECT id, amount,
    CASE
        WHEN amount < 1000  THEN 'small'
        WHEN amount <= 2000 THEN 'medium'
        ELSE 'large'
    END AS size
FROM payments;

-- pengganti IF(): CASE WHEN satu baris
SELECT id, CASE WHEN status = 'success' THEN 'paid' ELSE 'unpaid' END FROM payments;
-- pengganti IFNULL(): category NULL ditampilkan sebagai '-'
SELECT name, COALESCE(category, '-') FROM products;
-- NULLIF: deskripsi kosong ('') dianggap NULL, lalu diganti '-'
SELECT name, COALESCE(NULLIF(description, ''), '-') FROM products;
-- kontak pertama yang tidak NULL: phone, lalu email, lalu teks pengganti
SELECT COALESCE(phone, email, 'tidak ada kontak') FROM customers;
-- sama, tapi phone berisi '' juga dianggap kosong
SELECT COALESCE(NULLIF(phone, ''), email, 'tidak ada kontak') FROM customers;
-- pengganti FIELD(): Makanan dulu, lalu Minuman, sisanya (NULL) di akhir
SELECT * FROM products ORDER BY array_position(ARRAY['Makanan','Minuman'], category);
```

Yang berbeda adalah fungsi pendek milik MySQL yang tidak ada di PostgreSQL:

| MySQL | PostgreSQL |
| --- | --- |
| `IF(cond, a, b)` | `CASE WHEN cond THEN a ELSE b END` |
| `IFNULL(x, alt)` | `COALESCE(x, alt)` |
| `COALESCE(...)` | sama |
| `NULLIF(a, b)` | sama |
| `FIELD(status, 'a', 'b')` | `array_position(ARRAY['a','b'], status)` (kalau tidak ketemu hasilnya NULL, bukan 0) |

Arti singkatnya:

- `COALESCE(x, alt)`: pakai `x`, tapi kalau `x` NULL, pakai `alt`.
- `NULLIF(a, b)`: kalau `a` sama dengan `b`, hasilnya NULL. Kalau beda, hasilnya `a`. Contoh berguna: `total / NULLIF(jumlah, 0)` supaya tidak error dibagi nol.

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
- String kosong `''` **bukan** NULL. Kalau phone berisi `''`, yang tampil `''` (kosong), bukan email. Supaya `''` juga dianggap kosong, ubah dulu jadi NULL dengan `NULLIF(phone, '')`, seperti baris terakhir di contoh atas.

**Jebakan:** semua pilihan hasil di `CASE` atau `COALESCE` harus bertipe sama. `COALESCE(price, 'tidak ada')` error, karena mencampur angka (`price`) dan teks (`'tidak ada'`). Tulis `COALESCE(price::text, 'tidak ada')`.

## Fungsi lain yang berguna

Beberapa fungsi lain yang sering dipakai sehari-hari:

```sql
SELECT gen_random_uuid();                       -- buat UUID acak (v4)
SELECT md5('teks'), encode(sha256('teks'), 'hex');  -- hash teks dengan MD5 dan SHA-256
SELECT pg_typeof(price) FROM products LIMIT 1;  -- cek tipe sebuah ekspresi
SELECT version();                               -- lihat versi PostgreSQL
```

- `gen_random_uuid()`: membuat UUID acak (versi 4).
- `md5`, `sha256`: membuat hash dari teks. `encode(..., 'hex')` mengubah hasil `sha256` jadi teks heksadesimal.
- `pg_typeof(...)`: cek tipe data sebuah nilai atau kolom. Berguna saat bingung kenapa cast diperlukan.
- `version()`: melihat versi PostgreSQL.
