Di slide ini kita membangun **satu API toko** (data produk) dari nol, lalu memperbaikinya sedikit demi sedikit sampai siap dipakai sungguhan. Setiap langkah hanya menambah **satu hal baru**, jadi kamu selalu tahu kenapa sebuah baris kode ada.

Setiap langkah punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Perubahan:** kode baru, atau `diff` (baris `+` ditambah, baris `-` dihapus).
3. **Jalankan dan coba:** perintah curl dan response aslinya.
4. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan dan semua response adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/gin-dari-nol/step01` sampai `step25` di repo docs ini.

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

## Peta perjalanan

| Langkah | Yang ditambah | Kenapa |
| --- | --- | --- |
| 1 | `net/http` murni, satu endpoint | titik nol: Go saja sudah bisa jadi server |
| 2 | Gin | routing dan JSON jadi lebih ringkas |
| 3 | CRUD produk di memori | API yang benar-benar berguna |
| 4 | `sync.RWMutex` | data tidak rusak saat banyak request bersamaan |
| 5 | Binding + validasi | input salah ditolak dengan pesan jelas |
| 6 | `model` + `repository` | penyimpanan data dipisah dari route |
| 7 | `service` | aturan bisnis punya tempat sendiri |
| 8 | `handler` + `cmd/api` | `main.go` hanya merakit |
| 9 | PostgreSQL + GORM | data tidak hilang saat server mati |
| 10 | Viper | alamat database dan port tidak lagi ditulis di kode |
| 11 | Redis cache | GET produk lebih cepat, database lebih ringan |
| 12 | Middleware logger sendiri | paham cara kerja middleware dan `c.Next()` |
| 13 | Request ID + log `slog` | setiap request bisa dilacak di log |
| 14 | Recovery, 404, 405 dalam JSON | client selalu menerima JSON |
| 15 | `c.Error` + middleware error | error dijawab di satu tempat, penyebab 500 tercatat |
| 16 | `AppError` | semua jenis error lewat jalur yang sama |
| 17 | CORS | frontend di alamat lain boleh memanggil API |
| 18 | Rate limit | satu client tidak bisa membanjiri API |
| 19 | User, register, login + bcrypt | akun dengan password yang aman |
| 20 | Token JWT + middleware auth | hanya user yang login boleh menulis data |
| 21 | Timeout per request | query lambat tidak menahan client selamanya |
| 22 | Rakitan dengan tangan (provider) | `main.go` pendek, setiap komponen punya fungsi pembuat |
| 23 | Google Wire | kode rakitan dibuat otomatis |
| 24 | `http.Server` + graceful shutdown | server aman di production |
| 25 | Testing dengan `httptest` | perilaku API dicek otomatis, tanpa database |

Yang kamu butuhkan: Go 1.26 ke atas dan curl. PostgreSQL dan Redis baru dipakai mulai langkah 9 dan 11. Langkah 1 sampai 11 membangun API-nya, langkah 12 sampai 25 membuatnya siap dipakai sungguhan.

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

Untuk sekarang data disimpan di **slice** di memori. Database menyusul di langkah 9.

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

## Langkah 6: memecah main.go, mulai dari data

**Masalah:** `main.go` sekarang 162 baris dan mencampur semuanya: route, aturan bisnis, dan penyimpanan data. Kalau nanti data pindah ke PostgreSQL, hampir semua fungsi harus ditulis ulang.

Kita akan memecahnya menjadi **tiga lapisan**, masing-masing dengan satu tugas:

| Lapisan | Tugas | Tidak boleh tahu soal |
| --- | --- | --- |
| `handler` | baca request, kirim response | database |
| `service` | aturan bisnis (misalnya merapikan nama) | HTTP dan Gin |
| `repository` | simpan dan ambil data | HTTP dan aturan bisnis |

Supaya mudah diikuti, kita pindahkan satu lapisan per langkah. Setelah setiap langkah, API tetap jalan dengan response yang sama:

| Langkah | Yang dipindah | Isi `main.go` sesudahnya |
| --- | --- | --- |
| 6 (ini) | struct ke `model`, slice + mutex ke `repository` | route dan handler |
| 7 | aturan bisnis ke `service` | route dan handler yang lebih tipis |
| 8 | handler ke package `handler` | hanya merakit |

## Langkah 6: folder baru

```text
toko/
├── main.go                    route dan handler (masih di sini)
└── internal/
    ├── model/product.go       struct yang dipakai semua lapisan
    └── repository/
        ├── product.go         interface ProductRepository
        └── memory.go          penyimpanan di memori (slice + mutex dari langkah 5)
```

Folder `internal/` hanya bisa di-import dari dalam module `toko` sendiri. Package-nya di-import dengan nama module di depan: `toko/internal/model`.

## Langkah 6: model

Semua struct pindah ke satu package, ditambah satu error bersama:

@@code step06/internal/model/product.go@@

`ErrNotFound` adalah cara repository memberi tahu "produk tidak ada" tanpa tahu soal HTTP. Nanti `main.go` yang mengubahnya menjadi 404.

## Langkah 6: repository sebagai interface

@@code step06/internal/repository/product.go@@

Inilah kunci pemecahan ini. **Kode yang memakai repository hanya mengenal interface ini.** Di langkah 9, kita cukup membuat implementasi baru untuk PostgreSQL, tanpa mengubah kode pemakainya.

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

## Langkah 6: main.go memakai repository (1/3)

Variabel global `mu`, `products`, dan `nextID` diganti satu variabel `repo`:

@@code step06/main.go 1-27@@

Struct tidak lagi ditulis di `main.go`. Namanya sekarang diawali nama package: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Langkah 6: main.go memakai repository (2/3)

Dua fungsi bantu baru, di samping `fail` dan `failBind` yang tidak berubah:

@@code step06/main.go 54-62@@

@@code step06/main.go 78-86@@

- `failErr` adalah satu-satunya tempat yang mengubah error dari repository menjadi status HTTP: `ErrNotFound` menjadi 404, error lain menjadi 500. Detail error 500 hanya dicatat lewat `c.Error`, karena bisa berisi informasi internal.
- `paramID` menggantikan `findIndex`. Ia hanya membaca id. Mencari produk sekarang tugas repository.

## Langkah 6: main.go memakai repository (3/3)

@@code step06/main.go 88-113@@

Pola setiap handler sama: baca input, panggil `repo`, lalu ubah hasilnya menjadi response. Handler tidak lagi memegang mutex. `listProducts`, `updateProduct`, dan `deleteProduct` berubah dengan cara yang sama.

## Langkah 6: jalankan dan coba

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `DELETE /products/2` | 204 | (kosong) |
| `DELETE /products/2` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

Response-nya sama persis dengan langkah 5. Memang begitu tujuannya: kita merapikan struktur **tanpa mengubah perilaku**.

**Sekarang API kita bisa** menyimpan data lewat repository, sehingga tempat penyimpanannya bisa diganti tanpa menyentuh handler.

## Langkah 7: service

**Masalah:** handler `createProduct` dan `updateProduct` masih memegang aturan bisnis: merapikan nama dengan `strings.TrimSpace`, lalu menyusun `model.Product`. Aturan seperti ini tidak ada hubungannya dengan HTTP, dan nanti akan bertambah (misalnya cache Redis di langkah 11).

Aturan bisnis pindah ke lapisan baru, `internal/service/product.go`:

@@code step07/internal/service/product.go 1-26@@

Service menerima repository lewat parameter `NewProductService`, bukan membuatnya sendiri. Pola ini disebut **dependency injection**. Kita akan terus memakainya, sampai rakitan seluruh aplikasi di langkah 22 dan 23.

## Langkah 7: service (2/2)

@@code step07/internal/service/product.go 28-46@@

Sekarang service masih tipis, karena hanya merapikan nama lalu meneruskan ke repository. Itu tidak apa-apa. Di langkah 11, logika cache Redis akan masuk ke sini.

## Langkah 7: main.go memakai service

@@diff step06/main.go step07/main.go n=1@@

- `repo` diganti `svc`. Repository dibuat lalu langsung diberikan ke service.
- `strings.TrimSpace` dan penyusunan `model.Product` hilang dari handler. Handler hanya membaca input, memanggil service, lalu mengirim response.

## Langkah 7: jalankan dan coba

```bash
go run .
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":21000}` | 200 | `{"id":3,"name":"Susu Coklat","price":21000}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |

Spasi di nama `"  Susu  "` tetap dibuang, sekarang oleh service.

**Sekarang API kita bisa** menaruh aturan bisnis di satu tempat yang tidak tahu soal HTTP.

## Langkah 8: package handler

**Masalah:** `main.go` masih berisi semua handler, ditambah variabel global `svc`. Variabel global bisa diubah dari mana saja, dan sulit diganti dengan yang lain (misalnya saat testing).

Handler pindah ke `internal/handler/product.go`, sebagai **method** dari struct `ProductHandler`. Service tidak lagi global, tapi disimpan di field `svc`:

@@code step08/internal/handler/product.go 1-30@@

`r.Group("/products")` membuat awalan bersama, jadi route di dalamnya cukup ditulis `""` dan `"/:id"`.

## Langkah 8: handler menjadi method

@@code step08/internal/handler/product.go 46-71@@

Isinya sama dengan langkah 7. Bedanya hanya dua: fungsi menjadi method `(h *ProductHandler)`, dan `svc` menjadi `h.svc`. Handler `list`, `update`, dan `delete` berubah dengan cara yang sama.

`fail`, `failBind`, `failErr`, dan `paramID` pindah apa adanya ke `internal/handler/response.go`.

## Langkah 8: main.go tinggal merakit

`main.go` pindah ke `cmd/api/main.go`. Isinya tinggal merakit lapisan dari bawah ke atas:

@@code step08/cmd/api/main.go@@

Folder `cmd/` adalah kebiasaan di project Go: setiap program yang bisa dijalankan punya folder sendiri di dalamnya. Struktur sekarang:

```text
toko/
├── cmd/api/main.go            merakit semuanya lalu menjalankan server
└── internal/
    ├── model/product.go       struct yang dipakai semua lapisan
    ├── repository/
    │   ├── product.go         interface ProductRepository
    │   └── memory.go          penyimpanan di memori
    ├── service/product.go     aturan bisnis
    └── handler/
        ├── product.go         route dan handler
        └── response.go        fail, failBind, failErr, paramID
```

## Langkah 8: jalankan dan coba

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

Masih sama persis dengan langkah 5. Tiga langkah terakhir hanya memindahkan kode.

**Sekarang API kita bisa** dirakit di satu tempat, dengan setiap lapisan di package-nya sendiri.

## Langkah 9: PostgreSQL + GORM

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

@@diff step08/internal/model/product.go step09/internal/model/product.go@@

## Langkah 9: repository GORM (1/3)

File baru `internal/repository/gorm.go`, implementasi kedua dari interface yang sama:

@@code step09/internal/repository/gorm.go 1-30@@

`Where("name ILIKE ?", ...)`: tanda `?` diisi GORM dengan aman, jadi tidak ada SQL injection. `ILIKE` adalah `LIKE` yang tidak membedakan huruf besar/kecil di PostgreSQL.

## Langkah 9: repository GORM (2/3)

@@code step09/internal/repository/gorm.go 32-43@@

`First(&p, id)` mengembalikan `gorm.ErrRecordNotFound` kalau tidak ada. Error itu kita terjemahkan menjadi `model.ErrNotFound`, supaya handler tetap bisa membalas 404.

## Langkah 9: repository GORM (3/3)

@@code step09/internal/repository/gorm.go 45-65@@

`RowsAffected == 0` berarti tidak ada baris dengan id itu, jadi kita kembalikan `ErrNotFound`.

## Langkah 9: main.go dan yang tidak berubah

@@diff step08/cmd/api/main.go step09/cmd/api/main.go@@

Bandingkan seluruh folder langkah 8 dan 9 dengan `diff -rq`:

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

`handler` dan `service` **tidak berubah satu baris pun**. Inilah hasil dari interface di langkah 6.

## Langkah 9: jalankan dan coba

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

## Langkah 10: konfigurasi dengan Viper

**Masalah:** alamat database dan port masih ditulis di kode. Untuk mengganti port saja kita harus mengubah kode lalu build ulang. Setiap lingkungan (laptop, staging, production) juga butuh nilai yang berbeda.

Solusinya: semua pengaturan dipindah ke `config.yaml`, dan setiap nilai bisa ditimpa env tanpa mengubah file.

```bash
go get github.com/spf13/viper
```

`config.yaml` di folder utama project:

@@code step10/config.yaml@@

## Langkah 10: package config (1/2)

@@code step10/internal/config/config.go 1-24@@

Bentuk struct mengikuti bentuk `config.yaml`: `server.addr` menjadi `cfg.Server.Addr`.

## Langkah 10: package config (2/2)

@@code step10/internal/config/config.go 26-42@@

`SetEnvKeyReplacer` mengubah titik menjadi garis bawah, jadi key `database.dsn` bisa ditimpa env `APP_DATABASE_DSN`.

## Langkah 10: main.go

@@diff step09/cmd/api/main.go step10/cmd/api/main.go n=1@@

`os.Getenv` dan DSN bawaan di kode hilang. Semua nilai datang dari `cfg`.

## Langkah 10: jalankan dan coba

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

## Langkah 11: cache Redis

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

@@diff step10/config.yaml step11/config.yaml@@

Penjelasan lengkap pola cache ada di [Konsep Caching](#caching--pengantar).

## Langkah 11: config dan service (1/3)

`config.go` mendapat dua struct baru:

@@diff step10/internal/config/config.go step11/internal/config/config.go@@

Service sekarang memegang client Redis:

@@code step11/internal/service/product.go 18-31@@

## Langkah 11: service (2/3)

@@code step11/internal/service/product.go 37-61@@

- `redis.Nil` bukan error sungguhan, artinya "key belum ada".
- Kalau Redis mati atau lambat, kita hanya mencatat log lalu tetap mengambil dari database. **Cache tidak boleh membuat API ikut mati.**
- `Get` sekarang mengembalikan `hit` juga, supaya handler bisa memberi tahu client.

## Langkah 11: service (3/3)

@@code step11/internal/service/product.go 63-93@@

Setelah update atau delete berhasil di database, key cache dihapus. GET berikutnya akan MISS lalu membaca data terbaru.

## Langkah 11: handler dan main.go

Handler `get` menambahkan header `X-Cache`:

@@diff step10/internal/handler/product.go step11/internal/handler/product.go@@

Di `main.go`, client Redis dibuat lalu diteruskan ke service:

@@diff step10/cmd/api/main.go step11/cmd/api/main.go@@

## Langkah 11: jalankan dan coba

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

## Langkah 12: middleware pertama kita

**Kegunaan:** middleware menaruh kode yang sama untuk **semua** request di satu tempat. Contohnya mencatat log, memberi ID ke request, atau menolak request. Handler tidak perlu tahu apa-apa soal itu.

**Masalah:** selama ini `gin.Default()` sudah memasang dua middleware bawaan: `Logger` (log berwarna di terminal) dan `Recovery` (menangkap panic). Kita memakainya tanpa tahu cara kerjanya, dan tidak bisa mengatur isi log-nya.

Di langkah ini kita menulis **logger sendiri** yang paling sederhana, dengan `log.Printf` biasa:

@@code step12/internal/middleware/logger.go 10-19@@

## Langkah 12: cara kerja `c.Next()`

Middleware adalah fungsi `func(c *gin.Context)`, sama seperti handler. Bedanya ada di `c.Next()`:

| Bagian | Kapan jalan | Contoh di `Logger` |
| --- | --- | --- |
| kode **sebelum** `c.Next()` | saat request masuk | catat jam mulai |
| `c.Next()` | jalankan middleware berikutnya dan handler | handler produk bekerja |
| kode **sesudah** `c.Next()` | saat handler sudah selesai | status dan lama proses sudah diketahui |

Karena itu `c.Writer.Status()` hanya berguna **sesudah** `c.Next()`. Sebelum handler jalan, statusnya belum ada.

## Langkah 12: memasang middleware

Di `main.go`, `gin.Default()` diganti `gin.New()` (router kosong), lalu middleware dipasang sendiri dengan `r.Use`:

@@diff step11/cmd/api/main.go step12/cmd/api/main.go@@

| Cara | Middleware yang terpasang |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | tidak ada, kita pasang sendiri |

Urutan di `r.Use` penting: yang dipasang lebih dulu berada di **luar**. `Logger` di luar `Recovery`, jadi request yang panic tetap tercatat (dengan status 500). `r.Use` juga harus dipanggil **sebelum** route didaftarkan.

## Langkah 12: jalankan dan coba

```bash
curl localhost:8080/products
curl localhost:8080/products/99
curl -X POST localhost:8080/products -d '{"name":""}'
curl localhost:8080/nope
```

Log di terminal server, satu baris per request:

```text
2026/12/23 17:22:30 GET /products -> 200 (3.484828ms)
2026/12/23 17:22:30 GET /products/99 -> 404 (1.212035ms)
2026/12/23 17:22:30 POST /products -> 400 (114.613µs)
2026/12/23 17:22:30 GET /nope -> 404 (784ns)
```

`GET /nope` juga tercatat walaupun route-nya tidak ada. Middleware global ikut jalan untuk request 404.

Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

**Sekarang API kita bisa** menjalankan kode kita sendiri sebelum dan sesudah setiap handler.

## Langkah 13: request ID

**Masalah:** log langkah 12 hanya teks biasa. Kalau ada ribuan request per menit dan client melapor "tadi saya dapat error", kita tidak bisa tahu baris log mana miliknya.

Solusinya dua:

1. **Request ID:** setiap request diberi ID unik. ID dikirim ke client lewat header `X-Request-ID` dan ditulis di log.
2. **Log terstruktur** dengan `log/slog` (bawaan Go): setiap nilai punya nama (`status=404`), jadi mudah dicari dan dibaca program.

@@code step13/internal/middleware/requestid.go 10-24@@

Header dipasang **sebelum** `c.Next()`. Begitu handler menulis body, header sudah terkirim dan tidak bisa ditambah lagi.

## Langkah 13: logger dengan slog

@@code step13/internal/middleware/logger.go 10-32@@

- `route` berisi **pola** route (`/products/:id`), bukan alamat aslinya (`/products/2`). Dengan begitu log mudah dikelompokkan per endpoint.
- Level log mengikuti status: 2xx `INFO`, 4xx `WARN`, 5xx `ERROR`.
- `c.GetString("request_id")` membaca nilai yang dititipkan `RequestID` lewat `c.Set`.

## Langkah 13: main.go

@@diff step12/cmd/api/main.go step13/cmd/api/main.go@@

`RequestID` dipasang paling depan, supaya ID-nya sudah ada saat `Logger` menulis log di akhir request.

## Langkah 13: jalankan dan coba

| Request | Header `X-Request-ID` di response |
| --- | --- |
| `GET /products/2` | `2b29b9a90b85c2dc` (dibuat server) |
| `GET /products/99` dengan header `X-Request-ID: abc-123` | `abc-123` (dari client) |

Log di terminal server:

```text
time=2026-12-23T17:22:56.476+07:00 level=INFO msg=request method=GET path=/products/2 route=/products/:id status=200 latency=635.904µs request_id=2b29b9a90b85c2dc
time=2026-12-23T17:22:56.487+07:00 level=WARN msg=request method=GET path=/products/99 route=/products/:id status=404 latency=2.316598ms request_id=abc-123
time=2026-12-23T17:22:56.496+07:00 level=WARN msg=request method=POST path=/products route=/products status=400 latency=145.067µs request_id=12645194f2413e8c
time=2026-12-23T17:22:56.503+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=901ns request_id=ce1e34ea33f0096f
```

Client yang melapor cukup menyebut ID dari header-nya, misalnya `abc-123`, lalu kita cari `request_id=abc-123` di log. Route `/nope` tidak ada, jadi `route=""`.

**Sekarang API kita bisa** melacak setiap request di log dengan ID yang juga diketahui client.

## Langkah 14: panic, 404, dan 405 dalam JSON

**Kegunaan:** client API (frontend, aplikasi mobile) selalu membaca response sebagai JSON. Kalau satu jenis error saja dikirim dalam bentuk lain, parser mereka rusak.

**Masalah:** untuk percobaan, kami tambahkan sementara route `GET /boom` yang memanggil `panic("demo")` (route ini tidak ada di kode akhir). Hasil di kode langkah 13:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | kosong |
| `GET /nope` (route tidak ada) | 404 | `404 page not found` (teks biasa) |
| `PATCH /products` (method salah) | 404 | `404 page not found` (teks biasa) |

Tiga-tiganya bukan JSON. Baris terakhir juga keliru: alamat `/products` ada, hanya method-nya yang salah. Jawaban yang benar adalah **405 Method Not Allowed**.

## Langkah 14: handler untuk panic, 404, 405

Tiga fungsi baru di `response.go`, semuanya memakai `fail` supaya bentuk JSON-nya sama:

@@code step14/internal/handler/response.go 60-75@@

`Panic` dipanggil oleh Recovery. Isi panic (`demo`) dan stack trace tetap dicatat di log server, tetapi tidak pernah dikirim ke client.

## Langkah 14: main.go

@@diff step13/cmd/api/main.go step14/cmd/api/main.go@@

| Baris | Gunanya |
| --- | --- |
| `gin.CustomRecovery(handler.Panic)` | sama dengan `gin.Recovery()`, tapi response-nya kita yang tulis |
| `HandleMethodNotAllowed = true` | bawaannya `false`, sehingga method salah dijawab 404 |
| `r.NoRoute(...)` | dipanggil kalau tidak ada route yang cocok |
| `r.NoMethod(...)` | dipanggil kalau alamatnya ada tapi method-nya salah |

## Langkah 14: jalankan dan coba

Dengan route `/boom` sementara yang sama:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |

Response 405 juga membawa header `Allow: GET, POST` yang diisi Gin otomatis. Log-nya:

```text
time=2026-12-23T17:23:53.822+07:00 level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=516.204µs request_id=2e71831a8487dbf5
time=2026-12-23T17:23:53.828+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=40.195µs request_id=593517941c209236
time=2026-12-23T17:23:53.833+07:00 level=WARN msg=request method=PATCH path=/products route="" status=405 latency=39.405µs request_id=bbd2fe78278489fa
```

Request yang panic tetap tercatat dengan status 500, karena `Logger` dipasang di luar Recovery. Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

**Sekarang API kita bisa** menjawab dengan JSON di semua kasus, termasuk panic dan alamat yang salah.

## Langkah 15: error handling terpusat

**Masalah:** setiap handler memanggil `failErr` sendiri, lalu `failErr` memanggil `c.Error(err)` untuk error 500. Sejak langkah 12 kita memakai logger sendiri, dan **tidak ada lagi yang membaca `c.Errors`**. Percobaan di kode langkah 14: PostgreSQL dimatikan, lalu `GET /products`:

| Yang terlihat | Isinya |
| --- | --- |
| Response | `500 {"error":{"code":"internal","message":"something went wrong"}}` |
| Log kita | `level=ERROR msg=request ... status=500 ... request_id=3473aabca807e57c` |
| Penyebabnya | tidak ada di log kita, hanya di log GORM, tanpa request ID |

Kita tahu ada error 500, tapi tidak tahu **kenapa**.

## Langkah 15: idenya

Handler berhenti menulis response error. Handler hanya **mencatat** error dengan `c.Error(err)`, lalu `return`. Satu middleware membaca catatan itu **sesudah** `c.Next()` dan menulis jawabannya.

| | Sebelum | Sesudah |
| --- | --- | --- |
| Di handler | `failErr(c, err)` | `c.Error(err)` lalu `return` |
| Yang memilih status | `failErr`, dipanggil dari tiap handler | middleware `ErrorHandler`, satu tempat |
| Detail error 500 | hilang | masuk log, lengkap dengan `request_id` |

`c.Error` **tidak** menulis response dan **tidak** menghentikan handler. Karena itu `return` sesudahnya wajib.

## Langkah 15: middleware ErrorHandler

File baru `internal/middleware/errors.go`:

@@code step15/internal/middleware/errors.go 13-40@@

`model.ErrNotFound` adalah **sentinel error**: satu nilai error tetap yang dibuat sekali dengan `errors.New` di `internal/model/product.go` (sejak langkah 6). Repository mengembalikannya, service meneruskannya, dan di sini `errors.Is` mengenalinya. `errors.Is` tetap bisa menemukannya walaupun error-nya sudah dibungkus oleh `c.Error`.

## Langkah 15: handler dan Recovery

Di handler, setiap `failErr(c, err)` diganti `c.Error(err)`:

@@diff step14/internal/handler/product.go step15/internal/handler/product.go n=1@@

`failErr` dihapus dari `response.go`. Panic juga diubah menjadi error biasa, supaya lewat jalur yang sama:

@@diff step14/internal/handler/response.go step15/internal/handler/response.go n=1@@

## Langkah 15: urutan middleware

@@diff step14/cmd/api/main.go step15/cmd/api/main.go@@

Ingat, yang dipasang lebih dulu berada di **luar**, seperti lapisan bawang:

```text
RequestID → Logger → ErrorHandler → Recovery → handler
```

- `ErrorHandler` harus di luar `Recovery`. Saat panic, Recovery memanggil `c.Error`, lalu `ErrorHandler` yang menulis response 500.
- `Logger` di luar `ErrorHandler`, jadi log mencatat status akhir yang dipilih `ErrorHandler`.

## Langkah 15: jalankan dan coba

Response untuk client tidak berubah:

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `GET /boom` (route sementara, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /products`, PostgreSQL mati | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

Bedanya ada di log. Sekarang penyebab error 500 tercatat dengan `request_id` yang sama dengan baris request-nya:

```text
level=ERROR msg="request failed" error="panic: demo" request_id=70f0ebd9017a0c27
level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=354.032µs request_id=70f0ebd9017a0c27
level=ERROR msg="request failed" error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused" request_id=ce481ac6ad996763
level=ERROR msg=request method=GET path=/products route=/products status=500 latency=543.78µs request_id=ce481ac6ad996763
```

(Awalan `time=...` dihapus supaya muat.) Pesan database itu tidak pernah sampai ke client.

**Sekarang API kita bisa** mencatat penyebab setiap error 500, dan handler tidak perlu tahu cara menjawab error.

## Langkah 16: AppError

**Masalah:** middleware `ErrorHandler` baru mengenal satu error, `ErrNotFound`. Error lain masih dijawab sendiri di banyak tempat:

| Kasus | Siapa yang menjawab di langkah 15 |
| --- | --- |
| input tidak valid | `failBind` di handler |
| id bukan angka | `paramID` memanggil `fail` |
| route tidak ada, method salah | `NoRoute`, `NoMethod` memanggil `fail` |
| produk tidak ada, error database, panic | middleware `ErrorHandler` |

Masih ada dua cara menjawab error. Kita ingin **satu cara saja**: semua lewat `c.Error`, dan hanya `ErrorHandler` yang menulis response.

Masalahnya, `ErrorHandler` tidak bisa menebak bahwa "id bukan angka" harus dijawab 400 dengan kode `bad_request`. Error-nya sendiri harus **membawa** jawaban itu.

## Langkah 16: dua jenis error

| | Sentinel error | `AppError` |
| --- | --- | --- |
| Dibuat dengan | `errors.New("product not found")` | `apperror.New(400, "bad_request", "id must be a number", err)` |
| Didefinisikan di | `internal/model` (sekali, jadi variabel `ErrNotFound`) | tipe di `internal/apperror`, nilainya dibuat di tempat error terjadi |
| Isinya | hanya pesan | status HTTP, `code`, `message`, dan penyebab asli |
| Dipakai oleh | repository dan service: "datanya tidak ada" | handler dan service: "jawab client dengan status ini" |
| Dikenali `ErrorHandler` dengan | `errors.Is(err, model.ErrNotFound)` | `errors.As(err, &appErr)` |

Sentinel tetap dipakai untuk hal yang umum dan tidak tahu soal HTTP. `AppError` dipakai kalau pembuat error sudah tahu jawabannya untuk client.

## Langkah 16: package apperror

File baru `internal/apperror/apperror.go`:

@@code step16/internal/apperror/apperror.go@@

- Karena punya method `Error() string`, `*AppError` adalah `error` biasa dan bisa dikirim ke `c.Error`.
- `Unwrap` membuat `errors.Is` bisa melihat penyebab aslinya, yang disimpan di `Err`.
- `Err` hanya untuk log. Yang dikirim ke client hanya `Code` dan `Message`.

## Langkah 16: ErrorHandler memetakan semua error (1/2)

@@code step16/internal/middleware/errors.go 16-48@@

## Langkah 16: ErrorHandler memetakan semua error (2/2)

Urutan di `switch` dibaca dari atas. **Yang cocok pertama menang:**

| Error | Status | `code` |
| --- | --- | --- |
| `*apperror.AppError` | `Status` milik error itu | `Code` milik error itu |
| `validator.ValidationErrors` (aturan `binding` dilanggar) | 400 | `validation_failed` + `fields` |
| error lain dari binding (JSON rusak, tipe salah) | 400 | `bad_request` |
| `model.ErrNotFound` | 404 | `not_found` |
| lainnya | 500 | `internal`, detail hanya di log |

Cabang `default` adalah pengaman. Error yang tidak dikenal selalu menjadi 500 dengan pesan umum. Kita tidak pernah mengirim `err.Error()` ke client.

Isi `failBind` yang lama pindah ke fungsi kecil `fieldErrors` di file yang sama, tanpa perubahan.

## Langkah 16: handler jadi seragam

Error dari `ShouldBind...` ditandai dengan `SetType(gin.ErrorTypeBind)`, supaya `ErrorHandler` tahu itu kesalahan input dari client:

@@diff step15/internal/handler/product.go step16/internal/handler/product.go n=1@@

`response.go` sekarang tidak menulis response error sama sekali. Yang butuh status khusus membuat `AppError`:

@@code step16/internal/handler/response.go 13-38@@

## Langkah 16: jalankan dan coba

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{bad` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |
| `GET /boom` (route sementara, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |

Bagi client tidak ada yang berubah. Bagi kita, mengubah bentuk response error sekarang cukup di **satu file**. Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

**Sekarang API kita bisa** menjawab semua jenis error dari satu tempat, dan handler cukup menulis `c.Error(err)` lalu `return`.

## Langkah 17: CORS

**Kegunaan:** mengizinkan frontend di alamat lain (misalnya React di `http://localhost:3000`) memanggil API kita dari **browser**.

**Masalah:** browser hanya mengizinkan JavaScript membaca response dari alamat (origin) yang sama. Untuk `POST` dengan body JSON, browser lebih dulu mengirim **preflight**: request `OPTIONS` yang bertanya "boleh?". Percobaan di kode langkah 16, menirukan browser dengan curl:

```bash
curl -i -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

Tidak ada header `Access-Control-Allow-Origin`, jadi browser memblokir `POST` itu. Di console browser hanya terlihat "CORS error". GET biasa juga dijawab tanpa header itu, jadi JavaScript tidak boleh membaca hasilnya.

## Langkah 17: gin-contrib/cors

Tidak perlu menulis sendiri. Pakai library resmi dari gin-contrib:

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

(v1.7.10 ke atas meminta Go 1.26.10 atau lebih baru.) Daftar origin diambil dari config, supaya development dan production bisa berbeda tanpa mengubah kode:

@@diff step16/config.yaml step17/config.yaml@@

@@diff step16/internal/config/config.go step17/internal/config/config.go@@

## Langkah 17: memasang CORS

@@diff step16/cmd/api/main.go step17/cmd/api/main.go@@

| Field | Header response | Artinya untuk browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | website mana yang boleh |
| `AllowMethods` | `Access-Control-Allow-Methods` | method yang boleh (dijawab saat preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | header yang boleh dikirim frontend |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | header response yang boleh dibaca JavaScript |
| `MaxAge` | `Access-Control-Max-Age: 600` | hasil preflight disimpan 600 detik |

CORS dipasang **global** dengan `r.Use`. Preflight tidak punya route sendiri, jadi middleware grup tidak akan pernah menjawabnya.

## Langkah 17: jalankan dan coba

| Request | Status | Header CORS di response |
| --- | --- | --- |
| preflight `OPTIONS /products`, `Origin: http://localhost:3000` | 204 | `Allow-Origin: http://localhost:3000`, `Allow-Methods: GET,POST,PUT,DELETE`, `Allow-Headers: Content-Type`, `Max-Age: 600` |
| preflight yang sama, `Origin: https://evil.com` | 403 | tidak ada, body kosong |
| `GET /products/1`, `Origin: http://localhost:3000` | 200 | `Allow-Origin: http://localhost:3000`, `Expose-Headers: X-Request-Id` |
| `GET /products/1`, `Origin: https://evil.com` | 403 | tidak ada |
| `GET /products/1` tanpa `Origin` (curl, Postman, server lain) | 200 | tidak ada, memang tidak perlu |

CORS hanya berlaku di browser. curl dan aplikasi lain tidak mengirim `Origin`, jadi tidak terpengaruh. Karena itu **CORS bukan pengaman API**. Pengamannya adalah login (langkah 19 dan 20) dan rate limit (langkah 18). Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

**Sekarang API kita bisa** dipanggil dari frontend di alamat lain, hanya dari website yang kita izinkan.

## Langkah 18: rate limit

**Masalah:** satu client (atau bot) bisa mengirim ribuan request per detik dan membuat API lambat untuk semua orang.

Kita batasi jumlah request **per IP per menit** dengan `redis_rate`. Hitungannya disimpan di Redis, jadi tetap benar walaupun nanti ada beberapa server.

```bash
go get github.com/go-redis/redis_rate/v10
```

@@code step18/internal/middleware/ratelimit.go 15-38@@

Middleware ini bisa **menolak** request: `c.AbortWithStatusJSON` menghentikan rantai, jadi handler tidak dijalankan. Response 429 ditulis langsung di sini. Middleware `ErrorHandler` melihat response sudah ditulis (`c.Writer.Written()`) dan tidak menimpanya.

## Langkah 18: memasang middleware

`config.yaml` mendapat `rate.per_minute: 60`, dan `config.go` mendapat `RateConfig`. Di `main.go`:

@@diff step17/cmd/api/main.go step18/cmd/api/main.go@@

`SetTrustedProxies(nil)` penting. Secara bawaan Gin percaya header `X-Forwarded-For` dari siapa pun, jadi client bisa memalsukan IP-nya dan lolos dari limit. (Itu juga arti peringatan `You trusted all proxies` yang selama ini muncul saat server start.)

Rate limit dipasang sesudah CORS. Preflight dari browser sudah dijawab CORS lebih dulu, jadi tidak ikut terhitung.

## Langkah 18: jalankan dan coba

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

## Langkah 19: user, register, dan login

**Masalah:** siapa pun bisa mengubah dan menghapus produk. Percobaan di kode langkah 18, tanpa login apa pun:

```bash
curl -i -X DELETE localhost:8080/products/3
```

```text
HTTP/1.1 204 No Content
```

Produk langsung terhapus. Kita butuh **akun**: hanya user yang login boleh menulis data. Dua langkah ke depan:

| Langkah | Yang ditambah |
| --- | --- |
| 19 (ini) | tabel user, register, login dengan password yang di-hash bcrypt |
| 20 | token JWT saat login, lalu middleware yang mewajibkan token untuk POST, PUT, DELETE |

```bash
go get golang.org/x/crypto/bcrypt
```

## Langkah 19: model User

@@code step19/internal/model/user.go@@

- `PasswordHash` diberi tag `json:"-"`, jadi tidak pernah ikut terkirim ke client.
- `uniqueIndex` membuat PostgreSQL menolak email yang sama dua kali.
- `max=72` karena bcrypt hanya membaca 72 byte pertama dari password.
- `ErrEmailTaken` adalah sentinel baru, sama seperti `ErrNotFound`: dibuat sekali dengan `errors.New` di package `model`.

## Langkah 19: kenapa bcrypt

**Password tidak boleh disimpan apa adanya.** Kalau database bocor, semua password ikut bocor. Yang disimpan adalah **hash**:

| | Isi kolom `password_hash` |
| --- | --- |
| Password asli | `rahasia123` (tidak disimpan) |
| Yang disimpan bcrypt | `$2a$10$LsAJsDS5gcBQDCvmV.jnveddaVa3MbZAp35iFpdnM0npx.IDtQFT.` |

- Hash bersifat **satu arah**: tidak bisa dibalik menjadi password.
- Setiap hash memakai **salt** acak, jadi dua user dengan password yang sama punya hash yang berbeda.
- `$10$` adalah **cost**: bcrypt sengaja lambat, supaya penyerang tidak bisa mencoba jutaan password per detik.

## Langkah 19: repository user

@@code step19/internal/repository/user.go 12-41@@

`gorm.ErrDuplicatedKey` hanya muncul kalau GORM dibuka dengan `TranslateError: true` (lihat `main.go` nanti). Tanpa itu, error-nya berupa pesan mentah dari PostgreSQL.

## Langkah 19: service auth (1/2)

@@code step19/internal/service/auth.go 16-42@@

- `bcrypt.GenerateFromPassword` membuat hash sekaligus salt-nya.
- Email disimpan dalam huruf kecil, supaya `Budi@Example.com` dan `budi@example.com` dianggap sama.
- Repository mengembalikan sentinel `model.ErrEmailTaken`. Service yang tahu artinya bagi client, jadi service mengubahnya menjadi `AppError` 409. Penyebab aslinya tetap disimpan di `Err`.

## Langkah 19: service auth (2/2)

@@code step19/internal/service/auth.go 44-57@@

`errBadLogin` adalah satu `AppError` yang dibuat sekali di atas `NewAuthService`. Email tidak terdaftar dan password salah sama-sama mengembalikannya. Kalau pesannya dibedakan, penyerang bisa menebak email mana saja yang terdaftar.

## Langkah 19: handler

@@code step19/internal/handler/auth.go 21-53@@

Handler hanya `c.Error(err)` lalu `return`. **`ErrorHandler` tidak perlu diubah sama sekali**: error 409 dan 401 sudah membawa status dan kode-nya sendiri. Inilah gunanya `AppError` dari langkah 16.

## Langkah 19: main.go

@@diff step18/cmd/api/main.go step19/cmd/api/main.go@@

## Langkah 19: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi@example.com","password":"rahasia123"}` | 201 | `{"id":1,"email":"budi@example.com"}` |
| register yang sama sekali lagi | 409 | `{"error":{"code":"email_taken","message":"email already registered"}}` |
| `POST /auth/register` `{"email":"bukan-email","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}}` |
| `POST /auth/login` dengan password benar | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |
| `POST /auth/login` dengan password salah | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/login` dengan email tidak terdaftar | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |

Response register dan login tidak pernah memuat `password_hash`. Login sudah bisa memeriksa password, tapi **belum memberi apa-apa** yang bisa dipakai di request berikutnya. Itu tugas langkah 20. Contoh project yang lebih lengkap dengan bcrypt ada di [Contoh Project: Project API Toko (Gin)](#gin-project--readme-md).

**Sekarang API kita bisa** mendaftarkan user dan memeriksa password dengan aman.

## Langkah 20: token JWT

**Masalah:** login di langkah 19 hanya menjawab "login ok". HTTP tidak mengingat apa pun antar request, jadi request berikutnya (misalnya `DELETE /products/3`) tidak bisa membuktikan bahwa pengirimnya sudah login.

Solusinya **token**. Saat login berhasil, server memberi token. Client mengirim token itu di header setiap request berikutnya:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

**JWT** adalah token yang berisi data (misalnya ID user dan waktu kedaluwarsa) plus **tanda tangan**. Tanda tangan dibuat dengan secret yang hanya diketahui server. Kalau isi token diubah sedikit saja, tanda tangannya tidak cocok lagi dan token ditolak.

```bash
go get github.com/golang-jwt/jwt/v5
```

Secret dan masa berlaku token masuk ke config:

@@diff step19/config.yaml step20/config.yaml@@

## Langkah 20: membuat dan memeriksa token

`AuthService` sekarang menerima `config.AuthConfig`, dan `Login` mengembalikan token, bukan user:

@@code step20/internal/service/auth.go 65-86@@

- `Subject` berisi ID user, `ExpiresAt` waktu kedaluwarsa. Library memeriksa `exp` secara otomatis.
- `WithValidMethods` menolak token yang memakai algoritma lain. Tanpa ini, penyerang bisa mengirim token dengan algoritma yang tidak kita harapkan.

## Langkah 20: middleware Auth

@@code step20/internal/middleware/auth.go 12-35@@

Sama seperti rate limit, middleware ini bisa **menolak** request dengan `AbortWithStatusJSON`, sehingga handler tidak pernah dijalankan.

## Langkah 20: hanya untuk route tulis

Middleware bisa dipasang untuk **satu route saja**, cukup ditulis sebelum handler-nya:

@@diff step19/internal/handler/product.go step20/internal/handler/product.go n=1@@

Di `main.go`, middleware `Auth` dibuat lalu diberikan ke `Register`. CORS juga perlu mengizinkan header `Authorization`:

@@diff step19/cmd/api/main.go step20/cmd/api/main.go n=1@@

## Langkah 20: jalankan dan coba

```bash
curl -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4MDc5NTE0LCJpYXQiOjE3OTgwNzg2MTR9.5TfQHFaxTWp8nOuA1joKX-tt04GPVD1_l1ElPFA_FwY"}
```

Bagian tengah token (dipisah titik) hanya base64, bukan rahasia. Isinya: `{"sub":"1","exp":1798079514,"iat":1798078614}`. Jangan menaruh data rahasia di JWT.

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST /products` dengan token dari login | 201 | `{"id":4,"name":"Roti","price":12000}` |
| `POST /products` dengan token yang diubah satu huruf | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `DELETE /products/4` dengan token kedaluwarsa (`APP_AUTH_TOKEN_TTL=1s`, tunggu 2 detik) | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `GET /products/1` tanpa token | 200 | `{"id":1,"name":"Kopi","price":20000}` |

Refresh token, logout, dan cara menyimpan token di client dibahas di [Konsep JWT](#jwt--pengantar) dan [JWT Middleware](#jwt--middleware).

**Sekarang API kita bisa** membatasi perubahan data hanya untuk user yang sudah login.

## Langkah 21: batas waktu per request

**Kegunaan:** mencegah satu query lambat menahan client dan koneksi database tanpa batas. Lebih baik menjawab `504` setelah beberapa detik daripada membuat client menunggu selamanya.

**Masalah:** untuk percobaan, tabel `products` dikunci dari `psql` selama 8 detik, seolah-olah ada query lain yang sangat lambat:

```sql
BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;
```

Di kode langkah 20, `GET /products` ikut menunggu. curl yang dibatasi 6 detik (`--max-time 6`) menyerah tanpa mendapat jawaban apa pun:

| Yang diukur | Hasil |
| --- | --- |
| Waktu | 6,0 detik, lalu curl menyerah |
| Status | tidak ada (curl mencatat `000`) |
| Exit code curl | `28` (timeout) |

Server tidak pernah memutuskan "sudah terlalu lama". Ia menunggu selama database menunggu.

## Langkah 21: middleware Timeout

@@code step21/internal/middleware/timeout.go 10-19@@

- `context.WithTimeout` membuat context yang otomatis **batal** setelah waktu `d`.
- `c.Request.WithContext(ctx)` memasang context itu ke request. Sejak langkah 9, repository memakai `db.WithContext(ctx)` dengan `ctx` dari `c.Request.Context()`, jadi query ikut berhenti.
- Middleware ini tidak "membunuh" handler. Ia hanya memberi tanda batal. Kode yang tidak memakai context tidak akan berhenti.

Batas waktunya diambil dari config (`server.request_timeout: 5s`):

@@diff step20/internal/config/config.go step21/internal/config/config.go@@

## Langkah 21: dipetakan ke 504

Saat waktu habis, GORM mengembalikan error yang membungkus `context.DeadlineExceeded`. Satu cabang baru di `ErrorHandler`:

@@diff step20/internal/middleware/errors.go step21/internal/middleware/errors.go@@

Lalu `Timeout` dipasang paling akhir, paling dekat dengan handler:

@@diff step20/cmd/api/main.go step21/cmd/api/main.go@@

## Langkah 21: jalankan dan coba

Agar cepat terlihat, batas waktunya diturunkan menjadi 2 detik lewat env, lalu tabel dikunci lagi dengan cara yang sama:

```bash
APP_SERVER_REQUEST_TIMEOUT=2s go run ./cmd/api
```

| Kejadian | Status | Waktu | Body |
| --- | --- | --- | --- |
| `GET /products` saat tabel dikunci | 504 | 2,00 detik | `{"error":{"code":"timeout","message":"server took too long to respond"}}` |
| `GET /products` setelah kunci dilepas | 200 | 4,7 ms | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":4,"name":"Roti","price":12000}]` |

```text
level=ERROR msg=request method=GET path=/products route=/products status=504 latency=2.002967825s request_id=a2c3fc8f112ebf56
level=INFO msg=request method=GET path=/products route=/products status=200 latency=4.279676ms request_id=f18bbae72a1702ca
```

Request berhenti tepat di 2 detik dengan jawaban JSON yang jelas. Penjelasan lengkap ada di [Golang Gin: Context, Goroutine & Timeout](#gin--context).

**Sekarang API kita bisa** berhenti menunggu pekerjaan yang terlalu lama dan memberi tahu client dengan jelas.

## Langkah 22: merakit dengan tangan

**Masalah:** `main.go` sekarang 79 baris dan berisi semua rakitan: config, database, Redis, limiter, logger, dua repository, dua service, dua handler, tujuh middleware, dan route. Semuanya ada di satu fungsi, jadi sulit dibaca dan tidak bisa dipakai ulang di tempat lain.

Kita rapikan dengan pola yang sama seperti service di langkah 7: **setiap komponen punya fungsi pembuat sendiri**, dan semua yang ia butuhkan datang lewat parameter. Fungsi pembuat seperti ini disebut **provider**.

| File baru | Isinya |
| --- | --- |
| `internal/platform/platform.go` | provider untuk database, Redis, limiter, dan logger |
| `internal/server/router.go` | provider untuk router Gin: middleware dan route |
| `internal/di/di.go` | satu fungsi yang memanggil semua provider dengan urutan yang benar |

## Langkah 22: platform

@@code step22/internal/platform/platform.go 18-54@@

Isinya sama dengan bagian awal `main.go` langkah 21, hanya dipecah per komponen. Fungsi yang mengembalikan `func()` kedua memberi **cleanup**: fungsi untuk menutup koneksi saat aplikasi berhenti.

## Langkah 22: router

@@code step22/internal/server/router.go 17-50@@

Isinya sama dengan bagian akhir `main.go` langkah 21. Bedanya, sekarang semua yang dibutuhkan datang lewat parameter.

## Langkah 22: merakit di satu fungsi

File `internal/di/di.go` (`di` singkatan dari dependency injection):

@@code step22/internal/di/di.go 14-45@@

- Urutannya dari bawah ke atas: koneksi dulu, lalu repository, service, handler, dan terakhir router.
- Kalau Redis gagal dibuka, database yang sudah terbuka ditutup lagi sebelum keluar.
- `cleanup` menutup Redis lalu database, kebalikan dari urutan membukanya.

## Langkah 22: main.go yang baru

@@code step22/cmd/api/main.go@@

Dari 79 baris menjadi 22 baris. Perilaku API tidak berubah:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Kalau Redis tidak bisa dihubungi saat start (kami coba dengan `APP_REDIS_ADDR=127.0.0.1:16391`), server berhenti dengan pesan jelas:

```text
2026/12/24 09:33:07 init: redis: dial tcp 127.0.0.1:16391: i/o timeout
```

**Sekarang API kita bisa** dirakit oleh satu fungsi yang urutannya jelas, dan `main.go` tinggal 22 baris.

## Langkah 23: Google Wire

**Masalah:** `di.go` harus kita tulis dan rawat sendiri. Setiap ada komponen baru, kita harus memikirkan urutannya, meneruskan parameter yang tepat, dan tidak lupa menutup koneksi kalau ada yang gagal. Semakin besar aplikasinya, semakin mudah salah.

**Wire** menulis fungsi seperti `di.go` untuk kita. Kita cukup memberi daftar provider, dan Wire menyusun urutannya dari tipe parameter dan hasil setiap provider. Hasilnya kode Go biasa, tanpa refleksi saat program berjalan.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

## Langkah 23: wire.go

`di.go` dihapus. Penggantinya `internal/di/wire.go`, yang hanya berisi daftar bahan:

@@code step23/internal/di/wire.go@@

- Baris `//go:build wireinject` membuat file ini **tidak ikut** build biasa. File ini hanya dibaca oleh perintah `wire`.
- `wire.FieldsOf` memecah `Config` menjadi bagian-bagiannya (`cfg.Database`, `cfg.Redis`, ...), sama seperti yang kita tulis sendiri di `di.go`.

## Langkah 23: hasil wire

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

@@code step23/internal/di/wire_gen.go 23-50@@

## Langkah 23: sama dengan buatan tangan

Bandingkan `wire_gen.go` dengan `di.go` dari langkah 22:

| | `di.go` (langkah 22, kita tulis) | `wire_gen.go` (langkah 23, ditulis Wire) |
| --- | --- | --- |
| Provider yang dipanggil | sama | sama |
| Urutan membuka | database, lalu Redis | Redis, lalu database |
| Kalau yang kedua gagal | `closeDB()` | `cleanup()` |
| Saat berhenti | tutup Redis, lalu database | `cleanup2()` (database), lalu `cleanup()` (Redis) |
| Nama variabel | `productSvc`, `authH`, ... | diambil dari nama tipe: `productService`, `authHandler`, ... |

Isinya sama, hanya urutan dan nama variabelnya yang berbeda. Nama dan bentuk fungsinya juga sama, `InitializeRouter(cfg) (*gin.Engine, func(), error)`, jadi **`main.go` tidak berubah satu baris pun**. Bandingkan kedua folder dengan `diff -rq`:

```text
Files step22/go.mod and step23/go.mod differ
Files step22/go.sum and step23/go.sum differ
Only in step22/internal/di: di.go
Only in step23/internal/di: wire.go
Only in step23/internal/di: wire_gen.go
```

## Langkah 23: kalau ada bahan yang kurang

Wire gagal sebelum program dijalankan. Misalnya, kalau `platform.NewRedis` lupa didaftarkan:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:48:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (.../internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

Perilaku API tetap sama:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Setiap kali menambah provider baru, cukup daftarkan di `wire.go` lalu jalankan `wire ./internal/di` lagi. Penjelasan lengkap ada di [Golang Wire](#wire--pengantar).

**Sekarang API kita bisa** bertambah komponen tanpa menulis kode rakitan dengan tangan.

## Langkah 24: server yang aman di production

**Masalah:** `r.Run()` di `main.go` memakai `http.Server` tanpa batas waktu. Client yang sengaja mengirim header sangat lambat bisa menahan koneksi selamanya. Selain itu, saat server dimatikan (deploy baru, Ctrl+C), request yang sedang berjalan langsung terputus.

Pertama, `http.Server` dengan batas waktu di `internal/server/http.go`:

@@code step24/internal/server/http.go 12-23@@

Provider ini ditambahkan ke `wire.go`, dan `InitializeRouter` diganti `InitializeServer` yang mengembalikan `*http.Server`:

@@diff step23/internal/di/wire.go step24/internal/di/wire.go@@

## Langkah 24: graceful shutdown

@@code step24/cmd/api/main.go 17-49@@

Urutannya:

1. Server berjalan di goroutine, sehingga `main` bisa menunggu sinyal.
2. Ctrl+C atau `kill` (SIGTERM) membatalkan `ctx`.
3. `srv.Shutdown` menutup port untuk request baru, lalu menunggu request yang sedang berjalan selesai (maksimal 10 detik).
4. `defer cleanup()` menutup Redis dan database.

## Langkah 24: jalankan dan coba

Kami login dulu untuk mendapat token, lalu mengirim satu POST yang sengaja diunggah lambat (body 3 KB dengan `curl --limit-rate 1000`), lalu mengirim SIGTERM 1 detik kemudian:

| Waktu | Kejadian |
| --- | --- |
| 09:18:12 | POST mulai diunggah |
| 09:18:13 | SIGTERM dikirim, log: `shutting down...` |
| 09:18:13 | request baru ditolak (curl tidak bisa tersambung) |
| 09:18:15 | POST yang sedang berjalan tetap selesai: **201** `{"id":5,"name":"Roti Bakar","price":15000}` |
| 09:18:15 | log: `server stopped`, program keluar |

Request yang sedang diproses saat server dimatikan tetap selesai dengan benar. Tanpa graceful shutdown, POST itu akan terputus di tengah jalan. Penjelasan lengkap ada di [Golang Gin: Server](#gin--server).

**Sekarang API kita bisa** dimatikan dan di-deploy ulang tanpa memutus request yang sedang berjalan.

## Langkah 25: testing dengan httptest

**Kegunaan:** memastikan API tetap benar setiap kali kode diubah, cukup dengan satu perintah `go test`. Test ini tidak butuh PostgreSQL, Redis, atau server yang menyala.

**Masalah:** selama 24 langkah, setiap perubahan kita cek dengan menjalankan server lalu mengirim curl satu per satu. Cara itu lambat, mudah ada yang terlewat, dan butuh database yang menyala.

Alat yang dipakai, semuanya bawaan Go:

| Alat | Gunanya |
| --- | --- |
| package `testing` | file `xxx_test.go` berisi fungsi `TestXxx(t *testing.T)`, dijalankan dengan `go test` |
| `httptest.NewRequest` | membuat request palsu, tanpa jaringan |
| `httptest.NewRecorder` | menangkap response: status, header, dan body |
| `r.ServeHTTP(w, req)` | menjalankan request lewat router Gin, sama seperti server asli |

## Langkah 25: router untuk test

File baru `internal/server/router_test.go`:

@@code step25/internal/server/router_test.go 31-57@@

- Router dibuat oleh `server.NewRouter` yang sama dengan aplikasi (provider dari langkah 22), jadi semua middleware ikut dites.
- Database diganti `repository.NewMemory()` dari langkah 6. Inilah gunanya interface `ProductRepository`.
- Redis diganti client yang selalu gagal tersambung. Cache (langkah 11) dan rate limit (langkah 18) sudah dibuat tetap jalan saat Redis mati, jadi test tidak butuh Redis sungguhan.
- `CORS.Origins` wajib diisi. Tanpa itu, test pertama kami gagal dengan `panic: conflict settings: all origins disabled` dari `cors.New`.

## Langkah 25: token untuk route tulis

@@code step25/internal/server/router_test.go 59-67@@

Test membuat JWT sendiri dengan secret yang sama dengan config test (`secret` adalah konstanta `"test-secret"` di awal file). Middleware `Auth` tidak bisa membedakannya dari token hasil login. `t.Fatal` menghentikan test kalau token gagal dibuat.

## Langkah 25: table test (1/2)

Setiap baris tabel adalah satu kasus: request yang dikirim, lalu status dan body yang diharapkan.

@@code step25/internal/server/router_test.go 69-103@@

Menambah kasus baru cukup dengan menambah satu baris.

## Langkah 25: table test (2/2)

@@code step25/internal/server/router_test.go 104-124@@

- `t.Run` menjalankan setiap baris sebagai sub-test dengan namanya sendiri.
- Setiap kasus memakai router baru, jadi data selalu mulai dari Kopi dan Teh. Kasus `delete ok` tidak memengaruhi kasus lain.
- `t.Errorf` mencatat kegagalan lalu tetap lanjut, jadi status dan body yang salah sama-sama terlihat.

## Langkah 25: test untuk ErrorHandler

File kedua, `internal/middleware/errors_test.go`, mengetes middleware `ErrorHandler` sendirian. Route kecilnya hanya memanggil `c.Error`, persis seperti handler kita:

@@code step25/internal/middleware/errors_test.go 19-47@@

Bagian akhirnya (memeriksa `w.Code` dan `w.Body`) sama dengan test router. Test ini menjaga pemetaan error dari langkah 15, 16, dan 21: sentinel, `AppError`, dan timeout.

## Langkah 25: jalankan dan coba

```bash
go test -v ./...
```

```text
--- PASS: TestErrorHandler (0.00s)
    --- PASS: TestErrorHandler/AppError_carries_its_own_answer (0.00s)
    --- PASS: TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped (0.00s)
    --- PASS: TestErrorHandler/timeout (0.00s)
    --- PASS: TestErrorHandler/other_error:_details_are_not_sent (0.00s)
PASS
ok  	toko/internal/middleware	0.006s
--- PASS: TestProductRoutes (0.00s)
    --- PASS: TestProductRoutes/list_products (0.00s)
    --- PASS: TestProductRoutes/one_product (0.00s)
    --- PASS: TestProductRoutes/product_not_found (0.00s)
    --- PASS: TestProductRoutes/id_is_not_a_number (0.00s)
    --- PASS: TestProductRoutes/create_without_token (0.00s)
    --- PASS: TestProductRoutes/create_with_fake_token (0.00s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.00s)
    --- PASS: TestProductRoutes/create_with_broken_JSON (0.00s)
    --- PASS: TestProductRoutes/create_ok (0.00s)
    --- PASS: TestProductRoutes/delete_ok (0.00s)
    --- PASS: TestProductRoutes/route_not_found (0.00s)
    --- PASS: TestProductRoutes/wrong_method (0.00s)
--- PASS: TestGetSetsCacheHeader (0.00s)
PASS
ok  	toko/internal/server	0.008s
```

(Baris `=== RUN` per kasus dan paket tanpa test dihapus supaya muat.) 17 kasus selesai dalam hitungan milidetik, tanpa database.

## Langkah 25: kalau ada yang rusak

Untuk melihat bentuk kegagalan, status yang diharapkan untuk `product not found` kami ubah sementara dari 404 menjadi 400:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.00s)
    --- FAIL: TestProductRoutes/product_not_found (0.00s)
        router_test.go:117: status = 404, want 400
FAIL
FAIL	toko/internal/server	0.010s
FAIL
```

Test menyebut kasus mana yang gagal, baris berapa, dan nilai yang didapat dibanding yang diharapkan. Kebiasaan yang baik: jalankan `go test ./...` sebelum setiap commit. Penjelasan lengkap ada di [Golang Gin: Testing](#gin--testing).

**Sekarang API kita bisa** dicek otomatis dengan satu perintah, tanpa database dan tanpa curl.

## Penutup: struktur akhir

```text
toko/
├── config.yaml
├── cmd/api/main.go             baca config, minta Wire merakit, jalankan, shutdown
└── internal/
    ├── config/config.go        Viper: config.yaml + env APP_...
    ├── model/                  Product, User, input, sentinel error (ErrNotFound, ErrEmailTaken)
    ├── apperror/apperror.go    AppError: error yang membawa status dan kode
    ├── repository/
    │   ├── product.go          interface ProductRepository
    │   ├── gorm.go             produk di PostgreSQL lewat GORM
    │   ├── user.go             user di PostgreSQL
    │   └── memory.go           versi memori, dipakai di test
    ├── service/                aturan bisnis: produk + cache Redis, auth (bcrypt, JWT)
    ├── handler/                route dan handler, cukup c.Error(err) saat gagal
    ├── middleware/             request ID, logger, error (+ test), rate limit, auth, timeout
    ├── platform/platform.go    membuka database, Redis, limiter, logger
    ├── server/                 router Gin, http.Server, dan test router
    └── di/                     wire.go + wire_gen.go
```

## Penutup: dari langkah 1 ke langkah 25

| Hal | Langkah 1 | Langkah 25 |
| --- | --- | --- |
| Routing dan JSON | `net/http`, encode sendiri | Gin, `c.JSON` |
| Data | tidak ada | PostgreSQL lewat GORM, aman dari race |
| Input salah | tidak dicek | validasi `binding` + error per field |
| Struktur | satu file | handler / service / repository |
| Pengaturan | ditulis di kode | `config.yaml` + env |
| Kecepatan baca | | cache Redis, tetap jalan kalau Redis mati |
| Log | | satu baris `slog` per request, dengan request ID |
| Error | | satu `ErrorHandler`, JSON di semua kasus termasuk panic, 404, 405 |
| Akses | siapa pun boleh apa saja | CORS per origin, login bcrypt + JWT untuk menulis |
| Perlindungan | | rate limit per IP, timeout per request, timeout server |
| Rakitan | | provider + Wire |
| Mematikan server | request terputus | graceful shutdown |
| Mengecek perilaku | curl satu per satu | `go test`, tanpa database |

## Penutup: langkah berikutnya

Yang belum dibahas di slide ini, dan di mana mempelajarinya:

- **Test lebih lanjut** (service, repository dengan database test sungguhan, mock): [Golang Gin: Testing](#gin--testing).
- **Refresh token dan logout** untuk JWT: [Konsep JWT](#jwt--pengantar).
- **Migration** sungguhan sebagai pengganti `AutoMigrate`, serta query GORM yang lebih lengkap: [Golang GORM](#gorm--ringkasan).
- Pengaturan lain dengan Viper: [Golang Viper](#viper--pengantar).

Ingin melihat versi yang lebih lengkap? Buka [Contoh Project: Project API Toko (Gin)](#gin-project--readme-md). Strukturnya mirip dengan hasil akhir slide ini.
