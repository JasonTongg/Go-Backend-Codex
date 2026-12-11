Subquery, `UNION`, dan CTE bekerja sama seperti di MySQL. PostgreSQL menambah beberapa hal. Tiga yang pertama dibahas di bab 16 (Fitur Khusus PostgreSQL):

- `generate_series`: membuat deret angka atau tanggal dengan mudah
- **writable CTE**: CTE yang bisa mengubah data (insert/update/delete)
- pengaturan apakah hasil CTE disimpan dulu atau tidak (`MATERIALIZED`)
- subquery boleh membaca tabel yang sedang di-update (di MySQL ini error)

## Subquery

Dasarnya sama dengan MySQL. Baca di [MySQL bab 9, Subquery, Union & CTE](#mysql--subquery-union-cte), bagian *Scalar subquery: satu nilai*, *Subquery dengan `IN` / `NOT IN`*, dan *`EXISTS` / `NOT EXISTS`*.

Yang berbeda di PostgreSQL:

- **Ada cara tulis lain untuk `IN (subquery)`, yaitu `= ANY (subquery)`.** Hasilnya sama.

```sql
-- tamu yang email-nya juga ada di customers (= ANY sama dengan IN)
SELECT * FROM guestbooks WHERE email = ANY (SELECT email FROM customers);
```

### Kenapa `SELECT 1`?

Sama dengan MySQL. Baca di [MySQL bab 9, Subquery, Union & CTE](#mysql--subquery-union-cte), bagian *Kenapa `SELECT 1`?*.

## Derived table

Dasarnya sama dengan MySQL. Baca di [MySQL bab 9, Subquery, Union & CTE](#mysql--subquery-union-cte), bagian *Derived table: subquery di `FROM`*.

Yang berbeda di PostgreSQL:

- **Sejak PostgreSQL 16, alias derived table (misalnya `AS ue`) boleh tidak ditulis.** Di versi yang lebih lama, alias wajib. Tetap biasakan menulisnya, supaya query juga jalan di versi lama dan di database lain.

## Subquery membaca tabel yang sedang di-update

- **Di MySQL**, query seperti "hapus produk yang harganya di bawah rata-rata harga **produk**" ditolak dengan error 1093 (*You can't specify target table ... for update in FROM clause*). Alasannya, subquery membaca tabel yang sama dengan yang sedang diubah. Harus diakali dengan derived table.
- **Di PostgreSQL**, error ini **tidak ada**. Query langsung jalan:

```sql
-- hapus produk yang harganya di bawah rata-rata
DELETE FROM products WHERE price < (SELECT AVG(price) FROM products);   -- langsung jalan
-- naikkan harga 10% untuk produk yang stoknya di atas 100
UPDATE products SET price = price * 1.1
WHERE id IN (SELECT id FROM products WHERE stock > 100);
```

## `UNION`, `INTERSECT`, `EXCEPT`

Dasarnya sama dengan MySQL. Baca di [MySQL bab 9, Subquery, Union & CTE](#mysql--subquery-union-cte), bagian *`UNION` dan `UNION ALL`*.

Yang berbeda di PostgreSQL:

- **Ada `INTERSECT` dan `EXCEPT`.** Di catatan MySQL keduanya hanya disebut sekilas (MySQL 8.0.31+).
  - `INTERSECT`: baris yang ada di **kedua** hasil.
  - `EXCEPT`: baris yang ada di hasil pertama, tapi **tidak** ada di hasil kedua.
- **Tipe kolom di setiap `SELECT` harus cocok.** Menggabungkan kolom `integer` dengan `text` butuh cast, misalnya `id::text`. Di MySQL, ini biasanya diubah otomatis.

```sql
SELECT email FROM guestbooks INTERSECT SELECT email FROM customers;   -- ada di keduanya
SELECT email FROM guestbooks EXCEPT SELECT email FROM customers;      -- ada di guestbooks, tidak di customers
```

## CTE

Sama dengan MySQL. Baca di [MySQL bab 9, Subquery, Union & CTE](#mysql--subquery-union-cte), bagian *CTE: `WITH`*. Bedanya CTE dengan view dibahas di bab 13, bagian *View vs CTE*.

## `WITH RECURSIVE`

Cara kerja dan contoh `WITH RECURSIVE` sama dengan MySQL. Baca dulu penjelasan dari nolnya di [MySQL bab 9, Subquery, Union & CTE](#mysql--subquery-union-cte), bagian *`WITH RECURSIVE`*: analogi, contoh hitung 1 sampai 5, pohon kategori, dan tabel putarannya.

Yang berbeda di PostgreSQL:

**1. Tipe kolom di kedua bagian harus sama persis.** Contoh pohon kategori dengan kolom jalur (`path`) ditulis seperti ini di PostgreSQL:

```sql
WITH RECURSIVE tree AS (
    SELECT id, name, parent_id, 0 AS depth, name::text AS path   -- cast ke text
    FROM categories
    WHERE id = 1
    UNION ALL
    SELECT c.id, c.name, c.parent_id, t.depth + 1, t.path || ' > ' || c.name   -- || untuk gabung teks
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
)
SELECT id, name, depth, path FROM tree ORDER BY depth, id;
```

Kalau `name` bertipe `VARCHAR(100)` dan `::text` tidak ditulis, titik awal bertipe `VARCHAR(100)` sedangkan `t.path || ' > ' || c.name` bertipe `text`. PostgreSQL menolaknya dengan error `recursive query "tree" column 5 has type character varying(100) in non-recursive term but type text overall`. Di MySQL masalahnya lain: tidak ditolak, tapi kolom mengikuti ukuran titik awal, sehingga solusinya `CAST(name AS CHAR(500))`.

**2. Tidak ada batas putaran bawaan.** MySQL menghentikan query setelah 1000 putaran (`cte_max_recursion_depth`). PostgreSQL tidak punya batas seperti itu, jadi query yang tidak pernah berhenti akan jalan terus sampai kehabisan memori atau kena `statement_timeout`. Karena itu, pasang pengaman seperti `WHERE t.depth < 20` kalau datanya mungkin berputar (A induknya B, B induknya A).

**3. Klausa tambahan di PostgreSQL 14+** (jarang dipakai):

- `CYCLE id SET is_cycle USING jalur`: mendeteksi putaran di data, supaya rekursinya berhenti sendiri.
- `SEARCH DEPTH FIRST BY id SET urutan`: membuat kolom urutan per cabang (satu cabang ditelusuri sampai habis dulu), lalu dipakai di `ORDER BY urutan`.

**4. Untuk deret angka atau tanggal, tidak perlu rekursi.** PostgreSQL punya `generate_series` yang jauh lebih singkat, dibahas di bab 16.
