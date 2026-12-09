Kadang ada data yang bentuknya **beda-beda di setiap baris**. Contohnya `metadata` payment: payment dari web punya `campaign`, payment dari aplikasi punya `device`, payment lain punya `tags`. Kalau setiap kemungkinan dibuatkan kolom sendiri, tabelnya penuh kolom yang kebanyakan kosong.

Untuk kasus seperti ini, MySQL punya kolom bertipe `JSON`. Isinya dokumen JSON, misalnya `{"source": "web", "tags": ["promo"]}`. MySQL **mengecek apakah JSON-nya valid** saat insert. Cocok untuk `metadata` payment, pengaturan user, atau payload (data kiriman) dari pihak ketiga yang disimpan apa adanya.

## Membuat dan mengisi

Contoh tabel dengan kolom JSON, lalu dua cara mengisinya:

```sql
-- versi ringkas tabel payments, kolom lain dihilangkan
CREATE TABLE payments (
    id       BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    amount   DECIMAL(15,2) NOT NULL,
    metadata JSON                    -- kolom JSON, isinya dicek valid saat insert
);

-- isi JSON sebagai teks biasa
INSERT INTO payments (amount, metadata)
VALUES (1000, '{"source": "web", "campaign": "summer", "tags": ["promo", "new"]}');

-- membangun JSON dengan fungsi (aman dari salah kutip)
INSERT INTO payments (amount, metadata)
VALUES (2500, JSON_OBJECT('source', 'mobile', 'tags', JSON_ARRAY('promo')));
```

Ada dua cara mengisi:

- Menulis JSON sebagai teks biasa (insert pertama). Hati-hati dengan tanda kutip.
- Membangun JSON dengan fungsi `JSON_OBJECT` dan `JSON_ARRAY` (insert kedua). Lebih aman, karena tanda kutipnya diurus MySQL.

JSON yang tidak valid ditolak dengan error `Invalid JSON text`.

## Path JSON: menunjuk bagian tertentu

Untuk membaca atau mengubah sebagian isi JSON, kita perlu "alamat" bagian itu. Alamat ini disebut **path**. Path selalu diawali `$`, yang artinya seluruh dokumen.

Misalnya dokumennya:

```text
{"source": "web", "customer": {"city": "Jakarta"}, "tags": ["promo", "new"]}
```

| Path | Menunjuk ke | Hasil dari contoh di atas |
| --- | --- | --- |
| `$` | seluruh dokumen | seluruh JSON |
| `$.source` | key `source` | `"web"` |
| `$.customer.city` | key bertingkat (key di dalam key) | `"Jakarta"` |
| `$.tags[0]` | elemen pertama array (mulai dari 0) | `"promo"` |
| `$.tags[last]` | elemen terakhir array | `"new"` |
| `$."key with space"` | key yang mengandung spasi | – |

Contoh pemakaian dari tabel di atas:

```sql
-- simpan dokumen contoh di variabel @doc
SET @doc = '{"source": "web", "customer": {"city": "Jakarta"}, "tags": ["promo", "new"]}';

-- ambil nilai di setiap path (JSON_EXTRACT dibahas di bawah)
SELECT
    JSON_EXTRACT(@doc, '$.customer.city')    AS city,       -- "Jakarta"
    JSON_EXTRACT(@doc, '$.tags[0]')          AS first_tag,  -- "promo"
    JSON_EXTRACT(@doc, '$.tags[last]')       AS last_tag,   -- "new"
    JSON_EXTRACT(@doc, '$."key with space"') AS spaced;     -- NULL, key ini tidak ada
```

## Membaca nilai

Dua cara mengambil nilai `source` dari kolom `metadata`:

```sql
-- ambil source dari metadata, versi fungsi lengkap
SELECT
    id,
    JSON_EXTRACT(metadata, '$.source')                 AS source_json,  -- "web" (dengan tanda kutip)
    JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.source'))   AS source        -- web
FROM payments;

-- sama, versi singkat dengan operator -> dan ->>
SELECT
    metadata->'$.source'  AS source_json,   -- sama dengan JSON_EXTRACT
    metadata->>'$.source' AS source         -- sama dengan JSON_UNQUOTE(JSON_EXTRACT(...))
FROM payments
WHERE metadata IS NOT NULL;               -- lewati baris tanpa metadata
```

Ada dua bentuk hasil:

- **`->`** (atau `JSON_EXTRACT`) mengembalikan **nilai JSON**. Kalau isinya teks, tanda kutipnya ikut: `"web"`.
- **`->>`** (atau `JSON_UNQUOTE(JSON_EXTRACT(...))`) mengembalikan **teks biasa**, tanpa tanda kutip: `web`.

Gampangnya: hampir selalu pakai `->>` untuk ditampilkan atau dibandingkan dengan string. Kalau pakai `->`, perbandingan dengan `'web'` bisa gagal karena hasilnya masih `"web"` (dengan kutip).

## Filter berdasarkan isi JSON

Isi JSON bisa dipakai di `WHERE` dan `GROUP BY` seperti kolom biasa:

```sql
-- payment dari campaign summer
SELECT * FROM payments WHERE metadata->>'$.campaign' = 'summer';

-- array tags berisi "promo" (argumen kedua harus JSON valid, jadi string pakai tanda kutip ganda)
SELECT * FROM payments WHERE JSON_CONTAINS(metadata, '"promo"', '$.tags');

-- sama: tags berisi "promo", cara singkat (MySQL 8.0.17+)
SELECT * FROM payments WHERE 'promo' MEMBER OF (metadata->'$.tags');

-- payment yang punya key campaign
SELECT * FROM payments WHERE JSON_CONTAINS_PATH(metadata, 'one', '$.campaign');

-- jumlah dan total amount per source
SELECT metadata->>'$.source' AS source, COUNT(*), SUM(amount)
FROM payments
GROUP BY source;
```

Penjelasan singkat setiap contoh:

- **`metadata->>'$.campaign' = 'summer'`**: ambil nilai `campaign`, bandingkan dengan teks.
- **`JSON_CONTAINS`**: cek apakah array `tags` berisi `"promo"`. Argumen keduanya harus JSON valid, jadi teks ditulis dengan kutip ganda di dalam kutip tunggal: `'"promo"'`.
- **`MEMBER OF`** (MySQL 8.0.17+): cara yang lebih singkat untuk cek isi array.
- **`JSON_CONTAINS_PATH`**: cek apakah key-nya **ada** (nilainya apa pun). `'one'` artinya cukup salah satu path yang ada.
- Nilai JSON juga bisa dipakai di `GROUP BY`, seperti contoh statistik per source.

## Fungsi untuk melihat struktur

| Fungsi | Contoh hasil |
| --- | --- |
| `JSON_KEYS(doc)` | `["tags", "source", "campaign"]` |
| `JSON_LENGTH(doc, '$.tags')` | `2` |
| `JSON_TYPE(doc->'$.tags')` | `ARRAY` |
| `JSON_VALID(str)` | `1` kalau string adalah JSON valid |
| `JSON_PRETTY(doc)` | JSON yang diformat rapi |

Contoh pemakaian dari tabel di atas:

```sql
-- lihat struktur metadata payment 1
SELECT
    JSON_KEYS(metadata)             AS key_list,   -- daftar key level atas
    JSON_LENGTH(metadata, '$.tags') AS tag_count,  -- jumlah elemen tags
    JSON_TYPE(metadata->'$.tags')   AS tags_type,  -- ARRAY
    JSON_PRETTY(metadata)           AS pretty      -- JSON yang rapi
FROM payments WHERE id = 1;

-- cek apakah teks adalah JSON valid sebelum disimpan
SELECT JSON_VALID('{"source": "web"}') AS valid_json,    -- 1
       JSON_VALID('{source: web}')     AS invalid_json;  -- 0
```

## Mengubah JSON

Penting: fungsi-fungsi di bawah **tidak langsung mengubah kolom**. Fungsi ini hanya **menghasilkan dokumen JSON baru**. Supaya tersimpan, pakai di dalam `UPDATE ... SET metadata = JSON_SET(...)`.

| Fungsi | Kalau path sudah ada | Kalau path belum ada |
| --- | --- | --- |
| `JSON_SET(doc, path, val, ...)` | diganti | ditambah |
| `JSON_INSERT(doc, path, val)` | **dibiarkan** | ditambah |
| `JSON_REPLACE(doc, path, val)` | diganti | **dibiarkan** |
| `JSON_REMOVE(doc, path)` | dihapus | – |
| `JSON_ARRAY_APPEND(doc, path, val)` | tambahkan ke akhir array | – |

Gampangnya: `JSON_SET` = "isi, apa pun kondisinya". `JSON_INSERT` = "isi hanya kalau belum ada". `JSON_REPLACE` = "isi hanya kalau sudah ada".

Contoh pemakaiannya di `SELECT` dan `UPDATE`:

```sql
-- lihat hasilnya dulu tanpa menyimpan
SELECT JSON_SET(metadata, '$.discount_code', 'SAVE20', '$.source', 'instagram')
FROM payments WHERE id = 1;

-- simpan discount_code ke metadata payment 1
UPDATE payments
SET metadata = JSON_SET(metadata, '$.discount_code', 'SAVE20')
WHERE id = 1;

-- hapus key campaign
UPDATE payments SET metadata = JSON_REMOVE(metadata, '$.campaign') WHERE id = 1;

-- tambah 'vip' ke akhir array tags
UPDATE payments SET metadata = JSON_ARRAY_APPEND(metadata, '$.tags', 'vip') WHERE id = 1;

-- tambah retry_count = 0 hanya kalau key-nya belum ada
UPDATE payments SET metadata = JSON_INSERT(metadata, '$.retry_count', 0) WHERE id = 1;

-- ganti source hanya kalau key-nya sudah ada
UPDATE payments SET metadata = JSON_REPLACE(metadata, '$.source', 'instagram') WHERE id = 1;

-- metadata masih NULL? JSON_SET(NULL, ...) menghasilkan NULL. Mulai dari objek kosong:
UPDATE payments
SET metadata = JSON_SET(COALESCE(metadata, JSON_OBJECT()), '$.source', 'web')
WHERE id = 2;
```

**Jebakan:** kalau kolomnya masih `NULL`, `JSON_SET(NULL, ...)` hasilnya tetap `NULL`, jadi tidak ada yang tersimpan. Solusinya ada di contoh terakhir: mulai dari objek kosong dengan `COALESCE(metadata, JSON_OBJECT())`.

### Update JSON yang aman

- Ubah **satu key** dengan `JSON_SET`/`JSON_REMOVE` di dalam `UPDATE`. Jangan membaca seluruh JSON ke aplikasi, mengubahnya di kode, lalu menulis ulang semuanya. Kalau ada request lain yang mengubah JSON yang sama di antara baca dan tulis itu, perubahannya akan tertimpa dan hilang.
- Kalau perubahan bergantung pada nilai lama, lakukan di dalam transaksi dengan `SELECT ... FOR UPDATE` (bab Transaction & Locking).
- Batasi dengan `WHERE id = ...` dan cek jumlah baris yang berubah.

## Index untuk kolom JSON (lanjutan)

**Index** adalah struktur bantu yang membuat pencarian cepat, seperti daftar isi di buku. Masalahnya, kolom JSON **tidak bisa di-index langsung** dengan index biasa. Jadi query seperti `WHERE metadata->>'$.source' = 'web'` harus memeriksa semua baris satu per satu.

Solusinya: buat **generated column**, yaitu kolom yang nilainya otomatis dihitung dari kolom lain. Ambil key yang sering dicari menjadi kolom sendiri, lalu index kolom itu:

```sql
-- kolom source dihitung otomatis dari JSON, lalu di-index
ALTER TABLE payments
    ADD COLUMN source VARCHAR(20) GENERATED ALWAYS AS (metadata->>'$.source') VIRTUAL,
    ADD INDEX idx_payments_source (source);  -- supaya pencarian source cepat

SELECT * FROM payments WHERE source = 'web';  -- memakai index
```

`VIRTUAL` artinya nilainya tidak disimpan terpisah, tapi dihitung saat dibaca. Query cukup memakai kolom `source` seperti kolom biasa.

MySQL 8.0.13+ juga mendukung **functional index**, yaitu index langsung dari sebuah ekspresi, tanpa kolom tambahan:

```sql
-- index langsung dari nilai campaign di JSON
CREATE INDEX idx_payments_campaign
ON payments ((CAST(metadata->>'$.campaign' AS CHAR(30)) COLLATE utf8mb4_bin));
```

Kekurangannya: ekspresi di query harus **sama persis** dengan ekspresi di index supaya index terpakai. Karena itu generated column biasanya lebih mudah dirawat.

Untuk **array** JSON (misalnya `tags`), MySQL 8.0.17+ punya **multi-valued index**, yaitu index yang mencatat setiap elemen array. Index ini dipakai oleh `MEMBER OF`, `JSON_CONTAINS`, dan `JSON_OVERLAPS`:

```sql
-- index setiap elemen array tags
ALTER TABLE payments ADD INDEX idx_payments_tags ((CAST(metadata->'$.tags' AS CHAR(20) ARRAY)));

SELECT * FROM payments WHERE 'promo' MEMBER OF (metadata->'$.tags');  -- memakai index
```

## Kapan JSON, kapan kolom biasa

| Pakai kolom biasa | Pakai JSON |
| --- | --- |
| data selalu ada dan bentuknya tetap | atribut opsional yang berbeda per baris |
| sering difilter, di-join, atau diagregasi | lebih sering dibaca utuh daripada difilter |
| butuh constraint (`NOT NULL`, FK, `CHECK`) | payload eksternal yang disimpan apa adanya |

Kalau sebuah key JSON mulai sering dipakai di `WHERE` atau `JOIN`, itu tanda key tersebut sebaiknya dijadikan kolom sendiri.

**Gampangnya:** JSON untuk data "tambahan" yang bentuknya bebas. Data inti yang sering dicari tetap jadi kolom biasa.
