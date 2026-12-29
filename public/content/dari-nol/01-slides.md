Di slide ini kita membuat **API Toko Online** dari nol sampai menjadi API proper. Isinya: data produk (misalnya Kopi seharga 20000), akun user dengan register dan login, serta upload gambar produk. Kita mulai dari versi yang sangat sederhana, lalu memperbaikinya sedikit demi sedikit. Di akhir, API-nya siap dipakai sungguhan.

Setiap langkah hanya menambah **satu hal baru**. Jadi kamu selalu tahu kenapa sebuah baris kode ada.

Setiap langkah punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Perubahan:** kode baru, atau `diff`. Di `diff`, baris berawalan `+` adalah baris yang ditambah, dan baris berawalan `-` adalah baris yang dihapus.
3. **Jalankan dan coba:** perintah untuk mengecek, hasil aslinya, dan bagian mana dari hasil itu yang membuktikan kodenya bekerja.
4. **Tapi masih ada kekurangan:** kita coba hal yang belum ditangani, lihat hasilnya, lalu tentukan apa yang ditambah di langkah berikutnya.
5. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan, dan semua hasil yang ditampilkan adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/gin-dari-nol/step01` sampai `step33` di repo docs ini.

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

> **Kapan membaca slide ini?** Langkah 1 sampai 8 hanya butuh dasar Go dan Gin. Mulai langkah 9, slide memakai PostgreSQL, GORM, Viper, Redis, JWT, dan Wire, yaitu materi tahap 3 sampai 6 di menu. Paling enak dibaca setelah tahap 5, sebagai latihan yang menggabungkan semuanya. Kalau mau membacanya sekarang juga tidak apa-apa: setiap alat baru diperkenalkan pelan-pelan di langkahnya.

## Kata-kata yang sering muncul

Bayangkan sebuah restoran. Kamu (pembeli) memesan ke pelayan, pelayan meneruskan ke dapur, lalu membawa pesananmu kembali. API bekerja dengan cara yang mirip.

| Istilah | Artinya | Di restoran |
| --- | --- | --- |
| **server** | program yang menunggu permintaan lalu menjawabnya | restorannya |
| **client** | program yang mengirim permintaan, misalnya browser, aplikasi HP, atau `curl` | pembeli |
| **request** | permintaan dari client ke server | pesanan |
| **response** | jawaban dari server ke client | makanan yang diantar |
| **API** | daftar permintaan yang bisa dilayani server, beserta bentuk jawabannya | menu |
| **endpoint** / **route** | satu alamat yang bisa diminta, misalnya `GET /products` | satu menu di daftar |
| **handler** | fungsi yang dijalankan untuk satu route | koki yang memasak menu itu |
| **JSON** | format teks untuk mengirim data, contohnya `{"name":"Kopi","price":20000}` | bahasa yang dipakai di nota |
| **status code** | angka di response yang memberi tahu hasilnya: `200` berhasil, `404` tidak ditemukan, `400` permintaan salah, `500` server error | "pesanan siap" atau "menu habis" |

`curl` adalah program di terminal untuk mengirim request. Kita memakainya sebagai client di sepanjang slide ini.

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
| 22 | Upload satu file | produk bisa punya foto |
| 23 | Upload banyak file | beberapa foto dalam satu request |
| 24 | Pemeriksaan upload sederhana | file yang jelas salah ditolak, nama tidak bentrok |
| 25 | Upload lengkap | batas body, cek isi asli, wajib login, semua atau tidak sama sekali |
| 26 | `r.Static` | gambar yang diunggah bisa dibuka lewat URL |
| 27 | Rakitan dengan tangan (provider) | `main.go` pendek, setiap komponen punya fungsi pembuat |
| 28 | Google Wire | kode rakitan dibuat otomatis |
| 29 | `http.Server` + graceful shutdown | server aman di production |
| 30 | Testing dengan `httptest` | perilaku API dicek otomatis, tanpa database |
| 31 | Pesan error buatan sendiri | `min=8` menjadi kalimat yang bisa dibaca |
| 32 | Paket terjemahan validator | pesan validasi dalam bahasa Inggris atau Indonesia, sesuai `Accept-Language` |
| 33 | Nama field dari tag `json` | key dan kalimat memakai nama yang sama dengan JSON |

Banyak istilah di tabel ini mungkin belum kamu kenal. Tidak apa-apa: setiap istilah dijelaskan saat pertama kali dipakai.

Yang kamu butuhkan: Go 1.26 ke atas dan curl. PostgreSQL (database) baru dipakai mulai langkah 9, dan Redis mulai langkah 11. Langkah 1 sampai 11 membangun API-nya. Langkah 12 sampai 33 membuatnya siap dipakai sungguhan. Catatan: beberapa output di slide ini memakai port 15433 (PostgreSQL) dan 16390 (Redis), karena percobaannya dijalankan di database terpisah. Di komputermu, pakai port bawaan 5432 dan 6379 seperti di `config.yaml`.

## Langkah 1: API paling sederhana

Di langkah ini kamu akan membuat server pertama yang menjawab `GET /ping` dengan `{"message":"pong"}`.

**Kegunaan:** melihat bahwa Go saja, tanpa **library** tambahan (kode siap pakai buatan orang lain), sudah bisa menjadi web server. Ini titik nol yang akan kita perbaiki terus.

Buat folder project, lalu file `main.go`:

```bash
mkdir toko && cd toko
go mod init toko
```

`go mod init toko` membuat file `go.mod`. File ini menandai folder sebagai satu project Go (disebut **module**) bernama `toko`.

```go
package main

import (
	"encoding/json"
	"log"
	"net/http"
)

func main() {
	// "GET /ping": method dan path sekaligus (Go 1.22 ke atas)
	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
	})

	log.Println("listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
```

- `http.HandleFunc("GET /ping", ...)` mendaftarkan **route**: "kalau ada `GET` ke `/ping`, jalankan fungsi ini". Fungsi itu adalah **handler**.
- Handler menerima `w` (tempat menulis response) dan `r` (isi request dari client).
- `w.Header().Set(...)` memberi tahu client bahwa isinya JSON. `json.NewEncoder(w).Encode(...)` menulis JSON-nya.
- `http.ListenAndServe(":8080", nil)` menyalakan server di **port** 8080. Port adalah nomor "pintu" di komputer tempat server menunggu request.

## Langkah 1: jalankan dan coba

Jalankan server di satu terminal. Server akan terus berjalan sampai kamu menekan Ctrl+C. Lalu kirim request dari terminal lain. Opsi `-i` membuat curl ikut mencetak status dan **header** response. Header adalah keterangan tambahan di atas isi response:

```bash
go run .
curl -i localhost:8080/ping
```

```text
HTTP/1.1 200 OK
Content-Type: application/json
Date: Thu, 24 Dec 2026 03:57:42 GMT
Content-Length: 19

{"message":"pong"}
```

Cara membaca output ini:

| Bagian | Artinya |
| --- | --- |
| `200 OK` | route ditemukan dan handler berjalan tanpa error |
| `Content-Type: application/json` | client tahu isinya JSON. Header ini kita tulis sendiri |
| `{"message":"pong"}` | **body** (isi utama response), dari `json.NewEncoder(w).Encode(...)` |

Perhatikan baris pertama: `200 OK` dan body `{"message":"pong"}` adalah tanda server kita bekerja.

**Method** adalah jenis permintaan: `GET` untuk membaca, `POST` untuk menambah, dan seterusnya. Opsi `-X POST` mengganti method-nya. `curl -i -X POST localhost:8080/ping` menjawab `405 Method Not Allowed`, karena route kita hanya untuk `GET`.

## Langkah 1: tapi masih ada kekurangan

Lihat terminal server setelah dua request tadi:

```text
2026/12/24 10:57:41 listening on :8080
```

Hanya ada satu baris dari `log.Println` kita. **Request tidak tercatat sama sekali.** Kalau ada client yang mendapat error, kita tidak akan tahu.

Kekurangan kedua: semuanya kita tulis sendiri, jadi mudah lupa. Sebagai percobaan, baris `w.Header().Set(...)` kami hapus sementara, lalu `curl -i` lagi:

```text
HTTP/1.1 200 OK
Date: Thu, 24 Dec 2026 03:57:49 GMT
Content-Length: 19
Content-Type: text/plain; charset=utf-8

{"message":"pong"}
```

Perhatikan baris `Content-Type: text/plain`. Body-nya tetap JSON, tapi Go menebak isinya teks biasa. Client yang membaca header akan salah paham. Fitur lain yang nanti kita butuhkan juga harus ditulis sendiri: path parameter, validasi, dan middleware (semuanya dijelaskan di langkah-langkah berikutnya).

Di langkah 2 kita pakai **Gin**: JSON cukup satu baris `c.JSON(...)`, header-nya diisi otomatis, dan setiap request tercatat di log.

**Sekarang API kita bisa** menjawab `GET /ping` dengan JSON.

## Langkah 2: pindah ke Gin

Di langkah ini kamu akan mengganti kode langkah 1 dengan **Gin**, framework web paling populer di Go.

**Masalah:** di langkah 1, setiap handler harus menulis header dan mengubah data menjadi JSON sendiri.

**Framework** adalah library besar yang sudah menyediakan kerangka kerja, jadi kita tinggal mengisi bagian yang penting. Gin mengurus header dan JSON dengan satu baris `c.JSON(...)`. Pasang dulu:

```bash
go get github.com/gin-gonic/gin
```

`go get` mengunduh library dan mencatatnya di `go.mod`.

```diff
 package main
 
 import (
-	"encoding/json"
-	"log"
 	"net/http"
+
+	"github.com/gin-gonic/gin"
 )
 
 func main() {
-	// "GET /ping": method dan path sekaligus (Go 1.22 ke atas)
-	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
-		w.Header().Set("Content-Type", "application/json")
-		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
+	r := gin.Default() // sudah termasuk middleware Logger dan Recovery
+
+	r.GET("/ping", func(c *gin.Context) {
+		c.JSON(http.StatusOK, gin.H{"message": "pong"})
 	})
 
-	log.Println("listening on :8080")
-	log.Fatal(http.ListenAndServe(":8080", nil))
+	r.Run(":8080")
 }
```

- `gin.Default()` membuat **router**, yaitu bagian yang mencocokkan setiap request dengan handler-nya. Router ini sudah memasang dua fitur bawaan: **Logger** (mencatat setiap request) dan **Recovery** (kalau kode kita **panic**, yaitu crash di tengah jalan, server tidak ikut mati).
- `r.GET("/ping", ...)` mendaftarkan route. Handler di Gin menerima satu parameter `c *gin.Context`, yang berisi request dan alat untuk menjawabnya.
- `c.JSON(http.StatusOK, gin.H{...})` mengirim status 200 dan body JSON. `gin.H` hanyalah `map[string]any`, singkatan untuk membuat JSON.
- `r.Run(":8080")` menyalakan server di port 8080.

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

Cara membaca satu baris log: waktu, status, lama proses, alamat client (`::1` artinya komputer kamu sendiri), method, lalu path.

Dua hal yang membuktikan pindah ke Gin berhasil:

- Body `{"message":"pong"}` sama dengan langkah 1, dan `curl -i` menunjukkan `Content-Type: application/json; charset=utf-8`. Header itu tidak kita tulis: `c.JSON` yang mengisinya.
- Setiap request muncul di terminal, lengkap dengan status, lama proses, dan path. Di langkah 1, terminal ini kosong.

## Langkah 2: tapi masih ada kekurangan

API ini hanya punya `/ping`. Coba minta data produk:

```bash
curl -i localhost:8080/products
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Thu, 24 Dec 2026 03:57:55 GMT
Content-Length: 18

404 page not found
```

Perhatikan `404 Not Found`: route `/products` belum ada. Log Gin juga mencatatnya sebagai `| 404 | ... | GET "/products"`. Toko butuh daftar produk yang bisa dibaca, ditambah, diubah, dan dihapus. Itu yang kita buat di langkah 3.

**Sekarang API kita bisa** melakukan hal yang sama dengan kode lebih pendek, plus log dan perlindungan dari panic.

## Langkah 3: CRUD produk di memori (1/5)

Di langkah ini kamu akan membuat lima route untuk mengelola produk.

**Masalah:** `/ping` tidak berguna untuk toko. Kita butuh daftar produk yang bisa dibaca, ditambah, diubah, dan dihapus. Empat kegiatan ini disingkat **CRUD** (Create, Read, Update, Delete).

| Istilah baru | Artinya |
| --- | --- |
| **struct** | wadah berisi beberapa data bernama, misalnya `Product` berisi `ID`, `Name`, `Price` |
| **slice** | daftar data di Go, misalnya `[]Product` adalah daftar produk |
| **memori** | tempat program menyimpan data selama program berjalan. Isinya hilang saat program berhenti |
| **path parameter** | bagian alamat yang berubah-ubah, misalnya `2` di `/products/2` |

Untuk sekarang data disimpan di **slice** di memori. Database menyusul di langkah 9.

## Langkah 3: CRUD produk di memori (2/5)

Struct `Product`, data awal, dan daftar route:

```go
package main

import (
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
)

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// data disimpan di memori: hilang setiap kali server dimatikan
var (
	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
	nextID   = int64(3)
)

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}
```

- Tulisan `` `json:"id"` `` di samping field disebut **struct tag**. Tag ini menentukan nama key di JSON (`id`, bukan `ID`).
- Setiap route ditulis dengan method-nya sendiri: `GET` (baca), `POST` (tambah), `PUT` (ubah), `DELETE` (hapus).
- Bagian `:id` di route adalah tempat path parameter. `/products/2` akan cocok dengan `/products/:id`, dengan `id` bernilai `2`.

## Langkah 3: CRUD produk di memori (3/5)

Daftar produk dan fungsi bantu untuk mencari satu produk:

```go
// GET /products?q=ko : cari berdasarkan nama
func listProducts(c *gin.Context) {
	q := strings.ToLower(c.Query("q"))
	out := []Product{} // bukan nil, supaya JSON-nya [] dan bukan null
	for _, p := range products {
		if strings.Contains(strings.ToLower(p.Name), q) {
			out = append(out, p)
		}
	}
	c.JSON(http.StatusOK, out)
}

// findIndex membaca :id lalu mencari posisinya di slice.
// Kalau gagal, response error sudah dikirim dan ok bernilai false.
func findIndex(c *gin.Context) (int, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "id must be a number"})
		return 0, false
	}
	for i, p := range products {
		if p.ID == id {
			return i, true
		}
	}
	c.JSON(http.StatusNotFound, gin.H{"error": "product not found"})
	return 0, false
}
```

- `c.Query("q")` membaca **query string**, yaitu bagian setelah `?` di alamat, misalnya `?q=ko`. Kalau tidak ada, hasilnya string kosong, dan semua produk cocok.
- `c.Param("id")` membaca path parameter. Nilainya selalu teks (string), jadi diubah ke angka dengan `strconv.ParseInt`.
- Kalau id bukan angka, `findIndex` langsung menjawab 400. Kalau produknya tidak ada, ia menjawab 404.

## Langkah 3: CRUD produk di memori (4/5)

```go
func getProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	c.JSON(http.StatusOK, products[i])
}

func createProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	p.ID = nextID // ID ditentukan server, bukan client
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}
```

- `c.ShouldBindJSON(&p)` membaca body JSON dari request lalu mengisinya ke struct `p`. Tanda `&` artinya "isi variabel `p` ini langsung", bukan salinannya.
- `p.ID = nextID`: id ditentukan server, bukan client.
- Produk baru dibalas dengan status **201 Created**, bukan 200. Status yang tepat membantu client tahu apa yang terjadi.

## Langkah 3: CRUD produk di memori (5/5)

```go
func updateProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	i, ok := findIndex(c)
	if !ok {
		return
	}
	p.ID = products[i].ID
	products[i] = p
	c.JSON(http.StatusOK, p)
}

func deleteProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products = append(products[:i], products[i+1:]...)
	c.Status(http.StatusNoContent) // 204: berhasil, tanpa body
}
```

- `updateProduct` membaca body, mencari produknya, lalu menimpa data lama dengan yang baru.
- `deleteProduct` membuang produk dari slice.
- `c.Status(http.StatusNoContent)` mengirim **204** tanpa body: "berhasil, tidak ada yang perlu dikirim balik".

## Langkah 3: jalankan dan coba (1/2)

Jalankan `go run .`, lalu kirim request dari terminal lain. Contoh curl untuk POST:

```bash
curl -i -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

- `-X POST` memilih method POST.
- `-H '...'` menambah header. Di sini kita bilang ke server: "body yang saya kirim adalah JSON".
- `-d '...'` adalah body yang dikirim, yaitu produk baru.
- Tanda `\` di akhir baris artinya perintahnya masih bersambung ke baris berikutnya.

Request lain di slide berikutnya dikirim dengan cara yang sama. Untuk `GET`, cukup `curl -i localhost:8080/products`.

## Langkah 3: jalankan dan coba (2/2)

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

Yang membuktikan CRUD bekerja:

- POST menjawab 201 dengan id baru (`3`).
- PUT mengubah produk yang sama (id tetap `3`).
- `DELETE /products/2` pertama menjawab 204, dan yang kedua 404, karena produknya memang sudah terhapus.

## Langkah 3: tapi masih ada kekurangan

Pertama, lihat baris terakhir tabel tadi: produk tanpa nama dengan harga minus, `{"name":"","price":-5}`, tetap disimpan dengan **201**.

Kedua, coba restart server. Tambah Susu, matikan server dengan Ctrl+C, jalankan lagi, lalu baca ulang:

| Kapan | Request | Response |
| --- | --- | --- |
| sebelum restart | `POST /products` `{"name":"Susu","price":18000}` | `{"id":3,"name":"Susu","price":18000}` |
| sebelum restart | `GET /products` | `[{"id":1,...Kopi...},{"id":2,...Teh...},{"id":3,"name":"Susu","price":18000}]` |
| setelah restart | `GET /products` | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

Susu hilang. Slice hanya hidup di memori program, jadi ikut hilang saat program berhenti.

Ketiga, yang paling berbahaya: kalau banyak request datang bersamaan, data bisa rusak **tanpa error apa pun**. Kita buktikan di slide berikutnya.

| Kekurangan | Diperbaiki di |
| --- | --- |
| data rusak saat banyak request bersamaan | langkah 4 |
| input salah diterima | langkah 5 |
| data hilang saat restart | langkah 9 |

**Sekarang API kita bisa** CRUD produk, tapi datanya belum aman.

## Langkah 4: masalah data race (1/2)

Di langkah ini kamu akan melihat data rusak saat banyak request datang sekaligus, lalu memperbaikinya dengan kunci.

**Masalah:** Gin menjalankan setiap request di **goroutine** sendiri. Goroutine adalah "pekerja" kecil di Go yang bisa jalan bersamaan dengan pekerja lain. Jadi banyak request bisa diproses **bersamaan**. Di langkah 3, semuanya membaca dan menulis `products` dan `nextID` yang sama tanpa pengaman.

Kalau dua goroutine mengubah data yang sama pada saat yang sama, hasilnya bisa kacau. Ini disebut **data race**. Bayangkan dua kasir menulis di satu buku nota yang sama di baris yang sama.

Kita buktikan dengan **race detector**, alat bawaan Go yang mendeteksi data race. Jalankan server dengan `-race`, lalu kirim 50 POST sekaligus dari terminal lain:

```bash
go run -race .

for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
curl -s localhost:8080/products | jq length
```

- Tanda `&` di akhir baris curl menjalankan request di latar belakang, jadi ke-50 request terkirim hampir bersamaan. `wait` menunggu semuanya selesai.
- `jq length` menghitung jumlah produk di JSON. `jq` adalah program kecil untuk membaca JSON di terminal (perlu dipasang terpisah).

## Langkah 4: masalah data race (2/2)

Seharusnya ada 2 + 50 = **52** produk. Hasil di mesin kami (angkanya bisa berbeda setiap kali dicoba):

| Versi | `jq length` | Peringatan `WARNING: DATA RACE` di log |
| --- | --- | --- |
| Langkah 3 (tanpa pengaman) | 44 | 7 |
| Langkah 4 (dengan mutex) | 52 | 0 |

Perhatikan baris langkah 3: hanya 44 produk, dan ada 7 peringatan. Artinya **8 produk hilang** tanpa satu pun error di response. Penyebabnya: dua request membaca `nextID` yang sama, lalu saling menimpa saat `append`.

```anim
{
  "title": "Dua request menulis data yang sama tanpa pengaman",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "data", "label": "`products`", "sub": "`nextID`"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "data", "id": "ra", "label": "baca `nextID`"},
    {"from": "b", "to": "data", "id": "rb", "label": "baca `nextID`"},
    {"from": "a", "to": "data", "id": "wa", "label": "`append`"},
    {"from": "b", "to": "data", "id": "wb", "label": "`append`"},
    {"from": "data", "to": "data", "id": "lost", "label": "1 produk hilang"}
  ],
  "steps": [
    {"nodes": ["a", "b"], "text": "Gin menjalankan setiap request di goroutine sendiri, jadi request A dan B diproses bersamaan."},
    {"nodes": ["a", "data"], "edges": ["ra"], "token": {"edge": "ra", "label": "A"}, "text": "Request A membaca `nextID`."},
    {"nodes": ["b", "data"], "edges": ["rb"], "token": {"edge": "rb", "label": "B"}, "text": "Request B membaca `nextID` yang sama, sebelum A selesai."},
    {"nodes": ["a", "data"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "Request A menambah produknya dengan `append`."},
    {"nodes": ["b", "data"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "Request B juga `append`, dan keduanya saling menimpa."},
    {"nodes": ["data"], "edges": ["lost"], "text": "Satu produk hilang tanpa satu pun error di response; di percobaan tadi, 8 produk hilang."}
  ]
}
```

## Langkah 4: pasang sync.RWMutex (1/2)

Solusinya adalah **mutex** (singkatan dari *mutual exclusion*), yaitu kunci untuk data. Seperti kunci kamar pas di toko baju: selama satu orang di dalam, yang lain menunggu di luar.

`sync.RWMutex` adalah mutex dengan dua jenis kunci: hanya satu goroutine yang boleh **menulis** dalam satu waktu, tetapi banyak goroutine boleh **membaca** bersamaan.

```diff
 	"strings"
+	"sync"
 
@@ ... @@
 var (
+	mu       sync.RWMutex // menjaga products dan nextID
 	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
@@ ... @@
 	q := strings.ToLower(c.Query("q"))
+	mu.RLock() // RLock: banyak pembaca boleh bersamaan
+	defer mu.RUnlock()
 	out := []Product{} // bukan nil, supaya JSON-nya [] dan bukan null
@@ ... @@
 // Kalau gagal, response error sudah dikirim dan ok bernilai false.
+// Pemanggil wajib sudah memegang mu.
 func findIndex(c *gin.Context) (int, bool) {
```

- `mu` adalah kunci untuk `products` dan `nextID`.
- `RLock`/`RUnlock` untuk handler yang hanya membaca, misalnya `list`.
- `findIndex` tidak mengunci sendiri. Yang memanggilnya harus sudah memegang `mu`.

## Langkah 4: pasang sync.RWMutex (2/2)

Handler lainnya:

```diff
 func getProduct(c *gin.Context) {
+	mu.RLock()
+	defer mu.RUnlock()
 	i, ok := findIndex(c)
@@ ... @@
 	}
+	mu.Lock() // Lock: hanya satu penulis, pembaca menunggu
+	defer mu.Unlock()
 	p.ID = nextID // ID ditentukan server, bukan client
@@ ... @@
 	}
+	mu.Lock() // kunci setelah body dibaca: client lambat tidak menahan yang lain
+	defer mu.Unlock()
 	i, ok := findIndex(c)
@@ ... @@
 func deleteProduct(c *gin.Context) {
+	mu.Lock()
+	defer mu.Unlock()
 	i, ok := findIndex(c)
```

- `get` hanya membaca, jadi memakai `RLock`/`RUnlock`.
- `Lock`/`Unlock` untuk handler yang mengubah data (`create`, `update`, `delete`).
- `defer` artinya "jalankan ini saat fungsi selesai". Jadi kunci pasti dibuka walaupun fungsi berhenti di tengah (misalnya `return` setelah 404).

## Langkah 4: jalankan dan coba

Ulangi percobaan yang sama persis (`go run -race .` lalu 50 POST bersamaan) dengan kode langkah 4. Hasil `jq length`:

```text
52
```

Log server tidak berisi satu pun `WARNING: DATA RACE`. Dua hal ini buktinya:

- `52` = 2 produk awal + 50 POST. Tidak ada yang hilang.
- Race detector memantau setiap akses ke memori. Kalau tidak ada peringatan, berarti tidak ada dua goroutine yang menyentuh `products` bersamaan tanpa kunci.

## Langkah 4: tapi masih ada kekurangan

Data sudah aman dari race, tapi isinya masih bisa berisi data yang tidak masuk akal. Masih dengan kode langkah 4:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"","price":-5}'
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

`-s` membuat curl tidak mencetak keterangan proses. `-w ' [%{http_code}]\n'` membuat curl mencetak status di akhir, di dalam kurung siku.

```text
{"id":3,"name":"","price":-5} [201]
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"","price":-5}] [200]
```

- Perhatikan `[201]` di baris pertama: produk tanpa nama dengan harga −5 diterima. Di baris kedua, produk itu ikut tampil di daftar produk untuk semua orang.
- Error juga hanya berupa teks: `{"error":"product not found"}`, `{"error":"invalid JSON body"}`. Tidak ada kode error yang bisa diperiksa oleh program client. Client juga tidak tahu field mana yang salah.

Di langkah 5 kita tambahkan **validasi input** (pemeriksaan isi data sebelum disimpan) dan satu bentuk error untuk semua response.

**Sekarang API kita bisa** melayani banyak request bersamaan tanpa kehilangan data.

## Langkah 5: validasi input (1/4)

Di langkah ini kamu akan menolak input yang salah, dan membuat semua error punya bentuk yang sama.

**Masalah:** di langkah 3, `{"name":"","price":-5}` tetap disimpan. Selain itu, error dikirim sebagai teks biasa, jadi client sulit membedakan jenis error.

Solusinya ada dua:

1. Struct **khusus input**, dengan tag `binding` yang berisi aturan. Gin memeriksa aturan itu otomatis saat `ShouldBindJSON` (untuk body) atau `ShouldBindQuery` (untuk query string).
2. Satu **bentuk error** untuk semua response: `{"error": {"code", "message"}}`. `code` adalah kode pendek untuk dibaca program, `message` adalah pesan untuk dibaca manusia.

```go
// ProductInput: hanya field yang boleh dikirim client, lengkap dengan aturannya
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}
```

- `binding:"required,min=2,max=100"`: nama wajib ada, panjangnya 2 sampai 100 karakter.
- `binding:"required,gt=0"`: harga wajib ada dan harus lebih besar dari 0.
- `form:"limit,default=10"`: `?limit=` dibaca dari query string, dan bernilai 10 kalau tidak dikirim. `limit` adalah jumlah maksimal produk yang dikembalikan.

Client tidak bisa lagi mengirim `id`, karena field itu tidak ada di `ProductInput`.

## Langkah 5: validasi input (2/4)

Dua fungsi bantu untuk mengirim error:

```go
// fail: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func fail(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: error dari ShouldBind... diubah menjadi daftar field yang salah
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) { // bukan error validasi: JSON rusak, tipe salah, dll.
		fail(c, http.StatusBadRequest, "bad_request", "invalid request")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}
```

- `fail` mengirim error dengan bentuk `{"error": {"code", "message"}}`. Semua error memakai fungsi ini.
- `failBind` dipakai kalau `ShouldBind...` gagal. Ada dua kemungkinan: JSON-nya rusak (jawab `bad_request`), atau aturan `binding` tidak terpenuhi (jawab `validation_failed`).
- Untuk kemungkinan kedua, errornya bertipe `validator.ValidationErrors`, berisi satu `FieldError` per aturan yang gagal. Dari situ kita ambil nama field dan aturannya, lalu kirim ke client sebagai `fields`.

## Langkah 5: validasi input (3/4)

Handler `create` sekarang membaca `ProductInput`, lalu menyusun `Product` sendiri:

```go
func createProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // Lock: hanya satu penulis, pembaca menunggu
	defer mu.Unlock()
	p := Product{ID: nextID, Name: strings.TrimSpace(in.Name), Price: in.Price}
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}
```

- Kalau `ShouldBindJSON` gagal, handler memanggil `failBind` lalu berhenti (`return`). Data tidak disimpan.
- `strings.TrimSpace` membuang spasi di awal dan akhir nama.

## Langkah 5: validasi input (4/4)

Handler `update` memakai cara yang sama:

```go
func updateProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // kunci setelah body dibaca: client lambat tidak menahan yang lain
	defer mu.Unlock()
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products[i].Name = strings.TrimSpace(in.Name)
	products[i].Price = in.Price
	c.JSON(http.StatusOK, products[i])
}
```

- `listProducts` memakai `ShouldBindQuery(&q)` dengan cara yang sama, dan `findIndex` memakai `fail(...)` untuk 400 dan 404.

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

Cara membaca baris pertama: `fields` berisi `"name":"required"` (nama wajib diisi) dan `"price":"gt=0"` (harga harus lebih dari 0). Jadi client tahu persis field mana yang salah.

Perhatikan `price: 0` gagal di aturan `required`, bukan `gt=0`. Untuk angka, `required` menolak nilai nol. Daftar aturan lengkap ada di [Golang Gin Validation](#gin-validation--pengantar).

Catatan: `required` dan `gt=0` masih **kode aturan**, bukan kalimat. Di langkah 31 sampai 33 kode ini kita ubah menjadi kalimat yang siap ditampilkan, dalam bahasa Inggris atau Indonesia.

Bandingkan dengan langkah 4: input `{"name":"","price":-5}` yang dulu 201 sekarang **400**. Input yang benar tetap 201, dan spasi di `"  Susu  "` sudah dibuang.

## Langkah 5: tapi masih ada kekurangan

Semua response sudah benar. Kekurangannya ada di **kode**. Kita pakai `grep`, perintah untuk mencari teks di file, untuk menemukan baris yang menyentuh slice `products` secara langsung (`-n` ikut mencetak nomor baris):

```bash
grep -nE 'range products|products\[i\]|append\(products' main.go
```

```text
83:	for _, p := range products {
103:	for i, p := range products {
119:	c.JSON(http.StatusOK, products[i])
132:	products = append(products, p)
148:	products[i].Name = strings.TrimSpace(in.Name)
149:	products[i].Price = in.Price
150:	c.JSON(http.StatusOK, products[i])
160:	products = append(products[:i], products[i+1:]...)
```

Angka di depan setiap baris adalah nomor barisnya. Ada delapan baris, tersebar di **enam fungsi** (`listProducts`, `findIndex`, `getProduct`, `createProduct`, `updateProduct`, `deleteProduct`). Ditambah lagi `mu.Lock` di lima tempat.

- Kalau data pindah ke PostgreSQL (langkah 9), semua fungsi itu harus ditulis ulang.
- Route, **aturan bisnis** (aturan toko, misalnya "nama produk dirapikan dulu"), dan penyimpanan data bercampur di satu file 162 baris.

Di langkah 6 sampai 8 kita pisahkan kode itu menjadi beberapa lapisan, mulai dari penyimpanan data.

**Sekarang API kita bisa** menolak input yang salah dan selalu membalas error dengan bentuk yang sama.

## Langkah 6: memecah main.go, mulai dari data

Di langkah ini kamu akan memindahkan penyimpanan data keluar dari `main.go`, ke folder sendiri.

**Masalah:** `main.go` sekarang 162 baris dan mencampur semuanya: route, aturan bisnis, dan penyimpanan data. Seperti yang terlihat dari `grep` tadi, kalau data pindah ke PostgreSQL, hampir semua fungsi harus ditulis ulang.

Kita akan memecahnya menjadi **tiga lapisan**, masing-masing dengan satu tugas. Seperti restoran: pelayan, koki, dan gudang punya tugas masing-masing.

| Lapisan | Tugas | Tidak boleh tahu soal | Di restoran |
| --- | --- | --- | --- |
| `handler` | baca request, kirim response | database | pelayan |
| `service` | aturan bisnis (misalnya merapikan nama) | HTTP dan Gin | koki |
| `repository` | simpan dan ambil data | HTTP dan aturan bisnis | gudang |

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

- Di Go, satu folder berisi file `.go` disebut **package**. `model` dan `repository` adalah dua package baru.
- Folder `internal/` hanya bisa di-import (dipakai) dari dalam module `toko` sendiri.
- Package di-import dengan nama module di depan: `toko/internal/model`.

## Langkah 6: model

Semua struct pindah ke satu package, ditambah satu error bersama:

```go
package model

import "errors"

// Product: data produk yang disimpan dan dikirim ke client
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// ProductInput: hanya field yang boleh dikirim client, lengkap dengan aturannya
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound dipakai semua lapisan untuk "produk tidak ada"
var ErrNotFound = errors.New("product not found")
```

- Isinya sama dengan struct di langkah 5, hanya pindah tempat.
- `ErrNotFound` adalah error yang sudah disiapkan sejak awal, dengan nama tetap. Repository memakainya untuk bilang "produk tidak ada" tanpa tahu soal HTTP. Nanti `main.go` yang mengubahnya menjadi 404.

## Langkah 6: repository sebagai interface

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: cara menyimpan produk. Service hanya mengenal interface ini,
// jadi tempat penyimpanannya (memori, PostgreSQL) bisa diganti tanpa mengubah service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
}
```

**Interface** adalah daftar kemampuan, tanpa isi kodenya. Seperti lowongan kerja "bisa menyimpan dan mencari produk": siapa pun yang bisa melakukan lima hal ini boleh dipakai. Setiap kemampuan disebut **method**, yaitu fungsi yang menempel pada sebuah tipe.

Inilah kunci pemecahan ini. **Kode yang memakai repository hanya mengenal interface ini.** Di langkah 9, kita cukup membuat implementasi baru (kode yang benar-benar mengerjakan lima method itu) untuk PostgreSQL, tanpa mengubah kode pemakainya.

Setiap method menerima `ctx context.Context`. **Context** adalah "catatan" yang ikut dibawa selama satu request. Salah satu isinya: tanda bahwa client sudah pergi. Handler mengisinya dengan `c.Request.Context()`, supaya query bisa dibatalkan kalau client sudah pergi. Penjelasan lengkapnya ada di [Golang Gin: Context & Goroutine](#gin--context).

## Langkah 6: repository memori (1/4)

Isi slice dan mutex dari langkah 5 pindah ke sini. Bedanya, sekarang keduanya menjadi **field** (isi) struct `memoryRepo`, bukan **variabel global** (variabel di luar fungsi yang bisa dipakai dan diubah dari mana saja):

```go
package repository

import (
	"context"
	"strings"
	"sync"

	"toko/internal/model"
)

// memoryRepo: isi main.go langkah 5 (slice + mutex), sekarang di balik interface
type memoryRepo struct {
	mu       sync.RWMutex
	products []model.Product
	nextID   int64
}

func NewMemory() ProductRepository {
	return &memoryRepo{
		products: []model.Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}},
		nextID:   3,
	}
}

```

- `NewMemory` membuat repository baru. Hasilnya bertipe interface `ProductRepository`, jadi pemakainya tidak perlu tahu struct `memoryRepo`.

## Langkah 6: repository memori (2/4)

```go
func (r *memoryRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	needle := strings.ToLower(q)
	out := []model.Product{}
	for _, p := range r.products {
		if len(out) == limit {
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
	}
	return out, nil
}
```

- `func (r *memoryRepo) List(...)` adalah method `List` milik `memoryRepo`. Isinya sama dengan `listProducts` di langkah 5, tapi memakai `r.mu` dan `r.products`.
- `List` memakai kunci baca (`RLock`), lalu berhenti saat jumlah hasil sudah sama dengan `limit`.

## Langkah 6: repository memori (3/4)

```go
// index mencari posisi produk; -1 kalau tidak ada. Pemanggil memegang r.mu.
func (r *memoryRepo) index(id int64) int {
	for i, p := range r.products {
		if p.ID == id {
			return i
		}
	}
	return -1
}

func (r *memoryRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	i := r.index(id)
	if i < 0 {
		return model.Product{}, model.ErrNotFound
	}
	return r.products[i], nil
}
```

- `index` mencari posisi produk di slice, atau `-1` kalau tidak ada.
- `Get` mengembalikan `model.ErrNotFound` kalau produknya tidak ada.

## Langkah 6: repository memori (4/4)

```go
func (r *memoryRepo) Create(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = r.nextID
	r.nextID++
	r.products = append(r.products, *p)
	return nil
}

func (r *memoryRepo) Update(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(p.ID)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products[i] = *p
	return nil
}

func (r *memoryRepo) Delete(ctx context.Context, id int64) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(id)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products = append(r.products[:i], r.products[i+1:]...)
	return nil
}
```

- `Create`, `Update`, dan `Delete` memakai kunci tulis (`Lock`), sama seperti langkah 4.
- Repository mengembalikan **error**, bukan mengirim response. Ia tidak tahu soal Gin sama sekali.

## Langkah 6: main.go memakai repository (1/3)

Variabel global `mu`, `products`, dan `nextID` diganti satu variabel `repo`:

```go
package main

import (
	"errors"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"toko/internal/model"
	"toko/internal/repository"
)

// repo: tempat menyimpan produk. Slice dan mutex sekarang ada di dalamnya.
var repo = repository.NewMemory()

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}
```

- `var repo = repository.NewMemory()` membuat repository memori. Semua handler memakai `repo` ini.
- Struct tidak lagi ditulis di `main.go`. Namanya sekarang diawali nama package: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Langkah 6: main.go memakai repository (2/3)

Dua fungsi bantu baru, di samping `fail` dan `failBind` yang tidak berubah:

```go
// failErr: error dari repository diubah menjadi status HTTP
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // detailnya hanya masuk log, tidak dikirim ke client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}
```

```go
// paramID membaca :id. Kalau bukan angka, response 400 sudah dikirim.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
		return 0, false
	}
	return id, true
}
```

- `failErr` adalah satu-satunya tempat yang mengubah error dari repository menjadi status HTTP: `ErrNotFound` menjadi 404, error lain menjadi 500. `errors.Is` memeriksa "apakah error ini `ErrNotFound`?".
- Untuk error 500, detailnya hanya dicatat lewat `c.Error`, tidak dikirim ke client, karena bisa berisi informasi internal server.
- `paramID` menggantikan `findIndex`. Ia hanya membaca id. Mencari produk sekarang tugas repository.

## Langkah 6: main.go memakai repository (3/3)

```go
func getProduct(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := repo.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func createProduct(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := repo.Create(c.Request.Context(), &p); err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}
```

Pola setiap handler sama:

1. Baca input (`paramID` atau `ShouldBindJSON`).
2. Panggil `repo` (`repo.Get`, `repo.Create`).
3. Ubah hasilnya menjadi response. Kalau ada error, serahkan ke `failErr`.

Handler tidak lagi memegang mutex. `listProducts`, `updateProduct`, dan `deleteProduct` berubah dengan cara yang sama.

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

Response-nya sama persis dengan langkah 5. Memang begitu tujuannya: kita merapikan susunan kode **tanpa mengubah perilaku**. Perhatikan `DELETE /products/2` yang kedua menjawab 404: repository benar-benar menghapus produknya.

## Langkah 6: tapi masih ada kekurangan

Penyimpanan sudah pindah. Sekarang cari aturan bisnis "rapikan nama":

```bash
grep -n 'TrimSpace' main.go
```

```text
107:	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
125:	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
```

Ada dua baris hasil. Artinya aturan yang sama ditulis **dua kali**: di handler `createProduct` (baris 101-113) dan `updateProduct` (baris 115-131).

- Kalau aturannya berubah, kita harus ingat mengubah keduanya.
- Aturan ini juga tidak bisa dipakai tanpa Gin, karena letaknya di dalam handler.

Di langkah 7 aturan bisnis pindah ke lapisan **service**.

**Sekarang API kita bisa** menyimpan data lewat repository, sehingga tempat penyimpanannya bisa diganti tanpa menyentuh handler.

## Langkah 7: service

Di langkah ini kamu akan memindahkan aturan bisnis dari handler ke lapisan **service**.

**Masalah:** handler `createProduct` dan `updateProduct` masih memegang aturan bisnis: merapikan nama dengan `strings.TrimSpace`, lalu menyusun `model.Product`. Aturan seperti ini tidak ada hubungannya dengan HTTP, dan nanti akan bertambah (misalnya cache Redis di langkah 11).

Aturan bisnis pindah ke lapisan baru, `internal/service/product.go`:

```go
package service

import (
	"context"
	"strings"

	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: aturan bisnis produk. Tidak tahu apa-apa soal HTTP atau Gin.
type ProductService struct {
	repo repository.ProductRepository
}

func NewProductService(repo repository.ProductRepository) *ProductService {
	return &ProductService{repo: repo}
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.Limit)
}

func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, error) {
	return s.repo.Get(ctx, id)
}
```

- `ProductService` menyimpan repository di field `repo`.
- `List` dan `Get` cukup meneruskan permintaan ke repository.

Service menerima repository lewat parameter `NewProductService`, bukan membuatnya sendiri. Pola ini disebut **dependency injection**: barang yang dibutuhkan (dependency) diberikan dari luar. Seperti koki yang menerima bahan dari gudang, bukan menanam sayur sendiri. Kita akan terus memakai pola ini, sampai rakitan seluruh aplikasi di langkah 27 dan 28.

## Langkah 7: service (2/2)

```go
func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	return s.repo.Delete(ctx, id)
}
```

- `strings.TrimSpace` sekarang ada di sini, di `Create` dan `Update`. Kalau aturannya berubah, cukup ubah di service.
- Service mengembalikan produk dan error. Ia tidak mengirim response.

Sekarang service masih tipis, karena hanya merapikan nama lalu meneruskan ke repository. Itu tidak apa-apa. Di langkah 11, logika cache Redis akan masuk ke sini.

## Langkah 7: main.go memakai service (1/2)

```diff
 	"toko/internal/repository"
+	"toko/internal/service"
 )
 
-// repo: tempat menyimpan produk. Slice dan mutex sekarang ada di dalamnya.
-var repo = repository.NewMemory()
+// svc: aturan bisnis produk. Repository diberikan dari luar lewat parameter.
+var svc = service.NewProductService(repository.NewMemory())
 
@@ ... @@
 
-// failErr: error dari repository diubah menjadi status HTTP
+// failErr: error dari service diubah menjadi status HTTP
 func failErr(c *gin.Context, err error) {
@@ ... @@
 	}
-	out, err := repo.List(c.Request.Context(), q.Q, q.Limit)
+	out, err := svc.List(c.Request.Context(), q)
 	if err != nil {
@@ ... @@
 	}
-	p, err := repo.Get(c.Request.Context(), id)
+	p, err := svc.Get(c.Request.Context(), id)
 	if err != nil {
```

- Baris `-` adalah kode lama, baris `+` adalah kode baru.
- `repo` diganti `svc`. Repository dibuat lalu langsung diberikan ke service.
- Handler sekarang memanggil `svc.List` dan `svc.Get`, bukan `repo.List` dan `repo.Get`.

## Langkah 7: main.go memakai service (2/2)

```diff
 	}
-	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
-	if err := repo.Create(c.Request.Context(), &p); err != nil {
+	p, err := svc.Create(c.Request.Context(), in)
+	if err != nil {
 		failErr(c, err)
@@ ... @@
 	}
-	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
-	if err := repo.Update(c.Request.Context(), &p); err != nil {
+	p, err := svc.Update(c.Request.Context(), id, in)
+	if err != nil {
 		failErr(c, err)
@@ ... @@
 	}
-	if err := repo.Delete(c.Request.Context(), id); err != nil {
+	if err := svc.Delete(c.Request.Context(), id); err != nil {
 		failErr(c, err)
```

- `strings.TrimSpace` dan penyusunan `model.Product` hilang dari handler. Handler hanya membaca input, memanggil service, lalu mengirim response.

```anim
{
  "title": "Satu request melewati handler, service, dan repository",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"}
  ],
  "edges": [
    {"from": "client", "to": "h", "label": "`POST /products`"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "svc", "dashed": true},
    {"from": "svc", "to": "h", "dashed": true},
    {"from": "h", "to": "client", "label": "201", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>h"], "token": {"edge": "client>h", "label": "JSON"}, "text": "Client mengirim `POST /products` dengan nama `\"  Susu  \"`."},
    {"nodes": ["h"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "input"}, "text": "Handler hanya membaca input, lalu memanggil service."},
    {"nodes": ["svc"], "text": "Service merapikan nama dengan `strings.TrimSpace`, lalu menyusun `model.Product`."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "produk"}, "text": "Repository menyimpan produk itu."},
    {"nodes": ["svc", "h"], "edges": ["repo>svc", "svc>h"], "token": {"edge": "svc>h", "label": "produk"}, "text": "Service mengembalikan produk dan error ke handler; ia tidak mengirim response."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "Handler mengirim response: 201 `{\"id\":3,\"name\":\"Susu\",\"price\":18000}`."}
  ]
}
```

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

Perhatikan baris pertama: spasi di nama `"  Susu  "` tetap dibuang (`"Susu"` di response). Bedanya, sekarang service yang membuangnya. `grep -n 'TrimSpace' main.go` tidak menemukan apa-apa lagi.

## Langkah 7: tapi masih ada kekurangan

Cari variabel `svc`, lalu hitung jumlah baris `main.go` dengan `wc -l`:

```bash
grep -n 'var svc' main.go
wc -l main.go
```

```text
18:var svc = service.NewProductService(repository.NewMemory())
144 main.go
```

- Baris 18: `svc` adalah **variabel global**. Ia dibuat saat program mulai dan selalu memakai repository memori. Lima handler memakainya langsung (`svc.List`, `svc.Get`, ...). Untuk mengetes handler dengan data lain, atau memakai PostgreSQL nanti, baris itu harus diubah.
- `main.go` masih 144 baris: route, lima handler, dan fungsi bantu error ada di satu file.

Di langkah 8 handler pindah ke package sendiri, dan service diberikan lewat parameter, bukan variabel global.

**Sekarang API kita bisa** menaruh aturan bisnis di satu tempat yang tidak tahu soal HTTP.

## Langkah 8: package handler

Di langkah ini kamu akan memindahkan handler ke package sendiri, sehingga `main.go` tinggal merakit.

**Masalah:** `main.go` masih berisi semua handler, ditambah variabel global `svc`. Variabel global bisa diubah dari mana saja, dan sulit diganti dengan yang lain (misalnya saat **testing**, yaitu mengecek kode secara otomatis).

Handler pindah ke `internal/handler/product.go`, sebagai **method** dari struct `ProductHandler`. Service tidak lagi global, tapi disimpan di field `svc`:

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// ProductHandler: hanya urusan HTTP (baca request, kirim response).
// Pekerjaan sebenarnya diserahkan ke service.
type ProductHandler struct {
	svc *service.ProductService
}

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

// Register memasang semua route produk di router
func (h *ProductHandler) Register(r gin.IRouter) {
	g := r.Group("/products")
	g.GET("", h.list)
	g.GET("/:id", h.get)
	g.POST("", h.create)
	g.PUT("/:id", h.update)
	g.DELETE("/:id", h.delete)
}
```

- `NewProductHandler(svc)` menerima service dari luar (dependency injection lagi).
- `Register` memasang semua route produk ke router.
- `r.Group("/products")` membuat awalan bersama, jadi route di dalamnya cukup ditulis `""` dan `"/:id"`.

## Langkah 8: handler menjadi method

```go
func (h *ProductHandler) get(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func (h *ProductHandler) create(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}
```

Isinya sama dengan langkah 7. Bedanya hanya dua:

- Fungsi menjadi method. Tulisan `(h *ProductHandler)` sebelum nama fungsi artinya "method ini milik `ProductHandler`, dan di dalamnya ia disebut `h`". Tanda `*` artinya method ini memakai handler yang asli, bukan salinannya.
- `svc` menjadi `h.svc`, yaitu service yang disimpan di handler.

Handler `list`, `update`, dan `delete` berubah dengan cara yang sama.

`fail`, `failBind`, `failErr`, dan `paramID` pindah apa adanya ke `internal/handler/response.go`.

## Langkah 8: main.go tinggal merakit

`main.go` pindah ke `cmd/api/main.go`. Isinya tinggal merakit lapisan dari bawah ke atas: repository dulu, lalu service yang memakai repository, lalu handler yang memakai service.

```go
package main

import (
	"github.com/gin-gonic/gin"

	"toko/internal/handler"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	// rakit dari bawah ke atas: repository -> service -> handler
	repo := repository.NewMemory()
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(":8080")
}
```

## Langkah 8: struktur folder sekarang

Folder `cmd/` adalah kebiasaan di project Go: setiap program yang bisa dijalankan punya folder sendiri di dalamnya. Struktur sekarang (tulisan di kanan adalah keterangan, bukan bagian dari nama file):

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

Hasilnya masih sama persis dengan langkah 5. Tiga langkah terakhir memang hanya memindahkan kode. Perhatikan perintahnya sekarang `go run ./cmd/api`, karena `main.go` sudah pindah folder.

## Langkah 8: tapi masih ada kekurangan

Strukturnya sudah rapi, tapi datanya masih di memori. Percobaan restart dari langkah 3, diulang dengan kode langkah 8:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"Susu","price":18000}'
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
# Ctrl+C di terminal server, lalu go run ./cmd/api lagi
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
```

```text
{"id":3,"name":"Susu","price":18000} [201]
{"id":3,"name":"Susu","price":18000} [200]
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Perhatikan dua baris terakhir: produk 3 ada sebelum restart (`[200]`), lalu `[404]` setelahnya. Data juga tidak bisa dipakai bersama: kalau kita menjalankan dua server, masing-masing punya slice sendiri.

Di langkah 9 kita tambahkan **PostgreSQL**, sebuah **database** (program khusus untuk menyimpan data secara permanen di disk). Berkat interface `ProductRepository`, cukup satu file repository baru.

**Sekarang API kita bisa** dirakit di satu tempat, dengan setiap lapisan di package-nya sendiri.

## Langkah 9: PostgreSQL + GORM

Di langkah ini kamu akan menyimpan produk di database PostgreSQL, sehingga data tidak hilang saat server mati.

**Masalah:** seperti percobaan di akhir langkah 8, data di memori hilang setiap kali server di-restart, dan tidak bisa dipakai bersama oleh lebih dari satu server.

| Istilah baru | Artinya |
| --- | --- |
| **tabel**, **kolom**, **baris** | database menyimpan data seperti spreadsheet: satu tabel `products`, kolom `id`/`name`/`price`, satu baris per produk |
| **SQL** | bahasa untuk meminta data ke database, misalnya `SELECT * FROM products` |
| **ORM** | library yang menerjemahkan struct Go menjadi SQL, jadi kita tidak perlu menulis SQL sendiri. **GORM** adalah ORM paling populer di Go |
| **driver** | penghubung antara GORM dan satu jenis database (di sini PostgreSQL) |

## Langkah 9: menyiapkan database

Siapkan database `toko` dengan user `toko`. Jalankan perintah SQL ini sebagai **superuser** PostgreSQL (user admin yang boleh membuat user dan database baru, misalnya `postgres`):

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Lalu pasang GORM dan driver PostgreSQL-nya:

```bash
go get gorm.io/gorm gorm.io/driver/postgres
```

Di `model`, `Product` mendapat tag `gorm` supaya GORM tahu bentuk kolomnya:

```diff
 import "errors"
 
-// Product: data produk yang disimpan dan dikirim ke client
+// Product: data produk yang disimpan dan dikirim ke client.
+// Tag gorm dipakai AutoMigrate untuk membuat kolom tabel products.
 type Product struct {
-	ID    int64  `json:"id"`
-	Name  string `json:"name"`
-	Price int64  `json:"price"`
+	ID    int64  `json:"id" gorm:"primaryKey"`
+	Name  string `json:"name" gorm:"size:100;not null"`
+	Price int64  `json:"price" gorm:"not null"`
 }
 
```

- `primaryKey`: `ID` adalah kolom penanda unik setiap baris.
- `size:100;not null`: nama paling panjang 100 karakter dan tidak boleh kosong (`null`).

## Langkah 9: repository GORM (1/3)

File baru `internal/repository/gorm.go`, implementasi kedua dari interface yang sama:

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: ProductRepository yang menyimpan ke PostgreSQL lewat GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: query ikut batal kalau request-nya batal
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}
```

- `NewGorm(db)` menerima koneksi database dari luar, sama seperti `NewMemory` tapi untuk PostgreSQL.
- `WithContext(ctx)`: query ikut batal kalau request-nya batal.
- `Where("name ILIKE ?", ...)`: tanda `?` diisi GORM dengan aman. Jadi tidak ada **SQL injection**, yaitu serangan dengan menyisipkan perintah SQL lewat input.
- `ILIKE` adalah `LIKE` (mencari teks yang mirip) yang tidak membedakan huruf besar/kecil di PostgreSQL.

## Langkah 9: repository GORM (2/3)

```go
func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // error GORM diterjemahkan ke error kita
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM mengisi p.ID dari database
}
```

- `First(&p, id)` mengambil satu produk dengan id itu. Kalau tidak ada, hasilnya error `gorm.ErrRecordNotFound`.
- Error itu kita terjemahkan menjadi `model.ErrNotFound`, supaya handler tetap bisa membalas 404.
- `Create(p)` menyimpan produk. GORM mengisi `p.ID` dengan id dari database.

## Langkah 9: repository GORM (3/3)

```go
func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // tidak ada baris dengan id itu
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

- `RowsAffected` adalah jumlah baris yang berubah atau terhapus.
- `RowsAffected == 0` berarti tidak ada baris dengan id itu, jadi kita kembalikan `ErrNotFound`.

## Langkah 9: main.go membuka database (1/2)

Import baru di `main.go`:

```diff
 
 import (
+	"log"
+	"os"
+
 	"github.com/gin-gonic/gin"
+	"gorm.io/driver/postgres"
+	"gorm.io/gorm"
 
 	"toko/internal/handler"
+	"toko/internal/model"
 	"toko/internal/repository"
 	"toko/internal/service"
```

- `gorm.io/gorm` adalah GORM, dan `gorm.io/driver/postgres` adalah **driver**: penghubung GORM ke PostgreSQL.
- `log` dan `os` dipakai di slide berikutnya.

## Langkah 9: main.go membuka database (2/2)

```diff
 
 func main() {
-	// rakit dari bawah ke atas: repository -> service -> handler
-	repo := repository.NewMemory()
+	// alamat database dari env DATABASE_URL; kalau kosong, pakai default lokal
+	dsn := os.Getenv("DATABASE_URL")
+	if dsn == "" {
+		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+	}
+	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
+	if err != nil {
+		log.Fatalf("open database: %v", err)
+	}
+	// buat tabel products dari struct Product (cukup untuk belajar)
+	if err := db.AutoMigrate(&model.Product{}); err != nil {
+		log.Fatalf("migrate: %v", err)
+	}
+
+	repo := repository.NewGorm(db) // satu-satunya rakitan yang berganti
 	svc := service.NewProductService(repo)
 	h := handler.NewProductHandler(svc)
```

- `dsn` adalah **DSN** (*data source name*): satu baris teks berisi alamat database, user, password, dan nama database.
- `os.Getenv("DATABASE_URL")` membaca **env** (*environment variable*), yaitu pengaturan yang diberikan dari luar program saat dijalankan. Kalau kosong, kita pakai alamat lokal.
- `gorm.Open` membuka koneksi ke database.
- `db.AutoMigrate(&model.Product{})` membuat tabel `products` dari struct `Product` kalau tabelnya belum ada. Perubahan bentuk tabel seperti ini disebut **migration**.

## Langkah 9: yang tidak berubah

Bandingkan seluruh folder langkah 8 dan 9 dengan `diff -rq` (perintah yang hanya menyebut file mana yang berbeda):

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

Perhatikan: tidak ada satu pun file di `handler/` atau `service/` dalam daftar itu. Artinya `handler` dan `service` **tidak berubah satu baris pun**. Inilah hasil dari interface di langkah 6.

## Langkah 9: jalankan dan coba

```bash
go run ./cmd/api
```

PostgreSQL harus sudah berjalan. Kalau database kamu tidak di `localhost:5432` (5432 adalah port bawaan PostgreSQL), isi env `DATABASE_URL` dengan alamatnya. Tabelnya kosong di awal:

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

Tabel yang dibuat `AutoMigrate`, dilihat dengan perintah `\d products` di `psql` (program terminal untuk PostgreSQL):

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

Bukti datanya benar-benar di PostgreSQL, bukan di memori:

- Tabel kosong di awal (`[]`), karena tidak ada lagi Kopi dan Teh bawaan.
- Setelah restart, Kopi dan Teh **masih ada**. Di langkah 8, produk yang sama hilang.
- Tiga kolom di tabel sama dengan tiga field `Product`.

## Langkah 9: tapi masih ada kekurangan

Pengaturan server (alamat database dan port) masih tertulis di kode:

```bash
grep -n 'postgres://\|Run(' cmd/api/main.go
```

```text
21:		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
38:	r.Run(":8080")
```

Port tidak bisa diganti tanpa mengubah kode. Percobaan: satu server langkah 9 sudah jalan, lalu kami jalankan server kedua dengan `PORT=9090`:

```bash
PORT=9090 go run ./cmd/api
```

```text
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
```

Perhatikan baris kedua: `address already in use` artinya port 8080 sudah dipakai server pertama. `PORT` diabaikan. Server tetap mencoba `:8080`, gagal, lalu keluar.

Alamat database memang bisa diganti lewat `DATABASE_URL`, tapi itu `os.Getenv` yang kita tulis sendiri. Setiap pengaturan baru (Redis, lama cache, dan seterusnya) butuh kode seperti itu lagi.

Di langkah 10 semua pengaturan pindah ke `config.yaml`, dan setiap nilainya bisa ditimpa env.

**Sekarang API kita bisa** menyimpan data secara permanen di PostgreSQL.

## Langkah 10: konfigurasi dengan Viper

Di langkah ini kamu akan memindahkan semua pengaturan dari kode ke file `config.yaml`.

**Masalah:** alamat database dan port masih ditulis di kode. Untuk mengganti port saja kita harus mengubah kode lalu build ulang. Setiap lingkungan juga butuh nilai yang berbeda: laptop kamu, **staging** (server percobaan sebelum rilis), dan **production** (server asli yang dipakai pembeli).

Solusinya: semua pengaturan dipindah ke `config.yaml`, dan setiap nilai bisa ditimpa env tanpa mengubah file. Kita pakai **Viper**, library untuk membaca pengaturan dari file dan env.

```bash
go get github.com/spf13/viper
```

`config.yaml` di folder utama project. **YAML** adalah format file pengaturan yang mudah dibaca: setiap baris berisi `nama: nilai`, dan jarak di depan baris menunjukkan kelompoknya:

```yaml
server:
  addr: ":8080"
  mode: debug # debug atau release
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
```

`mode: debug` membuat Gin mencetak info tambahan untuk belajar. Di production, isi dengan `release`.

## Langkah 10: package config (1/2)

```go
package config

import (
	"fmt"
	"strings"

	"github.com/spf13/viper"
)

// Config: semua pengaturan aplikasi di satu struct.
// Tag mapstructure = nama key di config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}

type DatabaseConfig struct {
	DSN string `mapstructure:"dsn"`
}
```

- Bentuk struct mengikuti bentuk `config.yaml`: `server.addr` menjadi `cfg.Server.Addr`.
- Tag `mapstructure:"..."` memberi tahu Viper nama key di `config.yaml` untuk setiap field.

## Langkah 10: package config (2/2)

```go
// Load membaca file config, lalu env APP_... menimpa nilai yang sama.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // semua env diawali APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	return &cfg, nil
}
```

- `SetConfigFile` dan `ReadInConfig` membaca file `config.yaml`.
- `SetEnvPrefix("APP")` dan `AutomaticEnv()`: env yang diawali `APP_` menimpa nilai di file.
- `SetEnvKeyReplacer` mengubah titik menjadi garis bawah, jadi key `database.dsn` bisa ditimpa env `APP_DATABASE_DSN`.
- `Unmarshal(&cfg)` mengisi struct `Config` dengan semua nilai itu.

## Langkah 10: main.go

```diff
 	"log"
-	"os"
 
@@ ... @@
 
+	"toko/internal/config"
 	"toko/internal/handler"
@@ ... @@
 func main() {
-	// alamat database dari env DATABASE_URL; kalau kosong, pakai default lokal
-	dsn := os.Getenv("DATABASE_URL")
-	if dsn == "" {
-		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+	cfg, err := config.Load("config.yaml")
+	if err != nil {
+		log.Fatalf("config: %v", err)
 	}
-	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
+	gin.SetMode(cfg.Server.Mode)
+
+	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
 	if err != nil {
@@ ... @@
 
-	repo := repository.NewGorm(db) // satu-satunya rakitan yang berganti
+	repo := repository.NewGorm(db)
 	svc := service.NewProductService(repo)
@@ ... @@
 	h.Register(r)
-	r.Run(":8080")
+	r.Run(cfg.Server.Addr)
 }
```

- `config.Load("config.yaml")` membaca pengaturan. Kalau gagal, server berhenti dengan pesan error.
- `os.Getenv` dan DSN bawaan di kode hilang. Semua nilai datang dari `cfg`.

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

Yang membuktikan config bekerja:

- Baris kedua: log Gin menyebut `:9090`. Port berganti tanpa mengubah kode atau file.
- Baris terakhir: tanpa `config.yaml`, server menolak jalan. Ini disengaja. Lebih baik server berhenti dengan pesan jelas daripada jalan dengan pengaturan yang salah.

## Langkah 10: tapi masih ada kekurangan

Setiap `GET /products/1` membaca tabel di PostgreSQL, walaupun datanya sama. Kita hitung dengan statistik bawaan PostgreSQL, yang mencatat berapa kali tabel dibaca. Caranya:

1. Jalankan query di bawah di psql.
2. Kirim 100 request.
3. Tunggu sekitar 10 detik (PostgreSQL memperbarui angkanya tidak langsung).
4. Jalankan query yang sama lagi.

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products';
```

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 261 |
| sesudah 100 GET | 361 |

Perhatikan selisihnya: naik tepat **100**, artinya satu bacaan database untuk setiap request. Produk jarang berubah, tapi yang membacanya bisa ribuan per detik, dan semuanya membebani database.

Di langkah 11 kita simpan produk di **Redis**, supaya request berikutnya tidak perlu ke database.

**Sekarang API kita bisa** diatur lewat file atau env tanpa mengubah kode.

## Langkah 11: cache Redis

Di langkah ini kamu akan menyimpan salinan produk di Redis, supaya GET berikutnya tidak perlu ke database.

**Masalah:** setiap `GET /products/:id` selalu bertanya ke database. Padahal produk jarang berubah, sementara yang membacanya bisa sangat banyak.

| Istilah baru | Artinya |
| --- | --- |
| **cache** | tempat menyimpan salinan data yang sering diminta, supaya bisa diambil lebih cepat. Seperti menu favorit yang sudah disiapkan di etalase, jadi tidak perlu ke gudang |
| **Redis** | database kecil yang menyimpan data di memori, jadi sangat cepat. Cocok untuk cache |
| **key** | nama untuk satu data di Redis, misalnya `product:1` |
| **HIT** / **MISS** | HIT: data ditemukan di cache. MISS: tidak ada di cache, jadi harus ke database |
| **TTL** (*time to live*) | berapa lama data disimpan di cache sebelum dihapus otomatis |
| **data basi** | salinan di cache yang sudah tidak sama dengan data asli di database |

## Langkah 11: pola cache-aside

Kita pakai pola **cache-aside** ("cache di samping database"):

1. Cek Redis dengan key `product:<id>`.
2. Kalau ada (**HIT**), langsung kirim, tanpa ke database.
3. Kalau tidak ada (**MISS**), ambil dari database, simpan ke Redis dengan TTL 60 detik, lalu kirim.
4. Saat produk diubah atau dihapus, hapus key-nya supaya tidak ada data basi.

```anim
{
  "title": "Cache-aside: MISS, lalu HIT, lalu key dihapus",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "id": "get1", "label": "cek key"},
    {"from": "redis", "to": "svc", "id": "miss", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "label": "ambil"},
    {"from": "db", "to": "svc", "label": "produk", "dashed": true},
    {"from": "svc", "to": "redis", "id": "set", "label": "simpan, TTL 60 dtk"},
    {"from": "svc", "to": "redis", "id": "get2", "label": "cek key"},
    {"from": "redis", "to": "svc", "id": "hit", "label": "HIT", "dashed": true},
    {"from": "svc", "to": "redis", "id": "del", "label": "hapus key"}
  ],
  "steps": [
    {"nodes": ["svc", "redis"], "edges": ["get1"], "token": {"edge": "get1", "label": "key"}, "text": "Request pertama: service mengecek Redis dengan key `product:<id>`."},
    {"nodes": ["redis", "svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "Key tidak ada (**MISS**), jadi harus ke database."},
    {"nodes": ["svc", "db"], "edges": ["svc>db", "db>svc"], "token": {"edge": "db>svc", "label": "produk"}, "text": "Service mengambil produk dari database."},
    {"nodes": ["svc", "redis"], "edges": ["set"], "token": {"edge": "set", "label": "produk"}, "text": "Produk disimpan ke Redis dengan TTL 60 detik, lalu dikirim."},
    {"nodes": ["svc", "redis"], "edges": ["get2", "hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "Request berikutnya: key ada (**HIT**), langsung dikirim tanpa ke database."},
    {"nodes": ["svc", "redis"], "edges": ["del"], "token": {"edge": "del", "label": "key"}, "text": "Saat produk diubah atau dihapus, key-nya dihapus supaya tidak ada data basi."}
  ]
}
```

```bash
go get github.com/redis/go-redis/v9
```

Tambahan config: alamat Redis, dan TTL cache:

```diff
 database:
   dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
+redis:
+  addr: "localhost:6379"
+cache:
+  ttl: 60s # berapa lama satu produk disimpan di Redis
```

Penjelasan lengkap pola cache ada di [Konsep Caching](#caching--pengantar).

## Langkah 11: config

`config.go` mendapat dua struct baru, sesuai dua bagian baru di `config.yaml`:

```diff
 	"fmt"
 	"strings"
+	"time"
 
 	"github.com/spf13/viper"
@@ ... @@
 	Server   ServerConfig   `mapstructure:"server"`
 	Database DatabaseConfig `mapstructure:"database"`
+	Redis    RedisConfig    `mapstructure:"redis"`
+	Cache    CacheConfig    `mapstructure:"cache"`
 }
 
@@ ... @@
 type DatabaseConfig struct {
 	DSN string `mapstructure:"dsn"`
+}
+
+type RedisConfig struct {
+	Addr string `mapstructure:"addr"`
+}
+
+type CacheConfig struct {
+	TTL time.Duration `mapstructure:"ttl"` // "60s" otomatis menjadi 60 * time.Second
 }
 
```

## Langkah 11: service (1/3)

Service sekarang memegang client Redis (penghubung ke Redis) dan pengaturan cache:

```go
// ProductService: aturan bisnis produk. Tidak tahu apa-apa soal HTTP atau Gin.
type ProductService struct {
	repo  repository.ProductRepository
	cache *redis.Client
	cfg   config.CacheConfig
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg}
}

func cacheKey(id int64) string {
	return fmt.Sprintf("product:%d", id)
}
```

`cacheKey(1)` menghasilkan key `"product:1"`.

## Langkah 11: service (2/3)

```go
// Get memakai pola cache-aside: cek Redis dulu, kalau tidak ada baru ke database.
// hit bernilai true kalau data datang dari Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
		log.Printf("cache get %s: %v", key, err) // Redis bermasalah: tetap layani dari database
	}

	p, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, false, err
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.cfg.TTL).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return p, false, nil
}
```

- Bagian atas: coba ambil dari Redis. Kalau berhasil, ubah JSON-nya kembali menjadi `Product` (`json.Unmarshal`) lalu kembalikan dengan `hit = true`.
- `redis.Nil` bukan error sungguhan, artinya "key belum ada".
- Kalau Redis mati atau lambat, kita hanya mencatat log lalu tetap mengambil dari database. **Cache tidak boleh membuat API ikut mati.**
- Bagian bawah: ambil dari database, ubah menjadi JSON (`json.Marshal`), lalu simpan ke Redis dengan TTL (`s.cfg.TTL`).
- `Get` sekarang mengembalikan `hit` juga, supaya handler bisa memberi tahu client.

## Langkah 11: service (3/3)

```go
// forget menghapus cache supaya GET berikutnya membaca data terbaru
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		log.Printf("cache del %d: %v", id, err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.forget(ctx, id)
	return nil
}
```

- `forget` menghapus key cache satu produk.
- Setelah update atau delete berhasil di database, `forget` dipanggil. GET berikutnya akan MISS lalu membaca data terbaru.

## Langkah 11: handler

Handler `get` menambahkan header `X-Cache` berisi `HIT` atau `MISS`, supaya kita bisa melihat dari mana datanya:

```diff
 		return
 	}
-	p, err := h.svc.Get(c.Request.Context(), id)
+	p, hit, err := h.svc.Get(c.Request.Context(), id)
 	if err != nil {
 		failErr(c, err)
 		return
 	}
+	status := "MISS"
+	if hit {
+		status = "HIT"
+	}
+	c.Header("X-Cache", status) // memudahkan melihat data datang dari mana
 	c.JSON(http.StatusOK, p)
 }
```

## Langkah 11: main.go

Di `main.go`, client Redis dibuat lalu diteruskan ke service:

```diff
 
 import (
+	"context"
 	"log"
 
 	"github.com/gin-gonic/gin"
+	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
 	"gorm.io/gorm"
@@ ... @@
 	}
 
+	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
+	if err := rdb.Ping(context.Background()).Err(); err != nil {
+		log.Fatalf("redis: %v", err)
+	}
+
 	repo := repository.NewGorm(db)
-	svc := service.NewProductService(repo)
+	svc := service.NewProductService(repo, rdb, cfg.Cache)
 	h := handler.NewProductHandler(svc)
 
```

## Langkah 11: jalankan dan coba (1/2)

Jalankan Redis dan PostgreSQL, lalu `go run ./cmd/api`. Header `X-Cache` terlihat kalau curl memakai `-i`.

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| `PUT /products/1` `{"name":"Kopi Susu","price":25000}` | 200 | | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi Susu","price":25000}` |
| `GET /products/1` | 200 | `HIT` | `{"id":1,"name":"Kopi Susu","price":25000}` |

Cara membaca hasilnya:

- `MISS` lalu `HIT` untuk request yang sama: request pertama mengisi Redis, request kedua dijawab dari Redis.
- Setelah PUT, `MISS` lagi dengan data baru: key lama sudah dihapus, jadi tidak ada data basi.

## Langkah 11: jalankan dan coba (2/2)

Isi Redis setelah GET pertama, dilihat dengan `redis-cli` (program terminal untuk Redis):

| Perintah | Hasil |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000}` |
| `TTL product:1` | `60` |
| `EXISTS product:1` (setelah PUT) | `0` |

- `GET product:1` menunjukkan JSON produk yang disimpan di Redis.
- `TTL product:1` = `60`: sisa waktu simpan dalam detik.
- `EXISTS product:1` = `0` setelah PUT: key-nya sudah dihapus.

Lalu Redis kami matikan. `GET /products/2` tetap membalas **200** dengan `X-Cache: MISS`, dan log mencatat:

```text
cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

`connection refused` artinya Redis tidak bisa dihubungi. Tapi status tetap 200: cache hanya mempercepat, bukan syarat.

## Langkah 11: database jadi lebih ringan

Percobaan hitung bacaan dari langkah 10, diulang dengan kode langkah 11 (Redis dikosongkan dulu dengan `redis-cli flushall`):

| Kode | `total_reads` sebelum | sesudah 100 GET | Naik |
| --- | --- | --- | --- |
| langkah 10 | 261 | 361 | 100 |
| langkah 11 | 362 | 363 | 1 |

Perhatikan kolom "Naik": dari 100 menjadi 1. Hanya request pertama (`MISS`) yang membaca database. 99 request lainnya dijawab Redis.

## Langkah 11: tapi masih ada kekurangan

Cache dihapus saat produk diubah **lewat API**. Bagaimana kalau data diubah langsung di database, misalnya oleh admin lewat psql?

```sql
UPDATE products SET price = 30000 WHERE id = 1;
```

| Kapan | `X-Cache` | Response |
| --- | --- | --- |
| sebelum UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000}` |
| tepat setelah UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000}`, harga lama |
| 60 detik kemudian | `MISS` | `{"id":1,"name":"Kopi","price":30000}` |

Perhatikan baris kedua: harga di database sudah 30000, tapi API masih menjawab 20000 dari cache. Data dari cache bisa **basi** paling lama selama TTL.

Ini harga yang kita terima untuk kecepatan, dan TTL membatasinya 60 detik. Aturannya: ubah data lewat API. Kalau data harus selalu tepat, perkecil TTL-nya.

## Langkah 11: log yang tidak bisa diatur

Kekurangan yang akan kita perbaiki ada di log. Ini log Gin untuk tiga GET (`MISS`, `HIT`, `HIT`):

```text
[GIN] 2026/12/24 - 11:05:53 | 200 |   4.66ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/24 - 11:05:53 | 200 | 453.33µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/24 - 11:05:53 | 200 | 351.304µs |             ::1 | GET      "/products/1"
```

Perhatikan kolom lama proses: request pertama (`MISS`) 4.66ms, dua request berikutnya (`HIT`) di bawah 0.5ms.

Log ini dibuat `Logger` yang dipasang `gin.Default()`. Bentuknya tetap: kita tidak bisa menambah informasi (misalnya ID request) atau mengubah formatnya. Untuk itu kita perlu paham **middleware**, yang dibahas di langkah berikutnya.

Di langkah 12 kita tulis middleware logger sendiri.

**Sekarang API kita bisa** melayani GET produk dari Redis, dan tetap jalan walaupun Redis mati.

## Langkah 12: middleware pertama kita

Di langkah ini kamu akan menulis middleware pertamamu: pencatat log sendiri.

**Middleware** adalah kode yang dijalankan untuk setiap request, sebelum dan sesudah handler. Seperti satpam di pintu restoran: setiap tamu lewat satpam dulu sebelum bertemu pelayan, dan lewat lagi saat pulang.

**Kegunaan:** middleware menaruh kode yang sama untuk **semua** request di satu tempat. Contohnya mencatat log, memberi ID ke request, atau menolak request. Handler tidak perlu tahu apa-apa soal itu.

**Masalah:** selama ini `gin.Default()` sudah memasang dua middleware bawaan: `Logger` (log berwarna di terminal) dan `Recovery` (menangkap panic). Kita memakainya tanpa tahu cara kerjanya, dan tidak bisa mengatur isi log-nya.

Di langkah ini kita menulis **logger sendiri** yang paling sederhana, dengan `log.Printf` biasa:

```go
// Logger mencatat satu baris untuk setiap request: method, path, status, dan lamanya.
func Logger() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now() // 1. jalan SEBELUM handler

		c.Next() // 2. jalankan handler

		// 3. jalan SESUDAH handler: status dan lama proses sudah diketahui
		log.Printf("%s %s -> %d (%v)", c.Request.Method, c.Request.URL.Path, c.Writer.Status(), time.Since(start))
	}
```

Komentar 1, 2, 3 di kode menunjukkan urutan jalannya. Penjelasannya ada di slide berikutnya.

## Langkah 12: cara kerja `c.Next()`

Middleware adalah fungsi `func(c *gin.Context)`, sama seperti handler. Bedanya ada di `c.Next()`:

| Bagian | Kapan jalan | Contoh di `Logger` |
| --- | --- | --- |
| kode **sebelum** `c.Next()` | saat request masuk | catat jam mulai |
| `c.Next()` | jalankan middleware berikutnya dan handler | handler produk bekerja |
| kode **sesudah** `c.Next()` | saat handler sudah selesai | status dan lama proses sudah diketahui |

Karena itu `c.Writer.Status()` (status response) hanya berguna **sesudah** `c.Next()`. Sebelum handler jalan, statusnya belum ada. `time.Since(start)` menghitung lama proses sejak jam mulai.

```anim
{
  "title": "Logger: sebelum dan sesudah c.Next()",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "log", "label": "Logger"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "log", "label": "request"},
    {"from": "log", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "log", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "log"], "edges": ["client>log"], "token": {"edge": "client>log", "label": "request"}, "text": "Request masuk; kode sebelum `c.Next()` mencatat jam mulai."},
    {"nodes": ["log"], "edges": ["log>h"], "token": {"edge": "log>h", "label": "request"}, "text": "`c.Next()` menjalankan middleware berikutnya dan handler."},
    {"nodes": ["h"], "text": "Handler produk bekerja; Logger menunggu di `c.Next()`."},
    {"nodes": ["log"], "edges": ["h>log"], "token": {"edge": "h>log", "label": "selesai"}, "text": "Handler selesai, lalu kode sesudah `c.Next()` jalan."},
    {"nodes": ["log"], "text": "Status dan lama proses sudah diketahui: `c.Writer.Status()` dan `time.Since(start)`."}
  ]
}
```

## Langkah 12: memasang middleware

Di `main.go`, `gin.Default()` diganti `gin.New()` (router kosong), lalu middleware dipasang sendiri dengan `r.Use`:

```diff
 	"toko/internal/config"
 	"toko/internal/handler"
+	"toko/internal/middleware"
 	"toko/internal/model"
 	"toko/internal/repository"
@@ ... @@
 	h := handler.NewProductHandler(svc)
 
-	r := gin.Default()
+	r := gin.New() // kosong, tanpa middleware bawaan
+	// urutan sama dengan gin.Default(): Logger dulu, lalu Recovery
+	r.Use(middleware.Logger(), gin.Recovery())
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

| Cara | Middleware yang terpasang |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | tidak ada, kita pasang sendiri |

- `r.Use(...)` memasang middleware untuk semua route.
- Urutan di `r.Use` penting: yang dipasang lebih dulu berada di **luar**, seperti lapisan bawang. `Logger` di luar `Recovery`, jadi request yang panic tetap tercatat (dengan status 500).
- `r.Use` juga harus dipanggil **sebelum** route didaftarkan.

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

- Setiap baris berisi method, path, status setelah tanda `->`, dan lama proses. Inilah format yang kita tulis di `log.Printf`.
- `GET /nope` juga tercatat walaupun route-nya tidak ada. Middleware yang dipasang dengan `r.Use` (middleware global) ikut jalan untuk request 404.

Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

## Langkah 12: tapi masih ada kekurangan

Dua client berbeda, Budi dan Ani, sama-sama meminta produk yang tidak ada (`-A` mengganti nama aplikasi yang dikirim curl):

```bash
curl -s -A budi localhost:8080/products/99
curl -s -A ani localhost:8080/products/99
```

Log server (baris log GORM disembunyikan):

```text
2026/12/24 11:07:10 GET /products/99 -> 404 (1.913372ms)
2026/12/24 11:07:10 GET /products/99 -> 404 (868.5µs)
```

Kalau Ani melapor "tadi saya dapat 404", baris mana miliknya? **Tidak bisa dibedakan.** Kedua baris sama persis, kecuali lamanya. Log berupa teks bebas seperti ini juga sulit dicari dan diolah program.

Di langkah 13 setiap request diberi **ID** yang juga dikirim ke client, dan log ditulis dengan `slog`.

**Sekarang API kita bisa** menjalankan kode kita sendiri sebelum dan sesudah setiap handler.

## Langkah 13: request ID

Di langkah ini kamu akan memberi setiap request nomor unik, dan menulis log yang rapi.

**Masalah:** log langkah 12 hanya teks biasa. Kalau ada ribuan request per menit dan client melapor "tadi saya dapat error", kita tidak bisa tahu baris log mana miliknya.

Solusinya dua:

1. **Request ID:** setiap request diberi ID unik, seperti nomor antrean. ID dikirim ke client lewat header `X-Request-ID` dan ditulis di log.
2. **Log terstruktur** dengan `log/slog` (bawaan Go): setiap nilai punya nama (`status=404`), jadi mudah dicari dan dibaca program.

```go
// RequestID memberi setiap request sebuah ID. Kalau client sudah mengirim
// header X-Request-ID, ID itu yang dipakai; kalau tidak, dibuat ID acak.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 { // ID dari client tidak dipercaya: batasi panjangnya
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b) // 16 karakter hex
		}
		c.Set("request_id", id)      // untuk logger dan handler
		c.Header("X-Request-ID", id) // untuk client, dipasang SEBELUM c.Next()
		c.Next()
	}
}
```

- Kalau client sudah mengirim `X-Request-ID` (paling panjang 64 karakter), ID itu dipakai. Kalau belum, server membuat ID acak.
- `c.Set("request_id", id)` menitipkan ID di context request, supaya middleware lain bisa membacanya.
- Header dipasang **sebelum** `c.Next()`. Begitu handler menulis body, header sudah terkirim dan tidak bisa ditambah lagi.

## Langkah 13: logger dengan slog

```go
// Logger menulis satu baris log terstruktur (key=value) untuk setiap request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx dan 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // pola route, contoh /products/:id
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"), // diisi middleware RequestID
		)
	}
}
```

- `route` berisi **pola** route (`/products/:id`), bukan alamat aslinya (`/products/2`). Dengan begitu log mudah dikelompokkan per endpoint.
- **Level log** adalah tingkat kepentingan sebuah log. Di sini level mengikuti status: 2xx (berhasil) `INFO`, 4xx (salah client) `WARN`, 5xx (salah server) `ERROR`.
- `c.GetString("request_id")` membaca nilai yang dititipkan `RequestID` lewat `c.Set`.

## Langkah 13: main.go

```diff
 	"context"
 	"log"
+	"log/slog"
+	"os"
 
 	"github.com/gin-gonic/gin"
@@ ... @@
 	h := handler.NewProductHandler(svc)
 
+	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
+
 	r := gin.New() // kosong, tanpa middleware bawaan
-	// urutan sama dengan gin.Default(): Logger dulu, lalu Recovery
-	r.Use(middleware.Logger(), gin.Recovery())
+	// RequestID paling depan, supaya ID sudah ada saat Logger menulis log
+	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

- `slog.NewTextHandler(os.Stdout, nil)` membuat logger yang menulis ke terminal dengan format `nama=nilai`.
- `RequestID` dipasang paling depan, supaya ID-nya sudah ada saat `Logger` menulis log di akhir request.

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

Cara membaca log ini:

- Setiap nilai punya nama: `status=404`, `route=/products/:id`, `request_id=abc-123`.
- Baris kedua memakai `request_id=abc-123`, ID yang dikirim client. Client yang melapor cukup menyebut ID itu, lalu kita cari `request_id=abc-123` di log.
- Route `/nope` tidak ada, jadi `route=""`.

Tapi masih ada kekurangan: tidak semua jawaban berupa JSON. Panic, route yang tidak ada, dan method yang salah masih dijawab dengan teks biasa atau body kosong. Kita buktikan di awal langkah 14.

**Sekarang API kita bisa** melacak setiap request di log dengan ID yang juga diketahui client.

## Langkah 14: panic, 404, dan 405 dalam JSON

Di langkah ini kamu akan membuat panic, route yang tidak ada, dan method yang salah dijawab dengan JSON.

**Kegunaan:** client API (**frontend** seperti website, atau aplikasi mobile) selalu membaca response sebagai JSON. Kalau satu jenis error saja dikirim dalam bentuk lain, kode pembaca JSON (parser) mereka gagal.

**Masalah:** untuk percobaan, kami tambahkan sementara route `GET /boom` yang sengaja memanggil `panic("demo")` (route ini tidak ada di kode akhir). Hasil di kode langkah 13:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | kosong |
| `GET /nope` (route tidak ada) | 404 | `404 page not found` (teks biasa) |
| `PATCH /products` (method salah) | 404 | `404 page not found` (teks biasa) |

Perhatikan kolom Body: tiga-tiganya bukan JSON. Baris terakhir juga keliru: alamat `/products` ada, hanya method-nya yang salah. Jawaban yang benar adalah **405 Method Not Allowed**.

## Langkah 14: handler untuk panic, 404, 405

Tiga fungsi baru di `response.go`, semuanya memakai `fail` supaya bentuk JSON-nya sama:

```go
// Panic dipanggil gin.CustomRecovery saat ada panic. Isi panic sudah dicatat
// Recovery di log; client hanya menerima pesan umum.
func Panic(c *gin.Context, recovered any) {
	c.Abort() // hentikan sisa rantai
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

// NoRoute: alamat yang tidak punya route sama sekali
func NoRoute(c *gin.Context) {
	fail(c, http.StatusNotFound, "route_not_found", "route not found")
}

// NoMethod: alamatnya ada, tapi method-nya salah (misalnya PATCH /products)
func NoMethod(c *gin.Context) {
	fail(c, http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed")
}
```

- `Panic` dipanggil oleh Recovery saat ada panic. `c.Abort()` menghentikan middleware dan handler berikutnya.
- Isi panic (`demo`) dan **stack trace** (daftar fungsi yang sedang berjalan saat crash) tetap dicatat di log server, tetapi tidak pernah dikirim ke client.
- `NoRoute` menjawab 404, `NoMethod` menjawab 405, keduanya dalam JSON.

## Langkah 14: main.go

```diff
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
 
-	r := gin.New() // kosong, tanpa middleware bawaan
+	r := gin.New()                  // kosong, tanpa middleware bawaan
+	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
 	// RequestID paling depan, supaya ID sudah ada saat Logger menulis log
-	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
+	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.CustomRecovery(handler.Panic))
+	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
+	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
 	h.Register(r)
 	r.Run(cfg.Server.Addr)
```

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

Perhatikan kolom Body: ketiganya sekarang JSON dengan bentuk yang sama, dan `PATCH /products` menjawab 405. Response 405 juga membawa header `Allow: GET, POST` (method yang boleh) yang diisi Gin otomatis. Log-nya:

```text
time=2026-12-23T17:23:53.822+07:00 level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=516.204µs request_id=2e71831a8487dbf5
time=2026-12-23T17:23:53.828+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=40.195µs request_id=593517941c209236
time=2026-12-23T17:23:53.833+07:00 level=WARN msg=request method=PATCH path=/products route="" status=405 latency=39.405µs request_id=bbd2fe78278489fa
```

Baris pertama: request yang panic tetap tercatat dengan `level=ERROR status=500`, karena `Logger` dipasang di luar Recovery. Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

Tapi masih ada kekurangan: saat error 500 terjadi, log kita tidak menyimpan **penyebabnya**. Percobaannya ada di awal langkah 15.

**Sekarang API kita bisa** menjawab dengan JSON di semua kasus, termasuk panic dan alamat yang salah.

## Langkah 15: error handling terpusat

Di langkah ini kamu akan memindahkan semua cara menjawab error ke satu middleware, sehingga penyebab error 500 ikut tercatat di log.

Pertama, kenalan dulu dengan `c.Errors`. Setiap request di Gin punya **buku catatan error** sendiri, namanya `c.Errors`. `c.Error(err)` menulis satu error ke buku itu. Hanya menulis: tidak ada yang dikirim ke client.

**Masalah:** di langkah 14, `failErr` menulis error 500 ke buku `c.Errors`. Tapi sejak langkah 12 kita memakai logger sendiri, dan logger itu **tidak pernah membuka buku itu**. Jadi catatannya tidak dibaca siapa pun.

Percobaan di kode langkah 14: PostgreSQL dimatikan, lalu `GET /products`:

| Yang terlihat | Isinya |
| --- | --- |
| Response | `500 {"error":{"code":"internal","message":"something went wrong"}}` |
| Log kita | `level=ERROR msg=request ... status=500 ... request_id=3473aabca807e57c` |
| Penyebabnya | tidak ada di log kita, hanya di log GORM, tanpa request ID |

Perhatikan baris "Penyebabnya": tidak ada di log kita. Kita tahu ada error 500, tapi tidak tahu **kenapa**.

## Langkah 15: idenya

Seperti pelayan yang cukup melapor "pesanan gagal" ke manajer, lalu manajer yang bicara ke pembeli. Urutannya:

1. Handler menemukan error, lalu menulisnya di buku catatan: `c.Error(err)`, lalu `return`.
2. Satu middleware, `ErrorHandler`, menunggu di `c.Next()` sampai handler selesai.
3. Sesudah `c.Next()`, middleware membuka buku `c.Errors`, membaca catatan terakhir, lalu menulis response.

```anim
{
  "title": "Handler mencatat error, ErrorHandler yang menjawab",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "h", "label": "handler"},
    {"id": "errs", "label": "`c.Errors`", "sub": "buku catatan"}
  ],
  "edges": [
    {"from": "eh", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "eh", "label": "`return`", "dashed": true},
    {"from": "h", "to": "errs", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "errs", "label": "baca"},
    {"from": "eh", "to": "client", "label": "response", "dashed": true}
  ],
  "steps": [
    {"nodes": ["eh", "h"], "edges": ["eh>h"], "token": {"edge": "eh>h", "label": "request"}, "text": "`ErrorHandler` menjalankan handler lewat `c.Next()`, lalu menunggu sampai handler selesai."},
    {"nodes": ["h", "errs"], "edges": ["h>errs"], "token": {"edge": "h>errs", "label": "err"}, "text": "Handler menemukan error, lalu menulisnya di buku catatan: `c.Error(err)`."},
    {"nodes": ["h", "eh"], "edges": ["h>eh"], "text": "Handler `return`; `c.Error` tidak menulis response."},
    {"nodes": ["eh", "errs"], "edges": ["eh>errs"], "token": {"edge": "eh>errs", "label": "err", "back": true}, "text": "Sesudah `c.Next()`, `ErrorHandler` membuka buku `c.Errors` dan membaca catatan terakhir."},
    {"nodes": ["eh", "client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "JSON"}, "text": "`ErrorHandler` menulis response, dari satu tempat saja."}
  ]
}
```

| | Sebelum | Sesudah |
| --- | --- | --- |
| Di handler | `failErr(c, err)` | `c.Error(err)` lalu `return` |
| Yang memilih status | `failErr`, dipanggil dari tiap handler | middleware `ErrorHandler`, satu tempat |
| Detail error 500 | hilang | masuk log, lengkap dengan `request_id` |

`c.Error` **tidak** menulis response dan **tidak** menghentikan handler. Karena itu `return` sesudahnya wajib.

## Langkah 15: middleware ErrorHandler (1/2)

File baru `internal/middleware/errors.go`. Bagian awalnya:

```go
// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler cukup memanggil c.Error(err) lalu return.
func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau handler sudah menulis response sendiri
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
```

- `c.Next()` menjalankan handler dulu. Baris sesudahnya baru jalan setelah handler selesai.
- `len(c.Errors) == 0` artinya buku catatan kosong: tidak ada error, jadi tidak ada yang perlu dilakukan.
- `c.Writer.Written()` bernilai true kalau response sudah ditulis. Kalau sudah, middleware ini tidak menimpanya.

## Langkah 15: middleware ErrorHandler (2/2)

Sisanya memilih jawaban:

```go
		// 3. pilih jawaban dari error terakhir
		err := c.Errors.Last().Err
		if errors.Is(err, model.ErrNotFound) {
			writeError(c, http.StatusNotFound, "not_found", "product not found")
			return
		}

		// 4. error lain: detailnya hanya ke log, client menerima pesan umum
		log.Error("request failed", "error", err, "request_id", c.GetString("request_id"))
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: bentuk yang sama dengan fail di handler {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}
```

- `c.Errors.Last().Err` mengambil catatan **terakhir** di buku.
- Kalau error-nya `ErrNotFound`, jawabannya 404.
- Error lain dicatat lewat `log.Error(...)` bersama `request_id`, lalu client hanya menerima pesan umum 500.

## Langkah 15: apa itu `errors.Is`

`model.ErrNotFound` adalah **sentinel error**: satu nilai error tetap, dibuat sekali dengan `errors.New` di `internal/model/product.go` (sejak langkah 6). Repository mengembalikannya, service meneruskannya.

`errors.Is(err, model.ErrNotFound)` menjawab satu pertanyaan ya/tidak: "apakah error ini `ErrNotFound`?"

| Error yang dicatat handler | `errors.Is(err, model.ErrNotFound)` | Jawaban ke client |
| --- | --- | --- |
| `GET /products/99`: repository mengembalikan `ErrNotFound` | ya | 404 `not_found` |
| `GET /products` saat PostgreSQL mati: error koneksi | tidak | 500 `internal` |

Kenapa tidak cukup `err == model.ErrNotFound`? Error bisa **dibungkus** (dimasukkan ke dalam error lain, seperti yang akan kita lakukan di langkah 16). `==` tidak melihat ke dalam bungkusan, sedangkan `errors.Is` tetap bisa menemukannya.

## Langkah 15: handler cukup mencatat error

Di handler, setiap `failErr(c, err)` diganti `c.Error(err)` (lihat baris `-` dan `+`):

```diff
 	if err != nil {
-		failErr(c, err)
+		c.Error(err) // middleware ErrorHandler yang menjawab
 		return
@@ ... @@
 	if err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
@@ ... @@
 	if err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
@@ ... @@
 	if err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
@@ ... @@
 	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
-		failErr(c, err)
+		c.Error(err)
 		return
```

`return` sesudahnya tetap ada, supaya handler berhenti di situ.

## Langkah 15: `failErr` dihapus

`failErr` tidak dipakai lagi, jadi dihapus dari `response.go`, beserta import `model` yang hanya dipakai olehnya:

```diff
 	"errors"
+	"fmt"
 	"net/http"
@@ ... @@
 	"github.com/go-playground/validator/v10"
-
-	"toko/internal/model"
 )
@@ ... @@
 
-// failErr: error dari service diubah menjadi status HTTP
-func failErr(c *gin.Context, err error) {
-	if errors.Is(err, model.ErrNotFound) {
-		fail(c, http.StatusNotFound, "not_found", "product not found")
-		return
-	}
-	_ = c.Error(err) // detailnya hanya masuk log, tidak dikirim ke client
-	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
-}
-
 // paramID membaca :id. Kalau bukan angka, response 400 sudah dikirim.
```

Import `fmt` yang baru dipakai di slide berikutnya.

## Langkah 15: panic menjadi error biasa

Panic juga diubah menjadi catatan di buku `c.Errors`, supaya lewat jalur yang sama:

```diff
 
-// Panic dipanggil gin.CustomRecovery saat ada panic. Isi panic sudah dicatat
-// Recovery di log; client hanya menerima pesan umum.
+// Panic dipanggil gin.CustomRecovery saat ada panic. Panic dicatat sebagai
+// error biasa, lalu middleware ErrorHandler yang menjawab 500.
 func Panic(c *gin.Context, recovered any) {
+	c.Error(fmt.Errorf("panic: %v", recovered))
 	c.Abort() // hentikan sisa rantai
-	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
 }
```

- `fmt.Errorf("panic: %v", recovered)` membuat error dengan teks `panic: ...`.
- `Panic` tidak lagi menulis response sendiri. `ErrorHandler` yang menjawab 500.

## Langkah 15: urutan middleware

```diff
 	r := gin.New()                  // kosong, tanpa middleware bawaan
 	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
-	// RequestID paling depan, supaya ID sudah ada saat Logger menulis log
-	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.CustomRecovery(handler.Panic))
+	r.Use(
+		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
+		middleware.Logger(logger),         // 2. satu baris log per request
+		middleware.ErrorHandler(logger),   // 3. c.Errors -> response JSON
+		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
+	)
 	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
 	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
```

Ingat, yang dipasang lebih dulu berada di **luar**, seperti lapisan bawang. Request berjalan dari kiri ke kanan, lalu jawabannya kembali dari kanan ke kiri:

```anim
{
  "title": "Urutan middleware: request ke kanan, jawaban kembali ke kiri",
  "layout": "flow",
  "nodes": [
    {"id": "rid", "label": "RequestID"},
    {"id": "log", "label": "Logger"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "rec", "label": "Recovery"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "rid", "to": "log"},
    {"from": "log", "to": "eh"},
    {"from": "eh", "to": "rec"},
    {"from": "rec", "to": "h"},
    {"from": "h", "to": "rec", "dashed": true},
    {"from": "rec", "to": "eh", "dashed": true},
    {"from": "eh", "to": "log", "dashed": true},
    {"from": "log", "to": "rid", "dashed": true}
  ],
  "steps": [
    {"nodes": ["rid"], "edges": ["rid>log"], "token": {"edge": "rid>log", "label": "request"}, "text": "Yang dipasang lebih dulu berada di luar: request masuk lewat `RequestID` dulu."},
    {"nodes": ["log", "eh", "rec"], "edges": ["log>eh", "eh>rec"], "token": {"edge": "eh>rec", "label": "request"}, "text": "Request berjalan dari kiri ke kanan: `Logger`, `ErrorHandler`, `Recovery`."},
    {"nodes": ["h"], "edges": ["rec>h"], "token": {"edge": "rec>h", "label": "request"}, "text": "Lalu handler dijalankan."},
    {"nodes": ["h", "rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "Saat panic, `Recovery` memanggil `c.Error`."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "`ErrorHandler` di luar `Recovery`, jadi ia yang menulis response 500."},
    {"nodes": ["log"], "edges": ["eh>log"], "token": {"edge": "eh>log", "label": "500"}, "text": "`Logger` di luar `ErrorHandler`, jadi log mencatat status akhir yang dipilih `ErrorHandler`."},
    {"nodes": ["rid"], "edges": ["log>rid"], "token": {"edge": "log>rid", "label": "500"}, "text": "Jawabannya kembali dari kanan ke kiri, sampai keluar lewat `RequestID`."}
  ]
}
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

Bagi client tidak ada yang berubah. Bedanya ada di log. Sekarang penyebab error 500 tercatat dengan `request_id` yang sama dengan baris request-nya:

```text
level=ERROR msg="request failed" error="panic: demo" request_id=70f0ebd9017a0c27
level=ERROR msg=request method=GET path=/boom route=/boom status=500 latency=354.032µs request_id=70f0ebd9017a0c27
level=ERROR msg="request failed" error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused" request_id=ce481ac6ad996763
level=ERROR msg=request method=GET path=/products route=/products status=500 latency=543.78µs request_id=ce481ac6ad996763
```

(Awalan `time=...` dihapus supaya muat.) Cara membacanya:

- Baris 1 dan 2 punya `request_id` yang sama: baris `request failed` menyebut penyebabnya, `panic: demo`.
- Baris 3 dan 4 juga berpasangan: penyebabnya `connection refused` ke database.
- Pesan database itu hanya ada di log, tidak pernah sampai ke client.

## Langkah 15: tapi masih ada kekurangan

Cari semua tempat yang masih menulis JSON error:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

```text
internal/handler/response.go:16:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
internal/handler/response.go:34:	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:39:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

Ada tiga baris hasil, jadi masih **tiga tempat** yang menulis JSON error.

- `fail` dan `failBind` di handler tetap menjawab sendiri input yang salah, id bukan angka, route yang tidak ada, dan method yang salah.
- Kalau bentuk JSON error mau diubah (misalnya menambah `request_id`), ketiganya harus diubah.

Di langkah 16 semua error lewat `c.Error`, dan hanya `ErrorHandler` yang menulis JSON error.

**Sekarang API kita bisa** mencatat penyebab setiap error 500, dan handler tidak perlu tahu cara menjawab error.

## Langkah 16: AppError

Di langkah ini kamu akan membuat jenis error sendiri yang membawa status HTTP-nya, supaya semua error dijawab oleh `ErrorHandler`.

**Masalah:** middleware `ErrorHandler` baru mengenal satu error, `ErrNotFound`. Error lain masih dijawab sendiri di banyak tempat:

| Kasus | Siapa yang menjawab di langkah 15 |
| --- | --- |
| input tidak valid | `failBind` di handler |
| id bukan angka | `paramID` memanggil `fail` |
| route tidak ada, method salah | `NoRoute`, `NoMethod` memanggil `fail` |
| produk tidak ada, error database, panic | middleware `ErrorHandler` |

Masih ada dua cara menjawab error. Kita ingin **satu cara saja**: semua lewat `c.Error`, dan hanya `ErrorHandler` yang menulis response.

Masalahnya, `ErrorHandler` tidak bisa menebak bahwa "id bukan angka" harus dijawab 400 dengan kode `bad_request`. Error-nya sendiri harus **membawa** jawaban itu, seperti nota yang sudah ditulisi "kembalikan ke pembeli dengan pesan ini".

## Langkah 16: dua jenis error

Sekarang kita punya dua jenis error:

| | Sentinel error (`ErrNotFound`) | `AppError` (baru) |
| --- | --- | --- |
| Isinya | hanya pesan: `product not found` | status `400`, code `bad_request`, message `id must be a number`, dan penyebab asli |
| Dipakai kalau | datanya tidak ada (repository, service) | pembuat error sudah tahu jawabannya untuk client (handler, service) |
| Cara membuat | `errors.New("product not found")`, sekali di `internal/model` | `apperror.New(400, "bad_request", "id must be a number", err)`, di tempat error terjadi |

- Sentinel tetap dipakai untuk hal umum yang tidak tahu soal HTTP.
- `AppError` seperti nota yang sudah lengkap: `ErrorHandler` tinggal membaca isinya.

## Langkah 16: `errors.Is` dan `errors.As`

`ErrorHandler` mengenali kedua jenis error itu dengan dua fungsi:

| Fungsi | Pertanyaan yang dijawab |
| --- | --- |
| `errors.Is(err, model.ErrNotFound)` | "Apakah error ini `ErrNotFound`?" Jawabannya ya atau tidak. |
| `errors.As(err, &appErr)` | "Apakah error ini `AppError`? Kalau iya, ambil isinya (`Status`, `Code`, `Message`)." |

Contoh dengan `GET /products/abc`. `paramID` mencatat `apperror.New(400, "bad_request", "id must be a number", err)`:

- `errors.Is(err, model.ErrNotFound)`: tidak.
- `errors.As(err, &appErr)`: ya. Sekarang `appErr.Status` berisi `400` dan `appErr.Code` berisi `"bad_request"`.

`&appErr` adalah **tempat** untuk menaruh isinya: sebelum dipanggil `appErr` masih kosong, sesudahnya terisi.

## Langkah 16: package apperror

File baru `internal/apperror/apperror.go`:

```go
package apperror

// AppError: error yang sudah tahu jawabannya untuk client.
// Dibuat di handler atau service kalau butuh status khusus, misalnya 400 atau 409.
type AppError struct {
	Status  int    // status HTTP, contoh 400
	Code    string // untuk dibaca program client, contoh "bad_request"
	Message string // untuk dibaca manusia
	Err     error  // penyebab asli (boleh nil), hanya untuk log
}

// Error membuat *AppError memenuhi interface error
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap membuat errors.Is dan errors.As bisa melihat penyebab aslinya
func (e *AppError) Unwrap() error { return e.Err }

// New: cara singkat membuat AppError
func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```

- `AppError` adalah struct dengan empat field: status, kode, pesan, dan penyebab asli.
- Di Go, apa pun yang punya method `Error() string` dianggap sebagai `error`. Jadi `*AppError` adalah `error` biasa dan bisa dikirim ke `c.Error`.
- `Unwrap` membuat `errors.Is` bisa melihat penyebab aslinya, yang disimpan di `Err`.
- `Err` hanya untuk log. Yang dikirim ke client hanya `Code` dan `Message`.

## Langkah 16: ErrorHandler memetakan semua error (1/3)

Bagian awal `ErrorHandler` sama dengan langkah 15. Yang baru ada di tiga baris terakhir:

```go
// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler cukup memanggil c.Error(err) lalu return.
func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau handler sudah menulis response sendiri
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir; yang cocok pertama menang
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
```

- `last` adalah catatan terakhir di buku `c.Errors`.
- `var appErr` dan `var ve` adalah dua **tempat kosong**. Nanti `errors.As` mengisi salah satunya kalau error-nya cocok.

## Langkah 16: ErrorHandler memetakan semua error (2/3)

Lalu jawabannya dipilih dengan `switch`:

```go
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, dll.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		default:
			// 4. error lain: detailnya hanya ke log, client menerima pesan umum
			log.Error("request failed", "error", last.Err, "request_id", c.GetString("request_id"))
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}
```

`switch {` tanpa apa pun sesudahnya adalah cara singkat menulis `if ... else if ... else`. Setiap `case` berisi satu pertanyaan ya/tidak. Slide berikutnya menerjemahkannya.

## Langkah 16: ErrorHandler memetakan semua error (3/3)

Kalau `switch` tadi ditulis dengan `if`, bentuknya seperti ini. Dibaca dari atas: **yang cocok pertama menang**, sisanya dilewati.

| Ditulis dengan `if` | Pertanyaannya | Jawaban ke client |
| --- | --- | --- |
| `if errors.As(last.Err, &appErr)` | apakah ini `AppError`? | `Status` dan `Code` milik error itu |
| `else if errors.As(last.Err, &ve)` | apakah aturan `binding` dilanggar? | 400 `validation_failed` + `fields` |
| `else if last.IsType(gin.ErrorTypeBind)` | apakah ini error lain dari binding (JSON rusak, tipe salah)? | 400 `bad_request` |
| `else if errors.Is(last.Err, model.ErrNotFound)` | apakah produknya tidak ada? | 404 `not_found` |
| `else` (di `switch` namanya `default`) | bukan semuanya | 500 `internal`, detail hanya di log |

Cabang `default` adalah pengaman. Error yang tidak dikenal selalu menjadi 500 dengan pesan umum. Kita tidak pernah mengirim `err.Error()` (teks asli error) ke client.

```anim
{
  "title": "ErrorHandler: yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`"},
    {"id": "app", "label": "`AppError`?", "kind": "decision"},
    {"id": "appS", "label": "`Status` dan `Code` milik error itu", "kind": "end"},
    {"id": "ve", "label": "aturan `binding` dilanggar?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "error binding lain?", "sub": "JSON rusak, tipe salah", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "nf", "label": "produknya tidak ada?", "sub": "`ErrNotFound`", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, detail hanya di log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "ya", "beside": true},
    {"from": "app", "to": "ve", "label": "tidak"},
    {"from": "ve", "to": "s400v", "label": "ya", "beside": true},
    {"from": "ve", "to": "bind", "label": "tidak"},
    {"from": "bind", "to": "s400b", "label": "ya", "beside": true},
    {"from": "bind", "to": "nf", "label": "tidak"},
    {"from": "nf", "to": "s404", "label": "ya", "beside": true},
    {"from": "nf", "to": "s500", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "`last` adalah catatan terakhir di buku `c.Errors`; pertanyaannya dibaca dari atas, yang cocok pertama menang."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: kalau ini `AppError`, client menerima `Status` dan `Code` milik error itu."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "`errors.As(last.Err, &ve)`: aturan `binding` dilanggar → 400 `validation_failed` + `fields`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "`last.IsType(gin.ErrorTypeBind)`: error lain dari binding (JSON rusak, tipe salah) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: produknya tidak ada → 404 `not_found`."},
    {"nodes": ["s500"], "edges": ["nf>s500"], "token": {"edge": "nf>s500", "label": "500"}, "text": "Bukan semuanya: `default` adalah pengaman, 500 `internal` dengan pesan umum, detailnya hanya di log."}
  ]
}
```

Isi `failBind` yang lama pindah ke fungsi kecil `fieldErrors` di file yang sama, tanpa perubahan. `fieldErrors` masih mengirim kode aturan (`gt=0`). Langkah 31 sampai 33 mengubahnya menjadi kalimat.

## Langkah 16: handler memberi label pada error input

Setiap catatan di buku `c.Errors` bisa diberi **label**. Gin menyebutnya `ErrorType`. Label `gin.ErrorTypeBind` artinya "kesalahan input dari client":

```diff
 	if err := c.ShouldBindQuery(&q); err != nil {
-		failBind(c, err)
+		c.Error(err).SetType(gin.ErrorTypeBind) // tandai: error dari binding
 		return
@@ ... @@
 	if err := c.ShouldBindJSON(&in); err != nil {
-		failBind(c, err)
+		c.Error(err).SetType(gin.ErrorTypeBind)
 		return
@@ ... @@
 	if err := c.ShouldBindJSON(&in); err != nil {
-		failBind(c, err)
+		c.Error(err).SetType(gin.ErrorTypeBind)
 		return
```

- `c.Error(err).SetType(gin.ErrorTypeBind)`: catat error dari `ShouldBind...`, lalu beri label binding.
- Di `ErrorHandler`, `last.IsType(gin.ErrorTypeBind)` bertanya "apakah catatan ini berlabel binding?". Kalau ya, jawabannya 400.

## Langkah 16: response.go tanpa JSON error

`response.go` sekarang tidak menulis response error sama sekali. Yang butuh status khusus membuat `AppError` dengan `apperror.New(status, code, message, penyebab)`:

```go
// paramID membaca :id. Kalau bukan angka, error sudah dicatat dengan c.Error.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))
		return 0, false
	}
	return id, true
}

// Panic dipanggil gin.CustomRecovery saat ada panic. Panic dicatat sebagai
// error biasa, lalu middleware ErrorHandler yang menjawab 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // hentikan sisa rantai
}

// NoRoute: alamat yang tidak punya route sama sekali
func NoRoute(c *gin.Context) {
	c.Error(apperror.New(http.StatusNotFound, "route_not_found", "route not found", nil))
}

// NoMethod: alamatnya ada, tapi method-nya salah (misalnya PATCH /products)
func NoMethod(c *gin.Context) {
	c.Error(apperror.New(http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed", nil))
}
```

Contohnya `paramID`: kalau id bukan angka, ia mencatat `AppError` 400 `bad_request`, dan `ErrorHandler` yang mengirimnya.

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

Semua response sama dengan sebelumnya. Bagi client tidak ada yang berubah. Bagi kita, mengubah bentuk response error sekarang cukup di **satu file**. Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

Tapi masih ada kekurangan: API ini belum bisa dipanggil dari frontend di website lain. Browser memblokirnya, seperti yang kita coba di awal langkah 17.

**Sekarang API kita bisa** menjawab semua jenis error dari satu tempat, dan handler cukup menulis `c.Error(err)` lalu `return`.

## Langkah 17: CORS

Di langkah ini kamu akan mengizinkan website lain memanggil API kita dari browser.

**Kegunaan:** mengizinkan frontend di alamat lain (misalnya React di `http://localhost:3000`) memanggil API kita dari **browser**.

| Istilah baru | Artinya |
| --- | --- |
| **origin** | alamat asal sebuah website: skema + nama host + port, misalnya `http://localhost:3000` |
| **CORS** (*Cross-Origin Resource Sharing*) | aturan browser: website dari origin lain hanya boleh membaca response API kalau API-nya mengizinkan |
| **preflight** | request `OPTIONS` yang dikirim browser lebih dulu untuk bertanya "boleh?", sebelum request yang sebenarnya |

```anim
{
  "title": "Preflight: browser bertanya \"boleh?\" dulu",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser", "sub": "`localhost:3000`"},
    {"id": "api", "label": "API"}
  ],
  "edges": [
    {"from": "br", "to": "api", "id": "pre", "label": "`OPTIONS`"},
    {"from": "api", "to": "br", "id": "preok", "label": "204 + Allow-Origin", "dashed": true},
    {"from": "br", "to": "api", "id": "post", "label": "`POST`"},
    {"from": "api", "to": "br", "id": "res", "label": "response + Allow-Origin", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["pre"], "token": {"edge": "pre", "label": "Origin"}, "text": "Untuk `POST` dengan body JSON, browser lebih dulu mengirim **preflight**: request `OPTIONS` yang bertanya \"boleh?\"."},
    {"nodes": ["api"], "edges": ["preok"], "token": {"edge": "preok", "label": "204"}, "text": "API yang mengizinkan origin itu menjawab dengan header `Access-Control-Allow-Origin`."},
    {"nodes": ["br"], "edges": ["post"], "token": {"edge": "post", "label": "JSON"}, "text": "Baru sesudah itu browser mengirim request yang sebenarnya."},
    {"nodes": ["api", "br"], "edges": ["res"], "token": {"edge": "res", "label": "response"}, "text": "Response-nya juga membawa `Access-Control-Allow-Origin`, jadi JavaScript di website itu boleh membacanya."}
  ]
}
```

## Langkah 17: masalahnya

**Masalah:** browser hanya mengizinkan JavaScript (kode yang berjalan di website) membaca response dari origin yang sama. Untuk `POST` dengan body JSON, browser lebih dulu mengirim **preflight**. Percobaan di kode langkah 16, menirukan browser dengan curl:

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

Perhatikan header di response: tidak ada `Access-Control-Allow-Origin`. Artinya API tidak memberi izin, jadi browser memblokir `POST` itu. Di console browser (jendela pesan error untuk developer) hanya terlihat "CORS error". GET biasa juga dijawab tanpa header itu, jadi JavaScript tidak boleh membaca hasilnya.

## Langkah 17: gin-contrib/cors

Tidak perlu menulis sendiri. Pakai library resmi dari gin-contrib (kumpulan middleware tambahan untuk Gin):

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

(v1.7.10 ke atas meminta Go 1.26.10 atau lebih baru.) Daftar origin diambil dari config, supaya development dan production bisa berbeda tanpa mengubah kode:

```diff
 cache:
   ttl: 60s # berapa lama satu produk disimpan di Redis
+cors:
+  origins: # website (frontend) yang boleh memanggil API ini dari browser
+    - "http://localhost:3000"
```

```diff
 	Redis    RedisConfig    `mapstructure:"redis"`
 	Cache    CacheConfig    `mapstructure:"cache"`
+	CORS     CORSConfig     `mapstructure:"cors"`
 }
 
@@ ... @@
 }
 
+type CORSConfig struct {
+	Origins []string `mapstructure:"origins"`
+}
+
 // Load membaca file config, lalu env APP_... menimpa nilai yang sama.
 func Load(path string) (*Config, error) {
```

## Langkah 17: memasang CORS

```diff
 	"log/slog"
 	"os"
+	"time"
 
+	"github.com/gin-contrib/cors"
 	"github.com/gin-gonic/gin"
 	"github.com/redis/go-redis/v9"
@@ ... @@
 		middleware.ErrorHandler(logger),   // 3. c.Errors -> response JSON
 		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
+		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
+			AllowOrigins:  cfg.CORS.Origins, // dari config.yaml
+			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
+			AllowHeaders:  []string{"Content-Type"},
+			ExposeHeaders: []string{"X-Request-ID"}, // header yang boleh dibaca JavaScript
+			MaxAge:        10 * time.Minute,         // browser menyimpan hasil preflight
+		}),
 	)
 	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
```

| Field | Header response | Artinya untuk browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | website mana yang boleh |
| `AllowMethods` | `Access-Control-Allow-Methods` | method yang boleh (dijawab saat preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | header yang boleh dikirim frontend |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | header response yang boleh dibaca JavaScript |
| `MaxAge` | `Access-Control-Max-Age: 600` | hasil preflight disimpan 600 detik |

Setiap field di `cors.Config` menjadi satu header response. Browser membaca header itu untuk memutuskan apakah request boleh.

CORS dipasang **global** dengan `r.Use`. Preflight tidak punya route sendiri, jadi middleware yang hanya dipasang di satu grup route tidak akan pernah menjawabnya.

## Langkah 17: jalankan dan coba

| Request | Status | Header CORS di response |
| --- | --- | --- |
| preflight `OPTIONS /products`, `Origin: http://localhost:3000` | 204 | `Allow-Origin: http://localhost:3000`, `Allow-Methods: GET,POST,PUT,DELETE`, `Allow-Headers: Content-Type`, `Max-Age: 600` |
| preflight yang sama, `Origin: https://evil.com` | 403 | tidak ada, body kosong |
| `GET /products/1`, `Origin: http://localhost:3000` | 200 | `Allow-Origin: http://localhost:3000`, `Expose-Headers: X-Request-Id` |
| `GET /products/1`, `Origin: https://evil.com` | 403 | tidak ada |
| `GET /products/1` tanpa `Origin` (curl, Postman, server lain) | 200 | tidak ada, memang tidak perlu |

Cara membaca tabel ini:

- Origin yang diizinkan (`localhost:3000`) mendapat header `Allow-Origin`. Origin lain (`evil.com`) ditolak dengan 403.
- Request tanpa `Origin` (misalnya dari curl, atau Postman, aplikasi untuk mencoba API) tetap 200.

CORS hanya berlaku di browser. curl dan aplikasi lain tidak mengirim `Origin`, jadi tidak terpengaruh. Karena itu **CORS bukan pengaman API**. Pengamannya adalah login (langkah 19 dan 20) dan rate limit (langkah 18). Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

## Langkah 17: tapi masih ada kekurangan

CORS tidak membatasi **berapa banyak** request. Kirim 200 request secepatnya dari satu terminal:

```bash
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

`sort | uniq -c` menghitung berapa kali setiap status muncul:

```text
    200 200
```

Artinya: 200 kali muncul status `200`. Semua 200 request dilayani, dalam 0,9 detik. Bot (program otomatis) bisa melakukan ini terus-menerus, dan setiap request ikut membebani Redis dan database.

Di langkah 18 kita batasi jumlah request per IP per menit. **IP** adalah alamat komputer pengirim request.

**Sekarang API kita bisa** dipanggil dari frontend di alamat lain, hanya dari website yang kita izinkan.

## Langkah 18: rate limit

Di langkah ini kamu akan membatasi jumlah request dari satu client.

**Masalah:** satu client (atau bot) bisa mengirim ribuan request per detik dan membuat API lambat untuk semua orang.

**Rate limit** adalah batas jumlah request dalam satu waktu. Seperti aturan "satu orang maksimal ambil 3 sampel gratis". Kita batasi jumlah request **per IP per menit** dengan `redis_rate`. Hitungannya disimpan di Redis, jadi tetap benar walaupun nanti ada beberapa server.

```bash
go get github.com/go-redis/redis_rate/v10
```

```go
// RateLimit membatasi jumlah request per IP. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun server dijalankan lebih dari satu.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key = IP client; redis_rate sendiri menambah awalan "rate:" di Redis
		res, err := limiter.Allow(c.Request.Context(), c.ClientIP(), limit)
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis bermasalah: request tetap dilayani
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik client harus menunggu
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests",
			}})
			return
		}
		c.Next()
	}
}
```

- Hitungan disimpan per IP client (`c.ClientIP()`), jadi setiap IP punya jatah sendiri. Kalau Redis bermasalah, request tetap dilayani.
- Header `X-RateLimit-Remaining` memberi tahu client sisa jatah request-nya.
- Middleware ini bisa **menolak** request: `c.AbortWithStatusJSON` menghentikan rantai, jadi handler tidak dijalankan. Status **429 Too Many Requests** artinya "terlalu banyak request".
- Response 429 ditulis langsung di sini. Middleware `ErrorHandler` melihat response sudah ditulis (`c.Writer.Written()`) dan tidak menimpanya.

## Langkah 18: memasang middleware

`config.yaml` mendapat `rate.per_minute: 60`, dan `config.go` mendapat `RateConfig`. Di `main.go`:

```diff
 	"github.com/gin-contrib/cors"
 	"github.com/gin-gonic/gin"
+	"github.com/go-redis/redis_rate/v10"
 	"github.com/redis/go-redis/v9"
 	"gorm.io/driver/postgres"
@@ ... @@
 	r := gin.New()                  // kosong, tanpa middleware bawaan
 	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
+	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
 	r.Use(
 		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
@@ ... @@
 			MaxAge:        10 * time.Minute,         // browser menyimpan hasil preflight
 		}),
+		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. batas request per IP
 	)
 	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
```

`SetTrustedProxies(nil)` penting. **Proxy** adalah server perantara di depan API kita, yang meneruskan IP client asli lewat header `X-Forwarded-For`. Secara bawaan Gin percaya header itu dari siapa pun, jadi client bisa memalsukan IP-nya dan lolos dari limit. `nil` artinya "jangan percaya proxy mana pun". (Itu juga arti peringatan `You trusted all proxies` yang selama ini muncul saat server start.)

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

Perhatikan kolom `X-Ratelimit-Remaining` turun 2, 1, 0, lalu request ke-4 ditolak dengan 429. `Retry-After: 20` artinya "coba lagi 20 detik lagi". Body response ke-4: `{"error":{"code":"rate_limited","message":"too many requests"}}`.

```anim
{
  "title": "Rate limit 3 per menit: request ke-4 ditolak",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "rl", "label": "RateLimit"},
    {"id": "redis", "label": "Redis"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "rl", "id": "r1", "label": "request 1"},
    {"from": "rl", "to": "redis", "id": "c1", "label": "hitung per IP"},
    {"from": "rl", "to": "h", "label": "`c.Next()`"},
    {"from": "rl", "to": "client", "id": "ok", "label": "sisa 2", "dashed": true},
    {"from": "client", "to": "rl", "id": "r4", "label": "request 4"},
    {"from": "rl", "to": "redis", "id": "c4", "label": "hitung per IP"},
    {"from": "rl", "to": "client", "id": "no", "label": "429", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "rl"], "edges": ["r1"], "token": {"edge": "r1", "label": "request"}, "text": "Setiap request lewat middleware rate limit dulu."},
    {"nodes": ["rl", "redis"], "edges": ["c1"], "token": {"edge": "c1", "label": "IP"}, "text": "Hitungannya disimpan di Redis per IP client (`c.ClientIP()`)."},
    {"nodes": ["h", "client"], "edges": ["rl>h", "ok"], "token": {"edge": "ok", "label": "200"}, "text": "Masih ada jatah: handler dijalankan, dan `X-Ratelimit-Remaining` turun menjadi 2."},
    {"nodes": ["client", "rl", "redis"], "edges": ["r4", "c4"], "token": {"edge": "r4", "label": "request"}, "text": "Request 2 dan 3 juga lolos (sisa 1, lalu 0), lalu request ke-4 datang."},
    {"nodes": ["rl", "client"], "edges": ["no"], "token": {"edge": "no", "label": "429"}, "text": "Jatahnya habis: `c.AbortWithStatusJSON` menjawab 429 dan handler tidak dijalankan."}
  ]
}
```

Request kelima dengan header palsu `X-Forwarded-For: 1.2.3.4` tetap mendapat **429**, karena IP-nya tidak bisa dipalsukan. Arti header `Retry-After` dibahas di [Golang Gin: Header](#gin--header), dan cara kerja limit di [Konsep Rate Limit](#rate-limit--pengantar).

Loop 200 request dari akhir langkah 17, diulang dengan limit bawaan (60 per menit):

```text
     60 200
    140 429
```

Artinya: 60 request pertama dilayani (status 200), 140 sisanya ditolak (status 429) sebelum sampai ke handler.

Tapi masih ada kekurangan: siapa pun, tanpa login, boleh mengubah dan menghapus produk. Percobaannya di awal langkah 19.

**Sekarang API kita bisa** menolak client yang terlalu banyak mengirim request, dengan aturan yang sama di semua server.

## Langkah 19: user, register, dan login

Di langkah ini kamu akan membuat akun user: daftar (register) dan masuk (login), dengan password yang disimpan aman.

**Masalah:** siapa pun bisa mengubah dan menghapus produk. Percobaan di kode langkah 18, tanpa login apa pun:

```bash
curl -i -X DELETE localhost:8080/products/3
```

```text
HTTP/1.1 204 No Content
```

Perhatikan `204 No Content`: produk langsung terhapus. Kita butuh **akun**: hanya user yang login boleh menulis data. Dua langkah ke depan:

| Langkah | Yang ditambah |
| --- | --- |
| 19 (ini) | tabel user, register, login dengan password yang di-hash bcrypt |
| 20 | token JWT saat login, lalu middleware yang mewajibkan token untuk POST, PUT, DELETE |

```bash
go get golang.org/x/crypto/bcrypt
```

## Langkah 19: model User

```go
package model

import "errors"

// User: akun yang boleh mengubah data. Password tidak pernah disimpan apa adanya.
type User struct {
	ID           int64  `json:"id" gorm:"primaryKey"`
	Email        string `json:"email" gorm:"size:255;uniqueIndex;not null"`
	PasswordHash string `json:"-" gorm:"not null"` // json:"-": tidak pernah dikirim ke client
}

// AuthInput: body untuk register dan login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt hanya membaca 72 byte
}

// ErrEmailTaken: dikembalikan repository kalau email sudah terdaftar
var ErrEmailTaken = errors.New("email already registered")
```

- `User` disimpan di tabel `users`. Yang disimpan bukan password, tapi `PasswordHash` (dijelaskan di slide berikutnya).
- `PasswordHash` diberi tag `json:"-"`, jadi tidak pernah ikut terkirim ke client.
- `uniqueIndex` membuat PostgreSQL menolak email yang sama dua kali.
- `binding:"required,email"`: email wajib diisi dan harus berbentuk email.
- `max=72` karena bcrypt hanya membaca 72 byte pertama dari password.
- `ErrEmailTaken` adalah sentinel baru, sama seperti `ErrNotFound`: dibuat sekali dengan `errors.New` di package `model`.

## Langkah 19: kenapa bcrypt

**Password tidak boleh disimpan apa adanya.** Kalau database bocor, semua password ikut bocor. Yang disimpan adalah **hash**: hasil "pengacakan" password menjadi teks lain yang tidak bisa dikembalikan. **bcrypt** adalah cara membuat hash yang khusus untuk password:

| | Isi kolom `password_hash` |
| --- | --- |
| Password asli | `rahasia123` (tidak disimpan) |
| Yang disimpan bcrypt | `$2a$10$LsAJsDS5gcBQDCvmV.jnveddaVa3MbZAp35iFpdnM0npx.IDtQFT.` |

- Hash bersifat **satu arah**: tidak bisa dibalik menjadi password.
- Saat login, bcrypt mengacak password yang diketik dengan cara yang sama, lalu membandingkan hasilnya dengan hash yang disimpan.
- Setiap hash memakai **salt**, yaitu tambahan acak sebelum diacak. Jadi dua user dengan password yang sama punya hash yang berbeda.
- `$10$` adalah **cost** (tingkat kerja): bcrypt sengaja lambat, supaya penyerang tidak bisa mencoba jutaan password per detik.

## Langkah 19: repository user

```go
// UserRepository: cara menyimpan user
type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	ByEmail(ctx context.Context, email string) (model.User, error)
}

type gormUserRepo struct {
	db *gorm.DB
}

func NewGormUser(db *gorm.DB) UserRepository {
	return &gormUserRepo{db: db}
}

func (r *gormUserRepo) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // email sudah ada (uniqueIndex)
		return model.ErrEmailTaken
	}
	return err
}

func (r *gormUserRepo) ByEmail(ctx context.Context, email string) (model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.User{}, model.ErrNotFound
	}
	return u, err
}
```

- Polanya sama dengan repository produk: interface `UserRepository`, lalu implementasi dengan GORM.
- `Create` mengubah error "email sudah ada" (`gorm.ErrDuplicatedKey`) menjadi `model.ErrEmailTaken`.
- `ByEmail` mencari user berdasarkan email.

`gorm.ErrDuplicatedKey` hanya muncul kalau GORM dibuka dengan `TranslateError: true` (lihat `main.go` nanti). Tanpa itu, error-nya berupa pesan mentah dari PostgreSQL.

## Langkah 19: service auth (1/2)

```go
// AuthService: register dan login
type AuthService struct {
	users repository.UserRepository
}

// errBadLogin: email tidak terdaftar dan password salah dijawab sama persis
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository) *AuthService {
	return &AuthService{users: users}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: hash satu arah dengan salt acak. Hasilnya tidak bisa dibalik jadi password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel dari repository -> jawaban 409
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}
```

- `bcrypt.GenerateFromPassword` membuat hash sekaligus salt-nya.
- Email disimpan dalam huruf kecil, supaya `Budi@Example.com` dan `budi@example.com` dianggap sama.
- Repository mengembalikan sentinel `model.ErrEmailTaken`. Service yang tahu artinya bagi client, jadi service mengubahnya menjadi `AppError` 409. Status **409 Conflict** artinya "bentrok dengan data yang sudah ada". Penyebab aslinya tetap disimpan di `Err`.

## Langkah 19: service auth (2/2)

```go
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.User, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		return model.User{}, errBadLogin // jangan beri tahu bahwa emailnya tidak terdaftar
	}
	if err != nil {
		return model.User{}, err
	}
	// bandingkan password dengan hash yang tersimpan
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return model.User{}, errBadLogin
	}
	return u, nil
}
```

- `bcrypt.CompareHashAndPassword` membandingkan password yang diketik dengan hash yang disimpan.
- `errBadLogin` adalah satu `AppError` (status **401 Unauthorized**, artinya "belum terbukti siapa kamu") yang dibuat sekali di atas `NewAuthService`.
- Email tidak terdaftar dan password salah sama-sama mengembalikan `errBadLogin`. Kalau pesannya dibedakan, penyerang bisa menebak email mana saja yang terdaftar.

## Langkah 19: handler (1/2)

```go
func (h *AuthHandler) Register(r gin.IRouter) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, u)
}
```

- Dua route baru: `POST /auth/register` dan `POST /auth/login`.
- `register` membaca input, memanggil service, lalu menjawab 201 dengan data user.

## Langkah 19: handler (2/2)

```go
func (h *AuthHandler) login(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"message": "login ok", "user": u})
}
```

- `login` sama bentuknya, hanya memanggil `h.svc.Login` dan menjawab 200.
- Handler hanya `c.Error(err)` lalu `return`. **`ErrorHandler` tidak perlu diubah sama sekali**: error 409 dan 401 sudah membawa status dan kode-nya sendiri. Inilah gunanya `AppError` dari langkah 16.

## Langkah 19: main.go

```diff
 	gin.SetMode(cfg.Server.Mode)
 
-	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
+	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
+		TranslateError: true, // error "duplicate key" PostgreSQL -> gorm.ErrDuplicatedKey
+	})
 	if err != nil {
 		log.Fatalf("open database: %v", err)
 	}
-	// buat tabel products dari struct Product (cukup untuk belajar)
-	if err := db.AutoMigrate(&model.Product{}); err != nil {
+	// buat tabel products dan users dari struct-nya (cukup untuk belajar)
+	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
 		log.Fatalf("migrate: %v", err)
 	}
@@ ... @@
 	svc := service.NewProductService(repo, rdb, cfg.Cache)
 	h := handler.NewProductHandler(svc)
+	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))
 
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
@@ ... @@
 	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
 	h.Register(r)
+	authH.Register(r)
 	r.Run(cfg.Server.Addr)
 }
```

- `TranslateError: true` membuat GORM mengubah error PostgreSQL menjadi error GORM yang bisa diperiksa, misalnya `gorm.ErrDuplicatedKey`.
- `AutoMigrate` sekarang juga membuat tabel `users`.
- Auth dirakit dari bawah ke atas (repository, service, handler), lalu route-nya didaftarkan.

## Langkah 19: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi@example.com","password":"rahasia123"}` | 201 | `{"id":1,"email":"budi@example.com"}` |
| register yang sama sekali lagi | 409 | `{"error":{"code":"email_taken","message":"email already registered"}}` |
| `POST /auth/register` `{"email":"bukan-email","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}}` |
| `POST /auth/login` dengan password benar | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |
| `POST /auth/login` dengan password salah | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/login` dengan email tidak terdaftar | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |

Cara membaca tabel ini:

- Register yang sama dua kali: yang kedua 409 `email_taken`.
- Password salah dan email tidak terdaftar mendapat jawaban yang **sama persis**, sesuai rencana.
- Response register dan login tidak pernah memuat `password_hash`.

Login sudah bisa memeriksa password, tapi **belum memberi apa-apa** yang bisa dipakai di request berikutnya. Itu tugas langkah 20. Contoh project yang lebih lengkap dengan bcrypt ada di [Contoh Project: Project API Toko (Gin)](#gin-project--readme-md).

## Langkah 19: tapi masih ada kekurangan

Login, lalu coba hapus produk **tanpa** apa pun dari login itu:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
curl -i -X DELETE localhost:8080/products/7
```

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}
HTTP/1.1 204 No Content
```

- Baris pertama: response login tidak berisi apa pun yang bisa dikirim lagi di request berikutnya.
- `DELETE` tanpa login tetap **204**. Login dan route produk belum terhubung sama sekali.

Di langkah 20 login memberi **token**, dan route tulis mewajibkan token itu.

**Sekarang API kita bisa** mendaftarkan user dan memeriksa password dengan aman.

## Langkah 20: token JWT

Di langkah ini kamu akan memberi token saat login, lalu mewajibkan token itu untuk POST, PUT, dan DELETE.

**Masalah:** login di langkah 19 hanya menjawab "login ok". HTTP tidak mengingat apa pun antar request, jadi request berikutnya (misalnya `DELETE /products/3`) tidak bisa membuktikan bahwa pengirimnya sudah login.

Solusinya **token**, semacam gelang tiket konser. Saat login berhasil, server memberi token. Client mengirim token itu di header setiap request berikutnya:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

```anim
{
  "title": "Login memberi token, middleware Auth memeriksanya",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "login", "label": "login"},
    {"id": "auth", "label": "Auth"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "login", "label": "email + password"},
    {"from": "login", "to": "client", "label": "token", "dashed": true},
    {"from": "client", "to": "auth", "label": "Bearer token"},
    {"from": "auth", "to": "auth", "label": "cek token"},
    {"from": "auth", "to": "h", "label": "`c.Next()`"},
    {"from": "auth", "to": "client", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "login"], "edges": ["client>login"], "token": {"edge": "client>login", "label": "login"}, "text": "Client login dengan email dan password."},
    {"nodes": ["login", "client"], "edges": ["login>client"], "token": {"edge": "login>client", "label": "token"}, "text": "Login berhasil: server memberi token, seperti gelang tiket konser."},
    {"nodes": ["client", "auth"], "edges": ["client>auth"], "token": {"edge": "client>auth", "label": "token"}, "text": "Request berikutnya, misalnya `POST /products`, mengirim token di header `Authorization`."},
    {"nodes": ["auth"], "edges": ["auth>auth"], "text": "Middleware `Auth` memeriksa tanda tangan dan masa berlaku token."},
    {"nodes": ["auth", "h"], "edges": ["auth>h"], "token": {"edge": "auth>h", "label": "user_id"}, "text": "Token sah: ID user dititipkan dengan `c.Set(\"user_id\", ...)`, lalu `c.Next()` meneruskan ke handler."},
    {"nodes": ["auth", "client"], "edges": ["auth>client"], "token": {"edge": "auth>client", "label": "401"}, "text": "Tanpa token, atau token tidak sah: jawab 401, dan handler tidak pernah dijalankan."}
  ]
}
```

## Langkah 20: apa itu JWT

**JWT** (*JSON Web Token*) adalah token yang berisi data plus **tanda tangan**. Data di dalamnya disebut **claims**, misalnya ID user dan waktu kedaluwarsa. Tanda tangan dibuat dengan **secret** (kata kunci rahasia) yang hanya diketahui server. Kalau isi token diubah sedikit saja, tanda tangannya tidak cocok lagi dan token ditolak.

```bash
go get github.com/golang-jwt/jwt/v5
```

Secret dan masa berlaku token masuk ke config:

```diff
 rate:
   per_minute: 60 # batas request per IP per menit
+auth:
+  secret: "ganti-dengan-rahasia-panjang" # di production isi lewat env APP_AUTH_SECRET
+  token_ttl: 15m # token berlaku 15 menit
```

## Langkah 20: membuat dan memeriksa token

`AuthService` sekarang menerima `config.AuthConfig`, dan `Login` mengembalikan token, bukan user:

```go
// newToken membuat JWT berisi ID user, ditandatangani dengan secret (HS256)
func (s *AuthService) newToken(userID int64) (string, error) {
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(userID, 10), // siapa pemilik token
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // sesudah ini token ditolak
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))
}

// ParseToken memeriksa tanda tangan dan masa berlaku, lalu mengembalikan ID user
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	}, jwt.WithValidMethods([]string{"HS256"})) // tolak token dengan algoritma lain
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

- `newToken` membuat token. `Subject` berisi ID user, `ExpiresAt` waktu kedaluwarsa. Library memeriksa `exp` secara otomatis.
- `SignedString([]byte(s.cfg.Secret))` menandatangani token dengan secret.
- `ParseToken` memeriksa tanda tangan dan masa berlaku, lalu mengembalikan ID user.
- `WithValidMethods` menolak token yang memakai algoritma lain. Tanpa ini, penyerang bisa mengirim token dengan algoritma yang tidak kita harapkan.

## Langkah 20: middleware Auth

```go
// Auth mewajibkan header "Authorization: Bearer <token>".
// Kalau token sah, ID user dititipkan lewat c.Set("user_id", ...).
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, err := auth.ParseToken(token)
		if err != nil { // tanda tangan salah, sudah kedaluwarsa, atau rusak
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Next()
	}
}

func unauthorized(c *gin.Context, message string) {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
		"code": "unauthorized", "message": message,
	}})
}
```

- `strings.CutPrefix(..., "Bearer ")` mengambil token dari header `Authorization`. Kalau tidak ada, jawab 401 `login required`.
- Kalau token tidak sah atau kedaluwarsa, jawab 401 `invalid or expired token`.
- Kalau sah, ID user dititipkan dengan `c.Set("user_id", ...)`, lalu `c.Next()` meneruskan ke handler.

Sama seperti rate limit, middleware ini bisa **menolak** request dengan `AbortWithStatusJSON`, sehingga handler tidak pernah dijalankan.

## Langkah 20: hanya untuk route tulis

Middleware bisa dipasang untuk **satu route saja**, cukup ditulis sebelum handler-nya. `g.POST("", auth, h.create)` artinya: jalankan `auth` dulu, baru `h.create`. GET tidak diberi `auth`, jadi tetap terbuka untuk semua orang:

```diff
 
-// Register memasang semua route produk di router
-func (h *ProductHandler) Register(r gin.IRouter) {
+// Register memasang semua route produk di router.
+// GET boleh untuk semua orang; POST, PUT, DELETE harus lewat middleware auth dulu.
+func (h *ProductHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
 	g := r.Group("/products")
@@ ... @@
 	g.GET("/:id", h.get)
-	g.POST("", h.create)
-	g.PUT("/:id", h.update)
-	g.DELETE("/:id", h.delete)
+	g.POST("", auth, h.create)
+	g.PUT("/:id", auth, h.update)
+	g.DELETE("/:id", auth, h.delete)
 }
```

## Langkah 20: main.go

Di `main.go`, middleware `Auth` dibuat lalu diberikan ke `Register`. CORS juga perlu mengizinkan header `Authorization`:

```diff
 	h := handler.NewProductHandler(svc)
-	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))
+	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
+	authH := handler.NewAuthHandler(authSvc)
 
@@ ... @@
 			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
-			AllowHeaders:  []string{"Content-Type"},
+			AllowHeaders:  []string{"Content-Type", "Authorization"},
 			ExposeHeaders: []string{"X-Request-ID"}, // header yang boleh dibaca JavaScript
@@ ... @@
 	)
-	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
-	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
-	h.Register(r)
+	r.NoRoute(handler.NoRoute)              // 404 dalam bentuk JSON
+	r.NoMethod(handler.NoMethod)            // 405 dalam bentuk JSON
+	h.Register(r, middleware.Auth(authSvc)) // auth untuk route tulis
 	authH.Register(r)
```

## Langkah 20: jalankan dan coba (1/2)

```bash
curl -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4MDc5NTE0LCJpYXQiOjE3OTgwNzg2MTR9.5TfQHFaxTWp8nOuA1joKX-tt04GPVD1_l1ElPFA_FwY"}
```

Token ini terdiri dari tiga bagian yang dipisah titik. Bagian tengahnya hanya ditulis dengan **base64** (cara menulis data sebagai huruf dan angka), bukan dikunci. Siapa pun bisa membacanya: `{"sub":"1","exp":1798079514,"iat":1798078614}` (ID user 1, waktu kedaluwarsa, waktu dibuat). Jadi jangan menaruh data rahasia di JWT.

## Langkah 20: jalankan dan coba (2/2)

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST /products` dengan token dari login | 201 | `{"id":4,"name":"Roti","price":12000}` |
| `POST /products` dengan token yang diubah satu huruf | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `DELETE /products/4` dengan token kedaluwarsa (`APP_AUTH_TOKEN_TTL=1s`, tunggu 2 detik) | 401 | `{"error":{"code":"unauthorized","message":"invalid or expired token"}}` |
| `GET /products/1` tanpa token | 200 | `{"id":1,"name":"Kopi","price":20000}` |

Cara mengirim token: tambahkan `-H 'Authorization: Bearer <token>'` di curl. Perhatikan baris ketiga: token yang diubah satu huruf langsung ditolak, dan baris terakhir: GET tetap terbuka tanpa token.

Refresh token, logout, dan cara menyimpan token di client dibahas di [Konsep JWT](#jwt--pengantar) dan [JWT Middleware](#jwt--middleware).

Tapi masih ada kekurangan: server menunggu database selama apa pun. Kalau satu query sangat lambat, client ikut menunggu tanpa batas. Percobaannya di awal langkah 21.

**Sekarang API kita bisa** membatasi perubahan data hanya untuk user yang sudah login.

## Langkah 21: batas waktu per request

Di langkah ini kamu akan memberi setiap request batas waktu, sehingga server berhenti menunggu kalau terlalu lama.

**Kegunaan:** mencegah satu query lambat menahan client dan koneksi database tanpa batas. Lebih baik menjawab `504` (**Gateway Timeout**, "server terlalu lama menjawab") setelah beberapa detik daripada membuat client menunggu selamanya.

**Masalah:** untuk percobaan, tabel `products` dikunci dari `psql` selama 8 detik, seolah-olah ada query lain yang sangat lambat. Selama dikunci, query lain harus menunggu:

```sql
BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;
```

Di kode langkah 20, `GET /products` ikut menunggu. curl yang dibatasi 6 detik (`--max-time 6`) menyerah tanpa mendapat jawaban apa pun:

| Yang diukur | Hasil |
| --- | --- |
| Waktu | 6,0 detik, lalu curl menyerah |
| Status | tidak ada (curl mencatat `000`) |
| Exit code curl | `28` (timeout) |

Perhatikan status `000`: server tidak menjawab apa pun. Server tidak pernah memutuskan "sudah terlalu lama". Ia menunggu selama database menunggu.

## Langkah 21: apa itu context

Di langkah 6 kita menyebut **context** sebagai "catatan" yang ikut dibawa selama satu request. Sekarang kita pakai isinya yang paling berguna: **kabar batal**.

Bayangkan context sebagai **stopwatch** yang dioper dari tangan ke tangan: handler memberikannya ke service, service ke repository, repository ke GORM. Siapa pun yang memegangnya bisa bertanya "waktunya sudah habis belum?".

| Istilah baru | Artinya |
| --- | --- |
| `ctx` | nama variabel yang biasa dipakai untuk sebuah context |
| `context.WithTimeout(induk, d)` | membuat context baru dari context `induk`, dengan stopwatch selama `d` (misalnya 2 detik) |
| **batal** | stopwatch habis, atau dihentikan dengan tangan. Sekali batal, context tidak bisa hidup lagi |
| `ctx.Done()` | "bel" milik context: diam selama context masih hidup, berbunyi begitu context batal |
| `context.DeadlineExceeded` | error bawaan Go yang artinya "batal karena waktunya habis" |

Context **tidak menghentikan** kode apa pun dengan paksa. Ia hanya membawa kabar. Yang berhenti hanya kode yang mendengarkan belnya.

## Langkah 21: idenya

Yang terjadi pada `GET /products` saat tabel dikunci, dengan batas 2 detik:

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | request masuk. Middleware membuat context baru dengan stopwatch 2 detik | `context.WithTimeout(c.Request.Context(), d)` |
| 2 | context itu dipasang ke request, lalu handler dijalankan | `c.Request.WithContext(ctx)`, lalu `c.Next()` |
| 3 | handler, service, dan repository mengoper context itu ke GORM. Query dikirim, lalu menunggu tabel dilepas | `db.WithContext(ctx)` |
| 4 | detik ke-2: stopwatch habis, bel `ctx.Done()` berbunyi | (otomatis) |
| 5 | GORM mendengar bel itu, berhenti menunggu, lalu mengembalikan error yang membungkus `context.DeadlineExceeded` | (di dalam GORM) |
| 6 | handler mencatat error itu, lalu `ErrorHandler` menjawab 504 | `c.Error(err)` |
| 7 | middleware selesai, stopwatch dilepas | `defer cancel()` |

```anim
{
  "title": "Stopwatch 2 detik untuk GET /products",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "Timeout"},
    {"id": "h", "label": "handler", "sub": "sampai repository"},
    {"id": "gorm", "label": "GORM"}
  ],
  "edges": [
    {"from": "mw", "to": "mw", "id": "start", "label": "stopwatch 2 dtk"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "gorm", "label": "`ctx`"},
    {"from": "gorm", "to": "gorm", "id": "bell", "label": "`ctx.Done()`"},
    {"from": "gorm", "to": "h", "label": "error", "dashed": true},
    {"from": "h", "to": "h", "id": "ans", "label": "ErrorHandler: 504"},
    {"from": "mw", "to": "mw", "id": "cancel", "label": "`cancel()`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["start"], "text": "Request masuk; middleware membuat context baru dengan stopwatch 2 detik."},
    {"nodes": ["mw", "h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "Context itu dipasang ke request, lalu handler dijalankan."},
    {"nodes": ["h", "gorm"], "edges": ["h>gorm"], "token": {"edge": "h>gorm", "label": "ctx"}, "text": "Handler, service, dan repository mengoper context ke GORM; query menunggu tabel dilepas."},
    {"nodes": ["gorm"], "edges": ["bell"], "text": "Detik ke-2: stopwatch habis, bel `ctx.Done()` berbunyi."},
    {"nodes": ["gorm", "h"], "edges": ["gorm>h"], "token": {"edge": "gorm>h", "label": "err"}, "text": "GORM berhenti menunggu dan mengembalikan error yang membungkus `context.DeadlineExceeded`."},
    {"nodes": ["h"], "edges": ["ans"], "text": "Handler mencatat error itu, lalu `ErrorHandler` menjawab 504."},
    {"nodes": ["mw"], "edges": ["cancel"], "text": "Middleware selesai, stopwatch dilepas dengan `defer cancel()`."}
  ]
}
```

Slide-slide berikutnya menunjukkan kode untuk setiap nomor.

## Langkah 21: middleware Timeout

File baru `internal/middleware/timeout.go`:

```go
// Timeout memberi setiap request batas waktu. Database dan Redis yang memakai
// c.Request.Context() otomatis berhenti saat batas waktunya habis.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // wajib: lepaskan timer saat request selesai
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
```

| Baris | Artinya |
| --- | --- |
| `context.WithTimeout(c.Request.Context(), d)` | buat context baru dari context request, dengan stopwatch `d`. Hasilnya **dua**: `ctx` dan `cancel` (nomor 1) |
| `ctx` | context baru yang akan dioper ke handler |
| `cancel` | fungsi untuk menghentikan stopwatch dengan tangan |
| `defer cancel()` | panggil `cancel` saat middleware selesai (nomor 7) |
| `c.Request = c.Request.WithContext(ctx)` | ganti request dengan salinan yang membawa `ctx` baru (nomor 2) |
| `c.Next()` | jalankan handler. Middleware menunggu di baris ini sampai handler selesai |

## Langkah 21: kenapa `defer cancel()`

Kebanyakan request selesai jauh sebelum batasnya. Contohnya `GET /products` yang normal: 4,7 ms.

| Tanpa `cancel()` | Dengan `defer cancel()` |
| --- | --- |
| request selesai di 4,7 ms, tapi stopwatch tetap berjalan sampai batasnya habis | stopwatch dihentikan begitu request selesai |
| setiap request meninggalkan satu stopwatch di memori | tidak ada yang tertinggal |

- `defer` artinya "jalankan ini saat fungsi selesai", apa pun jalannya: berhasil, error, atau waktu habis.
- Memanggil `cancel` setelah waktunya habis itu aman: tidak ada efeknya.
- Context baru dibuat dari `c.Request.Context()`, jadi ia juga batal kalau client pergi lebih dulu, seperti di langkah 6.

## Langkah 21: bagaimana query tahu waktunya habis

Handler tidak memeriksa stopwatch sendiri. Ia hanya **mengoper** context, seperti yang sudah dilakukan sejak langkah 6 dan 9 (nomor 3):

| Di mana | Barisnya | Yang dilakukan |
| --- | --- | --- |
| handler `list` | `h.svc.List(c.Request.Context(), q)` | mengambil context dari request (sekarang berisi stopwatch), lalu memberikannya ke service |
| service | `s.repo.List(ctx, q.Q, q.Limit)` | mengoper ke repository |
| repository | `r.db.WithContext(ctx)` | memberikan ke GORM |
| GORM | (di dalam library) | menunggu jawaban database **sambil** mendengarkan bel `ctx.Done()`. Mana yang datang lebih dulu, itu yang dipakai |

Jadi tidak ada satu baris pun di handler, service, atau repository yang perlu diubah.

Yang **tidak** ikut berhenti: kode yang tidak menerima context, misalnya `time.Sleep` atau loop yang panjang. Middleware ini tidak "membunuh" handler. Ia hanya membunyikan bel.

## Langkah 21: dipetakan ke 504

Saat waktu habis, GORM mengembalikan error yang membungkus `context.DeadlineExceeded` (nomor 5). Satu cabang baru di `ErrorHandler` mengubahnya menjadi 504 (nomor 6):

```diff
 
 import (
+	"context"
 	"errors"
 	"log/slog"
@@ ... @@
 		case errors.Is(last.Err, model.ErrNotFound):
 			writeError(c, http.StatusNotFound, "not_found", "product not found")
+		case errors.Is(last.Err, context.DeadlineExceeded): // batas waktu Timeout habis
+			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
 		default:
 			// 4. error lain: detailnya hanya ke log, client menerima pesan umum
```

- `errors.Is` (langkah 15) melihat ke dalam bungkusan, jadi error dari GORM tetap dikenali sebagai `context.DeadlineExceeded`.
- Cabang ini ada di atas `default`, jadi waktu habis tidak lagi menjadi 500.

## Langkah 21: memasang middleware

Batas waktunya diambil dari config (`server.request_timeout: 5s`):

```diff
 
 type ServerConfig struct {
-	Addr string `mapstructure:"addr"`
-	Mode string `mapstructure:"mode"`
+	Addr           string        `mapstructure:"addr"`
+	Mode           string        `mapstructure:"mode"`
+	RequestTimeout time.Duration `mapstructure:"request_timeout"`
 }
 
```

Lalu `Timeout` dipasang paling akhir, paling dekat dengan handler:

```diff
 		}),
 		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. batas request per IP
+		middleware.Timeout(cfg.Server.RequestTimeout),              // 7. batas waktu per request
 	)
 	r.NoRoute(handler.NoRoute)              // 404 dalam bentuk JSON
```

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

Perhatikan `latency=2.002967825s` di log: request berhenti tepat di 2 detik dengan jawaban JSON yang jelas. Setelah kunci dilepas, request kembali normal (200, 4 ms). Penjelasan lengkap ada di [Golang Gin: Context, Goroutine & Timeout](#gin--context).

## Langkah 21: tapi masih ada kekurangan

Produk toko butuh foto. Coba kirim gambar PNG kecil, `kopi.png`. Opsi `-F image=@kopi.png` mengirim file `kopi.png` sebagai field bernama `image`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Belum ada route yang menerima file. Di langkah 22 kita mulai dari upload satu file yang paling sederhana.

**Sekarang API kita bisa** berhenti menunggu pekerjaan yang terlalu lama dan memberi tahu client dengan jelas.

## Langkah 22: upload satu file

Di langkah ini kamu akan membuat route yang menerima satu file gambar lalu menyimpannya di folder.

**Kegunaan:** produk toko butuh foto. Aplikasi admin (atau Postman, atau curl) mengirim file gambar ke API, lalu API menyimpannya. Mengirim file ke server disebut **upload** (unggah).

**Masalah:** sampai langkah 21, API kita hanya menerima JSON. File tidak dikirim sebagai JSON. Browser dan curl mengirim file dengan format **`multipart/form-data`**: satu body yang berisi beberapa bagian (**field**), dan setiap bagian bisa berupa teks atau file. Mirip amplop berisi beberapa lembar: ada surat (teks) dan ada foto (file).

Kita mulai dari versi **paling sederhana**, lalu memperbaikinya dalam lima langkah. Di setiap langkah kita cek dengan curl, lalu mencari kekurangannya:

| Langkah | Yang ditambah |
| --- | --- |
| 22 (ini) | upload satu file, disimpan apa adanya |
| 23 | upload banyak file sekaligus |
| 24 | pemeriksaan sederhana: wajib ada, jumlah, ukuran, ekstensi, nama unik |
| 25 | versi lengkap: batas body, cek isi asli, login, semua dicek dulu, config |
| 26 | file yang tersimpan bisa diunduh lewat URL |

## Langkah 22: handler upload (1/2)

File baru `internal/handler/upload.go`:

```go
package handler

import (
	"net/http"
	"path/filepath"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// UploadHandler: menerima file gambar produk dan menyimpannya di folder dir.
type UploadHandler struct {
	dir string
}

func NewUploadHandler(dir string) *UploadHandler {
	return &UploadHandler{dir: dir}
}

func (h *UploadHandler) Register(r gin.IRouter) {
	r.POST("/images", h.single)
}
```

- `UploadHandler` menyimpan nama folder tujuan di field `dir`. Route-nya `POST /images`.

## Langkah 22: handler upload (2/2)

```go
// single: satu file dari field "image"
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // nama field di form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	dst := filepath.Join(h.dir, file.Filename) // simpan dengan nama asli dari client
	if err := c.SaveUploadedFile(file, dst); err != nil {
		c.Error(err) // gagal menulis ke disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
}
```

- `c.FormFile("image")` mencari bagian form bernama `image` yang berisi file. Hasilnya `*multipart.FileHeader`: nama file, ukuran, dan cara membuka isinya. Belum ada yang disimpan.
- `filepath.Join(h.dir, file.Filename)` menyusun alamat file tujuan, misalnya `uploads/kopi.png`. Nama file diambil apa adanya dari client.
- `c.SaveUploadedFile(file, dst)` menyalin isi file ke `dst`. Folder `uploads` dibuat otomatis kalau belum ada.
- Kalau field `image` tidak ada, handler mengirim `AppError` 400 lewat `c.Error`, sama seperti `paramID` di langkah 16.

## Langkah 22: main.go

```diff
 	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
 	authH := handler.NewAuthHandler(authSvc)
+	uploadH := handler.NewUploadHandler("uploads") // folder tujuan upload
 
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
@@ ... @@
 	h.Register(r, middleware.Auth(authSvc)) // auth untuk route tulis
 	authH.Register(r)
+	uploadH.Register(r)
 	r.Run(cfg.Server.Addr)
 }
```

Handler upload dibuat dengan folder `"uploads"`, lalu route-nya didaftarkan. Folder tujuan masih ditulis langsung di kode. Nanti di langkah 25 pindah ke config.

## Langkah 22: jalankan dan coba (1/2)

Siapkan satu gambar PNG kecil. Gambar apa saja boleh; kami memakai `kopi.png` (74 byte).

```bash
go run ./cmd/api
curl -i -F image=@kopi.png localhost:8080/images
```

- `-F` membuat curl mengirim `multipart/form-data`.
- `image=@kopi.png` artinya: field `image`, isinya **file** `kopi.png`. Tanda `@` berarti "baca dari file".

## Langkah 22: jalankan dan coba (2/2)

Response dari curl:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 59
X-Request-Id: e910c7814f03e83d
Date: Thu, 24 Dec 2026 03:36:34 GMT
Content-Length: 29

{"file":"kopi.png","size":74}
```

Perhatikan `201 Created` dan body `{"file":"kopi.png","size":74}`: server menerima file 74 byte. Cek juga dengan `ls -l uploads` (perintah untuk melihat isi folder beserta ukurannya): ada `kopi.png` berukuran 74 byte, sama dengan file aslinya. Jadi isinya tersalin utuh.

| Request | Status | Response |
| --- | --- | --- |
| `-F image=@kopi.png` | 201 | `{"file":"kopi.png","size":74}` |
| `-F name=kopi` (form tanpa file) | 400 | `{"error":{"code":"bad_request","message":"field image is required"}}` |

## Langkah 22: tapi masih ada kekurangan

Upload-nya berhasil. Sekarang kita coba kirim yang aneh-aneh:

```bash
# file lain (79 byte), tapi namanya dikirim sebagai kopi.png
curl -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
# teks biasa yang diberi nama .png
echo 'echo hacked' > virus.png
curl -F image=@virus.png localhost:8080/images
# file 50 MB
head -c 52428800 /dev/zero > raksasa.png
curl -F image=@raksasa.png localhost:8080/images
```

- `;filename=kopi.png` mengganti nama file yang dikirim curl.
- `echo 'echo hacked' > virus.png` membuat file teks biasa bernama `virus.png`.
- `head -c 52428800 /dev/zero > raksasa.png` membuat file berisi 50 MB angka nol.

| Percobaan | Response | Yang terjadi |
| --- | --- | --- |
| file lain bernama `kopi.png` | 201 `{"file":"kopi.png","size":79}` | `kopi.png` yang lama (74 byte) **tertimpa**, hilang tanpa peringatan |
| teks `virus.png` | 201 `{"file":"virus.png","size":12}` | tersimpan. `file uploads/virus.png` menjawab `ASCII text`, bukan gambar |
| `raksasa.png` 50 MB | 201 `{"file":"raksasa.png","size":52428800}` | tersimpan semua, tanpa batas ukuran |
| semua percobaan di atas | | dikirim **tanpa token**: siapa pun bisa mengisi disk server |

Perhatikan kolom Response: semuanya 201. Perintah `file` di baris kedua adalah program yang menebak jenis file dari isinya.

## Langkah 22: bagaimana dengan nama file berbahaya?

Nama file datang dari client. Kita coba nama yang berusaha keluar dari folder `uploads`. Serangan ini disebut **path traversal**: `..` artinya "folder di atasnya", jadi `../../config.yaml` mencoba menulis file dua folder di atas `uploads`:

| Nama yang dikirim | Hasil |
| --- | --- |
| `../../config.yaml` | 201, tersimpan sebagai `uploads/config.yaml`. Go sudah membuang bagian folder (`filepath.Base` di paket `mime/multipart`), jadi **tidak bisa keluar** dari folder |
| `..\..\evil.exe` | 201, tersimpan di dalam `uploads` dengan nama aneh itu. Di Linux, `\` bukan pemisah folder. File-nya tidak terlihat di `ls` biasa karena namanya diawali titik |
| `..` | 500. Server mencoba menulis ke `uploads/..` (folder project sendiri), gagal dengan `open .: is a directory`, dan izin folder project ikut berubah dari `755` menjadi `750` |

Jadi path traversal dengan `/` **sudah dicegah Go**. Tapi nama dari client tetap tidak bisa dipercaya: bisa menimpa file lain, bisa aneh, dan bisa membuat error 500.

**Sekarang API kita bisa** menerima satu file, tetapi menerima **apa saja**: nama apa saja, isi apa saja, ukuran berapa saja, dari siapa saja. Kita perbaiki pelan-pelan. Sebelum itu, langkah 23 menambah upload banyak file.

## Langkah 23: upload banyak file

Di langkah ini kamu akan menerima beberapa file sekaligus dalam satu request.

**Kegunaan:** satu produk biasanya punya beberapa foto (depan, samping, kemasan). Lebih praktis dikirim dalam **satu request**.

**Masalah:** `c.FormFile` hanya mengambil **file pertama**. Percobaan di kode langkah 22, dua file di field yang sama:

```bash
curl -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

Hasilnya 201 `{"file":"kopi.png","size":74}`, dan `ls uploads` hanya berisi `kopi.png`. Perhatikan: hanya satu nama file di response. File `teh.png` diabaikan tanpa pesan apa pun.

## Langkah 23: c.MultipartForm

Untuk banyak file, pakai `c.MultipartForm()`, yang membaca **seluruh form** sekaligus. Route baru `POST /images/many`:

```diff
 func (h *UploadHandler) Register(r gin.IRouter) {
 	r.POST("/images", h.single)
+	r.POST("/images/many", h.many)
 }
 
@@ ... @@
 	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
 }
+
+// many: banyak file sekaligus, semuanya dengan nama field "images"
+func (h *UploadHandler) many(c *gin.Context) {
+	form, err := c.MultipartForm() // seluruh form: field teks dan file
+	if err != nil {
+		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err))
+		return
+	}
+	files := form.File["images"] // []*multipart.FileHeader
+	names := make([]string, 0, len(files))
+	for _, file := range files {
+		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, file.Filename)); err != nil {
+			c.Error(err)
+			return
+		}
+		names = append(names, file.Filename)
+	}
+	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
+}
```

- `form.File` adalah **map** (pasangan kunci → nilai): nama field → daftar file (`[]*multipart.FileHeader`). Semua file dikirim dengan nama field yang sama, `images`.
- `form.Value` (tidak dipakai di sini) berisi field teks biasa dari form yang sama.
- Setiap file disimpan dengan cara yang sama seperti langkah 22.

## Langkah 23: jalankan dan coba

```bash
curl -i -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

`-F` boleh diulang. Setiap `-F images=@...` menambah satu file ke field `images`.

| Request | Status | Response |
| --- | --- | --- |
| `-F images=@kopi.png -F images=@teh.png` | 201 | `{"count":2,"files":["kopi.png","teh.png"]}` |
| body JSON (`-H 'Content-Type: application/json' -d '{}'`) | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |

Perhatikan `"count":2` dan dua nama file di response. `ls -l uploads` sekarang berisi `kopi.png` dan `teh.png`, masing-masing 74 byte. Baris kedua: body yang bukan multipart ditolak dengan 400.

## Langkah 23: tapi masih ada kekurangan

Tiga percobaan: form tanpa file, 30 file sekaligus (loop `for` menyusun 30 opsi `-F`), dan campuran file yang aneh:

```bash
# form tanpa file sama sekali
curl -F title=kosong localhost:8080/images/many
# 30 file sekaligus
args=""; for i in $(seq 30); do args="$args -F images=@kopi.png;filename=k$i.png"; done
curl $args localhost:8080/images/many
# PNG asli + teks + file acak 3 MB
head -c 3145728 /dev/urandom > besar.jpg
curl -F images=@teh.png -F images=@virus.png -F images=@besar.jpg localhost:8080/images/many
```

| Percobaan | Status | Response |
| --- | --- | --- |
| form tanpa file | 201 | `{"count":0,"files":[]}`: "berhasil", padahal tidak ada yang diunggah |
| 30 file sekaligus | 201 | `{"count":30,"files":["k1.png","k2.png",...]}`, dan folder `uploads` sekarang berisi 32 file |
| `teh.png` + `virus.png` + `besar.jpg` (3 MB) | 201 | `{"count":3,"files":["teh.png","virus.png","besar.jpg"]}` |

Semuanya dijawab 201, termasuk yang jelas salah. Ditambah semua kekurangan langkah 22. Yang akan kita perbaiki di langkah 24:

| Kekurangan | Perbaikan sederhana |
| --- | --- |
| tanpa file tetap 201 | wajib minimal 1 file |
| jumlah file tidak terbatas | paling banyak 5 file |
| ukuran tidak terbatas | `file.Size` paling besar 2 MiB (sekitar 2 MB) |
| isi apa saja diterima | **ekstensi** (akhiran nama file) harus `.png`, `.jpg`, atau `.jpeg` |
| nama sama saling menimpa | buat nama baru yang unik |

**Sekarang API kita bisa** menerima banyak file dalam satu request.

## Langkah 24: pemeriksaan sederhana

Di langkah ini kamu akan menolak file yang jelas salah, dengan pemeriksaan yang paling sederhana.

**Masalah:** lima kekurangan di tabel tadi. Kita perbaiki dengan cara **paling sederhana** dulu, hanya dari data yang sudah ada di `*multipart.FileHeader`: `Size` (ukuran) dan `Filename` (nama).

Aturannya ditulis di awal `upload.go`:

```go
const (
	maxFiles = 5       // paling banyak 5 file per request
	maxSize  = 2 << 20 // 2 MiB per file
)

// ekstensi yang boleh, dilihat dari nama file
var allowedExt = map[string]bool{".png": true, ".jpg": true, ".jpeg": true}
```

- `maxFiles` dan `maxSize` adalah batas jumlah dan ukuran. `2 << 20` artinya 2 × 1.048.576 byte = **2 MiB**.
- `allowedExt` adalah daftar ekstensi yang boleh.

## Langkah 24: fungsi check dan uniqueName

Di akhir `upload.go`:

```go
// check: pemeriksaan sederhana untuk satu file, dari ukuran dan nama
func check(file *multipart.FileHeader) error {
	if file.Size > maxSize {
		return apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", "each file must be at most 2 MiB", nil)
	}
	ext := strings.ToLower(filepath.Ext(file.Filename)) // "Foto.PNG" -> ".png"
	if !allowedExt[ext] {
		return apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "only .png and .jpg files are allowed", nil)
	}
	return nil
}

// uniqueName: nama baru dari waktu sekarang, supaya file tidak saling menimpa
func uniqueName(file *multipart.FileHeader) string {
	ext := strings.ToLower(filepath.Ext(file.Filename))
	return strconv.FormatInt(time.Now().UnixNano(), 10) + ext // contoh: 1798086134123456789.png
}
```

- `filepath.Ext("Foto.PNG")` menghasilkan `.PNG`, lalu `strings.ToLower` mengubahnya menjadi `.png`.
- `check` menolak file yang terlalu besar, lalu file dengan ekstensi yang tidak ada di daftar.
- Status error dipilih yang tepat: **413** Payload Too Large ("terlalu besar") untuk ukuran, **415** Unsupported Media Type ("jenis file tidak didukung") untuk tipe file.
- `uniqueName` tidak memakai nama asli. Nama baru dibuat dari waktu sekarang dalam nanodetik, ditambah ekstensinya.

## Langkah 24: dipakai di single

```go
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // nama field di form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	if err := check(file); err != nil {
		c.Error(err)
		return
	}
	name := uniqueName(file)
	if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
		c.Error(err) // gagal menulis ke disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": name, "size": file.Size})
}
```

Urutannya: baca file, **cek**, buat nama baru, baru simpan. Response sekarang berisi nama baru, bukan nama dari client.

## Langkah 24: dipakai di many

```go
	files := form.File["images"] // []*multipart.FileHeader
	if len(files) == 0 {
		c.Error(apperror.New(http.StatusBadRequest, "no_file", "send at least one file in field images", nil))
		return
	}
	if len(files) > maxFiles {
		c.Error(apperror.New(http.StatusBadRequest, "too_many_files", "at most 5 files per request", nil))
		return
	}
	names := make([]string, 0, len(files))
	for _, file := range files {
		if err := check(file); err != nil {
			c.Error(err)
			return
		}
		name := uniqueName(file)
		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
			c.Error(err)
			return
		}
		names = append(names, name)
	}
	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
```

Jumlah file dicek dulu (0 dan lebih dari 5 ditolak). Lalu setiap file dicek tepat sebelum disimpan.

## Langkah 24: jalankan dan coba

Supaya status terlihat tanpa `-i`, tambahkan `-w ' [%{http_code}]\n'`: curl mencetak status setelah body. `echo halo > catatan.txt` membuat file teks kecil untuk dicoba:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
echo halo > catatan.txt
curl -s -w ' [%{http_code}]\n' -F image=@catatan.txt localhost:8080/images
```

| Percobaan | Status | Response |
| --- | --- | --- |
| `kopi.png` | 201 | `{"file":"1798083477456197291.png","size":74}` |
| file lain bernama `kopi.png` | 201 | `{"file":"1798083477461482185.png","size":79}` |
| `catatan.txt` | 415 | `{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}}` |
| `besar.jpg` 3 MB | 413 | `{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}}` |
| nama `..` | 415 | sama dengan `catatan.txt` (di langkah 22 menjadi 500) |
| many: tanpa file | 400 | `{"error":{"code":"no_file","message":"send at least one file in field images"}}` |
| many: 6 file | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"count":2,"files":["1798083477500359392.png","1798083477500435020.png"]}` |

Cara membaca tabel ini:

- Dua baris pertama: nama file di response sekarang berupa angka, bukan `kopi.png`. `ls -l uploads` berisi dua file (74 dan 79 byte). File yang sama namanya **tidak lagi saling menimpa**.
- File yang salah ditolak dengan kode yang jelas: 415, 413, atau 400.

## Langkah 24: tapi masih ada kekurangan (1/2)

Kirim lagi `virus.png`, lalu satu file benar dan satu file terlalu besar dalam satu request:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
ls uploads
```

| Percobaan | Status | Yang terjadi |
| --- | --- | --- |
| `virus.png` (teks) | 201 `{"file":"1798083477505563965.png","size":12}` | lolos. Ekstensi hanya **nama**, dan nama ditulis oleh client |
| `kopi.png` + `besar.jpg` (3 MB) | 413 | tapi `kopi.png` **sudah tersimpan** duluan (folder `uploads` bertambah 1 file). Client mengira semuanya gagal, padahal setengahnya tersimpan |
| semua percobaan di atas | | masih **tanpa token** |

Nama dari waktu juga mudah ditebak: kalau satu file bernama `1798083477456197291.png`, nama file lain ada di sekitar angka itu.

## Langkah 24: tapi masih ada kekurangan (2/2)

File 50 MB ditolak 413, tapi **kapan** ditolaknya? Kita kirim dengan kecepatan dibatasi 10 MB/detik (`--limit-rate 10M`, seperti internet yang cepat), sambil melihat **folder temp** sistem di terminal lain. Folder temp adalah folder untuk file sementara:

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' \
  -F image=@raksasa.png localhost:8080/images
# terminal lain, selama upload berjalan
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

| Waktu | Yang terlihat |
| --- | --- |
| detik ke-4 | di folder temp ada `multipart-1376977635` berukuran 42.205.037 byte |
| detik ke-5 | response 413 `file_too_large`. curl mencatat `upload=52429001 time=4.997592`: **seluruh** 50 MB terkirim dulu |
| setelah response | `multipart-1376977635` (52.428.800 byte) **masih ada** |

Perhatikan `upload=52429001` di baris kedua: seluruh file sudah terkirim sebelum ditolak.

## Langkah 24: kenapa server menerima 50 MB dulu

- `file.Size` baru bisa dicek **setelah** seluruh body dibaca. Server menerima 50 MB dulu, baru menolak.
- `router.MaxMultipartMemory` (bawaan 32 MiB) **bukan batas upload**. Itu hanya batas memori. Sisanya ditulis ke file sementara di disk.

## Langkah 24: kenapa file sementara tertinggal

Ingat hasil tadi: `multipart-1376977635` (52.428.800 byte) **masih ada** setelah response. Kenapa?

1. **Di mana file besar disimpan:** upload yang lebih besar dari `MaxMultipartMemory` (32 MiB) tidak disimpan di memori. Go menulisnya ke folder temp sebagai file sementara. Itulah `multipart-1376977635`.
2. **Siapa yang biasanya menghapus:** setelah request selesai, Go menghapus file sementara itu sendiri. Tapi Go hanya memeriksa form milik **request asli**.
3. **Kenapa kali ini gagal:** middleware `Timeout` (langkah 21) mengganti `c.Request` dengan **salinan** (`c.Request.WithContext(ctx)`). Handler membaca form lewat salinan itu, jadi file sementaranya tercatat di salinan, bukan di request asli. Go membersihkan request asli, dan file itu terlewat.
4. **Perbaikannya (langkah 25):** handler sendiri memanggil `RemoveAll()` setelah selesai memakai form.

Seperti petugas yang hanya membersihkan meja yang tertulis di nota asli, padahal tamunya sudah pindah ke meja lain. Kami cek: tanpa `Timeout`, file itu terhapus.

```anim
{
  "title": "Kenapa multipart-... tertinggal di folder temp",
  "layout": "sequence",
  "nodes": [
    {"id": "asli", "label": "request asli"},
    {"id": "copy", "label": "salinan"},
    {"id": "h", "label": "handler"},
    {"id": "temp", "label": "folder temp"}
  ],
  "edges": [
    {"from": "asli", "to": "copy", "label": "`WithContext(ctx)`"},
    {"from": "h", "to": "copy", "label": "baca form"},
    {"from": "copy", "to": "temp", "label": "> 32 MiB"},
    {"from": "asli", "to": "asli", "id": "clean", "label": "bersihkan form"},
    {"from": "temp", "to": "temp", "id": "left", "label": "masih ada"},
    {"from": "h", "to": "temp", "label": "`RemoveAll()`"}
  ],
  "steps": [
    {"nodes": ["asli", "copy"], "edges": ["asli>copy"], "token": {"edge": "asli>copy", "label": "ctx"}, "text": "Middleware `Timeout` mengganti `c.Request` dengan salinan: `c.Request.WithContext(ctx)`."},
    {"nodes": ["h", "copy"], "edges": ["h>copy"], "text": "Handler membaca form lewat salinan itu."},
    {"nodes": ["copy", "temp"], "edges": ["copy>temp"], "token": {"edge": "copy>temp", "label": "file"}, "text": "Upload yang lebih besar dari 32 MiB ditulis Go ke folder temp, dan tercatat di salinan."},
    {"nodes": ["asli"], "edges": ["clean"], "text": "Setelah request selesai, Go hanya membersihkan form milik request asli."},
    {"nodes": ["temp"], "edges": ["left"], "text": "File sementara itu terlewat, dan masih ada setelah response."},
    {"nodes": ["h", "temp"], "edges": ["h>temp"], "token": {"edge": "h>temp", "label": "hapus"}, "text": "Perbaikannya di langkah 25: handler sendiri memanggil `RemoveAll()` setelah selesai memakai form."}
  ]
}
```

## Langkah 24: daftar perbaikan

| Kekurangan | Perbaikan di langkah 25 |
| --- | --- |
| isi file tidak dicek | baca 512 byte pertama dengan `http.DetectContentType` |
| body besar dibaca dulu | `http.MaxBytesReader`: berhenti membaca begitu batas terlewati |
| file sementara tertinggal | `RemoveAll()` setelah form selesai dipakai |
| batch tersimpan setengah | periksa **semua** file dulu, baru simpan; hapus lagi kalau gagal di tengah |
| nama bisa ditebak | nama acak dari `crypto/rand` |
| tanpa login | middleware `Auth` dari langkah 20 |
| batas ditulis di kode | pindah ke `config.yaml` |

**Sekarang API kita bisa** menolak file yang jelas salah (tanpa file, terlalu banyak, terlalu besar, ekstensi salah), dan file tidak lagi saling menimpa.

## Langkah 25: upload yang lengkap

Di langkah ini kamu akan menutup tujuh kekurangan upload dari langkah 24, sehingga upload siap dipakai sungguhan.

**Masalah:** tujuh kekurangan di tabel langkah 24. Kodenya akan jauh lebih panjang, jadi aturan upload pindah ke **service**, sama seperti produk di langkah 7. Handler hanya mengurus HTTP.

| Bagian | Tugasnya |
| --- | --- |
| `config.yaml` + `UploadConfig` | folder, batas ukuran per file, jumlah file |
| `service/upload.go` (baru) | jumlah, ukuran, tipe asli, nama acak, simpan semua atau tidak sama sekali |
| `handler/upload.go` | batas body, baca form, ubah error form menjadi `AppError`, kirim URL |
| `main.go` | route upload lewat middleware `Auth` |

## Langkah 25: config

```diff
   secret: "ganti-dengan-rahasia-panjang" # di production isi lewat env APP_AUTH_SECRET
   token_ttl: 15m # token berlaku 15 menit
+upload:
+  dir: uploads # folder tujuan file gambar
+  max_file_size: 2097152 # batas satu file dalam byte (2 MiB)
+  max_files: 5 # paling banyak file per request
```

```diff
 	Rate     RateConfig     `mapstructure:"rate"`
 	Auth     AuthConfig     `mapstructure:"auth"`
+	Upload   UploadConfig   `mapstructure:"upload"`
 }
 
@@ ... @@
 }
 
+type UploadConfig struct {
+	Dir         string `mapstructure:"dir"`
+	MaxFileSize int64  `mapstructure:"max_file_size"` // byte per file
+	MaxFiles    int    `mapstructure:"max_files"`
+}
+
 // Load membaca file config, lalu env APP_... menimpa nilai yang sama.
 func Load(path string) (*Config, error) {
```

- Tiga pengaturan upload baru: folder tujuan, ukuran maksimal per file, dan jumlah file maksimal.
- Viper membaca `max_file_size` sebagai angka byte. Nilainya bisa diganti lewat env, misalnya `APP_UPLOAD_MAX_FILES=3`.

## Langkah 25: UploadService (1/6)

File baru `internal/service/upload.go`:

```go
// tipe yang boleh, dilihat dari ISI file, beserta ekstensi untuk nama barunya
var allowedTypes = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

// UploadService: aturan upload gambar (jumlah, ukuran, tipe) dan cara menyimpannya.
type UploadService struct {
	cfg config.UploadConfig
}

func NewUploadService(cfg config.UploadConfig) *UploadService {
	return &UploadService{cfg: cfg}
}

// MaxBody: batas seluruh body request untuk http.MaxBytesReader di handler.
// Semua file boleh berukuran penuh, ditambah 1 MiB untuk pembatas multipart.
func (s *UploadService) MaxBody() int64 {
	return int64(s.cfg.MaxFiles)*s.cfg.MaxFileSize + 1<<20
}
```

- `allowedTypes` memetakan tipe **hasil deteksi isi file** ke ekstensi untuk nama baru. Tipe seperti `image/png` disebut **MIME type**: nama standar untuk jenis isi file. Ekstensi dari nama client tidak dipakai lagi.
- `MaxBody` = 5 × 2 MiB + 1 MiB = **11 MiB**, body terbesar yang masih masuk akal. Tambahan 1 MiB untuk pembatas dan header setiap bagian multipart.

## Langkah 25: UploadService (2/6)

`Save` dimulai dengan **memeriksa** semua file:

```go
// Save memeriksa SEMUA file dulu, baru menyimpan. Hasilnya nama-nama file baru.
// Kalau satu file gagal disimpan, file yang sudah tersimpan dihapus lagi.
func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error) {
	if len(files) == 0 {
		return nil, apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", nil)
	}
	if len(files) > s.cfg.MaxFiles {
		msg := fmt.Sprintf("at most %d files per request", s.cfg.MaxFiles)
		return nil, apperror.New(http.StatusBadRequest, "too_many_files", msg, nil)
	}

	// 1. periksa semuanya; belum ada satu pun yang ditulis ke disk
	exts := make([]string, len(files))
	for i, f := range files {
		ext, err := s.check(f)
		if err != nil {
			return nil, err
		}
		exts[i] = ext
	}
```

- Jumlah file dicek dulu: 0 file atau lebih dari `MaxFiles` ditolak 400.
- Putaran 1 (loop `for` pertama) hanya **memeriksa** ukuran dan tipe setiap file lewat `check`. Kalau satu file salah, fungsi berhenti sebelum ada yang ditulis ke disk.

Error memakai `AppError`, sama seperti `AuthService` di langkah 19, karena service sudah tahu jawabannya untuk client (400, 413, 415).

## Langkah 25: UploadService (3/6)

Setelah semua lolos, baru disimpan:

```go
	// 2. baru simpan, satu per satu
	if err := os.MkdirAll(s.cfg.Dir, 0o755); err != nil {
		return nil, err
	}
	names := make([]string, 0, len(files))
	for i, f := range files {
		name, err := s.save(f, exts[i])
		if err != nil {
			s.remove(names) // jangan tinggalkan batch yang tersimpan setengah
			return nil, err
		}
		names = append(names, name)
	}
	return names, nil
}
```

- Putaran 2 menyimpan file satu per satu. Kalau penyimpanan gagal di tengah (misalnya disk penuh), `s.remove(names)` menghapus lagi file yang sudah tersimpan.
- Hasilnya: semua file tersimpan, atau tidak ada sama sekali.

Error lain (gagal membuka atau menulis file) dikembalikan apa adanya, lalu `ErrorHandler` menjawab 500 dan mencatat detailnya di log.

## Langkah 25: UploadService (4/6)

```go
// check: ukuran file, lalu tipe aslinya dari 512 byte pertama
func (s *UploadService) check(f *multipart.FileHeader) (string, error) {
	if f.Size > s.cfg.MaxFileSize {
		msg := fmt.Sprintf("%s: each file must be at most %d bytes", f.Filename, s.cfg.MaxFileSize)
		return "", apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", msg, nil)
	}
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	head := make([]byte, 512)
	n, _ := io.ReadFull(src, head) // file kecil: n < 512, tidak apa-apa
	ext, ok := allowedTypes[http.DetectContentType(head[:n])]
	if !ok {
		msg := f.Filename + ": only PNG and JPEG images are allowed"
		return "", apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", msg, nil)
	}
	return ext, nil
}
```

- `http.DetectContentType` membaca **tanda di awal isi file** (disebut *magic bytes*). Seperti cap di sampul buku: PNG selalu diawali `\x89PNG`, JPEG diawali `\xFF\xD8\xFF`. Teks bernama `virus.png` terdeteksi sebagai `text/plain; charset=utf-8`.
- `io.ReadFull` membaca sampai 512 byte. File yang lebih kecil tidak apa-apa: `n` berisi jumlah byte yang terbaca.

## Langkah 25: UploadService (5/6)

```go
// save menulis satu file dengan nama acak. O_EXCL: gagal kalau nama sudah ada,
// jadi file lama tidak pernah tertimpa.
func (s *UploadService) save(f *multipart.FileHeader, ext string) (string, error) {
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	name := randomName(ext)
	path := filepath.Join(s.cfg.Dir, name)
	dst, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
	if err != nil {
		return "", err
	}
	_, err = io.Copy(dst, src)
	if cerr := dst.Close(); err == nil {
		err = cerr
	}
	if err != nil {
		os.Remove(path) // file yang tertulis sebagian dibuang
		return "", err
	}
	return name, nil
}
```

- `os.O_EXCL` membuat `OpenFile` gagal kalau nama sudah ada. Jadi walaupun nama acak kebetulan sama, file lama **tidak pernah tertimpa**.
- Service tidak memakai `c.SaveUploadedFile`, karena service tidak mengenal Gin. Isinya sama: buka file, buat file tujuan, lalu `io.Copy` (salin isi dari satu file ke file lain).

## Langkah 25: UploadService (6/6)

```go
// remove menghapus file yang sudah tersimpan (dipakai saat batch gagal)
func (s *UploadService) remove(names []string) {
	for _, name := range names {
		os.Remove(filepath.Join(s.cfg.Dir, name))
	}
}

// randomName: 16 karakter hex acak dari crypto/rand, contoh 3f9a1c0be2d47a65.png
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}
```

- `remove` dipakai di putaran 2 saat batch gagal di tengah.
- `randomName` memakai `crypto/rand`: 8 byte acak = 16 karakter **hex** (angka 0-9 dan huruf a-f) yang tidak bisa ditebak.

## Langkah 25: handler (1/2)

`UploadHandler` sekarang menerima service, bukan nama folder:

```go
// Register: upload hanya untuk user yang login
func (h *UploadHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	r.POST("/images", auth, h.single)
	r.POST("/images/many", auth, h.many)
}

// single: satu file dari field "image"
func (h *UploadHandler) single(c *gin.Context) {
	h.limitBody(c)
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // hapus file sementara, kalau ada
	names, err := h.svc.Save([]*multipart.FileHeader{file})
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"url": "/uploads/" + names[0]})
}
```

- Route upload lewat `auth`, sama seperti `POST /products` di langkah 20.
- `limitBody` dipanggil **sebelum** form dibaca.
- `RemoveAll()` menghapus file sementara yang tertinggal di langkah 24. Dengan batas 11 MiB (lebih kecil dari `MaxMultipartMemory` 32 MiB) semuanya biasanya tetap di memori, tapi ini jaga-jaga kalau batas di config dinaikkan.
- Response berisi **URL**, bukan hanya nama file.

## Langkah 25: handler (2/2)

```go
// many: sampai max_files file dari field "images"
func (h *UploadHandler) many(c *gin.Context) {
	h.limitBody(c)
	form, err := c.MultipartForm()
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer form.RemoveAll()
	names, err := h.svc.Save(form.File["images"])
	if err != nil {
		c.Error(err)
		return
	}
	urls := make([]string, len(names))
	for i, name := range names {
		urls[i] = "/uploads/" + name
	}
	c.JSON(http.StatusCreated, gin.H{"urls": urls})
}
```

`many` mengikuti pola yang sama untuk banyak file dari field `images`: batasi body, baca form, `defer form.RemoveAll()`, serahkan ke service, lalu jawab daftar URL.

## Langkah 25: apa itu `MaxBytesReader`

`limitBody` dipanggil di awal `single` dan `many`. Sebelum melihat isinya, kenalan dulu dengan tiga istilah:

| Istilah baru | Artinya |
| --- | --- |
| **body** | isi request setelah header. Untuk upload, body berisi byte file-file yang dikirim |
| **reader** | sumber data yang dibaca sedikit demi sedikit. `c.Request.Body` adalah reader: Go tidak menerima body sekaligus, tapi membacanya potong demi potong selama datang dari jaringan |
| `http.MaxBytesReader` | reader yang **membungkus** body asli dan menghitung setiap byte yang lewat. Begitu lewat batas, ia berhenti membaca |

Seperti meteran air dengan keran otomatis: air (byte) tetap mengalir lewat pipa yang sama, tapi begitu jumlahnya lewat batas, keran ditutup.

## Langkah 25: batas body, idenya

Yang terjadi saat `raksasa.png` (50 MB) dikirim ke `POST /images`:

| No | Yang terjadi |
| --- | --- |
| 1 | `limitBody` membungkus body dengan `MaxBytesReader`, batasnya `MaxBody()` = 11 MiB. Belum ada byte yang dibaca |
| 2 | `c.FormFile("image")` mulai membaca body **lewat pembungkus itu**. Setiap potongan dihitung |
| 3 | selama totalnya masih di bawah 11 MiB, potongan diteruskan seperti biasa |
| 4 | begitu lewat 11 MiB, pembungkus berhenti membaca dan mengembalikan error `*http.MaxBytesError` |
| 5 | `FormFile` gagal dengan error itu, lalu `formError` mengubahnya menjadi `AppError` 413 `too_large` |
| 6 | Go mengirim response 413, lalu menutup koneksi. Client berhenti mengirim sisa file |

Hasil aslinya ada di slide "jalankan dan coba (2/2)": 413 `too_large` setelah **1,1 detik**, hanya 11.599.872 byte terkirim. Di langkah 24, seluruh 52.429.001 byte terkirim dulu selama 5 detik.

```anim
{
  "title": "MaxBytesReader menghentikan raksasa.png di 11 MiB",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mbr", "label": "`MaxBytesReader`", "sub": "batas 11 MiB"},
    {"id": "ff", "label": "`FormFile`"},
    {"id": "fe", "label": "`formError`"}
  ],
  "edges": [
    {"from": "client", "to": "mbr", "label": "body"},
    {"from": "mbr", "to": "ff"},
    {"from": "ff", "to": "fe", "label": "error"},
    {"from": "fe", "to": "client", "label": "413", "dashed": true}
  ],
  "steps": [
    {"nodes": ["mbr"], "text": "`limitBody` membungkus body dengan `MaxBytesReader`, batasnya 11 MiB; belum ada byte yang dibaca."},
    {"nodes": ["mbr", "ff"], "edges": ["mbr>ff"], "text": "`c.FormFile(\"image\")` mulai membaca body lewat pembungkus itu; setiap potongan dihitung."},
    {"nodes": ["client", "mbr", "ff"], "edges": ["client>mbr", "mbr>ff"], "token": {"edge": "mbr>ff", "label": "byte"}, "text": "Selama totalnya di bawah 11 MiB, potongan diteruskan seperti biasa."},
    {"nodes": ["mbr", "ff"], "edges": ["mbr>ff"], "token": {"edge": "mbr>ff", "label": "err"}, "text": "Begitu lewat 11 MiB, pembungkus berhenti membaca dan mengembalikan `*http.MaxBytesError`."},
    {"nodes": ["ff", "fe"], "edges": ["ff>fe"], "token": {"edge": "ff>fe", "label": "err"}, "text": "`FormFile` gagal, lalu `formError` mengubahnya menjadi `AppError` 413 `too_large`."},
    {"nodes": ["fe", "client"], "edges": ["fe>client"], "token": {"edge": "fe>client", "label": "413"}, "text": "Go mengirim response 413 lalu menutup koneksi; client berhenti mengirim sisa file."}
  ]
}
```

## Langkah 25: kenapa cek ukuran per file tidak cukup

Service sudah mengecek ukuran setiap file (maksimal 2 MiB). Kenapa masih perlu `MaxBytesReader`?

| | Cek per file (`check` di service) | `MaxBytesReader` (di handler) |
| --- | --- | --- |
| Kapan bekerja | **setelah** seluruh body diterima dan form selesai dibaca | **selama** body dibaca |
| Yang dihitung | ukuran satu file | total byte seluruh body |
| Batasnya | 2 MiB per file, tepat | 11 MiB untuk semuanya, kasar |
| `raksasa.png` 50 MB | kalau hanya ini (langkah 24): 50 MB diterima dulu, baru ditolak | berhenti di sekitar 11 MiB |
| `besar.jpg` 3 MB | ditolak 413 `file_too_large`, dengan nama file di pesannya | lolos, karena 3 MB masih di bawah 11 MiB |

Jadi keduanya saling melengkapi. `MaxBytesReader` adalah pintu depan yang menolak kiriman raksasa sejak awal. Cek per file memberi batas yang tepat dan pesan yang jelas.

## Langkah 25: `limitBody`

```go
// limitBody: body yang lebih besar dari batas berhenti dibaca, tidak ditampung dulu
func (h *UploadHandler) limitBody(c *gin.Context) {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())
}
```

| Bagian | Artinya |
| --- | --- |
| `c.Request.Body` | body asli: reader dari jaringan |
| `http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())` | bungkus body asli dengan penghitung, batasnya `MaxBody()` = 11 MiB (nomor 1) |
| `c.Writer` | diberikan supaya pembungkus bisa meminta Go menutup koneksi setelah response dikirim (nomor 6) |
| `c.Request.Body = ...` | ganti body dengan pembungkusnya. Semua yang membaca body sesudah ini (`FormFile`, `MultipartForm`) lewat penghitung |

Karena itu `limitBody` harus dipanggil **sebelum** form dibaca. Kalau sesudahnya, body sudah terbaca semua, dan batasnya tidak ada gunanya.

## Langkah 25: `formError`

```go
// formError: error saat membaca form menjadi AppError dengan status yang tepat
func formError(err error) error {
	var tooBig *http.MaxBytesError
	switch {
	case errors.As(err, &tooBig): // body melewati batas MaxBytesReader
		return apperror.New(http.StatusRequestEntityTooLarge, "too_large", "request body is too large", err)
	case errors.Is(err, http.ErrMissingFile): // tidak ada field image
		return apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", err)
	default: // bukan multipart/form-data, atau rusak
		return apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err)
	}
}
```

Error dari `FormFile` atau `MultipartForm` diubah menjadi `AppError`. Dibaca dari atas, yang cocok pertama menang:

| Pertanyaannya | Jawaban ke client |
| --- | --- |
| `errors.As(err, &tooBig)`: apakah ini error dari `MaxBytesReader`? (nomor 5) | 413 `too_large` |
| `errors.Is(err, http.ErrMissingFile)`: apakah field `image` tidak ada? | 400 `no_file` |
| bukan keduanya: body bukan multipart, atau rusak | 400 `bad_request` |

```anim
{
  "title": "formError: yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "error dari `FormFile`", "sub": "atau `MultipartForm`"},
    {"id": "big", "label": "dari `MaxBytesReader`?", "sub": "`errors.As(err, &tooBig)`", "kind": "decision"},
    {"id": "s413", "label": "413", "sub": "`too_large`", "kind": "end"},
    {"id": "miss", "label": "field `image` tidak ada?", "sub": "`http.ErrMissingFile`", "kind": "decision"},
    {"id": "s400n", "label": "400", "sub": "`no_file`", "kind": "end"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`: bukan multipart, atau rusak", "kind": "end"}
  ],
  "edges": [
    {"from": "err", "to": "big"},
    {"from": "big", "to": "s413", "label": "ya", "beside": true},
    {"from": "big", "to": "miss", "label": "tidak"},
    {"from": "miss", "to": "s400n", "label": "ya", "beside": true},
    {"from": "miss", "to": "s400b", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["err", "big"], "edges": ["err>big"], "token": {"edge": "err>big", "label": "err"}, "text": "Error dari `FormFile` atau `MultipartForm` diubah menjadi `AppError`; dibaca dari atas, yang cocok pertama menang."},
    {"nodes": ["s413"], "edges": ["big>s413"], "token": {"edge": "big>s413", "label": "413"}, "text": "`errors.As(err, &tooBig)`: error dari `MaxBytesReader` (nomor 5) → 413 `too_large`."},
    {"nodes": ["miss", "s400n"], "edges": ["big>miss", "miss>s400n"], "token": {"edge": "big>miss", "label": "err"}, "text": "`errors.Is(err, http.ErrMissingFile)`: field `image` tidak ada → 400 `no_file`."},
    {"nodes": ["s400b"], "edges": ["miss>s400b"], "token": {"edge": "miss>s400b", "label": "400"}, "text": "Bukan keduanya: body bukan multipart, atau rusak → 400 `bad_request`."}
  ]
}
```

- `var tooBig *http.MaxBytesError` adalah tempat kosong untuk `errors.As`, sama seperti `var appErr` di langkah 16.
- Middleware `ErrorHandler` tidak perlu diubah sama sekali: yang sampai ke sana sudah berupa `AppError`.

## Langkah 25: main.go

```diff
 	authSvc := service.NewAuthService(repository.NewGormUser(db), cfg.Auth)
 	authH := handler.NewAuthHandler(authSvc)
-	uploadH := handler.NewUploadHandler("uploads") // folder tujuan upload
+	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))
 
 	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
@@ ... @@
 		middleware.Timeout(cfg.Server.RequestTimeout),              // 7. batas waktu per request
 	)
-	r.NoRoute(handler.NoRoute)              // 404 dalam bentuk JSON
-	r.NoMethod(handler.NoMethod)            // 405 dalam bentuk JSON
-	h.Register(r, middleware.Auth(authSvc)) // auth untuk route tulis
+	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
+	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
+	requireLogin := middleware.Auth(authSvc)
+	h.Register(r, requireLogin) // auth untuk route tulis
 	authH.Register(r)
-	uploadH.Register(r)
+	uploadH.Register(r, requireLogin) // upload juga wajib login
 	r.Run(cfg.Server.Addr)
 }
```

Middleware `Auth` dibuat sekali dengan nama `requireLogin`, lalu dipakai untuk route produk dan route upload. Baris `NoRoute` dan `NoMethod` hanya berubah spasinya, dirapikan oleh `gofmt` (alat bawaan Go untuk merapikan kode).

## Langkah 25: jalankan dan coba (1/2)

Login dulu untuk mendapat token (seperti langkah 20), lalu simpan di variabel terminal `TOKEN`. `jq -r .token` mengambil isi field `token` dari JSON login:

```bash
TOKEN=$(curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}' | jq -r .token)
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

| Percobaan | Status | Response |
| --- | --- | --- |
| `kopi.png` **tanpa** token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `kopi.png` | 201 | `{"url":"/uploads/b193323899594be1.png"}` |
| `virus.png` (teks) | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| `besar.jpg` 3 MB | 413 | `{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}}` |
| form tanpa file | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |
| body JSON | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"urls":["/uploads/dc4446c0b6557802.png","/uploads/e93232cee7be88ef.png"]}` |
| many: 6 file | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |

Perhatikan baris pertama (tanpa token ditolak 401) dan baris `virus.png` (ditolak 415, padahal namanya `.png`). Upload yang berhasil sekarang menjawab URL dengan nama acak.

## Langkah 25: jalankan dan coba (2/2)

Kekurangan langkah 24, dicoba lagi:

| Percobaan | Langkah 24 | Langkah 25 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` (3 MB) | 413, tapi `kopi.png` sudah tersimpan | 413, isi `uploads` tidak bertambah: **tidak ada** yang tersimpan |
| many: `kopi.png` + `virus.png` | `virus.png` lolos | 415, isi `uploads` tidak bertambah |
| `raksasa.png` 50 MB, `--limit-rate 10M` | 413 setelah 5,0 detik, 52.429.001 byte terkirim, file sementara 50 MB tertinggal | 413 `too_large` setelah **1,1 detik**, hanya 11.599.872 byte terkirim, folder temp kosong |
| disk gagal saat menyimpan file kedua | (belum dicoba) | 500, isi `uploads` tidak bertambah: `kopi.png` yang sempat tersimpan dihapus lagi |

Perhatikan kolom "Langkah 25": tidak ada lagi file yang tersimpan setengah, dan file 50 MB ditolak setelah 1,1 detik, bukan setelah semuanya terkirim.

Baris terakhir disimulasikan dengan `ulimit -f 1000` sebelum menjalankan server. `ulimit -f` membatasi ukuran file yang boleh ditulis program (di sini sekitar 1 MB). Lalu kami mengirim `kopi.png` + `galeri.png` (PNG asli 1,4 MB). Penyebabnya tercatat di log, tidak dikirim ke client:

```text
level=ERROR msg="request failed" error="write uploads/0ea3ebe156d801bb.png: file too large" request_id=af32d624b8d16747
```

## Langkah 25: tapi masih ada satu kekurangan

API memberi URL. Coba buka URL itu:

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -i localhost:8080/uploads/57f8b258ef93142a.png
```

| Request | Status | Response |
| --- | --- | --- |
| upload `kopi.png` | 201 | `{"url":"/uploads/57f8b258ef93142a.png"}` |
| `GET /uploads/57f8b258ef93142a.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |

Perhatikan baris kedua: 404. File-nya ada di folder `uploads`, tapi belum ada route yang menyajikannya. Gambar produk tidak bisa ditampilkan di aplikasi.

**Sekarang API kita bisa** menerima upload dengan pemeriksaan lengkap: hanya user yang login, ukuran dibatasi sejak awal, isi asli dicek, semua file berhasil atau tidak sama sekali, dan nama acak.

## Langkah 26: menyajikan gambar

Di langkah ini kamu akan membuat gambar yang sudah diunggah bisa dibuka lewat URL.

**Masalah:** URL dari langkah 25 dijawab 404.

Gin bisa menyajikan isi satu folder dengan satu baris, `r.Static`. "Static" artinya file disajikan apa adanya, tanpa handler yang mengolahnya:

```diff
 	authH.Register(r)
 	uploadH.Register(r, requireLogin) // upload juga wajib login
+	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
+	r.Static("/uploads", cfg.Upload.Dir)
 	r.Run(cfg.Server.Addr)
 }
```

- `r.Static("/uploads", dir)` mendaftarkan `GET /uploads/*filepath`. `*filepath` artinya "sisa alamat apa pun". Request `/uploads/abc.png` membaca file `abc.png` dari folder upload.
- Tidak bentrok dengan route upload, karena upload memakai awalan lain (`POST /images`). Kalau `Static` dan route lain memakai awalan yang sama, Gin panic saat start. Penjelasannya ada di [Golang Gin: Upload, File & Static](#gin--file-static).
- Gambar produk boleh dilihat siapa saja, jadi `Static` tidak memakai `Auth`.

## Langkah 26: jalankan dan coba

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -s -D - -o unduh.png localhost:8080/uploads/4c10e40cdcbc2ab5.png
cmp unduh.png kopi.png && echo SAMA
```

Upload menjawab `{"url":"/uploads/4c10e40cdcbc2ab5.png"}`. `-D -` mencetak header response, `-o unduh.png` menyimpan body ke file:

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 74
Content-Type: image/png
Last-Modified: Thu, 24 Dec 2026 03:49:18 GMT
X-Ratelimit-Remaining: 59
X-Request-Id: 90b2c2db72f0919c
Date: Thu, 24 Dec 2026 03:49:22 GMT

SAMA
```

- Perhatikan `200 OK` dan `Content-Type: image/png`: server mengirim gambar.
- `cmp` membandingkan dua file. Ia tidak menemukan perbedaan, jadi tercetak `SAMA`: file yang diunduh sama persis dengan yang diunggah.

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /uploads/tidakada.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `GET /uploads/` | 404 | halaman HTML kosong, nama file di folder tidak ditampilkan |
| `curl --path-as-is localhost:8080/uploads/../config.yaml` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}`: file di luar folder upload tidak terbaca |

`Content-Type: image/png` dipilih dari ekstensi file. Karena ekstensi diambil dari hasil deteksi isi (langkah 25), file teks tidak akan pernah disajikan sebagai gambar atau HTML.

## Langkah 26: di production

Menyimpan file di disk server cukup untuk belajar dan untuk aplikasi kecil. Di production, biasanya:

| Masalah disk lokal | Solusi yang umum |
| --- | --- |
| server lebih dari satu: file hanya ada di satu server | **object storage** (layanan khusus penyimpan file): Amazon S3, Google Cloud Storage, Cloudflare R2, MinIO |
| server atau container diganti saat **deploy** (memasang versi baru): file ikut hilang | object storage, terpisah dari server API |
| gambar membebani API dan bandwidth | **CDN** (jaringan server di banyak kota yang menyimpan salinan file) di depan storage |
| file besar lewat API memakan waktu dan koneksi | **presigned URL** (alamat upload sekali pakai dengan izin sementara): client mengunggah langsung ke storage |

Pemeriksaan di langkah 25 tetap sama. Yang berubah hanya fungsi `save`, dan URL yang dikembalikan menunjuk ke storage atau CDN. Bagian ini tidak dibuat di slide ini.

## Langkah 26: tapi masih ada kekurangan

Fitur API sudah lengkap. Sekarang lihat `main.go`:

```bash
wc -l cmd/api/main.go
```

```text
84 cmd/api/main.go
```

`main.go` sudah 84 baris. Semua rakitan ada di satu fungsi `main`: config, database, Redis, repository, service, handler, middleware, dan route.

- Setiap fitur baru menambah baris di sini.
- Tidak ada bagian yang bisa dipakai ulang, misalnya di test.

Di langkah 27 kita pecah menjadi fungsi-fungsi pembuat kecil.

**Sekarang API kita bisa** menerima, memeriksa, dan menyajikan gambar produk.

## Langkah 27: merakit dengan tangan

Di langkah ini kamu akan memecah `main.go` yang panjang menjadi fungsi-fungsi pembuat kecil.

**Masalah:** `main.go` sekarang 84 baris dan berisi semua rakitan: config, database, Redis, limiter, logger, dua repository, tiga service, tiga handler, tujuh middleware, dan route. Semuanya ada di satu fungsi, jadi sulit dibaca dan tidak bisa dipakai ulang di tempat lain.

Kita rapikan dengan pola yang sama seperti service di langkah 7: **setiap komponen** (bagian aplikasi, misalnya database atau handler) **punya fungsi pembuat sendiri**, dan semua yang ia butuhkan datang lewat parameter. Fungsi pembuat seperti ini disebut **provider**. Contohnya `NewProductService` yang sudah kita pakai sejak langkah 7.

| File baru | Isinya |
| --- | --- |
| `internal/platform/platform.go` | provider untuk database, Redis, limiter, dan logger |
| `internal/server/router.go` | provider untuk router Gin: middleware dan route |
| `internal/di/di.go` | satu fungsi yang memanggil semua provider dengan urutan yang benar |

## Langkah 27: platform (1/2)

Isinya sama dengan bagian awal `main.go` langkah 26, hanya dipecah per komponen. Yang pertama `NewDB`:

```go
// NewDB membuka PostgreSQL. Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // error "duplicate key" PostgreSQL -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	// buat tabel products dan users dari struct-nya (cukup untuk belajar)
	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}
```

- `NewDB` mengembalikan tiga nilai: database, sebuah fungsi `func()`, dan error.
- Fungsi kedua itu disebut **cleanup**: fungsi untuk menutup koneksi saat aplikasi berhenti, seperti mematikan kompor setelah selesai masak.

## Langkah 27: platform (2/2)

```go
func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}

func NewLogger() *slog.Logger {
	return slog.New(slog.NewTextHandler(os.Stdout, nil)) // format key=value
}
```

- `NewRedis` juga mengembalikan cleanup, sama seperti `NewDB`.
- `NewLimiter` dan `NewLogger` tidak membuka koneksi, jadi tidak butuh cleanup.

## Langkah 27: router (1/2)

Isinya sama dengan bagian akhir `main.go` langkah 26. Bedanya, sekarang semua yang dibutuhkan datang lewat parameter `NewRouter`:

```go
// NewRouter menyusun Gin: mode, middleware, lalu semua route
func NewRouter(
	cfg *config.Config,
	logger *slog.Logger,
	limiter *redis_rate.Limiter,
	authSvc *service.AuthService,
	products *handler.ProductHandler,
	auth *handler.AuthHandler,
	uploads *handler.UploadHandler,
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // kosong, tanpa middleware bawaan
	r.HandleMethodNotAllowed = true // method salah dijawab 405, bukan 404
	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
```

Setiap parameter adalah satu komponen yang sudah dibuat provider lain: config, logger, limiter, service auth, dan tiga handler.

## Langkah 27: router (2/2)

```go
	r.Use(
		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
		middleware.Logger(logger),         // 2. satu baris log per request
		middleware.ErrorHandler(logger),   // 3. c.Errors -> response JSON
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
			AllowOrigins:  cfg.CORS.Origins, // dari config.yaml
			AllowMethods:  []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders:  []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{"X-Request-ID"}, // header yang boleh dibaca JavaScript
			MaxAge:        10 * time.Minute,         // browser menyimpan hasil preflight
		}),
		middleware.RateLimit(limiter, cfg.Rate),       // 6. batas request per IP
		middleware.Timeout(cfg.Server.RequestTimeout), // 7. batas waktu per request
	)
	r.NoRoute(handler.NoRoute)   // 404 dalam bentuk JSON
	r.NoMethod(handler.NoMethod) // 405 dalam bentuk JSON
	requireLogin := middleware.Auth(authSvc)
	products.Register(r, requireLogin) // auth untuk route tulis
	auth.Register(r)
	uploads.Register(r, requireLogin) // upload juga wajib login
	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
```

Middleware, route produk, auth, upload, dan `r.Static`, sama seperti sebelumnya. Nama `auth` sudah dipakai parameter `*handler.AuthHandler`, jadi middleware login di sini bernama `requireLogin`.

## Langkah 27: merakit di satu fungsi (1/2)

File `internal/di/di.go` (`di` singkatan dari dependency injection). Urutannya dari bawah ke atas, dimulai dari koneksi:

```go
// InitializeRouter merakit semua komponen dengan tangan, dari bawah ke atas.
// Fungsi kedua (cleanup) menutup database dan Redis saat aplikasi berhenti.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	// 1. koneksi keluar: database, Redis, dan yang dibangun di atasnya
	db, closeDB, err := platform.NewDB(cfg.Database)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // database sudah terbuka: tutup lagi sebelum keluar
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)
	logger := platform.NewLogger()
```

Kalau Redis gagal dibuka, database yang sudah terbuka ditutup lagi (`closeDB()`) sebelum keluar.

## Langkah 27: merakit di satu fungsi (2/2)

```go
	// 2. repository -> service -> handler, sama seperti langkah 8
	productRepo := repository.NewGorm(db)
	userRepo := repository.NewGormUser(db)
	productSvc := service.NewProductService(productRepo, rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	productH := handler.NewProductHandler(productSvc)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))

	// 3. router Gin dengan semua middleware dan route
	r := server.NewRouter(cfg, logger, limiter, authSvc, productH, authH, uploadH)

	cleanup := func() {
		closeRedis()
		closeDB()
	}
	return r, cleanup, nil
}
```

- Lalu repository, service, handler, dan terakhir router.
- `cleanup` menutup Redis lalu database, kebalikan dari urutan membukanya.

```anim
{
  "title": "Urutan merakit di di.go",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "database", "sub": "`NewDB`"},
    {"id": "redis", "label": "Redis", "sub": "`NewRedis`"},
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "router", "label": "router", "sub": "`NewRouter`"}
  ],
  "edges": [
    {"from": "db", "to": "redis"},
    {"from": "redis", "to": "repo"},
    {"from": "repo", "to": "svc"},
    {"from": "svc", "to": "h"},
    {"from": "h", "to": "router"},
    {"from": "redis", "to": "db", "label": "cleanup", "dashed": true}
  ],
  "steps": [
    {"nodes": ["db"], "text": "Rakitan dimulai dari koneksi: database dibuka dulu."},
    {"nodes": ["redis"], "edges": ["db>redis"], "text": "Lalu Redis; kalau Redis gagal dibuka, database ditutup lagi (`closeDB()`)."},
    {"nodes": ["repo"], "edges": ["redis>repo"], "text": "Lalu repository."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "text": "Lalu service."},
    {"nodes": ["h"], "edges": ["svc>h"], "text": "Lalu handler."},
    {"nodes": ["router"], "edges": ["h>router"], "text": "Terakhir router, yang dikembalikan `di.InitializeRouter(cfg)` ke `main`."},
    {"nodes": ["redis", "db"], "edges": ["redis>db"], "token": {"edge": "redis>db", "label": "tutup"}, "text": "`cleanup` menutup Redis lalu database, kebalikan dari urutan membukanya."}
  ]
}
```

## Langkah 27: main.go yang baru

```go
package main

import (
	"log"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	r, cleanup, err := di.InitializeRouter(cfg) // rakit semua komponen
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // tutup Redis lalu database

	r.Run(cfg.Server.Addr)
}
```

- `di.InitializeRouter(cfg)` merakit semua komponen dan mengembalikan router.
- `defer cleanup()` menutup Redis dan database saat `main` selesai.

Dari 84 baris menjadi 22 baris. Perilaku API tidak berubah:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Upload juga tetap jalan: `POST /images` dengan token dijawab 201 `{"url":"/uploads/a1922ec3a1736588.png"}`, dan URL itu dijawab 200 `image/png`.

Perhatikan `MISS` lalu `HIT`, dan jatah rate limit yang turun (59, 58): cache dan rate limit tetap bekerja. Kalau Redis tidak bisa dihubungi saat start (kami coba dengan `APP_REDIS_ADDR=127.0.0.1:16391`, port yang tidak dipakai), server berhenti dengan pesan jelas:

```text
2026/12/24 10:44:35 init: redis: dial tcp 127.0.0.1:16391: i/o timeout
```

## Langkah 27: tapi masih ada kekurangan

`di.go` (47 baris) kita tulis dan rawat sendiri. Untuk menambah satu komponen, kita harus:

- memanggil provider-nya di urutan yang benar,
- meneruskan parameternya satu per satu,
- menutup koneksi yang sudah terbuka kalau ada yang gagal.

Lupa menutup koneksi tidak membuat **compile** (proses Go mengubah kode menjadi program) gagal, jadi kesalahannya tidak langsung ketahuan.

Di langkah 28, **Wire** menulis fungsi ini untuk kita.

**Sekarang API kita bisa** dirakit oleh satu fungsi yang urutannya jelas, dan `main.go` tinggal 22 baris.

## Langkah 28: Google Wire

Di langkah ini kamu akan membiarkan alat bernama Wire menulis kode rakitan untuk kita.

**Masalah:** `di.go` harus kita tulis dan rawat sendiri. Setiap ada komponen baru, kita harus memikirkan urutannya, meneruskan parameter yang tepat, dan tidak lupa menutup koneksi kalau ada yang gagal. Semakin besar aplikasinya, semakin mudah salah.

**Wire** (buatan Google) menulis fungsi seperti `di.go` untuk kita. Kita cukup memberi daftar provider. Wire melihat apa yang dibutuhkan (parameter) dan apa yang dihasilkan setiap provider, lalu menyusun urutannya sendiri. Seperti resep: Wire tahu telur harus dikocok dulu sebelum digoreng. Hasilnya kode Go biasa, tanpa **refleksi** (trik memeriksa tipe saat program berjalan).

`go install` memasang perintah `wire` di komputer kamu. `go get` menambahkan library Wire ke project.

```bash
go install github.com/google/wire/cmd/wire@latest
go get github.com/google/wire
```

## Langkah 28: wire.go

`di.go` dihapus. Penggantinya `internal/di/wire.go`, yang hanya berisi daftar bahan (bagian `import` tidak ditampilkan):

```go
//go:build wireinject

package di
```

```go
// InitializeRouter hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Database", "Redis", "Cache", "Auth", "Upload"),
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		platform.NewLogger,
		repository.NewGorm,
		repository.NewGormUser,
		service.NewProductService,
		service.NewAuthService,
		service.NewUploadService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
```

- Baris `//go:build wireinject` membuat file ini **tidak ikut** build biasa. File ini hanya dibaca oleh perintah `wire`.
- `wire.Build(...)` berisi daftar semua provider, tanpa urutan tertentu.
- `wire.FieldsOf` memecah `Config` menjadi bagian-bagiannya (`cfg.Database`, `cfg.Redis`, ...), sama seperti yang kita tulis sendiri di `di.go`.
- `return nil, nil, nil` hanya pengisi. Isi fungsi ini tidak pernah dijalankan.

## Langkah 28: hasil wire (1/2)

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Perintah `wire` menulis file baru `wire_gen.go`. Isinya fungsi rakitan yang dibuat otomatis (kamu tidak perlu mengubahnya). Bagian pertama membuka koneksi:

```go
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	logger := platform.NewLogger()
	redisConfig := cfg.Redis
	client, cleanup, err := platform.NewRedis(redisConfig)
	if err != nil {
		return nil, nil, err
	}
	limiter := platform.NewLimiter(client)
	databaseConfig := cfg.Database
	db, cleanup2, err := platform.NewDB(databaseConfig)
	if err != nil {
		cleanup()
		return nil, nil, err
	}
```

Kalau database gagal dibuka, `cleanup()` menutup Redis yang sudah terbuka, sama seperti `closeDB()` di `di.go`.

## Langkah 28: hasil wire (2/2)

Bagian kedua membuat repository, service, handler, dan router, lalu mengembalikan fungsi cleanup:

```go
	userRepository := repository.NewGormUser(db)
	authConfig := cfg.Auth
	authService := service.NewAuthService(userRepository, authConfig)
	productRepository := repository.NewGorm(db)
	cacheConfig := cfg.Cache
	productService := service.NewProductService(productRepository, client, cacheConfig)
	productHandler := handler.NewProductHandler(productService)
	authHandler := handler.NewAuthHandler(authService)
	uploadConfig := cfg.Upload
	uploadService := service.NewUploadService(uploadConfig)
	uploadHandler := handler.NewUploadHandler(uploadService)
	engine := server.NewRouter(cfg, logger, limiter, authService, productHandler, authHandler, uploadHandler)
	return engine, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

Wire mencari sendiri provider mana yang menghasilkan setiap parameter. Misalnya `NewProductHandler` butuh `productService`, jadi `NewProductService` dipanggil lebih dulu.

## Langkah 28: sama dengan buatan tangan

Bandingkan `wire_gen.go` dengan `di.go` dari langkah 27.

**Yang sama:** provider yang dipanggil, dan bentuk fungsinya `InitializeRouter(cfg) (*gin.Engine, func(), error)`. Karena itu **`main.go` tidak berubah satu baris pun**.

**Yang berbeda** (hasil akhirnya tetap sama):

| Hal | Bedanya |
| --- | --- |
| Urutan membuka | `di.go` membuka database dulu, lalu Redis. Wire membuka Redis dulu, lalu database. |
| Saat berhenti | `di.go` menutup Redis lalu database. Wire memanggil `cleanup2()` (database) lalu `cleanup()` (Redis). |
| Nama variabel | `di.go` memakai `productSvc`, `authH`, ... Wire mengambil dari nama tipe: `productService`, `authHandler`, ... |

Bandingkan kedua folder dengan `diff -rq`. Hanya file Wire dan `go.mod`/`go.sum` yang berbeda:

```text
Files step27/go.mod and step28/go.mod differ
Files step27/go.sum and step28/go.sum differ
Only in step27/internal/di: di.go
Only in step28/internal/di: wire.go
Only in step28/internal/di: wire_gen.go
```

## Langkah 28: kalau ada bahan yang kurang

Wire gagal sebelum program dijalankan, jadi kesalahan langsung ketahuan. Misalnya, kalau `platform.NewRedis` lupa didaftarkan:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:48:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (.../internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

Cara membaca pesan ini: `no provider found for *redis.Client` artinya tidak ada provider yang membuat client Redis. Baris `needed by` menunjukkan siapa yang membutuhkannya: `NewLimiter`, lalu `NewRouter`.

## Langkah 28: perilaku API tetap sama

Dengan `wire_gen.go`, perilaku API tetap sama:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |
| `POST /images` dengan token, `image=@kopi.png` | 201 | `{"url":"/uploads/90c052e14db09b4e.png"}` | |

Setiap kali menambah provider baru, cukup daftarkan di `wire.go` lalu jalankan `wire ./internal/di` lagi. Penjelasan lengkap ada di [Golang Wire](#wire--pengantar).

## Langkah 28: tapi masih ada kekurangan (1/2)

`main.go` masih memakai `r.Run()`. Apa yang terjadi kalau server dimatikan saat ada request yang sedang berjalan?

Kami kirim POST yang diunggah lambat (`lambat.json`: produk dengan banyak spasi, 3 KB, dikirim 1000 byte per detik). Lalu 1 detik kemudian kami mengirim **SIGTERM**, yaitu sinyal "tolong berhenti" dari sistem operasi ke program. Sinyal ini dikirim saat deploy atau saat menjalankan `kill`:

```bash
curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  --data-binary @lambat.json
# di terminal lain, 1 detik kemudian
kill -TERM <PID server>
```

```text
curl: (52) Empty reply from server
 [000]
```

Perhatikan `Empty reply from server` dan status `[000]`: server langsung mati. POST terputus di tengah jalan tanpa jawaban. Client tidak tahu apakah produknya tersimpan atau tidak.

## Langkah 28: tapi masih ada kekurangan (2/2)

Client nakal bisa membuka koneksi lalu mengirim header **sangat pelan**, tanpa pernah selesai:

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
time timeout 20 cat <&3
```

- Baris 1 membuka koneksi **TCP** (saluran dasar tempat HTTP berjalan) ke server, dengan fitur bawaan bash.
- Baris 2 mengirim header tanpa baris kosong penutup, jadi server menunggu sisanya.
- Baris 3 menunggu paling lama 20 detik sampai server menjawab atau menutup koneksi.

```text
real	0m20.003s
```

`real 0m20.003s` artinya kita menunggu 20 detik penuh. **Exit code** (angka yang dikembalikan program saat selesai) `124` artinya `timeout` yang menghentikan `cat`. Server masih menunggu dan tidak pernah menutup koneksi. Ratusan koneksi seperti ini bisa menghabiskan kemampuan server (serangan **slowloris**).

Di langkah 29 kita pakai `http.Server` dengan batas waktu, plus **graceful shutdown** (mematikan server dengan sopan: selesaikan dulu yang sedang dilayani).

**Sekarang API kita bisa** bertambah komponen tanpa menulis kode rakitan dengan tangan.

## Langkah 29: server yang aman di production

Di langkah ini kamu akan memberi server batas waktu, dan membuatnya berhenti dengan sopan.

**Masalah:** `r.Run()` di `main.go` memakai `http.Server` tanpa batas waktu. Client yang sengaja mengirim header sangat lambat bisa menahan koneksi selamanya. Selain itu, saat server dimatikan (deploy baru, Ctrl+C), request yang sedang berjalan langsung terputus.

Pertama, `http.Server` (server HTTP bawaan Go, yang selama ini dibuat diam-diam oleh `r.Run()`) dengan batas waktu di `internal/server/http.go`:

```go
// NewHTTPServer: http.Server dengan batas waktu, supaya client yang lambat
// atau nakal tidak bisa menahan koneksi selamanya.
func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              srv.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // batas membaca header request
		ReadTimeout:       10 * time.Second, // batas membaca seluruh request
		WriteTimeout:      15 * time.Second, // batas menulis response
		IdleTimeout:       60 * time.Second, // koneksi keep-alive yang menganggur
	}
}
```

- `ReadHeaderTimeout: 5 * time.Second`: kalau header belum lengkap dalam 5 detik, koneksi ditutup. Ini yang mengatasi slowloris.
- Tiga batas lain membatasi waktu membaca request, menulis response, dan koneksi yang menganggur.

## Langkah 29: Wire membuat http.Server

Provider `NewHTTPServer` ditambahkan ke `wire.go`, dan `InitializeRouter` diganti `InitializeServer` yang mengembalikan `*http.Server`:

```diff
 
 import (
-	"github.com/gin-gonic/gin"
+	"net/http"
+
 	"github.com/google/wire"
 
@@ ... @@
 )
 
-// InitializeRouter hanya daftar bahan. Perintah `wire` membaca file ini
+// InitializeServer hanya daftar bahan. Perintah `wire` membaca file ini
 // lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
-func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
+func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
 	wire.Build(
 		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
-		wire.FieldsOf(new(*config.Config), "Database", "Redis", "Cache", "Auth", "Upload"),
+		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Auth", "Upload"),
 		platform.NewDB,
 		platform.NewRedis,
@@ ... @@
 		handler.NewUploadHandler,
 		server.NewRouter,
+		server.NewHTTPServer,
 	)
 	return nil, nil, nil
```

- `"Server"` ditambahkan ke `wire.FieldsOf`, karena `NewHTTPServer` butuh `cfg.Server` (alamat server).
- Setelah `wire ./internal/di` dijalankan lagi, `main.go` mendapat `*http.Server` yang siap dipakai.

## Langkah 29: graceful shutdown, idenya

**Graceful shutdown** artinya mematikan server dengan sopan. Seperti restoran yang mau tutup: pintu dikunci untuk tamu baru, tapi tamu yang sudah makan dibiarkan selesai.

Urutannya, dan baris kode di `main.go` yang mengerjakannya:

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | server mulai melayani request di goroutine terpisah | `go func() { ... srv.ListenAndServe() ... }()` |
| 2 | `main` menunggu Ctrl+C atau SIGTERM | `<-ctx.Done()` |
| 3 | sinyal datang: server berhenti menerima request baru | `srv.Shutdown(shutdownCtx)` |
| 4 | server menunggu request yang sedang berjalan, maksimal 10 detik | `context.WithTimeout(..., 10*time.Second)` |
| 5 | Redis dan database ditutup, program keluar | `defer cleanup()` |

```anim
{
  "title": "Graceful shutdown: tamu baru ditolak, tamu lama selesai",
  "layout": "sequence",
  "nodes": [
    {"id": "sig", "label": "sinyal", "sub": "Ctrl+C / SIGTERM"},
    {"id": "main", "label": "`main`"},
    {"id": "srv", "label": "server", "sub": "goroutine"},
    {"id": "res", "label": "Redis + DB"}
  ],
  "edges": [
    {"from": "main", "to": "srv", "label": "`go func()`"},
    {"from": "main", "to": "main", "id": "wait", "label": "`<-ctx.Done()`"},
    {"from": "sig", "to": "main", "label": "SIGTERM"},
    {"from": "main", "to": "srv", "id": "stop", "label": "`Shutdown`"},
    {"from": "srv", "to": "srv", "id": "drain", "label": "maks 10 dtk"},
    {"from": "main", "to": "res", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["main", "srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "srv"}, "text": "Server mulai melayani request di goroutine terpisah."},
    {"nodes": ["main"], "edges": ["wait"], "text": "`main` menunggu Ctrl+C atau SIGTERM."},
    {"nodes": ["sig", "main"], "edges": ["sig>main"], "token": {"edge": "sig>main", "label": "sinyal"}, "text": "Sinyal datang: bel `ctx` berbunyi."},
    {"nodes": ["main", "srv"], "edges": ["stop"], "token": {"edge": "stop", "label": "Shutdown"}, "text": "`srv.Shutdown` membuat server berhenti menerima request baru."},
    {"nodes": ["srv"], "edges": ["drain"], "text": "Server menunggu request yang sedang berjalan, maksimal 10 detik."},
    {"nodes": ["main", "res"], "edges": ["main>res"], "token": {"edge": "main>res", "label": "tutup"}, "text": "Redis dan database ditutup (`defer cleanup()`), program keluar."}
  ]
}
```

Tiga slide berikutnya menunjukkan `main.go` bagian demi bagian.

## Langkah 29: graceful shutdown (1/3)

Bagian awal `main`:

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	srv, cleanup, err := di.InitializeServer(cfg) // dibuat oleh Wire
	if err != nil {
		log.Fatalf("init: %v", err)
	}
	defer cleanup() // tutup Redis lalu database

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
```

- `di.InitializeServer(cfg)` dibuat oleh Wire dan mengembalikan `*http.Server`. `defer cleanup()` baru jalan di akhir `main` (nomor 5).
- `signal.NotifyContext(...)` membuat `ctx` yang **batal** begitu program menerima Ctrl+C (`os.Interrupt`) atau SIGTERM. Anggap `ctx` sebagai bel: diam selama server berjalan, berbunyi saat ada perintah berhenti.
- `defer stop()` berhenti mendengarkan sinyal saat `main` selesai.

## Langkah 29: graceful shutdown (2/3)

Server dijalankan, lalu `main` menunggu (nomor 1 dan 2):

```go
	go func() {
		log.Printf("listening on %s", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	log.Println("shutting down...")
```

- `go func() { ... }()` menjalankan isinya di goroutine baru, di samping `main`. Tanpa `go`, `main` akan terjebak di `ListenAndServe` (fungsi ini terus melayani request dan tidak selesai sendiri), dan tidak pernah sampai ke baris berikutnya.
- Saat server ditutup oleh `Shutdown`, `ListenAndServe` selesai dengan `http.ErrServerClosed`. Itu normal, jadi tidak dianggap gagal. Error lain menghentikan program lewat `log.Fatalf`.
- `<-ctx.Done()`: `main` berhenti di baris ini dan menunggu sampai `ctx` batal, yaitu saat sinyal datang.

## Langkah 29: graceful shutdown (3/3)

Sinyal sudah datang. Sekarang server ditutup dengan sopan (nomor 3 dan 4):

```go
	// berhenti menerima request baru, tunggu yang sedang berjalan (maks. 10 detik)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		log.Printf("shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

- `context.WithTimeout(..., 10*time.Second)` adalah batas waktu menunggu: 10 detik.
- `srv.Shutdown(shutdownCtx)` berhenti menerima request baru, lalu menunggu request yang sedang berjalan selesai. Kalau masih ada yang berjalan setelah 10 detik, `Shutdown` berhenti menunggu dan error-nya dicatat di log.
- Setelah `main` selesai, `defer cleanup()` dari bagian (1/3) menutup Redis dan database (nomor 5).

## Langkah 29: jalankan dan coba

Kami login dulu untuk mendapat token, lalu mengirim satu POST yang sengaja diunggah lambat (body 3 KB dengan `curl --limit-rate 1000`), lalu mengirim SIGTERM 1 detik kemudian:

| Waktu | Kejadian |
| --- | --- |
| 10:45:07 | POST mulai diunggah |
| 10:45:08 | SIGTERM dikirim, log: `shutting down...` |
| 10:45:08 | request baru tidak dilayani (curl menyerah setelah 2 detik tanpa jawaban) |
| 10:45:11 | POST yang sedang berjalan tetap selesai: **201** `{"id":7,"name":"Roti Bakar","price":15000}` |
| 10:45:11 | log: `server stopped`, program keluar |

Perhatikan jam 10:45:11: POST yang sedang berjalan tetap selesai dengan **201**, tiga detik setelah SIGTERM. Tanpa graceful shutdown, POST itu akan terputus di tengah jalan (lihat langkah 28). Penjelasan lengkap ada di [Golang Gin: Server](#gin--server).

## Langkah 29: header pelan, dicoba lagi

Percobaan header pelan dari langkah 28, diulang dengan kode langkah 29:

```text
real	0m5.003s
```

Exit code `0`: `cat` selesai sendiri karena server **menutup koneksi** setelah 5 detik (`ReadHeaderTimeout`). Di langkah 28, koneksi yang sama masih terbuka setelah 20 detik.

## Langkah 29: mode debug dan release

Output saat server langkah 29 start:

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (8 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (8 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (9 handlers)
...
2026/12/24 11:11:44 listening on :8080
```

Ini **mode debug**, bawaan Gin. Setiap start, Gin mencetak peringatan dan daftar semua route beserta nama fungsi di dalam kode. Berguna saat belajar, tapi di production hanya mengotori log dan memperlihatkan isi kode. Gin sendiri menyarankan **mode release** (mode untuk server sungguhan), lihat baris `Switch to "release" mode in production`.

## Langkah 29: pindah ke mode release

Kode kita sudah siap sejak langkah 10: kita memanggil `gin.SetMode(cfg.Server.Mode)` (sekarang di `server/router.go`), dan `config.yaml` berisi `server.mode: debug`. Jadi cukup ganti lewat env, tanpa mengubah kode:

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

```text
2026/12/24 11:11:47 listening on :8080
time=2026-12-24T11:11:49.728+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=2.49019ms request_id=bd6b0aeefa9e9d48
```

Peringatan dan daftar route hilang. Yang tersisa hanya log kita sendiri, satu baris per request. Di server production, isi `APP_SERVER_MODE=release` (atau ubah `mode` di `config.yaml`).

## Langkah 29: di belakang Nginx atau load balancer

Sejak langkah 18, router memanggil `r.SetTrustedProxies(nil)`: header `X-Forwarded-For` tidak dipercaya, jadi `c.ClientIP()` adalah alamat yang tersambung langsung ke server. Itu benar kalau client tersambung langsung.

Di production, API sering berada di belakang **Nginx** (program yang biasa dipasang di depan API sebagai pintu masuk) atau **load balancer** (pembagi request ke beberapa server). Keduanya adalah **proxy**: perantara. Yang tersambung ke server hanyalah proxy itu, dan IP client asli dikirim proxy lewat header `X-Forwarded-For`.

Kami cek dengan `httptest` (alat test bawaan Go, dibahas di langkah 30), dengan proxy di `10.0.0.5` dan `SetTrustedProxies(nil)`:

| Request lewat proxy | `c.ClientIP()` |
| --- | --- |
| user A, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| user B, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |

Semua user terlihat sebagai `10.0.0.5` (IP proxy). Akibatnya limit 60 request per menit dibagi **semua orang sekaligus**.

## Langkah 29: percayai hanya IP proxy kita

Solusinya: beri tahu Gin bahwa `10.0.0.5` adalah proxy kita, dengan `r.SetTrustedProxies([]string{"10.0.0.5"})`. Hasilnya:

| Request | `c.ClientIP()` |
| --- | --- |
| user A lewat proxy, `X-Forwarded-For: 1.2.3.4` | `1.2.3.4` |
| user B lewat proxy, `X-Forwarded-For: 5.6.7.8` | `5.6.7.8` |
| langsung dari `203.0.113.9`, dengan `X-Forwarded-For: 1.2.3.4` palsu | `203.0.113.9` |

- Dua baris pertama: setiap user kembali punya IP sendiri, jadi setiap user punya jatah rate limit sendiri.
- Baris terakhir: request itu tidak datang dari proxy kita, jadi header-nya diabaikan. Header palsu dari luar tidak bisa menipu server.

## Langkah 29: tapi masih ada kekurangan

Selama 29 langkah, setiap perubahan kita cek dengan tangan:

1. menyalakan PostgreSQL dan Redis,
2. menjalankan server,
3. mengirim curl satu per satu,
4. membaca output-nya dengan mata.

Kalau nanti ada yang mengubah `ErrorHandler` dan jawaban 404 menjadi salah, tidak ada yang memberi tahu sampai client mengeluh.

Di langkah 30 kita tulis **test otomatis**: pengecekan seperti curl tadi dijalankan dengan satu perintah `go test`, tanpa database.

**Sekarang API kita bisa** dimatikan dan di-deploy ulang tanpa memutus request yang sedang berjalan.

## Langkah 30: testing dengan httptest

Di langkah ini kamu akan menulis test otomatis: kode yang mengecek perilaku API untuk kita.

**Kegunaan:** memastikan API tetap benar setiap kali kode diubah, cukup dengan satu perintah `go test`. Test ini tidak butuh PostgreSQL, Redis, atau server yang menyala.

**Masalah:** selama 29 langkah, setiap perubahan kita cek dengan menjalankan server lalu mengirim curl satu per satu. Cara itu lambat, mudah ada yang terlewat, dan butuh database yang menyala.

Alat yang dipakai, semuanya bawaan Go:

| Alat | Gunanya |
| --- | --- |
| package `testing` | file `xxx_test.go` berisi fungsi `TestXxx(t *testing.T)`, dijalankan dengan `go test` |
| `httptest.NewRequest` | membuat request palsu, tanpa jaringan |
| `httptest.NewRecorder` | buku catatan response palsu: handler menulis status, header, dan body ke sini, bukan ke jaringan |
| `r.ServeHTTP(w, req)` | menjalankan request lewat router Gin, sama seperti server asli |

Bayangkan menguji resep di dapur latihan: bahan dan pembelinya pura-pura, tapi resep dan kokinya asli. Request dan response di test juga "pura-pura" (tidak lewat jaringan), tapi router, middleware, dan handler-nya asli.

## Langkah 30: idenya

Satu test sama dengan satu curl, hanya tanpa jaringan. Contohnya mengecek `GET /products/1`:

| No | Yang terjadi | Kodenya | Kalau dengan curl |
| --- | --- | --- | --- |
| 1 | buat router yang sama dengan aplikasi | `r := newTestRouter(t)` | `go run ./cmd/api` |
| 2 | buat request palsu | `httptest.NewRequest(http.MethodGet, "/products/1", nil)` | `curl localhost:8080/products/1` |
| 3 | siapkan buku catatan kosong untuk response | `w := httptest.NewRecorder()` | layar terminal |
| 4 | jalankan request lewat router. Middleware dan handler bekerja seperti biasa, tapi jawabannya ditulis ke `w`, bukan ke jaringan | `r.ServeHTTP(w, req)` | server menjawab lewat jaringan |
| 5 | baca buku catatan: status, header, dan body | `w.Code`, `w.Header()`, `w.Body.String()` | membaca output dengan mata |
| 6 | bandingkan dengan yang diharapkan. Kalau berbeda, laporkan gagal | `t.Errorf(...)` | "lho, kok 404?" |

`nil` di nomor 2 artinya request tanpa body.

```anim
{
  "title": "Satu test: request palsu lewat router asli",
  "layout": "sequence",
  "nodes": [
    {"id": "test", "label": "test"},
    {"id": "router", "label": "router", "sub": "middleware + handler"},
    {"id": "w", "label": "`w`", "sub": "recorder"}
  ],
  "edges": [
    {"from": "test", "to": "test", "id": "mk", "label": "`newTestRouter`"},
    {"from": "test", "to": "test", "id": "req", "label": "`NewRequest`"},
    {"from": "test", "to": "test", "id": "rec", "label": "`NewRecorder`"},
    {"from": "test", "to": "router", "label": "`ServeHTTP(w, req)`"},
    {"from": "router", "to": "w", "label": "status, body"},
    {"from": "test", "to": "w", "label": "baca"},
    {"from": "test", "to": "test", "id": "cmp", "label": "`t.Errorf`"}
  ],
  "steps": [
    {"nodes": ["test", "router"], "edges": ["mk"], "text": "Buat router yang sama dengan aplikasi."},
    {"nodes": ["test"], "edges": ["req"], "text": "Buat request palsu, tanpa jaringan."},
    {"nodes": ["test", "w"], "edges": ["rec"], "text": "Siapkan buku catatan kosong `w` untuk response."},
    {"nodes": ["router", "w"], "edges": ["test>router", "router>w"], "token": {"edge": "test>router", "label": "req"}, "text": "Request dijalankan lewat router; middleware dan handler bekerja, tapi jawabannya ditulis ke `w`, bukan ke jaringan."},
    {"nodes": ["test", "w"], "edges": ["test>w"], "token": {"edge": "test>w", "label": "w.Code", "back": true}, "text": "Baca buku catatan: status, header, dan body."},
    {"nodes": ["test"], "edges": ["cmp"], "text": "Bandingkan dengan yang diharapkan; kalau berbeda, `t.Errorf` melaporkan gagal."}
  ]
}
```

## Langkah 30: router untuk test (1/2)

File baru `internal/server/router_test.go`. `newTestRouter` dimulai dengan config kecil khusus test:

```go
// newTestRouter: router yang sama persis dengan aplikasi, tapi tanpa PostgreSQL dan Redis.
func newTestRouter(t *testing.T) *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // wajib diisi untuk cors.New
		Rate:   config.RateConfig{PerMinute: 60},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute},
		// folder upload sementara, dihapus otomatis setelah test; batas kecil supaya body test kecil
		Upload: config.UploadConfig{Dir: t.TempDir(), MaxFileSize: 1 << 10, MaxFiles: 2},
	}
```

- `Upload.Dir` diisi `t.TempDir()`: folder sementara yang dihapus otomatis setelah test selesai. Karena itu `newTestRouter` sekarang menerima `t`.
- `CORS.Origins` wajib diisi. Tanpa itu, test pertama kami gagal dengan `panic: conflict settings: all origins disabled` dari `cors.New`.

## Langkah 30: router untuk test (2/2)

Lalu router dibuat, tanpa PostgreSQL dan Redis:

```go
	// Redis sengaja tidak ada: setiap koneksi langsung gagal, tanpa coba ulang.
	// Cache dan rate limit sudah dibuat tetap jalan saat Redis mati.
	rdb := redis.NewClient(&redis.Options{
		Dialer: func(ctx context.Context, network, addr string) (net.Conn, error) {
			return nil, errors.New("no redis in tests")
		},
		MaxRetries:    -1,
		DialerRetries: 1,
	})
	log.SetOutput(io.Discard) // log "Redis mati" dari kode kita tidak perlu ikut di output test
	logging.Disable()         // begitu juga log dari library go-redis

	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
	authSvc := service.NewAuthService(nil, cfg.Auth) // repository user tidak dipakai di test ini
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache)
	return server.NewRouter(cfg, logger, platform.NewLimiter(rdb), authSvc,
		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc),
		handler.NewUploadHandler(service.NewUploadService(cfg.Upload)))
}
```

- Router dibuat oleh `server.NewRouter` yang sama dengan aplikasi (provider dari langkah 27), jadi semua middleware ikut dites.
- Database diganti `repository.NewMemory()` dari langkah 6. Inilah gunanya interface `ProductRepository`.
- Redis diganti client yang selalu gagal tersambung. Cache (langkah 11) dan rate limit (langkah 18) sudah dibuat tetap jalan saat Redis mati, jadi test tidak butuh Redis sungguhan.

## Langkah 30: test pertama

Test paling sederhana di file ini: satu request, lalu periksa header-nya.

```go
func TestGetSetsCacheHeader(t *testing.T) {
	r := newTestRouter(t)
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))

	// Redis mati: data tetap datang dari repository, jadi selalu MISS
	if got := w.Header().Get("X-Cache"); got != "MISS" {
		t.Errorf("X-Cache = %q, want MISS", got)
	}
	if w.Header().Get("X-Request-ID") == "" {
		t.Error("X-Request-ID is empty")
	}
}
```

| Baris | Artinya |
| --- | --- |
| `func TestGetSetsCacheHeader(t *testing.T)` | namanya diawali `Test`, jadi `go test` menjalankannya. `t` dipakai untuk melapor gagal |
| `w := httptest.NewRecorder()` | buku catatan kosong (nomor 3) |
| `r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))` | buat request `GET /products/1`, lalu jalankan lewat router (nomor 2 dan 4) |
| `w.Header().Get("X-Cache")` | baca header `X-Cache` dari buku catatan (nomor 5) |
| `t.Errorf(...)`, `t.Error(...)` | laporkan gagal, lalu lanjut ke baris berikutnya (nomor 6) |

Redis di test sengaja mati, jadi `X-Cache` selalu `MISS`, sama seperti saat Redis kami matikan di langkah 11.

## Langkah 30: test pertama, jalankan

`-run` memilih test berdasarkan namanya:

```bash
go test -v -run TestGetSetsCacheHeader ./internal/server/
```

```text
=== RUN   TestGetSetsCacheHeader
--- PASS: TestGetSetsCacheHeader (0.00s)
PASS
ok  	toko/internal/server	0.006s
```

`--- PASS` artinya semua pemeriksaan di test itu lulus. Tidak ada PostgreSQL, Redis, atau port yang dibuka.

**Kekurangannya:** test ini hanya mengecek satu request. Untuk produk kita ingin mengecek 12 request (daftar produk, satu produk, 404, 400, 401, ...). Kalau masing-masing ditulis sebagai fungsi seperti ini, akan ada 12 fungsi yang hampir sama. Yang berbeda hanya method, path, body, token, dan jawaban yang diharapkan. Bagian yang berbeda itulah yang kita jadikan **tabel**.

## Langkah 30: token untuk route tulis

```go
// token membuat JWT yang sah untuk user 1, ditandatangani dengan secret yang sama
func token(t *testing.T) string {
	claims := jwt.RegisteredClaims{Subject: "1", ExpiresAt: jwt.NewNumericDate(time.Now().Add(time.Hour))}
	s, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))
	if err != nil {
		t.Fatal(err)
	}
	return s
}
```

- Test membuat JWT sendiri dengan secret yang sama dengan config test (`secret` adalah konstanta `"test-secret"` di awal file).
- Middleware `Auth` tidak bisa membedakannya dari token hasil login.
- `t.Fatal` menghentikan test kalau token gagal dibuat.

## Langkah 30: table test (1/4)

**Table test** adalah cara menulis test dalam bentuk tabel. Setiap baris tabel adalah satu kasus: request yang dikirim, lalu status dan body yang diharapkan. Pertama, kolom-kolom tabelnya:

```go
func TestProductRoutes(t *testing.T) {
	tok := token(t)
	tests := []struct {
		name   string
		method string
		path   string
		body   string
		token  string
		status int
		want   string // body yang diharapkan, persis
	}{
```

`tests` adalah slice berisi struct tanpa nama. Field-nya adalah kolom tabel: nama kasus, method, path, body, token, status, dan body yang diharapkan.

## Langkah 30: table test (2/4)

Lalu baris-barisnya. Setiap `{...}` adalah satu kasus:

```go
		{"list products", "GET", "/products", "", "", 200,
			`[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]`},
		{"one product", "GET", "/products/1", "", "", 200,
			`{"id":1,"name":"Kopi","price":20000}`},
		{"product not found", "GET", "/products/99", "", "", 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"id is not a number", "GET", "/products/abc", "", "", 400,
			`{"error":{"code":"bad_request","message":"id must be a number"}}`},
		{"create without token", "POST", "/products", `{"name":"Susu","price":18000}`, "", 401,
			`{"error":{"code":"unauthorized","message":"login required"}}`},
		{"create with fake token", "POST", "/products", `{"name":"Susu","price":18000}`, "abc", 401,
			`{"error":{"code":"unauthorized","message":"invalid or expired token"}}`},
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
			`{"error":{"code":"bad_request","message":"invalid request"}}`},
		{"create ok", "POST", "/products", `{"name":"  Susu  ","price":18000}`, tok, 201,
			`{"id":3,"name":"Susu","price":18000}`},
		{"delete ok", "DELETE", "/products/2", "", tok, 204, ``},
		{"route not found", "GET", "/nope", "", "", 404,
			`{"error":{"code":"route_not_found","message":"route not found"}}`},
		{"wrong method", "PATCH", "/products", "", "", 405,
			`{"error":{"code":"method_not_allowed","message":"method not allowed"}}`},
	}
```

- Contoh baris ketiga: kirim `GET /products/99` tanpa body dan tanpa token, harapkan status 404 dengan body `not_found`.
- Menambah kasus baru cukup dengan menambah satu baris.

## Langkah 30: table test (3/4)

Lalu setiap baris tabel dikirim, dengan langkah 1 sampai 4 yang sama seperti test pertama:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t) // router baru per kasus: data selalu mulai dari Kopi dan Teh

			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", "application/json")
			if tt.token != "" {
				req.Header.Set("Authorization", "Bearer "+tt.token)
			}
			w := httptest.NewRecorder() // menangkap response, tanpa membuka port
			r.ServeHTTP(w, req)
```

| Baris | Artinya |
| --- | --- |
| `for _, tt := range tests` | ulangi untuk setiap baris tabel. `tt` adalah baris yang sedang dicek |
| `t.Run(tt.name, func(t *testing.T) {` | jalankan baris itu sebagai sub-test (test kecil di dalam test) dengan namanya sendiri |
| `r := newTestRouter(t)` | router baru untuk setiap kasus: data selalu mulai dari Kopi dan Teh, jadi kasus `delete ok` tidak memengaruhi kasus lain |
| `httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))` | request dari kolom tabel. `strings.NewReader` mengubah teks body menjadi reader (langkah 25) |
| `req.Header.Set(...)` | header JSON, dan header `Authorization` kalau kolom `token` diisi |
| `w := httptest.NewRecorder()`, `r.ServeHTTP(w, req)` | sama dengan test pertama |

## Langkah 30: table test (4/4)

Terakhir, isi buku catatan dibandingkan dengan kolom tabel (langkah 5 dan 6):

```go
			if w.Code != tt.status {
				t.Errorf("status = %d, want %d", w.Code, tt.status)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}
```

| Baris | Artinya |
| --- | --- |
| `w.Code != tt.status` | status yang didapat dibandingkan dengan kolom `status` |
| `got := w.Body.String(); got != tt.want` | body yang didapat (`got`), sebagai teks, harus **persis** sama dengan kolom `want` |
| `t.Errorf(...)` | catat kegagalan lalu tetap lanjut, jadi status dan body yang salah sama-sama terlihat |

Contohnya baris `product not found`: `w.Code` berisi 404 dan `w.Body` berisi `{"error":{"code":"not_found","message":"product not found"}}`. Keduanya sama dengan kolom tabel, jadi kasus ini lulus.

## Langkah 30: test untuk ErrorHandler (1/2)

File kedua, `internal/middleware/errors_test.go`, mengetes middleware `ErrorHandler` sendirian. Tabelnya:

```go
// Setiap error yang dicatat handler dengan c.Error harus menjadi status dan JSON yang benar.
func TestErrorHandler(t *testing.T) {
	gin.SetMode(gin.TestMode)
	tests := []struct {
		name   string
		err    error
		status int
		want   string
	}{
		{"AppError carries its own answer",
			apperror.New(409, "email_taken", "email already registered", nil), 409,
			`{"error":{"code":"email_taken","message":"email already registered"}}`},
		{"sentinel ErrNotFound, even when wrapped",
			fmt.Errorf("get product 9: %w", model.ErrNotFound), 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"timeout",
			fmt.Errorf("query: %w", context.DeadlineExceeded), 504,
			`{"error":{"code":"timeout","message":"server took too long to respond"}}`},
		{"other error: details are not sent",
			errors.New("wrong database password"), 500,
			`{"error":{"code":"internal","message":"something went wrong"}}`},
	}
```

- Setiap baris tabel berisi satu error yang dititipkan ke `c.Error`, lalu status dan body yang diharapkan.
- Baris kedua membungkus `ErrNotFound` dengan `fmt.Errorf("... %w", ...)`. `errors.Is` tetap mengenalinya, jadi jawabannya 404.

## Langkah 30: test untuk ErrorHandler (2/2)

Route kecilnya hanya memanggil `c.Error`, persis seperti handler kita:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := gin.New()
			r.Use(middleware.ErrorHandler(slog.New(slog.NewTextHandler(io.Discard, nil))))
			r.GET("/", func(c *gin.Context) {
				c.Error(tt.err) // persis seperti handler kita
			})
```

- Bagian akhirnya (memeriksa `w.Code` dan `w.Body`) sama dengan test router.

Test ini menjaga pemetaan error dari langkah 15, 16, dan 21: sentinel, `AppError`, dan timeout.

## Langkah 30: test upload (1/4)

Upload juga dites tanpa server. Body `multipart/form-data` dibuat dengan paket `mime/multipart`, sama seperti yang dilakukan curl `-F`:

```go
// tanda PNG di awal file; http.DetectContentType hanya melihat byte awal
const pngHead = "\x89PNG\r\n\x1a\n"

// multipartBody: body multipart/form-data dengan satu file di field "image".
// Kalau file kosong, form hanya berisi field teks (tanpa file).
func multipartBody(t *testing.T, file, content string) (*bytes.Buffer, string) {
	var buf bytes.Buffer
	w := multipart.NewWriter(&buf)
	if file == "" {
		w.WriteField("title", "kopi")
	} else {
		part, err := w.CreateFormFile("image", file)
		if err != nil {
			t.Fatal(err)
		}
		part.Write([]byte(content))
	}
	w.Close()
	return &buf, w.FormDataContentType() // "multipart/form-data; boundary=..."
}
```

`multipartBody` adalah fungsi bantu yang menyusun body multipart di memori, dengan satu file di field `image`.

## Langkah 30: test upload (2/4)

Tabel kasus upload:

```go
func TestUpload(t *testing.T) {
	tests := []struct {
		name    string
		file    string // nama file yang dikirim; kosong = tanpa file
		content string
		login   bool
		status  int
		code    string // error.code yang diharapkan; kosong kalau berhasil
	}{
		{"valid png", "kopi.png", pngHead + "pixels", true, 201, ""},
		{"text named .png", "virus.png", "echo hacked", true, 415, "unsupported_type"},
		{"file too large", "besar.png", pngHead + strings.Repeat("x", 2<<10), true, 413, "file_too_large"},
		{"no file", "", "", true, 400, "no_file"},
		{"without token", "kopi.png", pngHead + "pixels", false, 401, "unauthorized"},
	}
```

- Batas di config test sengaja kecil (1 KiB per file, lihat `newTestRouter`), jadi file "terlalu besar" cukup 2 KiB.

Lima kasus ini sama dengan yang kita cek dengan curl di langkah 25.

## Langkah 30: test upload (3/4)

Setiap kasus mengirim request, lalu memeriksa status dan `error.code`:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t)
			body, contentType := multipartBody(t, tt.file, tt.content)
			req := httptest.NewRequest(http.MethodPost, "/images", body)
			req.Header.Set("Content-Type", contentType)
			if tt.login {
				req.Header.Set("Authorization", "Bearer "+token(t))
			}
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			var got struct {
				URL   string `json:"url"`
				Error struct {
					Code string `json:"code"`
				} `json:"error"`
			}
			json.Unmarshal(w.Body.Bytes(), &got)
			if w.Code != tt.status || got.Error.Code != tt.code {
				t.Fatalf("got %d %q, want %d %q (body %s)", w.Code, got.Error.Code, tt.status, tt.code, w.Body)
			}
```

- Response dibaca dengan `json.Unmarshal` ke struct kecil, karena URL berisi nama acak yang berbeda setiap kali.
- `t.Fatalf` langsung menghentikan kasus itu. Kalau status sudah salah, memeriksa unduhan tidak ada gunanya.

## Langkah 30: test upload (4/4)

```go
			if tt.status != http.StatusCreated {
				return
			}
			// file yang tersimpan harus bisa diunduh lagi dari URL-nya, isinya sama
			w = httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, got.URL, nil))
			if w.Code != http.StatusOK || w.Body.String() != tt.content {
				t.Errorf("GET %s = %d, body %q", got.URL, w.Code, w.Body)
			}
		})
	}
}
```

- Kasus yang gagal (bukan 201) berhenti di `return`.
- Kasus yang berhasil juga **mengunduh lagi** file dari URL-nya (`r.Static` dari langkah 26), lalu membandingkan isinya.

## Langkah 30: jalankan dan coba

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
--- PASS: TestProductRoutes (0.01s)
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
--- PASS: TestUpload (0.00s)
    --- PASS: TestUpload/valid_png (0.00s)
    --- PASS: TestUpload/text_named_.png (0.00s)
    --- PASS: TestUpload/file_too_large (0.00s)
    --- PASS: TestUpload/no_file (0.00s)
    --- PASS: TestUpload/without_token (0.00s)
PASS
ok  	toko/internal/server	0.017s
```

(Baris `=== RUN` per kasus dan paket tanpa test dihapus supaya muat.) Cara membacanya:

- `-v` membuat `go test` mencetak setiap kasus. `./...` artinya "semua package di project".
- `--- PASS` artinya kasus itu lulus. Nama di belakangnya adalah nama baris di tabel.
- `ok  toko/internal/server  0.017s`: semua test di package itu lulus.

22 kasus selesai dalam hitungan milidetik, tanpa database.

## Langkah 30: kalau ada yang rusak

Untuk melihat bentuk kegagalan, status yang diharapkan untuk `product not found` kami ubah sementara dari 404 menjadi 400:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.00s)
    --- FAIL: TestProductRoutes/product_not_found (0.00s)
        router_test.go:123: status = 404, want 400
FAIL
FAIL	toko/internal/server	0.018s
FAIL
```

Cara membacanya: `--- FAIL` menyebut kasus mana yang gagal (`product_not_found`). `router_test.go:123` adalah baris kodenya. `status = 404, want 400` adalah nilai yang didapat dibanding yang diharapkan.

Kebiasaan yang baik: jalankan `go test ./...` sebelum setiap **commit** (menyimpan perubahan ke git). Penjelasan lengkap ada di [Golang Gin: Testing](#gin--testing).

## Langkah 30: tapi masih ada kekurangan

Semua test lulus, jadi perilaku API terjaga. Sekarang lihat jawabannya dari sisi **pengguna aplikasi**. Coba daftar dengan email dan password yang salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

Isi `fields` masih **kode aturan** dari tag `binding`, bukan kalimat:

| Field | Yang dikirim API | Yang seharusnya dibaca pengguna |
| --- | --- | --- |
| `email` | `email` | email must be a valid email address |
| `password` | `min=8` | password must be at least 8 characters |

- `"email":"email"` membingungkan. Artinya "field `email` gagal di aturan `email`".
- Setiap frontend (web, Android, iOS) harus mengubah sendiri setiap kode menjadi kalimat. Kalau aturannya berubah, semua frontend ikut diubah.

Di langkah 31 sampai 33, API mengirim kalimat yang siap ditampilkan. Kita mulai dari cara paling sederhana: kalimat buatan sendiri, tanpa library tambahan.

**Sekarang API kita bisa** dicek otomatis dengan satu perintah, tanpa database dan tanpa curl.

## Langkah 31: pesan error buatan sendiri

Di langkah ini kamu akan mengubah kode aturan seperti `min=8` menjadi kalimat, tanpa library tambahan.

**Kegunaan:** frontend cukup menampilkan isi `fields` di bawah input yang salah. Tidak perlu daftar terjemahan kode di setiap aplikasi.

**Masalah:** di langkah 30, `fields` berisi kode seperti `"password":"min=8"`. Pesan lain di API ini (`input is not valid`, `product not found`) berbahasa Inggris, jadi kalimatnya kita tulis dalam bahasa Inggris juga.

Aturan apa saja yang perlu diberi kalimat? Kita cek semua struct input di `internal/model`:

| Struct | Field | Aturan `binding` |
| --- | --- | --- |
| `ProductInput` | `Name` | `required,min=2,max=100` |
| `ProductInput` | `Price` | `required,gt=0` |
| `ListQuery` | `Limit` | `min=1,max=100` |
| `AuthInput` | `Email` | `required,email` |
| `AuthInput` | `Password` | `required,min=8,max=72` |

Jadi hanya ada **lima aturan**: `required`, `email`, `gt`, `min`, dan `max`.

## Langkah 31: idenya

| Istilah baru | Artinya |
| --- | --- |
| `validator.FieldError` | satu aturan yang gagal di satu field. `validator.ValidationErrors` adalah daftar `FieldError` |
| `fe.Tag()` | nama aturan yang gagal, misalnya `"min"` |
| `fe.Param()` | nilai di belakang `=`, misalnya `"8"` dari `min=8`. Selalu berupa teks |
| `fe.Kind()` | jenis data field: teks (`reflect.String`), angka (`reflect.Int`), dan lain-lain |
| `reflect` | package bawaan Go untuk melihat jenis data saat program berjalan |

Yang terjadi pada body `{"email":"budi","password":"123"}`:

1. `ShouldBindJSON` gagal di dua aturan. `ErrorHandler` menerima `ValidationErrors` berisi dua `FieldError`, sama seperti sebelumnya.
2. `fieldErrors` mengulang setiap `FieldError`, lalu memanggil fungsi baru, `message`.
3. `message` melihat `fe.Tag()`. Untuk `"email"`, hasilnya `email must be a valid email address`.
4. Untuk `"min"`, `message` juga melihat `fe.Kind()`. Password berupa teks, jadi `min=8` artinya 8 **karakter**.
5. Aturan yang tidak ada di daftar mendapat kalimat umum, `... is not valid`.

## Langkah 31: fieldErrors memanggil message

Di `internal/middleware/errors.go`, `fieldErrors` tidak lagi menyusun kode seperti `min=8`. Ia memanggil `message`:

```go
// fieldErrors: {"name": "name is required", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		field := strings.ToLower(fe.Field()) // "Price" -> "price"
		fields[field] = message(field, fe)
	}
	return fields
}
```

| Baris | Artinya |
| --- | --- |
| `field := strings.ToLower(fe.Field())` | nama field Go (`Price`) dijadikan huruf kecil (`price`), sama seperti langkah 16 |
| `fields[field] = message(field, fe)` | isinya sekarang kalimat dari `message`, bukan lagi kode aturan |

Di bagian import, `"reflect"` ditambahkan untuk `fe.Kind()` di slide berikutnya.

## Langkah 31: fungsi message (1/2)

```go
// message: satu kalimat untuk satu aturan yang gagal.
// Hanya aturan yang dipakai di project ini; aturan lain mendapat kalimat umum.
func message(field string, fe validator.FieldError) string {
	switch fe.Tag() {
	case "required":
		return field + " is required"
	case "email":
		return field + " must be a valid email address"
	case "gt":
		return field + " must be greater than " + fe.Param()
```

- `switch fe.Tag()` memilih `case` yang sama dengan nama aturan yang gagal. Berbeda dengan `switch {` di langkah 16, di sini setiap `case` adalah satu nilai, bukan pertanyaan ya/tidak.
- `field + " is required"` menyambung dua teks: `"name"` + `" is required"` menjadi `"name is required"`.
- `fe.Param()` mengisi angkanya: `gt=0` menjadi `price must be greater than 0`.

## Langkah 31: fungsi message (2/2)

```go
	case "min":
		if fe.Kind() == reflect.String { // untuk teks, min = jumlah karakter
			return field + " must be at least " + fe.Param() + " characters"
		}
		return field + " must be at least " + fe.Param()
	case "max":
		if fe.Kind() == reflect.String {
			return field + " must be at most " + fe.Param() + " characters"
		}
		return field + " must be at most " + fe.Param()
	}
	return field + " is not valid" // aturan yang belum punya kalimat
}
```

`min` dan `max` artinya berbeda, tergantung jenis datanya:

| Field | Aturan | `fe.Kind()` | Kalimat |
| --- | --- | --- | --- |
| `name` | `min=2` | `reflect.String` (teks) | `name must be at least 2 characters` |
| `password` | `min=8` | `reflect.String` (teks) | `password must be at least 8 characters` |
| `limit` | `min=1` | `reflect.Int` (angka) | `limit must be at least 1` |

Baris terakhir adalah cadangan: aturan yang tidak punya `case` sendiri tetap mendapat kalimat, `... is not valid`.

## Langkah 31: test lama gagal

Test dari langkah 30 masih mengharapkan kode aturan. Jalankan:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.01s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.00s)
        router_test.go:126: body = {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}
FAIL
FAIL	toko/internal/server	0.020s
FAIL
```

Kegagalan ini memang kita harapkan, karena jawaban API sengaja diubah. Cara membacanya:

- `body = ...` adalah body yang didapat. Isinya sudah kalimat.
- `want ...` adalah body di tabel test. Isinya masih kode lama, `"name":"required","price":"gt=0"`.

Inilah gunanya test dari langkah 30: setiap perubahan jawaban API langsung ketahuan. Tinggal perbarui tabelnya.

## Langkah 31: memperbarui test

Baris lama diubah, lalu tiga baris baru ditambah supaya setiap aturan punya kasus:

```diff
 		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
-			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}`},
+		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
+			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}`},
+		{"limit too small", "GET", "/products?limit=0", "", "", 400,
+			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}`},
+		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
+			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}`},
 		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

- `name too short`: `min` pada teks.
- `limit too small`: `min` pada angka, lewat query string.
- `register with invalid input`: `email`, dan `min` pada password. Route ini tidak butuh token, dan validasi gagal sebelum repository dipakai, jadi `nil` di `NewAuthService` tidak masalah.

## Langkah 31: jalankan dan coba

```bash
go test -v ./internal/server/
```

```text
    --- PASS: TestProductRoutes/create_with_invalid_input (0.00s)
    --- PASS: TestProductRoutes/name_too_short (0.00s)
    --- PASS: TestProductRoutes/limit_too_small (0.00s)
    --- PASS: TestProductRoutes/register_with_invalid_input (0.00s)
ok  	toko/internal/server	0.023s
```

(Hanya kasus validasi yang ditampilkan. Kasus lain juga `PASS`.) Dengan server yang berjalan:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"S","price":18000}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}` |

Bandingkan dengan langkah 30: `"password":"min=8"` sekarang menjadi `"password":"password must be at least 8 characters"`. Frontend tinggal menampilkannya.

## Langkah 31: tapi masih ada kekurangan

Aplikasi untuk pengguna Indonesia biasanya mengirim header `Accept-Language: id`, artinya "saya ingin bahasa Indonesia". Coba:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

Jawabannya tetap bahasa Inggris. Kekurangannya:

| Kekurangan | Kenapa |
| --- | --- |
| satu bahasa saja | `message` hanya punya kalimat bahasa Inggris. Bahasa kedua berarti menulis semua kalimat sekali lagi, ditambah kode untuk memilih bahasa |
| setiap aturan ditulis dengan tangan | validator punya lebih dari 100 aturan bawaan, kita baru menulis 5. Kalau nanti ada field dengan `oneof` atau `url`, kalimatnya hanya `... is not valid` |
| detail mudah terlewat | `min` dan `max` saja sudah butuh pengecekan teks atau angka. Aturan lain punya detail sendiri |

Di langkah 32 kita pakai **paket terjemahan resmi** dari validator. Isinya kalimat untuk semua aturan bawaan, dalam banyak bahasa.

**Sekarang API kita bisa** mengirim pesan error validasi yang langsung bisa dibaca manusia.

## Langkah 32: penerjemah resmi validator

Di langkah ini kamu akan memakai paket terjemahan resmi validator, sehingga semua aturan bawaan punya kalimat dalam bahasa Inggris dan Indonesia.

**Kegunaan:** satu API untuk pengguna dengan bahasa berbeda. Aplikasi mengirim bahasa pengguna lewat header, dan server menjawab dalam bahasa itu, tanpa endpoint terpisah.

**Masalah:** di langkah 31, `Accept-Language: id` tetap dijawab dalam bahasa Inggris, dan hanya 5 aturan yang punya kalimat.

| Istilah baru | Artinya |
| --- | --- |
| **translator** | penerjemah untuk satu bahasa. Isinya satu kalimat untuk setiap aturan, misalnya `{0} wajib diisi`. `{0}` nanti diisi nama field |
| **locale** | kode bahasa, misalnya `en` (Inggris) dan `id` (Indonesia) |
| **fallback** | bahasa cadangan, dipakai kalau bahasa yang diminta tidak ada. Di sini bahasa Inggris |
| `Accept-Language` | header berisi bahasa yang diinginkan client, misalnya `id`, atau dari browser `id-ID,id;q=0.9,en;q=0.8` |
| `fe.Translate(trans)` | method milik `FieldError`: mengambil kalimat untuk aturan yang gagal dari translator `trans` |

## Langkah 32: paket yang dipakai

| Import | Isinya |
| --- | --- |
| `github.com/go-playground/locales/en` dan `.../locales/id` | aturan bahasa Inggris dan Indonesia (angka, bentuk jamak) |
| `ut "github.com/go-playground/universal-translator"` | pengumpul translator untuk beberapa bahasa, diberi nama pendek `ut` |
| `en_translations ".../validator/v10/translations/en"` | kalimat error validator dalam bahasa Inggris |
| `id_translations ".../validator/v10/translations/id"` | kalimat error validator dalam bahasa Indonesia |

Folder terakhir `locales/en` dan `translations/en` sama-sama bernama `en`. Supaya tidak bentrok, dua baris terakhir diberi nama lain (`en_translations`, `id_translations`).

Paket-paket ini sudah ikut terunduh bersama Gin. Setelah menulis import di slide berikutnya, jalankan:

```bash
go mod tidy
```

Dua baris ini pindah dari daftar `// indirect` ke daftar utama di `go.mod`:

```text
github.com/go-playground/locales v0.14.1
github.com/go-playground/universal-translator v0.18.1
```

## Langkah 32: idenya

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | saat server mulai, translator bahasa Inggris dan Indonesia dibuat, lalu kalimatnya didaftarkan ke validator Gin. Sekali saja | `validation.Setup()` |
| 2 | request masuk dengan header `Accept-Language: id`. `ShouldBindJSON` gagal, handler memanggil `c.Error` | (sama seperti sebelumnya) |
| 3 | `ErrorHandler` membaca header itu, lalu memilih translator bahasa Indonesia | `validation.Translator(uni, c.GetHeader("Accept-Language"))` |
| 4 | setiap `FieldError` diterjemahkan dengan translator itu | `fe.Translate(trans)` |
| 5 | header tidak ada, atau bahasanya tidak didukung (misalnya `ja`): pakai bahasa Inggris | (fallback) |

Kodenya ditaruh di package baru, `internal/validation`, karena ia menyiapkan validator untuk seluruh aplikasi, bukan untuk satu middleware saja.

## Langkah 32: package validation (1/3)

File baru `internal/validation/validation.go`. Bagian awal fungsi `Setup`:

```go
// Setup memasang kalimat error bahasa Inggris dan Indonesia ke validator Gin.
// Dipanggil sekali, sebelum router menerima request pertama.
func Setup() (*ut.UniversalTranslator, error) {
	// validator yang dipakai semua ShouldBind...
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return nil, errors.New("gin validator is not *validator.Validate")
	}

	// 1. dua bahasa; argumen pertama = bahasa cadangan (fallback)
	uni := ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")
```

| Baris | Artinya |
| --- | --- |
| `binding.Validator.Engine().(*validator.Validate)` | ambil validator yang dipakai semua `ShouldBind...`. Kalimat harus didaftarkan ke validator yang sama |
| `if !ok` | validator Gin sudah diganti dengan validator lain. Jarang terjadi, tapi lebih baik gagal dengan jelas |
| `ut.New(en.New(), en.New(), id.New())` | argumen pertama = fallback, sisanya = bahasa yang didukung. Karena itu `en` ditulis dua kali |
| `uni.GetTranslator("en")` | ambil translator untuk satu bahasa |

## Langkah 32: package validation (2/3)

Sisa fungsi `Setup`:

```go
	// 2. kalimat untuk semua aturan bawaan, per bahasa
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return nil, err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return nil, err
	}
	return uni, nil
}
```

- `RegisterDefaultTranslations(v, transEN)` mendaftarkan kalimat bahasa Inggris untuk semua aturan bawaan ke validator `v`. Baris berikutnya sama untuk bahasa Indonesia.
- `uni` dikembalikan, supaya `ErrorHandler` bisa memilih bahasa untuk setiap request.

Kenapa dipanggil **sekali, sebelum request pertama**? Fungsi `Register...` mengubah isi validator tanpa kunci. Kalau dipanggil saat request lain sedang divalidasi, terjadi data race seperti di langkah 4.

## Langkah 32: package validation (3/3)

Fungsi kedua memilih bahasa dari header:

```go
// Translator memilih bahasa dari header Accept-Language, misalnya "id-ID,id;q=0.9,en;q=0.8".
// Semua bahasa di header dicoba berurutan; kalau tidak ada yang didukung, hasilnya bahasa Inggris.
func Translator(uni *ut.UniversalTranslator, header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // buang ";q=0.9"
		if lang == "" {
			continue
		}
		base := strings.SplitN(lang, "-", 2)[0] // "id-ID" -> "id"
		langs = append(langs, lang, base)
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}
```

Contoh dengan header `fr-FR,id;q=0.8` (bahasa Prancis dulu, lalu Indonesia):

```anim
{
  "title": "Dari header fr-FR,id;q=0.8 ke translator id",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "raw", "label": "`fr-FR,id;q=0.8`", "sub": "Accept-Language"},
    {"id": "split", "label": "per koma", "sub": "fr-FR, id;q=0.8"},
    {"id": "q", "label": "buang ;q=...", "sub": "fr-FR, id"},
    {"id": "base", "label": "tambah bagian sebelum -", "sub": "fr-FR, fr, id, id"},
    {"id": "find", "label": "`FindTranslator`", "sub": "hasil: id"}
  ],
  "edges": [
    {"from": "raw", "to": "split"},
    {"from": "split", "to": "q"},
    {"from": "q", "to": "base"},
    {"from": "base", "to": "find"}
  ],
  "steps": [
    {"nodes": ["raw"], "text": "Header-nya `fr-FR,id;q=0.8`: bahasa Prancis dulu, lalu Indonesia."},
    {"nodes": ["split"], "edges": ["raw>split"], "text": "Dipotong per koma: `\"fr-FR\"`, `\"id;q=0.8\"`."},
    {"nodes": ["q"], "edges": ["split>q"], "text": "Bagian `;q=...` dibuang: `\"fr-FR\"`, `\"id\"`."},
    {"nodes": ["base"], "edges": ["q>base"], "text": "Bagian sebelum `-` ditambahkan: `\"fr-FR\"`, `\"fr\"`, `\"id\"`, `\"id\"`."},
    {"nodes": ["find"], "edges": ["base>find"], "token": {"edge": "base>find", "label": "daftar"}, "text": "`FindTranslator(...)` memilih `\"id\"`, yang pertama didukung."},
    {"nodes": ["find"], "text": "`FindTranslator` tidak pernah mengembalikan nil: kalau tidak ada yang cocok, hasilnya fallback (bahasa Inggris)."}
  ]
}
```

`FindTranslator` tidak pernah mengembalikan nil. Kalau tidak ada yang cocok, hasilnya fallback (bahasa Inggris).

## Langkah 32: ErrorHandler memakai translator (1/2)

```diff
 	"net/http"
-	"reflect"
 	"strings"
@@ ... @@
 	"github.com/gin-gonic/gin"
+	ut "github.com/go-playground/universal-translator"
 	"github.com/go-playground/validator/v10"
@@ ... @@
 	"toko/internal/model"
+	"toko/internal/validation"
 )
@@ ... @@
 // Handler cukup memanggil c.Error(err) lalu return.
-func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
+func ErrorHandler(log *slog.Logger, uni *ut.UniversalTranslator) gin.HandlerFunc {
 	return func(c *gin.Context) {
@@ ... @@
 		case errors.As(last.Err, &ve):
+			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // bahasa client
 			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
-				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
+				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
 			}})
```

- `ErrorHandler` sekarang menerima `uni`, kumpulan translator dari `Setup`.
- Di cabang validasi, translator dipilih dari header `Accept-Language`, lalu diberikan ke `fieldErrors`.
- Import `reflect` dihapus karena fungsi `message` tidak dipakai lagi (slide berikutnya).

## Langkah 32: ErrorHandler memakai translator (2/2)

```diff
 
-// fieldErrors: {"name": "name is required", "price": "price must be greater than 0"}
-func fieldErrors(ve validator.ValidationErrors) gin.H {
+// fieldErrors: {"name": "Name is a required field", "price": "Price must be greater than 0"}
+func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
 	fields := gin.H{}
 	for _, fe := range ve {
-		field := strings.ToLower(fe.Field()) // "Price" -> "price"
-		fields[field] = message(field, fe)
+		fields[strings.ToLower(fe.Field())] = fe.Translate(trans) // kalimat dalam bahasa trans
 	}
```

- `fe.Translate(trans)` mengambil kalimat untuk aturan yang gagal, dalam bahasa `trans`, lalu mengisi nama field dan angkanya.
- Fungsi `message` dari langkah 31 (23 baris) dihapus. Kalimat untuk kelima aturan itu, dan semua aturan bawaan lainnya, sekarang datang dari paket terjemahan.
- Key-nya masih `strings.ToLower(fe.Field())`, sama seperti sebelumnya.

## Langkah 32: dirakit oleh Wire (1/2)

`ErrorHandler` dibuat di `server.NewRouter`, jadi `NewRouter` ikut menerima `uni`:

```diff
 	cfg *config.Config,
 	logger *slog.Logger,
+	uni *ut.UniversalTranslator,
 	limiter *redis_rate.Limiter,
 	authSvc *service.AuthService,
@@ ... @@
 	r.SetTrustedProxies(nil)        // jangan percaya X-Forwarded-For: IP client tidak bisa dipalsukan
 	r.Use(
-		middleware.RequestID(),            // 1. ID dulu, supaya semua log punya request_id
-		middleware.Logger(logger),         // 2. satu baris log per request
-		middleware.ErrorHandler(logger),   // 3. c.Errors -> response JSON
-		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 lewat ErrorHandler
+		middleware.RequestID(),               // 1. ID dulu, supaya semua log punya request_id
+		middleware.Logger(logger),            // 2. satu baris log per request
+		middleware.ErrorHandler(logger, uni), // 3. c.Errors -> response JSON
+		gin.CustomRecovery(handler.Panic),    // 4. panic -> c.Error -> 500 lewat ErrorHandler
 		cors.New(cors.Config{ // 5. izin untuk frontend di domain lain
 			AllowOrigins:  cfg.CORS.Origins, // dari config.yaml
```

Baris 1, 2, dan 4 di `r.Use` hanya berubah spasinya, dirapikan `gofmt`.

## Langkah 32: dirakit oleh Wire (2/2)

`validation.Setup` didaftarkan sebagai provider di `wire.go`:

```diff
 		platform.NewLimiter,
 		platform.NewLogger,
+		validation.Setup,
 		repository.NewGorm,
 		repository.NewGormUser,
```

Setelah `wire ./internal/di`, `wire_gen.go` memanggil `Setup` sebelum router dibuat. Kalau `Setup` gagal, server tidak jalan sama sekali:

```go
	universalTranslator, err := validation.Setup()
	if err != nil {
		return nil, nil, err
	}
```

## Langkah 32: test ikut disesuaikan

`go test ./...` langsung memberi tahu bahwa test masih memakai bentuk lama:

```text
# toko/internal/middleware_test [toko/internal/middleware.test]
internal/middleware/errors_test.go:44:34: not enough arguments in call to middleware.ErrorHandler
	have (*slog.Logger)
	want (*slog.Logger, *ut.UniversalTranslator)
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:62:3: not enough arguments in call to server.NewRouter
FAIL	toko/internal/middleware [build failed]
FAIL	toko/internal/server [build failed]
FAIL
```

(Baris `have`/`want` yang panjang untuk `NewRouter` dihapus supaya muat.) `not enough arguments` artinya "argumennya kurang": `uni` belum diberikan. Di `newTestRouter`:

```diff
 	"toko/internal/service"
+	"toko/internal/validation"
 )
@@ ... @@
 	logger := slog.New(slog.NewTextHandler(io.Discard, nil))
+	uni, err := validation.Setup() // kalimat error en + id, sama seperti aplikasi
+	if err != nil {
+		t.Fatal(err)
+	}
 	authSvc := service.NewAuthService(nil, cfg.Auth) // repository user tidak dipakai di test ini
 	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache)
-	return server.NewRouter(cfg, logger, platform.NewLimiter(rdb), authSvc,
+	return server.NewRouter(cfg, logger, uni, platform.NewLimiter(rdb), authSvc,
 		handler.NewProductHandler(productSvc), handler.NewAuthHandler(authSvc),
```

`errors_test.go` mendapat tambahan yang sama: `validation.Setup()`, lalu `uni` diberikan ke `ErrorHandler`.

## Langkah 32: kalimat baru di test

Test sekarang bisa jalan, tapi kasus validasi gagal karena kalimatnya berubah:

```text
--- FAIL: TestProductRoutes (0.01s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.00s)
        router_test.go:137: body = {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
    --- FAIL: TestProductRoutes/limit_too_small (0.00s)
        router_test.go:137: body = {"error":{"code":"validation_failed","fields":{"limit":"Limit must be 1 or greater"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}
```

(Dua kasus lain yang gagal dengan cara yang sama, dan baris ringkasan di akhir, dihapus supaya muat.) Kalimat dari paket terjemahan sedikit berbeda dengan kalimat kita, misalnya `Name is a required field`. Keempat baris tabel diperbarui:

```diff
 		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
-			`{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}`},
 		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
-			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"name":"Name must be at least 2 characters in length"},"message":"input is not valid"}}`},
 		{"limit too small", "GET", "/products?limit=0", "", "", 400,
-			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"limit":"Limit must be 1 or greater"},"message":"input is not valid"}}`},
 		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
-			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}`},
+			`{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`},
 		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

## Langkah 32: test bahasa (1/2)

Test baru di `router_test.go`: body yang sama dikirim dengan header `Accept-Language` yang berbeda-beda.

```go
// Pesan validasi mengikuti header Accept-Language; bahasa yang tidak didukung jatuh ke bahasa Inggris.
func TestValidationLanguage(t *testing.T) {
	en := `{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}`
	tests := []struct {
		lang string // isi header Accept-Language
		want string
	}{
		{"en", en},
		{"id", id},
		{"id-ID,id;q=0.9,en;q=0.8", id}, // contoh header dari browser
		{"ja", en},                      // tidak didukung: bahasa cadangan
	}
```

- `en` dan `id` adalah body yang diharapkan untuk setiap bahasa, disimpan di variabel supaya tidak ditulis berulang.
- Baris ketiga meniru header dari browser. Baris keempat memakai bahasa yang tidak didukung, jadi hasilnya harus bahasa Inggris.

## Langkah 32: test bahasa (2/2)

```go
	for _, tt := range tests {
		t.Run(tt.lang, func(t *testing.T) {
			r := newTestRouter(t)
			body := strings.NewReader(`{"email":"budi","password":"123"}`)
			req := httptest.NewRequest(http.MethodPost, "/auth/register", body)
			req.Header.Set("Content-Type", "application/json")
			req.Header.Set("Accept-Language", tt.lang)
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			if w.Code != http.StatusBadRequest {
				t.Errorf("status = %d, want 400", w.Code)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}
```

| Baris | Artinya |
| --- | --- |
| `t.Run(tt.lang, ...)` | nama sub-test adalah isi header, jadi kasus yang gagal langsung ketahuan bahasanya |
| `req.Header.Set("Accept-Language", tt.lang)` | satu-satunya yang berbeda antar kasus: header bahasa |
| sisanya | sama dengan table test di langkah 30 |

## Langkah 32: jalankan dan coba

```bash
go test -v ./internal/server/
```

```text
--- PASS: TestValidationLanguage (0.00s)
    --- PASS: TestValidationLanguage/en (0.00s)
    --- PASS: TestValidationLanguage/id (0.00s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.00s)
    --- PASS: TestValidationLanguage/ja (0.00s)
ok  	toko/internal/server	0.033s
```

(Test lain dan baris `PASS` dihapus supaya muat. Semuanya lulus.) Dengan server yang berjalan, body `{"email":"budi","password":"123"}` ke `POST /auth/register`, semuanya 400:

| `Accept-Language` | `fields` |
| --- | --- |
| tidak dikirim | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |
| `id` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `id-ID,id;q=0.9,en;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `fr-FR,id;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `ja` | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |

`POST /products` `{"name":"","price":-5}` dengan `Accept-Language: id` menjawab `{"name":"Name wajib diisi","price":"Price harus lebih besar dari 0"}`. `code` dan `message` di luar `fields` tetap bahasa Inggris: yang diterjemahkan hanya pesan per field, yang memang ditampilkan ke pengguna.

## Langkah 32: dibanding langkah 31

| | Langkah 31 (`message` sendiri) | Langkah 32 (paket terjemahan) |
| --- | --- | --- |
| Bahasa | Inggris saja | Inggris dan Indonesia, dipilih per request |
| Aturan yang punya kalimat | 5, ditulis dengan tangan | semua aturan bawaan (lebih dari 100) |
| `min` pada teks dan angka | dicek sendiri dengan `fe.Kind()` | sudah diurus paket: `... 8 characters in length` dan `... must be 1 or greater` |
| Kode yang kita tulis | fungsi `message`, 23 baris | `Setup` dan `Translator`, tanpa satu kalimat pun |

Apakah cara langkah 31 jadi tidak berguna? Tidak. Idenya tetap dipakai, di tempat lain:

- **Aturan buatan sendiri** (`RegisterValidation`) tidak dikenal paket terjemahan. Kalimatnya didaftarkan sendiri ke translator dengan `RegisterTranslation`. Cara yang sama dipakai untuk mengganti kalimat bawaan yang kurang cocok.
- **API kecil dengan satu bahasa** dan sedikit aturan cukup memakai `switch` seperti langkah 31.

Penjelasan lengkap, termasuk `RegisterTranslation`, ada di [Golang Gin Validation: Pesan Error & Terjemahan](#gin-validation--terjemahan).

## Langkah 32: tapi masih ada kekurangan

Lihat lagi jawaban bahasa Indonesia tadi:

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

- `panjang minimal Password adalah 8 karakter`: nama Go `Password` (huruf besar) muncul di tengah kalimat, padahal client mengirim `password`.
- Penyebabnya: `{0}` di kalimat terjemahan diisi `fe.Field()`, dan validator hanya tahu nama field Go.
- Key-nya (`password`) benar hanya karena kita menebak dengan `strings.ToLower`. Tebakan itu hanya cocok untuk nama satu kata. Field dua kata, misalnya `MinPrice` dengan tag `json:"min_price"`, akan menjadi key `minprice`, dan frontend tidak bisa mencocokkannya dengan input `min_price`.

Di langkah 33, validator diberi tahu nama yang dipakai client: nama dari tag `json` dan `form`.

**Sekarang API kita bisa** menjawab error validasi dalam bahasa Inggris atau Indonesia, sesuai header `Accept-Language`.

## Langkah 33: nama field dari tag json

Di langkah ini kamu akan membuat validator memakai nama field yang dikenal client (`password`, `limit`), bukan nama Go (`Password`, `Limit`).

**Kegunaan:** key di `fields` dan nama di dalam kalimat selalu sama dengan nama di JSON atau query string, termasuk nama dua kata seperti `min_price`. Frontend bisa menaruh pesan tepat di bawah input yang benar.

**Masalah:** di langkah 32, kalimatnya memakai nama Go (`panjang minimal Password ...`), dan key-nya hasil tebakan `strings.ToLower`.

| Istilah baru | Artinya |
| --- | --- |
| `RegisterTagNameFunc(fn)` | memberi tahu validator cara mencari "nama" sebuah field. `fn` dipanggil sekali untuk setiap field struct |
| `reflect.StructField` | keterangan satu field struct: nama Go-nya, tipenya, dan tag-nya |
| `f.Tag.Get("json")` | isi tag `json` dari field itu, misalnya `"name"` atau `"limit,default=10"` |

Setelah fungsi itu dipasang, `fe.Field()` berisi nama dari tag, dan `{0}` di semua kalimat terjemahan ikut memakainya.

## Langkah 33: idenya

| Field Go | Tag | `fe.Field()` di langkah 32 | `fe.Field()` di langkah 33 |
| --- | --- | --- | --- |
| `Password` | `json:"password"` | `Password` | `password` |
| `Limit` | `form:"limit,default=10"` | `Limit` | `limit` |
| `MinPrice` (contoh, belum ada di project) | `json:"min_price"` | `MinPrice` | `min_price` |

1. `Setup` memasang fungsi `fieldName` ke validator, sebelum request pertama.
2. Saat sebuah struct pertama kali divalidasi, validator memanggil `fieldName` untuk setiap field, lalu menyimpan hasilnya.
3. `fe.Field()` berisi nama itu, jadi `fieldErrors` tidak perlu `strings.ToLower` lagi.

Urutannya penting: validator menyimpan (cache) nama field per struct. Kalau `RegisterTagNameFunc` dipanggil setelah sebuah struct pernah divalidasi, struct itu tetap memakai nama Go. Karena itu fungsi ini dipasang di `Setup`, yang dipanggil Wire sebelum router dibuat.

## Langkah 33: fungsi fieldName (1/2)

Di `Setup`, satu baris baru dipasang paling awal, sebelum kalimat terjemahan:

```diff
 import (
 	"errors"
+	"reflect"
 	"strings"
 
@@ ... @@
 	}
 
+	// 0. nama field diambil dari tag json/form, bukan nama Go
+	v.RegisterTagNameFunc(fieldName)
+
 	// 1. dua bahasa; argumen pertama = bahasa cadangan (fallback)
 	uni := ut.New(en.New(), en.New(), id.New())
```

- Diberi nomor `0.` karena harus jalan sebelum langkah 1 dan 2 yang sudah ada.
- Import `reflect` dibutuhkan untuk tipe `reflect.StructField` di slide berikutnya.

## Langkah 33: fungsi fieldName (2/2)

Fungsi `fieldName` ditambahkan di bawah `Setup`:

```diff
 	}
 	return uni, nil
+}
+
+// fieldName: nama yang dikenal client. Tag json dulu (body), lalu form (query string).
+// Contoh: `json:"name"` -> "name", `form:"limit,default=10"` -> "limit".
+func fieldName(f reflect.StructField) string {
+	for _, key := range []string{"json", "form"} {
+		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0] // buang ",default=10"
+		if name == "-" {
+			return "" // json:"-": pakai nama Go
+		}
+		if name != "" {
+			return name
+		}
+	}
+	return "" // tidak ada tag: pakai nama Go
 }
 
```

## Langkah 33: membaca fieldName

| Baris | Artinya |
| --- | --- |
| `for _, key := range []string{"json", "form"}` | coba tag `json` dulu (body JSON), lalu `form` (query string) |
| `strings.SplitN(f.Tag.Get(key), ",", 2)[0]` | ambil bagian sebelum koma: `"limit,default=10"` menjadi `"limit"` |
| `if name == "-"` lalu `return ""` | `json:"-"` artinya field tidak pernah dikirim. String kosong membuat validator memakai nama Go |
| `if name != ""` lalu `return name` | tag ditemukan: pakai namanya |
| `return ""` di baris terakhir | field tanpa tag: pakai nama Go |

Contoh dari project kita:

| Struct | Field Go | Tag | Hasil `fieldName` |
| --- | --- | --- | --- |
| `ProductInput` | `Price` | `json:"price"` | `price` |
| `ListQuery` | `Limit` | `form:"limit,default=10"` | `limit` |
| `User` | `PasswordHash` | `json:"-"` | `""`, jadi nama Go `PasswordHash` |

## Langkah 33: fieldErrors tanpa tebakan

```diff
 	"net/http"
-	"strings"
 
@@ ... @@
 
-// fieldErrors: {"name": "Name is a required field", "price": "Price must be greater than 0"}
+// fieldErrors: {"name": "name is a required field", "price": "price must be greater than 0"}
 func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
@@ ... @@
 	for _, fe := range ve {
-		fields[strings.ToLower(fe.Field())] = fe.Translate(trans) // kalimat dalam bahasa trans
+		fields[fe.Field()] = fe.Translate(trans) // Field() sudah nama dari tag json/form
 	}
```

- `fe.Field()` sudah berisi `password`, jadi `strings.ToLower` dihapus, begitu juga import `strings`.
- Contoh di komentar ikut berubah: `name is a required field`, dengan huruf kecil.

## Langkah 33: test diperbarui

Test dari langkah 32 gagal lagi, kali ini hanya karena huruf besar:

```text
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.00s)
        router_test.go:137: body = {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
    --- FAIL: TestValidationLanguage/id (0.00s)
        router_test.go:170: body = {"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}
```

(Enam kasus lain yang gagal dengan cara yang sama, dan baris ringkasan, dihapus supaya muat.) Di `router_test.go`, empat baris tabel dan dua body di `TestValidationLanguage` diubah ke huruf kecil. Contohnya dua body itu:

```diff
-	en := `{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`
-	id := `{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}`
+	en := `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}}`
+	id := `{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}`
```

## Langkah 33: test untuk fieldName

Project kita belum punya field dua kata, jadi `fieldName` dites langsung dengan struct contoh. File baru `internal/validation/validation_test.go`:

```go
// fieldName harus memilih nama dari tag, termasuk nama dua kata seperti min_price.
func TestFieldName(t *testing.T) {
	type sample struct {
		Name     string `json:"name"`
		Limit    int    `form:"limit,default=10"`
		MinPrice int64  `json:"min_price"` // strings.ToLower akan menghasilkan "minprice"
		Secret   string `json:"-"`
		Note     string // tanpa tag
	}
	want := []string{"name", "limit", "min_price", "", ""}
	typ := reflect.TypeOf(sample{})
	for i, w := range want {
		f := typ.Field(i)
		if got := fieldName(f); got != w {
			t.Errorf("%s: got %q, want %q", f.Name, got, w)
		}
	}
```

- `sample` hanya ada di test ini. Field `MinPrice` mewakili field dua kata yang mungkin ditambah nanti.
- `reflect.TypeOf(sample{}).Field(i)` mengambil field ke-`i`, persis seperti yang diberikan validator ke `fieldName`.
- File ini memakai `package validation` (bukan `validation_test`), supaya bisa memanggil `fieldName` yang huruf depannya kecil.

## Langkah 33: jalankan dan coba

```bash
go test -v ./...
```

```text
--- PASS: TestValidationLanguage (0.00s)
    --- PASS: TestValidationLanguage/en (0.00s)
    --- PASS: TestValidationLanguage/id (0.00s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.00s)
    --- PASS: TestValidationLanguage/ja (0.00s)
ok  	toko/internal/server	0.030s
--- PASS: TestFieldName (0.00s)
PASS
ok  	toko/internal/validation	0.004s
```

(Test lain dan baris `PASS` lainnya dihapus supaya muat. Semuanya lulus.) Dengan server yang berjalan, semuanya 400:

| Request | `Accept-Language` | `fields` |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `en` | `{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"}` |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `id` | `{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"}` |
| `POST /products` `{"name":"","price":-5}` | `id` | `{"name":"name wajib diisi","price":"price harus lebih besar dari 0"}` |
| `GET /products?limit=0` | `id` | `{"limit":"limit harus 1 atau lebih besar"}` |

Sekarang key dan nama di dalam kalimat selalu sama: `password` dan `panjang minimal password ...`.

## Langkah 33: perjalanan satu pesan error

Field `password` dari body `{"email":"budi","password":"123"}`, dari langkah ke langkah:

| Langkah | Isi `fields.password` | Yang berubah |
| --- | --- | --- |
| 30 | `min=8` | kode aturan |
| 31 | `password must be at least 8 characters` | kalimat buatan sendiri, bahasa Inggris saja |
| 32 | `panjang minimal Password adalah 8 karakter` (`id`) | paket terjemahan, dua bahasa, tapi nama Go |
| 33 | `panjang minimal password adalah 8 karakter` (`id`), `password must be at least 8 characters in length` (`en`) | nama dari tag `json` |

```anim
{
  "title": "fields.password dari langkah 30 sampai 33",
  "layout": "flow",
  "nodes": [
    {"id": "s30", "label": "langkah 30", "sub": "`min=8`"},
    {"id": "s31", "label": "langkah 31", "sub": "kalimat sendiri"},
    {"id": "s32", "label": "langkah 32", "sub": "dua bahasa, nama Go"},
    {"id": "s33", "label": "langkah 33", "sub": "nama dari tag json"}
  ],
  "edges": [
    {"from": "s30", "to": "s31"},
    {"from": "s31", "to": "s32"},
    {"from": "s32", "to": "s33"}
  ],
  "steps": [
    {"nodes": ["s30"], "text": "Langkah 30: isinya kode aturan, `min=8`."},
    {"nodes": ["s31"], "edges": ["s30>s31"], "token": {"edge": "s30>s31", "label": "password"}, "text": "Langkah 31: kalimat buatan sendiri, bahasa Inggris saja: `password must be at least 8 characters`."},
    {"nodes": ["s32"], "edges": ["s31>s32"], "token": {"edge": "s31>s32", "label": "password"}, "text": "Langkah 32: paket terjemahan, dua bahasa, tapi nama Go: `panjang minimal Password adalah 8 karakter`."},
    {"nodes": ["s33"], "edges": ["s32>s33"], "token": {"edge": "s32>s33", "label": "password"}, "text": "Langkah 33: nama dari tag `json`: `panjang minimal password adalah 8 karakter` (`id`)."}
  ]
}
```

Yang belum dibahas: aturan buatan sendiri dan alias (`RegisterAlias`) butuh kalimat terjemahan sendiri lewat `RegisterTranslation`. Caranya ada di [Golang Gin Validation: Pesan Error & Terjemahan](#gin-validation--terjemahan).

**Sekarang API kita bisa** menjawab error validasi dengan kalimat dalam bahasa client, memakai nama field yang sama dengan JSON.

## Penutup: struktur akhir

```text
toko/
├── config.yaml
├── uploads/                    gambar yang diunggah, dibuat otomatis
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
    ├── service/                aturan bisnis: produk + cache Redis, auth (bcrypt, JWT), upload gambar
    ├── handler/                route dan handler, cukup c.Error(err) saat gagal
    ├── middleware/             request ID, logger, error (+ test), rate limit, auth, timeout
    ├── validation/             validator Gin: nama field dari tag, kalimat error en + id (+ test)
    ├── platform/platform.go    membuka database, Redis, limiter, logger
    ├── server/                 router Gin, http.Server, dan test router
    └── di/                     wire.go + wire_gen.go
```

## Penutup: kenapa folder `internal/`

Semua package kita ada di bawah `internal/`. Go punya aturan khusus untuk nama folder ini: package di dalamnya **hanya boleh di-import dari module yang sama**.

Kami coba dari module lain bernama `luar`, yang meng-import `toko/internal/model`:

```bash
go build .
```

```text
package luar
	main.go:6:2: use of internal package toko/internal/model not allowed
```

**Compiler** (program yang mengubah kode Go menjadi program jadi) menolaknya: `use of internal package ... not allowed`. Jadi isi `internal/` boleh kita ubah kapan saja tanpa takut merusak program orang lain. Yang memakainya hanya kode di module `toko` sendiri.

## Penutup: arah dependency

**Dependency** di sini artinya "package yang dipakai". Siapa meng-import siapa, dari `go list` pada kode langkah 33 (hanya package milik project). Tanda `→` artinya "meng-import":

```text
cmd/api      → config, di
di           → config, platform, repository, service, handler, server, validation
server       → config, handler, middleware, service
handler      → service, model, apperror
middleware   → service, model, apperror, config, validation
service      → repository, model, apperror, config
platform     → model, config
repository   → model
model, apperror, config, validation → tidak ada
```

Arahnya selalu **ke bawah**: `cmd/api → di → server → handler → service → repository → model`. Lapisan bawah tidak pernah meng-import lapisan atas. Karena itu setiap lapisan bisa dites atau diganti sendiri, seperti repository memori di test langkah 30.

## Penutup: kalau arahnya dilanggar

Untuk percobaan, di salinan kode kami tambahkan `import "toko/internal/service"` ke `repository/gorm.go`. Repository jadi meng-import service, padahal service sudah meng-import repository:

```bash
go build ./...
```

```text
package toko/cmd/api
	imports toko/internal/di from main.go
	imports toko/internal/handler from wire_gen.go
	imports toko/internal/service from auth.go
	imports toko/internal/repository from auth.go
	imports toko/internal/service from gorm.go: import cycle not allowed
```

Baca dari atas: `service` meng-import `repository`, lalu `repository` meng-import `service` lagi. Ini disebut **import cycle** (import yang berputar). Go **tidak mengizinkan import yang berputar**. Kalau repository butuh sesuatu dari service, itu tanda kodenya ada di lapisan yang salah. Pindahkan ke `model` (misalnya sentinel error), yang boleh dipakai semua lapisan.

## Penutup: apa ditaruh di mana

| Folder | Tugasnya | Tidak boleh |
| --- | --- | --- |
| `handler` | baca dan validasi input (`ShouldBind...`), panggil service, kirim JSON, `c.Error(err)` saat gagal | query database, menulis JSON error sendiri |
| `service` | aturan bisnis, cache, mengubah sentinel menjadi `AppError` | memakai `gin.Context` atau apa pun soal HTTP |
| `repository` | simpan dan ambil data dari database | tahu soal HTTP atau aturan bisnis |
| `model` | struct data, input, sentinel error | meng-import package project lain |
| `apperror` | tipe `AppError` | meng-import package project lain |
| `middleware` | kode untuk banyak route: log, error, auth, rate limit, timeout | aturan bisnis satu fitur |
| `validation` | menyiapkan validator Gin sekali saat server mulai: nama field dari tag, kalimat error en + id | route, aturan bisnis, menulis response |
| `platform` | membuka koneksi: database, Redis, limiter, logger | route atau aturan bisnis |
| `server` | menyusun router dan `http.Server` | logika handler |
| `di` | merakit semuanya (Wire) | logika apa pun selain merakit |
| `config` | membaca `config.yaml` dan env | meng-import package project lain |

Perjalanan satu request melewati lapisan-lapisan ini dibahas di [Golang Gin: Alur Request & Goroutine](#gin--alur-request), jalur error-nya di [Golang Gin: Error Handling](#gin--error-handling), dan pilihan struktur lain di [Golang Gin: Struktur Proyek](#gin--struktur-proyek).

## Penutup: latihan menambah fitur kategori

Bagaimana struktur ini dipakai saat menambah fitur? Contoh: **kategori produk**, cukup dua endpoint, `GET /categories` dan `POST /categories`.

Ini **latihan tambahan**, bukan bagian dari langkah 33. Kodenya ada di `examples/gin-dari-nol/extra-category`: salinan langkah 33 ditambah fitur ini. Urutannya dari bawah ke atas, sama seperti arah dependency:

| No | File | Yang dilakukan |
| --- | --- | --- |
| 1 | `model/category.go` (baru) | struct `Category`, `CategoryInput`, sentinel `ErrCategoryExists` |
| 2 | `repository/category.go` (baru) | interface + implementasi GORM |
| 3 | `service/category.go` (baru) | rapikan nama, ubah sentinel menjadi `AppError` 409 |
| 4 | `handler/category.go` (baru) | route, binding, `c.Error` |
| 5 | `server/router.go` | daftarkan route kategori |
| 6 | `platform/platform.go` | `AutoMigrate` tabel `categories` |
| 7 | `di/wire.go` | tambah tiga provider, lalu `wire ./internal/di` |

## Penutup: kategori, model

```go
package model

import "errors"

// Category: kategori produk, misalnya "Minuman"
type Category struct {
	ID   int64  `json:"id" gorm:"primaryKey"`
	Name string `json:"name" gorm:"size:50;not null;uniqueIndex"`
}

// CategoryInput: yang boleh dikirim client saat membuat kategori
type CategoryInput struct {
	Name string `json:"name" binding:"required,min=2,max=50"`
}

// ErrCategoryExists: nama kategori sudah dipakai
var ErrCategoryExists = errors.New("category already exists")
```

- `uniqueIndex` membuat PostgreSQL menolak nama kategori yang sama dua kali.
- Aturan `binding` sama seperti `ProductInput`: nama wajib, 2 sampai 50 karakter.

## Penutup: kategori, repository

```go
// CategoryRepository: penyimpanan kategori. Tidak tahu soal HTTP.
type CategoryRepository interface {
	List(ctx context.Context) ([]model.Category, error)
	Create(ctx context.Context, c *model.Category) error
}

type gormCategoryRepo struct{ db *gorm.DB }

func NewGormCategory(db *gorm.DB) CategoryRepository {
	return &gormCategoryRepo{db: db}
}

func (r *gormCategoryRepo) List(ctx context.Context) ([]model.Category, error) {
	out := []model.Category{}
	err := r.db.WithContext(ctx).Order("name").Find(&out).Error
	return out, err
}

func (r *gormCategoryRepo) Create(ctx context.Context, c *model.Category) error {
	err := r.db.WithContext(ctx).Create(c).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // nama sudah ada (uniqueIndex)
		return model.ErrCategoryExists
	}
	return err
}
```

Sama seperti repository user di langkah 19: error duplikat dari GORM diterjemahkan menjadi sentinel `model.ErrCategoryExists`. Repository tidak tahu status HTTP apa yang cocok.

## Penutup: kategori, service

```go
// CategoryService: aturan bisnis kategori. Tidak tahu soal Gin.
type CategoryService struct {
	repo repository.CategoryRepository
}

func NewCategoryService(repo repository.CategoryRepository) *CategoryService {
	return &CategoryService{repo: repo}
}

func (s *CategoryService) List(ctx context.Context) ([]model.Category, error) {
	return s.repo.List(ctx)
}

func (s *CategoryService) Create(ctx context.Context, in model.CategoryInput) (model.Category, error) {
	c := model.Category{Name: strings.TrimSpace(in.Name)}
	if err := s.repo.Create(ctx, &c); err != nil {
		if errors.Is(err, model.ErrCategoryExists) { // sentinel dari repository -> jawaban 409
			return model.Category{}, apperror.New(http.StatusConflict, "category_exists", "category already exists", err)
		}
		return model.Category{}, err
	}
	return c, nil
}
```

Service yang memutuskan jawabannya untuk client: sentinel menjadi `AppError` 409, sama seperti `email_taken` di langkah 19. Service tidak memakai Gin sama sekali.

## Penutup: kategori, handler

```go
// Register: GET untuk semua orang, POST wajib login
func (h *CategoryHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	g := r.Group("/categories")
	g.GET("", h.list)
	g.POST("", auth, h.create)
}

func (h *CategoryHandler) list(c *gin.Context) {
	out, err := h.svc.List(c.Request.Context())
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, out)
}

func (h *CategoryHandler) create(c *gin.Context) {
	var in model.CategoryInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	cat, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, cat)
}
```

Bentuknya sama dengan `ProductHandler`: baca input, panggil service, kirim JSON. Saat gagal cukup `c.Error(err)` lalu `return`. `ErrorHandler` **tidak perlu diubah**: error validasi, 409, dan 500 sudah ia kenal.

## Penutup: kategori, router dan tabel

Route didaftarkan di router, dengan middleware login yang sama untuk `POST`:

```diff
 	auth *handler.AuthHandler,
 	uploads *handler.UploadHandler,
+	categories *handler.CategoryHandler,
 ) *gin.Engine {
 	gin.SetMode(cfg.Server.Mode)
@@ ... @@
 	products.Register(r, requireLogin) // auth untuk route tulis
 	auth.Register(r)
-	uploads.Register(r, requireLogin) // upload juga wajib login
+	uploads.Register(r, requireLogin)    // upload juga wajib login
+	categories.Register(r, requireLogin) // fitur baru: kategori
 	// GET /uploads/<nama>: file dari folder upload, boleh dibaca siapa saja
 	r.Static("/uploads", cfg.Upload.Dir)
```

Baris `uploads.Register` hanya berubah spasinya, dirapikan `gofmt`. Tabelnya dibuat `AutoMigrate`:

```diff
 	}
 	cleanup := func() { sqlDB.Close() }
-	// buat tabel products dan users dari struct-nya (cukup untuk belajar)
-	if err := db.AutoMigrate(&model.Product{}, &model.User{}); err != nil {
+	// buat tabel products, users, dan categories dari struct-nya
+	if err := db.AutoMigrate(&model.Product{}, &model.User{}, &model.Category{}); err != nil {
 		cleanup()
 		return nil, nil, fmt.Errorf("migrate: %w", err)
```

## Penutup: kategori, Wire

```diff
 		repository.NewGorm,
 		repository.NewGormUser,
+		repository.NewGormCategory, // fitur baru: kategori
 		service.NewProductService,
 		service.NewAuthService,
 		service.NewUploadService,
+		service.NewCategoryService,
 		handler.NewProductHandler,
 		handler.NewAuthHandler,
 		handler.NewUploadHandler,
+		handler.NewCategoryHandler,
 		server.NewRouter,
 		server.NewHTTPServer,
```

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Wire menemukan sendiri urutannya. Di `wire_gen.go` yang baru ada tiga baris tambahan, lalu `categoryHandler` diberikan ke `server.NewRouter`:

```go
	categoryRepository := repository.NewGormCategory(db)
	categoryService := service.NewCategoryService(categoryRepository)
	categoryHandler := handler.NewCategoryHandler(categoryService)
	engine := server.NewRouter(cfg, logger, universalTranslator, limiter, authService, productHandler, authHandler, uploadHandler, categoryHandler)
```

## Penutup: kategori, jalankan dan coba

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
curl -s -w ' [%{http_code}]\n' localhost:8080/categories
```

| Percobaan | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"Minuman"}` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST` `{"name":"Minuman"}` | 201 | `{"id":1,"name":"Minuman"}` |
| `POST` `{"name":"  Makanan  "}` | 201 | `{"id":2,"name":"Makanan"}` |
| `GET /categories` | 200 | `[{"id":2,"name":"Makanan"},{"id":1,"name":"Minuman"}]` |
| `POST` `{"name":"A"}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters in length"},"message":"input is not valid"}}` |
| `POST` `{"name":"A"}`, `Accept-Language: id` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"panjang minimal name adalah 2 karakter"},"message":"input is not valid"}}` |
| `POST` `{"name":"Minuman"}` lagi | 409 | `{"error":{"code":"category_exists","message":"category already exists"}}` |

Yang membuktikan strukturnya bekerja: tanpa mengubah satu baris pun di middleware, fitur baru langsung mendapat login (401), validasi dengan pesan dua bahasa (400), bentuk error yang sama (409), log dengan `request_id`, rate limit, dan timeout.

Perhatikan juga: daftar diurutkan menurut nama, dan spasi di `"  Makanan  "` dibuang oleh service.

## Penutup: dari langkah 1 ke langkah 33

| Hal | Langkah 1 | Langkah 33 |
| --- | --- | --- |
| Routing dan JSON | `net/http`, encode sendiri | Gin, `c.JSON` |
| Data | tidak ada | PostgreSQL lewat GORM, aman dari race |
| Input salah | tidak dicek | validasi `binding` + pesan per field dalam bahasa Inggris atau Indonesia |
| Struktur | satu file | handler / service / repository |
| Pengaturan | ditulis di kode | `config.yaml` + env |
| Kecepatan baca | | cache Redis, tetap jalan kalau Redis mati |
| Log | | satu baris `slog` per request, dengan request ID |
| Error | | satu `ErrorHandler`, JSON di semua kasus termasuk panic, 404, 405 |
| Akses | siapa pun boleh apa saja | CORS per origin, login bcrypt + JWT untuk menulis |
| File gambar | | upload satu atau banyak file, cek isi asli, batas ukuran sejak awal, disajikan `r.Static` |
| Perlindungan | | rate limit per IP, timeout per request, timeout server |
| Rakitan | | provider + Wire |
| Mematikan server | request terputus | graceful shutdown |
| Mengecek perilaku | curl satu per satu | `go test`, tanpa database |

## Penutup: langkah berikutnya

Yang belum dibahas di slide ini, dan di mana mempelajarinya:

- **Test lebih lanjut** (service, repository dengan database test sungguhan, **mock** yaitu komponen tiruan untuk test): [Golang Gin: Testing](#gin--testing).
- **Refresh token dan logout** untuk JWT: [Konsep JWT](#jwt--pengantar).
- **Migration** sungguhan sebagai pengganti `AutoMigrate`, serta query GORM yang lebih lengkap: [Golang GORM](#gorm--ringkasan).
- Pengaturan lain dengan Viper: [Golang Viper](#viper--pengantar).
- **Upload, unduhan, dan file statis** lebih lengkap (nama asli di header unduhan, `embed.FS`): [Golang Gin: Upload, File & Static](#gin--file-static).
- **Health check** (`/healthz` dan `/readyz`, alamat untuk mengecek "apakah server sehat?"), dibutuhkan saat API dijalankan oleh load balancer, Docker, atau Kubernetes: [Golang Gin: Server](#gin--server).

Ingin melihat versi yang lebih lengkap? Buka [Contoh Project: Project API Toko (Gin)](#gin-project--readme-md). Strukturnya mirip dengan hasil akhir slide ini.
