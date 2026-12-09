Kadang kita perlu menyimpan data yang bentuknya tidak tetap. Contohnya `metadata` payment: ada yang punya `campaign`, ada yang punya `coupon`, ada yang tidak punya keduanya. Membuat kolom untuk setiap kemungkinan jadi repot. Untuk kasus seperti ini, PostgreSQL menyediakan tipe **JSON** dan **array**.

PostgreSQL punya dua tipe JSON, dan di praktik hampir selalu yang dipakai adalah **`JSONB`**. Cara mengambil dan mengubah datanya cukup berbeda dari fungsi `JSON_*` di MySQL, jadi bab ini membahasnya sambil membandingkan dengan MySQL.

## `JSON` vs `JSONB`

Bedanya ada di cara penyimpanan:

- `JSON` menyimpan **teks persis seperti yang dikirim**. Setiap kali dibaca, teksnya harus diurai (parse) ulang.
- `JSONB` mengurai teksnya **sekali saat disimpan**, lalu menyimpannya dalam format biner. Membaca dan mencari jadi jauh lebih cepat.

| | `JSON` | `JSONB` |
| --- | --- | --- |
| Penyimpanan | teks apa adanya | format biner yang sudah di-parse (diurai) |
| Spasi, urutan key, key duplikat | dipertahankan | dibuang (key duplikat: yang terakhir menang) |
| Kecepatan baca/query | lebih lambat (parse setiap kali) | **cepat** |
| Index GIN | tidak | **ya** |
| Operator `@>`, `?` | tidak | ya |

Contoh "key duplikat": kalau disimpan `{"a": 1, "a": 2}`, `JSONB` hanya menyimpan `{"a": 2}`.

Pakai `JSON` hanya kalau teks aslinya harus disimpan persis sampai ke spasinya. Contohnya payload webhook yang nanti dicek signature-nya, karena signature dihitung dari teks asli.

Contoh tabel dengan kolom `JSONB`, lalu dua cara mengisinya:

```sql
-- tabel payments dengan kolom metadata bertipe JSONB
CREATE TABLE payments (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    amount   NUMERIC(15,2) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'   -- kalau tidak diisi, metadata jadi objek kosong
);

-- isi metadata dengan menulis teks JSON langsung
INSERT INTO payments (amount, metadata)
VALUES (1000, '{"source": "web", "campaign": "summer", "tags": ["promo", "new"], "customer": {"city": "Jakarta"}}');

-- isi metadata dengan fungsi pembuat JSON, tanpa menulis teks JSON
INSERT INTO payments (amount, metadata)
VALUES (2500, jsonb_build_object('source', 'mobile', 'tags', jsonb_build_array('promo')));
```

## Membaca nilai

Ada dua jenis operator, dan bedanya penting:

- **Satu panah `->`**: hasilnya masih **JSON** (`"web"`, dengan tanda kutip). Dipakai kalau mau masuk lebih dalam lagi.
- **Dua panah `->>`**: hasilnya **teks biasa** (`web`). Dipakai untuk menampilkan atau membandingkan.

| Operator | Contoh | Hasil |
| --- | --- | --- |
| `->` | `metadata -> 'source'` | `"web"` (tipe `jsonb`) |
| `->>` | `metadata ->> 'source'` | `web` (tipe `text`) |
| `->` dengan angka | `metadata -> 'tags' -> 0` | `"promo"` (indeks array mulai **0**) |
| `#>` | `metadata #> '{customer,city}'` | `"Jakarta"` (jsonb) |
| `#>>` | `metadata #>> '{customer,city}'` | `Jakarta` (text) |
| subscript (PG 14+) | `metadata['customer']['city']` | `"Jakarta"` (jsonb) |

`#>` dan `#>>` dipakai untuk mengambil nilai yang bertingkat sekaligus. `'{customer,city}'` artinya "masuk ke `customer`, lalu ambil `city`".

Contoh mengambil beberapa nilai dari `metadata` sebagai kolom biasa:

```sql
-- tampilkan isi metadata sebagai kolom-kolom biasa
SELECT id,
       metadata ->> 'source'               AS source,
       metadata ->> 'campaign'             AS campaign,
       metadata #>> '{customer,city}'      AS city,   -- ambil customer.city
       (metadata ->> 'discount')::numeric  AS discount   -- ->> selalu text, cast untuk hitungan
FROM payments;
```

Perhatikan baris `discount`: hasil `->>` selalu teks. Kalau mau dihitung (dijumlah, dibandingkan sebagai angka), ubah dulu tipenya dengan `::numeric`.

Perbandingan dengan MySQL:

| MySQL | PostgreSQL |
| --- | --- |
| `col->'$.source'` | `col -> 'source'` |
| `col->>'$.source'` | `col ->> 'source'` |
| `col->>'$.customer.city'` | `col #>> '{customer,city}'` atau `col -> 'customer' ->> 'city'` |
| `'$.tags[0]'` | `col -> 'tags' -> 0` |

Di PostgreSQL, path ditulis **tanpa `$.`**. Operator `->>` terlihat sama di MySQL dan PostgreSQL, tapi isi di sebelah kanannya berbeda: MySQL memakai path `'$.source'`, PostgreSQL cukup nama key `'source'`.

## Filter berdasarkan isi

Ada beberapa cara mencari baris berdasarkan isi JSON:

- `->> 'key' = 'nilai'`: bandingkan satu key seperti kolom biasa.
- `@>` ("berisi"): apakah JSON-nya **memuat potongan JSON** ini. Bisa memakai index GIN, jadi cepat.
- `?`: apakah JSON-nya **punya key** ini (atau array-nya punya string ini).
- `@?`: pencarian dengan SQL/JSON path (lanjutan, jarang dipakai).

```sql
-- payment dengan campaign 'summer' (bandingkan satu key)
SELECT * FROM payments WHERE metadata ->> 'campaign' = 'summer';

-- @> "berisi": dokumen memuat potongan JSON ini (bisa memakai index GIN)
SELECT * FROM payments WHERE metadata @> '{"campaign": "summer"}';
SELECT * FROM payments WHERE metadata @> '{"tags": ["promo"]}';          -- array tags berisi "promo"
SELECT * FROM payments WHERE metadata @> '{"customer": {"city": "Jakarta"}}';   -- customer dari Jakarta

-- ? : punya key (atau elemen array string)
SELECT * FROM payments WHERE metadata ? 'campaign';   -- punya key campaign
SELECT * FROM payments WHERE metadata ?| ARRAY['campaign', 'coupon'];    -- punya salah satu
SELECT * FROM payments WHERE metadata ?& ARRAY['source', 'campaign'];    -- punya semua
SELECT * FROM payments WHERE metadata -> 'tags' ? 'promo';               -- array tags berisi "promo"

-- SQL/JSON path (PG 12+)
-- payment yang tags-nya berisi "promo"
SELECT * FROM payments WHERE metadata @? '$.tags[*] ? (@ == "promo")';
SELECT jsonb_path_query(metadata, '$.tags[*]') FROM payments;   -- ambil tiap elemen tags
```

Cara membaca `@>`: `metadata @> '{"campaign": "summer"}'` artinya "apakah di dalam `metadata` ada `campaign` yang nilainya `summer`?". Key lain di `metadata` tidak dipedulikan.

**Jebakan:** beberapa driver database memakai `?` sebagai tanda tempat parameter (placeholder), misalnya JDBC di Java. Di driver seperti itu, operator `?` milik JSONB bentrok, karena dikira tempat parameter. Solusinya, pakai fungsi `jsonb_exists(metadata, 'campaign')` atau operator `@>`.

## Mengubah JSONB

Untuk mengubah sebagian isi JSON, tidak perlu menimpa seluruh dokumen. Ada operator dan fungsi khusus:

| Cara | Contoh |
| --- | --- |
| set/ubah key | `jsonb_set(metadata, '{discount_code}', '"SAVE20"')` |
| set key bertingkat | `jsonb_set(metadata, '{customer,city}', '"Bandung"')` |
| sisipkan ke array | `jsonb_insert(metadata, '{tags,0}', '"vip"')` |
| gabung / timpa beberapa key | `metadata \|\| '{"source": "instagram", "coupon": "X"}'` |
| hapus key | `metadata - 'campaign'` |
| hapus beberapa key | `metadata - ARRAY['campaign', 'coupon']` |
| hapus path bertingkat | `metadata #- '{customer,city}'` |
| hapus elemen array | `metadata #- '{tags,0}'` |

Contoh pemakaiannya di `UPDATE`:

```sql
-- tambah atau timpa key source
UPDATE payments SET metadata = metadata || '{"source": "instagram"}' WHERE id = 1;
-- isi key discount_code dengan "SAVE20"
UPDATE payments SET metadata = jsonb_set(metadata, '{discount_code}', to_jsonb('SAVE20'::text)) WHERE id = 1;
UPDATE payments SET metadata = metadata - 'campaign' WHERE id = 1;   -- hapus key campaign

-- kolom yang mungkin NULL: mulai dari objek kosong
UPDATE payments SET metadata = COALESCE(metadata, '{}') || '{"source": "web"}' WHERE id = 2;

-- subscript assignment (PG 14+)
UPDATE payments SET metadata['source'] = '"web"' WHERE id = 3;   -- ubah source jadi "web"
```

Hal yang perlu diperhatikan:

- `||` menggabungkan dua JSON. Kalau key-nya sudah ada, nilainya ditimpa. Kalau belum ada, ditambahkan.
- Nilai baru di `jsonb_set` harus berupa **jsonb**, bukan teks biasa. Jadi string ditulis `'"SAVE20"'` (ada tanda kutip ganda di dalam tanda kutip tunggal) atau `to_jsonb('SAVE20'::text)`.
- Kolom yang bisa `NULL` perlu `COALESCE(metadata, '{}')`, karena `NULL || ...` hasilnya tetap `NULL`.
- Seperti di MySQL, lebih baik ubah satu key langsung di database daripada membaca seluruh JSON ke aplikasi, mengubahnya, lalu menyimpan ulang semuanya.

## Membongkar JSON jadi baris

Kadang isi JSON perlu diperlakukan seperti baris tabel. Contohnya menghitung berapa payment untuk setiap tag. Fungsi-fungsi di bawah mengubah array atau objek JSON menjadi baris, dan sebaliknya:

```sql
-- array → baris: satu baris per tag
SELECT p.id, tag
FROM payments p, jsonb_array_elements_text(p.metadata -> 'tags') AS tag;

-- objek → baris: satu baris per key/value
SELECT key, value FROM payments, jsonb_each_text(metadata) WHERE id = 1;

-- daftar key yang ada di metadata payment 1
SELECT jsonb_object_keys(metadata) FROM payments WHERE id = 1;

-- hitung jumlah payment per tag
SELECT tag, COUNT(*)
FROM payments, jsonb_array_elements_text(metadata -> 'tags') AS tag
GROUP BY tag;

-- baris → JSON (untuk API): semua payment jadi satu array JSON
SELECT jsonb_agg(jsonb_build_object('id', id, 'amount', amount)) FROM payments;
SELECT row_to_json(p) FROM payments p LIMIT 1;   -- satu baris jadi satu objek JSON
```

Contoh hasil "array → baris" untuk payment pertama (`tags: ["promo", "new"]`):

| id | tag |
| --- | --- |
| 1 | promo |
| 1 | new |

## Index JSONB

Tanpa index, mencari di kolom JSONB berarti PostgreSQL membuka setiap baris satu per satu. Ada dua jenis index yang bisa dipakai:

- **GIN**: index untuk mencari "isi" di dalam data (key, elemen array). Cocok untuk `@>` dan `?`.
- **B-Tree** pada satu key: index biasa, untuk satu key yang sering dicari dengan `=`, `<`, atau dipakai di `ORDER BY`.

```sql
-- GIN di seluruh kolom: mendukung @>, ?, ?|, ?&
CREATE INDEX idx_payments_metadata ON payments USING gin (metadata);

-- jsonb_path_ops: lebih kecil dan cepat, tapi hanya untuk @> (dan @?, @@)
CREATE INDEX idx_payments_metadata_path ON payments USING gin (metadata jsonb_path_ops);

-- B-Tree untuk satu key yang sering dicari dengan =, <, ORDER BY
CREATE INDEX idx_payments_source ON payments ((metadata ->> 'source'));
SELECT * FROM payments WHERE metadata ->> 'source' = 'web';   -- query ini memakai index di atas
```

**Jebakan:** bentuk query harus cocok dengan index-nya. Index GIN dipakai untuk `metadata @> '{"source":"web"}'`, tapi **tidak** dipakai untuk `metadata ->> 'source' = 'web'`. Untuk bentuk kedua, butuh index B-Tree pada `(metadata ->> 'source')` seperti contoh terakhir. Jadi pilih bentuk query yang sesuai dengan index yang ada.

## Array

Selain JSON, PostgreSQL juga punya tipe **array**: satu kolom berisi daftar nilai, misalnya `tags TEXT[]` berisi `{promo,new}`. MySQL tidak punya tipe ini.

Array dibahas juga di bab 8 (Relasi, Join, LATERAL & Array). Ringkasan operatornya:

| Operator / fungsi | Contoh | Arti |
| --- | --- | --- |
| `ARRAY[...]`, `'{a,b}'` | `ARRAY['promo','new']` | membuat array |
| `arr[1]` | `tags[1]` | elemen pertama (indeks mulai **1**) |
| `= ANY(arr)` | `'promo' = ANY(tags)` | berisi elemen ini |
| `@>` | `tags @> ARRAY['promo']` | berisi semua elemen ini |
| `&&` | `tags && ARRAY['promo','vip']` | punya minimal satu elemen yang sama |
| `\|\|` | `tags \|\| 'baru'::text` · `array_append(tags, 'baru')` | tambah elemen |
| `array_length(arr, 1)`, `cardinality(arr)` | | jumlah elemen |
| `unnest(arr)` | | array → baris |
| `array_agg(x)` | | baris → array |

Contoh pemakaian dari tabel di atas:

```sql
-- kolom tags TEXT[] di tabel products (lihat bab 8)
SELECT ARRAY['promo', 'new'];                                 -- buat array dengan ARRAY[...]
SELECT '{promo,new}'::text[];                                 -- buat array dari teks '{a,b}'
SELECT id, tags[1] AS first_tag FROM products;                -- elemen pertama (indeks mulai 1)
SELECT * FROM products WHERE 'promo' = ANY(tags);             -- punya tag promo
SELECT * FROM products WHERE tags @> ARRAY['promo'];          -- punya SEMUA tag yang disebut
SELECT * FROM products WHERE tags && ARRAY['promo', 'vip'];   -- punya minimal satu tag yang sama
UPDATE products SET tags = tags || 'baru'::text WHERE id = 5; -- tambah elemen di akhir array
SELECT id, array_length(tags, 1), cardinality(tags) FROM products;  -- jumlah elemen; array kosong memberi NULL dan 0
SELECT id, unnest(tags) AS tag FROM products;                 -- array jadi baris, satu baris per tag
SELECT array_agg(name ORDER BY name) FROM products;           -- baris jadi satu array nama produk
```

**Jebakan:** indeks array dimulai dari **1** (`tags[1]` = elemen pertama), sedangkan indeks array di dalam JSONB dimulai dari **0** (`metadata -> 'tags' -> 0` = elemen pertama).

## Kapan JSONB, array, atau kolom biasa

Panduannya sama dengan MySQL:

| Jenis data | Pakai |
| --- | --- |
| selalu ada, sering difilter, di-join, atau butuh constraint (`NOT NULL`, `UNIQUE`, foreign key) | **kolom biasa** |
| atribut opsional yang berbeda-beda, atau payload dari sistem luar | **JSONB** |
| daftar nilai sederhana tanpa atribut tambahan (misalnya daftar tag) | **array** |

Bedanya dengan MySQL: di PostgreSQL, JSONB dan array bisa diberi index GIN, jadi tetap cepat saat difilter.
