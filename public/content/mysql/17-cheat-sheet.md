Ringkasan syntax MySQL untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Komentar `-- hasil:` di setiap kartu adalah hasil query itu pada data contoh di bawah. Hal yang khusus MySQL 8 dan hanya terlihat di server sungguhan (teks pesan error, lock antar dua session, isi `EXPLAIN`) ditulis sesuai dokumentasi MySQL 8.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Menyimpan data baru",
      "hint": "INSERT · ON DUPLICATE KEY UPDATE · REPLACE",
      "q": "Bagaimana kondisinya?",
      "options": [
        {
          "label": "Datanya pasti belum ada",
          "hint": "INSERT ... VALUES · INSERT ... SELECT",
          "q": "Datanya seperti apa?",
          "options": [
            {
              "label": "Satu baris saja",
              "hint": "INSERT ... VALUES",
              "cards": [
                "Menambah data (INSERT) / Satu baris ★"
              ]
            },
            {
              "label": "Banyak baris sekaligus",
              "hint": "INSERT ... VALUES (a, b), (c, d)",
              "cards": [
                "Menambah data (INSERT) / Banyak baris sekaligus ★"
              ]
            },
            {
              "label": "Diambil dari hasil query lain",
              "hint": "INSERT ... SELECT",
              "cards": [
                "Menambah data (INSERT) / Dari hasil SELECT"
              ]
            },
            {
              "label": "Mengisi semua kolom sesuai urutan tabel",
              "hint": "INSERT INTO tabel VALUES (...)",
              "cards": [
                "Menambah data (INSERT) / Tanpa daftar kolom"
              ]
            }
          ]
        },
        {
          "label": "Datanya mungkin sudah ada",
          "hint": "ON DUPLICATE KEY UPDATE · INSERT IGNORE",
          "q": "Kalau sudah ada, mau diapakan?",
          "options": [
            {
              "label": "Nilainya diperbarui",
              "hint": "ON DUPLICATE KEY UPDATE · AS new · VALUES()",
              "q": "Mau cara yang mana?",
              "options": [
                {
                  "label": "Cara standar yang disarankan",
                  "hint": "ON DUPLICATE KEY UPDATE · AS new",
                  "cards": [
                    "Upsert: insert atau update / ON DUPLICATE KEY UPDATE ★",
                    "Upsert: insert atau update / Alias AS new ★"
                  ]
                },
                {
                  "label": "Cara lama dengan VALUES()",
                  "hint": "ON DUPLICATE KEY UPDATE + VALUES()",
                  "cards": [
                    "Upsert: insert atau update / VALUES() cara lama"
                  ]
                }
              ]
            },
            {
              "label": "Dilewati saja, tanpa error",
              "hint": "INSERT IGNORE",
              "cards": [
                "Upsert: insert atau update / INSERT IGNORE"
              ]
            },
            {
              "label": "Dihapus lalu diganti baris baru",
              "hint": "REPLACE INTO",
              "cards": [
                "Upsert: insert atau update / REPLACE"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mengubah atau menghapus data",
      "hint": "UPDATE · DELETE · TRUNCATE",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Mengubah data",
          "hint": "UPDATE · CASE · JOIN · LIMIT",
          "q": "Mengubahnya bagaimana?",
          "options": [
            {
              "label": "Satu baris lewat key (id)",
              "hint": "UPDATE ... SET ... WHERE id = ?",
              "cards": [
                "Mengubah data (UPDATE) / Berdasarkan key ★"
              ]
            },
            {
              "label": "Hanya kalau kondisinya cocok, aman dari bentrok",
              "hint": "UPDATE ... SET qty = qty - n WHERE qty >= n",
              "cards": [
                "Mengubah data (UPDATE) / Update bersyarat (atomik) ★"
              ]
            },
            {
              "label": "Nilai berbeda untuk tiap baris dalam satu query",
              "hint": "UPDATE ... SET x = CASE id WHEN ... END",
              "cards": [
                "Mengubah data (UPDATE) / CASE untuk nilai berbeda"
              ]
            },
            {
              "label": "Nilainya diambil dari tabel lain",
              "hint": "UPDATE ... JOIN ... SET",
              "cards": [
                "Mengubah data (UPDATE) / UPDATE dengan JOIN"
              ]
            },
            {
              "label": "Hanya beberapa baris pertama menurut urutan",
              "hint": "UPDATE ... ORDER BY ... LIMIT",
              "cards": [
                "Mengubah data (UPDATE) / ORDER BY ... LIMIT"
              ]
            }
          ]
        },
        {
          "label": "Menghapus data",
          "hint": "DELETE · JOIN · LIMIT · TRUNCATE",
          "q": "Menghapusnya bagaimana?",
          "options": [
            {
              "label": "Satu baris lewat key (id)",
              "hint": "DELETE FROM ... WHERE id = ?",
              "cards": [
                "Menghapus data (DELETE) / Berdasarkan key ★"
              ]
            },
            {
              "label": "Berdasarkan data di tabel lain",
              "hint": "DELETE t FROM t JOIN ...",
              "cards": [
                "Menghapus data (DELETE) / DELETE dengan JOIN"
              ]
            },
            {
              "label": "Jutaan baris, sedikit demi sedikit",
              "hint": "DELETE ... ORDER BY ... LIMIT",
              "cards": [
                "Menghapus data (DELETE) / Bertahap dengan LIMIT ★"
              ]
            },
            {
              "label": "Mengosongkan seluruh tabel",
              "hint": "TRUNCATE TABLE · DELETE FROM",
              "cards": [
                "Menghapus data (DELETE) / TRUNCATE vs DELETE semua"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mencari dan memfilter data",
      "hint": "LIKE · REGEXP · IS NULL · EXISTS · BETWEEN",
      "q": "Memfilter berdasarkan apa?",
      "options": [
        {
          "label": "Teks",
          "hint": "LIKE · REGEXP · MATCH ... AGAINST",
          "q": "Mencari teksnya bagaimana?",
          "options": [
            {
              "label": "Diawali kata tertentu",
              "hint": "LIKE 'kata%'",
              "cards": [
                "Mencari teks / LIKE awalan ★"
              ]
            },
            {
              "label": "Mengandung kata tertentu di mana saja",
              "hint": "LIKE '%kata%'",
              "cards": [
                "Mencari teks / LIKE mengandung"
              ]
            },
            {
              "label": "Cocok dengan pola tertentu",
              "hint": "REGEXP",
              "cards": [
                "Mencari teks / REGEXP"
              ]
            },
            {
              "label": "Mencari kata di teks panjang, seperti search engine",
              "hint": "MATCH(kolom) AGAINST('kata')",
              "cards": [
                "Mencari teks / FULLTEXT (MATCH ... AGAINST)"
              ]
            }
          ]
        },
        {
          "label": "Nilai kosong (NULL)",
          "hint": "IS NULL · <=> · IFNULL · COALESCE",
          "q": "Mau melakukan apa?",
          "options": [
            {
              "label": "Mengecek apakah kolom kosong",
              "hint": "IS NULL · IS NOT NULL",
              "cards": [
                "Menangani NULL / IS NULL / IS NOT NULL ★"
              ]
            },
            {
              "label": "Mencari yang tidak sama dengan nilai, termasuk yang NULL",
              "hint": "<> · IS NULL · OR",
              "cards": [
                "Menangani NULL / Tidak sama, termasuk NULL"
              ]
            },
            {
              "label": "Membandingkan dua nilai yang bisa NULL",
              "hint": "<=>",
              "cards": [
                "Menangani NULL / Operator <=> (NULL-safe)"
              ]
            },
            {
              "label": "Mengganti NULL dengan nilai default",
              "hint": "IFNULL · COALESCE",
              "cards": [
                "Menangani NULL / IFNULL / COALESCE ★"
              ]
            }
          ]
        },
        {
          "label": "Tanggal dan waktu",
          "hint": ">= · < · DATE() · BETWEEN · DATE_FORMAT",
          "q": "Mau memfilter atau merekap?",
          "options": [
            {
              "label": "Memfilter",
              "hint": ">= · < · DATE() · BETWEEN · INTERVAL",
              "q": "Memfilternya bagaimana?",
              "options": [
                {
                  "label": "Rentang tanggal yang aman dan cepat",
                  "hint": ">= AND <",
                  "cards": [
                    "Filter dan rekap tanggal / Rentang >= dan < ★"
                  ]
                },
                {
                  "label": "Satu tanggal tertentu",
                  "hint": "DATE(kolom) = '...'",
                  "cards": [
                    "Filter dan rekap tanggal / DATE(kolom) = tanggal"
                  ]
                },
                {
                  "label": "Rentang dengan BETWEEN",
                  "hint": "BETWEEN ... AND ...",
                  "cards": [
                    "Filter dan rekap tanggal / BETWEEN (jebakan jam)"
                  ]
                },
                {
                  "label": "N hari terakhir",
                  "hint": "- INTERVAL N DAY",
                  "cards": [
                    "Filter dan rekap tanggal / INTERVAL (N hari terakhir)"
                  ]
                }
              ]
            },
            {
              "label": "Merekap per bulan",
              "hint": "DATE_FORMAT + GROUP BY",
              "cards": [
                "Filter dan rekap tanggal / Rekap per bulan (DATE_FORMAT)"
              ]
            }
          ]
        },
        {
          "label": "Data di tabel lain",
          "hint": "EXISTS · IN · JOIN · LEFT JOIN ... IS NULL",
          "q": "Datanya yang bagaimana?",
          "options": [
            {
              "label": "Yang punya pasangan di tabel lain",
              "hint": "EXISTS · IN · JOIN",
              "cards": [
                "Filter berdasarkan tabel lain / EXISTS ★",
                "Filter berdasarkan tabel lain / IN (subquery)",
                "Filter berdasarkan tabel lain / JOIN"
              ]
            },
            {
              "label": "Yang tidak punya pasangan di tabel lain",
              "hint": "NOT EXISTS · LEFT JOIN ... IS NULL · NOT IN",
              "cards": [
                "Filter berdasarkan tabel lain / NOT EXISTS ★",
                "Filter berdasarkan tabel lain / LEFT JOIN ... IS NULL",
                "Filter berdasarkan tabel lain / NOT IN (jebakan NULL)"
              ]
            }
          ]
        },
        {
          "label": "Isi kolom JSON",
          "hint": "-> · ->> · JSON_EXTRACT · JSON_CONTAINS",
          "q": "Mau melakukan apa?",
          "options": [
            {
              "label": "Mengambil nilai sebagai JSON",
              "hint": "->",
              "cards": [
                "Membaca JSON / Operator -> (nilai JSON)"
              ]
            },
            {
              "label": "Mengambil nilai sebagai teks biasa",
              "hint": "->>",
              "cards": [
                "Membaca JSON / Operator ->> (teks biasa) ★"
              ]
            },
            {
              "label": "Mengambil nilai dengan fungsi lengkap",
              "hint": "JSON_EXTRACT + JSON_UNQUOTE",
              "cards": [
                "Membaca JSON / JSON_EXTRACT + JSON_UNQUOTE"
              ]
            },
            {
              "label": "Mengecek apakah array berisi nilai tertentu",
              "hint": "JSON_CONTAINS",
              "cards": [
                "Membaca JSON / JSON_CONTAINS (cek isi array)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menghitung dan merekap",
      "hint": "COUNT · GROUP BY · HAVING · WITH ROLLUP",
      "q": "Apa yang dihitung?",
      "options": [
        {
          "label": "Jumlah baris atau nilai",
          "hint": "COUNT(*) · COUNT(kolom) · COUNT(DISTINCT)",
          "q": "Yang dihitung yang mana?",
          "options": [
            {
              "label": "Semua baris",
              "hint": "COUNT(*)",
              "cards": [
                "Menghitung dan merekap (agregasi) / COUNT(*) ★"
              ]
            },
            {
              "label": "Hanya baris yang kolomnya terisi",
              "hint": "COUNT(kolom)",
              "cards": [
                "Menghitung dan merekap (agregasi) / COUNT(kolom)"
              ]
            },
            {
              "label": "Nilai yang berbeda (tanpa duplikat)",
              "hint": "COUNT(DISTINCT kolom)",
              "cards": [
                "Menghitung dan merekap (agregasi) / COUNT(DISTINCT kolom)"
              ]
            }
          ]
        },
        {
          "label": "Rekap per kelompok",
          "hint": "GROUP BY · HAVING · SUM(CASE) · WITH ROLLUP",
          "q": "Rekapnya seperti apa?",
          "options": [
            {
              "label": "Jumlah per kelompok, lalu saring hasilnya",
              "hint": "GROUP BY + HAVING",
              "cards": [
                "Menghitung dan merekap (agregasi) / GROUP BY + HAVING ★"
              ]
            },
            {
              "label": "Beberapa angka bersyarat dalam satu query",
              "hint": "SUM(CASE WHEN ...) · SUM(kondisi)",
              "cards": [
                "Menghitung dan merekap (agregasi) / SUM(CASE WHEN ...) ★",
                "Menghitung dan merekap (agregasi) / SUM(kondisi) khas MySQL"
              ]
            },
            {
              "label": "Ditambah baris total keseluruhan",
              "hint": "GROUP BY ... WITH ROLLUP",
              "cards": [
                "Menghitung dan merekap (agregasi) / WITH ROLLUP"
              ]
            }
          ]
        },
        {
          "label": "Baris teratas per kelompok",
          "hint": "ROW_NUMBER · PARTITION BY · subquery · JOIN",
          "q": "Mau cara yang mana?",
          "options": [
            {
              "label": "Cara modern dan mudah dibaca",
              "hint": "ROW_NUMBER() OVER (PARTITION BY ...) + WITH",
              "cards": [
                "Top-N per kelompok / ROW_NUMBER + CTE ★",
                "Top-N per kelompok / ROW_NUMBER + derived table"
              ]
            },
            {
              "label": "Cara tanpa window function",
              "hint": "Subquery berkorelasi · JOIN ... MAX",
              "cards": [
                "Top-N per kelompok / Subquery berkorelasi",
                "Top-N per kelompok / JOIN ke MAX per kelompok"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Merangkai teks",
      "hint": "CONCAT · CONCAT_WS · GROUP_CONCAT",
      "q": "Teksnya mau dirangkai bagaimana?",
      "options": [
        {
          "label": "Menyambung beberapa kolom",
          "hint": "CONCAT · CONCAT_WS",
          "cards": [
            "Menggabung teks / CONCAT",
            "Menggabung teks / CONCAT_WS ★"
          ]
        },
        {
          "label": "Menggabung banyak baris jadi satu teks",
          "hint": "GROUP_CONCAT",
          "cards": [
            "Menggabung teks / GROUP_CONCAT"
          ]
        }
      ]
    },
    {
      "label": "Membagi hasil per halaman",
      "hint": "LIMIT ... OFFSET · WHERE id > ?",
      "q": "Datanya sebesar apa?",
      "options": [
        {
          "label": "Kecil, atau perlu lompat ke halaman tertentu",
          "hint": "LIMIT ... OFFSET",
          "cards": [
            "Pagination / LIMIT ... OFFSET"
          ]
        },
        {
          "label": "Besar, urut berdasarkan id",
          "hint": "WHERE id > ? ORDER BY id LIMIT",
          "cards": [
            "Pagination / Keyset berdasarkan id ★"
          ]
        },
        {
          "label": "Besar, urut terbaru dulu",
          "hint": "WHERE a < ? OR (a = ? AND id < ?)",
          "cards": [
            "Pagination / Keyset dua kolom (terbaru dulu)"
          ]
        }
      ]
    },
    {
      "label": "Mengunci baris",
      "hint": "FOR UPDATE · FOR SHARE · NOWAIT · SKIP LOCKED",
      "q": "Mengunci untuk apa?",
      "options": [
        {
          "label": "Membaca lalu mengubah, tanpa bentrok",
          "hint": "FOR UPDATE + START TRANSACTION",
          "cards": [
            "Mengunci baris (lock) / FOR UPDATE ★"
          ]
        },
        {
          "label": "Membaca sambil mencegah data diubah orang lain",
          "hint": "FOR SHARE",
          "cards": [
            "Mengunci baris (lock) / FOR SHARE"
          ]
        },
        {
          "label": "Tidak mau menunggu, langsung gagal kalau terkunci",
          "hint": "FOR UPDATE NOWAIT",
          "cards": [
            "Mengunci baris (lock) / FOR UPDATE NOWAIT"
          ]
        },
        {
          "label": "Antrean job, lewati baris yang sedang dikunci",
          "hint": "FOR UPDATE SKIP LOCKED",
          "cards": [
            "Mengunci baris (lock) / FOR UPDATE SKIP LOCKED"
          ]
        }
      ]
    },
    {
      "label": "Mempercepat query",
      "hint": "CREATE INDEX · EXPLAIN",
      "q": "Masalahnya apa?",
      "options": [
        {
          "label": "Filter dan urutan memakai beberapa kolom",
          "hint": "CREATE INDEX (a, b)",
          "cards": [
            "Index dan EXPLAIN / Composite index (leftmost prefix) ★"
          ]
        },
        {
          "label": "Query hanya butuh beberapa kolom, ingin tanpa membaca tabel",
          "hint": "CREATE INDEX (filter, kolom dibaca)",
          "cards": [
            "Index dan EXPLAIN / Covering index"
          ]
        },
        {
          "label": "Ingin tahu kenapa query lambat",
          "hint": "EXPLAIN",
          "cards": [
            "Index dan EXPLAIN / EXPLAIN ★"
          ]
        }
      ]
    }
  ]
}
```

## Tabel yang dipakai

```sql
CREATE TABLE categories (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE products (
    id          VARCHAR(10)  PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    category_id INT          NULL,
    price       INT UNSIGNED NOT NULL,
    quantity    INT UNSIGNED NOT NULL DEFAULT 0,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE customers (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    email VARCHAR(100) NULL UNIQUE,
    city  VARCHAR(50)  NULL
);

CREATE TABLE payments (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT         NULL,
    amount      INT         NOT NULL,
    status      VARCHAR(10) NOT NULL,
    paid_at     DATETIME    NOT NULL,
    metadata    JSON        NULL
);

CREATE TABLE product_stats (
    product_id VARCHAR(10) PRIMARY KEY,
    view_count INT NOT NULL
);

CREATE TABLE jobs (
    id     INT AUTO_INCREMENT PRIMARY KEY,
    status VARCHAR(10) NOT NULL
);
```

`categories`

| id | name |
| --- | --- |
| 1 | Makanan |
| 2 | Minuman |
| 3 | Snack |

`products` (kolom `created_at` tidak ditampilkan)

| id | name | category_id | price | quantity |
| --- | --- | --- | --- | --- |
| p0001 | Mie Ayam Original | 1 | 15000 | 100 |
| p0002 | Mie Ayam Bakso | 1 | 20000 | 0 |
| p0003 | Nasi Goreng Spesial | 1 | 18000 | 500 |
| p0004 | Es Teh Manis | 2 | 5000 | 300 |
| p0005 | Kopi Susu | 2 | 12000 | 50 |
| p0006 | Ayam Geprek | NULL | 22000 | 350 |

`customers`

| id | name | email | city |
| --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | Jakarta |
| 2 | Ani | ani@mail.com | Bandung |
| 3 | Citra | NULL | NULL |
| 4 | Dedi | dedi@mail.com | Jakarta |

`payments`

| id | customer_id | amount | status | paid_at | metadata |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 50000 | success | 2025-03-01 09:15:00 | `{"source": "web", "tags": ["promo"]}` |
| 2 | 2 | 30000 | success | 2025-03-01 20:40:00 | `{"source": "mobile", "device": "android"}` |
| 3 | 1 | 50000 | failed | 2025-03-02 11:00:00 | `{"source": "web"}` |
| 4 | 1 | 40000 | success | 2025-03-15 08:30:00 | NULL |
| 5 | NULL | 10000 | pending | 2025-03-31 23:59:00 | `{"source": "mobile", "device": "ios"}` |
| 6 | 3 | 25000 | success | 2025-04-01 00:00:00 | `{"source": "web", "tags": ["new", "promo"]}` |

`product_stats`

| product_id | view_count |
| --- | --- |
| p0001 | 10 |
| p0002 | 3 |

`jobs`

| id | status |
| --- | --- |
| 1 | pending |
| 2 | pending |
| 3 | done |

Setiap kartu dimulai dari data di atas (perubahan di satu kartu tidak terbawa ke kartu lain). Collation default MySQL 8 adalah `utf8mb4_0900_ai_ci`, jadi perbandingan teks tidak peka huruf besar-kecil: `'mie'` sama dengan `'Mie'`.

## Menambah data (INSERT)

**Kegunaan:** menyimpan data baru, misalnya produk baru dari form admin, import banyak baris dari file CSV, atau memindahkan data lama ke tabel arsip.

**Input:** tabel `products`.

<div class="versions">

#### Satu baris ★

`INSERT INTO tabel (kolom, ...) VALUES (nilai, ...)` menambah satu baris. Urutan nilai mengikuti urutan kolom yang kita tulis, bukan urutan kolom di tabel.

- Kolom yang tidak disebut diisi `DEFAULT`-nya (`quantity` jadi 0, `created_at` jadi waktu sekarang), atau `NULL` kalau kolomnya boleh NULL (`category_id`).
- Teks ditulis dengan tanda kutip tunggal `'...'`.

**Pakai kalau:** menyimpan satu data dari form atau request API. Ini cara standar.

**Hati-hati:** kolom `NOT NULL` tanpa default yang tidak disebut membuat insert gagal: `ERROR 1364: Field 'name' doesn't have a default value`. Id yang sudah dipakai gagal dengan `ERROR 1062: Duplicate entry 'p0001' for key 'products.PRIMARY'`.

```sql
INSERT INTO products (id, name, price)
VALUES ('p0007', 'Pisang Goreng', 8000);
-- hasil: 1 baris masuk
-- p0007 | Pisang Goreng | category_id NULL
-- | price 8000 | quantity 0
```

#### Banyak baris sekaligus ★

Satu `INSERT` dengan beberapa kelompok `VALUES (...)` dipisah koma.

- Semua baris dikirim dalam satu perintah, jadi hanya satu kali bolak-balik ke server.
- Satu perintah juga berarti satu kesatuan: kalau satu baris gagal (misalnya id dobel), tidak ada baris yang masuk.

**Pakai kalau:** menyimpan puluhan sampai ratusan baris, misalnya item-item pesanan atau import. Jauh lebih cepat daripada banyak `INSERT` satu per satu.

**Hati-hati:** satu query raksasa (puluhan ribu baris) bisa ditolak karena melebihi `max_allowed_packet`. Pecah per 500 sampai 1000 baris.

```sql
INSERT INTO products
  (id, name, category_id, price, quantity)
VALUES
    (
      'p0007',
      'Pisang Goreng',
      3,
      8000,
      40
    ),
    (
      'p0008',
      'Keripik Singkong',
      3,
      10000,
      25
    );
-- hasil: 2 baris masuk, jumlah produk jadi
--   8
```

#### Dari hasil SELECT

`INSERT INTO ... SELECT ...` memasukkan hasil query langsung ke tabel lain, tanpa lewat aplikasi.

- Kolom di `SELECT` dipasangkan dengan daftar kolom `INSERT` berdasarkan **urutan**, bukan nama.
- Semua filter `SELECT` (`WHERE`, `JOIN`) bisa dipakai.

**Pakai kalau:** mengarsipkan data lama, menyalin data ke tabel laporan, atau mengisi tabel baru dari tabel lama.

**Hati-hati:** urutan kolom yang tertukar tidak selalu error. Kalau tipenya cocok, data masuk ke kolom yang salah tanpa peringatan.

```sql
-- product_archive (id, name, price) sudah
-- dibuat
INSERT INTO product_archive
  (id, name, price)
SELECT id, name, price
FROM products
WHERE quantity = 0;
-- hasil: 1 baris masuk
-- p0002 | Mie Ayam Bakso | 20000
```

#### Tanpa daftar kolom

`INSERT INTO tabel VALUES (...)` tanpa menyebut kolom. Nilai harus diisi untuk **semua** kolom, sesuai urutan kolom di tabel.

**Pakai kalau:** hanya untuk coba-coba di console. Jangan di kode aplikasi.

**Hati-hati:** begitu tabel ditambah kolom baru, query ini langsung rusak karena jumlah nilainya tidak cocok lagi: `ERROR 1136: Column count doesn't match value count at row 1`. Lebih buruk lagi kalau urutan kolom berubah tapi jumlahnya sama: data masuk ke kolom yang salah.

```sql
INSERT INTO categories
VALUES (4, 'Dessert');
-- hasil: berhasil, karena categories punya
--   tepat 2 kolom

INSERT INTO categories VALUES ('Dessert');
-- hasil: ERROR 1136, jumlah nilai tidak
--   sama dengan jumlah kolom
```

</div>

**Rekomendasi:** selalu tulis daftar kolom, dan pakai satu `INSERT` banyak baris untuk data dalam jumlah banyak. Detail di [CRUD](#mysql--crud).

## Upsert: insert atau update

**Kegunaan:** menyimpan data yang mungkin sudah ada. Contohnya penghitung view produk (baris pertama dibuat, berikutnya ditambah), sinkronisasi data dari pihak ketiga, atau menyimpan pengaturan user.

**Input:** tabel `product_stats` (p0001 = 10, p0002 = 3). "Sudah ada" artinya nilai primary key atau kolom `UNIQUE` bentrok.

<div class="versions">

#### ON DUPLICATE KEY UPDATE ★

Kalau key belum ada, baris baru dimasukkan. Kalau sudah ada, bagian `UPDATE` dijalankan ke baris lama.

- Di dalam bagian `UPDATE`, nama kolom biasa (`view_count`) menunjuk ke **nilai lama** di tabel.
- Affected rows: 1 = baris baru masuk, 2 = baris lama di-update, 0 = baris lama sudah sama persis.

**Pakai kalau:** penghitung, "simpan atau perbarui", sinkronisasi. Ini cara upsert standar di MySQL.

**Hati-hati:** yang dicek adalah **semua** primary key dan `UNIQUE`. Kalau tabel punya lebih dari satu unique key, baris yang di-update bisa bukan baris yang kita kira.

```sql
INSERT INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 1)
ON DUPLICATE KEY UPDATE
  view_count = view_count + 1;
-- hasil: p0001 sudah ada, view_count 10 ->
--   11 (affected rows 2)

-- dengan p0003 (belum ada): baris baru
-- p0003 = 1 (affected rows 1)
```

#### Alias AS new ★

`AS new` memberi nama ke baris yang mau di-insert, sehingga **nilai baru** bisa dipakai di bagian `UPDATE` lewat `new.kolom`.

- `new` bukan keyword, hanya nama alias. Boleh diganti apa saja asal sama dengan yang ditulis setelah `AS`.
- Bekerja untuk insert banyak baris: setiap baris memakai nilainya sendiri.
- Butuh MySQL 8.0.19 ke atas.

**Pakai kalau:** menimpa data lama dengan data baru, misalnya sinkronisasi harga atau profil dari sistem lain.

**Hati-hati:** tanpa `AS new`, menulis `new.view_count` error `Unknown column`. Jangan tertukar dengan `NEW` di trigger, yang memang keyword bawaan.

```sql
INSERT INTO product_stats
  (product_id, view_count)
VALUES ('p0002', 4), ('p0004', 2) AS new
ON DUPLICATE KEY UPDATE
  view_count = new.view_count;
-- hasil:
-- p0002 sudah ada -> 3 diganti 4
-- p0004 belum ada -> baris baru, 2
```

#### VALUES() cara lama

`VALUES(kolom)` di dalam bagian `UPDATE` berarti "nilai yang tadi mau di-insert untuk kolom ini". Fungsinya sama dengan `new.kolom`.

**Pakai kalau:** server masih MySQL di bawah 8.0.19, atau membaca kode lama.

**Hati-hati:** sudah deprecated sejak MySQL 8.0.20 dan memunculkan warning. Untuk kode baru pakai alias `AS new`.

```sql
INSERT INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 5)
ON DUPLICATE KEY UPDATE view_count =
  view_count + VALUES(view_count);
-- hasil: p0001 = 10 + 5 = 15
```

#### INSERT IGNORE

Baris yang bentrok key-nya **dilewati diam-diam**, baris lain tetap masuk. Data lama tidak diubah sama sekali.

**Pakai kalau:** cukup memastikan data ada, tanpa perlu memperbarui. Misalnya mencatat "user sudah melihat notifikasi ini".

**Hati-hati:** `IGNORE` juga mengubah error lain menjadi warning. Contohnya kolom `NOT NULL` yang tidak diisi: barisnya tetap masuk dengan nilai kosong (`''` atau 0), bukan ditolak. Kesalahan data jadi tidak ketahuan.

```sql
INSERT IGNORE INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 1), ('p0005', 1);
-- hasil: affected rows 1
-- p0001 dilewati (tetap 10), p0005 masuk
-- dengan 1
```

#### REPLACE

`REPLACE` bukan update. Kalau key bentrok, baris lama **dihapus** lalu baris baru dimasukkan.

- Affected rows 2 (1 hapus + 1 insert).
- Kolom yang tidak disebut kembali ke `DEFAULT`, bukan mempertahankan nilai lama.

**Pakai kalau:** tabel kecil tanpa relasi yang isinya memang selalu diganti utuh. Jarang dibutuhkan.

**Hati-hati:** karena ada penghapusan, trigger `DELETE` ikut jalan dan `ON DELETE CASCADE` bisa menghapus data di tabel lain. Contoh di `products`: `REPLACE INTO products (id, name, price) VALUES ('p0001', 'Mie Ayam Original', 15000)` membuat `category_id` jadi NULL dan `quantity` jadi 0.

```sql
REPLACE INTO product_stats
  (product_id, view_count)
VALUES ('p0001', 1);
-- hasil: affected rows 2, p0001 = 1
--   (nilai lama 10 hilang)
```

</div>

**Rekomendasi:** `ON DUPLICATE KEY UPDATE`, dengan `AS new` kalau butuh nilai baru. Hindari `REPLACE` di tabel yang dirujuk foreign key. Detail di [CRUD](#mysql--crud).

## Menangani NULL

**Kegunaan:** mencari data yang belum diisi (customer tanpa email), menampilkan `-` untuk data kosong, dan membuat filter "bukan Jakarta" yang tidak diam-diam membuang baris kosong.

**Input:** tabel `customers` (Citra punya `email` dan `city` NULL).

<div class="versions">

#### IS NULL / IS NOT NULL ★

`NULL` artinya "tidak diketahui", bukan nol dan bukan teks kosong. Satu-satunya cara mengecek NULL adalah `IS NULL` atau `IS NOT NULL`.

- `kolom = NULL` hasilnya selalu NULL (bukan benar), jadi tidak ada baris yang lolos.
- `''` (teks kosong) bukan NULL. `'' IS NULL` hasilnya 0.

**Pakai kalau:** mencari data yang belum diisi atau sudah diisi.

**Hati-hati:** jangan menulis `= NULL` atau `<> NULL`. Tidak ada error, hasilnya hanya kosong, sehingga bug-nya sulit ketahuan.

```sql
SELECT id, name
FROM customers
WHERE email IS NULL;
-- hasil: 3 | Citra

SELECT id, name
FROM customers
WHERE email = NULL;
-- hasil: kosong (bukan error)
```

#### Tidak sama, termasuk NULL

`city <> 'Jakarta'` **tidak** mengembalikan baris yang `city`-nya NULL, karena `NULL <> 'Jakarta'` hasilnya NULL. Tambahkan `OR city IS NULL` kalau baris kosong juga mau ikut.

**Pakai kalau:** filter "selain X" dan baris yang belum diisi harus tetap muncul.

**Hati-hati:** jebakan yang sama ada di `NOT IN ('Jakarta', NULL)`: hasilnya selalu kosong karena ada NULL di daftar.

```sql
SELECT id, name
FROM customers
WHERE city <> 'Jakarta';
-- hasil: 2 | Ani   (Citra hilang)

SELECT id, name FROM customers
WHERE city <> 'Jakarta' OR city IS NULL;
-- hasil: 2 | Ani, 3 | Citra
```

#### Operator <=> (NULL-safe)

`<=>` adalah "sama dengan" yang memperlakukan NULL sebagai nilai biasa.

- `NULL <=> NULL` = 1, `1 <=> NULL` = 0. Hasilnya tidak pernah NULL.
- `NOT (a <=> b)` berarti "berbeda", termasuk kalau salah satunya NULL.

**Pakai kalau:** membandingkan dua kolom yang sama-sama boleh NULL, misalnya mendeteksi perubahan data (`NOT (old.city <=> new.city)`).

**Hati-hati:** `<=>` khas MySQL. Di PostgreSQL padanannya `IS NOT DISTINCT FROM`. Untuk kode yang dibaca banyak orang, `OR ... IS NULL` lebih mudah dipahami.

```sql
SELECT id, name FROM customers
WHERE NOT (city <=> 'Jakarta');
-- hasil: 2 | Ani, 3 | Citra

SELECT NULL <=> NULL, 1 <=> NULL;
-- hasil: 1 | 0
```

#### IFNULL / COALESCE ★

Mengganti NULL dengan nilai cadangan saat ditampilkan.

- `IFNULL(a, b)`: kalau `a` NULL, pakai `b`. Hanya dua argumen.
- `COALESCE(a, b, c, ...)`: ambil nilai pertama yang bukan NULL dari kiri. Standar SQL, jalan juga di PostgreSQL.

**Pakai kalau:** menampilkan `-` untuk data kosong, memberi nilai cadangan berlapis (email, lalu kota, lalu teks default), atau mengubah `SUM` kosong jadi 0.

**Hati-hati:** ini hanya mengubah tampilan hasil, data di tabel tetap NULL. Membungkus kolom di `WHERE` (`WHERE IFNULL(city, '') = ''`) membuat index kolom itu tidak terpakai.

```sql
SELECT
  name,
  IFNULL(email, '-') AS email,
  COALESCE(email, city, 'tidak ada kontak')
    AS kontak
FROM customers;
-- hasil (baris Citra):
-- Citra | - | tidak ada kontak
```

</div>

**Rekomendasi:** cek NULL selalu dengan `IS NULL`, dan ingat bahwa `<>` serta `NOT IN` membuang baris NULL. Detail di [SELECT](#mysql--select) dan [Fungsi](#mysql--fungsi).

## Mencari teks

**Kegunaan:** kotak pencarian produk, autocomplete nama, dan filter "mengandung kata tertentu".

**Input:** kolom `name` di tabel `products`.

<div class="versions">

#### LIKE awalan ★

`LIKE 'mie%'` mencari teks yang **diawali** "mie". `%` = nol atau lebih karakter apa saja, `_` = tepat satu karakter.

- Dengan collation `_ci`, huruf besar-kecil tidak dibedakan.
- Pola awalan masih bisa memakai index di kolom `name`, jadi tetap cepat di tabel besar.

**Pakai kalau:** autocomplete atau pencarian dari awal kata (kode produk, nama).

**Hati-hati:** karakter `%` dan `_` dari input user ikut dianggap pola. Escape dulu (`\%`, `\_`) kalau user boleh mengetik karakter itu.

```sql
SELECT id, name
FROM products
WHERE name LIKE 'mie%';
-- hasil: p0001 | Mie Ayam Original
--        p0002 | Mie Ayam Bakso
```

#### LIKE mengandung

`LIKE '%ayam%'` mencari teks yang **mengandung** "ayam" di mana saja, termasuk di awal dan di akhir.

**Pakai kalau:** tabel kecil (ribuan baris), atau pencarian di halaman admin yang jarang dipakai.

**Hati-hati:** `%` di depan membuat index tidak bisa dipakai, jadi MySQL membaca seluruh tabel. Di tabel besar ini lambat. Pakai fulltext index.

```sql
SELECT id, name
FROM products
WHERE name LIKE '%ayam%';
-- hasil: p0001 | Mie Ayam Original
--        p0002 | Mie Ayam Bakso
--        p0006 | Ayam Geprek
```

#### REGEXP

`REGEXP` mencocokkan regular expression. `|` = atau, `^` = awal teks, `$` = akhir teks.

- Di MySQL 8, `REGEXP` mengikuti collation kolom, jadi dengan `_ci` juga tidak peka huruf besar-kecil.
- Cocok untuk beberapa alternatif sekaligus tanpa menulis banyak `OR ... LIKE`.

**Pakai kalau:** pola yang tidak bisa ditulis dengan `LIKE`, misalnya "diawali mie atau nasi" (`'^(mie|nasi)'`) atau validasi format.

**Hati-hati:** seperti `LIKE '%...%'`, `REGEXP` tidak memakai index dan membaca seluruh tabel.

```sql
SELECT id, name
FROM products
WHERE name REGEXP 'goreng|geprek';
-- hasil: p0003 | Nasi Goreng Spesial
--        p0006 | Ayam Geprek
```

#### FULLTEXT (MATCH ... AGAINST)

Fulltext index memecah teks menjadi kata, lalu mencari berdasarkan kata, bukan pola karakter.

- Butuh index: `ALTER TABLE products ADD FULLTEXT INDEX ft_products_name (name);`
- Mode default (natural language) mengurutkan hasil berdasarkan relevansi.
- `IN BOOLEAN MODE` menerima operator: `+kata` wajib ada, `-kata` tidak boleh ada.

**Pakai kalau:** pencarian teks di tabel besar (judul artikel, nama produk, deskripsi).

**Hati-hati:** yang dicari adalah kata utuh. Kata pendek (di InnoDB kurang dari 3 karakter, `innodb_ft_min_token_size`) dan stopword tidak diindeks. Mencari sebagian kata (`'goren'`) tidak cocok, kecuali dengan `goren*` di boolean mode.

```sql
SELECT id, name FROM products
WHERE MATCH(name) AGAINST('goreng');
-- hasil: p0003 | Nasi Goreng Spesial

SELECT id, name FROM products
WHERE MATCH(name)
  AGAINST('+mie -bakso' IN BOOLEAN MODE);
-- hasil: p0001 | Mie Ayam Original
```

</div>

**Rekomendasi:** `LIKE 'awal%'` untuk autocomplete, fulltext untuk pencarian kata di tabel besar. `LIKE '%...%'` dan `REGEXP` hanya untuk tabel kecil. Detail di [SELECT](#mysql--select), [Constraint & Index](#mysql--constraint-index), dan [Tips: Filter & Pencarian](#tips-sql--filter-pencarian).

## Filter berdasarkan tabel lain

**Kegunaan:** mencari data yang punya pasangan di tabel lain (customer yang pernah bayar sukses) atau yang **tidak** punya pasangan (customer yang belum pernah bayar, kategori tanpa produk).

**Input:** tabel `customers` dan `payments`. Perhatikan payment id 5 yang `customer_id`-nya NULL.

<div class="versions">

#### EXISTS ★

`EXISTS (subquery)` bernilai benar kalau subquery menemukan **minimal satu** baris. Subquery-nya menyambung ke baris luar lewat `p.customer_id = c.id` (disebut subquery berkorelasi).

- MySQL berhenti mencari begitu ketemu satu baris, jadi isi `SELECT` di dalamnya tidak penting. `SELECT 1` hanya kebiasaan.
- Setiap customer muncul paling banyak sekali, walaupun pembayarannya banyak.

**Pakai kalau:** "tampilkan A yang punya B", terutama kalau syaratnya lebih dari satu kolom.

**Hati-hati:** lupa menulis `p.customer_id = c.id` membuat subquery tidak tersambung. Hasilnya semua customer (kalau ada satu saja pembayaran sukses di tabel), bukan hanya yang punya pembayaran.

```sql
SELECT id, name FROM customers c
WHERE EXISTS (
    SELECT 1 FROM payments p
    WHERE p.customer_id = c.id
      AND p.status = 'success'
);
-- hasil: 1 | Budi, 2 | Ani, 3 | Citra
```

#### IN (subquery)

`IN (subquery)` mengecek apakah nilai ada di daftar yang dihasilkan subquery. Hasilnya sama dengan `EXISTS` untuk kasus satu kolom.

**Pakai kalau:** syaratnya hanya satu kolom dan subquery-nya sederhana. Lebih mudah dibaca daripada `EXISTS`.

**Hati-hati:** versi `IN` aman walaupun subquery berisi NULL. Masalah NULL baru muncul di `NOT IN` (kartu terakhir).

```sql
SELECT id, name FROM customers
WHERE id IN (
    SELECT customer_id
    FROM payments
    WHERE status = 'success'
);
-- hasil: 1 | Budi, 2 | Ani, 3 | Citra
```

#### JOIN

`JOIN` menyambungkan setiap customer dengan **setiap** pembayarannya, jadi satu customer bisa muncul berkali-kali.

**Pakai kalau:** kolom dari tabel kedua juga mau ditampilkan (misalnya `amount`, `paid_at`).

**Hati-hati:** kalau hanya ingin daftar customer, baris jadi dobel (Budi punya 2 pembayaran sukses). Menambal dengan `DISTINCT` bekerja, tapi MySQL tetap menyambung semua baris dulu baru membuang yang dobel.

```sql
SELECT c.id, c.name
FROM customers c
JOIN payments p ON p.customer_id = c.id
WHERE p.status = 'success';
-- hasil: 1 | Budi, 2 | Ani, 1 | Budi, 3 |
--   Citra (Budi dua kali)
```

#### NOT EXISTS ★

Kebalikan `EXISTS`: ambil baris yang subquery-nya **tidak** menemukan apa pun. Ini disebut anti-join.

- NULL di `payments.customer_id` tidak berpengaruh, karena `NULL = c.id` tidak pernah cocok dengan customer mana pun.

**Pakai kalau:** "A yang tidak punya B": customer yang belum pernah bayar, kategori tanpa produk, user yang belum verifikasi.

**Hati-hati:** syarat tambahan untuk tabel kedua (misalnya "belum pernah bayar **sukses**") harus ditaruh di dalam subquery, bukan di `WHERE` luar.

```sql
SELECT id, name FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM payments p
    WHERE p.customer_id = c.id
);
-- hasil: 4 | Dedi
```

#### LEFT JOIN ... IS NULL

`LEFT JOIN` mempertahankan semua customer. Customer tanpa pembayaran mendapat kolom `p.*` berisi NULL, lalu `WHERE p.id IS NULL` mengambil baris itu saja.

- Cek kolom yang pasti tidak NULL kalau pasangannya ada, biasanya primary key (`p.id`).

**Pakai kalau:** hasilnya sama dengan `NOT EXISTS`. Pakai kalau tim lebih terbiasa dengan bentuk join.

**Hati-hati:** syarat untuk tabel kanan (misalnya `p.status = 'success'`) harus di `ON`, bukan di `WHERE`. Di `WHERE`, syarat itu membuang baris NULL dan hasilnya selalu kosong.

```sql
SELECT c.id, c.name
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;
-- hasil: 4 | Dedi
```

#### NOT IN (jebakan NULL)

`x NOT IN (a, b, NULL)` artinya `x <> a AND x <> b AND x <> NULL`. Bagian terakhir selalu NULL, jadi tidak ada baris yang lolos.

- `payments.customer_id` berisi satu NULL (payment id 5), sehingga hasilnya **kosong**, padahal Dedi belum pernah bayar.
- Hal yang sama terjadi di `categories` vs `products`: Snack tidak punya produk, tapi `NOT IN (SELECT category_id FROM products)` kosong karena Ayam Geprek tidak punya kategori.

**Pakai kalau:** daftarnya ditulis manual (`NOT IN ('failed', 'pending')`) atau kolom subquery-nya `NOT NULL`.

**Hati-hati:** kalau tetap memakai `NOT IN` dengan subquery, tambahkan `WHERE kolom IS NOT NULL` di subquery.

```sql
SELECT id, name FROM customers
WHERE id NOT IN
  (SELECT customer_id FROM payments);
-- hasil: kosong

SELECT id, name FROM customers
WHERE id NOT IN (
    SELECT customer_id
    FROM payments
    WHERE customer_id IS NOT NULL
);
-- hasil: 4 | Dedi
```

</div>

**Rekomendasi:** `EXISTS` untuk "yang punya pasangan" dan `NOT EXISTS` untuk "yang tidak punya pasangan". Jangan `NOT IN` dengan subquery yang kolomnya boleh NULL. Detail di [Subquery, UNION & CTE](#mysql--subquery-union-cte) dan [Relasi & JOIN](#mysql--relasi-join).

## Menghitung dan merekap (agregasi)

**Kegunaan:** angka di dashboard (jumlah transaksi, jumlah customer aktif), total omzet per status, dan laporan per customer.

**Input:** tabel `payments` (6 baris, satu baris `customer_id` NULL).

<div class="versions">

#### COUNT(*) ★

`COUNT(*)` menghitung **semua baris**, apa pun isinya, termasuk baris yang kolomnya NULL.

**Pakai kalau:** "ada berapa baris": jumlah transaksi, jumlah produk.

**Hati-hati:** setelah `LEFT JOIN`, baris "tanpa pasangan" tetap terhitung 1. Dedi yang belum pernah bayar mendapat `COUNT(*)` = 1. Untuk kasus itu pakai `COUNT(p.id)`.

```sql
SELECT COUNT(*) AS semua FROM payments;
-- hasil: 6
```

#### COUNT(kolom)

`COUNT(kolom)` menghitung baris yang kolom itu **bukan NULL**.

**Pakai kalau:** menghitung data yang terisi saja, atau menghitung pasangan setelah `LEFT JOIN` (`COUNT(p.id)`), supaya yang tidak punya pasangan bernilai 0.

**Hati-hati:** nilai dobel tetap dihitung semua. Customer 1 punya tiga pembayaran, jadi terhitung tiga kali.

```sql
SELECT COUNT(customer_id) AS ada_customer
FROM payments;
-- hasil: 5   (payment id 5 tidak dihitung)

SELECT
  c.name,
  COUNT(*) AS salah,
  COUNT(p.id) AS benar
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
GROUP BY c.id, c.name;
-- hasil (baris Dedi): Dedi | 1 | 0
```

#### COUNT(DISTINCT kolom)

`COUNT(DISTINCT kolom)` membuang nilai dobel dulu, baru menghitung. NULL tidak ikut dihitung.

**Pakai kalau:** "ada berapa yang berbeda": jumlah customer yang pernah bayar, jumlah kota.

**Hati-hati:** `DISTINCT` di `SUM` hampir selalu salah. `SUM(DISTINCT amount)` = 155000, bukan 205000, karena payment 1 dan 3 kebetulan sama-sama 50000 dan salah satunya dibuang.

```sql
SELECT COUNT(DISTINCT customer_id)
  AS customer_unik
FROM payments;
-- hasil: 3   (customer 1, 2, 3)
```

#### GROUP BY + HAVING ★

`GROUP BY` mengelompokkan baris dengan nilai sama, lalu fungsi agregat dihitung per kelompok.

- `WHERE` menyaring **baris** sebelum dikelompokkan.
- `HAVING` menyaring **kelompok** setelah dihitung, dan boleh memakai `SUM`, `COUNT`.

**Pakai kalau:** total per status, per customer, per kategori, lalu ambil kelompok yang memenuhi syarat.

**Hati-hati:** setiap kolom di `SELECT` harus ada di `GROUP BY` atau dibungkus agregat. `SELECT status, amount FROM payments GROUP BY status` ditolak (`ERROR 1055`, mode `ONLY_FULL_GROUP_BY`). `SUM` tanpa baris sama sekali menghasilkan NULL, bukan 0: bungkus dengan `COALESCE(SUM(amount), 0)`.

```sql
SELECT
  customer_id,
  COUNT(*) AS jumlah,
  SUM(amount) AS total
FROM payments
WHERE status = 'success'
GROUP BY customer_id
HAVING SUM(amount) > 30000;
-- hasil: 1 | 2 | 90000
```

#### SUM(CASE WHEN ...) ★

`CASE` di dalam agregat menghitung beberapa kondisi dalam **satu** query (disebut conditional aggregation).

- `COUNT(CASE WHEN ... THEN 1 END)`: tanpa `ELSE`, baris yang tidak cocok jadi NULL dan tidak dihitung.
- `SUM(CASE WHEN ... THEN amount ELSE 0 END)`: `ELSE 0` supaya hasilnya 0, bukan NULL.

**Pakai kalau:** laporan dengan banyak kolom angka (jumlah sukses, jumlah gagal, nominal sukses) per kelompok. Standar SQL, jalan juga di PostgreSQL.

**Hati-hati:** jangan menulis `ELSE 0` di `COUNT`. 0 bukan NULL, jadi tetap dihitung dan hasilnya sama dengan `COUNT(*)`.

```sql
SELECT
  customer_id,
  COUNT(*) AS jumlah,
  COUNT(
    CASE WHEN status = 'success' THEN 1 END
  ) AS sukses,
  SUM(
    CASE
      WHEN status = 'success' THEN amount
      ELSE 0
    END
  ) AS nominal_sukses
FROM payments
GROUP BY customer_id;
-- hasil:
-- NULL | 1 | 0 | 0
-- 1    | 3 | 2 | 90000
-- 2    | 1 | 1 | 30000
-- 3    | 1 | 1 | 25000
```

#### SUM(kondisi) khas MySQL

Di MySQL, perbandingan seperti `status = 'success'` menghasilkan 1 atau 0, jadi bisa langsung dijumlahkan.

- `SUM(kondisi)` = jumlah baris yang cocok.
- `AVG(kondisi) * 100` = persentase baris yang cocok.

**Pakai kalau:** query cepat di MySQL dan tim sudah paham triknya. Lebih pendek daripada `CASE`.

**Hati-hati:** tidak jalan di PostgreSQL (boolean tidak bisa di-`SUM`). Kalau query harus bisa dipindah ke database lain, pakai `CASE`.

```sql
SELECT
  customer_id,
  SUM(status = 'success') AS sukses,
  ROUND(AVG(status = 'success') * 100)
    AS persen_sukses
FROM payments
GROUP BY customer_id;
-- hasil (customer 1): 1 | 2 | 67
```

#### WITH ROLLUP

`WITH ROLLUP` menambahkan baris total di akhir hasil `GROUP BY`. Di baris tambahan itu, kolom yang dikelompokkan berisi NULL.

- `GROUPING(status)` bernilai 1 di baris total, berguna untuk memberi label "TOTAL" (MySQL 8.0.1 ke atas).

**Pakai kalau:** laporan sederhana yang butuh subtotal dan grand total dalam satu query.

**Hati-hati:** NULL di baris total bisa tertukar dengan NULL asli di data. Pakai `GROUPING()`, bukan `COALESCE(status, 'TOTAL')`. Untuk laporan rumit, menghitung total di aplikasi sering lebih mudah dirawat.

```sql
SELECT
  IF(GROUPING(status), 'TOTAL', status)
    AS status,
  SUM(amount) AS total
FROM payments
GROUP BY status WITH ROLLUP;
-- hasil:
-- failed  | 50000
-- pending | 10000
-- success | 145000
-- TOTAL   | 205000
```

</div>

**Rekomendasi:** `COUNT(*)` untuk jumlah baris, `COUNT(p.id)` setelah `LEFT JOIN`, dan `SUM(CASE ...)` untuk laporan banyak kondisi. Detail di [Aggregate](#mysql--aggregate) dan [Tips: Join & Agregasi](#tips-sql--join-agregasi).

## Top-N per kelompok

**Kegunaan:** produk termahal di setiap kategori, transaksi terakhir setiap customer, atau 3 nilai tertinggi di setiap kelas.

**Input:** tabel `products`. Ayam Geprek (tanpa kategori) tidak diikutkan.

<div class="versions">

#### ROW_NUMBER + CTE ★

`ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` memberi nomor urut 1, 2, 3, ... di setiap kelompok. Lalu ambil nomor yang diinginkan.

- `PARTITION BY category_id`: nomor dimulai lagi dari 1 di setiap kategori.
- `ORDER BY price DESC`: nomor 1 = harga tertinggi.
- `WITH ranked AS (...)` (CTE) memberi nama ke hasil antara, supaya query utamanya pendek. Window function tidak bisa langsung dipakai di `WHERE`, jadi harus dibungkus dulu.

**Pakai kalau:** top-1 atau top-N per kelompok. Ganti `rn = 1` menjadi `rn <= 3` untuk 3 teratas. Butuh MySQL 8.0 ke atas.

**Hati-hati:** kalau ada harga yang sama, `ROW_NUMBER` memilih salah satu, dan yang terpilih tidak pasti. Tambahkan kolom unik di `ORDER BY` (`price DESC, id`) supaya hasilnya selalu sama. Pakai `RANK()` kalau yang seri harus ikut semua.

```sql
WITH ranked AS (
    SELECT
      id,
      name,
      category_id,
      price,
      ROW_NUMBER() OVER (
        PARTITION BY category_id
        ORDER BY price DESC
      ) AS rn
    FROM products
    WHERE category_id IS NOT NULL
)
SELECT category_id, id, name, price
FROM ranked
WHERE rn = 1;
-- hasil: 1 | p0002 | Mie Ayam Bakso | 20000
--        2 | p0005 | Kopi Susu      | 12000
```

#### ROW_NUMBER + derived table

Sama seperti versi CTE, tapi query antaranya ditulis langsung di `FROM (...) AS ranked` (disebut derived table).

**Pakai kalau:** query pendek yang hanya sekali memakai hasil antara. Hasil dan kecepatannya sama dengan versi CTE.

**Hati-hati:** derived table wajib diberi alias (`AS ranked`). Kalau hasil antara dipakai dua kali atau bertingkat, CTE jauh lebih mudah dibaca.

```sql
SELECT category_id, id, name, price
FROM (
    SELECT
      id,
      name,
      category_id,
      price,
      ROW_NUMBER() OVER (
        PARTITION BY category_id
        ORDER BY price DESC
      ) AS rn
    FROM products
    WHERE category_id IS NOT NULL
) AS ranked
WHERE rn = 1;
-- hasil: sama dengan versi CTE
```

#### Subquery berkorelasi

Untuk setiap produk, subquery mencari harga tertinggi di kategorinya. Produk yang harganya sama dengan harga itu diambil.

**Pakai kalau:** server MySQL 5.7 (belum ada window function), atau hanya butuh top-1.

**Hati-hati:** produk yang seri **ikut semua**. Kalau Nasi Goreng juga 20000, kategori 1 mengembalikan 2 baris. Untuk top-N lebih dari 1, versi ini jadi rumit. Butuh index di `(category_id, price)` supaya tidak lambat.

```sql
SELECT p.category_id, p.id, p.name, p.price
FROM products p
WHERE p.price = (
    SELECT MAX(p2.price) FROM products p2
    WHERE p2.category_id = p.category_id
);
-- hasil: 1 | p0002 | Mie Ayam Bakso | 20000
--        2 | p0005 | Kopi Susu      | 12000
```

#### JOIN ke MAX per kelompok

Hitung dulu harga tertinggi per kategori di derived table, lalu join balik ke `products` untuk mengambil baris lengkapnya.

**Pakai kalau:** alternatif subquery berkorelasi di MySQL lama. MySQL menghitung `MAX` per kategori sekali saja.

**Hati-hati:** sama seperti subquery berkorelasi: produk seri ikut semua, dan hanya praktis untuk top-1.

```sql
SELECT p.category_id, p.id, p.name, p.price
FROM products p
JOIN (
    SELECT
      category_id,
      MAX(price) AS max_price
    FROM products
    GROUP BY category_id
) m ON m.category_id = p.category_id
  AND m.max_price = p.price;
-- hasil: sama dengan subquery berkorelasi
```

</div>

**Rekomendasi:** `ROW_NUMBER` dengan CTE di MySQL 8, dengan kolom unik di `ORDER BY` supaya hasilnya stabil. Detail di [Window Function](#mysql--window-function), [Subquery, UNION & CTE](#mysql--subquery-union-cte), dan [Tips: Ranking & Top-N](#tips-sql--ranking-top-n).

## Pagination

**Kegunaan:** daftar transaksi per halaman, infinite scroll di aplikasi, dan endpoint API yang mengembalikan data sedikit-sedikit.

**Input:** tabel `payments` (id 1 sampai 6), 2 baris per halaman.

<div class="versions">

#### LIMIT ... OFFSET

`LIMIT n OFFSET m` melewati `m` baris lalu mengambil `n` baris. Rumusnya `OFFSET (halaman - 1) * ukuran`.

- `LIMIT 2, 2` (offset dulu, lalu jumlah) sama dengan `LIMIT 2 OFFSET 2`.
- Selalu pakai `ORDER BY` dengan kolom unik, supaya urutan antar halaman tidak berubah.

**Pakai kalau:** halaman bernomor (1, 2, 3, ...) di tabel kecil sampai menengah, atau halaman admin.

**Hati-hati:** MySQL tetap membaca semua baris yang dilewati. `OFFSET 100000` berarti membaca 100.000 baris lalu membuangnya, jadi makin ke belakang makin lambat. Kalau ada data baru masuk saat user pindah halaman, baris bisa muncul dua kali.

```sql
-- halaman 2
SELECT id, amount FROM payments
ORDER BY id
LIMIT 2 OFFSET 2;
-- hasil: 3 | 50000
--        4 | 40000
```

#### Keyset berdasarkan id ★

Bukan "lewati sekian baris", tapi "ambil yang id-nya lebih besar dari id terakhir di halaman sebelumnya". Id terakhir itu disebut cursor dan dikirim balik oleh aplikasi.

- Dengan index (primary key), MySQL langsung melompat ke posisi cursor. Halaman ke-1000 sama cepatnya dengan halaman 1.
- Data baru tidak membuat baris dobel atau terlewat.

**Pakai kalau:** infinite scroll, API dengan "load more", ekspor data besar per potongan.

**Hati-hati:** tidak bisa langsung lompat ke halaman tertentu (misalnya halaman 50). Kolom cursor harus unik dan urut.

```sql
-- halaman sebelumnya berakhir di id 4
SELECT id, amount FROM payments
WHERE id > 4
ORDER BY id
LIMIT 2;
-- hasil: 5 | 10000
--        6 | 25000
```

#### Keyset dua kolom (terbaru dulu)

Kalau urutannya berdasarkan kolom yang bisa dobel (misalnya `paid_at`), tambahkan `id` sebagai penentu. Cursor-nya pasangan (`paid_at`, `id`) dari baris terakhir.

- Syaratnya: tanggal lebih kecil, **atau** tanggal sama tapi id lebih kecil.
- Butuh index `(paid_at, id)` supaya cepat.

**Pakai kalau:** feed "terbaru dulu" berdasarkan tanggal.

**Hati-hati:** `ORDER BY` harus memakai urutan dan arah yang sama dengan syarat cursor (`paid_at DESC, id DESC`). Kalau berbeda, baris akan terlewat.

```sql
-- halaman 1 berakhir di id 5
-- (2025-03-31 23:59:00)
SELECT id, paid_at FROM payments
WHERE paid_at < '2025-03-31 23:59:00'
   OR (
     paid_at = '2025-03-31 23:59:00'
       AND id < 5
   )
ORDER BY paid_at DESC, id DESC
LIMIT 2;
-- hasil: 4 | 2025-03-15 08:30:00
--        3 | 2025-03-02 11:00:00
```

</div>

**Rekomendasi:** keyset pagination untuk API dan tabel besar. `LIMIT ... OFFSET` hanya kalau halaman bernomor benar-benar dibutuhkan. Detail di [SELECT](#mysql--select) dan [Ringkasan Syntax](#mysql--ringkasan-syntax).

## Mengubah data (UPDATE)

**Kegunaan:** mengubah harga, mengurangi stok saat ada pesanan, mengubah status banyak baris, atau mengubah data berdasarkan tabel lain.

**Input:** tabel `products`, `payments`, `customers`, dan `jobs`.

<div class="versions">

#### Berdasarkan key ★

`UPDATE tabel SET kolom = nilai WHERE syarat`. Nilai baru boleh dihitung dari nilai lama di baris itu sendiri (`price = price + 1000`).

- Beberapa kolom dipisah koma dalam satu `SET`.
- Affected rows hanya menghitung baris yang **benar-benar berubah**. Mengisi nilai yang sama menghasilkan 0.

**Pakai kalau:** mengubah satu baris lewat primary key, atau sekelompok baris dengan syarat yang jelas.

**Hati-hati:** tanpa `WHERE`, **semua** baris berubah. Biasakan menjalankan `SELECT` dengan `WHERE` yang sama dulu untuk melihat baris mana yang kena.

```sql
UPDATE products
SET price = 16000
WHERE id = 'p0001';
-- hasil: p0001 harga 15000 -> 16000

UPDATE products
SET
  price = price + 1000,
  quantity = quantity - 1
WHERE category_id = 2;
-- hasil: p0004 | 6000  | 299
--        p0005 | 13000 | 49
```

#### Update bersyarat (atomik) ★

Syarat pengaman ditaruh langsung di `WHERE` (`quantity >= 2`). Satu `UPDATE` berjalan atomik, jadi tidak ada request lain yang bisa menyela di antara cek dan ubah.

- Cek **affected rows** di aplikasi: 1 = berhasil, 0 = syarat tidak terpenuhi (stok kurang).

**Pakai kalau:** mengurangi stok, memotong saldo, memakai kuota. Lebih sederhana daripada `SELECT ... FOR UPDATE` kalau keputusannya cukup dari satu baris.

**Hati-hati:** kolom `UNSIGNED` tidak boleh negatif. Tanpa syarat `quantity >= 2`, mengurangi stok 0 gagal dengan `ERROR 1690: BIGINT UNSIGNED value is out of range`. Jangan hanya mengandalkan error ini sebagai pengaman.

```sql
UPDATE products SET quantity = quantity - 2
WHERE id = 'p0005' AND quantity >= 2;
-- hasil: affected rows 1, stok 50 -> 48

UPDATE products SET quantity = quantity - 2
WHERE id = 'p0002' AND quantity >= 2;
-- hasil: affected rows 0 (stok 0), tidak
--   ada yang berubah
```

#### CASE untuk nilai berbeda

`CASE` memberi nilai berbeda untuk setiap baris dalam satu perintah. Bacanya: "kalau id p0001 jadikan 16000, kalau p0004 jadikan 6000, selain itu tetap".

**Pakai kalau:** mengubah banyak baris sekaligus dengan nilai masing-masing, misalnya menyimpan urutan hasil drag-and-drop atau harga baru dari import.

**Hati-hati:** selalu tulis `ELSE kolom`. Tanpa `ELSE`, baris yang tidak cocok dengan `WHEN` mana pun diisi NULL. Di kolom `NOT NULL`, perintahnya gagal dengan `ERROR 1048: Column 'price' cannot be null`.

```sql
UPDATE products
SET price = CASE id
    WHEN 'p0001' THEN 16000
    WHEN 'p0004' THEN 6000
    ELSE price
END
WHERE id IN ('p0001', 'p0004');
-- hasil: p0001 = 16000, p0004 = 6000
```

#### UPDATE dengan JOIN

Syarat untuk mengubah baris ada di tabel lain. `JOIN` menyambungkan kedua tabel di dalam satu `UPDATE`, lalu `SET` hanya mengubah kolom tabel yang disebut (`p.status`).

**Pakai kalau:** "ubah semua X milik Y yang ...", misalnya batalkan pembayaran milik customer yang diblokir.

**Hati-hati:** `UPDATE` dengan JOIN tidak boleh memakai `ORDER BY` atau `LIMIT`. Mengubah tabel berdasarkan subquery ke **tabel yang sama** (`UPDATE products ... WHERE x = (SELECT ... FROM products)`) ditolak dengan `ERROR 1093`. Pakai JOIN ke derived table sebagai gantinya.

```sql
UPDATE payments p
JOIN customers c ON c.id = p.customer_id
SET p.status = 'failed'
WHERE c.city = 'Jakarta'
  AND p.status = 'success';
-- hasil: 2 baris berubah
--   (payment 1 dan 4 milik Budi)
```

#### ORDER BY ... LIMIT

`UPDATE ... ORDER BY ... LIMIT n` hanya mengubah `n` baris pertama sesuai urutan.

**Pakai kalau:** mengambil satu job dari antrian, atau mengubah data besar sedikit-sedikit supaya tabel tidak terkunci lama.

**Hati-hati:** tanpa `ORDER BY`, baris mana yang kena tidak pasti. Untuk antrian yang diambil banyak worker bersamaan, pakai `FOR UPDATE SKIP LOCKED` (lihat bagian lock).

```sql
UPDATE jobs SET status = 'processing'
WHERE status = 'pending'
ORDER BY id
LIMIT 1;
-- hasil: job 1 = processing, job 2 tetap
--   pending
```

</div>

**Rekomendasi:** update lewat key dengan `WHERE` yang jelas, dan pakai update bersyarat untuk stok atau saldo. Detail di [CRUD](#mysql--crud) dan [Tips: Mengubah Data](#tips-sql--mengubah-data).

## Menghapus data (DELETE)

**Kegunaan:** menghapus data yang salah input, membersihkan log lama, menghapus data berdasarkan tabel lain, atau mengosongkan tabel test.

**Input:** tabel `payments`, `customers`, dan `jobs`.

<div class="versions">

#### Berdasarkan key ★

`DELETE FROM tabel WHERE syarat` menghapus baris yang cocok.

**Pakai kalau:** menghapus satu baris lewat primary key, atau sekelompok kecil baris.

**Hati-hati:** tanpa `WHERE`, semua baris terhapus. Di MySQL Workbench, mode `sql_safe_updates` menolak `DELETE` yang `WHERE`-nya tidak memakai key. Banyak aplikasi lebih memilih soft delete (kolom `deleted_at`) supaya data bisa dikembalikan.

```sql
DELETE FROM payments WHERE id = 5;
-- hasil: 1 baris terhapus, tersisa 5 baris
```

#### DELETE dengan JOIN

Syarat penghapusan ada di tabel lain. Nama alias setelah `DELETE` (`DELETE p`) menentukan tabel mana yang dihapus barisnya.

**Pakai kalau:** "hapus semua X milik Y yang ...".

**Hati-hati:** `DELETE p, c FROM ...` menghapus dari **kedua** tabel. Pastikan hanya alias tabel yang dimaksud yang ditulis setelah `DELETE`.

```sql
DELETE p FROM payments p
JOIN customers c ON c.id = p.customer_id
WHERE c.city = 'Jakarta'
  AND p.status = 'failed';
-- hasil: 1 baris terhapus (payment 3),
--   customers tidak berubah
```

#### Bertahap dengan LIMIT ★

`DELETE ... ORDER BY id LIMIT n` menghapus paling banyak `n` baris. Jalankan berulang sampai affected rows 0.

**Pakai kalau:** menghapus jutaan baris lama (log, notifikasi). Menghapus sekaligus bisa mengunci tabel lama dan membuat replikasi tertinggal. Potongan 1.000 sampai 10.000 baris per kali lebih aman.

**Hati-hati:** tanpa `ORDER BY`, baris yang terhapus di setiap putaran tidak pasti. `LIMIT` tidak bisa dipakai di `DELETE` dengan JOIN.

```sql
DELETE FROM payments
WHERE paid_at < '2025-03-31'
ORDER BY id
LIMIT 2;
-- hasil: payment 1 dan 2 terhapus
-- putaran berikutnya menghapus 3 dan 4,
-- lalu affected rows 0
```

#### TRUNCATE vs DELETE semua

`TRUNCATE TABLE` mengosongkan tabel dengan membuat ulang tabelnya, bukan menghapus baris satu per satu.

- Jauh lebih cepat untuk tabel besar.
- Counter `AUTO_INCREMENT` kembali ke 1. Setelah `DELETE FROM jobs`, id berikutnya tetap melanjutkan (4).

**Pakai kalau:** mengosongkan tabel test, tabel staging, atau tabel sementara.

**Hati-hati:** `TRUNCATE` melakukan commit otomatis dan tidak bisa di-rollback, tidak menjalankan trigger `DELETE`, dan gagal kalau tabelnya dirujuk foreign key tabel lain.

```sql
DELETE FROM jobs;
INSERT INTO jobs (status)
VALUES ('pending');
-- hasil: id baru = 4

TRUNCATE TABLE jobs;
INSERT INTO jobs (status)
VALUES ('pending');
-- hasil: id baru = 1
```

</div>

**Rekomendasi:** hapus lewat key, hapus bertahap dengan `LIMIT` untuk data besar, dan pakai `TRUNCATE` hanya untuk tabel yang memang boleh dikosongkan. Detail di [CRUD](#mysql--crud) dan [Tips: Mengubah Data](#tips-sql--mengubah-data).

## Filter dan rekap tanggal

**Kegunaan:** laporan harian dan bulanan, transaksi 7 hari terakhir, dan filter "transaksi tanggal sekian".

**Input:** kolom `paid_at` (DATETIME) di tabel `payments`. Index dianggap ada di `paid_at`.

<div class="versions">

#### DATE(kolom) = tanggal

`DATE(paid_at)` membuang bagian jam, lalu dibandingkan dengan tanggal. Hasilnya benar.

**Pakai kalau:** tabel kecil, atau query sekali jalan di console.

**Hati-hati:** kolom yang dibungkus fungsi tidak bisa memakai index biasa, jadi MySQL menghitung `DATE()` untuk **setiap** baris. Hal yang sama berlaku untuk `YEAR(paid_at) = 2025` dan `MONTH(paid_at) = 3`.

```sql
SELECT id, paid_at FROM payments
WHERE DATE(paid_at) = '2025-03-01';
-- hasil: 1 | 2025-03-01 09:15:00
--        2 | 2025-03-01 20:40:00
```

#### Rentang >= dan < ★

Tulis tanggal sebagai rentang: mulai dari jam 00:00 hari itu (`>=`), sampai **sebelum** jam 00:00 hari berikutnya (`<`).

- Kolomnya tidak dibungkus fungsi, jadi index di `paid_at` bisa dipakai.
- Pola yang sama untuk satu bulan: `>= '2025-03-01' AND < '2025-04-01'`.

**Pakai kalau:** semua filter tanggal di aplikasi.

**Hati-hati:** pakai `<` untuk batas akhir, bukan `<=`. Dengan begitu tidak perlu memikirkan jam 23:59:59 atau pecahan detik.

```sql
SELECT id, paid_at FROM payments
WHERE paid_at >= '2025-03-01'
  AND paid_at < '2025-03-02';
-- hasil: 1 | 2025-03-01 09:15:00
--        2 | 2025-03-01 20:40:00
```

#### BETWEEN (jebakan jam)

`BETWEEN a AND b` sama dengan `>= a AND <= b`. Di kolom DATETIME, `'2025-03-31'` dibaca sebagai `'2025-03-31 00:00:00'`.

**Pakai kalau:** kolomnya bertipe DATE (tanpa jam), atau batasnya angka.

**Hati-hati:** di kolom DATETIME, transaksi pada tanggal terakhir setelah jam 00:00 **tidak ikut**. Payment id 5 (31 Maret jam 23:59) hilang dari laporan bulan Maret.

```sql
SELECT id FROM payments
WHERE paid_at BETWEEN
  '2025-03-01' AND '2025-03-31';
-- hasil: 1, 2, 3, 4   (id 5 tidak ikut)
```

#### Rekap per bulan (DATE_FORMAT)

`DATE_FORMAT(paid_at, '%Y-%m')` mengubah tanggal menjadi teks `2025-03`, lalu dipakai sebagai kelompok. Kode format: `%Y` tahun, `%m` bulan, `%d` tanggal, `%H:%i` jam:menit.

**Pakai kalau:** laporan per bulan atau per hari (`DATE(paid_at)` untuk per hari).

**Hati-hati:** bulan yang tidak punya transaksi tidak muncul sama sekali. Kalau semua bulan harus tampil, buat deret tanggal dengan `WITH RECURSIVE` lalu `LEFT JOIN`. Untuk menampilkan tanggal di aplikasi, format di aplikasi lebih fleksibel (bahasa, zona waktu).

```sql
SELECT
  DATE_FORMAT(paid_at, '%Y-%m') AS bulan,
  COUNT(*) AS jumlah,
  SUM(amount) AS total
FROM payments
GROUP BY bulan
ORDER BY bulan;
-- hasil: 2025-03 | 5 | 180000
--        2025-04 | 1 | 25000
```

#### INTERVAL (N hari terakhir)

`tanggal - INTERVAL 7 DAY` menghitung tanggal 7 hari sebelumnya. Satuan lain: `HOUR`, `MONTH`, `YEAR`. Bentuk fungsinya `DATE_SUB(...)` dan `DATE_ADD(...)`.

- Di aplikasi biasanya memakai `NOW()` atau `CURDATE()`: `paid_at >= CURDATE() - INTERVAL 7 DAY`.
- Kolomnya tetap tidak dibungkus fungsi, jadi index masih terpakai.

**Pakai kalau:** "7 hari terakhir", "30 hari terakhir", menghitung tanggal jatuh tempo.

**Hati-hati:** menambah bulan ke akhir bulan dipotong ke tanggal terakhir bulan tujuan: `'2025-01-31' + INTERVAL 1 MONTH` = `2025-02-28`. `NOW()` mengikuti zona waktu session MySQL, yang bisa berbeda dengan zona waktu aplikasi.

```sql
-- anggap hari ini 2025-04-01
SELECT id FROM payments
WHERE
  paid_at >= '2025-04-01' - INTERVAL 7 DAY;
-- hasil: 5, 6
```

</div>

**Rekomendasi:** filter tanggal selalu dengan rentang `>=` dan `<` tanpa membungkus kolom. Detail di [Fungsi](#mysql--fungsi) dan [Tips: Laporan Tanggal](#tips-sql--laporan-tanggal).

## Menggabung teks

**Kegunaan:** membuat label gabungan (nama dan kota), alamat lengkap, atau daftar nama produk per kategori dalam satu kolom.

**Input:** tabel `customers` (Citra `city`-nya NULL), `categories`, dan `products`.

<div class="versions">

#### CONCAT

`CONCAT(a, b, c, ...)` menyambung semua argumen menjadi satu teks.

**Pakai kalau:** semua bagian pasti terisi, misalnya `CONCAT('INV-', id)`.

**Hati-hati:** kalau **satu saja** argumen NULL, seluruh hasilnya NULL. Baris Citra jadi NULL, bukan `Citra - `. Bungkus kolom yang boleh NULL dengan `IFNULL(city, '-')`.

```sql
SELECT
  name,
  CONCAT(name, ' - ', city) AS label
FROM customers;
-- hasil: Budi  | Budi - Jakarta
--        Citra | NULL
```

#### CONCAT_WS ★

`CONCAT_WS(pemisah, a, b, ...)` (WS = with separator) menyambung dengan pemisah di antara setiap bagian.

- Argumen yang NULL **dilewati**, termasuk pemisahnya. Tidak ada pemisah dobel.

**Pakai kalau:** menggabung beberapa kolom yang sebagian boleh kosong: alamat, kontak, nama lengkap.

**Hati-hati:** yang dilewati hanya NULL. Teks kosong `''` tetap dianggap ada, jadi pemisahnya tetap muncul (`'Budi - '`).

```sql
SELECT CONCAT_WS(' - ', name, city) AS label
FROM customers;
-- hasil: Budi  | Budi - Jakarta
--        Citra | Citra
```

#### GROUP_CONCAT

`GROUP_CONCAT` adalah fungsi agregat: menggabung nilai dari banyak baris di satu kelompok menjadi satu teks.

- `ORDER BY` di dalamnya menentukan urutan, `SEPARATOR` menentukan pemisah (default koma tanpa spasi).
- `DISTINCT` membuang nilai dobel: `GROUP_CONCAT(DISTINCT status ORDER BY status)` = `failed,pending,success`.

**Pakai kalau:** menampilkan daftar singkat per baris, misalnya tag artikel atau produk per kategori.

**Hati-hati:** panjang hasil dibatasi `group_concat_max_len` (default 1024 byte). Kelebihannya **dipotong diam-diam** (hanya warning). Untuk daftar panjang, naikkan batasnya atau ambil baris biasa lalu gabung di aplikasi.

```sql
SELECT
  c.name,
  GROUP_CONCAT(
    p.name ORDER BY p.price SEPARATOR ', '
  ) AS produk
FROM categories c
LEFT JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;
-- hasil:
-- Makanan | Mie Ayam Original, Nasi Goreng
-- Spesial, Mie Ayam Bakso
-- Minuman | Es Teh Manis, Kopi Susu
-- Snack   | NULL
```

</div>

**Rekomendasi:** `CONCAT_WS` kalau ada bagian yang boleh NULL, `GROUP_CONCAT` untuk daftar pendek per kelompok. Detail di [Fungsi](#mysql--fungsi) dan [Aggregate](#mysql--aggregate).

## Membaca JSON

**Kegunaan:** membaca `metadata` payment (sumber transaksi, device), memfilter berdasarkan isi JSON, dan mengecek apakah sebuah tag ada di array.

**Input:** kolom `metadata` (JSON) di tabel `payments`. Path diawali `$`: `$.source` = key `source`, `$.tags[0]` = elemen pertama array `tags`.

<div class="versions">

#### Operator -> (nilai JSON)

`kolom->'$.path'` mengambil bagian JSON. Hasilnya masih **nilai JSON**, jadi teks tetap memakai tanda kutip: `"web"`.

- Key yang tidak ada menghasilkan NULL, begitu juga kalau kolomnya NULL.
- Cocok untuk mengambil bagian yang memang berupa objek atau array (`metadata->'$.tags'` = `["promo"]`).

**Pakai kalau:** hasilnya masih mau diolah sebagai JSON (diteruskan ke fungsi JSON lain atau dikirim utuh ke aplikasi).

**Hati-hati:** saat ditampilkan atau digabung dengan teks, tanda kutipnya ikut: `CONCAT('source: ', metadata->'$.source')` = `source: "web"`.

```sql
SELECT id, metadata->'$.source' AS source
FROM payments;
-- hasil: 1 | "web"
--        2 | "mobile"
--        4 | NULL
```

#### Operator ->> (teks biasa) ★

`kolom->>'$.path'` sama dengan `->`, lalu tanda kutipnya dibuang. Hasilnya teks biasa: `web`.

**Pakai kalau:** menampilkan nilai, membandingkan di `WHERE`, atau mengelompokkan di `GROUP BY`. Ini yang paling sering dipakai.

**Hati-hati:** filter seperti `WHERE metadata->>'$.source' = 'web'` membaca seluruh tabel. Kalau sering dipakai, buat generated column dari path itu lalu beri index (lihat bab JSON).

```sql
SELECT id FROM payments
WHERE metadata->>'$.source' = 'web';
-- hasil: 1, 3, 6

SELECT id, metadata->>'$.device' AS device
FROM payments WHERE id IN (2, 3);
-- hasil: 2 | android
--        3 | NULL   (key device tidak ada)
```

#### JSON_EXTRACT + JSON_UNQUOTE

Bentuk fungsi dari kedua operator: `JSON_EXTRACT(kolom, path)` = `->`, dan `JSON_UNQUOTE(JSON_EXTRACT(...))` = `->>`.

- Argumen pertama boleh ekspresi apa saja (variabel, hasil fungsi), tidak harus nama kolom seperti di `->`.
- `JSON_EXTRACT` bisa mengambil beberapa path sekaligus dan mengembalikan array.

**Pakai kalau:** JSON-nya bukan langsung dari kolom (misalnya variabel `@doc` atau hasil `JSON_OBJECT`), atau di kode lama.

**Hati-hati:** lebih panjang ditulis. Untuk kolom biasa, `->>` lebih mudah dibaca.

```sql
SELECT
  id,
  JSON_UNQUOTE(
    JSON_EXTRACT(metadata, '$.source')
  ) AS source
FROM payments;
-- hasil: sama dengan metadata->>'$.source'
-- 1 | web, 2 | mobile, ...
```

#### JSON_CONTAINS (cek isi array)

`JSON_CONTAINS(target, kandidat)` mengecek apakah nilai kandidat ada di dalam target. Kandidat harus berupa **teks JSON**, jadi string ditulis `'"promo"'` (kutip ganda di dalam kutip tunggal).

**Pakai kalau:** mencari baris yang array-nya berisi nilai tertentu, misalnya payment dengan tag `promo`.

**Hati-hati:** menulis `'promo'` tanpa kutip ganda membuat error `Invalid JSON text`. Untuk mengecek ada tidaknya sebuah key, pakai `JSON_CONTAINS_PATH(metadata, 'one', '$.device')`.

```sql
SELECT id FROM payments
WHERE JSON_CONTAINS(
  metadata->'$.tags',
  '"promo"'
);
-- hasil: 1, 6
```

</div>

**Rekomendasi:** `->>` untuk membaca dan memfilter, `->` hanya kalau hasilnya masih mau diolah sebagai JSON. Detail di [JSON](#mysql--json).

## Mengunci baris (lock)

**Kegunaan:** mencegah dua request mengubah data yang sama bersamaan: membeli stok terakhir, memotong saldo wallet, memakai kupon sekali pakai, atau membagi job ke banyak worker.

**Input:** tabel `products` dan `jobs`. Semua lock hanya berlaku di dalam transaksi dan dilepas saat `COMMIT` atau `ROLLBACK`.

<div class="versions">

#### FOR UPDATE ★

`SELECT ... FOR UPDATE` membaca baris sambil **mengunci** baris itu sampai transaksi selesai. Transaksi lain yang ingin mengubah atau ikut mengunci baris yang sama harus menunggu.

- Alurnya: baca dengan lock, cek di aplikasi, ubah, lalu `COMMIT`.
- Request kedua baru membaca setelah request pertama commit, jadi selalu melihat stok terbaru.

**Pakai kalau:** keputusan di aplikasi butuh data yang dibaca dulu (cek saldo, cek stok beberapa barang, cek status kupon).

**Hati-hati:** syarat `WHERE` sebaiknya memakai index. Tanpa index, InnoDB bisa mengunci jauh lebih banyak baris dari yang dibaca. Jaga transaksi tetap pendek: jangan memanggil API luar sambil memegang lock. `SELECT` biasa di luar transaksi tidak mengunci apa pun.

```sql
START TRANSACTION;
SELECT quantity
FROM products
WHERE id = 'p0001'
FOR UPDATE;
-- hasil: 100, baris p0001 terkunci

UPDATE products
SET quantity = quantity - 2
WHERE id = 'p0001';
COMMIT;
-- hasil: quantity 98, lock dilepas
```

#### FOR SHARE

`FOR SHARE` adalah lock bersama: transaksi lain tetap boleh membaca dengan `FOR SHARE`, tapi tidak boleh mengubah baris itu sampai kita selesai.

- Sintaks lamanya `LOCK IN SHARE MODE` (sebelum MySQL 8.0), masih diterima.

**Pakai kalau:** memastikan baris induk tidak berubah atau terhapus selama transaksi, misalnya memastikan kategori masih ada saat memasukkan produk baru.

**Hati-hati:** dua transaksi yang sama-sama memegang `FOR SHARE` lalu sama-sama mencoba `UPDATE` baris itu akan deadlock. Kalau ujungnya mau mengubah baris, langsung pakai `FOR UPDATE`.

```sql
START TRANSACTION;
SELECT id
FROM categories
WHERE id = 1
FOR SHARE;
-- kategori 1 tidak bisa diubah/dihapus
-- transaksi lain

INSERT INTO products
  (id, name, category_id, price)
VALUES ('p0007', 'Bakso Urat', 1, 25000);
COMMIT;
```

#### FOR UPDATE NOWAIT

`NOWAIT` artinya jangan menunggu. Kalau baris sedang dikunci transaksi lain, query langsung gagal.

**Pakai kalau:** lebih baik langsung menolak daripada membuat user menunggu, misalnya "kursi ini sedang dipesan orang lain".

**Hati-hati:** aplikasi harus menangani error-nya (`ERROR 3572: Statement aborted because lock(s) could not be acquired immediately and NOWAIT is set`) dan menampilkan pesan yang jelas. Butuh MySQL 8.0 ke atas.

```sql
START TRANSACTION;
SELECT quantity
FROM products
WHERE id = 'p0001'
FOR UPDATE NOWAIT;
-- hasil: langsung error 3572 kalau p0001
--   sedang dikunci,
-- tidak menunggu sampai timeout
```

#### FOR UPDATE SKIP LOCKED

`SKIP LOCKED` melewati baris yang sedang dikunci, lalu mengambil baris berikutnya yang bebas.

- Worker A mengunci job 1. Worker B yang menjalankan query sama mendapat job 2, bukan menunggu job 1.

**Pakai kalau:** antrian job di tabel database dengan banyak worker. Setiap worker mendapat job berbeda tanpa saling menunggu. Butuh MySQL 8.0 ke atas.

**Hati-hati:** hasilnya sengaja tidak konsisten (baris yang terkunci tidak terlihat), jadi jangan dipakai untuk laporan atau hitungan. Pakai `ORDER BY` dan `LIMIT` dengan index di `(status, id)` supaya cepat.

```sql
START TRANSACTION;
SELECT id FROM jobs
WHERE status = 'pending'
ORDER BY id
LIMIT 1
FOR UPDATE SKIP LOCKED;
-- hasil worker A: 1
-- hasil worker B (saat A belum commit): 2

UPDATE jobs
SET status = 'processing'
WHERE id = 1;
COMMIT;
```

</div>

**Rekomendasi:** update bersyarat (bagian UPDATE) untuk kasus satu baris, `FOR UPDATE` kalau aplikasi perlu membaca dulu sebelum memutuskan, `SKIP LOCKED` untuk antrian job. Detail di [Transaction & Lock](#mysql--transaction-lock).

## Index dan EXPLAIN

**Kegunaan:** mempercepat query yang lambat, memilih kolom index yang tepat, dan memastikan index benar-benar terpakai.

**Input:** tabel `payments`. Di tabel 6 baris, MySQL bisa saja memilih membaca seluruh tabel karena lebih murah. Perbedaannya baru terasa di tabel besar.

<div class="versions">

#### Composite index (leftmost prefix) ★

Index beberapa kolom diurutkan berdasarkan kolom pertama, lalu kolom kedua di dalamnya, seperti buku telepon (nama belakang, lalu nama depan).

- Bisa dipakai untuk `WHERE customer_id = ?` dan `WHERE customer_id = ? AND status = ?`.
- **Tidak** bisa dipakai untuk `WHERE status = ?` saja, karena kolom pertama dilewati.
- Urutkan kolom: yang dicek dengan `=` di depan, yang dicek dengan rentang atau `ORDER BY` di belakang.

**Pakai kalau:** query yang sering jalan memfilter beberapa kolom sekaligus.

**Hati-hati:** setiap index memperlambat `INSERT`/`UPDATE` dan memakan ruang. Index `(customer_id, status)` sudah mencakup index `(customer_id)`, jadi tidak perlu membuat keduanya.

```sql
CREATE INDEX idx_payments_customer_status
    ON payments (customer_id, status);

-- memakai index
SELECT id, amount
FROM payments
WHERE customer_id = 1
  AND status = 'success';
SELECT id, amount
FROM payments
WHERE customer_id = 1;

-- tidak memakai index
-- (kolom pertama dilewati)
SELECT id, amount
FROM payments
WHERE status = 'success';
```

#### Covering index

Kalau **semua** kolom yang dibutuhkan query ada di index, MySQL cukup membaca index tanpa membuka baris tabelnya. Di `EXPLAIN`, kolom `Extra` menampilkan `Using index`.

- Primary key selalu ikut tersimpan di setiap index InnoDB, jadi `id` juga gratis.

**Pakai kalau:** query yang sangat sering jalan dan hanya butuh sedikit kolom, misalnya hitungan atau daftar id.

**Hati-hati:** menambah kolom ke index hanya supaya "covering" membuat index makin besar. Lakukan hanya untuk query yang terbukti lambat dan sering dipakai.

```sql
-- customer_id, status, dan id semuanya ada
-- di index
SELECT id, customer_id, status
FROM payments
WHERE customer_id = 1;
-- EXPLAIN: key =
-- idx_payments_customer_status, Extra =
-- Using index

-- amount tidak ada di index, jadi baris
-- tabel tetap dibaca
SELECT id, amount
FROM payments
WHERE customer_id = 1;
```

#### EXPLAIN ★

`EXPLAIN` menampilkan rencana eksekusi tanpa menjalankan query. Kolom yang paling penting:

- `type`: cara membaca tabel. Dari baik ke buruk: `const`, `eq_ref`, `ref`, `range`, `index`, `ALL` (`ALL` = membaca seluruh tabel).
- `key`: index yang dipilih. NULL berarti tidak memakai index.
- `rows`: perkiraan jumlah baris yang dibaca.
- `Extra`: `Using filesort` atau `Using temporary` tanda ada kerja tambahan.

**Pakai kalau:** setiap kali query terasa lambat, sebelum menambah index. Cek lagi setelah index dibuat.

**Hati-hati:** `rows` hanya perkiraan dari statistik. `EXPLAIN ANALYZE` (MySQL 8.0.18+) benar-benar **menjalankan** query dan menampilkan waktu serta jumlah baris sebenarnya, jadi hati-hati memakainya pada `UPDATE`/`DELETE` atau query berat di production.

```sql
EXPLAIN
SELECT id FROM payments
WHERE DATE(paid_at) = '2025-03-01';
-- type = ALL, key = NULL (fungsi di kolom,
-- index paid_at tidak terpakai)

EXPLAIN
SELECT id FROM payments
WHERE paid_at >= '2025-03-01'
  AND paid_at < '2025-03-02';
-- di tabel besar: type = range, key = index
-- di paid_at
```

</div>

**Rekomendasi:** buat composite index sesuai `WHERE` yang paling sering dipakai, lalu cek dengan `EXPLAIN`. Jangan membungkus kolom ber-index dengan fungsi. Detail di [Constraint & Index](#mysql--constraint-index), [User & EXPLAIN](#mysql--user-explain), dan [Tips: Index & Performa](#tips-sql--index-performa).
