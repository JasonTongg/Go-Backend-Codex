Ringkasan syntax SQL PostgreSQL untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di halaman ini sudah dijalankan di PostgreSQL 16 dengan data contoh di bawah dan setting `TimeZone = 'Asia/Jakarta'`. Setiap kartu dihitung dari data awal ini, jadi kartu yang mengubah data tidak memengaruhi kartu lain. Hasil ditulis singkat sebagai komentar `-- hasil:`.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Membuat dan menyimpan data",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Membuat kolom ID otomatis",
          "q": "ID-nya seperti apa?",
          "options": [
            {
              "label": "Angka urut cara lama",
              "cards": [
                "Kolom ID otomatis / SERIAL / BIGSERIAL"
              ]
            },
            {
              "label": "Angka urut standar SQL, tidak boleh diisi manual",
              "cards": [
                "Kolom ID otomatis / IDENTITY ALWAYS ★"
              ]
            },
            {
              "label": "Angka urut standar SQL, boleh diisi manual",
              "cards": [
                "Kolom ID otomatis / IDENTITY BY DEFAULT"
              ]
            },
            {
              "label": "Kode acak yang unik",
              "hint": "UUID",
              "cards": [
                "Kolom ID otomatis / UUID dengan gen_random_uuid()"
              ]
            }
          ]
        },
        {
          "label": "Menyimpan baris baru",
          "q": "Datanya dari mana?",
          "options": [
            {
              "label": "Banyak baris yang ditulis langsung",
              "cards": [
                "Insert dan upsert / Banyak baris sekaligus ★"
              ]
            },
            {
              "label": "Dari hasil query lain",
              "cards": [
                "Insert dan upsert / INSERT … SELECT"
              ]
            }
          ]
        },
        {
          "label": "Menyimpan, tapi datanya mungkin sudah ada",
          "q": "Kalau sudah ada, mau diapakan?",
          "options": [
            {
              "label": "Dilewati saja, tanpa error",
              "cards": [
                "Insert dan upsert / ON CONFLICT DO NOTHING"
              ]
            },
            {
              "label": "Nilainya diperbarui",
              "q": "Perbaruinya bagaimana?",
              "options": [
                {
                  "label": "Cara standar",
                  "hint": "Upsert",
                  "cards": [
                    "Insert dan upsert / ON CONFLICT DO UPDATE ★"
                  ]
                },
                {
                  "label": "Hanya kalau ada yang berubah",
                  "cards": [
                    "Insert dan upsert / Update hanya kalau berubah"
                  ]
                },
                {
                  "label": "Konflik ditentukan lewat nama constraint",
                  "cards": [
                    "Insert dan upsert / ON CONFLICT ON CONSTRAINT"
                  ]
                },
                {
                  "label": "Tabelnya punya unique index sebagian",
                  "cards": [
                    "Insert dan upsert / Upsert ke partial unique index"
                  ]
                }
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mengubah atau menghapus data",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Mengubah data",
          "q": "Mengubahnya bagaimana?",
          "options": [
            {
              "label": "Nilainya diambil dari tabel lain",
              "cards": [
                "Update dan delete / UPDATE … FROM ★"
              ]
            },
            {
              "label": "Nilai berbeda untuk tiap baris dalam satu query",
              "cards": [
                "Update dan delete / UPDATE dengan CASE"
              ]
            },
            {
              "label": "Mengurangi stok tanpa bentrok",
              "hint": "Atomik",
              "cards": [
                "Update dan delete / Kurangi stok secara atomik ★"
              ]
            },
            {
              "label": "Melihat nilai lama dan baru setelah diubah",
              "hint": "RETURNING",
              "cards": [
                "Update dan delete / Lihat nilai lama dan baru"
              ]
            }
          ]
        },
        {
          "label": "Menghapus data",
          "q": "Menghapusnya bagaimana?",
          "options": [
            {
              "label": "Berdasarkan data di tabel lain",
              "cards": [
                "Update dan delete / DELETE … USING"
              ]
            },
            {
              "label": "Memindahkan data ke tabel lain sambil menghapus",
              "cards": [
                "Update dan delete / Pindah data dengan writable CTE ★"
              ]
            },
            {
              "label": "Mengosongkan seluruh tabel",
              "cards": [
                "Update dan delete / TRUNCATE vs DELETE"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mencari dan memfilter data",
      "q": "Memfilter berdasarkan apa?",
      "options": [
        {
          "label": "Teks atau daftar nilai",
          "q": "Mencarinya bagaimana?",
          "options": [
            {
              "label": "Teks tanpa peduli huruf besar-kecil",
              "cards": [
                "Filter dengan WHERE / ILIKE ★",
                "Filter dengan WHERE / lower() = lower()"
              ]
            },
            {
              "label": "Teks yang cocok dengan pola",
              "hint": "Regex",
              "cards": [
                "Filter dengan WHERE / Regex ~*"
              ]
            },
            {
              "label": "Nilai yang cocok dengan salah satu isi daftar",
              "cards": [
                "Filter dengan WHERE / = ANY(array) ★"
              ]
            }
          ]
        },
        {
          "label": "Nilai kosong (NULL)",
          "q": "Mau melakukan apa?",
          "options": [
            {
              "label": "Membandingkan dua nilai yang bisa NULL",
              "cards": [
                "Filter dengan WHERE / IS DISTINCT FROM"
              ]
            },
            {
              "label": "Mengganti NULL, atau mengubah nilai jadi NULL",
              "cards": [
                "Filter dengan WHERE / COALESCE dan NULLIF"
              ]
            }
          ]
        },
        {
          "label": "Data yang tidak punya pasangan",
          "q": "Mau cara yang mana?",
          "options": [
            {
              "label": "Cara yang disarankan",
              "cards": [
                "Data yang tidak punya pasangan / NOT EXISTS ★"
              ]
            },
            {
              "label": "Cara dengan JOIN",
              "cards": [
                "Data yang tidak punya pasangan / LEFT JOIN … IS NULL"
              ]
            },
            {
              "label": "Cara yang menjebak karena NULL",
              "cards": [
                "Data yang tidak punya pasangan / NOT IN (jebakan NULL)"
              ]
            },
            {
              "label": "Selisih dua hasil query",
              "cards": [
                "Data yang tidak punya pasangan / EXCEPT"
              ]
            }
          ]
        },
        {
          "label": "Tanggal dan waktu",
          "q": "Mau melakukan apa?",
          "options": [
            {
              "label": "Memfilter rentang tanggal dengan aman",
              "cards": [
                "Tanggal dan waktu / Rentang setengah terbuka ★",
                "Tanggal dan waktu / ::date dan BETWEEN"
              ]
            },
            {
              "label": "Merekap per bulan",
              "cards": [
                "Tanggal dan waktu / date_trunc per bulan ★"
              ]
            },
            {
              "label": "Menampilkan bulan yang kosong juga",
              "cards": [
                "Tanggal dan waktu / generate_series untuk bulan kosong"
              ]
            },
            {
              "label": "Menambah atau mengurangi waktu",
              "cards": [
                "Tanggal dan waktu / Hitung dengan interval"
              ]
            },
            {
              "label": "Bingung soal zona waktu",
              "cards": [
                "Tanggal dan waktu / timestamptz vs timestamp"
              ]
            }
          ]
        },
        {
          "label": "JSONB dan array",
          "q": "Mau melakukan apa?",
          "options": [
            {
              "label": "Mengambil nilai dari JSONB",
              "cards": [
                "JSONB dan array / ->, ->>, dan #>>"
              ]
            },
            {
              "label": "Mencari baris yang JSONB-nya berisi sesuatu",
              "cards": [
                "JSONB dan array / @> (berisi) ★",
                "JSONB dan array / ? (key ada)"
              ]
            },
            {
              "label": "Mengubah isi JSONB",
              "cards": [
                "JSONB dan array / jsonb_set, ||, dan -"
              ]
            },
            {
              "label": "Mencari di dalam array",
              "cards": [
                "JSONB dan array / Cari di array"
              ]
            },
            {
              "label": "Mengubah atau menguraikan array",
              "cards": [
                "JSONB dan array / Ubah dan uraikan array"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menghitung dan merekap",
      "q": "Apa yang ingin dilakukan?",
      "options": [
        {
          "label": "Menghitung dan merekap angka",
          "q": "Rekapnya seperti apa?",
          "options": [
            {
              "label": "Menghitung jumlah baris atau nilai",
              "cards": [
                "Agregasi / COUNT(*), COUNT(kolom), COUNT(DISTINCT)"
              ]
            },
            {
              "label": "Rekap per kelompok, lalu saring hasilnya",
              "cards": [
                "Agregasi / GROUP BY + HAVING"
              ]
            },
            {
              "label": "Beberapa angka bersyarat dalam satu query",
              "cards": [
                "Agregasi / FILTER ★",
                "Agregasi / SUM(CASE …)"
              ]
            },
            {
              "label": "Menggabung teks atau nilai dari banyak baris",
              "cards": [
                "Agregasi / string_agg dan array_agg"
              ]
            },
            {
              "label": "Ditambah baris subtotal dan total",
              "cards": [
                "Agregasi / ROLLUP + GROUPING"
              ]
            }
          ]
        },
        {
          "label": "Mengambil baris teratas per kelompok",
          "q": "Berapa baris per kelompok?",
          "options": [
            {
              "label": "Satu baris saja",
              "cards": [
                "Satu atau N baris per kelompok / DISTINCT ON ★"
              ]
            },
            {
              "label": "Beberapa baris, urut dengan nomor",
              "cards": [
                "Satu atau N baris per kelompok / ROW_NUMBER() ★"
              ]
            },
            {
              "label": "Beberapa baris, dengan subquery per kelompok",
              "cards": [
                "Satu atau N baris per kelompok / LATERAL"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Membagi hasil per halaman",
      "q": "Datanya sebesar apa?",
      "options": [
        {
          "label": "Kecil, atau perlu lompat ke halaman tertentu",
          "cards": [
            "Pagination / LIMIT + OFFSET"
          ]
        },
        {
          "label": "Besar, dan data seri di batas halaman ikut tampil",
          "cards": [
            "Pagination / FETCH FIRST … WITH TIES"
          ]
        },
        {
          "label": "Besar, dengan infinite scroll",
          "hint": "Keyset",
          "cards": [
            "Pagination / Keyset dengan row comparison ★"
          ]
        }
      ]
    },
    {
      "label": "Menulis query bertahap (CTE)",
      "q": "Untuk apa?",
      "options": [
        {
          "label": "Memecah query panjang jadi bagian yang rapi",
          "cards": [
            "CTE / WITH biasa ★"
          ]
        },
        {
          "label": "Mengatur apakah bagiannya dihitung sekali atau digabung",
          "cards": [
            "CTE / MATERIALIZED / NOT MATERIALIZED"
          ]
        },
        {
          "label": "Data berjenjang, seperti pohon kategori",
          "cards": [
            "CTE / WITH RECURSIVE"
          ]
        }
      ]
    },
    {
      "label": "Mengunci baris dan antrean",
      "q": "Mengunci untuk apa?",
      "options": [
        {
          "label": "Membaca lalu mengubah, tanpa bentrok",
          "cards": [
            "Lock / FOR UPDATE"
          ]
        },
        {
          "label": "Tidak mau menunggu lama kalau terkunci",
          "cards": [
            "Lock / NOWAIT dan lock_timeout"
          ]
        },
        {
          "label": "Antrean job, lewati baris yang sedang dikunci",
          "cards": [
            "Lock / SKIP LOCKED ★"
          ]
        },
        {
          "label": "Mengunci sesuatu yang bukan baris",
          "cards": [
            "Lock / Advisory lock"
          ]
        }
      ]
    },
    {
      "label": "Mempercepat query",
      "q": "Masalahnya apa?",
      "options": [
        {
          "label": "Query lambat, perlu index",
          "q": "Index untuk apa?",
          "options": [
            {
              "label": "Filter dan urutan memakai beberapa kolom",
              "cards": [
                "Index dan EXPLAIN / Composite index ★"
              ]
            },
            {
              "label": "Hanya sebagian baris yang sering dicari",
              "cards": [
                "Index dan EXPLAIN / Partial index"
              ]
            },
            {
              "label": "Mencari dengan hasil fungsi, misalnya lower()",
              "cards": [
                "Index dan EXPLAIN / Expression index"
              ]
            },
            {
              "label": "Ingin tanpa membaca tabel",
              "cards": [
                "Index dan EXPLAIN / INCLUDE (covering index)"
              ]
            },
            {
              "label": "Mencari isi kolom JSONB",
              "cards": [
                "Index dan EXPLAIN / GIN untuk JSONB"
              ]
            }
          ]
        },
        {
          "label": "Ingin tahu kenapa query lambat",
          "cards": [
            "Index dan EXPLAIN / EXPLAIN ANALYZE ★"
          ]
        }
      ]
    }
  ]
}
```

## Tabel yang dipakai

```sql
CREATE TABLE users (
    id    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,      -- nama constraint otomatis: users_email_key
    city  TEXT                       -- boleh NULL
);

CREATE TABLE products (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name     TEXT NOT NULL,
    category TEXT,
    price    NUMERIC(12,2) NOT NULL,
    stock    INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    tags     TEXT[] NOT NULL DEFAULT '{}'   -- array teks
);

CREATE TABLE orders (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id    BIGINT REFERENCES users (id),  -- NULL = pembeli tamu tanpa akun
    total      NUMERIC(12,2) NOT NULL,
    status     TEXT NOT NULL,                 -- paid, cancelled, pending
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE payments (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders (id),
    amount   NUMERIC(15,2) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'
);

CREATE TABLE jobs (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    status     TEXT NOT NULL DEFAULT 'pending',
    started_at TIMESTAMPTZ
);

CREATE TABLE categories (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    parent_id BIGINT REFERENCES categories (id),   -- NULL = kategori paling atas
    name      TEXT NOT NULL
);
```

`users`

| id | name | email | city |
| --- | --- | --- | --- |
| 1 | Ani | ani@mail.com | Jakarta |
| 2 | Budi | budi@mail.com | Bandung |
| 3 | Citra | citra@mail.com | NULL |
| 4 | Dodi | dodi@mail.com | Jakarta |

`products`

| id | name | category | price | stock | tags |
| --- | --- | --- | --- | --- | --- |
| 1 | Mouse Wireless | elektronik | 150000 | 10 | {promo,new} |
| 2 | Keyboard | elektronik | 300000 | 0 | {promo} |
| 3 | Mie Ayam | makanan | 15000 | 50 | {} |
| 4 | Bakso Urat | makanan | 20000 | 5 | {new} |
| 5 | Kopi Susu | minuman | 18000 | 30 | {promo} |

`orders`

| id | user_id | total | status | created_at |
| --- | --- | --- | --- | --- |
| 1 | 1 | 50000 | paid | 2026-01-05 10:00 |
| 2 | 1 | 120000 | paid | 2026-01-20 14:00 |
| 3 | 2 | 75000 | cancelled | 2026-01-20 09:00 |
| 4 | 2 | 200000 | paid | 2026-03-02 11:00 |
| 5 | NULL | 30000 | pending | 2026-03-15 16:00 |
| 6 | 3 | 90000 | paid | 2026-03-31 23:30 |

`payments`

| id | order_id | amount | metadata |
| --- | --- | --- | --- |
| 1 | 1 | 50000 | `{"method": "ewallet", "provider": "gopay", "customer": {"city": "Jakarta"}, "tags": ["promo"]}` |
| 2 | 2 | 120000 | `{"method": "card", "bank": "BCA", "customer": {"city": "Bandung"}}` |
| 3 | 4 | 200000 | `{"method": "ewallet", "provider": "ovo", "tags": ["promo", "new"]}` |
| 4 | 6 | 90000 | `{"method": "transfer", "bank": "BCA"}` |

`jobs`

| id | status | started_at |
| --- | --- | --- |
| 1 | pending | NULL |
| 2 | pending | NULL |
| 3 | pending | NULL |

`categories`

| id | parent_id | name |
| --- | --- | --- |
| 1 | NULL | Makanan |
| 2 | 1 | Mie |
| 3 | 2 | Mie Kuah |
| 4 | 1 | Bakso |
| 5 | NULL | Minuman |

Jam di `orders.created_at` adalah jam WIB (`+07`). Bulan Februari sengaja tidak punya order, dan order 6 sengaja dibuat jam 23:30 di hari terakhir bulan Maret.

## Kolom ID otomatis

**Kegunaan:** membuat kolom `id` yang terisi sendiri saat insert, misalnya id user, id order, atau id produk. Di MySQL cukup `AUTO_INCREMENT`, di PostgreSQL ada beberapa pilihan.

<div class="versions">

#### SERIAL / BIGSERIAL

Cara lama yang masih banyak ditemui di tutorial dan tabel lama.

- `SERIAL` = kolom `INTEGER` + sequence (mesin nomor urut) bernama `nama_tabel_id_seq` + `DEFAULT nextval(...)`. `BIGSERIAL` sama, tapi kolomnya `BIGINT`.
- `SERIAL` bukan tipe sungguhan. Di `\d categories_old` kolomnya terlihat sebagai `integer` dengan default `nextval('categories_old_id_seq'::regclass)`.
- Id manual tetap diterima tanpa peringatan, tapi sequence tidak ikut maju.

**Pakai kalau:** merawat tabel lama yang sudah memakai `SERIAL`. Tidak perlu diganti kalau sudah jalan.

**Hati-hati:** setelah id diisi manual (misalnya hasil import), insert berikutnya bisa bentrok dengan id yang sudah ada. Samakan sequence dengan `setval(...)` setelah import.

```sql
CREATE TABLE categories_old
  (id SERIAL PRIMARY KEY, name TEXT);

INSERT INTO categories_old (name)
VALUES ('Makanan')
RETURNING id;
-- hasil: id = 1
INSERT INTO categories_old (id, name)
VALUES (2, 'Manual');
-- hasil: diterima tanpa error
INSERT INTO categories_old (name)
VALUES ('Minuman');
-- hasil: ERROR: duplicate key value
--   violates unique constraint
--   "categories_old_pkey"
```

#### IDENTITY ALWAYS ★

Cara standar SQL sejak PostgreSQL 10. Dipakai di semua tabel contoh halaman ini.

- `GENERATED ALWAYS AS IDENTITY` = database **selalu** yang mengisi id.
- Insert dengan id manual ditolak, jadi kasus id bentrok seperti di `SERIAL` tidak bisa terjadi tanpa sengaja.
- Kalau memang perlu mengisi id sendiri (misalnya import data lama), tulis `OVERRIDING SYSTEM VALUE`.

**Pakai kalau:** membuat tabel baru. Ini pilihan default.

**Hati-hati:** `OVERRIDING SYSTEM VALUE` juga tidak memajukan sequence. Setelah import, samakan dengan `setval(pg_get_serial_sequence('tabel', 'id'), (SELECT max(id) FROM tabel))`. Nomor yang sudah diambil tidak dikembalikan saat `ROLLBACK`, jadi id boleh bolong.

```sql
CREATE TABLE categories_new (
    id BIGINT GENERATED ALWAYS AS IDENTITY
      PRIMARY KEY,
    name TEXT
);

INSERT INTO categories_new (id, name)
VALUES (5, 'Manual');
-- hasil: ERROR: cannot insert a non-DEFAULT
--   value into column "id"
--   HINT: Use OVERRIDING SYSTEM VALUE to
--   override.
INSERT INTO categories_new (id, name)
  OVERRIDING SYSTEM VALUE
VALUES (5, 'Import') RETURNING id;
-- hasil: id = 5
```

#### IDENTITY BY DEFAULT

Mirip `ALWAYS`, tapi id manual diterima begitu saja.

- `GENERATED BY DEFAULT AS IDENTITY` = database mengisi id **kalau** kolom `id` tidak ditulis.
- Kalau `id` ditulis, nilainya dipakai, tanpa perlu `OVERRIDING`.
- Sifatnya mirip `SERIAL`, tapi tetap memakai syntax standar.

**Pakai kalau:** tabel sering diisi dengan id dari luar, misalnya sinkronisasi dari sistem lain atau data seed dengan id tetap.

**Hati-hati:** sama seperti `SERIAL`, sequence tidak ikut maju saat id diisi manual. Contoh di bawah: id 2 diisi manual, lalu insert biasa kedua bentrok di id 2.

```sql
CREATE TABLE categories_sync (
    id BIGINT GENERATED BY DEFAULT
      AS IDENTITY PRIMARY KEY,
    name TEXT
);

INSERT INTO categories_sync (id, name)
VALUES (2, 'Dari sistem lain');
INSERT INTO categories_sync (name)
VALUES ('A')
RETURNING id;
-- hasil: id = 1
INSERT INTO categories_sync (name)
VALUES ('B');
-- hasil: ERROR: duplicate key value
--   violates unique constraint
--   "categories_sync_pkey"
```

#### UUID dengan gen_random_uuid()

Id berupa UUID acak, bukan nomor urut.

- `UUID` = tipe khusus 16 byte, lebih hemat daripada menyimpan UUID sebagai teks.
- `gen_random_uuid()` sudah bawaan sejak PostgreSQL 13, tidak perlu extension.
- Id tidak bisa ditebak, jadi aman ditampilkan di URL (`/orders/e822...`), dan bisa dibuat di aplikasi sebelum insert.

**Pakai kalau:** id terlihat oleh user (URL, API publik), atau data dibuat di banyak tempat lalu digabung.

**Hati-hati:** UUID acak tidak berurutan, jadi `ORDER BY id` tidak sama dengan urutan waktu dibuat. Pakai kolom `created_at` untuk mengurutkan. Index-nya juga lebih besar daripada `BIGINT`.

```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT
      gen_random_uuid(),
    name TEXT
);

INSERT INTO sessions (name)
VALUES ('login web')
RETURNING id;
-- hasil: id =
--   e82296a3-6752-4d79-b6fd-78c4c469d07f
--   (acak, beda setiap insert)
```

</div>

**Rekomendasi:** `BIGINT GENERATED ALWAYS AS IDENTITY` untuk tabel baru, `UUID` kalau id terlihat publik. Detail di [Membuat & Mengubah Tabel](#postgresql--tabel) dan bagian *Sequence* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus).

## Insert dan upsert

**Kegunaan:** menyimpan data baru, import data, atau "simpan kalau belum ada, perbarui kalau sudah ada" (upsert), misalnya sinkronisasi user dari Google login atau keranjang belanja.

<div class="versions">

#### Banyak baris sekaligus ★

Satu `INSERT` dengan beberapa kelompok `VALUES`.

- Setiap `(...)` setelah `VALUES` = satu baris baru. Urutan nilainya mengikuti daftar kolom.
- Kolom yang tidak ditulis (`id`, `tags`) memakai DEFAULT.
- `RETURNING id, name` mengembalikan id yang baru dibuat dalam query yang sama. Di MySQL perlu `LAST_INSERT_ID()` terpisah.

**Pakai kalau:** menyimpan satu sampai ratusan baris, misalnya item pesanan. Jauh lebih cepat daripada insert satu per satu dalam loop.

**Hati-hati:** kalau satu baris gagal (misalnya melanggar CHECK), semua baris di perintah itu gagal. Teks wajib memakai kutip tunggal `'...'`.

```sql
INSERT INTO products
  (name, category, price, stock)
VALUES ('Teh Manis', 'minuman', 8000, 40),
       ('Es Jeruk',  'minuman', 10000, 25)
RETURNING id, name;
-- hasil: (6, Teh Manis), (7, Es Jeruk)
```

#### INSERT … SELECT

Isi baris baru diambil dari hasil `SELECT`, bukan ditulis manual.

- `INSERT INTO tujuan (kolom...)` = tabel dan kolom yang diisi.
- `SELECT ... FROM sumber WHERE ...` = baris yang disalin. Jumlah dan urutan kolomnya harus sama dengan daftar kolom tujuan.
- Semuanya berjalan di dalam database, data tidak lewat aplikasi.

**Pakai kalau:** menyalin atau mengarsipkan data, misalnya memindahkan produk yang stoknya habis ke tabel arsip.

**Hati-hati:** cocokkan kolom berdasarkan **urutan**, bukan nama. Tulis daftar kolom di kedua sisi supaya tidak tertukar.

```sql
CREATE TABLE products_archive
  (LIKE products INCLUDING DEFAULTS);

INSERT INTO products_archive
  (id, name, category, price, stock, tags)
SELECT
  id,
  name,
  category,
  price,
  stock,
  tags
FROM products
WHERE stock = 0;
-- hasil: INSERT 0 1 (Keyboard)
```

#### ON CONFLICT DO NOTHING

Kalau data bentrok dengan kolom unique, barisnya dilewati tanpa error.

- `ON CONFLICT (email)` = cek bentrok di kolom `email`. Kolom ini harus punya UNIQUE constraint atau unique index.
- `DO NOTHING` = lewati baris yang bentrok, baris lain tetap masuk.
- Tanpa `(email)`, semua jenis bentrok unique dilewati.

**Pakai kalau:** "masukkan kalau belum ada", misalnya mencatat tag atau mencegah klik ganda membuat data dobel.

**Hati-hati:** `RETURNING` tidak mengembalikan apa pun untuk baris yang dilewati (0 baris), jadi id yang sudah ada tidak ikut didapat. Nomor sequence tetap terpakai walaupun barisnya dilewati.

```sql
INSERT INTO users (name, email, city)
VALUES ('Ani Baru', 'ani@mail.com', 'Bogor')
ON CONFLICT (email) DO NOTHING
RETURNING id;
-- hasil: 0 baris, data Ani tidak berubah
```

#### ON CONFLICT DO UPDATE ★

Upsert sungguhan: insert kalau belum ada, update kalau sudah ada, dalam satu perintah atomik.

- `ON CONFLICT (email)` = kolom unique yang dicek.
- `DO UPDATE SET name = EXCLUDED.name` = `EXCLUDED` adalah baris yang **tadinya mau di-insert**. Jadi `EXCLUDED.city` = `'Bogor'` (nilai baru), sedangkan `users.city` = nilai lama di tabel.
- `RETURNING ..., (xmax = 0) AS inserted` = trik untuk tahu baris mana yang baru dibuat (`t`) dan mana yang di-update (`f`).

**Pakai kalau:** sinkronisasi atau import ulang data yang mungkin sudah ada. Aman dipanggil bersamaan dari beberapa request.

**Hati-hati:** satu perintah tidak boleh berisi dua baris dengan email yang sama. Hasilnya error `ON CONFLICT DO UPDATE command cannot affect row a second time`. Kolom tanpa nama tabel di sisi kanan `=` juga error: `SET name = name` menghasilkan `column reference "name" is ambiguous`.

```sql
INSERT INTO users (name, email, city)
VALUES
  ('Ani Baru', 'ani@mail.com', 'Bogor'),
  ('Eka', 'eka@mail.com', 'Medan')
ON CONFLICT (email) DO UPDATE
SET name = EXCLUDED.name,
    city = EXCLUDED.city
RETURNING
  id,
  name,
  city,
  (xmax = 0) AS inserted;
-- hasil: (1, Ani Baru, Bogor, f) <- Ani
--   di-update
--   (6, Eka, Medan, t) <- Eka baru dibuat
-- id 5 terpakai oleh baris Ani yang
-- bentrok, jadi Eka mendapat 6
```

#### Update hanya kalau berubah

`DO UPDATE` dengan `WHERE`, supaya baris yang isinya sama tidak ditulis ulang.

- `WHERE users.city IS DISTINCT FROM EXCLUDED.city` = update hanya kalau kota lama berbeda dari kota baru. `IS DISTINCT FROM` tetap benar walaupun salah satunya NULL.
- Kalau `WHERE` bernilai false, baris tidak di-insert dan tidak di-update. `RETURNING` mengembalikan 0 baris.
- `COALESCE(EXCLUDED.city, users.city)` adalah variasi lain: kalau data baru kosong (NULL), nilai lama dipertahankan.

**Pakai kalau:** sinkronisasi rutin yang sebagian besar datanya sama. Baris yang tidak berubah tidak menulis ulang tabel dan tidak memicu trigger UPDATE.

**Hati-hati:** pakai `IS DISTINCT FROM`, bukan `<>`. Dengan `<>`, perbandingan `NULL <> 'Solo'` hasilnya NULL (bukan true), jadi Citra yang kotanya NULL tidak akan pernah di-update.

```sql
INSERT INTO users (name, email, city)
VALUES ('Citra', 'citra@mail.com', 'Solo')
ON CONFLICT (email) DO UPDATE
SET city = EXCLUDED.city
WHERE
  users.city IS DISTINCT FROM EXCLUDED.city
RETURNING id, city;
-- hasil pertama kali: (3, Solo)
-- dijalankan lagi: 0 baris, karena kotanya
-- sudah Solo
```

#### ON CONFLICT ON CONSTRAINT

Menyebut **nama constraint**, bukan nama kolom.

- `ON CONSTRAINT users_email_key` = nama UNIQUE constraint. Nama otomatisnya `tabel_kolom_key`, bisa dilihat dengan `\d users`.
- Sisanya sama dengan `DO UPDATE` biasa.
- Berguna kalau constraint-nya terdiri dari banyak kolom, supaya tidak perlu menulis semua kolomnya.

**Pakai kalau:** constraint punya nama yang jelas dan terdiri dari beberapa kolom, misalnya `UNIQUE (user_id, product_id)`.

**Hati-hati:** hanya bisa untuk constraint, tidak untuk unique index biasa (`CREATE UNIQUE INDEX`). Nama unique index menghasilkan `constraint "..." for table "users" does not exist`. Kalau constraint di-rename, query ikut rusak.

```sql
INSERT INTO users (name, email, city)
VALUES ('Budi B', 'budi@mail.com', NULL)
ON CONFLICT
  ON CONSTRAINT users_email_key DO UPDATE
SET city =
  COALESCE(EXCLUDED.city, users.city)
RETURNING id, name, city;
-- hasil: (2, Budi, Bandung)
-- name tidak ada di SET jadi tetap Budi;
-- city baru NULL jadi Bandung dipertahankan
```

#### Upsert ke partial unique index

Unique yang hanya berlaku untuk sebagian baris, misalnya "satu user hanya boleh punya satu order pending".

- `CREATE UNIQUE INDEX ... WHERE status = 'pending'` = unique hanya di antara baris yang pending. Order `paid` boleh banyak.
- `ON CONFLICT (user_id) WHERE status = 'pending'` = kondisi `WHERE` ini harus ditulis supaya PostgreSQL menemukan index yang cocok.
- `orders.total + EXCLUDED.total` = menambahkan ke nilai lama, seperti menambah isi keranjang.

**Pakai kalau:** aturan unik hanya berlaku di kondisi tertentu: satu keranjang aktif per user, satu alamat utama per user.

**Hati-hati:** kalau `WHERE status = 'pending'` lupa ditulis, hasilnya error `there is no unique or exclusion constraint matching the ON CONFLICT specification`. Error yang sama muncul kalau kolomnya memang tidak unique.

```sql
CREATE UNIQUE INDEX one_pending_per_user
  ON orders (user_id)
  WHERE status = 'pending';

INSERT INTO orders (user_id, total, status)
VALUES (1, 10000, 'pending')
ON CONFLICT (user_id)
WHERE status = 'pending'
DO UPDATE SET
  total = orders.total + EXCLUDED.total
RETURNING id, total, (xmax = 0) AS inserted;
-- hasil pertama:            (7, 10000, t)
-- diulang dengan total 5000: (7, 15000, f)
```

</div>

**Rekomendasi:** insert banyak baris dalam satu `VALUES`, upsert dengan `ON CONFLICT (kolom) DO UPDATE SET ... = EXCLUDED....`. Detail di [Insert, Update, Delete & Upsert](#postgresql--crud) dan [Tips SQL: Mengubah Data dengan Aman](#tips-sql--mengubah-data).

## Filter dengan WHERE

**Kegunaan:** mencari produk dari kotak pencarian, memfilter dengan daftar id dari aplikasi, dan menangani kolom yang boleh NULL.

**Input:** `$1` = parameter yang dikirim aplikasi (placeholder di driver Go seperti `pgx`).

<div class="versions">

#### ILIKE ★

Pencarian teks yang tidak peka huruf besar-kecil.

- Di PostgreSQL, `LIKE` dan `=` **peka** huruf besar-kecil: `'mouse%'` tidak cocok dengan `Mouse Wireless`. Di MySQL (collation default) keduanya tidak peka.
- `ILIKE` = `LIKE` yang tidak peka huruf besar-kecil.
- `%` = teks apa saja (boleh kosong), `_` = tepat satu karakter apa saja.

**Pakai kalau:** kotak pencarian sederhana, "nama mengandung kata ini".

**Hati-hati:** `ILIKE '%kata%'` tidak bisa memakai index B-tree biasa, jadi di tabel besar menjadi seq scan. Untuk itu perlu index trigram (lihat bab Fitur Khusus). Kalau input user mengandung `%` atau `_`, karakter itu dianggap wildcard. Escape dulu dengan `\`.

```sql
SELECT id, name
FROM products
WHERE name LIKE 'mouse%';
-- hasil: 0 baris
--   (LIKE peka huruf besar-kecil)

SELECT id, name
FROM products
WHERE name ILIKE '%mouse%';
-- hasil: (1, Mouse Wireless)
```

#### lower() = lower()

Mencocokkan teks **persis**, tapi tidak peka huruf besar-kecil.

- `lower(name)` = ubah isi kolom jadi huruf kecil, `lower('MIE AYAM')` = ubah input jadi huruf kecil, lalu dibandingkan dengan `=`.
- Bisa memakai index kalau ada expression index `ON users (lower(email))` (lihat bagian Index).
- Expression index yang sama, kalau dibuat `UNIQUE`, mencegah email kembar beda huruf seperti `ANI@mail.com` dan `ani@mail.com`.

**Pakai kalau:** login dengan email atau username, yang harus cocok persis tapi huruf besar-kecil diabaikan.

**Hati-hati:** index biasa di `email` tidak dipakai untuk `lower(email)`. Index-nya harus dibuat dari ekspresi yang sama persis.

```sql
SELECT id, name
FROM products
WHERE lower(name) = lower('MIE AYAM');
-- hasil: (3, Mie Ayam)
```

#### Regex ~*

Mencocokkan pola dengan regular expression.

- `~` = cocok dengan regex, peka huruf besar-kecil. `~*` = tidak peka.
- `!~` dan `!~*` = tidak cocok.
- `^(mie|bakso)` = diawali "mie" atau "bakso". `^` artinya awal teks, `|` artinya "atau".

**Pakai kalau:** pola yang sulit ditulis dengan `LIKE`, misalnya beberapa alternatif kata atau format tertentu (kode pos, nomor HP).

**Hati-hati:** regex tidak memakai index biasa dan lebih lambat dari `LIKE`. Di MySQL operatornya `REGEXP`, bukan `~`.

```sql
SELECT id, name
FROM products
WHERE name ~* '^(mie|bakso)';
-- hasil: (3, Mie Ayam), (4, Bakso Urat)
```

#### = ANY(array) ★

Seperti `IN`, tapi daftar nilainya berupa **satu** array.

- `id = ANY($1)` = cocok kalau `id` sama dengan salah satu elemen array `$1`.
- Dari aplikasi cukup kirim satu parameter berisi daftar (misalnya `[]int64` di Go), jumlah elemennya bebas.
- Array kosong aman: hasilnya 0 baris, bukan error.
- Kebalikannya: `id <> ALL($1)` = tidak sama dengan semua elemen.

**Pakai kalau:** daftar id datang dari aplikasi, misalnya "ambil produk di keranjang ini". Query-nya tetap satu bentuk walaupun jumlah id berubah.

**Hati-hati:** `IN ()` dengan daftar kosong adalah syntax error, dan `IN ($1, $2, ...)` harus disusun ulang setiap kali jumlah id berubah. `= ANY` menghindari kedua masalah itu.

```sql
PREPARE by_ids(bigint[]) AS
SELECT id, name
FROM products
WHERE id = ANY($1)
ORDER BY id;

EXECUTE by_ids('{1,3}');
-- hasil: (1, Mouse Wireless), (3, Mie Ayam)
EXECUTE by_ids('{}');
-- hasil: 0 baris, tanpa error

SELECT id
FROM products
WHERE id IN (1, 3, 99);
-- hasil: 1, 3
--   (IN dengan nilai tetap juga boleh)
```

#### IS DISTINCT FROM

Perbandingan "berbeda" dan "sama" yang tetap benar walaupun ada NULL.

- `city <> 'Jakarta'` untuk Citra (city NULL) hasilnya NULL, bukan true, jadi Citra **tidak** ikut.
- `city IS DISTINCT FROM 'Jakarta'` = NULL dianggap nilai biasa yang berbeda dari 'Jakarta', jadi Citra ikut.
- `IS NOT DISTINCT FROM` = "sama", dan `NULL IS NOT DISTINCT FROM NULL` bernilai true. Di MySQL ini ditulis `<=>`.

**Pakai kalau:** kolom boleh NULL dan NULL harus dihitung sebagai "berbeda", atau parameter filter boleh NULL (`city IS NOT DISTINCT FROM $1`).

**Hati-hati:** `IS DISTINCT FROM` dan `IS NOT DISTINCT FROM` tidak bisa memakai index B-tree. Di data uji 20 ribu user, `city = 'Medan'` memakai index, sedangkan `city IS NOT DISTINCT FROM 'Medan'` menjadi seq scan. Untuk filter biasa, tetap pakai `=` dan `<>`.

```sql
SELECT id, name
FROM users
WHERE city <> 'Jakarta';
-- hasil: (2, Budi)

SELECT id, name
FROM users
WHERE city IS DISTINCT FROM 'Jakarta';
-- hasil: (2, Budi), (3, Citra)

PREPARE by_city(text) AS
SELECT id, name
FROM users
WHERE city IS NOT DISTINCT FROM $1;
EXECUTE by_city(NULL);
-- hasil: (3, Citra). Dengan city = $1
--   hasilnya 0 baris
```

#### COALESCE dan NULLIF

Dua fungsi kecil untuk mengubah NULL.

- `COALESCE(a, b, ...)` = ambil nilai pertama yang tidak NULL. Dipakai untuk nilai cadangan: `COALESCE(city, '-')`.
- `NULLIF(a, b)` = hasilkan NULL kalau `a = b`, selain itu `a`.
- `COALESCE(NULLIF(city, ''), '-')` = teks kosong dan NULL sama-sama ditampilkan `-`.
- `x / NULLIF(y, 0)` = hindari error pembagian dengan nol, hasilnya NULL.

**Pakai kalau:** menampilkan nilai default untuk data kosong, atau membagi dengan angka yang bisa nol (stok, jumlah order).

**Hati-hati:** semua argumen `COALESCE` harus bertipe sama. `COALESCE(stock, '-')` error dengan `invalid input syntax for type integer: "-"`, karena `stock` angka. Ubah dulu jadi teks: `COALESCE(stock::text, '-')`. `IFNULL` hanya ada di MySQL, `COALESCE` ada di keduanya.

```sql
SELECT id, name, COALESCE(city, '-') AS city
FROM users;
-- hasil: Ani Jakarta, Budi Bandung, Citra
--   -, Dodi Jakarta

SELECT
  name,
  price / NULLIF(stock, 0) AS harga_per_stok
FROM products WHERE id = 2;
-- hasil: (Keyboard, NULL). Tanpa NULLIF:
--   ERROR: division by zero
```

</div>

**Rekomendasi:** `ILIKE` untuk pencarian, `lower(...) = lower(...)` dengan expression index untuk login, `= ANY($1)` untuk daftar id dari aplikasi. Detail di [Select, ILIKE & Limit](#postgresql--select) dan [Tips SQL: Filter & Pencarian](#tips-sql--filter-pencarian).

## Data yang tidak punya pasangan

**Kegunaan:** mencari "user yang belum pernah order", "produk yang belum pernah dibeli", atau "kategori tanpa produk" (anti-join).

<div class="versions">

#### NOT EXISTS ★

"Ambil user yang **tidak ada** order miliknya."

- `WHERE NOT EXISTS (subquery)` = baris diambil kalau subquery tidak menghasilkan baris sama sekali.
- `SELECT 1` = isi kolom tidak penting, yang dicek hanya ada atau tidaknya baris.
- `o.user_id = u.id` = menghubungkan subquery dengan baris user yang sedang dicek.

**Pakai kalau:** mencari data yang tidak punya pasangan. Aman dari NULL dan maksudnya paling jelas dibaca.

**Hati-hati:** jangan lupa kondisi penghubung `o.user_id = u.id`. Tanpa itu, subquery melihat seluruh tabel orders, dan hasilnya 0 baris karena orders tidak pernah kosong.

```sql
SELECT u.id, u.name
FROM users u
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.user_id = u.id
);
-- hasil: (4, Dodi)
```

#### LEFT JOIN … IS NULL

Gabungkan semua user dengan order-nya, lalu ambil yang tidak dapat pasangan.

- `LEFT JOIN orders o ON o.user_id = u.id` = semua user tetap muncul. User tanpa order mendapat kolom `o.*` berisi NULL.
- `WHERE o.id IS NULL` = ambil hanya baris yang tidak punya pasangan. Pakai kolom yang tidak mungkin NULL kalau pasangannya ada, misalnya primary key.

**Pakai kalau:** kolom dari tabel kanan juga ingin ditampilkan di query yang sama, atau sudah terbiasa dengan pola ini dari MySQL. Hasilnya sama dengan `NOT EXISTS`.

**Hati-hati:** syarat tambahan untuk tabel kanan (misalnya `status = 'paid'`) harus ditulis di `ON`, bukan di `WHERE`. Untuk "user tanpa order paid", menaruh `o.status = 'paid'` di `WHERE` menghasilkan 0 baris, padahal jawabannya Dodi.

```sql
SELECT u.id, u.name
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.id IS NULL;
-- hasil: (4, Dodi)

-- user tanpa order paid: syarat di ON
SELECT u.id, u.name
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
  AND o.status = 'paid'
WHERE o.id IS NULL;
-- hasil: (4, Dodi)
```

#### NOT IN (jebakan NULL)

Terlihat paling sederhana, tapi salah kalau subquery berisi NULL.

- `u.id NOT IN (SELECT user_id FROM orders)` = id tidak ada di daftar user_id.
- Order 5 adalah pembeli tamu dengan `user_id` NULL. `4 NOT IN (1, 2, NULL)` hasilnya NULL (bukan true), karena database tidak tahu apakah 4 sama dengan NULL.
- Akibatnya **semua** baris hilang. Tidak ada error, hasilnya kosong saja.

**Pakai kalau:** daftarnya berupa nilai tetap (`NOT IN ('a', 'b')`), atau kolom di subquery dijamin NOT NULL.

**Hati-hati:** ini jebakan paling umum. Kalau terpaksa memakai `NOT IN`, tambahkan `WHERE user_id IS NOT NULL` di subquery. Lebih aman langsung pakai `NOT EXISTS`.

```sql
SELECT u.id, u.name FROM users u
WHERE u.id NOT IN
  (SELECT user_id FROM orders);
-- hasil: 0 baris, karena ada user_id NULL
--   (order tamu)

SELECT u.id, u.name FROM users u
WHERE u.id NOT IN (
  SELECT user_id
  FROM orders
  WHERE user_id IS NOT NULL
);
-- hasil: (4, Dodi)
```

#### EXCEPT

Pengurangan himpunan: semua id user dikurangi id user yang punya order.

- `SELECT id FROM users` = himpunan pertama.
- `EXCEPT SELECT user_id FROM orders` = buang nilai yang juga ada di himpunan kedua. NULL di himpunan kedua tidak merusak hasil.
- Duplikat otomatis dibuang. `EXCEPT ALL` mempertahankan duplikat.

**Pakai kalau:** membandingkan dua daftar id, misalnya "id di tabel lama yang tidak ada di tabel baru" saat migrasi data.

**Hati-hati:** hasilnya hanya kolom yang dibandingkan. Kalau perlu nama user, harus di-join lagi, jadi untuk laporan lebih praktis `NOT EXISTS`.

```sql
SELECT id FROM users
EXCEPT
SELECT user_id FROM orders;
-- hasil: 4
```

</div>

**Rekomendasi:** `NOT EXISTS`. Hindari `NOT IN (subquery)` kecuali kolomnya pasti NOT NULL. Detail di [Subquery, Union & CTE](#postgresql--subquery-union-cte) dan [Tips SQL: Filter & Pencarian](#tips-sql--filter-pencarian).

## Agregasi

**Kegunaan:** membuat angka ringkasan untuk dashboard dan laporan: jumlah order, omzet, jumlah per status, daftar produk per kategori, dan subtotal.

<div class="versions">

#### COUNT(*), COUNT(kolom), COUNT(DISTINCT)

Tiga cara menghitung, dengan arti yang berbeda.

- `COUNT(*)` = jumlah baris, termasuk yang berisi NULL.
- `COUNT(user_id)` = jumlah baris yang `user_id`-nya **tidak** NULL. Order tamu tidak dihitung.
- `COUNT(DISTINCT user_id)` = jumlah nilai unik, NULL tidak dihitung.

**Pakai kalau:** `COUNT(*)` untuk jumlah baris, `COUNT(DISTINCT ...)` untuk jumlah pelanggan unik.

**Hati-hati:** setelah `LEFT JOIN`, pakai `COUNT(o.id)`, jangan `COUNT(*)`. Dodi yang tidak punya order tetap punya satu baris hasil join, jadi `COUNT(*)` memberinya angka 1, padahal seharusnya 0.

```sql
SELECT
  COUNT(*) AS semua,
  COUNT(user_id) AS punya_user,
  COUNT(DISTINCT user_id) AS user_unik
FROM orders;
-- hasil: semua = 6, punya_user = 5,
--   user_unik = 3

SELECT
  u.name,
  COUNT(o.id) AS benar,
  COUNT(*) AS salah
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id ORDER BY u.id;
-- hasil: Ani 2/2, Budi 2/2, Citra 1/1, Dodi
--   0/1
```

#### FILTER ★

Agregasi bersyarat: beberapa hitungan dengan syarat berbeda dalam satu query.

- `COUNT(*) FILTER (WHERE status = 'paid')` = hitung hanya baris yang memenuhi syarat.
- `FILTER` bisa dipasang di semua fungsi agregat: `SUM`, `AVG`, `array_agg`, dan lainnya.
- Satu kali baca tabel untuk semua angka, tidak perlu beberapa query terpisah.

**Pakai kalau:** dashboard yang butuh beberapa angka sekaligus: jumlah paid, cancelled, dan omzet. Cara khas PostgreSQL yang paling mudah dibaca.

**Hati-hati:** `SUM(...) FILTER` menghasilkan NULL (bukan 0) kalau tidak ada baris yang cocok. Bungkus dengan `COALESCE(..., 0)`. `COUNT` tetap memberi 0. MySQL tidak punya `FILTER`.

```sql
SELECT
  COUNT(*) FILTER (WHERE status = 'paid')
    AS paid,
  COUNT(*) FILTER
    (WHERE status = 'cancelled')
    AS cancelled,
  SUM(total) FILTER (WHERE status = 'paid')
    AS omzet
FROM orders;
-- hasil: paid = 4, cancelled = 1, omzet =
--   460000.00

SELECT
  SUM(total) FILTER
    (WHERE status = 'refund') AS a,
  COALESCE(
    SUM(total) FILTER
      (WHERE status = 'refund'),
    0
  ) AS b
FROM orders;
-- hasil: a = NULL, b = 0
```

#### SUM(CASE …)

Cara lama yang jalan di semua database.

- `CASE WHEN status = 'paid' THEN 1 ELSE 0 END` = ubah setiap baris jadi 1 atau 0, lalu dijumlahkan.
- `COUNT(CASE WHEN ... THEN 1 END)` = tanpa `ELSE`, baris lain menjadi NULL dan tidak dihitung.
- `SUM(CASE WHEN ... THEN total END)` = jumlahkan total hanya untuk baris yang cocok.

**Pakai kalau:** query harus jalan di MySQL dan PostgreSQL sekaligus. Hasilnya sama dengan `FILTER`.

**Hati-hati:** trik MySQL `SUM(status = 'paid')` tidak jalan di PostgreSQL, hasilnya `ERROR: function sum(boolean) does not exist`. Pakai `FILTER` atau `CASE`.

```sql
SELECT
  SUM(
    CASE
      WHEN status = 'paid' THEN 1
      ELSE 0
    END
  ) AS paid,
  COUNT(
    CASE
      WHEN status = 'cancelled' THEN 1
    END
  ) AS cancelled,
  SUM(
    CASE WHEN status = 'paid' THEN total END
  ) AS omzet
FROM orders;
-- hasil: paid = 4, cancelled = 1, omzet =
--   460000.00
```

#### GROUP BY + HAVING

Satu baris hasil per kelompok, lalu saring kelompoknya.

- `WHERE status = 'paid'` = saring **baris** sebelum dikelompokkan.
- `GROUP BY user_id` = satu baris hasil per user.
- `HAVING SUM(total) >= 100000` = saring **kelompok** setelah dihitung.
- `GROUP BY u.id` lalu `SELECT u.name` boleh, karena `id` adalah primary key.

**Pakai kalau:** "user dengan belanja paid minimal 100 ribu", "kategori dengan lebih dari 10 produk".

**Hati-hati:** alias dari `SELECT` tidak bisa dipakai di `HAVING`. `HAVING jumlah > 1` menghasilkan `ERROR: column "jumlah" does not exist`, padahal di MySQL boleh. Tulis ulang ekspresinya: `HAVING COUNT(*) > 1`. Alias boleh dipakai di `ORDER BY`.

```sql
SELECT
  user_id,
  COUNT(*) AS jumlah,
  SUM(total) AS total
FROM orders
WHERE status = 'paid'
GROUP BY user_id
HAVING SUM(total) >= 100000
ORDER BY user_id;
-- hasil: (1, 2, 170000.00),
--   (2, 1, 200000.00)
```

#### string_agg dan array_agg

Menggabungkan banyak baris menjadi satu teks atau satu array.

- `string_agg(name, ', ' ORDER BY name)` = gabungkan nama dengan pemisah `', '`, diurutkan berdasarkan nama. Mirip `GROUP_CONCAT` di MySQL.
- `array_agg(id ORDER BY id)` = kumpulkan jadi array PostgreSQL, misalnya `{1,2}`. Driver Go bisa membacanya langsung sebagai slice.
- `ORDER BY` ditulis **di dalam** kurung fungsi.

**Pakai kalau:** menampilkan daftar singkat per kelompok, misalnya "produk di setiap kategori" dalam satu baris.

**Hati-hati:** pemisah di `string_agg` wajib ditulis. `string_agg(name)` hasilnya `ERROR: function string_agg(text) does not exist`. Tanpa `ORDER BY` di dalam, urutan isinya tidak dijamin.

```sql
SELECT
  category,
  string_agg(name, ', ' ORDER BY name)
    AS produk,
  array_agg(id ORDER BY id) AS ids
FROM products
GROUP BY category
ORDER BY category;
-- hasil: elektronik | Keyboard, Mouse
--   Wireless | {1,2}
--   makanan | Bakso Urat, Mie Ayam | {3,4}
--   minuman | Kopi Susu | {5}
```

#### ROLLUP + GROUPING

Subtotal dan grand total dalam satu query.

- `GROUP BY ROLLUP (status)` = satu baris per status, ditambah satu baris total di akhir dengan `status` NULL.
- `GROUPING(status)` = 1 kalau baris itu adalah baris total, 0 kalau baris biasa.
- `GROUPING SETS ((status), (bulan), ())` = beberapa pengelompokan sekaligus, `()` artinya grand total.

**Pakai kalau:** laporan dengan subtotal, misalnya omzet per status plus total keseluruhan.

**Hati-hati:** jangan memakai `COALESCE(status, 'TOTAL')` untuk memberi label. Kalau kolomnya sendiri berisi NULL, baris NULL asli ikut berlabel TOTAL. Contoh: `ROLLUP (status, user_id)` menghasilkan dua baris `pending | NULL`, satu untuk order tamu dan satu subtotal. `GROUPING()` bisa membedakannya.

```sql
SELECT
  CASE
    WHEN GROUPING(status) = 1 THEN 'TOTAL'
    ELSE status
  END AS status,
  SUM(total) AS omzet
FROM orders
GROUP BY ROLLUP (status)
ORDER BY GROUPING(status), status;
-- hasil: cancelled  75000.00
--        paid      460000.00
--        pending    30000.00
--        TOTAL     565000.00
```

</div>

**Rekomendasi:** `FILTER` untuk hitungan bersyarat, `COUNT(kolom_kanan)` setelah `LEFT JOIN`, `GROUPING()` untuk memberi label baris total. Detail di [Aggregate, FILTER & Group By](#postgresql--aggregate) dan [Tips SQL: Join & Agregasi](#tips-sql--join-agregasi).

## Satu atau N baris per kelompok

**Kegunaan:** "order terakhir setiap user", "dua produk termahal per kategori", "harga terbaru setiap produk".

<div class="versions">

#### DISTINCT ON ★

Ambil **satu** baris pertama dari setiap kelompok. Khas PostgreSQL.

- `DISTINCT ON (user_id)` = satu baris per `user_id`.
- `ORDER BY user_id, created_at DESC` = urutan di dalam kelompok menentukan baris mana yang diambil. Di sini yang paling baru.
- Kolom lain (`id`, `total`) ikut dari baris yang sama.

**Pakai kalau:** cukup satu baris per kelompok: order terakhir per user, status terbaru per pengiriman. Query paling pendek.

**Hati-hati:** `ORDER BY` harus **diawali** kolom yang sama dengan `DISTINCT ON`. Kalau tidak: `ERROR: SELECT DISTINCT ON expressions must match initial ORDER BY expressions`. Kalau `ORDER BY` tidak ditulis sama sekali, tidak error, tapi baris yang diambil acak. Di data ini malah order **paling lama**.

```sql
SELECT DISTINCT ON (user_id)
  user_id,
  id,
  total,
  created_at
FROM orders
WHERE user_id IS NOT NULL
ORDER BY user_id, created_at DESC;
-- hasil:
--   (1, 2, 120000.00, 2026-01-20 14:00)
--   (2, 4, 200000.00, 2026-03-02 11:00)
--   (3, 6,  90000.00, 2026-03-31 23:30)
```

#### ROW_NUMBER() ★

Beri nomor urut di setiap kelompok, lalu ambil nomor 1 sampai N.

- `ROW_NUMBER() OVER (PARTITION BY category ORDER BY price DESC)` = nomor 1, 2, 3 di setiap kategori, yang termahal mendapat 1.
- Subquery diperlukan karena window function tidak bisa dipakai di `WHERE`.
- `WHERE rn <= 2` = ambil dua teratas per kategori.

**Pakai kalau:** butuh **lebih dari satu** baris per kelompok, atau query harus jalan juga di MySQL 8.

**Hati-hati:** `ROW_NUMBER` memberi nomor berbeda untuk nilai yang sama (seri), jadi salah satunya terpotong secara acak. Kalau yang seri harus ikut semua, pakai `RANK()`. Memakai window function langsung di `WHERE` menghasilkan `ERROR: window functions are not allowed in WHERE`.

```sql
SELECT category, name, price
FROM (
    SELECT
      p.*,
      ROW_NUMBER() OVER (
        PARTITION BY category
        ORDER BY price DESC
      ) AS rn
    FROM products p
) t
WHERE rn <= 2
ORDER BY category, price DESC;
-- hasil: elektronik Keyboard 300000,
--   elektronik Mouse Wireless 150000,
--   makanan Bakso Urat 20000, makanan Mie
--   Ayam 15000,
--        minuman Kopi Susu 18000
```

#### LATERAL

Jalankan subquery kecil **untuk setiap baris** tabel kiri.

- `LEFT JOIN LATERAL (...) o ON true` = untuk setiap user, jalankan subquery yang boleh memakai `u.id`.
- Di dalamnya `ORDER BY created_at DESC LIMIT 1` = order terbaru user itu. Ganti `LIMIT 2` untuk dua terbaru.
- `LEFT JOIN ... ON true` = user tanpa order tetap muncul dengan kolom NULL. `CROSS JOIN LATERAL` akan membuangnya.

**Pakai kalau:** tabel kiri kecil (misalnya satu halaman user) dan tabel kanan besar dengan index `(user_id, created_at)`. Setiap subquery hanya membaca beberapa baris dari index.

**Hati-hati:** kalau tabel kiri sangat besar, subquery dijalankan sebanyak jumlah barisnya. Di MySQL, `LATERAL` baru ada sejak versi 8.0.14.

```sql
SELECT
  u.id,
  u.name,
  o.id AS order_id,
  o.total
FROM users u
LEFT JOIN LATERAL (
    SELECT id, total FROM orders
    WHERE user_id = u.id
    ORDER BY created_at DESC
    LIMIT 1
) o ON true
ORDER BY u.id;
-- hasil: (1, Ani, 2, 120000.00),
--   (2, Budi, 4, 200000.00),
--   (3, Citra, 6, 90000.00),
--   (4, Dodi, NULL, NULL)
```

</div>

**Rekomendasi:** `DISTINCT ON` untuk satu baris per kelompok, `ROW_NUMBER()` untuk N baris, `LATERAL` kalau setiap kelompok harus dibaca lewat index. Detail di bagian *DISTINCT ON* dan *LATERAL* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus), [Window Function](#postgresql--window-function), dan [Tips SQL: Ranking & Top-N](#tips-sql--ranking-top-n).

## Pagination

**Kegunaan:** membagi daftar panjang menjadi halaman, seperti daftar produk di toko online atau riwayat order di aplikasi.

**Input:** halaman 2 dengan 2 baris per halaman. Baris terakhir halaman 1 adalah order id 2 (`created_at` 2026-01-20 14:00).

<div class="versions">

#### LIMIT + OFFSET

Lewati sejumlah baris, lalu ambil beberapa baris berikutnya.

- `ORDER BY price DESC, id DESC` = urutan harus pasti. `id` ditambahkan supaya harga yang sama tetap punya urutan tetap.
- `LIMIT 2` = ambil 2 baris. `OFFSET 2` = lewati 2 baris pertama (halaman 1).
- Rumus: `OFFSET (halaman - 1) * ukuran`.
- Bentuk standar SQL-nya: `OFFSET 2 ROWS FETCH FIRST 2 ROWS ONLY`, hasilnya sama.

**Pakai kalau:** data kecil sampai sedang, atau user perlu lompat ke halaman tertentu (halaman 7).

**Hati-hati:** database tetap membaca semua baris yang dilewati, jadi `OFFSET 100000` lambat. Kalau ada data baru masuk di antara dua request, baris bisa muncul dua kali atau terlewat.

```sql
SELECT id, name, price
FROM products
ORDER BY price DESC, id DESC
LIMIT 2 OFFSET 2;
-- hasil: (4, Bakso Urat, 20000.00),
--   (5, Kopi Susu, 18000.00)
```

#### FETCH FIRST … WITH TIES

Ambil N baris, plus baris lain yang nilainya seri dengan baris terakhir.

- `FETCH FIRST 2 ROWS` = ambil 2 baris.
- `WITH TIES` = kalau baris berikutnya punya nilai `ORDER BY` yang sama dengan baris ke-2, ikut diambil.
- Contoh: order 2 dan 3 sama-sama tanggal 2026-01-20, jadi hasilnya 3 baris.

**Pakai kalau:** "3 besar" yang adil, misalnya juara dengan nilai sama harus ikut semua.

**Hati-hati:** jumlah baris hasil bisa lebih dari N, jadi tidak cocok untuk halaman yang ukurannya harus tetap. `WITH TIES` wajib memakai `ORDER BY`. MySQL tidak punya fitur ini.

```sql
SELECT id, created_at::date AS tgl
FROM orders
ORDER BY created_at::date
FETCH FIRST 2 ROWS WITH TIES;
-- hasil: (1, 2026-01-05), (2, 2026-01-20),
--   (3, 2026-01-20)
-- dengan LIMIT 2 hanya order 1 dan 2
```

#### Keyset dengan row comparison ★

Halaman berikutnya dimulai **setelah** baris terakhir halaman sebelumnya, bukan dengan melewati baris.

- `(created_at, id) < ('2026-01-20 14:00+07', 2)` = row comparison: bandingkan `created_at` dulu, dan kalau sama, bandingkan `id`. Nilainya diambil dari baris terakhir halaman sebelumnya.
- `ORDER BY created_at DESC, id DESC` harus memakai kolom dan arah yang sama dengan perbandingan.
- Dengan index `(created_at DESC, id DESC)`, PostgreSQL langsung melompat ke posisi itu di index (terlihat sebagai `Index Cond` di EXPLAIN).

**Pakai kalau:** infinite scroll, API dengan cursor, atau tabel besar. Kecepatannya sama di halaman 1 maupun halaman 10.000.

**Hati-hati:** semua kolom harus searah (semua `DESC` atau semua `ASC`). Bentuk panjang `created_at < x OR (created_at = x AND id < y)` hasilnya sama, tapi di EXPLAIN hanya menjadi `Filter`, tidak dipakai untuk melompat di index. Tidak bisa lompat ke halaman tertentu.

```sql
SELECT id, total, created_at
FROM orders
WHERE (created_at, id) <
  ('2026-01-20 14:00+07', 2)
ORDER BY created_at DESC, id DESC
LIMIT 2;
-- hasil: (3, 75000.00, 2026-01-20 09:00),
--   (1, 50000.00, 2026-01-05 10:00)
```

</div>

**Rekomendasi:** keyset dengan row comparison untuk daftar panjang dan API, `LIMIT/OFFSET` untuk daftar kecil yang butuh nomor halaman. Detail di [Select, ILIKE & Limit](#postgresql--select) dan [Tips SQL: Index & Performa](#tips-sql--index-performa).

## Update dan delete

**Kegunaan:** mengubah harga dari daftar, mengurangi stok saat checkout, menghapus data berdasarkan tabel lain, mengarsipkan data lama, dan mengosongkan tabel.

<div class="versions">

#### UPDATE … FROM ★

Update dengan data dari tabel lain atau dari daftar `VALUES`.

- `FROM (VALUES (3, 16000), (4, 22000)) AS v(id, price)` = tabel sementara berisi id dan harga baru.
- `WHERE p.id = v.id` = pasangkan setiap produk dengan baris di `v`. Ini kondisi join-nya.
- Bisa juga `FROM tabel_lain t WHERE t.x = p.x`. Di MySQL ditulis `UPDATE a JOIN b ON ... SET ...`.

**Pakai kalau:** update banyak baris dengan nilai yang berbeda-beda dalam satu query, misalnya import daftar harga.

**Hati-hati:** kalau satu baris tujuan cocok dengan **beberapa** baris di `FROM`, PostgreSQL tidak error dan memakai salah satunya secara acak. Contoh: Budi punya dua order, `UPDATE users SET name = o.status FROM orders o ...` mengubah nama Budi menjadi `cancelled` tanpa peringatan. Pastikan pasangannya satu lawan satu.

```sql
UPDATE products p
SET price = v.price
FROM (VALUES (3, 16000), (4, 22000))
  AS v(id, price)
WHERE p.id = v.id
RETURNING p.id, p.name, p.price;
-- hasil: (3, Mie Ayam, 16000.00),
--   (4, Bakso Urat, 22000.00)
```

#### UPDATE dengan CASE

Nilai baru dipilih per baris dengan `CASE`.

- `CASE id WHEN 1 THEN 8 WHEN 2 THEN 5 ELSE stock END` = id 1 jadi 8, id 2 jadi 5, selain itu tetap.
- `WHERE id IN (1, 2)` = batasi baris yang diubah. Tanpa ini, semua baris ikut di-update (dengan nilai yang sama).
- `RETURNING` menunjukkan nilai setelah diubah.

**Pakai kalau:** beberapa baris dengan nilai berbeda, dan query harus jalan juga di MySQL.

**Hati-hati:** jangan lupa `ELSE stock`. Tanpa `ELSE`, baris yang tidak cocok mendapat NULL. Kolom `stock` yang NOT NULL menolak dengan `null value in column "stock" of relation "products" violates not-null constraint`. Kolom yang boleh NULL akan terhapus nilainya tanpa error.

```sql
UPDATE products
SET stock = CASE id
  WHEN 1 THEN 8
  WHEN 2 THEN 5
  ELSE stock
END
WHERE id IN (1, 2)
RETURNING id, stock;
-- hasil: (1, 8), (2, 5)
```

#### Kurangi stok secara atomik ★

Hitung di dalam database dan cek syaratnya di perintah yang sama.

- `SET stock = stock - 3` = dihitung dari nilai terbaru di database, bukan dari angka yang dibaca aplikasi sebelumnya.
- `AND stock >= 3` = hanya berhasil kalau stok cukup.
- `RETURNING` mengembalikan 1 baris kalau berhasil, 0 baris kalau stok kurang. Aplikasi cukup mengecek jumlah barisnya.

**Pakai kalau:** checkout, saldo, kuota, atau counter. Dua request bersamaan tidak akan membuat stok minus.

**Hati-hati:** jangan baca stok dulu lalu kirim `SET stock = 2` dari aplikasi, karena request lain bisa menyela di antaranya. Tanpa `AND stock >= 3`, CHECK constraint menolak dengan `new row for relation "products" violates check constraint "products_stock_check"`.

```sql
UPDATE products SET stock = stock - 3
WHERE id = 4 AND stock >= 3
RETURNING id, stock;
-- hasil pertama: (4, 2)
-- diulang:       0 baris, stok tinggal 2
```

#### Lihat nilai lama dan baru

`RETURNING` di PostgreSQL 16 hanya melihat nilai **baru**. Nilai lama bisa diambil lewat subquery di `FROM`.

- `FROM (SELECT id, stock FROM products WHERE id = 1 FOR UPDATE) old` = baca baris yang sama sebelum diubah, sekaligus dikunci.
- `RETURNING old.stock, p.stock` = `old.stock` nilai sebelum, `p.stock` nilai sesudah.
- `FOR UPDATE` memastikan tidak ada transaksi lain yang mengubah baris itu di antara pembacaan dan update.

**Pakai kalau:** mencatat perubahan ke audit log, atau mengembalikan "stok dari 10 menjadi 8" ke aplikasi.

**Hati-hati:** tanpa `FOR UPDATE`, nilai "lama" bisa sudah basi kalau ada update bersamaan. Kalau audit log dibutuhkan di semua tempat, trigger lebih aman daripada mengandalkan setiap query.

```sql
UPDATE products p
SET stock = p.stock - 2
FROM (
  SELECT id, stock
  FROM products
  WHERE id = 1
  FOR UPDATE
) old
WHERE p.id = old.id
RETURNING
  p.id,
  old.stock AS stok_lama,
  p.stock AS stok_baru;
-- hasil: (1, 10, 8)
```

#### DELETE … USING

Hapus baris berdasarkan syarat di tabel lain.

- `DELETE FROM orders o` = tabel yang dihapus.
- `USING users u` = tabel lain yang dipakai untuk syarat.
- `WHERE u.id = o.user_id AND u.email = ...` = kondisi join dan filternya.
- Di MySQL ditulis `DELETE o FROM orders o JOIN users u ON ...`.

**Pakai kalau:** "hapus order cancelled milik user ini", atau hapus data yang cocok dengan daftar di tabel lain.

**Hati-hati:** kalau kondisi join lupa ditulis, setiap baris orders cocok dengan semua users, jadi semua order yang lolos filter lain ikut terhapus. Coba dulu sebagai `SELECT` atau jalankan di dalam `BEGIN`.

```sql
DELETE FROM orders o
USING users u
WHERE u.id = o.user_id
  AND u.email = 'budi@mail.com'
  AND o.status = 'cancelled'
RETURNING o.id, o.status;
-- hasil: (3, cancelled)
```

#### Pindah data dengan writable CTE ★

`DELETE ... RETURNING` di dalam `WITH`, lalu hasilnya langsung di-insert ke tabel lain.

- `WITH moved AS (DELETE ... RETURNING *)` = hapus baris dan kembalikan isinya sebagai tabel sementara `moved`.
- `INSERT INTO orders_archive SELECT * FROM moved` = masukkan baris yang tadi dihapus ke tabel arsip.
- Hapus dan insert terjadi dalam satu perintah, jadi atomik: kalau insert gagal, delete ikut batal.

**Pakai kalau:** mengarsipkan data lama, atau memindahkan job dari antrian ke tabel riwayat. MySQL tidak bisa melakukan ini dalam satu perintah.

**Hati-hati:** foreign key tetap berlaku. Menghapus order yang masih punya payment ditolak dengan `update or delete on table "orders" violates foreign key constraint "payments_order_id_fkey" on table "payments"`. Contoh di bawah hanya memindahkan order cancelled, yang tidak punya payment.

```sql
CREATE TABLE orders_archive (LIKE orders);

WITH moved AS (
    DELETE FROM orders
    WHERE status = 'cancelled'
    RETURNING *
)
INSERT INTO orders_archive
SELECT *
FROM moved
RETURNING id, status;
-- hasil: (3, cancelled). Tabel orders
--   tinggal id 1, 2, 4, 5, 6
```

#### TRUNCATE vs DELETE

Dua cara mengosongkan tabel.

- `DELETE FROM jobs` = hapus baris satu per satu. Bisa diberi `WHERE`, trigger DELETE berjalan, sequence tidak diulang.
- `TRUNCATE jobs RESTART IDENTITY` = kosongkan seluruh tabel sekaligus, jauh lebih cepat untuk tabel besar. `RESTART IDENTITY` mengulang id dari 1.
- Di PostgreSQL, `TRUNCATE` bisa di-rollback kalau dijalankan di dalam transaksi. Di MySQL tidak bisa.

**Pakai kalau:** `TRUNCATE` untuk mengosongkan tabel staging atau data test. `DELETE` untuk menghapus sebagian data.

**Hati-hati:** `TRUNCATE orders` ditolak dengan `cannot truncate a table referenced in a foreign key constraint` karena payments menunjuk ke orders. `TRUNCATE orders CASCADE` ikut mengosongkan **seluruh** tabel payments, jadi hati-hati.

```sql
DELETE FROM jobs;
INSERT INTO jobs DEFAULT VALUES
RETURNING id;
-- hasil: id = 4 (sequence lanjut)

TRUNCATE jobs RESTART IDENTITY;
INSERT INTO jobs DEFAULT VALUES
RETURNING id;
-- hasil: id = 1 (sequence diulang)
```

</div>

**Rekomendasi:** `UPDATE ... FROM (VALUES ...)` untuk update massal, `stock = stock - n WHERE stock >= n` untuk counter, writable CTE untuk memindahkan data. Selalu coba di dalam `BEGIN` dulu. Detail di [Insert, Update, Delete & Upsert](#postgresql--crud), bagian *Writable CTE* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus), dan [Tips SQL: Mengubah Data dengan Aman](#tips-sql--mengubah-data).

## Tanggal dan waktu

**Kegunaan:** laporan harian dan bulanan, filter "order bulan ini", batas waktu pembayaran, dan grafik yang bulan kosongnya tetap tampil.

<div class="versions">

#### Rentang setengah terbuka ★

`>=` awal dan `<` awal periode berikutnya.

- `created_at >= '2026-03-01'` = mulai tengah malam tanggal 1 Maret.
- `created_at < '2026-04-01'` = sampai sebelum tengah malam 1 April, jadi jam 23:30 tanggal 31 tetap ikut.
- Kolomnya dibandingkan apa adanya, jadi index di `created_at` bisa dipakai.
- Awal bulan dari tanggal mana saja: `date_trunc('month', x)` dan `date_trunc('month', x) + interval '1 month'`.

**Pakai kalau:** semua filter periode: hari ini, bulan ini, rentang tanggal dari form.

**Hati-hati:** tanggal tanpa jam pada kolom `TIMESTAMPTZ` dibaca sebagai tengah malam di zona waktu session. Pastikan session aplikasi memakai zona yang benar.

```sql
SELECT id, created_at
FROM orders
WHERE created_at >= '2026-03-01'
  AND created_at <  '2026-04-01'
ORDER BY id;
-- hasil: 4, 5, 6
--   (termasuk order jam 23:30 tanggal 31)
```

#### ::date dan BETWEEN

Dua cara yang sering ditulis, masing-masing punya jebakan.

- `created_at BETWEEN '2026-03-01' AND '2026-03-31'` = batas akhirnya `2026-03-31 00:00`, jadi order jam 23:30 tanggal 31 **hilang**.
- `created_at::date BETWEEN ...` = hasilnya benar, karena jamnya dibuang dulu.
- Tapi `created_at::date` mengubah kolom, jadi index biasa di `created_at` tidak dipakai (seq scan).

**Pakai kalau:** query sekali jalan di tabel kecil, atau di kolom yang memang bertipe `DATE`.

**Hati-hati:** index di `(created_at::date)` untuk kolom `TIMESTAMPTZ` ditolak dengan `functions in index expression must be marked IMMUTABLE`, karena hasilnya bergantung pada zona waktu session. Pakai rentang setengah terbuka saja.

```sql
SELECT id FROM orders
WHERE created_at BETWEEN
  '2026-03-01' AND '2026-03-31';
-- hasil: 4, 5 (order 6 jam 23:30 hilang)

SELECT id FROM orders
WHERE created_at::date BETWEEN
  '2026-03-01' AND '2026-03-31';
-- hasil: 4, 5, 6
--   (benar, tapi tidak memakai index)
```

#### date_trunc per bulan ★

Potong waktu ke awal periode, lalu kelompokkan.

- `date_trunc('month', created_at)` = ubah setiap waktu menjadi awal bulannya, misalnya `2026-03-31 23:30` menjadi `2026-03-01 00:00`.
- `::date` = buang jamnya supaya tampil `2026-03-01`.
- `GROUP BY 1` = kelompokkan berdasarkan kolom pertama di `SELECT`.
- Satuan lain: `'day'`, `'week'` (mulai Senin), `'year'`, `'hour'`.

**Pakai kalau:** laporan per hari, minggu, atau bulan. Hasilnya tetap bertipe waktu, jadi bisa diurutkan dan di-join.

**Hati-hati:** `date_trunc` pada `TIMESTAMPTZ` memakai zona waktu session. Session UTC bisa memasukkan order jam 05:00 WIB tanggal 1 April ke bulan Maret. `to_char(created_at, 'YYYY-MM')` juga bisa, tapi hasilnya teks.

```sql
SELECT
  date_trunc('month', created_at)::date
    AS bulan,
  COUNT(*) AS jumlah,
  SUM(total) AS omzet
FROM orders
GROUP BY 1
ORDER BY 1;
-- hasil: 2026-01-01 | 3 | 245000.00
--   2026-03-01 | 3 | 320000.00
--   (Februari tidak muncul)
```

#### generate_series untuk bulan kosong

Buat deret semua bulan, lalu `LEFT JOIN` ke data.

- `generate_series('2026-01-01'::timestamptz, '2026-03-01', interval '1 month')` = deret awal bulan: Januari, Februari, Maret.
- `LEFT JOIN orders o ON ... >= b.bulan AND ... < b.bulan + interval '1 month'` = pasangkan setiap bulan dengan order-nya memakai rentang setengah terbuka.
- `COUNT(o.id)` dan `COALESCE(SUM(...), 0)` = bulan tanpa order mendapat 0, bukan hilang.

**Pakai kalau:** grafik atau laporan yang setiap periodenya harus tampil, termasuk yang kosong. Di MySQL perlu recursive CTE untuk membuat deret.

**Hati-hati:** pakai `COUNT(o.id)`, bukan `COUNT(*)`, supaya bulan kosong bernilai 0. Deret dari `generate_series` dengan langkah interval bertipe `timestamptz`, walaupun titik awalnya `date`.

```sql
SELECT b.bulan::date AS bulan,
       COUNT(o.id) AS jumlah,
       COALESCE(SUM(o.total), 0) AS omzet
FROM generate_series(
  '2026-01-01'::timestamptz,
  '2026-03-01',
  interval '1 month'
) AS b(bulan)
LEFT JOIN orders o
       ON o.created_at >= b.bulan
      AND o.created_at < b.bulan +
        interval '1 month'
GROUP BY b.bulan
ORDER BY b.bulan;
-- hasil: 2026-01-01 | 3 | 245000.00
--        2026-02-01 | 0 | 0
--        2026-03-01 | 3 | 320000.00
```

#### Hitung dengan interval

Tambah atau kurangi waktu, dan hitung selisih tanggal.

- `created_at + interval '30 minutes'` = batas waktu bayar.
- `now() - interval '7 days'` = tujuh hari yang lalu, untuk filter "minggu terakhir".
- `date - date` = selisih dalam hari (angka bulat). `age(a, b)` = selisih dalam tahun, bulan, dan hari.
- `date + 30` = tambah 30 hari.

**Pakai kalau:** batas waktu bayar, masa berlaku voucher, "user yang tidak login 30 hari".

**Hati-hati:** `+ interval '1 month'` dari 31 Januari menjadi 28 Februari (tanggal terakhir bulan itu), bukan 3 Maret. `date + interval` hasilnya `timestamp` (ada jamnya), sedangkan `date + 30` tetap `date`.

```sql
SELECT
  id,
  created_at + interval '30 minutes'
    AS batas_bayar
FROM orders WHERE id = 5;
-- hasil: (5, 2026-03-15 16:30:00+07)

SELECT
  '2026-01-31'::date + interval '1 month'
    AS a,
  '2026-01-31'::date + 30 AS b,
  '2026-03-31'::date - '2026-01-31'::date
    AS selisih_hari,
  age(
    '2026-03-31'::date,
    '2026-01-31'::date
  ) AS umur;
-- hasil: a = 2026-02-28 00:00:00, b =
--   2026-03-02, selisih_hari = 59, umur = 2
--   mons
```

#### timestamptz vs timestamp

Simpan dengan zona waktu, tampilkan sesuai zona yang diminta.

- `TIMESTAMPTZ` = disimpan sebagai UTC, ditampilkan sesuai setting `TimeZone` session. Satu momen yang sama, tampilannya menyesuaikan.
- `TIMESTAMP` = tanpa zona. Offset `+07` di input dibuang begitu saja tanpa peringatan.
- `AT TIME ZONE 'Asia/Makassar'` = ubah `TIMESTAMPTZ` menjadi jam lokal di zona itu (hasilnya `TIMESTAMP`).

**Pakai kalau:** `TIMESTAMPTZ` untuk semua kolom "kapan sesuatu terjadi" (`created_at`, `paid_at`). `TIMESTAMP` hampir tidak pernah dibutuhkan.

**Hati-hati:** `::date`, `date_trunc`, dan filter dengan tanggal mengikuti zona session. Order jam 05:00 WIB tanggal 1 April adalah tanggal 31 Maret di session UTC. Set `TimeZone` di koneksi aplikasi, atau tulis `AT TIME ZONE 'Asia/Jakarta'` secara eksplisit.

```sql
SELECT
  '2026-03-31 23:30+07'::timestamptz AS tz,
  '2026-03-31 23:30+07'::timestamp AS no_tz;
-- hasil: tz = 2026-03-31 23:30:00+07, no_tz
--   = 2026-03-31 23:30:00 (offset dibuang)

SELECT
  created_at AT TIME ZONE 'UTC' AS utc,
  created_at AT TIME ZONE 'Asia/Makassar'
    AS wita
FROM orders WHERE id = 6;
-- hasil: utc = 2026-03-31 16:30:00, wita =
--   2026-04-01 00:30:00

SET TimeZone = 'UTC';
SELECT
  '2026-04-01 05:00+07'::timestamptz::date;
-- hasil: 2026-03-31
--   (di session Asia/Jakarta: 2026-04-01)
```

</div>

**Rekomendasi:** kolom `TIMESTAMPTZ`, filter dengan rentang setengah terbuka, laporan dengan `date_trunc`, dan `generate_series` kalau periode kosong harus tampil. Detail di bagian *date_trunc* dan *generate_series* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus) dan [Tips SQL: Laporan per Tanggal](#tips-sql--laporan-tanggal).

## JSONB dan array

**Kegunaan:** menyimpan data yang bentuknya berbeda-beda (detail pembayaran tiap metode, setting user) di kolom `JSONB`, dan daftar kecil (tag, label) di kolom array.

<div class="versions">

#### ->, ->>, dan #>>

Mengambil nilai dari JSONB.

- `metadata -> 'method'` = hasilnya **JSONB** (`"ewallet"`, masih dengan tanda kutip).
- `metadata ->> 'method'` = hasilnya **teks** (`ewallet`). Pakai ini untuk dibandingkan dengan teks atau ditampilkan.
- `metadata -> 'customer' ->> 'city'` = masuk bertingkat. `metadata #>> '{customer,city}'` = sama, ditulis sebagai path.
- `metadata -> 'tags' ->> 0` = elemen array JSON, indeks mulai dari **0**.

**Pakai kalau:** menampilkan atau memfilter satu nilai dari JSONB.

**Hati-hati:** `metadata -> 'method' = 'ewallet'` error (`invalid input syntax for type json`) karena membandingkan JSONB dengan teks. Pakai `->>`. Key yang tidak ada menghasilkan NULL, bukan error. Untuk angka, cast dulu: `(metadata ->> 'fee')::numeric`.

```sql
SELECT
  id,
  metadata -> 'method' AS json_val,
  metadata ->> 'method' AS text_val,
  metadata -> 'customer' ->> 'city' AS city,
  metadata #>> '{customer,city}'
    AS city_path,
  metadata -> 'tags' ->> 0 AS first_tag
FROM payments WHERE id = 1;
-- hasil: (1, "ewallet", ewallet, Jakarta,
--   Jakarta, promo)
```

#### @> (berisi) ★

"Apakah JSONB ini berisi potongan JSON berikut?"

- `metadata @> '{"method": "ewallet"}'` = key `method` bernilai `"ewallet"`.
- `metadata @> '{"tags": ["promo"]}'` = array `tags` berisi `"promo"` (elemen lain boleh ada).
- Bisa memakai index GIN di kolom `metadata`. Dengan data 50 ribu baris, EXPLAIN menunjukkan `Bitmap Index Scan on idx_payments_metadata`.

**Pakai kalau:** filter berdasarkan isi JSONB di tabel besar. Ini operator yang paling efisien untuk JSONB.

**Hati-hati:** `metadata ->> 'method' = 'ewallet'` hasilnya sama, tapi **tidak** memakai index GIN (EXPLAIN: `Seq Scan`). Kalau ingin `->>` cepat, buat expression index `ON payments ((metadata ->> 'method'))`.

```sql
SELECT id
FROM payments
WHERE metadata @> '{"method": "ewallet"}';
-- hasil: 1, 3

SELECT id
FROM payments
WHERE metadata @> '{"tags": ["promo"]}';
-- hasil: 1, 3
```

#### ? (key ada)

Cek apakah sebuah key, atau elemen teks di array JSON, ada.

- `metadata ? 'bank'` = punya key `bank`.
- `metadata ?| array['bank', 'provider']` = punya **salah satu** key ini. `?&` = punya **semua**.
- `metadata -> 'tags' ? 'new'` = array `tags` berisi teks `"new"`.
- Bisa memakai index GIN yang sama dengan `@>`.

**Pakai kalau:** memfilter data yang punya field tertentu, misalnya pembayaran yang mencatat bank.

**Hati-hati:** `?` hanya mengecek key di tingkat paling atas. Untuk key bertingkat, pakai `@>` atau `metadata -> 'customer' ? 'city'`.

```sql
SELECT id
FROM payments
WHERE metadata ? 'bank';
-- hasil: 2, 4

SELECT id
FROM payments
WHERE metadata -> 'tags' ? 'new';
-- hasil: 3
```

#### jsonb_set, ||, dan -

Mengubah sebagian isi JSONB tanpa menulis ulang semuanya.

- `jsonb_set(metadata, '{customer,city}', '"Surabaya"')` = ganti nilai di path itu. Nilai baru harus JSONB: teks ditulis `'"Surabaya"'` atau `to_jsonb('Surabaya'::text)`.
- `metadata || '{"status": "settled"}'` = gabungkan, key yang sama ditimpa.
- `metadata - 'bank'` = hapus key.

**Pakai kalau:** mengubah satu field (status, catatan) di kolom JSONB.

**Hati-hati:** `jsonb_set` diam-diam **tidak mengubah apa pun** kalau induk path-nya belum ada. Payment 3 tidak punya `customer`, jadi `'{customer,city}'` tidak dibuat. Kalau nilai barunya NULL, seluruh hasil `jsonb_set` menjadi NULL, dan kolom NOT NULL menolak dengan `null value in column "metadata"`.

```sql
UPDATE payments
SET metadata = jsonb_set(
  metadata,
  '{customer,city}',
  '"Surabaya"'
)
WHERE id = 1
RETURNING metadata -> 'customer';
-- hasil: {"city": "Surabaya"}

UPDATE payments
SET metadata = metadata ||
  '{"status": "settled"}'
WHERE id = 4 RETURNING metadata;
-- hasil: {"bank": "BCA", "method":
--   "transfer", "status": "settled"}

UPDATE payments
SET metadata = metadata - 'bank'
WHERE id = 4 RETURNING metadata;
-- hasil: {"method": "transfer", "status":
--   "settled"}
```

#### Cari di array

Kolom `TEXT[]`, bukan JSON, dengan operator khusus array.

- `'promo' = ANY(tags)` = array berisi `promo`.
- `tags @> ARRAY['promo', 'new']` = berisi **semua** elemen ini.
- `tags && ARRAY['new', 'vip']` = punya **minimal satu** elemen yang sama.
- `tags[1]` = elemen pertama. Indeks array PostgreSQL mulai dari **1**.

**Pakai kalau:** daftar kecil yang selalu dibaca bersama barisnya, seperti tag produk. `@>` dan `&&` bisa memakai index GIN.

**Hati-hati:** `cardinality(tags)` memberi 0 untuk array kosong, tapi `array_length(tags, 1)` memberi NULL. Kalau elemennya perlu data tambahan (nama, warna tag) atau perlu foreign key, pakai tabel penghubung.

```sql
SELECT id, name
FROM products
WHERE 'promo' = ANY(tags);
-- hasil: 1, 2, 5

SELECT id, name
FROM products
WHERE tags @> ARRAY['promo', 'new'];
-- hasil: 1

SELECT id, name
FROM products
WHERE tags && ARRAY['new', 'vip'];
-- hasil: 1, 4
```

#### Ubah dan uraikan array

Menambah, menghapus, dan mengubah array menjadi baris.

- `array_append(tags, 'sale')` = tambah di akhir. `array_remove(tags, 'promo')` = hapus semua elemen bernilai itu.
- `tags || 'sale'::text` = tambah elemen dengan operator.
- `unnest(tags)` = satu baris per elemen. Dengan `GROUP BY` bisa dihitung jumlah pemakaian setiap tag.

**Pakai kalau:** menambah atau menghapus tag, dan membuat statistik tag.

**Hati-hati:** `tags || 'sale'` tanpa `::text` error, karena `'sale'` dibaca sebagai array: `malformed array literal: "sale"`. Pakai `array_append` supaya aman.

```sql
SELECT unnest(tags) AS tag, COUNT(*)
FROM products GROUP BY 1 ORDER BY 2 DESC, 1;
-- hasil: promo 3, new 2

UPDATE products
SET tags = array_append(tags, 'sale')
WHERE id = 3
RETURNING tags;
-- hasil: {sale}

UPDATE products
SET tags = array_remove(tags, 'promo')
WHERE id = 1
RETURNING tags;
-- hasil: {new}
```

</div>

**Rekomendasi:** `->>` untuk membaca, `@>` dengan index GIN untuk memfilter, `jsonb_set` untuk mengubah satu field (pastikan induknya ada). Array cocok untuk tag sederhana. Detail di [JSONB](#postgresql--jsonb-array) dan bagian *Array* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus).

## CTE

**Kegunaan:** memecah query panjang menjadi langkah-langkah yang diberi nama, dan menelusuri data bertingkat seperti kategori, struktur organisasi, atau komentar balasan.

<div class="versions">

#### WITH biasa ★

Beri nama pada sebuah subquery, lalu pakai di query utama.

- `WITH paid AS (...)` = subquery bernama `paid`, berisi total paid per user.
- Query utama memakai `paid` seperti tabel biasa.
- Sejak PostgreSQL 12, CTE yang dipakai **sekali** dileburkan ke query utama (inlined). Filter dari luar ikut turun ke dalam, dan index tetap bisa dipakai.

**Pakai kalau:** query punya beberapa langkah, supaya mudah dibaca dari atas ke bawah. Tidak ada biaya tambahan dibanding subquery.

**Hati-hati:** CTE **tidak** dileburkan kalau dipakai lebih dari sekali, berisi fungsi volatile seperti `random()`, atau berisi `INSERT/UPDATE/DELETE`. Di EXPLAIN terlihat sebagai `CTE Scan`.

```sql
WITH paid AS (
    SELECT user_id, SUM(total) AS total
    FROM orders
    WHERE status = 'paid'
    GROUP BY user_id
)
SELECT u.name, p.total
FROM paid p
JOIN users u ON u.id = p.user_id
ORDER BY p.total DESC;
-- hasil: Budi 200000.00, Ani 170000.00,
--   Citra 90000.00
```

#### MATERIALIZED / NOT MATERIALIZED

Mengatur sendiri apakah CTE dihitung sekali dan disimpan, atau dileburkan.

- `AS MATERIALIZED` = hitung sekali, simpan hasilnya, filter dari luar tidak turun ke dalam (seperti PostgreSQL 11 ke bawah).
- `AS NOT MATERIALIZED` = paksa dileburkan, walaupun dipakai lebih dari sekali.
- Cek hasilnya dengan EXPLAIN: ada `CTE Scan on o` artinya materialized. Kalau plan langsung membaca tabel `orders` (tanpa `CTE Scan`), artinya dileburkan.

**Pakai kalau:** `MATERIALIZED` untuk CTE berat yang dipakai berkali-kali, atau untuk mencegah optimizer mengubah urutan kerja. `NOT MATERIALIZED` kalau CTE dipakai dua kali tapi filter luar harus memakai index.

**Hati-hati:** `MATERIALIZED` pada CTE besar membuat filter `WHERE id = 3` di luar tidak bisa memakai index, jadi seluruh isi CTE dihitung dulu. Jangan dipasang tanpa mengecek EXPLAIN.

```sql
EXPLAIN (COSTS OFF)
WITH o AS (SELECT * FROM orders)
SELECT *
FROM o
WHERE id = 3;
-- hasil: Index Scan using orders_pkey
--   on orders, Index Cond: (id = 3)
--   <- dileburkan, index primary key
--   terpakai
--   (di tabel kecil yang sudah di-ANALYZE
--   bisa juga Seq Scan on orders)

EXPLAIN (COSTS OFF)
WITH o AS MATERIALIZED
  (SELECT * FROM orders)
SELECT *
FROM o
WHERE id = 3;
-- hasil: CTE Scan on o, Filter: (id = 3) <-
--   dihitung dulu
--          CTE o -> Seq Scan on orders
```

#### WITH RECURSIVE

CTE yang memanggil dirinya sendiri, untuk data bertingkat.

- Bagian pertama (sebelum `UNION ALL`) = titik awal: kategori Makanan.
- Bagian kedua = langkah berulang: cari anak dari baris yang sudah ditemukan (`c.parent_id = t.id`). Berhenti kalau tidak ada anak lagi.
- `t.path || ' > ' || c.name` = susun jalur lengkap, `t.level + 1` = kedalaman.

**Pakai kalau:** pohon kategori, menu bertingkat, atasan-bawahan, komentar balasan.

**Hati-hati:** kalau datanya membentuk lingkaran (A induk B, B induk A), query berulang tanpa henti. Di PostgreSQL 14+, tambahkan `CYCLE id SET is_cycle USING visited` setelah kurung CTE untuk menghentikannya. Tipe kolom di bagian pertama dan kedua harus sama, kalau tidak hasilnya error `recursive query "tree" column ... has type ... in non-recursive term but type ... overall`.

```sql
WITH RECURSIVE tree AS (
    SELECT
      id,
      name,
      1 AS level,
      name AS path
    FROM categories WHERE id = 1
    UNION ALL
    SELECT
      c.id,
      c.name,
      t.level + 1,
      t.path || ' > ' || c.name
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, level, path
FROM tree
ORDER BY path;
-- hasil: 1 | 1 | Makanan
--        4 | 2 | Makanan > Bakso
--        2 | 2 | Makanan > Mie
--        3 | 3 | Makanan > Mie > Mie Kuah
```

</div>

**Rekomendasi:** `WITH` biasa untuk keterbacaan. `MATERIALIZED` hanya setelah dicek dengan EXPLAIN. `WITH RECURSIVE` untuk data bertingkat. Detail di [Subquery, Union & CTE](#postgresql--subquery-union-cte) dan bagian *MATERIALIZED* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus).

## Lock

**Kegunaan:** mencegah dua proses mengubah data yang sama bersamaan, misalnya dua checkout untuk stok terakhir, beberapa worker mengambil job dari antrian, atau cron yang tidak boleh jalan dobel.

Semua kartu di bagian ini dicoba dengan dua session `psql` bersamaan: session A memegang kunci, session B menjalankan query di kartu.

<div class="versions">

#### FOR UPDATE

Kunci baris yang dibaca sampai transaksi selesai.

- `SELECT ... FOR UPDATE` = baca baris sekaligus mengunci. Transaksi lain yang ingin mengubah atau mengunci baris yang sama harus **menunggu**.
- Kunci dilepas saat `COMMIT` atau `ROLLBACK`.
- `FOR SHARE` = kunci yang lebih lemah: orang lain masih boleh membaca dengan `FOR SHARE`, tapi tidak boleh mengubah.

**Pakai kalau:** pola "baca, hitung di aplikasi, lalu tulis" yang tidak bisa dijadikan satu `UPDATE`, misalnya transfer saldo antar dua akun.

**Hati-hati:** transaksi harus pendek. Jangan memanggil API luar sambil memegang kunci. Mengunci beberapa baris dengan urutan berbeda di dua transaksi bisa menyebabkan `deadlock detected`. Kunci dengan urutan yang sama, misalnya `ORDER BY id`.

```sql
BEGIN;
SELECT id, stock
FROM products
WHERE id = 1
FOR UPDATE;
-- hasil: (1, 10). Session lain yang
--   mengunci id 1 menunggu di sini
UPDATE products
SET stock = stock - 1
WHERE id = 1;
COMMIT;
-- kunci dilepas, session lain lanjut
```

#### NOWAIT dan lock_timeout

Jangan menunggu lama kalau baris sedang dikunci.

- `FOR UPDATE NOWAIT` = kalau baris sedang dikunci, langsung error. Tidak menunggu sama sekali.
- `SET lock_timeout = '1s'` = menunggu paling lama 1 detik, setelah itu error. Berlaku untuk semua jenis kunci di session itu.
- `SET LOCAL lock_timeout` di dalam transaksi = hanya berlaku sampai transaksi selesai.

**Pakai kalau:** request dari user yang lebih baik langsung gagal ("sedang diproses, coba lagi") daripada menggantung. `lock_timeout` juga penting untuk migrasi `ALTER TABLE` di production.

**Hati-hati:** error ini membuat transaksi rusak (`current transaction is aborted`), jadi harus `ROLLBACK` sebelum mencoba lagi. Aplikasi perlu menangkap error ini dan membedakannya dari error lain.

```sql
SELECT id
FROM jobs
WHERE id = 1
FOR UPDATE NOWAIT;
-- hasil: ERROR: could not obtain lock
--   on row in relation "jobs"

SET lock_timeout = '1s';
SELECT id FROM jobs WHERE id = 1 FOR UPDATE;
-- hasil (setelah 1 detik): ERROR: canceling
-- statement due to lock timeout
```

#### SKIP LOCKED ★

Lewati baris yang sedang dikunci, ambil baris berikutnya.

- Subquery `SELECT id ... ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED` = cari job pending paling awal yang **tidak** sedang dipegang worker lain, lalu kunci.
- `UPDATE ... SET status = 'processing' WHERE id = (...)` = tandai job itu dalam perintah yang sama.
- `RETURNING id, status` = worker langsung tahu job mana yang dia dapat.

**Pakai kalau:** antrian job dengan beberapa worker. Setiap worker mendapat job berbeda tanpa saling menunggu. Di MySQL perlu dua langkah (SELECT lalu UPDATE), di PostgreSQL cukup satu perintah.

**Hati-hati:** kalau `SKIP LOCKED` tidak ditulis, worker kedua menunggu sampai worker pertama selesai, jadi semua worker antre satu per satu. Kalau tidak ada job tersisa, hasilnya 0 baris. Itu tanda worker boleh istirahat sebentar.

```sql
-- session A sedang memegang job 1
-- (SELECT ... WHERE id = 1 FOR UPDATE)
UPDATE jobs
SET
  status = 'processing',
  started_at = now()
WHERE id = (
    SELECT id FROM jobs
    WHERE status = 'pending'
    ORDER BY id
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, status;
-- hasil: (2, processing). Job 1 dilewati,
--   tidak menunggu
```

#### Advisory lock

Kunci berdasarkan **angka** buatan sendiri, tidak terikat ke baris atau tabel.

- `pg_advisory_xact_lock(42)` = ambil kunci nomor 42, tunggu kalau sedang dipegang session lain. Otomatis dilepas saat transaksi selesai.
- `pg_try_advisory_lock(42)` = coba ambil tanpa menunggu: `true` kalau dapat, `false` kalau sedang dipegang.
- Versi tanpa `xact` adalah kunci **session**: tetap dipegang setelah `COMMIT`, sampai `pg_advisory_unlock(42)` dipanggil atau koneksi ditutup.

**Pakai kalau:** cron atau job yang tidak boleh jalan dobel di beberapa server, atau mengunci sesuatu yang belum punya baris (misalnya "proses import untuk merchant 42").

**Hati-hati:** kunci session (tanpa `xact`) bisa tertinggal kalau lupa di-unlock, apalagi lewat connection pool yang memakai ulang koneksi. Pilih `pg_advisory_xact_lock` kalau bisa. Unlock kunci yang tidak dipegang memberi `false` dan `WARNING: you don't own a lock of type ExclusiveLock`.

```sql
-- session A: BEGIN; SELECT
-- pg_advisory_lock(42),
-- pg_advisory_xact_lock(7); COMMIT;
SELECT
  pg_try_advisory_lock(42) AS dapat_42,
  pg_try_advisory_xact_lock(7) AS dapat_7;
-- hasil: dapat_42 = f (kunci session A
--   masih dipegang setelah COMMIT)
--   dapat_7 = t
--   (kunci xact sudah dilepas saat COMMIT)
```

</div>

**Rekomendasi:** `UPDATE ... WHERE id = (SELECT ... FOR UPDATE SKIP LOCKED) RETURNING` untuk antrian job, `pg_advisory_xact_lock` untuk mencegah proses dobel, dan `lock_timeout` supaya tidak menunggu tanpa batas. Detail di [Transaction, MVCC & Locking](#postgresql--transaction-lock) dan bagian *Advisory lock* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus).

## Index dan EXPLAIN

**Kegunaan:** mempercepat query yang sering dijalankan, seperti riwayat order per user, antrian order pending, login dengan email, dan filter JSONB.

Hasil EXPLAIN di bagian ini diambil setelah tabel diisi 20 ribu user, 200 ribu order, dan 50 ribu payment, lalu `ANALYZE`. Dengan 6 baris data contoh, PostgreSQL selalu memilih seq scan karena lebih murah.

<div class="versions">

#### Composite index ★

Satu index untuk beberapa kolom sekaligus.

- `ON orders (user_id, created_at)` = diurutkan berdasarkan `user_id`, lalu `created_at` di dalam setiap user.
- Cocok untuk `WHERE user_id = ? ORDER BY created_at DESC LIMIT 5`: PostgreSQL membaca index dari belakang (`Index Scan Backward`), tanpa sort.
- Index ini juga melayani `WHERE user_id = ?` saja.

**Pakai kalau:** query yang memfilter dengan `=` di satu kolom lalu mengurutkan atau memfilter rentang di kolom lain. Ini index yang paling sering dibutuhkan.

**Hati-hati:** urutan kolom penting. Index ini **tidak** dipakai untuk `WHERE created_at >= ...` saja, karena `created_at` bukan kolom pertama (hasil EXPLAIN: seq scan). PostgreSQL juga tidak membuat index otomatis untuk foreign key, jadi `orders.user_id` perlu index sendiri.

```sql
CREATE INDEX idx_orders_user_created
  ON orders (user_id, created_at);

EXPLAIN (COSTS OFF)
SELECT *
FROM orders
WHERE user_id = 42
ORDER BY created_at DESC
LIMIT 5;
-- hasil: Limit
--   -> Index Scan Backward using
--   idx_orders_user_created on orders
--               Index Cond: (user_id = 42)
```

#### Partial index

Index hanya untuk baris yang memenuhi syarat.

- `WHERE status = 'pending'` di `CREATE INDEX` = hanya order pending yang masuk index. Kalau pending hanya 5% data, index-nya kecil dan cepat.
- Query harus memuat syarat yang sama (`WHERE status = 'pending'`) supaya index dipakai.
- Partial unique index juga bisa dipakai untuk aturan "unik hanya untuk sebagian baris" (lihat bagian Insert dan upsert).

**Pakai kalau:** query sering mencari sebagian kecil data: order pending, job yang belum diproses, data yang belum dihapus (`deleted_at IS NULL`).

**Hati-hati:** query untuk status lain (`status = 'paid'`) tidak bisa memakai index ini (hasil EXPLAIN: seq scan + sort). MySQL tidak punya partial index.

```sql
CREATE INDEX idx_orders_pending
  ON orders (created_at)
  WHERE status = 'pending';

EXPLAIN (COSTS OFF)
SELECT id
FROM orders
WHERE status = 'pending'
ORDER BY created_at
LIMIT 10;
-- hasil: Limit -> Index Scan using
--   idx_orders_pending on orders
```

#### Expression index

Index dari hasil ekspresi, bukan dari kolom langsung.

- `ON users (lower(email))` = yang disimpan di index adalah email huruf kecil.
- Query harus memakai ekspresi yang **sama persis**: `WHERE lower(email) = lower($1)`.
- Ditambah `UNIQUE`, index ini mencegah email kembar beda huruf: `Key (lower(email))=(ani@mail.com) already exists`.

**Pakai kalau:** pencarian yang selalu memakai fungsi: `lower(email)`, `(metadata ->> 'method')`, atau tanggal lokal.

**Hati-hati:** fungsinya harus IMMUTABLE. `(created_at::date)` pada `TIMESTAMPTZ` ditolak dengan `functions in index expression must be marked IMMUTABLE`. Yang diterima: `((created_at AT TIME ZONE 'Asia/Jakarta')::date)`. `email ILIKE ...` tidak memakai index ini (hasil EXPLAIN: seq scan).

```sql
CREATE INDEX idx_users_email_lower
  ON users (lower(email));

EXPLAIN (COSTS OFF)
SELECT *
FROM users
WHERE lower(email) = lower('U42@mail.com');
-- hasil: Index Scan using
--   idx_users_email_lower on users
--   Index Cond:
--   (lower(email) = 'u42@mail.com'::text)
```

#### INCLUDE (covering index)

Simpan kolom tambahan di index supaya tabel tidak perlu dibaca.

- `ON orders (user_id) INCLUDE (total)` = index diurutkan berdasarkan `user_id`, dan setiap entri ikut menyimpan `total`.
- Query yang hanya butuh `user_id` dan `total` bisa dijawab dari index saja: `Index Only Scan`, `Heap Fetches: 0`.
- Kolom `INCLUDE` tidak ikut diurutkan, jadi tidak bisa dipakai untuk mencari atau mengurutkan.

**Pakai kalau:** query yang sangat sering dan hanya butuh satu dua kolom tambahan, misalnya total belanja per user.

**Hati-hati:** `Index Only Scan` butuh visibility map yang terbaru, jadi tabel harus sudah di-`VACUUM`. Sebelum vacuum, query yang sama di data uji masih berupa `Bitmap Heap Scan`. Index yang lebih besar juga membuat insert dan update lebih lambat.

```sql
CREATE INDEX idx_orders_user_incl
  ON orders (user_id)
  INCLUDE (total);
VACUUM ANALYZE orders;

EXPLAIN (
  ANALYZE,
  COSTS OFF,
  TIMING OFF,
  SUMMARY OFF
)
SELECT user_id, total
FROM orders
WHERE user_id = 42;
-- hasil: Index Only Scan using
--   idx_orders_user_incl on orders
--   (actual rows=10 loops=1)
--          Index Cond: (user_id = 42)
--          Heap Fetches: 0
```

#### GIN untuk JSONB

Index untuk mencari **di dalam** JSONB (dan array).

- `USING GIN (metadata)` = semua key dan nilai di JSONB masuk index.
- Dipakai oleh operator `@>`, `?`, `?|`, dan `?&`.
- Untuk kolom array (`tags`), GIN dipakai oleh `@>` dan `&&`.

**Pakai kalau:** tabel besar yang sering difilter berdasarkan isi JSONB atau array.

**Hati-hati:** `->>` tidak memakai index GIN. `WHERE metadata ->> 'bank' = 'BCA'` tetap seq scan, sedangkan `metadata @> '{"bank": "BCA"}'` memakai index. Tulis filternya dengan `@>`, atau buat expression index untuk `->>`.

```sql
CREATE INDEX idx_payments_metadata
  ON payments
  USING GIN (metadata);

EXPLAIN (COSTS OFF)
SELECT id
FROM payments
WHERE metadata @> '{"bank": "BCA"}';
-- hasil: Bitmap Heap Scan on payments
--   -> Bitmap Index Scan
--   on idx_payments_metadata

EXPLAIN (COSTS OFF)
SELECT id
FROM payments
WHERE metadata ->> 'bank' = 'BCA';
-- hasil: Seq Scan on payments
```

#### EXPLAIN ANALYZE ★

Jalankan query dan lihat apa yang benar-benar dilakukan database.

- `EXPLAIN` = rencana saja, query tidak dijalankan.
- `EXPLAIN (ANALYZE)` = query **dijalankan**, lalu ditampilkan jumlah baris asli (`actual rows`) dan waktunya.
- `BUFFERS` = jumlah halaman yang dibaca dari memori (`hit`) dan dari disk (`read`).
- Yang dicari: `Seq Scan` di tabel besar, `Rows Removed by Filter` yang besar, atau perkiraan baris yang jauh dari `actual rows`.

**Pakai kalau:** query lambat, atau setelah membuat index untuk memastikan index-nya dipakai.

**Hati-hati:** `EXPLAIN ANALYZE` pada `UPDATE` atau `DELETE` benar-benar mengubah data. Bungkus dengan `BEGIN; ... ROLLBACK;`. Hasil di tabel kecil tidak mewakili production, karena di tabel kecil seq scan memang lebih murah.

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT * FROM orders WHERE total = 5000;
-- hasil: Seq Scan on orders
--   (actual rows=667 loops=1)
--   Filter: (total = '5000'::numeric)
--          Rows Removed by Filter: 199339
--        Execution Time: 14.810 ms
-- 199 ribu baris dibuang untuk mendapat
-- 667: kandidat index di total
```

</div>

**Rekomendasi:** mulai dari composite index yang sesuai dengan `WHERE` + `ORDER BY` query yang paling sering, lalu buktikan dengan `EXPLAIN ANALYZE`. Partial, expression, dan GIN untuk kasus khusus. Detail di [Constraint, Index & Fulltext](#postgresql--constraint-index), bagian *Index khusus PostgreSQL* di [Fitur Khusus PostgreSQL](#postgresql--fitur-khusus), [Role, pg_hba.conf & EXPLAIN](#postgresql--role-explain), dan [Tips SQL: Index & Performa](#tips-sql--index-performa).
