Dasar `SELECT` di PostgreSQL sama dengan MySQL. Bab ini hanya membahas yang berbeda:

- perbandingan teks **peka huruf besar-kecil** (`'Mouse'` tidak sama dengan `'mouse'`)
- `ILIKE` dan regex untuk mencari teks
- `DISTINCT ON` untuk mengambil satu baris per kelompok (bab 16)
- `NULLS FIRST/LAST` untuk mengatur posisi NULL saat diurutkan
- cara menulis `LIMIT`

Fitur khusus PostgreSQL yang berkaitan dengan bab ini, yaitu `DISTINCT ON`, dibahas di bab 16 (Fitur Khusus PostgreSQL).

## Memilih kolom dan alias

Dasarnya sama dengan MySQL. Baca di [MySQL bab 4, Select, Where, Order & Limit](#mysql--select), bagian *Memilih kolom dan alias*.

Yang berbeda di PostgreSQL:

- Alias adalah nama (identifier). Di PostgreSQL nama memakai tanda kutip **ganda**. Jadi kalau alias mengandung spasi atau huruf besar, tulis `"Harga Jual"`.
- Kutip tunggal untuk alias error di PostgreSQL, padahal di MySQL boleh.

```sql
SELECT price AS "Harga Jual" FROM products;  -- benar
SELECT price AS 'Harga' FROM products;       -- error di PostgreSQL
```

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

Pencarian `LIKE '%kata%'` dan `ILIKE '%kata%'` bisa dipercepat dengan index trigram (extension `pg_trgm`, dibahas di bab 16). Di MySQL, pencarian dengan `%` di depan tidak bisa dibantu index biasa.

## `NULL`

Dasarnya sama dengan MySQL. Baca di [MySQL bab 4, Select, Where, Order & Limit](#mysql--select), bagian *`NULL`*.

Yang berbeda di PostgreSQL:

- Untuk membandingkan dua nilai yang mungkin NULL, pakai `IS [NOT] DISTINCT FROM`, bukan `<=>` seperti di MySQL. Lihat tabel di bagian `WHERE`.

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

## `DISTINCT`

Dasarnya sama dengan MySQL. Baca di [MySQL bab 4, Select, Where, Order & Limit](#mysql--select), bagian *`DISTINCT`*.

Yang berbeda di PostgreSQL:

- Untuk mengambil satu baris utuh per kelompok (misalnya payment terakhir setiap customer), PostgreSQL punya `DISTINCT ON`, dibahas di bab 16.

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

Dasarnya sama dengan MySQL. Baca di [MySQL bab 4, Select, Where, Order & Limit](#mysql--select), bagian *Urutan penulisan vs urutan eksekusi*.

Yang berbeda di PostgreSQL:

- Alias dari `SELECT` **tidak boleh** dipakai di `WHERE` maupun di `HAVING`. MySQL membolehkan alias di `HAVING`, PostgreSQL tidak.
- Alias hanya boleh di `ORDER BY`, dan di `GROUP BY` sebagai nama kolom output.
- Jadi di `HAVING`, tulis ulang ekspresinya. Contoh: `HAVING COUNT(*) > 5`, bukan `HAVING total > 5`.
