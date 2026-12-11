Dasar `SELECT` di PostgreSQL sama dengan MySQL. Bab ini hanya membahas yang berbeda:

- perbandingan teks **peka huruf besar-kecil** (`'Mouse'` tidak sama dengan `'mouse'`)
- `ILIKE` dan regex untuk mencari teks
- `DISTINCT ON` untuk mengambil satu baris per kelompok
- `NULLS FIRST/LAST` untuk mengatur posisi NULL saat diurutkan
- cara menulis `LIMIT`

## Memilih kolom dan alias

**Alias** adalah nama lain untuk kolom atau tabel di hasil query.

```sql
-- tampilkan kolom dengan nama lain (alias) di hasil
SELECT id, name AS nama, price AS "Harga Jual" FROM products;
SELECT p.id, p.name FROM products p WHERE p.id = 1;  -- p = alias pendek untuk tabel products
```

**Jebakan:** kalau alias mengandung spasi atau huruf besar, pakai tanda kutip **ganda** (`"Harga Jual"`), bukan tunggal. Alasannya, alias adalah nama (identifier), dan di PostgreSQL nama memakai kutip ganda. `AS 'Harga'` error di PostgreSQL, padahal di MySQL boleh.

## `WHERE`

Operator perbandingan, `AND`/`OR`, `BETWEEN`, `IN`, dan `IS NULL` sama dengan MySQL. PostgreSQL punya beberapa tambahan:

| Operator | Contoh | Artinya |
| --- | --- | --- |
| `<>` / `!=` | `status <> 'CANCELLED'` | tidak sama dengan (sama seperti MySQL) |
| `= ANY(array)` | `id = ANY(ARRAY[1,2,3])` | seperti `IN`, tapi menerima array. Berguna dari kode aplikasi, karena cukup kirim satu parameter berisi daftar |
| `<> ALL(array)` | `status <> ALL(ARRAY['a','b'])` | seperti `NOT IN` |
| `IS DISTINCT FROM` | `a IS DISTINCT FROM b` | "berbeda", dan tetap benar walaupun ada NULL |
| `IS NOT DISTINCT FROM` | `a IS NOT DISTINCT FROM b` | "sama", dan tetap benar walaupun ada NULL (di MySQL: `<=>`) |
| `IS TRUE`, `IS FALSE` | `is_active IS TRUE` | untuk boolean |

Contoh pemakaian dari tabel di atas:

```sql
SELECT * FROM orders WHERE status <> 'CANCELLED';         -- selain yang batal
SELECT * FROM orders WHERE status != 'CANCELLED';         -- sama saja
SELECT * FROM products WHERE id = ANY(ARRAY[1,2,3]);      -- id 1, 2, atau 3
SELECT * FROM orders WHERE status <> ALL(ARRAY['CANCELLED','PENDING']);  -- NOT IN
-- kategori selain Makanan, yang category-nya NULL ikut terambil
SELECT * FROM products WHERE category IS DISTINCT FROM 'Makanan';
-- $1 dari aplikasi boleh NULL: NULL cocok dengan category NULL
SELECT * FROM products WHERE category IS NOT DISTINCT FROM $1;
SELECT * FROM products WHERE is_active IS TRUE;    -- hanya yang aktif
SELECT * FROM products WHERE is_active IS FALSE;   -- hanya yang tidak aktif
```

Kenapa perlu `IS DISTINCT FROM`? Karena `NULL <> 5` hasilnya bukan `true`, tapi NULL (tidak diketahui), jadi barisnya tidak ikut. `NULL IS DISTINCT FROM 5` hasilnya `true`.

Kolom boolean bisa langsung dipakai sebagai syarat: `WHERE is_active` (yang aktif) dan `WHERE NOT is_active` (yang tidak aktif).

## String peka huruf besar-kecil

- **Di MySQL**, `'Mouse' = 'mouse'` biasanya `true`, karena collation default-nya tidak peka huruf besar-kecil.
- **Di PostgreSQL**, hasilnya `false`. Huruf besar dan kecil dianggap beda.

```sql
SELECT * FROM products WHERE name = 'mouse';          -- TIDAK cocok dengan 'Mouse'
SELECT * FROM products WHERE lower(name) = 'mouse';   -- cocok
SELECT * FROM products WHERE name ILIKE 'mouse';      -- cocok
```

Kalau ingin tidak peka, ada dua cara: ubah keduanya jadi huruf kecil dengan `lower()`, atau pakai `ILIKE`.

### Email atau username yang unik tanpa peduli huruf besar-kecil

Masalahnya: user mendaftar dengan `budi@gmail.com`, lalu user lain mendaftar dengan `Budi@Gmail.com`. Di PostgreSQL, dua teks itu dianggap beda, jadi `UNIQUE` biasa membiarkan keduanya masuk. Solusinya, buat unique index pada versi huruf kecilnya:

```sql
-- email unik tanpa peduli huruf besar-kecil
CREATE UNIQUE INDEX uq_users_email_lower ON users (lower(email));
SELECT * FROM users WHERE lower(email) = lower('Budi@Gmail.com');  -- memakai index di atas
```

Index ini menolak email yang sama walaupun huruf besarnya beda. Query yang memakai `lower(email)` juga bisa memakai index ini, jadi cepat.

Cara lain: pakai tipe `citext` dari extension `citext`, yang otomatis tidak peka huruf besar-kecil.

## `LIKE`, `ILIKE`, dan regex

Bagian ini untuk mencari teks berdasarkan pola. `ILIKE` adalah `LIKE` yang tidak peka huruf besar-kecil. **Regex** (regular expression) adalah cara menulis pola yang lebih fleksibel, misalnya "diawali Mie" atau "mengandung ayam atau bakso".

| Pola | Arti |
| --- | --- |
| `name LIKE 'Mouse%'` | diawali "Mouse" (**peka** huruf besar-kecil) |
| `name ILIKE '%mouse%'` | mengandung "mouse", **tidak peka** huruf besar-kecil |
| `name NOT ILIKE '%bakso%'` | tidak mengandung "bakso" |
| `name ~ '^Mie'` | regex, peka huruf besar-kecil (`^` artinya "diawali") |
| `name ~* 'ayam|bakso'` | regex, tidak peka huruf besar-kecil (`|` artinya "atau") |
| `name !~* 'bakso'` | tidak cocok dengan regex |
| `name SIMILAR TO '(Mie|Nasi)%'` | gabungan LIKE + regex (jarang dipakai) |

Contoh pemakaian dari tabel di atas:

```sql
SELECT * FROM products WHERE name LIKE 'Mouse%';        -- diawali "Mouse"
SELECT * FROM products WHERE name ILIKE '%mouse%';      -- ada "mouse", huruf bebas
SELECT * FROM products WHERE name NOT ILIKE '%bakso%';  -- tidak ada "bakso"
SELECT * FROM products WHERE name ~ '^Mie';             -- regex: diawali "Mie"
SELECT * FROM products WHERE name ~* 'ayam|bakso';      -- ada "ayam" atau "bakso"
SELECT * FROM products WHERE name !~* 'bakso';          -- regex: tidak ada "bakso"
SELECT * FROM products WHERE name SIMILAR TO '(Mie|Nasi)%';  -- diawali Mie/Nasi
```

**Gampangnya:** `~` = cocok regex, tambah `*` = tidak peka huruf besar-kecil, tambah `!` di depan = tidak cocok.

Pencarian `LIKE '%kata%'` dan `ILIKE '%kata%'` bisa dipercepat dengan index trigram (extension `pg_trgm`, dibahas di bab 7). Di MySQL, pencarian dengan `%` di depan tidak bisa dibantu index biasa.

## `NULL`

Sama seperti MySQL: pakai `IS NULL` / `IS NOT NULL`. Jangan pakai `= NULL`, karena hasilnya selalu NULL (bukan `true`), jadi tidak ada baris yang cocok.

Untuk membandingkan dua kolom yang mungkin berisi NULL, pakai `IS [NOT] DISTINCT FROM` (lihat tabel di bagian `WHERE`).

## `ORDER BY`

Mengurutkan hasil. Cara tulisnya sama dengan MySQL, plus bisa mengatur di mana NULL diletakkan:

```sql
SELECT * FROM products ORDER BY price DESC, id;        -- urutkan dari termahal, lalu id
SELECT * FROM products ORDER BY category NULLS FIRST;  -- NULL ditaruh paling awal
SELECT * FROM products ORDER BY category DESC NULLS LAST;  -- kategori Z-A, NULL di akhir
-- urutkan pakai alias nilai (harga x stok), terbesar dulu
SELECT name, price * stock AS nilai FROM products ORDER BY nilai DESC;
-- ASC (default) ditulis jelas: NULL otomatis di akhir
SELECT * FROM products ORDER BY category ASC;
```

Yang sering mengejutkan adalah **posisi NULL**. PostgreSQL menganggap NULL sebagai nilai **paling besar**, kebalikan dari MySQL:

| | MySQL | PostgreSQL |
| --- | --- | --- |
| Posisi NULL di `ASC` | paling awal | **paling akhir** (NULL dianggap paling besar) |
| Posisi NULL di `DESC` | paling akhir | **paling awal** |
| Cara mengatur posisi NULL | trik `ORDER BY col IS NULL` | `NULLS FIRST` / `NULLS LAST` |

**Jebakan:** `ORDER BY price DESC` di PostgreSQL menaruh produk yang harganya kosong (NULL) di **paling atas**. Kalau tidak diinginkan, tambahkan `NULLS LAST`.

## `LIMIT`, `OFFSET`, `FETCH`

Membatasi jumlah baris, misalnya untuk pagination (halaman 1, halaman 2, ...).

```sql
SELECT * FROM payments ORDER BY amount DESC LIMIT 3;  -- 3 pembayaran terbesar
SELECT * FROM payments ORDER BY id LIMIT 3 OFFSET 3;  -- halaman 2: lewati 3, ambil 3

-- halaman 2 dengan cara tulis standar SQL
SELECT * FROM payments ORDER BY id OFFSET 3 ROWS FETCH FIRST 3 ROWS ONLY;

-- top 3, ikutkan juga yang seri di posisi ke-3 (PG 13+)
SELECT * FROM payments ORDER BY amount DESC FETCH FIRST 3 ROWS WITH TIES;
```

- `LIMIT 3`: ambil 3 baris.
- `LIMIT 3 OFFSET 3`: lewati 3 baris pertama, lalu ambil 3 (halaman ke-2).
- `OFFSET ... FETCH FIRST ... ROWS ONLY`: sama, tapi dengan cara tulis standar SQL.
- `WITH TIES` (PG 13+): kalau ada nilai yang seri dengan baris terakhir, ikutkan juga. Contoh: top 3 pembayaran, tapi posisi ke-3 dan ke-4 jumlahnya sama, maka hasilnya 4 baris.

**Jebakan:** bentuk `LIMIT 3, 3` milik MySQL **tidak didukung**. Selalu tulis `LIMIT n OFFSET m`.

## `DISTINCT` dan `DISTINCT ON`

`DISTINCT` menghapus baris yang sama persis, sama seperti di MySQL:

```sql
SELECT DISTINCT category FROM products;  -- daftar kategori tanpa duplikat
SELECT COUNT(DISTINCT customer_id) FROM payments;  -- jumlah customer berbeda yang pernah bayar
```

`COUNT(DISTINCT kolom)` artinya "buang yang dobel dulu, baru hitung". Contoh lengkap dengan tabel ada di bab Aggregate, FILTER & Group By.

### `DISTINCT ON`: satu baris per kelompok

Masalah yang sering muncul: "ambil payment **terakhir** dari setiap customer" atau "ambil produk **termahal** di setiap kategori". Jawabannya bukan satu angka (seperti `MAX`), tapi **satu baris utuh** per kelompok. `DISTINCT ON` adalah fitur khas PostgreSQL untuk ini.

**Analoginya:** murid dari beberapa kelas disuruh berbaris, **satu barisan per kelas**. Di dalam barisan, yang paling tinggi berdiri paling depan. Lalu guru mengambil **orang paling depan** dari setiap barisan. Hasilnya: satu murid per kelas, yaitu yang tertinggi.

- "Satu barisan per kelas" = `DISTINCT ON (kelas)`.
- "Yang tertinggi paling depan" = `ORDER BY kelas, tinggi DESC`.
- "Ambil yang paling depan" = yang dilakukan `DISTINCT ON`.

**Data:**

`payments`

| id | customer_id | amount | created_at |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | 2026-03-01 09:00 |
| 2 | 2 | 30000 | 2026-03-01 10:00 |
| 3 | 1 | 30000 | 2026-03-03 08:00 |
| 4 | 2 | 50000 | 2026-03-03 11:00 |
| 5 | 1 | 30000 | 2026-03-04 15:00 |
| 6 | 2 | 20000 | 2026-03-04 16:00 |

```sql
-- payment terakhir setiap customer
SELECT DISTINCT ON (customer_id) customer_id, id, amount, created_at  -- satu baris per customer
FROM payments
ORDER BY customer_id, created_at DESC;  -- terbaru di atas, jadi itu yang diambil
```

**Cara kerjanya**, dua langkah:

1. **Urutkan** sesuai `ORDER BY`: kelompokkan per `customer_id`, lalu di dalam setiap customer, payment terbaru di atas.
2. **Ambil baris pertama** dari setiap `customer_id`, buang sisanya.

Setelah langkah 1, datanya terlihat seperti ini. Yang dicentang adalah yang diambil di langkah 2:

| customer_id | id | amount | created_at | diambil? |
| --- | --- | --- | --- | --- |
| 1 | 5 | 30000 | 2026-03-04 15:00 | ✅ |
| 1 | 3 | 30000 | 2026-03-03 08:00 | |
| 1 | 1 | 50000 | 2026-03-01 09:00 | |
| 2 | 6 | 20000 | 2026-03-04 16:00 | ✅ |
| 2 | 4 | 50000 | 2026-03-03 11:00 | |
| 2 | 2 | 30000 | 2026-03-01 10:00 | |

**Hasil:** dua baris yang dicentang, yaitu customer 1 → payment id 5 (30000) dan customer 2 → payment id 6 (20000).

**`ORDER BY` menentukan baris mana yang diambil.** Kalau diganti `ORDER BY customer_id, amount DESC`, yang paling depan adalah payment **terbesar**, jadi hasilnya customer 1 → id 1 (50000) dan customer 2 → id 4 (50000).

Contoh lain dengan pola yang sama:

```sql
-- produk termahal di setiap kategori
SELECT DISTINCT ON (category) category, name, price  -- satu baris per kategori
FROM products
ORDER BY category, price DESC;  -- termahal di atas, jadi itu yang diambil
```

**Bedanya dengan `DISTINCT` biasa:** `DISTINCT` membuang baris yang **sama persis di semua kolom**. `SELECT DISTINCT customer_id FROM payments` memang memberi 1 dan 2, tapi tidak bisa ikut menampilkan `id`, `amount`, dan `created_at` dari payment terakhirnya. Kalau kolom itu ditambahkan, `DISTINCT` malah mengembalikan keenam baris, karena tidak ada dua baris yang sama persis.

**Aturan dan jebakan:**

- **Kolom di `DISTINCT ON (...)` harus menjadi kolom pertama di `ORDER BY`.** Kalau tidak, PostgreSQL menolak dengan error `SELECT DISTINCT ON expressions must match initial ORDER BY expressions`.
- **Selalu tulis kolom pengurut setelahnya** (`created_at DESC`, `price DESC`). Tanpa itu, baris yang diambil dari setiap kelompok tidak bisa ditebak.
- **Kalau bisa seri**, tambahkan kolom penentu, misalnya `ORDER BY customer_id, created_at DESC, id DESC`, supaya hasilnya selalu sama.
- **Hanya satu baris per kelompok.** Untuk "3 payment terakhir per customer", pakai `ROW_NUMBER()` (bab Window Function) atau `LATERAL ... LIMIT 3` (bab Relasi, Join, LATERAL & Array).

Di MySQL, `DISTINCT ON` tidak ada. Kasus ini ditulis dengan `ROW_NUMBER()` + subquery, jadi jauh lebih panjang. Versi GORM-nya ada di bab Tips & Trik Query, trik 5.

## Pembagian integer

Ini sumber bug yang sering terjadi saat pindah dari MySQL.

- **Di MySQL**, `5 / 2` = `2.5000`.
- **Di PostgreSQL**, `5 / 2` = **2**. Kalau angka bulat dibagi angka bulat, hasilnya juga angka bulat, dan sisa desimalnya dibuang.

```sql
SELECT 5 / 2;          -- 2   (integer dibagi integer = integer, dipotong ke arah nol: -5 / 2 = -2)
SELECT 5 / 2.0;        -- 2.5000000000000000
SELECT 5::numeric / 2; -- 2.5000000000000000
```

Contoh bug klasik: menghitung persentase dengan `COUNT(*) / total * 100`. Misalnya `30 / 120 * 100`. Di PostgreSQL, `30 / 120` = 0, jadi hasilnya selalu 0.

**Solusinya:** ubah (cast) salah satu angka ke `numeric`, misalnya `5::numeric / 2`, atau tulis `2.0` sebagai ganti `2`.

## Urutan eksekusi

Database tidak menjalankan query dari atas ke bawah sesuai tulisan. Urutan sebenarnya sama dengan MySQL:

```text
FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT
```

Perbedaannya ada di pemakaian alias:

- **Di MySQL**, alias dari `SELECT` boleh dipakai di `HAVING`.
- **Di PostgreSQL**, alias dari `SELECT` **tidak boleh** dipakai di `HAVING` maupun di `WHERE`. Alias hanya boleh di `ORDER BY` (dan di `GROUP BY` sebagai nama kolom output).

Alasannya terlihat dari urutan di atas: `WHERE` dan `HAVING` dijalankan **sebelum** `SELECT`, jadi alias-nya belum ada.
