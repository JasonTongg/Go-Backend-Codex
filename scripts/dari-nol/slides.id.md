Di slide ini kita membangun **satu API toko** (data produk) dari nol, lalu memperbaikinya sedikit demi sedikit sampai siap dipakai sungguhan. Setiap langkah hanya menambah **satu hal baru**, jadi kamu selalu tahu kenapa sebuah baris kode ada.

Setiap langkah punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Perubahan:** kode baru, atau `diff` (baris `+` ditambah, baris `-` dihapus).
3. **Jalankan dan coba:** perintah curl dan response aslinya.
4. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan dan semua response adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/gin-dari-nol/step01` sampai `step12` di repo docs ini.

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

## Peta perjalanan

| Langkah | Yang ditambah | Kenapa |
| --- | --- | --- |
| 1 | `net/http` murni, satu endpoint | titik nol: Go saja sudah bisa jadi server |
| 2 | Gin | routing dan JSON jadi lebih ringkas |
| 3 | CRUD produk di memori | API yang benar-benar berguna |
| 4 | `sync.RWMutex` | data tidak rusak saat banyak request bersamaan |
| 5 | Binding + validasi | input salah ditolak dengan pesan jelas |
| 6 | handler / service / repository | kode rapi, mudah diganti dan dites |
| 7 | PostgreSQL + GORM | data tidak hilang saat server mati |
| 8 | Viper | alamat database dan port tidak lagi ditulis di kode |
| 9 | Redis cache | GET produk lebih cepat, database lebih ringan |
| 10 | Rate limit | satu client tidak bisa membanjiri API |
| 11 | Google Wire | rakitan di `main.go` dibuat otomatis |
| 12 | `http.Server` + graceful shutdown | server aman di production |

Yang kamu butuhkan: Go 1.22 ke atas dan curl. PostgreSQL dan Redis baru dipakai mulai langkah 7 dan 9.

## Langkah 1: API paling sederhana

**Kegunaan:** melihat bahwa Go tanpa library apa pun sudah bisa menjadi web server. Ini titik nol yang akan kita perbaiki terus.

Buat folder project, lalu file `main.go`:

```bash
mkdir toko && cd toko
go mod init toko
```

@@code step01/main.go@@

`http.HandleFunc` mendaftarkan fungsi untuk satu route. Fungsi itu menerima `w` (tempat menulis response) dan `r` (request dari client).

## Langkah 1: jalankan dan coba

```bash
go run .
curl -i localhost:8080/ping
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /ping` | 200 | `{"message":"pong"}` |
| `POST /ping` | 405 | `Method Not Allowed` |

Untuk satu endpoint, ini sudah cukup. Tapi kita harus menulis header `Content-Type` sendiri, memanggil `json.NewEncoder` sendiri, dan nanti membaca path parameter, validasi, serta middleware juga sendiri. Semakin banyak endpoint, semakin banyak kode berulang.

**Sekarang API kita bisa** menjawab `GET /ping` dengan JSON.

## Langkah 2: pindah ke Gin

**Masalah:** di langkah 1, setiap handler menulis header dan meng-encode JSON sendiri.

Gin mengurus itu dengan satu baris `c.JSON(...)`. Pasang dulu:

```bash
go get github.com/gin-gonic/gin
```

@@diff step01/main.go step02/main.go n=20@@

- `gin.Default()` membuat router yang sudah memasang **Logger** (mencatat setiap request) dan **Recovery** (panic tidak mematikan server).
- `gin.H` hanyalah `map[string]any`, singkatan untuk membuat JSON.
- `r.Run(":8080")` menjalankan server.

## Langkah 2: jalankan dan coba

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /ping` | 200 | `{"message":"pong"}` |
| `POST /ping` | 404 | `404 page not found` |

Perhatikan bedanya dengan langkah 1. Secara bawaan, Gin menjawab **404** untuk method yang salah, bukan 405. Penjelasan lengkap dan cara mengubahnya ada di [Golang Gin: Routing](#gin--routing).

Di terminal, Logger dari `gin.Default()` mencatat setiap request:

```text
[GIN] 2026/12/21 - 09:05:19 | 200 |  167.6µs |             ::1 | GET      "/ping"
[GIN] 2026/12/21 - 09:05:19 | 404 |    483ns |             ::1 | POST     "/ping"
```

**Sekarang API kita bisa** melakukan hal yang sama dengan kode lebih pendek, plus log dan perlindungan dari panic.

## Langkah 3: CRUD produk di memori (1/4)

**Masalah:** `/ping` tidak berguna untuk toko. Kita butuh daftar produk yang bisa dibaca, ditambah, diubah, dan dihapus (CRUD).

Untuk sekarang data disimpan di **slice** di memori. Database menyusul di langkah 7.

@@code step03/main.go 1-31@@

Tag `json:"id"` menentukan nama key di JSON. Setiap route ditulis dengan method-nya sendiri: `GET`, `POST`, `PUT`, `DELETE`. Bagian `:id` adalah **path parameter**, misalnya `/products/2`.

## Langkah 3: CRUD produk di memori (2/4)

Daftar produk dan fungsi bantu untuk mencari satu produk:

@@code step03/main.go 33-60@@

- `c.Query("q")` membaca query string `?q=...`. Kalau tidak ada, hasilnya string kosong, dan semua produk cocok.
- `c.Param("id")` membaca path parameter. Nilainya selalu string, jadi diubah ke angka dengan `strconv.ParseInt`.

## Langkah 3: CRUD produk di memori (3/4)

@@code step03/main.go 62-80@@

- `c.ShouldBindJSON(&p)` membaca body JSON ke struct `p`.
- Produk baru dibalas dengan status **201 Created**, bukan 200. Status yang tepat membantu client tahu apa yang terjadi.

## Langkah 3: CRUD produk di memori (4/4)

@@code step03/main.go 82-104@@

`c.Status(http.StatusNoContent)` mengirim **204** tanpa body: "berhasil, tidak ada yang perlu dikirim balik".

## Langkah 3: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products?q=ko` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products/99` | 404 | `{"error":"product not found"}` |
| `GET /products/abc` | 400 | `{"error":"id must be a number"}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":21000}` | 200 | `{"id":3,"name":"Susu Coklat","price":21000}` |
| `DELETE /products/2` | 204 | (kosong) |
| `DELETE /products/2` | 404 | `{"error":"product not found"}` |
| `POST /products` `{"name":"","price":-5}` | 201 | `{"id":4,"name":"","price":-5}` |

Contoh curl untuk POST:

```bash
curl -i -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Sekarang API kita bisa** CRUD produk. Tapi lihat baris terakhir: produk tanpa nama dengan harga −5 tetap diterima. Itu diperbaiki di langkah 5. Ada masalah lain yang lebih tersembunyi, dibahas di slide berikutnya.

## Langkah 4: masalah data race

**Masalah:** Gin menjalankan setiap request di **goroutine** sendiri, jadi banyak request bisa jalan **bersamaan**. Di langkah 3, semuanya membaca dan menulis `products` dan `nextID` yang sama tanpa pengaman.

Kita buktikan dengan race detector bawaan Go. Jalankan server dengan `-race`, lalu kirim 50 POST sekaligus dari terminal lain:

```bash
go run -race .

for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
curl -s localhost:8080/products | jq length
```

Seharusnya ada 2 + 50 = **52** produk. Hasil di mesin kami (angkanya bisa berbeda setiap kali dicoba):

| Versi | `jq length` | Peringatan `WARNING: DATA RACE` di log |
| --- | --- | --- |
| Langkah 3 (tanpa pengaman) | 44 | 7 |
| Langkah 4 (dengan mutex) | 52 | 0 |

Di langkah 3, **8 produk hilang** tanpa satu pun error. Dua request membaca `nextID` yang sama, lalu saling menimpa saat `append`.

## Langkah 4: pasang sync.RWMutex

`sync.RWMutex` adalah kunci: hanya satu goroutine yang boleh **menulis** dalam satu waktu, tetapi banyak goroutine boleh **membaca** bersamaan.

@@diff step03/main.go step04/main.go n=1@@

- `RLock`/`RUnlock` untuk handler yang hanya membaca (`list`, `get`).
- `Lock`/`Unlock` untuk handler yang mengubah data (`create`, `update`, `delete`).
- `defer` memastikan kunci dibuka walaupun fungsi berhenti di tengah (misalnya `return` setelah 404).

**Sekarang API kita bisa** melayani banyak request bersamaan tanpa kehilangan data.

## Langkah 5: validasi input (1/3)

**Masalah:** di langkah 3, `{"name":"","price":-5}` tetap disimpan. Selain itu, error dikirim sebagai string biasa, jadi client sulit membedakan jenis error.

Solusinya ada dua:

1. Struct **khusus input** dengan tag `binding`. Gin memeriksanya otomatis saat `ShouldBindJSON` atau `ShouldBindQuery`.
2. Satu **bentuk error** untuk semua response: `{"error": {"code", "message"}}`.

@@code step05/main.go 20-30@@

- `binding:"required,min=2,max=100"`: nama wajib ada, panjangnya 2 sampai 100 karakter.
- `binding:"required,gt=0"`: harga wajib ada dan harus lebih besar dari 0.
- `form:"limit,default=10"`: `?limit=` dibaca dari query string, dan bernilai 10 kalau tidak dikirim.

Client tidak bisa lagi mengirim `id`, karena field itu tidak ada di `ProductInput`.

## Langkah 5: validasi input (2/3)

Dua fungsi bantu untuk mengirim error:

@@code step05/main.go 48-71@@

`validator.ValidationErrors` berisi satu `FieldError` per aturan yang gagal. Dari situ kita ambil nama field dan aturannya, lalu kirim ke client sebagai `fields`.

## Langkah 5: validasi input (3/3)

Handler `create` dan `update` sekarang membaca `ProductInput`, lalu menyusun `Product` sendiri:

@@code step05/main.go 122-151@@

`strings.TrimSpace` membuang spasi di awal dan akhir nama. `listProducts` memakai `ShouldBindQuery(&q)` dengan cara yang sama, dan `findIndex` memakai `fail(...)` untuk 400 dan 404.

## Langkah 5: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST` `{"name":"S","price":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}}` |
| `POST` `{"price":"mahal"}` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `POST` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `GET /products?limit=1` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

Perhatikan `price: 0` gagal di aturan `required`, bukan `gt=0`. Untuk angka, `required` menolak nilai nol. Daftar aturan lengkap ada di [Golang Gin Validation](#gin-validation--pengantar).

**Sekarang API kita bisa** menolak input yang salah dan selalu membalas error dengan bentuk yang sama.

## Langkah 6: memecah main.go

**Masalah:** `main.go` sekarang 162 baris dan mencampur semuanya: route, aturan bisnis, dan penyimpanan data. Kalau nanti data pindah ke PostgreSQL, hampir semua fungsi harus ditulis ulang.

Kita pecah menjadi **tiga lapisan**, masing-masing dengan satu tugas:

| Lapisan | Tugas | Tidak boleh tahu soal |
| --- | --- | --- |
| `handler` | baca request, kirim response | database |
| `service` | aturan bisnis (misalnya merapikan nama) | HTTP dan Gin |
| `repository` | simpan dan ambil data | HTTP dan aturan bisnis |

```text
toko/
├── cmd/api/main.go            merakit semuanya lalu menjalankan server
└── internal/
    ├── model/product.go       struct yang dipakai semua lapisan
    ├── repository/
    │   ├── product.go         interface ProductRepository
    │   └── memory.go          penyimpanan di memori (isi langkah 5)
    ├── service/product.go
    └── handler/
        ├── product.go         route dan handler
        └── response.go        fail, failBind, failErr, paramID
```

Folder `internal/` hanya bisa di-import dari dalam module `toko` sendiri.

## Langkah 6: model

Semua struct pindah ke satu package, ditambah satu error bersama:

@@code step06/internal/model/product.go@@

`ErrNotFound` adalah cara repository memberi tahu "produk tidak ada" tanpa tahu soal HTTP. Handler yang nanti mengubahnya menjadi 404.

## Langkah 6: repository sebagai interface

@@code step06/internal/repository/product.go@@

Inilah kunci seluruh langkah 6. **Service hanya mengenal interface ini.** Di langkah 7, kita cukup membuat implementasi baru untuk PostgreSQL, tanpa mengubah service atau handler.

Setiap method menerima `ctx context.Context`. Isinya `c.Request.Context()` dari handler, supaya query bisa dibatalkan kalau client sudah pergi. Penjelasan lengkapnya ada di [Golang Gin: Context & Goroutine](#gin--context).

## Langkah 6: repository memori (1/3)

Isi slice dan mutex dari langkah 5 pindah ke sini. Bedanya, sekarang keduanya menjadi field struct, bukan variabel global:

@@code step06/internal/repository/memory.go 1-24@@

`NewMemory` mengembalikan tipe interface `ProductRepository`, jadi pemakainya tidak perlu tahu struct `memoryRepo`.

## Langkah 6: repository memori (2/3)

@@code step06/internal/repository/memory.go 25-59@@

## Langkah 6: repository memori (3/3)

@@code step06/internal/repository/memory.go 61-90@@

Repository mengembalikan **error**, bukan mengirim response. Ia tidak tahu soal Gin sama sekali.

## Langkah 6: service (1/2)

@@code step06/internal/service/product.go 1-26@@

Service menerima repository lewat parameter `NewProductService`, bukan membuatnya sendiri. Pola ini disebut **dependency injection**, dan nanti dipakai Wire di langkah 11.

## Langkah 6: service (2/2)

@@code step06/internal/service/product.go 28-46@@

Sekarang service masih tipis, karena hanya merapikan nama lalu meneruskan ke repository. Itu tidak apa-apa. Di langkah 9, logika cache Redis akan masuk ke sini.

## Langkah 6: handler (1/4)

@@code step06/internal/handler/product.go 1-30@@

`r.Group("/products")` membuat awalan bersama, jadi route di dalamnya cukup ditulis `""` dan `"/:id"`.

## Langkah 6: handler (2/4)

@@code step06/internal/handler/product.go 32-57@@

Pola setiap handler sama: baca input, panggil service, lalu ubah hasilnya menjadi response.

## Langkah 6: handler (3/4)

@@code step06/internal/handler/product.go 59-89@@

## Langkah 6: handler (4/4)

@@code step06/internal/handler/product.go 91-101@@

## Langkah 6: response.go

@@code step06/internal/handler/response.go 40-58@@

`fail` dan `failBind` sama persis dengan langkah 5. Fungsi baru `failErr` adalah satu-satunya tempat yang mengubah error menjadi status HTTP: `ErrNotFound` menjadi 404, error lain menjadi 500. Detail error 500 hanya dicatat di log lewat `c.Error`, karena bisa berisi informasi internal.

## Langkah 6: main.go dan hasilnya

@@code step06/cmd/api/main.go@@

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

Response-nya sama persis dengan langkah 5. Memang begitu tujuannya: kita merapikan struktur **tanpa mengubah perilaku**.

**Sekarang API kita bisa** diganti tempat penyimpanannya tanpa menyentuh handler dan service.

## Langkah 7: PostgreSQL + GORM

**Masalah:** data di memori hilang setiap kali server di-restart, dan tidak bisa dipakai bersama oleh lebih dari satu server.

Siapkan database `toko` dengan user `toko` (jalankan sebagai superuser PostgreSQL, misalnya `postgres`):

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Lalu pasang GORM dan driver PostgreSQL-nya:

```bash
go get gorm.io/gorm gorm.io/driver/postgres
```

Di `model`, `Product` mendapat tag `gorm` supaya GORM tahu bentuk kolomnya:

@@diff step06/internal/model/product.go step07/internal/model/product.go@@

## Langkah 7: repository GORM (1/3)

File baru `internal/repository/gorm.go`, implementasi kedua dari interface yang sama:

@@code step07/internal/repository/gorm.go 1-30@@

`Where("name ILIKE ?", ...)`: tanda `?` diisi GORM dengan aman, jadi tidak ada SQL injection. `ILIKE` adalah `LIKE` yang tidak membedakan huruf besar/kecil di PostgreSQL.

## Langkah 7: repository GORM (2/3)

@@code step07/internal/repository/gorm.go 32-43@@

`First(&p, id)` mengembalikan `gorm.ErrRecordNotFound` kalau tidak ada. Error itu kita terjemahkan menjadi `model.ErrNotFound`, supaya handler tetap bisa membalas 404.

## Langkah 7: repository GORM (3/3)

@@code step07/internal/repository/gorm.go 45-65@@

`RowsAffected == 0` berarti tidak ada baris dengan id itu, jadi kita kembalikan `ErrNotFound`.

## Langkah 7: main.go dan yang tidak berubah

@@diff step06/cmd/api/main.go step07/cmd/api/main.go@@

Bandingkan seluruh folder langkah 6 dan 7 dengan `diff -rq`:

```text
Files step06/cmd/api/main.go and step07/cmd/api/main.go differ
Files step06/go.mod and step07/go.mod differ
Files step06/go.sum and step07/go.sum differ
Files step06/internal/model/product.go and step07/internal/model/product.go differ
Only in step07/internal/repository: gorm.go
```

`handler` dan `service` **tidak berubah satu baris pun**. Inilah hasil dari interface di langkah 6.

## Langkah 7: jalankan dan coba

```bash
go run ./cmd/api
```

Kalau database kamu tidak di `localhost:5432`, isi env `DATABASE_URL` dengan alamatnya. Tabelnya kosong di awal:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[]` |
| `POST /products` `{"name":"Kopi","price":20000}` | 201 | `{"id":1,"name":"Kopi","price":20000}` |
| `POST /products` `{"name":"Teh","price":15000}` | 201 | `{"id":2,"name":"Teh","price":15000}` |
| `GET /products?q=KO` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |

Matikan server dengan Ctrl+C, jalankan lagi, lalu baca ulang:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

Tabel yang dibuat `AutoMigrate`, dilihat dengan `\d products` di psql:

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

**Sekarang API kita bisa** menyimpan data secara permanen di PostgreSQL.

## Langkah 8: konfigurasi dengan Viper

**Masalah:** alamat database dan port masih ditulis di kode. Untuk mengganti port saja kita harus mengubah kode lalu build ulang. Setiap lingkungan (laptop, staging, production) juga butuh nilai yang berbeda.

Solusinya: semua pengaturan dipindah ke `config.yaml`, dan setiap nilai bisa ditimpa env tanpa mengubah file.

```bash
go get github.com/spf13/viper
```

`config.yaml` di folder utama project:

@@code step08/config.yaml@@

## Langkah 8: package config (1/2)

@@code step08/internal/config/config.go 1-24@@

Bentuk struct mengikuti bentuk `config.yaml`: `server.addr` menjadi `cfg.Server.Addr`.

## Langkah 8: package config (2/2)

@@code step08/internal/config/config.go 26-42@@

`SetEnvKeyReplacer` mengubah titik menjadi garis bawah, jadi key `database.dsn` bisa ditimpa env `APP_DATABASE_DSN`.

## Langkah 8: main.go

@@diff step07/cmd/api/main.go step08/cmd/api/main.go n=1@@

`os.Getenv` dan DSN bawaan di kode hilang. Semua nilai datang dari `cfg`.

## Langkah 8: jalankan dan coba

```bash
go run ./cmd/api                        # memakai nilai di config.yaml
APP_SERVER_ADDR=:9090 go run ./cmd/api  # port ditimpa env, tanpa mengubah file
```

| Percobaan | Hasil |
| --- | --- |
| Jalan biasa, `GET /products` | 200 `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `APP_SERVER_ADDR=:9090`, `GET :9090/products` | 200, dan log Gin: `Listening and serving HTTP on :9090` |
| Dijalankan dari folder tanpa `config.yaml` | berhenti dengan `config: read config: open config.yaml: no such file or directory` |

Error di baris terakhir itu disengaja. Lebih baik server menolak jalan dengan pesan jelas daripada jalan dengan pengaturan yang salah.

**Sekarang API kita bisa** diatur lewat file atau env tanpa mengubah kode.

## Langkah 9: cache Redis

**Masalah:** setiap `GET /products/:id` selalu bertanya ke database. Padahal produk jarang berubah, sementara yang membacanya bisa sangat banyak.

Kita pakai pola **cache-aside**:

1. Cek Redis dengan key `product:<id>`.
2. Kalau ada (**HIT**), langsung kirim, tanpa ke database.
3. Kalau tidak ada (**MISS**), ambil dari database, simpan ke Redis dengan TTL 60 detik, lalu kirim.
4. Saat produk diubah atau dihapus, hapus key-nya supaya tidak ada data basi.

```bash
go get github.com/redis/go-redis/v9
```

Tambahan config:

@@diff step08/config.yaml step09/config.yaml@@

Penjelasan lengkap pola cache ada di [Konsep Caching](#caching--pengantar).

## Langkah 9: config dan service (1/3)

`config.go` mendapat dua struct baru:

@@diff step08/internal/config/config.go step09/internal/config/config.go@@

Service sekarang memegang client Redis:

@@code step09/internal/service/product.go 18-31@@

## Langkah 9: service (2/3)

@@code step09/internal/service/product.go 37-61@@

- `redis.Nil` bukan error sungguhan, artinya "key belum ada".
- Kalau Redis mati atau lambat, kita hanya mencatat log lalu tetap mengambil dari database. **Cache tidak boleh membuat API ikut mati.**
- `Get` sekarang mengembalikan `hit` juga, supaya handler bisa memberi tahu client.

## Langkah 9: service (3/3)

@@code step09/internal/service/product.go 63-93@@

Setelah update atau delete berhasil di database, key cache dihapus. GET berikutnya akan MISS lalu membaca data terbaru.

## Langkah 9: handler dan main.go

Handler `get` menambahkan header `X-Cache`:

@@diff step08/internal/handler/product.go step09/internal/handler/product.go@@

Di `main.go`, client Redis dibuat lalu diteruskan ke service:

@@diff step08/cmd/api/main.go step09/cmd/api/main.go@@

## Langkah 9: jalankan dan coba

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| `PUT /products/1` `{"name":"Kopi Susu","price":25000}` | 200 | | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi Susu","price":25000}` |

Isi Redis setelah GET pertama, dilihat dengan `redis-cli`:

| Perintah | Hasil |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000}` |
| `TTL product:1` | `60` |
| `EXISTS product:1` (setelah PUT) | `0` |

Lalu Redis kami matikan. `GET /products/2` tetap membalas **200** dengan `X-Cache: MISS`, dan log mencatat:

```text
cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

**Sekarang API kita bisa** melayani GET produk dari Redis, dan tetap jalan walaupun Redis mati.

## Langkah 10: rate limit

**Masalah:** satu client (atau bot) bisa mengirim ribuan request per detik dan membuat API lambat untuk semua orang.

Kita batasi jumlah request **per IP per menit** dengan `redis_rate`. Hitungannya disimpan di Redis, jadi tetap benar walaupun nanti ada beberapa server.

```bash
go get github.com/go-redis/redis_rate/v10
```

@@code step10/internal/middleware/ratelimit.go 15-38@@

Middleware adalah fungsi yang berjalan **sebelum** handler. `c.Next()` meneruskan ke handler, sedangkan `c.AbortWithStatusJSON` menghentikan request di sini. Lihat juga [Golang Gin: Middleware](#gin--middleware).

## Langkah 10: memasang middleware

`config.yaml` mendapat `rate.per_minute: 60`, dan `config.go` mendapat `RateConfig`. Di `main.go`:

@@diff step09/cmd/api/main.go step10/cmd/api/main.go@@

`SetTrustedProxies(nil)` penting. Secara bawaan Gin percaya header `X-Forwarded-For` dari siapa pun, jadi client bisa memalsukan IP-nya dan lolos dari limit.

## Langkah 10: jalankan dan coba

Agar cepat terlihat, limit diturunkan menjadi 3 per menit lewat env:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

| Request ke- | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- |
| 1 | 200 | 2 | |
| 2 | 200 | 1 | |
| 3 | 200 | 0 | |
| 4 | 429 | 0 | 20 |

Response ke-4: `{"error":{"code":"rate_limited","message":"too many requests"}}`.

Request kelima dengan header palsu `X-Forwarded-For: 1.2.3.4` tetap mendapat **429**, karena IP-nya tidak bisa dipalsukan. Arti header `Retry-After` dibahas di [Golang Gin: Header](#gin--header), dan cara kerja limit di [Konsep Rate Limit](#rate-limit--pengantar).

**Sekarang API kita bisa** menolak client yang terlalu banyak mengirim request, dengan aturan yang sama di semua server.

## Langkah 11: Google Wire

**Masalah:** `main.go` sekarang berisi semua rakitan: config, database, Redis, limiter, repository, service, handler, dan router. Setiap ada komponen baru, kita harus menulis urutannya sendiri dan menutup koneksinya sendiri.

**Wire** membaca daftar "bahan" (fungsi pembuat, disebut **provider**), lalu menulis kode rakitannya untuk kita. Hasilnya kode Go biasa, tanpa refleksi saat program berjalan.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

Langkah pertama: setiap komponen punya fungsi pembuat sendiri. Pembuat database dan Redis pindah ke `internal/platform/platform.go`:

@@code step11/internal/platform/platform.go 16-46@@

Fungsi yang mengembalikan `func()` kedua disebut **cleanup**. Wire memanggil semua cleanup dengan urutan terbalik saat aplikasi berhenti.

## Langkah 11: router

Penyusunan Gin pindah ke `internal/server/router.go`:

@@code step11/internal/server/router.go@@

Isinya sama dengan bagian akhir `main.go` langkah 10. Bedanya, sekarang semua yang dibutuhkan datang lewat parameter.

## Langkah 11: wire.go

Lalu `internal/di/wire.go`, daftar bahannya:

@@code step11/internal/di/wire.go@@

Baris `//go:build wireinject` membuat file ini **tidak ikut** build biasa. File ini hanya dibaca oleh perintah `wire`.

## Langkah 11: hasil wire

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

@@code step11/internal/di/wire_gen.go 21-47@@

Wire menyusun urutannya sendiri dari tipe parameter dan hasil setiap provider. Kalau ada bahan yang kurang, `wire` gagal sebelum program dijalankan. Misalnya, kalau `platform.NewRedis` lupa didaftarkan:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:44:6)
```

## Langkah 11: main.go yang baru

@@code step11/cmd/api/main.go@@

Dari 51 baris menjadi 22 baris. Perilaku API tidak berubah:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Setiap kali menambah provider baru, cukup daftarkan di `wire.go` lalu jalankan `wire ./internal/di` lagi. Penjelasan lengkap ada di [Golang Wire](#wire--pengantar).

**Sekarang API kita bisa** bertambah komponen tanpa membuat `main.go` semakin panjang.

## Langkah 12: server yang aman di production

**Masalah:** `r.Run()` memakai `http.Server` tanpa batas waktu. Client yang sengaja mengirim header sangat lambat bisa menahan koneksi selamanya. Selain itu, saat server dimatikan (deploy baru, Ctrl+C), request yang sedang berjalan langsung terputus.

Pertama, `http.Server` dengan batas waktu di `internal/server/http.go`:

@@code step12/internal/server/http.go 12-23@@

Provider ini ditambahkan ke `wire.go`, dan `InitializeRouter` diganti `InitializeServer` yang mengembalikan `*http.Server`:

@@diff step11/internal/di/wire.go step12/internal/di/wire.go@@

## Langkah 12: graceful shutdown

@@code step12/cmd/api/main.go 17-49@@

Urutannya:

1. Server berjalan di goroutine, sehingga `main` bisa menunggu sinyal.
2. Ctrl+C atau `kill` (SIGTERM) membatalkan `ctx`.
3. `srv.Shutdown` menutup port untuk request baru, lalu menunggu request yang sedang berjalan selesai (maksimal 10 detik).
4. `defer cleanup()` menutup Redis dan database.

## Langkah 12: jalankan dan coba

Kami kirim satu POST yang sengaja diunggah lambat (body 3 KB dengan `curl --limit-rate 1000`), lalu mengirim SIGTERM 1 detik kemudian:

| Waktu | Kejadian |
| --- | --- |
| 09:18:13 | POST mulai diunggah |
| 09:18:14 | SIGTERM dikirim, log: `shutting down...` |
| 09:18:14 | request baru ditolak (curl tidak bisa tersambung) |
| 09:18:16 | POST yang sedang berjalan tetap selesai: **201** `{"id":3,"name":"Roti","price":12000}` |
| 09:18:17 | log: `server stopped`, program keluar |

Request yang sedang diproses saat server dimatikan tetap selesai dengan benar. Tanpa graceful shutdown, POST itu akan terputus di tengah jalan. Penjelasan lengkap ada di [Golang Gin: Server](#gin--server).

**Sekarang API kita bisa** dimatikan dan di-deploy ulang tanpa memutus request yang sedang berjalan.

## Penutup: struktur akhir

```text
toko/
├── config.yaml
├── cmd/api/main.go             baca config, minta Wire merakit, jalankan, shutdown
└── internal/
    ├── config/config.go        Viper: config.yaml + env APP_...
    ├── model/product.go        Product, ProductInput, ListQuery, ErrNotFound
    ├── repository/
    │   ├── product.go          interface ProductRepository
    │   ├── gorm.go             PostgreSQL lewat GORM
    │   └── memory.go           versi memori (berguna untuk test)
    ├── service/product.go      aturan bisnis + cache Redis
    ├── handler/                route, handler, bentuk error
    ├── middleware/ratelimit.go redis_rate per IP
    ├── platform/platform.go    membuka database dan Redis
    ├── server/                 router Gin dan http.Server
    └── di/                     wire.go + wire_gen.go
```

## Penutup: dari langkah 1 ke langkah 12

| Hal | Langkah 1 | Langkah 12 |
| --- | --- | --- |
| Routing dan JSON | `net/http`, encode sendiri | Gin, `c.JSON` |
| Data | tidak ada | PostgreSQL lewat GORM, aman dari race |
| Input salah | tidak dicek | validasi `binding` + error per field |
| Struktur | satu file | handler / service / repository |
| Pengaturan | ditulis di kode | `config.yaml` + env |
| Kecepatan baca | | cache Redis, tetap jalan kalau Redis mati |
| Perlindungan | | rate limit per IP, timeout server |
| Rakitan | | Wire |
| Mematikan server | request terputus | graceful shutdown |

## Penutup: langkah berikutnya

Yang belum dibahas di slide ini, dan di mana mempelajarinya:

- **Login dan JWT** untuk melindungi endpoint tulis: [Konsep JWT](#jwt--pengantar).
- **Testing** handler dengan `httptest`: [Golang Gin: Testing](#gin--testing). Repository memori dari langkah 6 cocok dipakai di test.
- **Migration** sungguhan sebagai pengganti `AutoMigrate`, serta query GORM yang lebih lengkap: [Golang GORM](#gorm--ringkasan).
- Pengaturan lain dengan Viper: [Golang Viper](#viper--pengantar).

Ingin melihat versi yang lebih lengkap, dengan user, JWT, dan bcrypt? Buka [Contoh Project: Project API Toko (Gin)](#gin-project--readme-md). Strukturnya sama dengan hasil akhir slide ini.
