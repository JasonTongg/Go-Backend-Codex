Di slide ini kita membuat **API Booking Tiket** dari nol sampai menjadi API proper. Contohnya: konser "Konser Senja" dengan 100 kursi, harga tiket 150000. Pembeli memilih nomor kursi, kursinya ditahan 10 menit, lalu dibayar lewat payment gateway. Kita mulai dari versi yang sangat sederhana, lalu memperbaikinya sedikit demi sedikit.

Bedanya dengan [API Toko Online](#dari-nol--slides): di sistem booking, **barangnya terbatas dan diperebutkan**. Seratus orang bisa menekan tombol "pesan" di detik yang sama untuk 10 kursi terakhir. API yang kelihatannya benar saat dicoba sendirian bisa menjual tiket lebih banyak dari kursinya. Sebagian besar slide ini membahas cara mencegah hal itu.

Setiap langkah hanya menambah **satu hal baru**, dan punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Idenya:** cara kerjanya dulu, sering dengan animasi langkah demi langkah. Tekan tombol putar, atau maju satu per satu.
3. **Perubahan:** daftar **Yang harus kamu lakukan** (file mana, folder mana), lalu kodenya. File baru ditulis lengkap. Kalau kode lama diubah, ada dua kotak: **Sebelum** (baris berlatar merah dihapus atau diganti) dan **Sesudah** (baris berlatar hijau baru atau diubah). Baris **Lokasi** menyebut fungsi, method, atau struct yang diubah, plus nomor barisnya di file kamu (nomor baris sebelum diubah). Sesudah kode ada **Kode yang mungkin asing**: penjelasan singkat setiap bagian kode yang mungkin baru atau terlupa.
4. **Jalankan dan coba:** perintah yang harus diketik, di terminal mana, dan **Hasil yang benar** yang harus kamu lihat. Termasuk percobaan yang **harus gagal**.
5. **Tapi masih ada kekurangan:** kita coba hal yang belum ditangani, lihat hasilnya, lalu tentukan apa yang ditambah di langkah berikutnya.
6. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan, dan semua hasil yang ditampilkan adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/booking-dari-nol/step01` sampai `step37` di repo docs ini. Kalau kodemu tidak jalan, bandingkan dengan folder langkah yang sama. Setelah langkah 37 ada **Penutup**: struktur akhir, arah dependency, dan latihan menambah fitur daftar tunggu (`extra-waitlist`).

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

> **Kapan membaca slide ini?** Setelah slide [API Toko Online](#dari-nol--slides). Hal yang sudah dibahas di sana (Gin, lapisan handler/service/repository, GORM, goose, Viper, JWT, middleware, Wire) tetap dijelaskan lagi singkat di sini, jadi tidak apa-apa kalau kamu sudah lupa. Yang baru dan dibahas pelan-pelan: transaksi, penguncian baris, kursi yang tidak boleh dobel, waktu tahan, worker, pembayaran yang aman diulang, webhook, dan state machine.

## Cara memakai slide ini (1/2)

Kamu akan memakai **dua terminal** (jendela command line) sekaligus. Di VS Code: menu **Terminal → New Terminal**, lalu tombol **+** untuk terminal kedua.

| Nama di slide | Gunanya | Isinya |
| --- | --- | --- |
| **Terminal 1 (server)** | menjalankan API kita | `go run ...`; terminal ini "sibuk" selama server jalan, jangan ditutup |
| **Terminal 2 (untuk mencoba)** | mengirim request ke API | `curl ...`, `psql ...` |
| **Terminal 3** | hanya di beberapa percobaan | dijelaskan di slide-nya |

Setiap perintah ditulis di kotak sendiri. Salin satu kotak, tempel di terminal yang disebut, lalu tekan Enter. Perintahnya untuk terminal **bash**: Linux, macOS, WSL, atau Git Bash di Windows.

Sesudah perintah ada **Hasil yang benar**: tulisan yang seharusnya muncul. Bandingkan dengan layarmu. Angka yang berubah setiap kali dijalankan (jam, tanggal, waktu proses seperti `123.778µs`) boleh berbeda. Yang harus sama adalah bentuknya, kode status (`200`, `404`, ...), dan isi JSON-nya.

Kalau hasilmu berbeda, cari kotak **Kalau hasilmu beda**. Di situ ada pesan error yang paling sering muncul, beserta artinya dan cara memperbaikinya.

## Cara memakai slide ini (2/2)

Tiga kebiasaan yang mencegah kebanyakan masalah:

1. **Setiap kali kode diubah, restart server.** Klik Terminal 1, tekan **Ctrl+C** (server berhenti), lalu jalankan lagi perintah `go run` yang sama. Server yang sedang jalan masih memakai kode lama.
2. **Jalankan perintah dari folder project.** Semua perintah `go ...` dijalankan di folder `booking` (folder yang berisi `go.mod`). Cek dengan `pwd` (folder saat ini) dan `ls` (isi folder).
3. **Simpan file sebelum menjalankan.** Di VS Code: **Ctrl+S**. File yang belum disimpan punya tanda titik di tab-nya.

Nomor baris di **Lokasi** adalah nomor sebelum file diubah. Kalau satu file punya beberapa Lokasi, nomor di bawahnya bisa bergeser setelah perubahan pertama. Pegangan yang pasti: nama fungsi di Lokasi, dan baris yang tidak berwarna di kotak **Sebelum** (baris itu ada di file-mu persis seperti di kotak).

Dua jenis percobaan di bagian **tapi masih ada kekurangan**:

| Tulisan di slide | Artinya |
| --- | --- |
| **Coba sendiri** | ketik perintahnya; kalau kodenya diubah untuk percobaan, slide menyuruh mengembalikannya |
| **Cukup baca** | percobaan yang butuh alat atau persiapan khusus; baca hasilnya saja |

Catatan port: langkah 1 sampai 8 dijalankan persis seperti di komputermu, dengan API di port 8080 dan PostgreSQL di port 5432. Mulai langkah 9, hasilnya berasal dari percobaan di server terpisah dengan port 18080 (API), 15434 (PostgreSQL), dan 16391 (Redis). Di komputermu, tetap pakai port bawaan 8080, 5432, dan 6379 seperti di `config.yaml`.

## Kata-kata yang sering muncul

| Istilah | Artinya | Contoh di slide ini |
| --- | --- | --- |
| **event** | acara yang tiketnya dijual | Konser Senja, kuota 100 |
| **quota** | jumlah tiket yang dijual untuk satu event | `"quota":100` |
| **sold** | jumlah tiket yang sudah terjual | `"sold":13` |
| **booking** | satu pesanan: event, nomor kursi, status | booking 7, kursi `[11, 12]` |
| **race condition** | dua request berjalan bersamaan dan saling menimpa, sehingga hasilnya salah | 100 tiket terjual dari kuota 10 |
| **transaksi** | beberapa perintah database yang berhasil semua atau batal semua | simpan booking + kursi |
| **lock** (kunci) | tanda di database: "baris ini sedang dipakai, tunggu" | `SELECT ... FOR UPDATE` |
| **deadlock** | dua transaksi saling menunggu kunci milik yang lain, selamanya | A memegang kursi 1, B memegang kursi 2 |
| **worker** | kode yang bekerja sendiri di belakang layar, tanpa menunggu request | melepas kursi yang tidak dibayar |
| **idempotent** | dikirim dua kali hasilnya sama dengan dikirim sekali | tombol bayar diklik dua kali |
| **webhook** | request dari layanan lain ke API kita untuk memberi kabar | "pembayaran 3 berhasil" |
| **HMAC** | tanda tangan dari sebuah teks dan sebuah rahasia; tanpa rahasianya tidak bisa dibuat | header `X-Webhook-Signature` |
| **state machine** | daftar status dan perpindahan status yang boleh | `pending` → `paid` |
| **cache** | salinan data di tempat yang lebih cepat dibaca | detail event di Redis |
| **token** (JWT) | bukti login yang dikirim di setiap request | header `Authorization: Bearer ...` |
| **rate limit** | batas jumlah request per user dalam waktu tertentu | 10 booking per menit |
| **integration test** / **unit test** | test bersama database sungguhan / test tanpa database, dengan bagian tiruan | 100 goroutine memperebutkan 10 kursi |

`curl` adalah program di terminal untuk mengirim request. Kita memakainya sebagai client di sepanjang slide ini. `psql` adalah program untuk mengetik perintah SQL langsung ke PostgreSQL. Kita memakainya untuk melihat isi tabel, dan kadang untuk memegang kunci baris dengan sengaja.

## Perjalanan satu tiket

Sebelum menulis kode, lihat dulu tujuan akhirnya: perjalanan satu tiket di API yang sudah jadi (langkah 37).

```anim
{
  "title": "Perjalanan satu tiket sampai lunas",
  "layout": "flow",
  "nodes": [
    {"id": "pick", "label": "pilih kursi", "sub": "POST /events/1/bookings"},
    {"id": "hold", "label": "pending", "sub": "kursi ditahan 10 menit"},
    {"id": "pay", "label": "bayar", "sub": "POST /bookings/7/pay"},
    {"id": "hook", "label": "webhook", "sub": "dari payment gateway"},
    {"id": "paid", "label": "paid", "sub": "tiket milik pembeli"}
  ],
  "edges": [
    {"from": "pick", "to": "hold"},
    {"from": "hold", "to": "pay"},
    {"from": "pay", "to": "hook", "dashed": true},
    {"from": "hook", "to": "paid"}
  ],
  "steps": [
    {"nodes": ["pick"], "text": "Pembeli memilih kursi. Seratus orang bisa memilih kursi yang sama di detik yang sama, tapi hanya satu yang boleh menang."},
    {"nodes": ["pick", "hold"], "edges": ["pick>hold"], "text": "Booking baru berstatus pending: kursinya ditahan untuk pembeli ini, dan orang lain tidak bisa memesannya."},
    {"nodes": ["hold", "pay"], "edges": ["hold>pay"], "text": "Pembeli membayar. Klik dua kali tidak boleh menarik uang dua kali."},
    {"nodes": ["pay", "hook"], "edges": ["pay>hook"], "text": "Hasil pembayaran datang belakangan, lewat webhook dari payment gateway. Webhook palsu harus ditolak."},
    {"nodes": ["hook", "paid"], "edges": ["hook>paid"], "text": "Webhook yang sah memindahkan booking ke paid. Kalau pembeli tidak membayar dalam 10 menit, worker melepas kursinya untuk orang lain."}
  ]
}
```

Setiap kalimat di animasi ini adalah satu masalah yang kita pecahkan di slide ini.

## Peta perjalanan (1/2)

| Langkah | Yang ditambah | Kenapa |
| --- | --- | --- |
| 1 | Daftar event di memori | titik nol: API Gin paling sederhana |
| 2 | Lapisan + validasi | rapi seperti API Toko Online, input salah ditolak |
| 3 | PostgreSQL + GORM + goose | data tidak hilang saat server mati |
| 4 | Viper + cek config | alamat database dan port tidak ditulis di kode |
| 5 | Booking pertama | pembeli bisa memesan tiket |
| 6 | Transaksi + `FOR UPDATE` | tiket tidak terjual melebihi kuota |
| 7 | Satu `UPDATE` bersyarat | sama aman, lebih sedikit menunggu |
| 8 | Kolom `version` | dua admin tidak saling menimpa saat mengedit event |
| 9 | `CHECK` di database | aturan kuota dijaga database sendiri |
| 10 | Nomor kursi + `UNIQUE` | satu kursi tidak bisa dijual dua kali |
| 11 | Beberapa kursi sekaligus | semua kursi didapat, atau tidak sama sekali |
| 12 | Status `pending` + batas waktu | kursi ditahan selama pembeli membayar |
| 13 | Worker | kursi yang tidak dibayar dilepas otomatis |
| 14 | Graceful shutdown | server dan worker berhenti tanpa memutus pekerjaan |
| 15 | `FOR UPDATE SKIP LOCKED` | dua server tidak melepas kursi yang sama |
| 16 | Bayar (simulasi) | booking bisa menjadi `paid` |
| 17 | `Idempotency-Key` | klik dua kali tidak membayar dua kali |
| 18 | Webhook | hasil bayar datang dari payment gateway |
| 19 | Tanda tangan HMAC | webhook palsu ditolak |

## Peta perjalanan (2/2)

| Langkah | Yang ditambah | Kenapa |
| --- | --- | --- |
| 20 | Timestamp + `hmac.Equal` | webhook lama yang direkam tidak bisa dikirim ulang |
| 21 | State machine | webhook dobel atau terlambat tidak merusak status |
| 22 | Batal + `CHECK` status | pembeli bisa membatalkan, status aneh ditolak database |
| 23 | Satu pembayaran aktif | dua tab tidak membuat dua pembayaran |
| 24 | Register + login | user punya akun dan token |
| 25 | Wajib login | setiap booking punya pemilik |
| 26 | Hanya pemilik | booking orang lain tidak bisa dilihat atau dibatalkan |
| 27 | Role admin | hanya admin yang mengubah event |
| 28 | Redis cache | detail event cepat, database lebih ringan |
| 29 | Hapus cache saat data berubah | angka kursi di halaman event tidak basi |
| 30 | Rate limit per user | satu user tidak bisa memborong kursi dengan skrip |
| 31 | Request ID + `slog` | setiap baris log bisa dilacak ke request-nya |
| 32 | Error di satu tempat | semua error dijawab dengan bentuk yang sama |
| 33 | `App` + provider | `main.go` pendek, server dan worker dijalankan bersama |
| 34 | Wire | kode perakitan ditulis otomatis |
| 35 | `/healthz` dan `/readyz` | load balancer tahu kapan server siap |
| 36 | Test dengan database sungguhan | perebutan kursi dicek otomatis |
| 37 | Test service dengan repository palsu | aturan bisnis dicek otomatis, cepat, tanpa database |

Yang kamu butuhkan: Go 1.26 ke atas, curl, PostgreSQL (mulai langkah 3), dan Redis (mulai langkah 28). Cara memasangnya ada di [Dasar Go: Pengantar](#dasar-go--pengantar), [PostgreSQL: Pengantar](#postgresql--pengantar), dan [Redis: Setup](#redis--setup).

## Langkah 1: daftar event di memori

Di langkah ini kamu akan membuat API yang menampilkan daftar event dan menambah event baru.

**Kegunaan:** titik awal yang paling sederhana. Semua kode ada di satu file `main.go`, dan datanya disimpan di memori (RAM). Dari sini kita perbaiki sedikit demi sedikit.

| Istilah baru | Artinya |
| --- | --- |
| **API** | program yang menerima request dan menjawab dengan data (di sini JSON), bukan halaman web |
| **route** | pasangan method + alamat, misalnya `GET /events`, beserta kode yang menjawabnya |
| **JSON** | format teks untuk data, misalnya `{"id":1,"name":"Konser Senja"}` |
| **module** | satu project Go. Namanya ditulis di file `go.mod` |
| **memori** | tempat data selama program jalan. Data di memori hilang saat program berhenti |

Kalau Gin masih asing, baca dulu [Golang Gin: Pengantar](#gin--pengantar).

## Langkah 1: siapkan folder project

**Yang harus kamu lakukan:**

1. Buka satu terminal. Ini **Terminal 1**.
2. Cek bahwa Go sudah terpasang.
3. Buat folder `booking`, masuk ke folder itu, lalu jadikan module Go.
4. Pasang Gin, library untuk membuat API.

```bash
go version
```

**Hasil yang benar:**

```text
go version go1.26.0 linux/amd64
```

Angkanya harus 1.26 atau lebih baru. Bagian `linux/amd64` bisa berbeda (misalnya `windows/amd64` atau `darwin/arm64`).

```bash
mkdir booking && cd booking
go mod init booking
```

**Hasil yang benar:**

```text
go: creating new go.mod: module booking
```

```bash
go get github.com/gin-gonic/gin@v1.12.0
```

**Hasil yang benar:** sekitar 30 baris yang diawali `go: added`. Yang paling penting adalah baris ini:

```text
go: added github.com/gin-gonic/gin v1.12.0
```

`@v1.12.0` memilih versi yang sama dengan slide ini, supaya hasilmu sama. Sekarang folder `booking` berisi `go.mod` (nama module dan daftar library) dan `go.sum` (sidik jari setiap library).

## Langkah 1: main.go

**Yang harus kamu lakukan:** buat file baru `main.go` di folder `booking` (sejajar dengan `go.mod`), salin seluruh isi kotak ini, lalu simpan.

```go
package main

import (
	"net/http"
	"strconv"
	"sync"
	"time"

	"github.com/gin-gonic/gin"
)

// Event: satu acara, misalnya konser, dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
}

var (
	mu     sync.Mutex // menjaga events dan nextID
	nextID int64      = 3
	events            = []Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	}
)

func main() {
	r := gin.Default()

	r.GET("/events", func(c *gin.Context) {
		mu.Lock()
		defer mu.Unlock()
		c.JSON(http.StatusOK, events)
	})

	r.GET("/events/:id", func(c *gin.Context) {
		id, _ := strconv.ParseInt(c.Param("id"), 10, 64)
		mu.Lock()
		defer mu.Unlock()
		for _, e := range events {
			if e.ID == id {
				c.JSON(http.StatusOK, e)
				return
			}
		}
		c.JSON(http.StatusNotFound, gin.H{"error": "event not found"})
	})

	r.POST("/events", func(c *gin.Context) {
		var e Event
		if err := c.ShouldBindJSON(&e); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON"})
			return
		}
		mu.Lock()
		defer mu.Unlock()
		e.ID = nextID
		nextID++
		events = append(events, e)
		c.JSON(http.StatusCreated, e)
	})

	r.Run(":8080")
}
```

Isinya: struct `Event`, daftar dua event di memori, dan tiga route: `GET /events`, `GET /events/:id`, `POST /events`.

## Langkah 1: penjelasan main.go (1/2)

**Kode yang mungkin asing** (baris 1 sampai 28):

- `package main`: file ini adalah program yang bisa dijalankan. Go mulai menjalankannya dari fungsi `main`.
- `import ( ... )`: daftar package yang dipakai. `net/http` berisi kode status (`http.StatusOK` = 200), `strconv` mengubah teks menjadi angka, `sync` berisi mutex, `time` untuk tanggal dan jam, dan `github.com/gin-gonic/gin` adalah Gin.
- `type Event struct { ... }`: membuat tipe data baru yang berisi beberapa field. Satu `Event` = satu acara.
- `int64`, `int`, `string`, `time.Time`: angka bulat besar, angka bulat, teks, dan waktu.
- `` `json:"starts_at"` ``: **struct tag**. Field `StartsAt` ditulis sebagai `"starts_at"` di JSON.
- `var ( ... )`: membuat beberapa variabel di luar fungsi. Semua fungsi di file ini bisa memakainya.
- `sync.Mutex`: kunci. `mu.Lock()` hanya mengizinkan satu request lewat; request lain menunggu sampai `mu.Unlock()`. Ini mencegah dua request mengubah `events` bersamaan.
- `[]Event{ ... }`: **slice** (daftar) berisi `Event`, langsung diisi dua event.
- `time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC)`: waktu 1 Maret 2027 jam 19:00 zona UTC.

Penjelasan lengkap: [Dasar Go: Struct & Method](#dasar-go--struct-method) dan [Dasar Go: Slice & Map](#dasar-go--slice-map).

## Langkah 1: penjelasan main.go (2/2)

**Kode yang mungkin asing** (baris 30 sampai 67):

- `r := gin.Default()`: `:=` membuat variabel baru sekaligus mengisinya. `gin.Default()` membuat router yang sudah punya logger (baris log di Terminal 1) dan recovery (server tidak mati kalau ada panic).
- `r.GET("/events", func(c *gin.Context) { ... })`: kalau datang request `GET /events`, jalankan fungsi ini. Fungsi tanpa nama yang ditulis langsung seperti ini disebut **fungsi anonim**.
- `c *gin.Context`: semua tentang request ini (path, body, header) dan cara menjawabnya. Tanda `*` artinya **pointer**: fungsi menerima alamat `Context`, bukan salinannya.
- `defer mu.Unlock()`: `defer` menjalankan perintah saat fungsi selesai. Jadi kunci pasti dilepas, walaupun fungsi berhenti di tengah dengan `return`.
- `c.JSON(http.StatusOK, events)`: kirim jawaban dengan status 200, isinya `events` yang diubah menjadi JSON.
- `c.Param("id")`: bagian `:id` dari URL, berupa teks. Untuk `/events/2` hasilnya `"2"`.
- `id, _ := strconv.ParseInt(..., 10, 64)`: ubah teks menjadi angka (basis 10, 64 bit). Fungsi ini mengembalikan **dua nilai**: angka dan error. `_` artinya nilai kedua dibuang (di langkah 2 kita memeriksanya).
- `for _, e := range events`: ulangi untuk setiap event. `_` membuang nomor urut, `e` berisi event-nya.
- `gin.H{"error": "event not found"}`: cara singkat membuat JSON `{"error":"event not found"}`.
- `var e Event`: variabel kosong bertipe `Event`.
- `if err := c.ShouldBindJSON(&e); err != nil { ... }`: baca body JSON ke `e`. `&e` adalah alamat `e`, supaya `ShouldBindJSON` bisa mengisinya. `err != nil` artinya ada error: jawab 400, lalu `return` (berhenti).
- `nextID++`: tambah 1. `append(events, e)`: tambahkan `e` di akhir slice.
- `r.Run(":8080")`: nyalakan server di port 8080. Program diam di baris ini selama server jalan.

Penjelasan lengkap: [Golang Gin: Routing](#gin--routing) dan [Pointer: Artinya](#pointer--arti).

## Langkah 1: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, pastikan kamu masih di folder `booking`, lalu jalankan:

```bash
go run .
```

**Hasil yang benar:**

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /events                   --> main.main.func1 (3 handlers)
[GIN-debug] GET    /events/:id               --> main.main.func2 (3 handlers)
[GIN-debug] POST   /events                   --> main.main.func3 (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

- Baris `[WARNING]` adalah pengingat dari Gin untuk production. Untuk belajar, abaikan saja.
- Tiga baris `GET`/`POST` adalah route kita.
- Baris terakhir yang penting: `Listening and serving HTTP on :8080`. Server sudah jalan dan menunggu request. Terminal ini sekarang "sibuk"; biarkan terbuka.

**Kalau hasilmu beda:**

| Yang muncul | Artinya | Perbaikannya |
| --- | --- | --- |
| `go: go.mod file not found in current directory or any parent directory; see 'go help modules'` | kamu tidak berada di folder project | `cd booking`, lalu ulangi |
| `[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use` | port 8080 sudah dipakai, biasanya oleh server yang masih jalan di terminal lain | cari terminal itu, tekan Ctrl+C, lalu ulangi |

## Langkah 1: coba dari Terminal 2

**Yang harus kamu lakukan:** buka terminal kedua. Ini **Terminal 2**. Folder-nya bebas. Jalankan perintah ini satu per satu.

Daftar semua event:

```bash
curl localhost:8080/events
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00Z","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00Z","price":75000,"quota":50}]
```

Dua event dari slice di `main.go`. Tanda `$` (prompt terminal) akan muncul menempel di akhir JSON; itu normal.

Satu event, dengan status dan header (`-i`):

```bash
curl -i localhost:8080/events/2
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:02:30 GMT
Content-Length: 92

{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00Z","price":75000,"quota":50}
```

Baris pertama `200 OK` artinya berhasil. Tanggal di `Date` pasti berbeda di komputermu.

Event yang tidak ada:

```bash
curl -i localhost:8080/events/9
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:02:30 GMT
Content-Length: 27

{"error":"event not found"}
```

## Langkah 1: log di Terminal 1

Sekarang lihat **Terminal 1**. Setiap request menambah satu baris log di bawah `Listening and serving HTTP on :8080`:

```text
[GIN] 2026/12/30 - 14:02:30 | 200 | 123.778µs |             ::1 | GET      "/events"
[GIN] 2026/12/30 - 14:02:30 | 200 | 55.761µs |             ::1 | GET      "/events/2"
[GIN] 2026/12/30 - 14:02:30 | 404 | 39.071µs |             ::1 | GET      "/events/9"
```

| Bagian | Artinya |
| --- | --- |
| `2026/12/30 - 14:02:30` | kapan request datang |
| `200`, `404` | status yang dikirim |
| `123.778µs` | lama memproses (µs = sepersejuta detik) |
| `::1` | alamat pengirim; `::1` = komputer ini sendiri |
| `GET "/events"` | method dan path |

**Kalau hasilmu beda:** kalau curl menjawab

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

artinya server tidak jalan. Lihat Terminal 1: kalau tidak ada tulisan `Listening and serving HTTP on :8080`, jalankan lagi `go run .` di folder `booking`.

## Langkah 1: tapi masih ada kekurangan

**Coba sendiri** di Terminal 2: kirim event yang jelas salah, kuota minus.

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}
```

- `-X POST`: kirim dengan method POST. `-H '...'`: tambah header yang memberi tahu bahwa body-nya JSON. `-d '...'`: isi body.

Lalu event yang hampir kosong:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"price":-1}'
```

**Hasil yang benar:**

```text
{"id":4,"name":"","starts_at":"0001-01-01T00:00:00Z","price":-1,"quota":0}
```

Keduanya **diterima**. Sekarang ada event dengan kuota `-5`, dan event tanpa nama dengan harga `-1`. Tidak ada yang memeriksa input. Kekurangan kedua: semua kode ada di satu file. Begitu booking dan pembayaran ditambah, `main.go` akan sangat panjang.

Terakhir, matikan server: klik **Terminal 1**, tekan **Ctrl+C**. Baris terakhir di Terminal 1 menjadi:

```text
signal: interrupt
```

Di langkah 2 kita menambah validasi dan memecah kode menjadi lapisan, seperti di API Toko Online.

**Sekarang API kita bisa** menampilkan dan menambah event.

## Langkah 2: lapisan dan validasi

Di langkah ini kamu akan memecah `main.go` menjadi lapisan, dan menolak input yang salah.

**Masalah:** event dengan kuota `-5` diterima, dan semua kode menumpuk di satu file.

**Kegunaan:** setiap lapisan punya satu tugas, jadi kodenya mudah dicari dan diganti. Susunan foldernya sama dengan [API Toko Online](#dari-nol--slides):

```text
booking/
├── cmd/api/main.go            merakit semuanya, lalu menyalakan server
└── internal/
    ├── model/event.go         bentuk data + aturan input
    ├── repository/            menyimpan dan membaca data
    ├── service/event.go       aturan bisnis
    └── handler/               HTTP: membaca request, menulis response
```

| Istilah baru | Artinya |
| --- | --- |
| **package** | satu folder kode Go. Semua file di satu folder memakai nama package yang sama |
| **lapisan** (layer) | kelompok kode dengan satu tugas: handler, service, repository |
| **interface** | daftar method yang harus dimiliki sebuah tipe, tanpa isinya |
| **validasi** | memeriksa input sebelum dipakai, misalnya kuota harus lebih dari 0 |

## Langkah 2: siapkan folder

**Yang harus kamu lakukan:**

1. Kalau server langkah 1 masih jalan, klik **Terminal 1** dan tekan **Ctrl+C**.
2. Di **Terminal 1**, di folder `booking`, hapus `main.go` lama dan buat folder-folder baru:

```bash
rm main.go
mkdir -p cmd/api internal/model internal/repository internal/service internal/handler
```

**Hasil yang benar:** tidak ada tulisan apa pun. Di terminal, "tidak ada tulisan" biasanya artinya berhasil.

`mkdir -p` membuat folder beserta folder induknya sekaligus (`cmd/api` membuat `cmd` lalu `api` di dalamnya).

Lalu buat tujuh file di slide-slide berikutnya. Setiap slide menyebut nama file lengkapnya.

## Langkah 2: model/event.go

**Yang harus kamu lakukan:** buat file baru `internal/model/event.go`, salin seluruh isi kotak ini, lalu simpan.

```go
package model

import (
	"errors"
	"time"
)

// Event: satu acara dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
}

// EventInput: field yang boleh dikirim client, lengkap dengan aturannya
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

var ErrNotFound = errors.New("not found")
```

**Kode yang mungkin asing:**

- `package model`: nama package sama dengan nama folder-nya. File lain memanggilnya dengan `model.Event`.
- `EventInput`: hanya field yang boleh dikirim client. Client tidak bisa mengirim `id` sendiri.
- `` binding:"required,max=100" ``: aturan untuk Gin. `required` wajib diisi, `max=100` paling banyak 100 huruf, `gt=0` lebih dari 0, `gte=0` 0 atau lebih, `lte=100000` paling banyak 100000. Daftar lengkapnya di [Validasi Gin: Tag Bawaan](#gin-validation--tag-bawaan).
- `errors.New("not found")`: membuat satu nilai error. `ErrNotFound` dipakai semua lapisan untuk "data tidak ada".
- Nama yang diawali huruf besar (`Event`, `ErrNotFound`) bisa dipakai dari package lain. Huruf kecil hanya di package itu sendiri.

## Langkah 2: repository/event.go

**Yang harus kamu lakukan:** buat file baru `internal/repository/event.go`, salin seluruh isinya, lalu simpan.

```go
package repository

import (
	"context"

	"booking/internal/model"
)

// EventRepository: semua cara menyimpan dan membaca event.
// Service hanya kenal interface ini, tidak peduli datanya di memori atau di database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}
```

**Kode yang mungkin asing:**

- `type EventRepository interface { ... }`: daftar kemampuan penyimpanan event. Tipe apa pun yang punya keempat method ini dianggap `EventRepository`, tanpa perlu menulis "implements".
- `ctx context.Context`: membawa informasi request, misalnya "request ini sudah dibatalkan". Selalu jadi parameter pertama.
- `([]model.Event, error)`: method mengembalikan dua nilai: hasilnya dan error. Kalau berhasil, error-nya `nil`.
- `e *model.Event`: pointer, supaya repository bisa mengisi `e.ID` dan pemanggil melihat perubahannya.

Penjelasan lengkap: [Dasar Go: Interface](#dasar-go--interface) dan [Dasar Go: Context](#dasar-go--context).

## Langkah 2: repository/memory.go

**Yang harus kamu lakukan:** buat file baru `internal/repository/memory.go`, salin seluruh isinya, lalu simpan.

```go
package repository

import (
	"context"
	"sync"

	"booking/internal/model"
)

// Memory menyimpan event di slice. Datanya hilang saat server mati.
type Memory struct {
	mu     sync.Mutex
	nextID int64
	events []model.Event
}

func NewMemory(seed []model.Event) *Memory {
	return &Memory{nextID: int64(len(seed)) + 1, events: seed}
}

func (m *Memory) List(ctx context.Context) ([]model.Event, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	return append([]model.Event(nil), m.events...), nil // salinan, supaya slice asli tidak diubah dari luar
}

func (m *Memory) Get(ctx context.Context, id int64) (model.Event, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, e := range m.events {
		if e.ID == id {
			return e, nil
		}
	}
	return model.Event{}, model.ErrNotFound
}

func (m *Memory) Create(ctx context.Context, e *model.Event) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	e.ID = m.nextID
	m.nextID++
	m.events = append(m.events, *e)
	return nil
}

func (m *Memory) Update(ctx context.Context, e *model.Event) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	for i := range m.events {
		if m.events[i].ID == e.ID {
			m.events[i] = *e
			return nil
		}
	}
	return model.ErrNotFound
}
```

**Kode yang mungkin asing:**

- `func (m *Memory) List(...)`: method milik `Memory`. `(m *Memory)` disebut **receiver**: di dalam method, `m` adalah `Memory` yang dipanggil.
- `NewMemory(seed)`: fungsi pembuat (**constructor**). `&Memory{...}` membuat `Memory` baru dan mengembalikan alamatnya.
- `append([]model.Event(nil), m.events...)`: membuat salinan slice. `...` artinya "masukkan semua isi slice satu per satu".
- `return model.Event{}, model.ErrNotFound`: kalau tidak ketemu, kembalikan event kosong dan error.
- `m.events[i] = *e`: `*e` mengambil isi dari alamat `e`.

## Langkah 2: service/event.go

**Yang harus kamu lakukan:** buat file baru `internal/service/event.go`, salin seluruh isinya, lalu simpan.

```go
package service

import (
	"context"
	"strings"

	"booking/internal/model"
	"booking/internal/repository"
)

// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo repository.EventRepository
}

func NewEventService(repo repository.EventRepository) *EventService {
	return &EventService{repo: repo}
}

func (s *EventService) List(ctx context.Context) ([]model.Event, error) {
	return s.repo.List(ctx)
}

func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
	return s.repo.Get(ctx, id)
}

func (s *EventService) Create(ctx context.Context, in model.EventInput) (model.Event, error) {
	e := model.Event{Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Create(ctx, &e)
	return e, err
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventInput) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Update(ctx, &e)
	return e, err
}
```

**Kode yang mungkin asing:**

- `repo repository.EventRepository`: service hanya kenal interface. Ia tidak tahu datanya di memori atau di database.
- `strings.TrimSpace(in.Name)`: membuang spasi di awal dan akhir nama. `"  Konser  "` menjadi `"Konser"`.
- `err := s.repo.Create(ctx, &e)` lalu `return e, err`: kembalikan event dan error apa adanya. Kalau `err` bukan `nil`, pemanggil yang memutuskan jawabannya.

## Langkah 2: handler/response.go (1/2)

**Yang harus kamu lakukan:** buat file baru `internal/handler/response.go`, salin seluruh isinya, lalu simpan.

```go
package handler

import (
	"errors"
	"log"
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"

	"booking/internal/model"
)

// JSONFieldNames: error validasi memakai nama field di JSON ("starts_at"), bukan nama di Go ("StartsAt")
func JSONFieldNames() {
	if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
		v.RegisterTagNameFunc(func(f reflect.StructField) string {
			return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		})
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: JSON rusak atau input gagal validasi -> 400
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) {
		writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

// fail: error dari service -> status HTTP. Satu tempat untuk semua handler.
func fail(c *gin.Context, err error) {
	switch {
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	default:
		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// parseID membaca :id dari path. Kalau bukan angka, langsung menjawab 400.
func parseID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		writeError(c, http.StatusBadRequest, "bad_request", "id must be a positive number")
		return 0, false
	}
	return id, true
}
```

## Langkah 2: handler/response.go (2/2)

**Kode yang mungkin asing:**

- `JSONFieldNames`: membuat error validasi memakai nama JSON (`"starts_at"`), bukan nama Go (`"StartsAt"`). Dipanggil sekali di `main`.
- `writeError`: semua error dikirim dengan bentuk yang sama: `{"error":{"code":"...","message":"..."}}`. Client cukup membaca `code`.
- `var ve validator.ValidationErrors` dan `errors.As(err, &ve)`: "apakah error ini error validasi? Kalau ya, isi `ve`". Kalau bukan (misalnya JSON rusak), jawab `bad_request`.
- `for _, fe := range ve`: setiap field yang salah. `fe.Tag()` adalah nama aturannya (`gt`), `fe.Param()` angkanya (`0`), jadi hasilnya `"gt=0"`.
- `switch { case errors.Is(err, model.ErrNotFound): ... }`: `errors.Is` mengecek "apakah error ini `ErrNotFound`?". `switch` tanpa nilai memeriksa setiap `case` dari atas.
- `default:` error lain menjadi 500. Detailnya hanya ditulis ke log dengan `log.Printf`, client hanya mendapat pesan umum.
- `parseID` mengembalikan `(int64, bool)`. `false` artinya jawaban 400 sudah dikirim, handler tinggal `return`.

Penjelasan lengkap: [Dasar Go: Error](#dasar-go--error) dan [Validasi Gin: Error Handling](#gin-validation--error-handling).

## Langkah 2: handler/event.go

**Yang harus kamu lakukan:** buat file baru `internal/handler/event.go`, salin seluruh isinya, lalu simpan.

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type EventHandler struct {
	svc *service.EventService
}

func NewEventHandler(svc *service.EventService) *EventHandler {
	return &EventHandler{svc: svc}
}

func (h *EventHandler) Register(r *gin.Engine) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", h.create)
	r.PUT("/events/:id", h.update)
}

func (h *EventHandler) list(c *gin.Context) {
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, events)
}

func (h *EventHandler) get(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	e, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, e)
}

func (h *EventHandler) create(c *gin.Context) {
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	e, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, e)
}

func (h *EventHandler) update(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	e, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, e)
}
```

**Kode yang mungkin asing:**

- `Register(r *gin.Engine)`: mendaftarkan semua route event ke router. `h.list` adalah method `list` milik `h`, dikirim sebagai fungsi (belum dipanggil).
- `c.Request.Context()`: context dari request HTTP ini, diteruskan ke service.
- `id, ok := parseID(c)` lalu `if !ok { return }`: kalau id salah, `parseID` sudah menjawab 400, jadi handler berhenti.
- Polanya selalu sama: baca input, panggil service, lalu `c.JSON` kalau berhasil, `failBind` kalau input salah, atau `fail` kalau service mengembalikan error.

## Langkah 2: cmd/api/main.go

**Yang harus kamu lakukan:** buat file baru `cmd/api/main.go`, salin seluruh isinya, lalu simpan.

```go
package main

import (
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/handler"
	"booking/internal/model"
	"booking/internal/repository"
	"booking/internal/service"
)

func main() {
	repo := repository.NewMemory([]model.Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	})
	events := handler.NewEventHandler(service.NewEventService(repo))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
```

**Kode yang mungkin asing:**

- `"booking/internal/handler"`: import package dari project sendiri. `booking` adalah nama module di `go.mod`, lalu path foldernya.
- `repository.NewMemory([]model.Event{...})`: membuat penyimpanan di memori, langsung diisi dua event.
- `handler.NewEventHandler(service.NewEventService(repo))`: merakit dari dalam ke luar: repository masuk ke service, service masuk ke handler.
- `events.Register(r)`: route event didaftarkan oleh handler-nya sendiri.

## Langkah 2: perjalanan satu request

```anim
{
  "title": "POST /events melewati tiga lapisan",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "POST /events", "sub": "JSON event"},
    {"id": "h", "label": "handler", "sub": "ShouldBindJSON"},
    {"id": "s", "label": "service", "sub": "TrimSpace nama"},
    {"id": "r", "label": "repository", "sub": "simpan, beri id"},
    {"id": "res", "label": "201", "sub": "event + id"}
  ],
  "edges": [
    {"from": "req", "to": "h"},
    {"from": "h", "to": "s"},
    {"from": "s", "to": "r"},
    {"from": "r", "to": "res"}
  ],
  "steps": [
    {"nodes": ["req", "h"], "edges": ["req>h"], "text": "Handler membaca JSON ke EventInput. Kalau aturan binding dilanggar, failBind menjawab 400 dan request berhenti di sini."},
    {"nodes": ["h", "s"], "edges": ["h>s"], "text": "Input yang lolos diteruskan ke service. Service merapikan nama dengan strings.TrimSpace, tanpa tahu apa pun soal HTTP."},
    {"nodes": ["s", "r"], "edges": ["s>r"], "text": "Service memanggil repository lewat interface EventRepository. Untuk sekarang isinya Memory: slice di memori."},
    {"nodes": ["r", "res"], "edges": ["r>res"], "text": "Event mendapat id, lalu handler mengirimnya dengan c.JSON dan status 201."}
  ]
}
```

Setiap lapisan hanya bicara dengan lapisan di sebelahnya. Karena service hanya kenal interface, di langkah 3 `Memory` bisa diganti PostgreSQL tanpa mengubah service.

## Langkah 2: cek file, lalu go mod tidy

**Yang harus kamu lakukan:** di **Terminal 1**, di folder `booking`, cek bahwa ketujuh file sudah ada:

```bash
find . -name '*.go' | sort
```

**Hasil yang benar:**

```text
./cmd/api/main.go
./internal/handler/event.go
./internal/handler/response.go
./internal/model/event.go
./internal/repository/event.go
./internal/repository/memory.go
./internal/service/event.go
```

Kalau ada yang kurang atau namanya beda, perbaiki dulu. `main.go` di folder paling atas harus sudah tidak ada.

Lalu rapikan daftar library. `response.go` memakai package `validator` secara langsung, jadi `go.mod` perlu diperbarui:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada tulisan apa pun.

## Langkah 2: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, di folder `booking`, jalankan. Perhatikan: sekarang `./cmd/api`, bukan `.`, karena `main.go` pindah ke folder `cmd/api`.

```bash
go run ./cmd/api
```

**Hasil yang benar:**

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /events                   --> booking/internal/handler.(*EventHandler).list-fm (3 handlers)
[GIN-debug] GET    /events/:id               --> booking/internal/handler.(*EventHandler).get-fm (3 handlers)
[GIN-debug] POST   /events                   --> booking/internal/handler.(*EventHandler).create-fm (3 handlers)
[GIN-debug] PUT    /events/:id               --> booking/internal/handler.(*EventHandler).update-fm (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

Sekarang ada empat route, dan nama handler-nya menunjuk ke method di `EventHandler`.

**Kalau hasilmu beda:** kalau muncul

```text
no Go files in /home/kamu/booking
```

kamu mengetik `go run .`. Folder paling atas tidak punya file `.go` lagi. Pakai `go run ./cmd/api`.

## Langkah 2: coba dari Terminal 2 (1/2)

**Yang harus kamu lakukan:** di **Terminal 2**, kirim lagi event dengan kuota minus:

```bash
curl -i -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}'
```

**Hasil yang benar:**

```text
HTTP/1.1 400 Bad Request
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:05:33 GMT
Content-Length: 95

{"error":{"code":"validation_failed","fields":{"quota":"gt=0"},"message":"input is not valid"}}
```

Sekarang ditolak dengan `400`, dan `fields` menyebut field yang salah beserta aturannya: `quota` harus `gt=0`.

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"price":-1}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}}
```

Keempat kesalahan disebut sekaligus.

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{rusak'
```

**Hasil yang benar:**

```text
{"error":{"code":"bad_request","message":"invalid JSON body"}}
```

## Langkah 2: coba dari Terminal 2 (2/2)

Event yang benar:

```bash
curl -i -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":40}'
```

**Hasil yang benar:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:05:33 GMT
Content-Length: 89

{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":40}
```

`201 Created` dan event mendapat `"id":3`. Ubah harganya menjadi 60000 dengan `PUT`:

```bash
curl -X PUT localhost:8080/events/3 -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":60000,"quota":40}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":60000,"quota":40}
```

Id yang bukan angka, lalu id yang tidak ada:

```bash
curl localhost:8080/events/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a positive number"}}
```

```bash
curl localhost:8080/events/99
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

| Request | Status | `code` |
| --- | --- | --- |
| `POST` kuota `-5` / `{"price":-1}` | 400 | `validation_failed` |
| `POST` body `{rusak` | 400 | `bad_request` |
| `POST` Teater Anak, kuota 40 | 201 | |
| `PUT /events/3` | 200 | |
| `GET /events/abc` | 400 | `bad_request` |
| `GET /events/99` | 404 | `not_found` |

## Langkah 2: tapi masih ada kekurangan

**Coba sendiri:** matikan server (Terminal 1, **Ctrl+C**), nyalakan lagi dengan `go run ./cmd/api`, lalu di Terminal 2 cari event "Teater Anak" yang baru saja dibuat:

```bash
curl localhost:8080/events/3
```

**Hasil yang benar:**

```text
{"error":{"code":"not_found","message":"not found"}}
```

**Event nomor 3 hilang.** Datanya hanya di memori, jadi ikut hilang saat server mati. Untuk sistem booking ini fatal: pesanan pembeli juga akan hilang.

Matikan server lagi (Ctrl+C di Terminal 1). Di langkah 3 kita menyimpan data di **PostgreSQL**.

**Sekarang API kita bisa** menolak input yang salah dengan pesan yang jelas, dan kodenya tersusun per lapisan.

## Langkah 3: PostgreSQL, GORM, dan goose

Di langkah ini kamu akan menyimpan event di PostgreSQL.

**Masalah:** data hilang setiap server mati.

**Kegunaan:** database menyimpan data di disk, jadi data tetap ada setelah server dimatikan, dan bisa dipakai bersama oleh beberapa server.

| Istilah baru | Artinya |
| --- | --- |
| **database** | program khusus untuk menyimpan data dengan aman. Kita memakai **PostgreSQL** |
| **tabel**, **kolom**, **baris** | data disimpan seperti spreadsheet: tabel `events`, kolom `id`/`name`/..., satu baris per event |
| **SQL** | bahasa untuk bicara dengan database, misalnya `SELECT * FROM events` |
| **GORM** | library Go yang menerjemahkan struct menjadi SQL, jadi kita jarang menulis SQL sendiri |
| **migration** | file SQL bernomor yang membuat atau mengubah tabel. **goose** menjalankannya berurutan |
| **DSN** | alamat database dalam satu baris: user, password, host, port, nama database |

Penjelasan lengkap: [PostgreSQL: Pengantar](#postgresql--pengantar) dan [GORM: Koneksi](#gorm--koneksi).

## Langkah 3: siapkan database (Terminal 2)

PostgreSQL harus sudah terpasang dan berjalan di komputermu (port bawaan 5432).

**Yang harus kamu lakukan:** di **Terminal 2**, buat user `booking` (password `booking`) dan database `booking`. Perintah ini dijalankan sebagai **superuser** `postgres` (user admin bawaan PostgreSQL):

```bash
psql -U postgres -h localhost -c "CREATE USER booking WITH PASSWORD 'booking';"
```

**Hasil yang benar:**

```text
CREATE ROLE
```

```bash
psql -U postgres -h localhost -c "CREATE DATABASE booking OWNER booking;"
```

**Hasil yang benar:**

```text
CREATE DATABASE
```

Cek bahwa user baru bisa masuk ke database-nya:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT 1'
```

**Hasil yang benar:**

```text
 ?column? 
----------
        1
(1 row)
```

**Kalau hasilmu beda:**

- Kalau diminta `Password for user postgres:`, ketik password yang kamu buat saat memasang PostgreSQL.
- Kalau muncul `role "booking" already exists` atau `database "booking" already exists`, user atau database-nya sudah ada. Lanjut saja.
- Kalau muncul ini, PostgreSQL belum jalan. Nyalakan dulu (cara memasang dan menyalakan ada di [PostgreSQL: Pengantar](#postgresql--pengantar)):

```text
psql: error: connection to server at "localhost" (127.0.0.1), port 5432 failed: Connection refused
	Is the server running on that host and accepting TCP/IP connections?
```

## Langkah 3: pasang library

**Yang harus kamu lakukan:** di **Terminal 1**, di folder `booking`, pasang GORM, driver PostgreSQL untuk GORM, dan goose:

```bash
go get gorm.io/gorm@v1.31.2 gorm.io/driver/postgres@v1.6.3 github.com/pressly/goose/v3@v3.30.2
```

**Hasil yang benar:** sekitar 20 baris `go: added` dan `go: upgraded`. Tiga baris yang penting:

```text
go: added github.com/pressly/goose/v3 v3.30.2
go: added gorm.io/driver/postgres v1.6.3
go: added gorm.io/gorm v1.31.2
```

Baris seperti `go: upgraded go 1.25.0 => 1.26.0` juga normal: library baru butuh Go 1.26, jadi `go.mod` ikut dinaikkan.

## Langkah 3: migration pertama

**Yang harus kamu lakukan:**

1. Di **Terminal 1**, buat folder migration:

```bash
mkdir -p internal/migrations
```

2. Buat file baru `internal/migrations/00001_create_events.sql`, salin seluruh isinya, lalu simpan.

```sql
-- +goose Up
CREATE TABLE events (
    id        BIGSERIAL PRIMARY KEY,
    name      TEXT        NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    price     BIGINT      NOT NULL,
    quota     INTEGER     NOT NULL
);

-- +goose Down
DROP TABLE events;
```

**Kode yang mungkin asing:**

- `-- +goose Up`: perintah di bawahnya dijalankan saat migration dijalankan. `-- +goose Down` untuk membatalkannya. Di SQL, `--` adalah awal komentar, tapi goose membaca dua tanda ini.
- `CREATE TABLE events ( ... )`: membuat tabel `events` dengan lima kolom.
- `BIGSERIAL PRIMARY KEY`: id angka yang diisi otomatis 1, 2, 3, dan seterusnya. **Primary key** = penanda unik setiap baris.
- `TEXT`, `TIMESTAMPTZ`, `BIGINT`, `INTEGER`: teks, waktu beserta zona waktunya, angka besar, angka biasa.
- `NOT NULL`: kolom ini wajib diisi.
- `00001_`: nomor urut. goose menjalankan file dari nomor terkecil.

## Langkah 3: migrations.go

**Yang harus kamu lakukan:** buat file baru `internal/migrations/migrations.go`, salin seluruh isinya, lalu simpan.

```go
package migrations

import (
	"context"
	"database/sql"
	"embed"
	"log"

	"github.com/pressly/goose/v3"
	"github.com/pressly/goose/v3/lock"
)

//go:embed *.sql
var files embed.FS // semua file .sql di folder ini ikut masuk ke dalam program

// Up menjalankan migration yang belum pernah dijalankan, urut dari nomor terkecil.
// goose mencatat yang sudah jalan di tabel goose_db_version.
func Up(ctx context.Context, db *sql.DB) error {
	// kunci di PostgreSQL: kalau dua server start bersamaan, hanya satu yang migrate
	locker, err := lock.NewPostgresSessionLocker()
	if err != nil {
		return err
	}
	p, err := goose.NewProvider(goose.DialectPostgres, db, files, goose.WithSessionLocker(locker))
	if err != nil {
		return err
	}
	results, err := p.Up(ctx)
	for _, r := range results {
		log.Printf("migrate: %s", r) // contoh: OK up 00001_create_events.sql (5.1ms)
	}
	return err
}
```

**Kode yang mungkin asing:**

- `//go:embed *.sql` dan `embed.FS`: memasukkan semua file `.sql` di folder ini ke dalam program. Server tidak butuh folder migration saat dijalankan. Baris `//go:embed` harus menempel tepat di atas `var files`.
- `lock.NewPostgresSessionLocker()`: kunci migration. Kalau dua server start bersamaan, hanya satu yang menjalankan migration.
- `goose.NewProvider(...)`: menyiapkan goose untuk PostgreSQL, dengan file dari `files`.
- `results, err := p.Up(ctx)`: jalankan migration yang belum pernah jalan. `results` berisi satu hasil per file.
- `log.Printf("migrate: %s", r)`: tulis satu baris log per migration. `%s` diganti dengan teks dari `r`.

## Langkah 3: repository GORM

**Yang harus kamu lakukan:**

1. Hapus penyimpanan memori, karena diganti PostgreSQL:

```bash
rm internal/repository/memory.go
```

2. Buka `internal/repository/event.go`. Di setiap **Lokasi**, ganti baris merah dengan baris hijau (kalau hanya ada kotak **Sesudah**, tambahkan baris hijau di tempat itu), lalu simpan.

Di `internal/repository/event.go`: tambah 43 baris.

**Lokasi:** bagian `import` · sisipkan setelah baris 4

**Sesudah**

```go:add=3-5
import (
	"context"
	"errors"

	"gorm.io/gorm"

	"booking/internal/model"
```

**Lokasi:** struct `EventGorm` baru, fungsi `NewEventGorm` baru, method `EventGorm.List` baru, … · sisipkan setelah baris 16

**Sesudah**

```go:add=3-42
	Update(ctx context.Context, e *model.Event) error
}

// EventGorm menyimpan event di PostgreSQL lewat GORM
type EventGorm struct {
	db *gorm.DB
}

func NewEventGorm(db *gorm.DB) *EventGorm {
	return &EventGorm{db: db}
}

func (r *EventGorm) List(ctx context.Context) ([]model.Event, error) {
	var events []model.Event
	err := r.db.WithContext(ctx).Order("id").Find(&events).Error
	return events, err
}

func (r *EventGorm) Get(ctx context.Context, id int64) (model.Event, error) {
	var e model.Event
	err := r.db.WithContext(ctx).First(&e, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return e, model.ErrNotFound
	}
	return e, err
}

func (r *EventGorm) Create(ctx context.Context, e *model.Event) error {
	return r.db.WithContext(ctx).Create(e).Error
}

func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(&model.Event{ID: e.ID}).
		Select("name", "starts_at", "price", "quota").Updates(e)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

## Langkah 3: penjelasan repository GORM

**Kode yang mungkin asing:**

- `db *gorm.DB`: koneksi ke database, dibuat sekali di `main` lalu dipakai bersama.
- `r.db.WithContext(ctx)`: query ikut batal kalau request-nya dibatalkan.
- `Order("id").Find(&events)`: `SELECT * FROM events ORDER BY id`, hasilnya diisi ke `events`. `.Error` mengambil error-nya.
- `First(&e, id)`: cari satu baris dengan id itu. Kalau tidak ada, error-nya `gorm.ErrRecordNotFound`.
- `errors.Is(err, gorm.ErrRecordNotFound)`: kita ubah menjadi `model.ErrNotFound`, supaya service tidak perlu tahu soal GORM.
- `Create(e)`: `INSERT INTO events ...`. GORM mengisi `e.ID` dengan id dari database.
- `Model(&model.Event{ID: e.ID}).Select("name", ...).Updates(e)`: `UPDATE events SET name=..., ... WHERE id = ...`, hanya untuk empat kolom itu.
- `res.RowsAffected`: jumlah baris yang berubah. `0` artinya id-nya tidak ada.
- GORM menebak nama tabel dari nama struct: `Event` menjadi tabel `events`.

Penjelasan lengkap: [GORM: Query](#gorm--query) dan [GORM: Update & Delete](#gorm--update-delete).

## Langkah 3: main.go (1/2)

**Yang harus kamu lakukan:** buka `cmd/api/main.go`. Ganti bagian `import` seperti ini:

Di `cmd/api/main.go`: tambah 4 baris, ubah 2 baris.

**Lokasi:** bagian `import` · baris 4–9

**Sebelum**

```go:del=2,7
import (
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/handler"
	"booking/internal/model"
	"booking/internal/repository"
	"booking/internal/service"
```

**Sesudah**

```go:add=2-4,7-8,11
import (
	"context"
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"booking/internal/handler"
	"booking/internal/migrations"
	"booking/internal/repository"
	"booking/internal/service"
```

`time` dan `model` tidak dipakai lagi (event contoh dihapus), jadi import-nya juga dihapus. Go menolak program yang meng-import package tanpa memakainya.

## Langkah 3: main.go (2/2)

Lalu di fungsi `main`, ganti pembuatan `repo` dengan kode yang membuka database, lalu simpan:

Di `cmd/api/main.go`: tambah 15 baris, ubah 4 baris.

**Lokasi:** fungsi `main` · baris 15–19

**Sebelum**

```go:del=2-4,6
func main() {
	repo := repository.NewMemory([]model.Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	})
	events := handler.NewEventHandler(service.NewEventService(repo))

	handler.JSONFieldNames()
```

**Sesudah**

```go:add=2-7,9-21
func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(20) // paling banyak 20 koneksi ke PostgreSQL sekaligus
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	events := handler.NewEventHandler(service.NewEventService(repository.NewEventGorm(db)))

	handler.JSONFieldNames()
```

**Kode yang mungkin asing:**

- `os.Getenv("DATABASE_URL")`: baca environment variable. Kalau kosong (`""`), pakai alamat bawaan `localhost:5432`.
- `gorm.Open(postgres.Open(dsn), &gorm.Config{...})`: buka koneksi ke PostgreSQL.
- `TranslateError: true`: error PostgreSQL diterjemahkan menjadi error GORM yang bisa dicek dengan `errors.Is`. Penting mulai langkah 10.
- `log.Fatalf(...)`: tulis pesan, lalu hentikan program. Kita memakainya saat server memang tidak bisa jalan.
- `db.DB()`: `*sql.DB` di balik GORM, yaitu kumpulan koneksi (pool). goose memakainya juga.
- `SetMaxOpenConns(20)`: paling banyak 20 koneksi ke PostgreSQL sekaligus.
- `context.Background()`: context kosong, untuk pekerjaan yang bukan bagian dari request.

## Langkah 3: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, di folder `booking`:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada tulisan apa pun. Lalu jalankan server:

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris pertama berasal dari goose, lalu tulisan Gin seperti di langkah 2:

```text
2026/12/30 14:13:22 migrate: OK    up 00001_create_events.sql (11.04ms)
```

```text
[GIN-debug] Listening and serving HTTP on :8080
```

`OK up 00001_create_events.sql` artinya tabel `events` sudah dibuat.

**Kalau hasilmu beda:** kalau PostgreSQL tidak jalan, server berhenti dengan pesan ini:

```text
2026/12/30 14:13:25 /home/kamu/booking/cmd/api/main.go:23
[error] failed to initialize database, got error failed to connect to `user=booking database=booking`: 127.0.0.1:5432 (localhost): dial error: dial tcp 127.0.0.1:5432: connect: connection refused
2026/12/30 14:13:25 open database: failed to connect to `user=booking database=booking`: 127.0.0.1:5432 (localhost): dial error: dial tcp 127.0.0.1:5432: connect: connection refused
exit status 1
```

`connection refused` di port `5432` artinya tidak ada PostgreSQL di sana. Nyalakan PostgreSQL, lalu ulangi.

## Langkah 3: coba dari Terminal 2

Database-nya masih kosong:

```bash
curl localhost:8080/events
```

```text
[]
```

Buat dua event:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}
```

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}'
```

```text
{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}
```

Sekarang restart server: **Terminal 1**, Ctrl+C, lalu `go run ./cmd/api` lagi. Kali ini tidak ada baris `migrate`, karena migration 00001 sudah pernah jalan. Lalu di Terminal 2:

```bash
curl localhost:8080/events
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}]
```

Data selamat setelah restart. Jam `+07:00` muncul karena waktu disimpan beserta zona waktunya.

## Langkah 3: lihat isi database (Terminal 2)

Kita intip langsung ke PostgreSQL dengan `psql`. Daftar tabel (`\dt`):

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c '\dt'
```

**Hasil yang benar:**

```text
              List of relations
 Schema |       Name       | Type  |  Owner  
--------+------------------+-------+---------
 public | events           | table | booking
 public | goose_db_version | table | booking
(2 rows)
```

`goose_db_version` adalah catatan milik goose:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT version_id, is_applied FROM goose_db_version ORDER BY id'
```

```text
 version_id | is_applied 
------------+------------
          0 | t
          1 | t
(2 rows)
```

Baris `0` dibuat goose saat tabelnya dibuat, baris `1` adalah `00001_create_events.sql`. Saat server start, goose hanya menjalankan file yang nomornya belum ada di sini. Karena itu migration **tidak pernah diubah** setelah dijalankan: perubahan selalu ditulis di file baru dengan nomor berikutnya.

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT * FROM events'
```

```text
 id |      name      |       starts_at        | price  | quota 
----+----------------+------------------------+--------+-------
  1 | Konser Senja   | 2027-03-01 19:00:00+07 | 150000 |   100
  2 | Stand Up Malam | 2027-03-08 20:00:00+07 |  75000 |    50
(2 rows)
```

## Langkah 3: tapi masih ada kekurangan

Alamat database dan port `:8080` masih ditulis di kode.

**Coba sendiri:** selagi server di Terminal 1 masih jalan, di **Terminal 2** masuk ke folder `booking` (`cd` ke folder itu), lalu jalankan server kedua. `echo "exit code: $?"` menampilkan **exit code**: angka yang dikembalikan program saat selesai (0 = berhasil, selain 0 = gagal).

```bash
go run ./cmd/api; echo "exit code: $?"
```

**Hasil yang benar** (baris terakhirnya):

```text
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
exit code: 0
```

Server kedua gagal karena port 8080 sudah dipakai, tapi exit code-nya **0**, kode untuk "berhasil". Penyebabnya: error dari `r.Run(":8080")` tidak pernah dicek. Skrip deploy akan mengira server sudah jalan.

Di langkah 4 kita pindahkan pengaturan ke file config, memeriksanya saat start, dan mengecek error `r.Run`.

**Sekarang API kita bisa** menyimpan event di PostgreSQL, dan tabelnya dibuat otomatis oleh migration.

## Langkah 4: config dengan Viper

Di langkah ini kamu akan membaca alamat server dan database dari `config.yaml`, yang bisa ditimpa dengan environment variable.

**Masalah:** pengaturan ditulis di kode, dan server yang gagal start tidak memberi tanda.

**Kegunaan:** satu kode bisa dijalankan di laptop, di server test, dan di production, hanya dengan pengaturan yang berbeda.

| Istilah baru | Artinya |
| --- | --- |
| **config** | pengaturan program (port, alamat database) yang disimpan di luar kode |
| **YAML** | format file config: `kunci: nilai`, dan isi yang menjorok ke dalam adalah bagian dari kunci di atasnya |
| **environment variable** (env) | pengaturan dari terminal, misalnya `APP_SERVER_ADDR=:9090 go run ./cmd/api` |
| **Viper** | library Go untuk membaca config dari file dan env |

Penjelasan lengkap: [Viper: Pengantar](#viper--pengantar) dan [Viper: Env](#viper--env).

## Langkah 4: pasang Viper dan buat config.yaml

**Yang harus kamu lakukan:**

1. Matikan server lama (Terminal 1, Ctrl+C).
2. Di **Terminal 1**, di folder `booking`, pasang Viper:

```bash
go get github.com/spf13/viper@v1.21.0
```

**Hasil yang benar:** beberapa baris `go: added`, termasuk:

```text
go: added github.com/spf13/viper v1.21.0
```

3. Buat file baru `config.yaml` di folder `booking` (sejajar dengan `go.mod`, **bukan** di `cmd/api`), salin isinya, lalu simpan.

```yaml
server:
  addr: ":8080"
database:
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # paling banyak 20 koneksi ke PostgreSQL sekaligus
```

**Kode yang mungkin asing:**

- `server:` lalu `addr: ":8080"` yang menjorok dua spasi: kunci lengkapnya `server.addr`. Di YAML, jumlah spasi penting; jangan pakai Tab.
- `# ...`: komentar di YAML.
- Nilai di file ini hanya cadangan untuk komputer sendiri. Di server, nilainya ditimpa env.

## Langkah 4: config.go (1/2)

**Yang harus kamu lakukan:**

1. Buat folder config:

```bash
mkdir -p internal/config
```

2. Buat file baru `internal/config/config.go`, salin seluruh isinya, lalu simpan.

```go
package config

import (
	"errors"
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
}

type DatabaseConfig struct {
	DSN          string `mapstructure:"dsn"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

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
	if err := cfg.Validate(); err != nil {
		return nil, fmt.Errorf("invalid config:\n%w", err) // server tidak jalan dengan config yang salah
	}
	return &cfg, nil
}

// Validate memeriksa setiap nilai. Semua kesalahan dikumpulkan dulu,
// supaya bisa diperbaiki sekaligus, bukan satu per satu.
func (c *Config) Validate() error {
	var errs []error
	check := func(ok bool, format string, args ...any) {
		if !ok {
			errs = append(errs, fmt.Errorf(format, args...))
		}
	}
	check(c.Server.Addr != "", "server.addr is required")
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```

## Langkah 4: config.go (2/2)

**Kode yang mungkin asing:**

- `` `mapstructure:"server"` ``: tag untuk Viper. Kunci `server` di YAML diisi ke field `Server`.
- `viper.New()` dan `v.SetConfigFile(path)`: buat pembaca config, dan tentukan file-nya.
- `v.SetEnvPrefix("APP")` + `v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))` + `v.AutomaticEnv()`: env `APP_SERVER_ADDR` menimpa `server.addr`, `APP_DATABASE_DSN` menimpa `database.dsn`.
- `v.ReadInConfig()`: baca file-nya. `v.Unmarshal(&cfg)`: salin isinya ke struct `cfg`.
- `fmt.Errorf("read config: %w", err)`: membuat error baru yang membungkus error lama. `%w` menyimpan error aslinya, jadi `errors.Is` tetap bisa mengenalinya.
- `check := func(ok bool, format string, args ...any) { ... }`: fungsi kecil di dalam fungsi. `args ...any` artinya boleh diberi berapa pun nilai tambahan, dengan tipe apa pun.
- `errors.Join(errs...)`: menggabungkan semua kesalahan menjadi satu error, satu kesalahan per baris. Hasilnya `nil` kalau daftarnya kosong.
- `(*Config, error)`: `Load` mengembalikan pointer ke config dan error.

## Langkah 4: main.go (1/2)

**Yang harus kamu lakukan:** buka `cmd/api/main.go`. Di bagian `import`, hapus `"os"` dan tambahkan `"booking/internal/config"`:

Di `cmd/api/main.go`: tambah 1 baris, hapus 1 baris.

**Lokasi:** bagian `import` · baris 6

**Sebelum**

```go:del=3
	"context"
	"log"
	"os"

	"github.com/gin-gonic/gin"
```

**Sesudah**

```go
	"context"
	"log"

	"github.com/gin-gonic/gin"
```

**Lokasi:** bagian `import` · sisipkan setelah baris 11

**Sesudah**

```go:add=3
	"gorm.io/gorm"

	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/migrations"
```

## Langkah 4: main.go (2/2)

Lalu di fungsi `main`, ganti tiga tempat ini, lalu simpan:

Di `cmd/api/main.go`: tambah 2 baris, ubah 6 baris.

**Lokasi:** fungsi `main` · baris 19–23

**Sebelum**

```go:del=2-4,6
func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
```

**Sesudah**

```go:add=2-4,6
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
```

**Lokasi:** fungsi `main` · baris 33

**Sebelum**

```go:del=3
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(20) // paling banyak 20 koneksi ke PostgreSQL sekaligus
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
```

**Sesudah**

```go:add=3
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
```

**Lokasi:** fungsi `main` · baris 43

**Sebelum**

```go:del=3
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
```

**Sesudah**

```go:add=3-5
	r := gin.Default()
	events.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // contoh: port sudah dipakai program lain
	}
}
```

**Kode yang mungkin asing:**

- `cfg, err := config.Load("config.yaml")`: baca config. Nama file-nya relatif terhadap folder tempat kamu menjalankan `go run`.
- `cfg.Database.DSN`: nilai `database.dsn` dari YAML (atau dari env `APP_DATABASE_DSN`).
- `if err := r.Run(cfg.Server.Addr); err != nil { log.Fatalf(...) }`: sekarang error dari `r.Run` dicek. Kalau port sudah dipakai, program keluar dengan exit code 1.

## Langkah 4: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, di folder `booking`:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada tulisan apa pun.

```bash
go run ./cmd/api
```

**Hasil yang benar:** tulisan Gin yang sama dengan langkah 3, diakhiri:

```text
[GIN-debug] Listening and serving HTTP on :8080
```

Tidak ada baris `migrate`, karena belum ada migration baru. Cek dari **Terminal 2** bahwa data langkah 3 masih ada:

```bash
curl localhost:8080/events
```

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}]
```

**Kalau hasilmu beda:** kalau server berhenti dengan

```text
2026/12/30 14:14:08 config: read config: open config.yaml: no such file or directory
exit status 1
```

`config.yaml` tidak ditemukan. Ada dua penyebab: kamu menjalankan `go run` dari folder lain (misalnya dari `cmd/api`), atau `config.yaml` tersimpan di folder yang salah. Kembali ke folder `booking` dan pastikan `ls` menampilkan `config.yaml`.

## Langkah 4: coba config yang salah

**Coba sendiri:** selagi server di Terminal 1 jalan, jalankan server kedua dari **Terminal 2** (di folder `booking`):

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris terakhirnya):

```text
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
2026/12/30 14:14:08 listen: listen tcp :8080: bind: address already in use
exit status 1
```

Sekarang errornya dicek: `log.Fatalf` menulis `listen: ...`, dan `exit status 1` artinya program keluar dengan exit code 1 (gagal).

**Coba sendiri, lalu kembalikan:** matikan server di Terminal 1 (Ctrl+C). Di `config.yaml`, ubah `addr: ":8080"` menjadi `addr: ""`, simpan, lalu jalankan dengan env yang juga salah:

```bash
APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

**Hasil yang benar:**

```text
2026/12/30 14:14:10 config: invalid config:
server.addr is required
database.max_open_conns must be at least 1 (got 0)
exit status 1
```

Kedua kesalahan muncul bersamaan, dan server menolak jalan. **Kembalikan** `addr: ":8080"` di `config.yaml` dan simpan.

## Langkah 4: port dari env

**Coba sendiri:** di **Terminal 1**, jalankan server di port 9090 tanpa mengubah file:

```bash
APP_SERVER_ADDR=:9090 go run ./cmd/api
```

**Hasil yang benar** (baris terakhirnya):

```text
[GIN-debug] Listening and serving HTTP on :9090
```

Di **Terminal 2**, port 9090 menjawab, port 8080 tidak:

```bash
curl localhost:9090/events/1
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}
```

```bash
curl localhost:8080/events/1
```

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

Env hanya berlaku untuk perintah itu saja. Matikan server (Ctrl+C), lalu jalankan lagi dengan biasa: `go run ./cmd/api`. Server kembali di port 8080.

## Langkah 4: tapi masih ada kekurangan

API kita sudah rapi, tapi belum bisa dipakai untuk tujuan utamanya. Coba memesan tiket dari **Terminal 2**:

```bash
curl -i -X POST localhost:8080/events/1/bookings
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Wed, 30 Dec 2026 07:14:08 GMT
Content-Length: 18

404 page not found
```

`404 page not found` (teks biasa, bukan JSON kita) adalah jawaban bawaan Gin kalau route-nya tidak ada. Di langkah 5 kita membuat booking pertama.

**Sekarang API kita bisa** membaca pengaturan dari `config.yaml` dan env, dan menolak jalan kalau config-nya salah.

## Langkah 5: booking pertama

Di langkah ini kamu akan membuat `POST /events/:id/bookings`: memesan beberapa tiket untuk satu event.

**Masalah:** event sudah ada, tapi belum ada yang bisa memesan.

**Kegunaan:** inilah inti sistem booking. Kita mulai dengan cara yang paling mudah dipikirkan: baca sisa tiket, cek, lalu simpan.

| Istilah baru | Artinya |
| --- | --- |
| **booking** | satu pesanan: untuk event mana, berapa tiket |
| **sold** | kolom baru di event: jumlah tiket yang sudah terjual |
| **foreign key** | kolom yang harus menunjuk baris yang benar-benar ada di tabel lain |
| **409 Conflict** | status HTTP: request-nya benar, tapi bertabrakan dengan keadaan data saat ini (tiket habis) |

File yang dibuat dan diubah di langkah ini:

| File | Apa yang dilakukan |
| --- | --- |
| `internal/migrations/00002_create_bookings.sql` | baru |
| `internal/model/booking.go` | baru |
| `internal/repository/booking.go` | baru |
| `internal/service/booking.go` | baru |
| `internal/handler/booking.go` | baru |
| `internal/model/event.go` | diubah: field `Sold` |
| `internal/repository/event.go` | diubah: method `SetSold` |
| `internal/handler/response.go` | diubah: error `ErrSoldOut` |
| `cmd/api/main.go` | diubah: merakit booking |

## Langkah 5: migration 00002

**Yang harus kamu lakukan:** buat file baru `internal/migrations/00002_create_bookings.sql`, salin seluruh isinya, lalu simpan.

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0;

CREATE TABLE bookings (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT      NOT NULL REFERENCES events (id),
    quantity   INTEGER     NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE bookings;
ALTER TABLE events DROP COLUMN sold;
```

**Kode yang mungkin asing:**

- `ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0`: menambah kolom `sold` ke tabel yang sudah ada. Event lama otomatis mendapat `sold` = 0.
- `REFERENCES events (id)`: **foreign key**. Booking hanya bisa menunjuk event yang benar-benar ada.
- `DEFAULT now()`: kalau tidak diisi, `created_at` diisi waktu saat ini.
- `-- +goose Down` membatalkan dengan urutan terbalik: hapus tabel dulu, baru kolomnya.

Ingat: migration 00001 **tidak diubah**. Perubahan tabel selalu ditulis di file baru.

## Langkah 5: model

**Yang harus kamu lakukan:**

1. Buat file baru `internal/model/booking.go`, salin seluruh isinya, lalu simpan.

```go
package model

import (
	"errors"
	"time"
)

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"` // jumlah tiket di pesanan ini
	CreatedAt time.Time `json:"created_at"`
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
}

var ErrSoldOut = errors.New("not enough tickets left")
```

2. Buka `internal/model/event.go`. Tambahkan baris hijau di struct `Event`, lalu simpan:

Di `internal/model/event.go`: tambah 1 baris.

**Lokasi:** struct `Event` · sisipkan setelah baris 14

**Sesudah**

```go:add=3
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
	Sold     int       `json:"sold"`  // jumlah tiket yang sudah dipesan
}
```

**Kode yang mungkin asing:**

- `` binding:"required,gt=0,lte=10" ``: jumlah tiket wajib diisi, lebih dari 0, paling banyak 10 per pesanan.
- `ErrSoldOut`: error baru untuk "tiket tidak cukup". Handler nanti mengubahnya menjadi 409.
- `Sold int` dengan tag `json:"sold"`: GORM mengisinya dari kolom `sold`, dan JSON event sekarang menampilkan `"sold"`.

## Langkah 5: repository (1/2)

**Yang harus kamu lakukan:** buat file baru `internal/repository/booking.go`, salin seluruh isinya, lalu simpan.

```go
package repository

import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	Create(ctx context.Context, b *model.Booking) error
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Create(ctx context.Context, b *model.Booking) error {
	return r.db.WithContext(ctx).Create(b).Error
}
```

**Kode yang mungkin asing:**

- Polanya sama dengan `EventGorm` di langkah 3: interface `BookingRepository`, struct `BookingGorm` yang memegang `*gorm.DB`, dan constructor `NewBookingGorm`.
- `r.db.WithContext(ctx).Create(b).Error`: `INSERT INTO bookings ...`. GORM mengisi `b.ID` dan `b.CreatedAt`. Tabelnya `bookings`, ditebak dari nama struct `Booking`.

## Langkah 5: repository (2/2)

**Yang harus kamu lakukan:** buka `internal/repository/event.go`. Di setiap **Lokasi**, tambahkan baris hijau, lalu simpan.

Di `internal/repository/event.go`: tambah 6 baris.

**Lokasi:** interface `EventRepository` · sisipkan setelah baris 18

**Sesudah**

```go:add=3
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
	SetSold(ctx context.Context, id int64, sold int) error
}
```

**Lokasi:** method `EventGorm.SetSold` baru · sisipkan setelah baris 59

**Sesudah**

```go:add=3-7
	return nil
}

// SetSold menulis jumlah tiket terjual yang baru
func (r *EventGorm) SetSold(ctx context.Context, id int64, sold int) error {
	return r.db.WithContext(ctx).Model(&model.Event{ID: id}).Update("sold", sold).Error
}
```

**Kode yang mungkin asing:**

- `SetSold` ditambahkan dua kali: di interface `EventRepository` (daftar kemampuan) dan sebagai method `EventGorm` (isinya). Kalau hanya salah satu, program tidak bisa di-compile.
- `Model(&model.Event{ID: id}).Update("sold", sold)`: `UPDATE events SET sold = ... WHERE id = ...`, hanya satu kolom.

## Langkah 5: service Book

**Yang harus kamu lakukan:** buat file baru `internal/service/booking.go`, salin seluruh isinya, lalu simpan.

```go
package service

import (
	"context"

	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: aturan memesan tiket
type BookingService struct {
	events   repository.EventRepository
	bookings repository.BookingRepository
}

func NewBookingService(events repository.EventRepository, bookings repository.BookingRepository) *BookingService {
	return &BookingService{events: events, bookings: bookings}
}

// Book: versi paling sederhana. Baca sisa tiket, cek, lalu simpan.
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	// 1. baca event: berapa kuota dan berapa yang sudah terjual
	e, err := s.events.Get(ctx, eventID)
	if err != nil {
		return model.Booking{}, err
	}
	// 2. cek: masih cukup?
	if e.Sold+in.Quantity > e.Quota {
		return model.Booking{}, model.ErrSoldOut
	}
	// 3. simpan booking
	b := model.Booking{EventID: eventID, Quantity: in.Quantity}
	if err := s.bookings.Create(ctx, &b); err != nil {
		return model.Booking{}, err
	}
	// 4. tulis jumlah terjual yang baru
	if err := s.events.SetSold(ctx, eventID, e.Sold+in.Quantity); err != nil {
		return model.Booking{}, err
	}
	return b, nil
}
```

Empat langkah yang masuk akal:

| No | Langkah | Perintah ke database |
| --- | --- | --- |
| 1 | baca event | `SELECT * FROM events WHERE id = 3` |
| 2 | cek sisa tiket di Go | (tidak ada, dihitung di Go) |
| 3 | simpan booking | `INSERT INTO bookings ...` |
| 4 | tulis `sold` yang baru | `UPDATE events SET sold = 8 WHERE id = 3` |

**Kode yang mungkin asing:**

- `BookingService` memegang **dua** repository: event (untuk membaca dan menulis `sold`) dan booking (untuk menyimpan pesanan).
- `return model.Booking{}, err`: kalau gagal, kembalikan booking kosong beserta error-nya, lalu berhenti. Pola "cek `err`, lalu return" ini muncul di hampir setiap fungsi.
- `e.Sold+in.Quantity > e.Quota`: tiket terjual ditambah pesanan ini melebihi kuota, berarti tidak cukup.

## Langkah 5: handler

**Yang harus kamu lakukan:**

1. Buat file baru `internal/handler/booking.go`, salin seluruh isinya, lalu simpan.

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type BookingHandler struct {
	svc *service.BookingService
}

func NewBookingHandler(svc *service.BookingService) *BookingHandler {
	return &BookingHandler{svc: svc}
}

func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
}

func (h *BookingHandler) book(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	var in model.BookingInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	b, err := h.svc.Book(c.Request.Context(), eventID, in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, b)
}
```

2. Buka `internal/handler/response.go`. Di fungsi `fail`, tambahkan baris hijau, lalu simpan:

Di `internal/handler/response.go`: tambah 2 baris.

**Lokasi:** fungsi `fail` · sisipkan setelah baris 56

**Sesudah**

```go:add=3-4
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
	default:
		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
```

**Kode yang mungkin asing:**

- `r.POST("/events/:id/bookings", h.book)`: `:id` di sini adalah id **event**. `parseID` membacanya, sama seperti di handler event.
- `c.JSON(http.StatusCreated, b)`: jawab 201 dengan booking yang baru dibuat.
- `case errors.Is(err, model.ErrSoldOut)`: error tiket habis dijawab `409` dengan code `sold_out`.

## Langkah 5: main.go

**Yang harus kamu lakukan:** buka `cmd/api/main.go`. Di fungsi `main`, ganti baris merah dengan baris hijau, lalu simpan:

Di `cmd/api/main.go`: tambah 3 baris, ubah 1 baris.

**Lokasi:** fungsi `main` · baris 38–42

**Sebelum**

```go:del=3
	}

	events := handler.NewEventHandler(service.NewEventService(repository.NewEventGorm(db)))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // contoh: port sudah dipakai program lain
```

**Sesudah**

```go:add=3-5,10
	}

	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(eventRepo, repository.NewBookingGorm(db)))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	bookings.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // contoh: port sudah dipakai program lain
```

**Kode yang mungkin asing:**

- `eventRepo := repository.NewEventGorm(db)`: repository event sekarang disimpan di variabel, karena dipakai oleh **dua** service.
- `bookings.Register(r)`: daftarkan route booking ke router yang sama.

## Langkah 5: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, matikan server lama (Ctrl+C), lalu dari folder `booking`:

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris pertama dari goose, lalu tulisan Gin dengan route baru:

```text
2026/12/30 14:14:48 migrate: OK    up 00002_create_bookings.sql (12.32ms)
```

```text
[GIN-debug] POST   /events/:id/bookings      --> booking/internal/handler.(*BookingHandler).book-fm (3 handlers)
```

```text
[GIN-debug] Listening and serving HTTP on :8080
```

Migration 00002 jalan sendiri saat start. Kamu tidak perlu menjalankan SQL apa pun.

## Langkah 5: coba dari Terminal 2 (1/2)

Buat event "Promo Kilat" dengan kuota 10:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Promo Kilat","starts_at":"2027-04-10T19:00:00+07:00","price":50000,"quota":10}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Promo Kilat","starts_at":"2027-04-10T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

Event ini mendapat `"id":3`. Semua perintah berikutnya memakai angka 3 di URL. Kalau id-mu berbeda (misalnya karena kamu membuat event tambahan), ganti angka 3 dengan id-mu.

Pesan 8 tiket:

```bash
curl -i -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":8}'
```

**Hasil yang benar:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:14:48 GMT
Content-Length: 85

{"id":1,"event_id":3,"quantity":8,"created_at":"2026-12-30T14:14:48.893730173+07:00"}
```

Pesan 3 lagi. Sisanya hanya 2, jadi harus ditolak:

```bash
curl -i -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":3}'
```

**Hasil yang benar:**

```text
HTTP/1.1 409 Conflict
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:14:48 GMT
Content-Length: 65

{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

**Kalau hasilmu beda:** kalau jawabannya `404 page not found`, server-mu masih menjalankan kode langkah 4. Ctrl+C di Terminal 1, lalu `go run ./cmd/api` lagi.

## Langkah 5: coba dari Terminal 2 (2/2)

Pesan 2 (pas sisa), lalu 1 (sudah habis):

```bash
curl -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":2}'
```

```text
{"id":2,"event_id":3,"quantity":2,"created_at":"2026-12-30T14:14:48.936007087+07:00"}
```

```bash
curl -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

```bash
curl localhost:8080/events/3
```

```text
{"id":3,"name":"Promo Kilat","starts_at":"2027-04-10T19:00:00+07:00","price":50000,"quota":10,"sold":10}
```

`"sold":10`: 8 + 2 = 10, sama dengan kuota. Lalu input yang salah, di event 2:

```bash
curl -X POST localhost:8080/events/2/bookings -H 'Content-Type: application/json' -d '{"quantity":0}'
```

```text
{"error":{"code":"validation_failed","fields":{"quantity":"required"},"message":"input is not valid"}}
```

```bash
curl -X POST localhost:8080/events/2/bookings -H 'Content-Type: application/json' -d '{"quantity":49}'
```

```text
{"error":{"code":"validation_failed","fields":{"quantity":"lte=10"},"message":"input is not valid"}}
```

```bash
curl -X POST localhost:8080/events/9/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

| Request | Status | Kenapa |
| --- | --- | --- |
| 8, lalu 2 tiket | 201 | masih cukup |
| 3, lalu 1 tiket | 409 | sisa tidak cukup |
| `{"quantity":0}` | 400 | untuk validator, 0 sama dengan "tidak diisi", jadi `required` |
| `{"quantity":49}` | 400 | lebih dari 10 |
| event 9 | 404 | event tidak ada |

## Langkah 5: tapi masih ada kekurangan

Di dunia nyata, pembeli tidak datang satu per satu.

**Coba sendiri** di **Terminal 2**. Buat event "Flash Sale" berkuota 10 (id-nya 4):

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Flash Sale","starts_at":"2027-05-01T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":4,"name":"Flash Sale","starts_at":"2027-05-01T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

Lalu kirim **100 request bersamaan**, masing-masing memesan 1 tiket. Salin keempat baris sekaligus:

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

**Hasil yang benar:**

```text
    100 201
```

- `for i in $(seq 100)`: ulangi 100 kali. `&` di akhir curl menjalankannya di belakang, jadi seratus curl berjalan sekaligus. `wait` menunggu semuanya selesai.
- `-s -o /dev/null -w '%{http_code}\n'`: jangan tampilkan body, cukup kode statusnya. `sort | uniq -c` menghitung berapa kali setiap kode muncul.

**Seratus request mendapat `201`.** Cek database:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT count(*) AS bookings, sum(quantity) AS tickets FROM bookings WHERE event_id = 4'
```

```text
 bookings | tickets 
----------+---------
      100 |     100
(1 row)
```

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT quota, sold FROM events WHERE id = 4'
```

```text
 quota | sold 
-------+------
    10 |    3
(1 row)
```

Ada 100 booking untuk event yang hanya punya 10 kursi, dan `sold` hanya `3`. Angka `sold`-mu mungkin berbeda (2, 5, 11, ...), karena tergantung urutan request. Yang pasti: jauh dari benar. Ini disebut **race condition**. Kalau ini konser sungguhan, 90 orang datang tanpa kursi.

## Langkah 5: kenapa bisa terjadi?

```anim
{
  "title": "Dua request membaca sisa tiket yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "PostgreSQL", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ra", "label": "baca: sold 9"},
    {"from": "b", "to": "db", "id": "rb", "label": "baca: sold 9"},
    {"from": "a", "to": "db", "id": "wa", "label": "booking + sold = 10"},
    {"from": "b", "to": "db", "id": "wb", "label": "booking + sold = 10"},
    {"from": "db", "to": "db", "id": "res", "label": "2 booking, sold 10"}
  ],
  "steps": [
    {"nodes": ["a", "b"], "text": "Gin menjalankan setiap request di goroutine sendiri, jadi A dan B berjalan bersamaan."},
    {"nodes": ["a", "db"], "edges": ["ra"], "token": {"edge": "ra", "label": "A"}, "text": "A membaca event: kuota 10, terjual 9. Masih ada 1, jadi lolos pengecekan."},
    {"nodes": ["b", "db"], "edges": ["rb"], "token": {"edge": "rb", "label": "B"}, "text": "B membaca event sebelum A sempat menulis: juga terjual 9, juga lolos."},
    {"nodes": ["a", "db"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "A menyimpan booking dan menulis sold = 9 + 1 = 10."},
    {"nodes": ["b", "db"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "B juga menyimpan booking dan menulis sold = 10, menimpa tulisan A."},
    {"nodes": ["db"], "edges": ["res"], "text": "Hasilnya 2 booking untuk 1 kursi terakhir, dan sold hanya naik 1. Dengan 100 request, celah ini terjadi berkali-kali."}
  ]
}
```

Masalahnya ada di **celah antara membaca dan menulis**. Selama celah itu, request lain bisa membaca angka yang sama. **Goroutine** adalah fungsi yang berjalan bersamaan dengan fungsi lain; Gin membuat satu goroutine untuk setiap request.

## Langkah 5: celahnya di garis waktu

Animasi tadi sebagai tabel. Setiap baris adalah satu saat, dari atas ke bawah:

| Saat | Request A | Request B | `sold` di tabel |
| --- | --- | --- | --- |
| 1 | baca event: `sold` 9 | | 9 |
| 2 | | baca event: `sold` 9 | 9 |
| 3 | cek: 9 + 1 ≤ 10, lolos | cek: 9 + 1 ≤ 10, lolos | 9 |
| 4 | `INSERT` booking | `INSERT` booking | 9 |
| 5 | `UPDATE ... sold = 10` | | 10 |
| 6 | | `UPDATE ... sold = 10` | 10 |

Di saat 6, B menulis angka yang ia hitung dari bacaan di saat 2. Tulisan A di saat 5 tertimpa. Itulah kenapa 100 booking hanya membuat `sold` naik sedikit: hampir semua tulisan saling menimpa.

Di langkah 6 kita menutup celah itu dengan **transaksi** dan **kunci baris**.

**Sekarang API kita bisa** menerima pesanan tiket, asalkan pembelinya datang satu per satu.

## Langkah 6: transaksi dan SELECT ... FOR UPDATE

Di langkah ini kamu akan membuat baca, cek, dan tulis menjadi satu kesatuan yang tidak bisa diselip request lain.

**Masalah:** 100 request bersamaan mendapat 100 booking untuk 10 kursi.

**Kegunaan:** dua alat dari PostgreSQL:

- **Transaksi** (`BEGIN ... COMMIT`): beberapa perintah dianggap satu. Kalau ada yang gagal, semuanya dibatalkan (**ROLLBACK**).
- **`SELECT ... FOR UPDATE`**: membaca baris sambil **menguncinya**. Transaksi lain yang ingin mengunci baris yang sama harus menunggu sampai kita COMMIT atau ROLLBACK.

File yang diubah: `internal/repository/booking.go`, `internal/repository/event.go`, `internal/service/booking.go`, `cmd/api/main.go`. Tidak ada file baru.

Penjelasan lengkap: [PostgreSQL: Transaction & Lock](#postgresql--transaction-lock) dan [GORM: Transaction](#gorm--transaction).

## Langkah 6: apa itu transaksi

Tiga perintah yang mengatur transaksi:

| Perintah | Artinya |
| --- | --- |
| `BEGIN` | mulai transaksi; perintah sesudahnya belum terlihat oleh orang lain |
| `COMMIT` | simpan semuanya sekaligus; sekarang terlihat oleh semua orang |
| `ROLLBACK` | batalkan semuanya, seolah-olah tidak pernah terjadi |

Contoh untuk booking: `INSERT` booking berhasil, tapi `UPDATE` sold gagal. Tanpa transaksi, booking-nya tetap tersimpan, dan `sold` tidak naik. Dengan transaksi, keduanya dibatalkan bersama. Tidak ada keadaan setengah jadi.

Transaksi saja belum cukup untuk race condition: dua transaksi tetap bisa membaca `sold` 9 bersamaan. Karena itu kita juga butuh **kunci**.

## Langkah 6: idenya, antrean di baris event

```anim
{
  "title": "FOR UPDATE membuat request kedua menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "baris event", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "la", "label": "FOR UPDATE: dapat"},
    {"from": "b", "to": "db", "id": "lb", "label": "FOR UPDATE: tunggu"},
    {"from": "a", "to": "db", "id": "ca", "label": "sold = 10, COMMIT"},
    {"from": "db", "to": "b", "id": "gb", "label": "baca: sold 10", "dashed": true},
    {"from": "b", "to": "b", "id": "no", "label": "409 sold_out"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["la"], "token": {"edge": "la", "label": "A"}, "text": "A membuka transaksi dan mengunci baris event dengan FOR UPDATE. Terbaca: terjual 9."},
    {"nodes": ["b", "db"], "edges": ["lb"], "token": {"edge": "lb", "label": "B"}, "text": "B ingin mengunci baris yang sama. PostgreSQL menyuruhnya menunggu."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A menyimpan booking, menulis sold = 10, lalu COMMIT. Kuncinya dilepas."},
    {"nodes": ["db", "b"], "edges": ["gb"], "token": {"edge": "gb", "label": "10"}, "text": "Baru sekarang B mendapat kunci, dan membaca angka terbaru: terjual 10."},
    {"nodes": ["b"], "edges": ["no"], "text": "Tidak ada sisa, jadi B ROLLBACK dan client-nya menerima 409 sold_out."}
  ]
}
```

Seperti antrean satu kasir: siapa pun yang memegang baris event, yang lain menunggu di belakangnya. Celah antara membaca dan menulis sekarang tertutup.

## Langkah 6: Book di repository

Karena transaksi adalah urusan database, `Book` pindah ke repository.

**Yang harus kamu lakukan:** buka `internal/repository/booking.go`. Di setiap **Lokasi**, ganti baris merah dengan baris hijau (kotak **Sesudah** saja = tambahkan baris hijau), lalu simpan.

Di `internal/repository/booking.go`: tambah 28 baris, ubah 3 baris.

**Lokasi:** bagian `import` · baris 5–6

**Sesudah**

```go:add=3,6
import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
```

**Lokasi:** interface `BookingRepository` · baris 13

**Sebelum**

```go:del=3
// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	Create(ctx context.Context, b *model.Booking) error
}
```

**Sesudah**

```go:add=3-4
// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan qty tiket untuk satu event: cek sisa tiket dan simpan, dalam satu transaksi
	Book(ctx context.Context, eventID int64, qty int) (model.Booking, error)
}
```

**Lokasi:** method `BookingGorm.Create` dan method `BookingGorm.Book` · baris 25–26

**Sebelum**

```go:del=3-4
}

func (r *BookingGorm) Create(ctx context.Context, b *model.Booking) error {
	return r.db.WithContext(ctx).Create(b).Error
}
```

**Sesudah**

```go:add=3-29
}

// Book: semua langkah di dalam SATU transaksi, dan baris event dikunci dulu.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. SELECT ... FOR UPDATE: kunci baris event ini.
		//    Request lain untuk event yang sama menunggu di sini sampai transaksi kita selesai.
		var e model.Event
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// 2. cek: masih cukup? (angka sold pasti terbaru, karena barisnya kita kunci)
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut // return error = ROLLBACK
		}
		// 3. simpan booking
		b = model.Booking{EventID: eventID, Quantity: qty}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 4. tulis jumlah terjual yang baru
		return tx.Model(&e).Update("sold", e.Sold+qty).Error // return nil = COMMIT, kunci dilepas
	})
	return b, err
}
```

## Langkah 6: penjelasan Book

**Kode yang mungkin asing:**

- `r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error { ... })`: GORM membuka transaksi (`BEGIN`), lalu menjalankan fungsi kita. Fungsi mengembalikan `nil` = `COMMIT`, mengembalikan error = `ROLLBACK`.
- `tx`: koneksi **di dalam** transaksi. Semua perintah di dalam fungsi harus memakai `tx`, bukan `r.db`. Perintah lewat `r.db` berjalan di luar transaksi dan tidak ikut dikunci.
- `var b model.Booking` ditulis di luar fungsi, lalu diisi di dalamnya (`b = ...`, tanpa `:=`). Fungsi di dalam fungsi bisa mengubah variabel di luarnya; dengan begitu booking-nya bisa dikembalikan setelah transaksi selesai.
- `tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID)`: `SELECT * FROM events WHERE id = ... FOR UPDATE`. `clause` adalah package GORM untuk menambah bagian SQL.
- `errors.Is(err, gorm.ErrRecordNotFound)`: event tidak ada, kembalikan `model.ErrNotFound`.
- `return model.ErrSoldOut`: mengembalikan error, jadi transaksinya di-ROLLBACK, lalu error yang sama sampai ke service dan handler (409).
- `tx.Model(&e).Update("sold", e.Sold+qty)`: `UPDATE events SET sold = ... WHERE id = ...`.

Penjelasan lengkap: [GORM: Transaction](#gorm--transaction) dan [GORM: Clause](#gorm--clause).

## Langkah 6: event.go dan service

**Yang harus kamu lakukan:**

1. Buka `internal/repository/event.go`. `SetSold` tidak dipakai lagi (sold ditulis di dalam transaksi). Hapus baris merah di kedua **Lokasi**, lalu simpan:

Di `internal/repository/event.go`: hapus 6 baris.

**Lokasi:** interface `EventRepository` · baris 19

**Sebelum**

```go:del=3
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
	SetSold(ctx context.Context, id int64, sold int) error
}
```

**Sesudah**

```go
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}
```

**Lokasi:** method `EventGorm.SetSold` (dihapus) · baris 61–65

**Sebelum**

```go:del=3-7
	return nil
}

// SetSold menulis jumlah tiket terjual yang baru
func (r *EventGorm) SetSold(ctx context.Context, id int64, sold int) error {
	return r.db.WithContext(ctx).Model(&model.Event{ID: id}).Update("sold", sold).Error
}
```

**Sesudah**

```go
	return nil
}
```

2. Buka `internal/service/booking.go`. Ganti baris merah dengan baris hijau, lalu simpan:

Di `internal/service/booking.go`: ubah 4 baris, hapus 19 baris.

**Lokasi:** struct `BookingService`, fungsi `NewBookingService`, method `BookingService.Book` · baris 12–40

**Sebelum**

```go:del=3,7-8,11,13-31
// BookingService: aturan memesan tiket
type BookingService struct {
	events   repository.EventRepository
	bookings repository.BookingRepository
}

func NewBookingService(events repository.EventRepository, bookings repository.BookingRepository) *BookingService {
	return &BookingService{events: events, bookings: bookings}
}

// Book: versi paling sederhana. Baca sisa tiket, cek, lalu simpan.
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	// 1. baca event: berapa kuota dan berapa yang sudah terjual
	e, err := s.events.Get(ctx, eventID)
	if err != nil {
		return model.Booking{}, err
	}
	// 2. cek: masih cukup?
	if e.Sold+in.Quantity > e.Quota {
		return model.Booking{}, model.ErrSoldOut
	}
	// 3. simpan booking
	b := model.Booking{EventID: eventID, Quantity: in.Quantity}
	if err := s.bookings.Create(ctx, &b); err != nil {
		return model.Booking{}, err
	}
	// 4. tulis jumlah terjual yang baru
	if err := s.events.SetSold(ctx, eventID, e.Sold+in.Quantity); err != nil {
		return model.Booking{}, err
	}
	return b, nil
}
```

**Sesudah**

```go:add=6-7,10,12
// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
}

func NewBookingService(bookings repository.BookingRepository) *BookingService {
	return &BookingService{bookings: bookings}
}

// Book: cek dan simpan sekarang terjadi di repository, di dalam satu transaksi
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	return s.bookings.Book(ctx, eventID, in.Quantity)
}
```

**Kode yang mungkin asing:**

- Service sekarang hanya memegang `BookingRepository`, dan `Book` cukup satu baris: meneruskan pesanan ke repository. Pengecekan dan penyimpanan harus terjadi di dalam transaksi yang sama, dan transaksi ada di repository.
- `in.Quantity`: field dari input JSON, diteruskan sebagai `qty`.

## Langkah 6: main.go

**Yang harus kamu lakukan:** buka `cmd/api/main.go`. `NewBookingService` sekarang hanya menerima satu repository. Ganti baris merah dengan baris hijau, lalu simpan:

Di `cmd/api/main.go`: ubah 1 baris.

**Lokasi:** fungsi `main` · baris 40

**Sebelum**

```go:del=3
	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(eventRepo, repository.NewBookingGorm(db)))

	handler.JSONFieldNames()
```

**Sesudah**

```go:add=3
	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(repository.NewBookingGorm(db)))

	handler.JSONFieldNames()
```

**Kode yang mungkin asing:** `eventRepo` masih dipakai oleh `NewEventService` di baris atasnya, jadi variabelnya tetap ada.

## Langkah 6: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, Ctrl+C, lalu:

```bash
go run ./cmd/api
```

**Hasil yang benar:** tulisan Gin seperti di langkah 5, diakhiri `Listening and serving HTTP on :8080`. Tidak ada baris `migrate`, karena tidak ada migration baru.

**Kalau hasilmu beda:** kalau muncul

```text
# booking/cmd/api
cmd/api/main.go:40:77: too many arguments in call to service.NewBookingService
	have (*repository.EventGorm, *repository.BookingGorm)
	want (repository.BookingRepository)
```

kamu lupa mengubah `main.go`. `cmd/api/main.go:40:77` artinya file `cmd/api/main.go`, baris 40, kolom 77. `have` adalah yang kamu kirim (dua repository), `want` adalah yang diminta fungsi (satu). Kembali ke slide **Langkah 6: main.go**.

## Langkah 6: coba dari Terminal 2 (1/2)

Percobaan yang sama dengan langkah 5, di event baru:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Flash Sale 2","starts_at":"2027-05-02T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":5,"name":"Flash Sale 2","starts_at":"2027-05-02T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/5/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

**Hasil yang benar:**

```text
     10 201
     90 409
```

Tepat 10 berhasil, 90 mendapat `409 sold_out`. Cek database dan event-nya:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT count(*) AS bookings, sum(quantity) AS tickets FROM bookings WHERE event_id = 5'
```

```text
 bookings | tickets 
----------+---------
       10 |      10
(1 row)
```

```bash
curl localhost:8080/events/5
```

```text
{"id":5,"name":"Flash Sale 2","starts_at":"2027-05-02T19:00:00+07:00","price":50000,"quota":10,"sold":10}
```

10 booking, 10 tiket, `"sold":10`. Tidak ada lagi tiket yang terjual melebihi kuota. Hasil ini harus **sama persis** di komputermu.

## Langkah 6: coba dari Terminal 2 (2/2)

**Coba sendiri:** kita buktikan bahwa request kedua benar-benar **menunggu**. Kamu butuh terminal ketiga.

1. Buka **Terminal 3**, lalu masuk ke psql:

```bash
psql "postgres://booking:booking@localhost:5432/booking"
```

2. Di Terminal 3 (sekarang prompt-nya `booking=>`), ketik dua perintah ini. Jangan ketik COMMIT dulu:

```sql
BEGIN;
SELECT id, quota, sold FROM events WHERE id = 1 FOR UPDATE;
```

**Hasil yang benar:**

```text
BEGIN
 id | quota | sold 
----+-------+------
  1 |   100 |    0
(1 row)
```

3. Di **Terminal 2**, pesan tiket untuk event yang sama:

```bash
curl -X POST localhost:8080/events/1/bookings -H 'Content-Type: application/json' -d '{"quantity":2}'
```

**Hasil yang benar:** **tidak ada jawaban**, curl diam. Request-nya menunggu kunci yang dipegang Terminal 3.

4. Di **Terminal 3**, ketik `COMMIT;`. Terminal 3 menjawab `COMMIT`, dan seketika curl di Terminal 2 menjawab:

```text
{"id":113,"event_id":1,"quantity":2,"created_at":"2026-12-30T14:14:58.4302219+07:00"}
```

Angka `"id"`-mu boleh berbeda. Di **Terminal 1** ada catatan dari GORM bahwa query-nya lambat (sekitar 4 detik, selama kamu belum COMMIT):

```text
2026/12/30 14:14:58 /home/kamu/booking/internal/repository/booking.go:35 SLOW SQL >= 200ms
[3999.163ms] [rows:1] SELECT * FROM "events" WHERE "events"."id" = 1 ORDER BY "events"."id" LIMIT 1 FOR UPDATE
[GIN] 2026/12/30 - 14:14:58 | 201 |       4s |             ::1 | POST     "/events/1/bookings"
```

Ketik `\q` di Terminal 3 untuk keluar dari psql.

## Langkah 6: yang terjadi di PostgreSQL

**Cukup baca:** ini log PostgreSQL untuk satu booking (butuh pengaturan `log_statement = all` di server PostgreSQL). Urutannya persis seperti kode kita:

```text
statement: begin
execute stmtcache_9253aa6ff2114beac2aef03a914e849fa894dc1efc929708: SELECT * FROM "events" WHERE "events"."id" = $1 ORDER BY "events"."id" LIMIT $2 FOR UPDATE
execute stmtcache_325bb9451c5a6bb359c378f5ccaf48dead7d1ed43465e1f0: INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
execute stmtcache_7e1c5640312862e020ef600af32d60f835a9eb87d0250568: UPDATE "events" SET "sold"=$1 WHERE "id" = $2
statement: commit
```

- `begin` dan `commit` dikirim oleh `Transaction`.
- `$1`, `$2`: tempat nilai yang dikirim terpisah dari SQL-nya (id event, jumlah tiket).
- `execute stmtcache_...` adalah cara driver Go mengirim query yang sudah disiapkan. Yang penting adalah query di belakangnya.

## Langkah 6: tapi masih ada kekurangan

Kode ini **sudah benar**. Kekurangannya soal kecepatan: kunci dipegang sejak `SELECT ... FOR UPDATE` sampai `COMMIT`, yaitu **empat perintah**, dan setiap perintah adalah satu kali bolak-balik antara aplikasi dan database. Selama itu, semua pembeli event yang sama menunggu, seperti curl tadi.

**Cukup baca:** di production, aplikasi dan database biasanya di mesin berbeda, dan setiap bolak-balik memakan waktu. Kami mengukurnya dengan `pgbench` (alat ukur bawaan PostgreSQL): 20 client memesan event yang sama selama 8 detik, lewat proxy yang menambah jeda 0,5 ms setiap arah, seperti jaringan:

| Cara | Transaksi per detik | Rata-rata waktu |
| --- | --- | --- |
| `SELECT ... FOR UPDATE` lalu `UPDATE` | 87 | 230 ms |

Di langkah 7 kita coba cara yang lebih sedikit bolak-baliknya, lalu membandingkannya.

**Sekarang API kita bisa** menjual tiket tanpa melebihi kuota, walaupun 100 pembeli memesan di detik yang sama.

## Langkah 7: satu UPDATE yang mengecek dan menambah

Di langkah ini kamu akan menggabungkan "cek sisa tiket" dan "tambah sold" menjadi satu perintah SQL.

**Masalah:** kunci baris dipegang selama empat kali bolak-balik ke database.

**Kegunaan:** PostgreSQL bisa mengecek syarat dan mengubah baris dalam **satu perintah**:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 4 AND sold + 1 <= quota;
```

Kalau tiketnya cukup, barisnya berubah (1 baris). Kalau tidak cukup, tidak ada baris yang berubah (0 baris). Tidak ada lagi langkah "baca dulu di Go".

| Istilah baru | Artinya |
| --- | --- |
| **atomik** | terjadi seluruhnya, atau tidak sama sekali; tidak ada yang bisa menyelip di tengah |
| **RowsAffected** | jumlah baris yang diubah oleh satu perintah `UPDATE` |

File yang diubah: hanya `internal/repository/booking.go`.

## Langkah 7: idenya, kenapa satu perintah aman

```anim
{
  "title": "UPDATE bersyarat menunggu, lalu memeriksa ulang",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "baris event", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ua", "label": "UPDATE: 1 baris"},
    {"from": "b", "to": "db", "id": "ub", "label": "UPDATE: tunggu"},
    {"from": "a", "to": "db", "id": "ca", "label": "COMMIT, sold 10"},
    {"from": "db", "to": "db", "id": "re", "label": "cek ulang WHERE"},
    {"from": "db", "to": "b", "id": "zb", "label": "0 baris", "dashed": true}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ua"], "token": {"edge": "ua", "label": "A"}, "text": "A menjalankan UPDATE bersyarat. Syaratnya terpenuhi (9 + 1 ≤ 10), barisnya berubah, dan PostgreSQL menguncinya sampai A selesai."},
    {"nodes": ["b", "db"], "edges": ["ub"], "token": {"edge": "ub", "label": "B"}, "text": "B menjalankan UPDATE yang sama untuk baris yang sama. Baris itu sedang dikunci A, jadi B menunggu."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A COMMIT. Isi baris sekarang sold = 10, dan kuncinya dilepas."},
    {"nodes": ["db"], "edges": ["re"], "text": "Sebelum mengubah, PostgreSQL memeriksa ulang WHERE milik B terhadap isi baris yang terbaru: 10 + 1 ≤ 10 salah."},
    {"nodes": ["db", "b"], "edges": ["zb"], "token": {"edge": "zb", "label": "0"}, "text": "UPDATE milik B mengubah 0 baris. Kode kita melihat RowsAffected = 0 dan menjawab 409 sold_out."}
  ]
}
```

Bedanya dengan langkah 5: di sana yang dicek adalah angka **lama** yang dibaca Go. Di sini yang dicek adalah angka **terbaru** di tabel, pada saat baris itu benar-benar diubah.

## Langkah 7: coba di psql dulu

**Coba sendiri, lalu kembalikan.** Server langkah 6 masih jalan di Terminal 1. Di **Terminal 2**, buat event "Kursi Terakhir" berkuota 10, lalu pesan 9 tiket:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Kursi Terakhir","starts_at":"2027-05-05T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":6,"name":"Kursi Terakhir","starts_at":"2027-05-05T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

```bash
curl -X POST localhost:8080/events/6/bookings -H 'Content-Type: application/json' -d '{"quantity":9}'
```

```text
{"id":114,"event_id":6,"quantity":9,"created_at":"2026-12-30T14:15:26.561513254+07:00"}
```

Sekarang jalankan `UPDATE` bersyarat **dua kali** langsung di PostgreSQL:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'UPDATE events SET sold = sold + 1 WHERE id = 6 AND sold + 1 <= quota'
```

```text
UPDATE 1
```

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'UPDATE events SET sold = sold + 1 WHERE id = 6 AND sold + 1 <= quota'
```

```text
UPDATE 0
```

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT id, quota, sold FROM events WHERE id = 6'
```

```text
 id | quota | sold 
----+-------+------
  6 |    10 |   10
(1 row)
```

- Pertama `UPDATE 1`: satu baris berubah, kursi terakhir "terjual".
- Kedua, perintah yang persis sama: `UPDATE 0`. Syaratnya `10 + 1 <= 10` salah, jadi tidak ada yang berubah. Angka `1` atau `0` inilah yang nanti dibaca Go lewat `RowsAffected`.

**Kembalikan** `sold` menjadi 9, karena psql tadi tidak membuat booking:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'UPDATE events SET sold = 9 WHERE id = 6'
```

```text
UPDATE 1
```

## Langkah 7: Book versi baru

**Yang harus kamu lakukan:** buka `internal/repository/booking.go`. Di kedua **Lokasi**, ganti baris merah dengan baris hijau, lalu simpan.

Di `internal/repository/booking.go`: tambah 13 baris, ubah 11 baris, hapus 10 baris.

**Lokasi:** bagian `import` · baris 5–8

**Sebelum**

```go:del=3,6
import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
```

**Sesudah**

```go
import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
```

**Lokasi:** method `BookingGorm.Book` dan method `BookingGorm.whyNot` baru · baris 28–55

**Sebelum**

```go:del=3,7-12,14-15,17-21,23-27
}

// Book: semua langkah di dalam SATU transaksi, dan baris event dikunci dulu.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. SELECT ... FOR UPDATE: kunci baris event ini.
		//    Request lain untuk event yang sama menunggu di sini sampai transaksi kita selesai.
		var e model.Event
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// 2. cek: masih cukup? (angka sold pasti terbaru, karena barisnya kita kunci)
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut // return error = ROLLBACK
		}
		// 3. simpan booking
		b = model.Booking{EventID: eventID, Quantity: qty}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 4. tulis jumlah terjual yang baru
		return tx.Model(&e).Update("sold", e.Sold+qty).Error // return nil = COMMIT, kunci dilepas
	})
	return b, err
}
```

**Sesudah**

```go:add=3,7-13,15-16,18,20,24-35
}

// Book: satu UPDATE yang mengecek dan menambah sekaligus, lalu simpan booking.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
		//    PostgreSQL mengecek dan menambah dalam satu perintah, jadi tidak ada celah di antaranya.
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota", eventID, qty).
			Update("sold", gorm.Expr("sold + ?", qty))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // tidak ada baris yang berubah: event tidak ada, atau tiket kurang
			return r.whyNot(tx, eventID)
		}
		// 2. simpan booking; kalau gagal, UPDATE di atas ikut dibatalkan (ROLLBACK)
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
	})
	return b, err
}

// whyNot membedakan "event tidak ada" (404) dan "tiket habis" (409)
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64) error {
	var n int64
	if err := tx.Model(&model.Event{}).Where("id = ?", eventID).Count(&n).Error; err != nil {
		return err
	}
	if n == 0 {
		return model.ErrNotFound
	}
	return model.ErrSoldOut
}
```

## Langkah 7: penjelasan Book versi baru

**Kode yang mungkin asing:**

- `tx.Model(&model.Event{}).Where("id = ? AND sold + ? <= quota", eventID, qty)`: setiap `?` diganti nilai berikutnya, berurutan: `eventID`, lalu `qty`. GORM mengirim nilainya terpisah dari SQL, jadi aman dari SQL injection.
- `Update("sold", gorm.Expr("sold + ?", qty))`: `gorm.Expr` artinya "ini rumus SQL, bukan angka". Hasilnya `SET sold = sold + 1`, dihitung PostgreSQL dari angka terbaru di tabel.
- `res := ...` lalu `res.Error` dan `res.RowsAffected`: hasil perintahnya. `RowsAffected == 0` artinya tidak ada baris yang berubah.
- `r.whyNot(tx, eventID)`: tidak ada yang berubah karena apa? `Count(&n)` menghitung event dengan id itu. `0` = event tidak ada (404), selain itu = tiket habis (409).
- Masih di dalam `Transaction`: kalau `INSERT` booking gagal, `UPDATE` sold ikut dibatalkan.
- Import `errors` dan `clause` dihapus, karena tidak dipakai lagi.

## Langkah 7: jalankan dan coba (1/2)

**Yang harus kamu lakukan:** di **Terminal 1**, Ctrl+C, lalu `go run ./cmd/api`. **Hasil yang benar:** diakhiri `Listening and serving HTTP on :8080`, tanpa baris `migrate`.

Di **Terminal 2**, percobaan 100 request di event baru:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/7/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

**Hasil yang benar:**

```text
     10 201
     90 409
```

```bash
curl localhost:8080/events/7
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10,"sold":10}
```

Sama benarnya dengan langkah 6. Event yang tidak ada tetap dijawab 404, berkat `whyNot`:

```bash
curl -X POST localhost:8080/events/99/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

## Langkah 7: jalankan dan coba (2/2)

**Coba sendiri** dengan tiga terminal, seperti di langkah 6. Event 6 ("Kursi Terakhir") sekarang punya `sold` 9.

1. **Terminal 3:** `psql "postgres://booking:booking@localhost:5432/booking"`, lalu ketik (jangan COMMIT dulu):

```sql
BEGIN;
UPDATE events SET sold = sold + 1 WHERE id = 6 AND sold + 1 <= quota;
```

**Hasil yang benar:**

```text
BEGIN
UPDATE 1
```

2. **Terminal 2:** pesan 1 tiket untuk event 6. curl akan **diam**, menunggu kunci baris:

```bash
curl -X POST localhost:8080/events/6/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

3. **Terminal 3:** ketik `COMMIT;`. Seketika curl di Terminal 2 menjawab:

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

Saat `UPDATE` dari API akhirnya boleh jalan, `sold` sudah 10. PostgreSQL memeriksa ulang syaratnya, 0 baris berubah, dan API menjawab `409`. Cek di Terminal 2:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT count(*) AS bookings, sum(quantity) AS tickets FROM bookings WHERE event_id = 6'
```

```text
 bookings | tickets 
----------+---------
        1 |       9
(1 row)
```

Tetap satu booking berisi 9 tiket. Request yang kalah tidak menyimpan apa pun. Ketik `\q` di Terminal 3.

## Langkah 7: dibanding langkah 6

**Cukup baca:** perbandingan dengan `pgbench` (20 client, 8 detik, event yang sama):

| Cara | Langsung: transaksi/detik | Lewat jeda 0,5 ms: transaksi/detik | Lewat jeda: rata-rata |
| --- | --- | --- | --- |
| `FOR UPDATE` (langkah 6) | 282 | 87 | 230 ms |
| `UPDATE` bersyarat (langkah 7) | 315 | 117 | 170 ms |

Di komputer yang sama bedanya kecil (282 dan 315). Begitu ada jeda jaringan, `UPDATE` bersyarat melayani sekitar 35% lebih banyak pesanan, karena kunci dipegang lebih singkat: dari `UPDATE` sampai `COMMIT` ada dua perintah, bukan empat. Ini log PostgreSQL untuk satu booking:

```text
statement: begin
execute stmtcache_3b922c988bcd9d98c3ed98463403e5498720f07ca4c0a5b3: UPDATE "events" SET "sold"=sold + $1 WHERE id = $2 AND sold + $3 <= quota
execute stmtcache_325bb9451c5a6bb359c378f5ccaf48dead7d1ed43465e1f0: INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
statement: commit
```

## Langkah 7: tapi masih ada kekurangan

Booking sudah aman. Sekarang lihat sisi admin.

**Coba sendiri** di **Terminal 2**. Dua admin membuka event 1 bersamaan, keduanya membaca harga 150000:

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":2}
```

Admin A menaikkan harga menjadi 175000:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"sold":0}
```

Admin B mengganti nama, dengan harga lama yang ia baca tadi:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0}
```

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":2}
```

- Kenaikan harga dari admin A **hilang tanpa jejak**. Admin B tidak tahu bahwa data yang ia kirim sudah basi. Ini disebut **lost update**.
- Perhatikan juga `"sold":0` di jawaban `PUT`, padahal di database `sold` = 2 (lihat `GET`). `PUT` mengembalikan data yang dikirim, bukan isi tabel. Di langkah 8 ini ikut diperbaiki.

Kita tidak bisa memakai `FOR UPDATE` di sini: admin membaca data, lalu berpikir beberapa menit sebelum menyimpan. Kunci database tidak boleh dipegang selama itu.

**Sekarang API kita bisa** menjual tiket dengan aman dan lebih cepat, dengan satu `UPDATE` bersyarat.

## Langkah 8: kolom version untuk mengedit event

Di langkah ini kamu akan menolak perubahan yang dibuat dari data yang sudah basi.

**Masalah:** dua admin mengedit event bersamaan, dan perubahan yang pertama hilang.

**Kegunaan:** setiap event punya nomor `version`. Client mengirim nomor versi yang ia baca. Server hanya menyimpan kalau versinya masih sama, lalu menaikkannya. Kalau sudah berubah, server menjawab **409** dan client harus membaca ulang. Cara ini disebut **optimistic locking**: tidak ada kunci yang dipegang, kita hanya memeriksa saat menyimpan.

| Cara | Kapan memeriksa | Cocok untuk |
| --- | --- | --- |
| `FOR UPDATE` (langkah 6) | sebelum membaca: yang lain menunggu | perubahan cepat, dalam satu request |
| `version` (langkah ini) | saat menyimpan: yang kalah ditolak | orang membaca, berpikir lama, lalu menyimpan |

File baru: `internal/migrations/00003_add_event_version.sql`. File yang diubah: `internal/model/event.go`, `internal/repository/event.go`, `internal/service/event.go`, `internal/handler/event.go`, `internal/handler/response.go`.

## Langkah 8: idenya

```anim
{
  "title": "Dua admin, satu version",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "admin A"},
    {"id": "db", "label": "event 1", "sub": "version 1"},
    {"id": "b", "label": "admin B"}
  ],
  "edges": [
    {"from": "db", "to": "a", "id": "ra", "label": "baca: version 1", "dashed": true},
    {"from": "db", "to": "b", "id": "rb", "label": "baca: version 1", "dashed": true},
    {"from": "a", "to": "db", "id": "wa", "label": "simpan, version 1"},
    {"from": "b", "to": "db", "id": "wb", "label": "simpan, version 1"},
    {"from": "db", "to": "b", "id": "no", "label": "409 conflict", "dashed": true}
  ],
  "steps": [
    {"nodes": ["db", "a"], "edges": ["ra"], "token": {"edge": "ra", "label": "v1"}, "text": "Admin A membuka event 1 dan membaca version 1."},
    {"nodes": ["db", "b"], "edges": ["rb"], "token": {"edge": "rb", "label": "v1"}, "text": "Admin B membuka event yang sama, juga version 1. Tidak ada yang dikunci."},
    {"nodes": ["a", "db"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "A menyimpan harga baru dengan version 1. Masih sama, jadi tersimpan, dan version naik menjadi 2."},
    {"nodes": ["b", "db"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "B menyimpan dengan version 1. Di tabel sudah version 2: WHERE version = 1 tidak cocok dengan baris mana pun."},
    {"nodes": ["db", "b"], "edges": ["no"], "token": {"edge": "no", "label": "409"}, "text": "B menerima 409 version_conflict. Ia membaca ulang, melihat harga baru dari A, lalu menyimpan lagi dengan version 2."}
  ]
}
```

Tidak ada yang menunggu. Yang terlambat hanya diberi tahu bahwa datanya sudah basi.

## Langkah 8: migration dan model

**Yang harus kamu lakukan:**

1. Buat file baru `internal/migrations/00003_add_event_version.sql`, salin seluruh isinya, lalu simpan.

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- +goose Down
ALTER TABLE events DROP COLUMN version;
```

2. Buka `internal/model/event.go`. Di kedua **Lokasi**, ganti baris merah dengan baris hijau, lalu simpan.

Di `internal/model/event.go`: tambah 10 baris, ubah 4 baris.

**Lokasi:** struct `Event` · baris 13–15

**Sebelum**

```go:del=3-5
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
	Sold     int       `json:"sold"`  // jumlah tiket yang sudah dipesan
}
```

**Sesudah**

```go:add=3-6
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"`                    // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"`                    // jumlah tiket yang dijual
	Sold     int       `json:"sold"`                     // jumlah tiket yang sudah dipesan
	Version  int       `json:"version" gorm:"default:1"` // naik 1 setiap kali event diubah; event baru mulai dari 1
}
```

**Lokasi:** `var ErrNotFound` (dihapus), struct `EventUpdate` baru, bagian `var` baru · baris 26

**Sebelum**

```go:del=3
}

var ErrNotFound = errors.New("not found")
```

**Sesudah**

```go:add=3-12
}

// EventUpdate: untuk PUT. Version = versi event yang terakhir dibaca client.
type EventUpdate struct {
	EventInput
	Version int `json:"version" binding:"required,gt=0"`
}

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("changed by someone else")
)
```

## Langkah 8: penjelasan migration dan model

**Kode yang mungkin asing:**

- `ADD COLUMN version INTEGER NOT NULL DEFAULT 1`: kolom baru dengan nilai awal 1. Event yang sudah ada otomatis mendapat `version` = 1.
- `` gorm:"default:1" ``: tanpa ini, GORM mengirim `0` saat membuat event baru (nilai kosong `int`), bukan memakai `DEFAULT 1` dari tabel.
- Spasi sebelum `//` di baris `Price`, `Quota`, `Sold` ikut berubah: itu hasil `gofmt` (perapi kode Go) yang meluruskan komentar. Isinya sama.
- `type EventUpdate struct { EventInput; Version int ... }`: `EventInput` ditulis tanpa nama field. Ini disebut **embedding**: semua field `EventInput` (`Name`, `Price`, ...) ikut menjadi field `EventUpdate`, dan JSON-nya tetap datar (`{"name":..., "version":2}`).
- `var ( ErrNotFound = ...; ErrConflict = ... )`: dua error dibuat dalam satu blok `var`. `ErrConflict` adalah error baru untuk "sudah diubah orang lain".

## Langkah 8: Update yang memeriksa version

**Yang harus kamu lakukan:** buka `internal/repository/event.go`. Di kedua **Lokasi**, ganti baris merah dengan baris hijau (kotak **Sesudah** saja = tambahkan baris hijau), lalu simpan.

Di `internal/repository/event.go`: tambah 10 baris, ubah 4 baris.

**Lokasi:** bagian `import` · sisipkan setelah baris 7

**Sesudah**

```go:add=2
	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
```

**Lokasi:** method `EventGorm.Update` · baris 49–56

**Sebelum**

```go:del=4-5,9-10
}

func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(&model.Event{ID: e.ID}).
		Select("name", "starts_at", "price", "quota").Updates(e)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
```

**Sesudah**

```go:add=3-4,6-11,15-19
}

// Update hanya berhasil kalau versinya masih sama dengan yang dibaca client.
// UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *
func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(e).Clauses(clause.Returning{}).
		Where("version = ?", e.Version).
		Updates(map[string]any{
			"name": e.Name, "starts_at": e.StartsAt, "price": e.Price, "quota": e.Quota,
			"version": gorm.Expr("version + 1"),
		})
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // id tidak ada, atau versinya sudah berubah
		if _, err := r.Get(ctx, e.ID); err != nil {
			return err // model.ErrNotFound
		}
		return model.ErrConflict
	}
	return nil
```

**Kode yang mungkin asing:**

- `Model(e).Clauses(clause.Returning{})`: menambah `RETURNING *` di akhir `UPDATE`. PostgreSQL mengirim balik isi baris setelah diubah, jadi `e` langsung berisi `sold` dan `version` yang baru.
- `Where("version = ?", e.Version)`: hanya ubah kalau versinya masih yang dibaca client.
- `Updates(map[string]any{ ... })`: **map** dari nama kolom ke nilai. `any` artinya nilainya boleh bertipe apa saja.
- `"version": gorm.Expr("version + 1")`: setiap perubahan menaikkan versi, dihitung oleh PostgreSQL.
- `if _, err := r.Get(ctx, e.ID); err != nil`: `RowsAffected == 0` bisa karena dua hal. Kita baca event-nya: kalau tidak ada, kembalikan error `Get` (`ErrNotFound`, 404). Kalau ada, berarti versinya sudah berubah (`ErrConflict`, 409). `_` membuang event-nya karena tidak dipakai.

## Langkah 8: service dan handler

**Yang harus kamu lakukan:** ubah tiga file ini. Di setiap **Lokasi**, ganti baris merah dengan baris hijau (atau tambahkan baris hijau), lalu simpan.

1. `internal/service/event.go`:

Di `internal/service/event.go`: ubah 2 baris.

**Lokasi:** method `EventService.Update` · baris 34–35

**Sebelum**

```go:del=3-4
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventInput) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Update(ctx, &e)
	return e, err
```

**Sesudah**

```go:add=3-4
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	err := s.repo.Update(ctx, &e)
	return e, err
```

2. `internal/handler/event.go`:

Di `internal/handler/event.go`: ubah 1 baris.

**Lokasi:** method `EventHandler.update` · baris 68

**Sebelum**

```go:del=3
		return
	}
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
```

**Sesudah**

```go:add=3
		return
	}
	var in model.EventUpdate
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
```

3. `internal/handler/response.go`:

Di `internal/handler/response.go`: tambah 2 baris.

**Lokasi:** fungsi `fail` · sisipkan setelah baris 56

**Sesudah**

```go:add=3-4
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	case errors.Is(err, model.ErrConflict):
		writeError(c, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry")
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
```

**Kode yang mungkin asing:**

- `in model.EventUpdate`: `PUT` sekarang membaca `EventUpdate` (dengan `version`), sedangkan `POST` tetap `EventInput`.
- `Version: in.Version`: versi dari client diteruskan ke repository.
- `case errors.Is(err, model.ErrConflict)`: dijawab `409` dengan code `version_conflict`. Sama-sama 409 dengan `sold_out`, tapi `code`-nya berbeda, jadi client tahu harus berbuat apa.

## Langkah 8: jalankan server (Terminal 1)

**Yang harus kamu lakukan:** di **Terminal 1**, Ctrl+C, lalu:

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris pertama dari goose:

```text
2026/12/30 14:15:35 migrate: OK    up 00003_add_event_version.sql (3.6ms)
```

lalu tulisan Gin, diakhiri `Listening and serving HTTP on :8080`.

Di **Terminal 2**, event sekarang punya `version`:

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":2,"version":1}
```

**Kalau hasilmu beda:** kalau `"version"` tidak muncul di JSON, server-mu masih kode lama. Ctrl+C dan jalankan lagi.

## Langkah 8: coba dari Terminal 2 (1/2)

`PUT` tanpa `version` sekarang ditolak:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100}'
```

```text
{"error":{"code":"validation_failed","fields":{"version":"required"},"message":"input is not valid"}}
```

Kedua admin membaca `"version":1`. Admin A menyimpan lebih dulu, dengan harga 200000:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"version":1}'
```

**Hasil yang benar:**

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"sold":2,"version":2}
```

Tersimpan, `version` naik menjadi 2, dan `"sold":2` sekarang benar (berkat `RETURNING`). Admin B menyimpan nama baru, masih dengan `"version":1`:

```bash
curl -i -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Akustik","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"version":1}'
```

**Hasil yang benar:**

```text
HTTP/1.1 409 Conflict
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:15:36 GMT
Content-Length: 98

{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}
```

Admin B ditolak, dan perubahan admin A selamat.

## Langkah 8: coba dari Terminal 2 (2/2)

Admin B membaca ulang:

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"sold":2,"version":2}
```

Ia melihat harga baru 200000 dan `"version":2`, lalu menyimpan namanya dengan data terbaru:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Akustik","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"version":2}'
```

```text
{"id":1,"name":"Konser Senja Akustik","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"sold":2,"version":3}
```

Hasil akhirnya membawa **kedua** perubahan: nama dari B dan harga dari A, dengan `version` 3. Event yang tidak ada tetap 404:

```bash
curl -X PUT localhost:8080/events/99 -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"version":1}'
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

| Request | Status | Kenapa |
| --- | --- | --- |
| `PUT` tanpa `version` | 400 | `version` wajib |
| A, `version` 1 | 200 | versi cocok, naik ke 2 |
| B, `version` 1 | 409 | versi di tabel sudah 2 |
| B, `version` 2 setelah membaca ulang | 200 | versi cocok, naik ke 3 |
| `PUT /events/99` | 404 | event tidak ada |

## Langkah 8: kenapa booking tidak memakai version?

**Cukup baca.** Kalau version bagus, kenapa memesan tiket tidak memakainya juga? Kami mencobanya di folder `try-optimistic` (bukan bagian dari langkah, jangan ubah kodemu): `Book` membaca event tanpa kunci, lalu `UPDATE ... WHERE version = ?`.

Di `internal/repository/booking.go`: tambah 6 baris, ubah 7 baris, hapus 1 baris.

**Lokasi:** method `BookingGorm.Book` · baris 26–41

**Sebelum**

```go:del=3,7-8,10-11,15-16,18
}

// Book: satu UPDATE yang mengecek dan menambah sekaligus, lalu simpan booking.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
		//    PostgreSQL mengecek dan menambah dalam satu perintah, jadi tidak ada celah di antaranya.
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota", eventID, qty).
			Update("sold", gorm.Expr("sold + ?", qty))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // tidak ada baris yang berubah: event tidak ada, atau tiket kurang
			return r.whyNot(tx, eventID)
		}
		// 2. simpan booking; kalau gagal, UPDATE di atas ikut dibatalkan (ROLLBACK)
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
```

**Sesudah**

```go:add=3-4,8-14,16-17,21-22
}

// Book (PERCOBAAN): optimistic locking untuk memesan tiket.
// Baca tanpa kunci, lalu UPDATE hanya kalau version belum diubah orang lain.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		var e model.Event
		if err := tx.First(&e, eventID).Error; err != nil {
			return err
		}
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut
		}
		res := tx.Model(&model.Event{}).
			Where("id = ? AND version = ?", eventID, e.Version).
			Updates(map[string]any{"sold": e.Sold + qty, "version": gorm.Expr("version + 1")})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // ada request lain yang lebih dulu mengubah event ini
			return model.ErrConflict
		}
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
```

## Langkah 8: hasil percobaan try-optimistic

**Cukup baca.** 100 request bersamaan untuk event berkuota **50**:

```text
     10 201
     90 409
```

```text
{"id":21,"name":"Coba Optimistic",...,"quota":50,"sold":10,"version":11}
```

Hanya 10 yang berhasil (yang lain mendapat `409 version_conflict`), padahal **masih ada 40 kursi**. Setiap kali satu request berhasil, versi berubah, dan semua yang membaca versi lama ditolak. `"version":11` artinya event ini hanya berubah 10 kali.

Optimistic locking cocok untuk data yang **jarang** diubah bersamaan, seperti mengedit event. Untuk perebutan tiket, `UPDATE` bersyarat dari langkah 7 jauh lebih baik: yang ditolak hanya kalau kursinya memang habis.

## Langkah 8: tapi masih ada kekurangan

**Coba sendiri** di **Terminal 2**. Event 7 ("Flash Sale 3") sudah terjual habis:

```bash
curl localhost:8080/events/7
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10,"sold":10,"version":1}
```

Admin menurunkan kuotanya menjadi 5:

```bash
curl -X PUT localhost:8080/events/7 -H 'Content-Type: application/json' -d '{"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"version":1}'
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"sold":10,"version":2}
```

Diterima. Sekarang event itu terjual 10 dari kuota 5, data yang mustahil. Kode booking kita menjaga kuota, tapi kode edit event tidak. Setiap kode baru yang menyentuh `sold` atau `quota` harus ingat aturannya sendiri.

**Sekarang API kita bisa** menolak perubahan event yang dibuat dari data basi.

## Langkah 9: aturan di database dengan CHECK

Di langkah ini kamu akan menulis aturan "sold tidak boleh minus dan tidak boleh melebihi quota" langsung di tabel.

**Masalah:** aturan kuota hanya dijaga oleh sebagian kode Go.

**Kegunaan:** **CHECK constraint** adalah syarat yang diperiksa PostgreSQL setiap kali baris ditulis. Siapa pun yang menulis, baris yang melanggar ditolak. Ini penjaga terakhir:

| Siapa yang menulis `sold` atau `quota` | Dijaga kode Go? | Dijaga `CHECK`? |
| --- | --- | --- |
| `Book` (langkah 7) | ya, `UPDATE` bersyarat | ya |
| `PUT /events/:id` | tidak | ya |
| admin lewat `psql` | tidak | ya |
| kode baru yang belum ditulis | belum tentu | ya |

## Langkah 9: migration dan error baru

```sql
-- +goose Up
-- penjaga terakhir: apa pun kodenya, sold tidak boleh minus atau melebihi quota
ALTER TABLE events
    ADD CONSTRAINT events_sold_check CHECK (sold >= 0 AND sold <= quota);

-- +goose Down
ALTER TABLE events DROP CONSTRAINT events_sold_check;
```

GORM mengubah error PostgreSQL ini (kode `23514`) menjadi `gorm.ErrCheckConstraintViolated`, karena kita memasang `TranslateError: true` di langkah 3:

Di `internal/repository/event.go`: tambah 3 baris.

**Lokasi:** method `EventGorm.Update` · sisipkan setelah baris 58

**Sesudah**

```go:add=3-5
			"version": gorm.Expr("version + 1"),
		})
	if errors.Is(res.Error, gorm.ErrCheckConstraintViolated) { // PostgreSQL menolak: CHECK events_sold_check
		return model.ErrQuotaBelowSold
	}
	if res.Error != nil {
		return res.Error
```

`ErrQuotaBelowSold` adalah error baru di `model`, dan `fail` menjawabnya dengan `409 quota_below_sold`.

## Langkah 9: jalankan dan coba (1/2)

Saat server dinyalakan, migration-nya **gagal**:

```text
2026/12/29 15:22:43 migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" of relation "events" is violated by some row (SQLSTATE 23514)
```

PostgreSQL tidak mau memasang aturan selama masih ada baris yang melanggarnya: event 18 dari slide sebelumnya. Data rusak harus dibereskan dulu:

```sql
SELECT id, name, quota, sold FROM events WHERE sold < 0 OR sold > quota;
UPDATE events SET quota = sold WHERE sold > quota;
```

```text
 id |     name     | quota | sold
----+--------------+-------+------
 18 | Flash Sale 3 |     5 |   10
```

Setelah itu server jalan: `migrate: OK    up 00004_add_event_sold_check.sql (6.38ms)`.

## Langkah 9: jalankan dan coba (2/2)

Sekarang admin mencoba lagi menurunkan kuota event 18 menjadi 5 (`"version":2`):

```text
{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}
```

Event-nya tidak berubah: `"quota":10,"sold":10`. Bahkan dari `psql` langsung, tanpa lewat API:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 18;
```

```text
ERROR:  new row for relation "events" violates check constraint "events_sold_check"
DETAIL:  Failing row contains (18, Flash Sale 3, 2027-05-03 19:00:00+07, 50000, 10, 11, 2).
```

Aturan di kode Go membuat pesan error yang ramah. Aturan di database memastikan data tidak pernah rusak, walaupun ada kode yang lupa.

## Langkah 9: tapi masih ada kekurangan

Konser punya kursi bernomor. Dua pembeli sama-sama ingin kursi nomor 7:

```bash
curl -X POST localhost:8080/events/1/bookings -H 'Content-Type: application/json' -d '{"quantity":1,"seat":7}'
```

```text
{"id":115,"event_id":1,"quantity":1,"created_at":"2026-12-29T15:23:49.669485779+07:00"}
{"id":116,"event_id":1,"quantity":1,"created_at":"2026-12-29T15:23:49.682407335+07:00"}
```

Keduanya berhasil. Field `seat` diabaikan, karena API kita hanya menghitung **jumlah** tiket, bukan **kursi yang mana**. Di hari konser, dua orang akan memegang tiket untuk kursi yang sama.

**Sekarang API kita bisa** menjaga aturan kuota di database, sehingga tidak ada kode yang bisa merusaknya.

## Langkah 10: nomor kursi yang tidak boleh dobel

Di langkah ini kamu akan membuat pembeli memilih **nomor kursi**, dan memastikan satu kursi hanya bisa dipesan sekali.

**Masalah:** dua pembeli mendapat kursi nomor 7 yang sama.

**Kegunaan:** tabel baru `seats`. Satu baris = satu kursi yang sudah dipesan. Kuncinya ada di **UNIQUE constraint**: PostgreSQL menolak baris kedua dengan pasangan `(event_id, seat_no)` yang sama. Seperti `CHECK` di langkah 9, aturan ini dijaga database, jadi tetap benar walaupun 50 request datang bersamaan.

```sql
-- +goose Up
-- satu baris = satu kursi yang sudah dipesan
CREATE TABLE seats (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT  NOT NULL REFERENCES events (id),
    seat_no    INTEGER NOT NULL,
    booking_id BIGINT  NOT NULL REFERENCES bookings (id) ON DELETE CASCADE,
    -- satu kursi di satu event hanya boleh muncul sekali
    CONSTRAINT seats_event_id_seat_no_key UNIQUE (event_id, seat_no)
);

-- +goose Down
DROP TABLE seats;
```

- `ON DELETE CASCADE`: kalau booking-nya dihapus, kursinya ikut terhapus.
- Nama constraint ditulis sendiri (`seats_event_id_seat_no_key`), supaya mudah dikenali di pesan error.

## Langkah 10: idenya, dua INSERT untuk kursi yang sama

```anim
{
  "title": "UNIQUE: INSERT kedua menunggu, lalu ditolak",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "tabel seats", "sub": "UNIQUE (event, kursi)"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ia", "label": "INSERT kursi 7"},
    {"from": "b", "to": "db", "id": "ib", "label": "INSERT kursi 7: tunggu"},
    {"from": "a", "to": "db", "id": "ca", "label": "COMMIT"},
    {"from": "db", "to": "b", "id": "eb", "label": "23505: sudah ada", "dashed": true},
    {"from": "b", "to": "b", "id": "rb", "label": "ROLLBACK, 409"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ia"], "token": {"edge": "ia", "label": "A"}, "text": "A memasukkan kursi 7 di dalam transaksinya. Belum COMMIT, jadi belum pasti."},
    {"nodes": ["b", "db"], "edges": ["ib"], "token": {"edge": "ib", "label": "B"}, "text": "B memasukkan kursi 7 juga. PostgreSQL belum tahu apakah A akan COMMIT atau ROLLBACK, jadi B disuruh menunggu."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A COMMIT. Kursi 7 sekarang resmi milik A."},
    {"nodes": ["db", "b"], "edges": ["eb"], "token": {"edge": "eb", "label": "err"}, "text": "INSERT milik B gagal dengan kode 23505 (unique violation)."},
    {"nodes": ["b"], "edges": ["rb"], "text": "Transaksi B ROLLBACK, termasuk sold yang sudah ditambah, dan client-nya menerima 409 seat_taken. Kalau A tadi ROLLBACK, B yang mendapat kursinya."}
  ]
}
```

## Langkah 10: model

Di `internal/model/booking.go`: tambah 13 baris, ubah 3 baris.

**Lokasi:** struct `Booking`, struct `Seat`, struct `BookingInput`, … · baris 12–21

**Sebelum**

```go:del=3,9,12
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"` // jumlah tiket di pesanan ini
	CreatedAt time.Time `json:"created_at"`
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
}

var ErrSoldOut = errors.New("not enough tickets left")
```

**Sesudah**

```go:add=3-4,6-13,18,21-25
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int     `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
	CreatedAt time.Time `json:"created_at"`
}

// Seat: satu kursi yang sudah dipesan
type Seat struct {
	ID        int64
	EventID   int64
	SeatNo    int
	BookingID int64
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Seat int `json:"seat" binding:"required,gt=0"` // nomor kursi, 1 sampai quota
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
)
```

- `Seats []int` dengan `gorm:"-"`: ikut dikirim di JSON, tapi GORM tidak mencari kolom `seats` di tabel `bookings`.
- Untuk sementara satu booking = satu kursi. `BookingInput` sekarang berisi `seat`, bukan `quantity`.

## Langkah 10: Book dengan satu kursi

```go
func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil satu tiket, hanya kalau masih ada dan nomor kursinya tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
			Update("sold", gorm.Expr("sold + 1"))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, seat)
		}
		// 2. simpan booking
		b = model.Booking{EventID: eventID, Quantity: 1}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. simpan kursinya; UNIQUE (event_id, seat_no) menolak kursi yang sudah dipesan
		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: sold dan booking di atas ikut dibatalkan
		}
		b.Seats = []int{seat}
		return err
	})
	return b, err
}

// whyNot: kenapa UPDATE tidak mengubah baris apa pun?
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64, seat int) error {
	var e model.Event
	err := tx.First(&e, eventID).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.ErrNotFound
	}
	if err != nil {
		return err
	}
	if seat > e.Quota {
		return model.ErrInvalidSeat
	}
	return model.ErrSoldOut
}
```

- `? <= quota` di `WHERE`: nomor kursi tidak boleh melebihi jumlah kursi.
- `gorm.ErrDuplicatedKey`: GORM menerjemahkan error UNIQUE dari PostgreSQL (kode `23505`). Kita mengubahnya menjadi `ErrSeatTaken`. Karena error dikembalikan, transaksi ROLLBACK: `sold` dan booking yang sudah ditulis ikut batal.
- `whyNot` sekarang membedakan tiga hal: event tidak ada (404), nomor kursi di luar kuota (400), atau tiket habis (409).

## Langkah 10: daftar kursi terisi

Client perlu tahu kursi mana yang masih kosong. Route baru `GET /events/:id/seats`:

Di `internal/handler/booking.go`: tambah 15 baris.

**Lokasi:** method `BookingHandler.Register` · sisipkan setelah baris 21

**Sesudah**

```go:add=3
func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
	r.GET("/events/:id/seats", h.seats)
}
```

**Lokasi:** method `BookingHandler.seats` baru · sisipkan setelah baris 40

**Sesudah**

```go:add=3-16
	c.JSON(http.StatusCreated, b)
}

// seats: kursi yang sudah dipesan, supaya client bisa memilih yang masih kosong
func (h *BookingHandler) seats(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	taken, err := h.svc.TakenSeats(c.Request.Context(), eventID)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"event_id": eventID, "taken": taken})
}
```

`TakenSeats` di repository mengambil semua `seat_no` untuk satu event, urut dari kecil.

## Langkah 10: error kursi

Di `fail`, dua error baru:

Di `internal/handler/response.go`: tambah 4 baris.

**Lokasi:** fungsi `fail` · sisipkan setelah baris 62

**Sesudah**

```go:add=3-6
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
	case errors.Is(err, model.ErrSeatTaken):
		writeError(c, http.StatusConflict, "seat_taken", "seat is already taken")
	case errors.Is(err, model.ErrInvalidSeat):
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
```

## Langkah 10: jalankan dan coba (1/3)

Event "Teater Anak" (id 20, kuota 40):

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/20/bookings` `{"seat":7}` | 201 | `{"id":117,"event_id":20,"quantity":1,"seats":[7],...}` |
| `POST /events/20/bookings` `{"seat":7}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `POST /events/20/bookings` `{"seat":41}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |
| `POST /events/20/bookings` `{"quantity":1}` (cara lama) | 400 | `{"error":{"code":"validation_failed","fields":{"seat":"required"},...}}` |
| `GET /events/20/seats` | 200 | `{"event_id":20,"taken":[7]}` |

- Baris kedua: kursi yang sama ditolak `409 seat_taken`.
- Baris ketiga: event ini hanya punya 40 kursi, jadi kursi 41 ditolak `400`.
- Baris terakhir: daftar kursi terisi hanya berisi kursi 7.

## Langkah 10: jalankan dan coba (2/3)

Lalu **50 orang memesan kursi 12 bersamaan**:

```text
      1 201
     49 409
```

```text
{"event_id":20,"taken":[7,12]}
```

Satu orang mendapat kursi 12, 49 lainnya `409 seat_taken`. `GET /events/20` menunjukkan `"sold":2` (kursi 7 dan 12), karena 49 transaksi yang gagal di-ROLLBACK, termasuk `sold + 1` mereka.

## Langkah 10: jalankan dan coba (3/3)

Animasi tadi berkata: `INSERT` kedua **menunggu** sampai yang pertama selesai. Kita buktikan di database baru. Untuk percobaan ini kami siapkan dua baris booking lewat `psql` (id 1 dan 2), supaya ada `booking_id` yang bisa dipakai. Lalu `psql` memasukkan kursi 7 ke event 1 di dalam transaksi, diam 3 detik, lalu COMMIT. Setengah detik kemudian, API menerima `{"seat":7}`.

Selagi menunggu, `pg_stat_activity`:

```text
 state  | wait_event_type |  wait_event   |                            query
--------+-----------------+---------------+--------------------------------------------------------------
 active | Lock            | transactionid | INSERT INTO "seats" ("event_id","seat_no","booking_id") VALU
 active | Timeout         | PgSleep       | SELECT pg_sleep(3)
```

| psql mengakhiri dengan | Hasil curl | Lama curl |
| --- | --- | --- |
| `COMMIT` (kursi 7) | `{"error":{"code":"seat_taken","message":"seat is already taken"}} [409]` | 2,51 detik |
| `ROLLBACK` (kursi 8) | `{"id":4,"event_id":1,"quantity":1,"seats":[8],...} [201]` | 2,51 detik |

`INSERT` dari API menunggu (`Lock`), lalu hasilnya bergantung pada transaksi pertama: COMMIT berarti kursinya sudah diambil (`409`), ROLLBACK berarti kursinya kosong lagi (`201`). Booking id 3 terlewat karena dipakai percobaan yang gagal.

## Langkah 10: tapi masih ada kekurangan

Satu keluarga ingin empat kursi berjajar: 20, 21, 22, 23. API kita hanya menerima satu kursi per request, jadi mereka memesan satu per satu. Di sela-sela itu, orang lain lebih dulu memesan kursi 22:

| Siapa | Request | Status | Response |
| --- | --- | --- | --- |
| Orang lain | `{"seat":22}` | 201 | `{"id":169,...,"seats":[22],...}` |
| Keluarga | `{"seat":20}` | 201 | `{"id":170,...,"seats":[20],...}` |
| Keluarga | `{"seat":21}` | 201 | `{"id":171,...,"seats":[21],...}` |
| Keluarga | `{"seat":22}` | 409 | `{"error":{"code":"seat_taken",...}}` |
| Keluarga | `{"seat":23}` | 201 | `{"id":173,...,"seats":[23],...}` |

Keluarga itu sekarang punya tiga kursi yang **terpisah** (20, 21, 23) dalam tiga booking. Mereka sebenarnya tidak mau kalau tidak dapat berempat, tapi kursinya sudah terlanjur dipesan.

**Sekarang API kita bisa** menjual kursi bernomor, dan satu kursi tidak pernah terjual dua kali.

## Langkah 11: beberapa kursi sekaligus

Di langkah ini kamu akan menerima beberapa kursi dalam satu booking: **semuanya didapat, atau tidak ada sama sekali**.

**Masalah:** kursi dipesan satu per satu, jadi bisa didapat sebagian.

**Kegunaan:** transaksi sudah memberi sifat "semua atau tidak sama sekali". Kita tinggal memasukkan semua kursi ke dalam satu transaksi. Satu saja yang sudah dipesan, seluruh transaksi ROLLBACK.

Di `internal/model/booking.go`: tambah 1 baris, ubah 1 baris.

**Lokasi:** struct `BookingInput` · baris 27

**Sebelum**

```go:del=3
// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Seat int `json:"seat" binding:"required,gt=0"` // nomor kursi, 1 sampai quota
}
```

**Sesudah**

```go:add=3-4
// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	// 1 sampai 10 kursi, tidak boleh ada nomor yang sama, setiap nomor > 0
	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
}
```

## Langkah 11: aturan input

Aturan di tag `binding`, dibaca dari kiri ke kanan:

| Aturan | Artinya |
| --- | --- |
| `required,min=1,max=10` | wajib ada, 1 sampai 10 kursi |
| `unique` | tidak boleh ada nomor yang sama, misalnya `[5,5]` |
| `dive,gt=0` | `dive` = periksa setiap isi slice; setiap nomor harus lebih dari 0 |

## Langkah 11: Book dengan banyak kursi

Di `internal/repository/booking.go`: tambah 5 baris, ubah 10 baris.

**Lokasi:** method `BookingGorm.Book` · baris 29–52

**Sebelum**

```go:del=3,6,8-9,14,17,21-22,24,26
}

func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil satu tiket, hanya kalau masih ada dan nomor kursinya tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
			Update("sold", gorm.Expr("sold + 1"))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, seat)
		}
		// 2. simpan booking
		b = model.Booking{EventID: eventID, Quantity: 1}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. simpan kursinya; UNIQUE (event_id, seat_no) menolak kursi yang sudah dipesan
		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: sold dan booking di atas ikut dibatalkan
		}
		b.Seats = []int{seat}
		return err
	})
```

**Sesudah**

```go:add=3,5,7,9-10,15,18,22-27,29,31
}

func (r *BookingGorm) Book(ctx context.Context, eventID int64, seats []int) (model.Booking, error) {
	var b model.Booking
	n := len(seats)
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. simpan booking
		b = model.Booking{EventID: eventID, Quantity: n}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. simpan semua kursi dalam satu INSERT; satu saja yang sudah dipesan = semuanya batal
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: tidak ada kursi, booking, atau sold yang tersimpan
		}
		b.Seats = seats
		return err
	})
```

- `n := len(seats)`: `sold` naik sebanyak jumlah kursi.
- `slices.Max(seats)`: cukup nomor terbesar yang dicek terhadap `quota`.
- `tx.Create(&rows)` dengan slice: GORM membuat **satu** `INSERT` berisi semua kursi. Kalau satu kursi bentrok dengan UNIQUE, seluruh `INSERT` gagal, lalu seluruh transaksi ROLLBACK.

## Langkah 11: jalankan dan coba

Event "Teater Keluarga" (id 22, kuota 40). Seseorang sudah memesan kursi 22:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/22/bookings` `{"seats":[20,21,22,23]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `GET /events/22/seats` | 200 | `{"event_id":22,"taken":[22]}` |
| `POST /events/22/bookings` `{"seats":[30,31,32,33]}` | 201 | `{"id":176,"event_id":22,"quantity":4,"seats":[30,31,32,33],...}` |
| `POST /events/22/bookings` `{"seats":[5,5]}` | 400 | `{"error":{"code":"validation_failed","fields":{"seats":"unique"},...}}` |
| `POST /events/22/bookings` `{"seats":[]}` | 400 | `{"error":{"code":"validation_failed","fields":{"seats":"min=1"},...}}` |
| `POST /events/22/bookings` `{"seats":[39,40,41]}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |

Baris pertama dan kedua adalah buktinya: permintaan empat kursi ditolak, dan kursi 20, 21, 23 **tidak** ikut terpesan. Yang terisi tetap hanya kursi 22. Setelah semuanya, event 22 menunjukkan `"sold":5` (kursi 22 + empat kursi 30 sampai 33).

## Langkah 11: idenya, deadlock

Sekarang satu transaksi bisa memegang beberapa kursi. Bayangkan A memesan `[1,2]` dan B memesan `[2,1]` di saat yang sama. Kalau setiap transaksi memegang kursi satu per satu sesuai urutan dari client, bisa terjadi **deadlock**: dua transaksi saling menunggu selamanya.

```anim
{
  "title": "Deadlock: dua transaksi saling menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "A: [1,2]"},
    {"id": "s1", "label": "kursi 1"},
    {"id": "s2", "label": "kursi 2"},
    {"id": "b", "label": "B: [2,1]"}
  ],
  "edges": [
    {"from": "a", "to": "s1", "id": "a1", "label": "pegang"},
    {"from": "b", "to": "s2", "id": "b2", "label": "pegang"},
    {"from": "a", "to": "s2", "id": "a2", "label": "tunggu B"},
    {"from": "b", "to": "s1", "id": "b1", "label": "tunggu A"},
    {"from": "b", "to": "b", "id": "kill", "label": "dibatalkan: 500"}
  ],
  "steps": [
    {"nodes": ["a", "s1"], "edges": ["a1"], "token": {"edge": "a1", "label": "A"}, "text": "A menyimpan kursi 1 lebih dulu, dan memegangnya sampai COMMIT."},
    {"nodes": ["b", "s2"], "edges": ["b2"], "token": {"edge": "b2", "label": "B"}, "text": "B menyimpan kursi 2 lebih dulu, dan memegangnya sampai COMMIT."},
    {"nodes": ["a", "s2"], "edges": ["a2"], "token": {"edge": "a2", "label": "A"}, "text": "A ingin kursi 2, tapi B memegangnya. A menunggu B selesai."},
    {"nodes": ["b", "s1"], "edges": ["b1"], "token": {"edge": "b1", "label": "B"}, "text": "B ingin kursi 1, tapi A memegangnya. B menunggu A selesai. Keduanya menunggu selamanya."},
    {"nodes": ["b"], "edges": ["kill"], "text": "Setelah sekitar 1 detik PostgreSQL mendeteksinya dan membatalkan salah satu transaksi: deadlock detected, client mendapat 500."}
  ]
}
```

## Langkah 11: deadlock sungguhan

Kami mencobanya di folder `try-deadlock` (bukan bagian dari langkah): kursi disimpan dulu satu per satu sesuai urutan client, baru `sold` ditambah. 200 pasang request berlawanan urutan (`[1,2]` dan `[2,1]`, `[3,4]` dan `[4,3]`, dan seterusnya) dikirim bersamaan:

```text
    200 201
    198 409
      2 500
```

Log PostgreSQL untuk salah satu `500`:

```text
ERROR:  deadlock detected
DETAIL:  Process 232365 waits for ShareLock on transaction 34656; blocked by process 232357.
	Process 232357 waits for ShareLock on transaction 34653; blocked by process 232365.
```

- `200 201`: dari setiap pasang, satu menang.
- `198 409`: yang kalah ditolak dengan rapi, `seat_taken`.
- `2 500`: dua request terjebak deadlock. PostgreSQL membatalkan salah satu transaksinya, dan client menerima error server.

## Langkah 11: idenya, urutan yang sama

Kode langkah 11 tidak memegang kursi lebih dulu. Ia **selalu** mengubah baris event dulu (`UPDATE events ...`), baru menyimpan kursi:

```anim
{
  "title": "Semua transaksi mengunci baris event dulu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "A: [1,2]"},
    {"id": "ev", "label": "baris event"},
    {"id": "st", "label": "kursi 1 dan 2"},
    {"id": "b", "label": "B: [2,1]"}
  ],
  "edges": [
    {"from": "a", "to": "ev", "id": "ae", "label": "UPDATE: dapat"},
    {"from": "b", "to": "ev", "id": "be", "label": "UPDATE: tunggu"},
    {"from": "a", "to": "st", "id": "as", "label": "INSERT, COMMIT"},
    {"from": "b", "to": "st", "id": "bs", "label": "INSERT: 23505"},
    {"from": "b", "to": "b", "id": "bx", "label": "ROLLBACK, 409"}
  ],
  "steps": [
    {"nodes": ["a", "ev"], "edges": ["ae"], "token": {"edge": "ae", "label": "A"}, "text": "A mengubah baris event lebih dulu (sold + 2). Baris event sekarang dikunci A."},
    {"nodes": ["b", "ev"], "edges": ["be"], "token": {"edge": "be", "label": "B"}, "text": "B juga mulai dari baris event, dan menunggu di sana. B belum memegang kursi apa pun."},
    {"nodes": ["a", "st"], "edges": ["as"], "token": {"edge": "as", "label": "A"}, "text": "A menyimpan kursi 1 dan 2 tanpa gangguan, lalu COMMIT."},
    {"nodes": ["b", "st"], "edges": ["bs"], "token": {"edge": "bs", "label": "B"}, "text": "B mendapat baris event, lalu mencoba menyimpan kursinya: UNIQUE menolak."},
    {"nodes": ["b"], "edges": ["bx"], "text": "B ROLLBACK dan menerima 409 seat_taken. Tidak ada yang saling menunggu, jadi tidak ada deadlock."}
  ]
}
```

Aturan umumnya: **kalau beberapa transaksi mengunci beberapa baris, kunci dengan urutan yang sama.**

## Langkah 11: kode kita aman dari deadlock

Percobaan yang sama (200 pasang request berlawanan urutan) dengan kode langkah 11:

```text
    200 201
    200 409
```

Tidak ada `500`. Dari setiap pasang, satu menang dan satu ditolak dengan rapi. Siapa yang pertama mengubah baris event, dia yang lanjut. Yang lain menunggu di baris event, sebelum memegang kursi apa pun.

| Kode | Urutan mengunci | 200 pasang berlawanan |
| --- | --- | --- |
| `try-deadlock` | kursi dulu, sesuai urutan client | 2 kali `500` (deadlock) |
| langkah 11 | baris event dulu, baru kursi | 0 kali `500` |

## Langkah 11: tapi masih ada kekurangan

Event "Konser Kecil" punya 10 kursi. Satu orang memesan semuanya, lalu pergi tanpa membayar:

```text
{"id":1547,"event_id":28,"quantity":10,"seats":[1,2,3,4,5,6,7,8,9,10],...}
```

Pembeli berikutnya:

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

Konsernya **habis**, padahal belum ada satu rupiah pun yang masuk. Booking kita langsung dianggap final, tanpa pembayaran dan tanpa batas waktu. Siapa pun bisa mengunci semua kursi selamanya.

**Sekarang API kita bisa** memesan beberapa kursi sekaligus: semuanya didapat, atau tidak ada yang terpesan.

## Langkah 12: kursi ditahan, menunggu dibayar

Di langkah ini kamu akan memberi setiap booking **status** dan **batas waktu bayar**.

**Masalah:** booking langsung final, jadi kursi bisa dikunci tanpa pernah dibayar.

**Kegunaan:** begitulah cara kerja situs tiket sungguhan. Setelah memilih kursi, kursinya **ditahan** untuk kamu selama beberapa menit (status `pending`). Kalau dibayar, statusnya menjadi `paid`. Kalau tidak, kursinya dilepas untuk orang lain. Di langkah ini kita membuat bagian "ditahan" dulu.

| Status | Artinya | Kursinya |
| --- | --- | --- |
| `pending` | menunggu dibayar sampai `expires_at` | ditahan untuk pembeli ini |
| `paid` | sudah dibayar | milik pembeli ini |

## Langkah 12: idenya, masa tahan

```anim
{
  "title": "Masa tahan satu booking",
  "layout": "flow",
  "nodes": [
    {"id": "new", "label": "booking dibuat", "sub": "09:56:35"},
    {"id": "hold", "label": "pending", "sub": "kursi 20, 21 ditahan"},
    {"id": "exp", "label": "expires_at", "sub": "09:56:55"},
    {"id": "after", "label": "sesudahnya", "sub": "kursi dilepas?"}
  ],
  "edges": [
    {"from": "new", "to": "hold"},
    {"from": "hold", "to": "exp", "label": "20 detik"},
    {"from": "exp", "to": "after", "dashed": true}
  ],
  "steps": [
    {"nodes": ["new"], "text": "Pembeli memesan kursi 20 dan 21. Service mencatat jam sekarang, lalu menambah lama penahanan (di percobaan ini 20 detik)."},
    {"nodes": ["new", "hold"], "edges": ["new>hold"], "text": "Booking disimpan dengan status pending. Kursinya sudah ada di tabel seats, jadi orang lain mendapat 409 seat_taken."},
    {"nodes": ["hold", "exp"], "edges": ["hold>exp"], "text": "Batas waktu bayar disimpan di kolom expires_at. Sampai jam itu, pembeli boleh membayar."},
    {"nodes": ["exp", "after"], "edges": ["exp>after"], "text": "Setelah expires_at lewat, kursinya seharusnya kembali kosong. Di langkah ini belum ada yang melakukannya: kita lihat akibatnya di akhir langkah."}
  ]
}
```

## Langkah 12: migration

```sql
-- +goose Up
-- booking lama (dibuat sebelum ada hold) dianggap sudah lunas
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- booking baru mulai sebagai pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- batas waktu bayar; NULL untuk booking lama
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
```

Perhatikan trik dua baris pertama. Kolom baru diisi `'paid'` untuk semua booking yang **sudah ada** (dibuat sebelum ada fitur bayar, jadi dianggap lunas). Lalu nilai bawaannya diganti `'pending'` untuk booking **baru**.

| Booking | `status` | `expires_at` |
| --- | --- | --- |
| lama, sebelum migration | `paid` | `NULL` |
| baru, sesudah migration | `pending` | jam dibuat + lama tahan |

## Langkah 12: config

Lama penahanan diatur di config:

Di `config.yaml`: tambah 2 baris.

**Lokasi:** bagian `booking:` · sisipkan setelah baris 5

**Sesudah**

```yaml:add=3-4
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # paling banyak 20 koneksi ke PostgreSQL sekaligus
booking:
  hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
```

Di `internal/config/config.go`: tambah 5 baris.

**Lokasi:** struct `DatabaseConfig` dan struct `BookingConfig` · sisipkan setelah baris 24

**Sesudah**

```go:add=3-6
	DSN          string `mapstructure:"dsn"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

type BookingConfig struct {
	HoldTTL time.Duration `mapstructure:"hold_ttl"` // "10m" otomatis menjadi 10 * time.Minute
}
```

**Lokasi:** method `Config.Validate` · sisipkan setelah baris 59

**Sesudah**

```go:add=3
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```

Viper mengubah teks `"10m"` menjadi `time.Duration` 10 menit secara otomatis.

## Langkah 12: model

Model booking mendapat dua field:

Di `internal/model/booking.go`: tambah 8 baris, ubah 5 baris.

**Lokasi:** bagian `const` baru dan struct `Booking` · baris 8–14

**Sebelum**

```go:del=5-9
)

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int     `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
	CreatedAt time.Time `json:"created_at"`
}
```

**Sesudah**

```go:add=3-8,11-17
)

// Status booking
const (
	StatusPending = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
	StatusPaid    = "paid"
)

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	Quantity  int        `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int      `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
	Status    string     `json:"status"`
	ExpiresAt *time.Time `json:"expires_at"` // batas waktu bayar; nil untuk booking lama
	CreatedAt time.Time  `json:"created_at"`
}
```

`ExpiresAt` berupa pointer (`*time.Time`), karena booking lama tidak punya batas waktu (`NULL` di database, `null` di JSON).

## Langkah 12: service mengisi batas waktu

```go
// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
	holdTTL  time.Duration // berapa lama kursi ditahan sebelum dibayar
}

func NewBookingService(bookings repository.BookingRepository, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, holdTTL: cfg.HoldTTL}
}

// Book: booking baru berstatus pending, dan kursinya ditahan sampai ExpiresAt
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
	err := s.bookings.Book(ctx, &b, in.Seats)
	return b, err
}
```

Service yang menentukan aturan bisnis "pending selama `holdTTL`". Repository hanya menyimpan: `Book` sekarang menerima `*model.Booking` yang sudah diisi service, lalu melengkapi `ID` dan `Quantity`.

## Langkah 12: Get di repository

Repository juga mendapat `Get` untuk route baru `GET /bookings/:id`:

Di `internal/repository/booking.go`: tambah 15 baris.

**Lokasi:** method `BookingGorm.Get` baru · sisipkan setelah baris 79

**Sesudah**

```go:add=3-17
}

// Get: satu booking beserta nomor kursinya
func (r *BookingGorm) Get(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).First(&b, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return b, model.ErrNotFound
	}
	if err != nil {
		return b, err
	}
	err = r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("booking_id = ?", id).Order("seat_no").Pluck("seat_no", &b.Seats).Error
	return b, err
}

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
```

`Pluck("seat_no", &b.Seats)` mengambil satu kolom saja dari tabel `seats` ke dalam slice.

## Langkah 12: jalankan dan coba (1/2)

Kita mulai dari database baru. Dengan kode langkah 11, tiga booking dibuat di Konser Senja: kursi `[1,2]`, `[5]`, dan `[10,11,12]`. Lalu server langkah 12 dinyalakan:

```text
2026/12/30 09:56:34 migrate: OK    up 00006_add_booking_hold.sql (13.55ms)
```

```sql
SELECT status, count(*), count(expires_at) AS with_expiry FROM bookings GROUP BY status;
```

```text
 status | count | with_expiry
--------+-------+-------------
 paid   |     3 |           0
```

Ketiga booking lama menjadi `paid` tanpa batas waktu (`with_expiry` 0), sesuai rencana di migration.

## Langkah 12: jalankan dan coba (2/2)

Supaya tidak perlu menunggu 10 menit, server dijalankan dengan kursi ditahan 20 detik:

```bash
APP_BOOKING_HOLD_TTL=20s go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[20,21]}` | 201 | `{"id":4,...,"seats":[20,21],"status":"pending","expires_at":"2026-12-30T09:56:55.82799294+07:00","created_at":"2026-12-30T09:56:35.830078416+07:00"}` |
| `GET /bookings/4` | 200 | `{"id":4,...,"seats":[20,21],"status":"pending","expires_at":"2026-12-30T09:56:55.827992+07:00",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[1,2],"status":"paid","expires_at":null,...}` |
| `GET /bookings/99` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

- Booking 4 dibuat pukul 09:56:35, dan `expires_at` 20 detik kemudian: 09:56:55.
- Booking 1 (lama) `paid` dengan `"expires_at":null`.

Config yang salah ditolak, seperti di langkah 4:

```text
$ APP_BOOKING_HOLD_TTL=0s ./app
2026/12/30 09:57:01 config: invalid config:
booking.hold_ttl must be at least 1s (got 0s)
exit=1
```

## Langkah 12: tapi masih ada kekurangan

Kita tunggu 25 detik, sampai batas waktunya lewat (jam menunjukkan 09:57:00), lalu cek lagi:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/4` | 200 | `{"id":4,...,"seats":[20,21],"status":"pending","expires_at":"2026-12-30T09:56:55.827992+07:00",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[1,2,5,10,11,12,20,21]}` |
| `POST /events/1/bookings` `{"seats":[21]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |

Batas waktunya sudah lewat, tapi booking 4 masih `pending`, kursi 20 dan 21 masih terisi, dan pembeli lain ditolak. `expires_at` hanya **tulisan**. Tidak ada yang bertindak saat waktunya habis.

**Sekarang API kita bisa** mencatat bahwa sebuah booking sedang menunggu dibayar, dan sampai kapan.

## Langkah 13: worker yang melepas kursi

Di langkah ini kamu akan membuat **worker**: kode yang berjalan sendiri di belakang layar setiap beberapa detik, untuk melepas kursi dari booking yang lewat waktu.

**Masalah:** booking yang lewat batas waktu tetap menahan kursinya.

**Kegunaan:** tidak semua pekerjaan dipicu oleh request. Melepas kursi harus terjadi walaupun tidak ada yang membuka API. Di Go, cukup sebuah **goroutine** dengan **ticker** (jam yang berdetak setiap sekian detik). Contoh lain pekerjaan worker: mengirim email antrean, membersihkan data lama, mengecek pembayaran yang menggantung.

Seberapa sering worker bekerja diatur di config:

Di `config.yaml`: tambah 1 baris.

**Lokasi:** bagian `booking:` · sisipkan setelah baris 7

**Sesudah**

```yaml:add=3
booking:
  hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
  expire_every: 30s # seberapa sering worker mencari booking yang kedaluwarsa
```

`StatusExpired = "expired"` ditambahkan di `model`, dan `ExpireEvery` di `BookingConfig` (dengan cek `>= 1s`).

## Langkah 13: idenya, satu putaran worker

```anim
{
  "title": "Setiap detak ticker, worker melepas booking yang lewat waktu",
  "layout": "sequence",
  "nodes": [
    {"id": "t", "label": "ticker", "sub": "setiap 30 detik"},
    {"id": "w", "label": "worker"},
    {"id": "db", "label": "PostgreSQL"}
  ],
  "edges": [
    {"from": "t", "to": "w", "id": "tick", "label": "detak"},
    {"from": "w", "to": "db", "id": "find", "label": "cari pending yang lewat"},
    {"from": "db", "to": "w", "id": "list", "label": "booking 4", "dashed": true},
    {"from": "w", "to": "db", "id": "rel", "label": "sold - 2, hapus kursi, expired"},
    {"from": "w", "to": "w", "id": "wait", "label": "tunggu detak berikutnya"}
  ],
  "steps": [
    {"nodes": ["t", "w"], "edges": ["tick"], "token": {"edge": "tick", "label": "⏰"}, "text": "Ticker mengirim sinyal ke worker setiap ExpireEvery. Tidak ada request yang terlibat."},
    {"nodes": ["w", "db"], "edges": ["find"], "token": {"edge": "find", "label": "?"}, "text": "Worker mencari booking berstatus pending yang expires_at-nya sudah lewat."},
    {"nodes": ["db", "w"], "edges": ["list"], "token": {"edge": "list", "label": "4"}, "text": "PostgreSQL mengembalikan daftarnya, misalnya booking 4 dengan kursi 20 dan 21."},
    {"nodes": ["w", "db"], "edges": ["rel"], "token": {"edge": "rel", "label": "tx"}, "text": "Untuk setiap booking, dalam satu transaksi: sold dikurangi, kursinya dihapus, statusnya menjadi expired."},
    {"nodes": ["w"], "edges": ["wait"], "text": "Selesai. Worker diam sampai detak berikutnya, lalu mengulang dari awal."}
  ]
}
```

## Langkah 13: melepas booking yang lewat waktu

Di repository, versi paling sederhana dulu:

```go
// ExpireDue (versi sederhana): cari booking yang lewat waktu, lalu lepas satu per satu
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).
		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
	if err != nil {
		return 0, err
	}
	for _, b := range due {
		if err := r.release(ctx, b); err != nil {
			return 0, err
		}
	}
	return len(due), nil
}

// release: kembalikan tiket, hapus kursi, tandai expired; dalam satu transaksi.
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
		if err != nil {
			return err
		}
		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
			return err
		}
		return tx.Model(&b).Update("status", model.StatusExpired).Error
	})
}
```

- `ExpireDue` mencari semua booking `pending` yang `expires_at`-nya sudah lewat, lalu melepasnya satu per satu.
- `release`: kurangi `sold`, hapus kursinya, tandai `expired`, dalam satu transaksi.
- Urutannya sama dengan `Book`: baris event dulu, baru kursi. Ingat pelajaran deadlock di langkah 11.

## Langkah 13: worker Expirer

```go
// Expirer: pekerja di belakang layar yang melepas kursi dari booking yang tidak dibayar
type Expirer struct {
	bookings repository.BookingRepository
	every    time.Duration
}

func NewExpirer(bookings repository.BookingRepository, cfg config.BookingConfig) *Expirer {
	return &Expirer{bookings: bookings, every: cfg.ExpireEvery}
}

// Run bekerja setiap x.every, sampai ctx dibatalkan (saat server berhenti)
func (x *Expirer) Run(ctx context.Context) {
	ticker := time.NewTicker(x.every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done(): // server berhenti: keluar dari loop
			log.Println("expirer: stopped")
			return
		case <-ticker.C: // waktunya bekerja
			n, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
			} else if n > 0 {
				log.Printf("expirer: released %d booking(s)", n)
			}
		}
	}
}
```

- `time.NewTicker(x.every)` mengirim sinyal ke `ticker.C` setiap `every` (30 detik).
- `select` menunggu salah satu dari dua hal: sinyal ticker (kerjakan), atau `ctx.Done()` (diminta berhenti, keluar dari loop).
- Error tidak menghentikan worker. Ia mencatatnya, lalu mencoba lagi di detak berikutnya.

## Langkah 13: menyalakan worker di main.go

Di `cmd/api/main.go`: tambah 4 baris, ubah 1 baris.

**Lokasi:** bagian `import` · sisipkan setelah baris 15

**Sesudah**

```go:add=3
	"booking/internal/repository"
	"booking/internal/service"
	"booking/internal/worker"
)
```

**Lokasi:** fungsi `main` · baris 39–40

**Sebelum**

```go:del=3
	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(repository.NewBookingGorm(db), cfg.Booking))

	handler.JSONFieldNames()
```

**Sesudah**

```go:add=2,4-6
	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)
	go expirer.Run(context.Background()) // worker jalan sendiri di goroutine, di samping server

	handler.JSONFieldNames()
```

- `go expirer.Run(...)`: worker berjalan di goroutine sendiri, di samping server HTTP.
- `context.Background()` adalah context yang **tidak pernah** batal. Jadi cabang `ctx.Done()` di worker belum pernah terjadi. Kita kembali ke sini di langkah 14.

## Langkah 13: jalankan dan coba

Database yang sama dengan langkah 12. Server dijalankan dengan `APP_BOOKING_HOLD_TTL=10s APP_BOOKING_EXPIRE_EVERY=2s`. Booking 4 dari langkah 12 masih tertahan. Kita pesan kursi 30 dan 31, lalu menunggu 14 detik:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/4` | 200 | `{"id":4,...,"seats":[],"status":"expired",...}` |
| `POST /events/1/bookings` `{"seats":[30,31]}` | 201 | `{"id":6,...,"seats":[30,31],"status":"pending",...}` |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...,"sold":8,...}` |
| (14 detik kemudian) `GET /bookings/6` | 200 | `{"id":6,...,"seats":[],"status":"expired",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[1,2,5,10,11,12]}` |
| `GET /events/1` | 200 | `{"id":1,...,"sold":6,...}` |
| `POST /events/1/bookings` `{"seats":[21]}` | 201 | `{"id":7,...,"seats":[21],"status":"pending",...}` |

Log server (hanya baris dari worker):

```text
2026/12/30 09:57:04 expirer: released 1 booking(s)
2026/12/30 09:57:18 expirer: released 1 booking(s)
```

- Booking 4 (langkah 12) dilepas di putaran pertama, 2 detik setelah server jalan. Booking 6 dilepas setelah batas waktunya lewat.
- `sold` turun dari 8 ke 6, dan yang tersisa hanya kursi milik booking yang sudah `paid`.
- Kursi 21, yang di langkah 12 ditolak, sekarang bisa dipesan. (Id 5 terlewat karena dipakai booking yang ditolak di langkah 12.)

## Langkah 13: tapi masih ada kekurangan (1/2)

Apa yang terjadi saat server dimatikan, misalnya saat deploy versi baru, ketika ada request yang **sedang** diproses? Supaya request-nya pasti sedang berjalan, `psql` memegang baris event 1 selama 5 detik (seperti percobaan di langkah 6):

```sql
BEGIN;
SELECT id FROM events WHERE id = 1 FOR UPDATE;
SELECT pg_sleep(5);
COMMIT;
```

Setengah detik kemudian, pembeli memesan kursi 40. Request-nya menunggu baris event. Satu detik kemudian, server dimatikan dengan Ctrl+C (sinyal `SIGINT`):

```bash
curl -sS -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings \
  -H 'Content-Type: application/json' -d '{"seats":[40]}'
```

## Langkah 13: tapi masih ada kekurangan (2/2)

Hasil curl:

```text
curl: (52) Empty reply from server
 [000]
```

```text
server exit=130
```

Tiga hitungan dari `psql` (`SELECT count(*)`): booking sebelum percobaan, booking sesudahnya, dan kursi 40:

```text
 bookings_before
-----------------
               6

 bookings_after
----------------
              6

 seat_40
---------
       0
```

- `Empty reply from server` dan status `[000]`: server mati di tengah request, tanpa jawaban apa pun. Pembeli tidak tahu apakah kursi 40 miliknya.
- `exit=130` artinya program dihentikan paksa oleh sinyal, bukan selesai dengan rapi.
- Jumlah booking tetap 6 dan kursi 40 kosong: PostgreSQL membatalkan transaksinya karena koneksinya putus. Datanya selamat berkat transaksi, tapi pembelinya tidak mendapat jawaban.
- Log server tidak berisi apa pun setelah Ctrl+C. Worker juga dimatikan di tengah jalan, tanpa sempat menulis `expirer: stopped`.

**Sekarang API kita bisa** melepas kursi yang tidak dibayar secara otomatis.

## Langkah 14: graceful shutdown

Di langkah ini kamu akan membuat server dan worker berhenti **dengan rapi** saat dimatikan.

**Masalah:** Ctrl+C atau deploy memutus request yang sedang berjalan, dan worker mati di tengah pekerjaan.

**Kegunaan:** **graceful shutdown** artinya mematikan server dengan sopan (penjelasan lengkap ada di [Golang Gin: Server](#gin--server)). Urutannya:

| No | Yang terjadi | Kenapa |
| --- | --- | --- |
| 1 | sinyal berhenti diterima | Ctrl+C (`SIGINT`) atau platform yang mematikan app (`SIGTERM`) |
| 2 | berhenti menerima request baru | tidak ada pekerjaan baru yang dimulai |
| 3 | tunggu request yang sedang berjalan | setiap pembeli mendapat jawaban |
| 4 | minta worker berhenti, lalu tunggu | worker selesai dengan putaran yang sedang ia kerjakan |
| 5 | program selesai | tidak ada yang terputus |

## Langkah 14: idenya, urutan berhenti

```anim
{
  "title": "Urutan berhenti: server dan worker",
  "layout": "sequence",
  "nodes": [
    {"id": "os", "label": "sinyal", "sub": "Ctrl+C"},
    {"id": "main", "label": "main"},
    {"id": "srv", "label": "server"},
    {"id": "wk", "label": "worker"}
  ],
  "edges": [
    {"from": "os", "to": "main", "id": "sig", "label": "SIGINT: ctx batal"},
    {"from": "main", "to": "wk", "id": "stop", "label": "ctx.Done()"},
    {"from": "main", "to": "srv", "id": "shut", "label": "Shutdown"},
    {"from": "srv", "to": "srv", "id": "drain", "label": "selesaikan request"},
    {"from": "srv", "to": "main", "id": "done", "label": "selesai", "dashed": true},
    {"from": "wk", "to": "main", "id": "wdone", "label": "wg.Wait() lewat", "dashed": true}
  ],
  "steps": [
    {"nodes": ["os", "main"], "edges": ["sig"], "token": {"edge": "sig", "label": "SIGINT"}, "text": "signal.NotifyContext menangkap Ctrl+C. Program tidak langsung mati: ctx dibatalkan."},
    {"nodes": ["main", "wk"], "edges": ["stop"], "token": {"edge": "stop", "label": "ctx"}, "text": "Worker memakai ctx yang sama. select-nya melihat ctx.Done(), lalu keluar dari loop."},
    {"nodes": ["main", "srv"], "edges": ["shut"], "token": {"edge": "shut", "label": "stop"}, "text": "main memanggil srv.Shutdown: berhenti menerima koneksi baru."},
    {"nodes": ["srv"], "edges": ["drain"], "text": "Request yang sedang berjalan dibiarkan selesai, paling lama 10 detik."},
    {"nodes": ["srv", "main"], "edges": ["done"], "token": {"edge": "done", "label": "ok"}, "text": "Shutdown kembali setelah request terakhir menjawab."},
    {"nodes": ["wk", "main"], "edges": ["wdone"], "token": {"edge": "wdone", "label": "ok"}, "text": "wg.Wait() memastikan worker sudah keluar. Baru sekarang program selesai."}
  ]
}
```

## Langkah 14: main.go

```go
	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	bookings.Register(r)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { expirer.Run(ctx) }) // worker berhenti sendiri saat ctx batal

	go func() {
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	log.Println("shutting down...")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil { // tunggu request yang sedang berjalan
		log.Printf("shutdown: %v", err)
	}
	wg.Wait() // tunggu worker selesai
	log.Println("stopped")
}
```

## Langkah 14: membaca kodenya

| Bagian | Gunanya |
| --- | --- |
| `signal.NotifyContext(...)` | `ctx` dibatalkan saat `SIGINT` atau `SIGTERM` datang |
| `wg.Go(func() { expirer.Run(ctx) })` | worker jalan di goroutine dan dicatat di `WaitGroup` (Go 1.25 ke atas) |
| `go func() { srv.ListenAndServe() }()` | server jalan di goroutine, supaya `main` bisa menunggu sinyal |
| `<-ctx.Done()` | `main` diam di sini sampai ada sinyal |
| `srv.Shutdown(shutdownCtx)` | berhenti menerima request baru, tunggu yang sedang berjalan, paling lama 10 detik |
| `wg.Wait()` | tunggu worker keluar |

`gin.Engine` diberikan ke `http.Server` sebagai `Handler`. `r.Run` tidak bisa dipakai lagi, karena `r.Run` tidak punya cara untuk berhenti dengan rapi.

## Langkah 14: jalankan dan coba

Percobaan yang sama persis dengan akhir langkah 13: `psql` memegang event 1 selama 5 detik, pembeli memesan kursi 40, lalu Ctrl+C satu detik kemudian.

```text
{"id":8,"event_id":1,"quantity":1,"seats":[40],"status":"pending",...,"created_at":"2026-12-30T09:57:33.70136333+07:00"} [201]
real 4.52s
```

```text
server exit=0
```

Log server (tanpa baris peringatan `[GIN-debug]`):

```text
2026/12/30 09:57:30 shutting down...
2026/12/30 09:57:30 expirer: stopped
2026/12/30 09:57:33 /home/jason/golang-development/dari-nol-wip/booking-v2/run/step14/internal/repository/booking.go:41 SLOW SQL >= 200ms
[4508.215ms] [rows:1] UPDATE "events" SET "sold"=sold + 1 WHERE id = 1 AND sold + 1 <= quota AND 40 <= quota
[GIN] 2026/12/30 - 09:57:33 | 201 |    4.51s |       127.0.0.1 | POST     "/events/1/bookings"
2026/12/30 09:57:33 stopped
```

## Langkah 14: membaca hasilnya

| Jam | Kejadian |
| --- | --- |
| 09:57:30 | Ctrl+C: `shutting down...`, worker langsung keluar (`expirer: stopped`) |
| 09:57:30 sampai 09:57:33 | server tidak menerima request baru, tapi request kursi 40 tetap ditunggu |
| 09:57:33 | psql selesai, `UPDATE` jalan (GORM mencatatnya `SLOW SQL`, 4,5 detik menunggu kunci), pembeli mendapat `201` |
| 09:57:33 | baru setelah itu `stopped`, program keluar dengan `exit=0` |

Bandingkan dengan langkah 13: pembeli yang sama sekarang mendapat jawaban `201` dan booking 8, bukan `Empty reply`.

## Langkah 14: tapi masih ada kekurangan (1/2)

Di production biasanya ada **dua server atau lebih** di belakang load balancer, supaya tetap jalan kalau satu mati. Setiap server menjalankan worker-nya sendiri. Kita coba: dua server (port 18080 dan 18081, keduanya `APP_BOOKING_HOLD_TTL=20s APP_BOOKING_EXPIRE_EVERY=1s`), event berkuota 1000, 30 booking sudah dibayar (diubah lewat `psql` menjadi `paid`), dan 500 booking `pending` yang akan lewat waktu bersamaan:

```text
 status  | count
---------+-------
 paid    |    30
 pending |   500
```

Setelah 30 detik, jumlah booking yang dilepas menurut log masing-masing server:

```text
A released: 363
B released:
```

## Langkah 14: tapi masih ada kekurangan (2/2)

Log server B penuh dengan error, setiap detik:

```text
2026/12/29 15:31:02 expirer: violates check constraint: ERROR: new row for relation "events" violates check constraint "events_sold_check" (SQLSTATE 23514)
2026/12/29 15:31:03 expirer: violates check constraint: ERROR: new row for relation "events" violates check constraint "events_sold_check" (SQLSTATE 23514)
```

```text
 sold | seats_taken
------+-------------
    0 |          66
```

```text
 status  | count
---------+-------
 expired |   464
 paid    |    30
 pending |    36
```

Kacau. Kedua worker menemukan booking yang sama dan sama-sama mengurangi `sold`. Hasilnya `sold` menjadi 0 padahal 66 kursi masih terisi (30 di antaranya sudah dibayar!). Lalu `CHECK` dari langkah 9 menolak `sold` menjadi minus, sehingga 36 booking tidak pernah bisa dilepas, dan log terus berisi error setiap detik.

**Sekarang API kita bisa** berhenti dengan rapi: request yang sedang berjalan selesai, worker berhenti, baru program keluar.

## Langkah 15: FOR UPDATE SKIP LOCKED

Di langkah ini kamu akan membuat beberapa worker membagi pekerjaan tanpa pernah memproses booking yang sama.

**Masalah:** dua worker melepas booking yang sama, dan `sold` dikurangi dua kali.

**Kegunaan:** di langkah 13, worker membaca daftar booking **tanpa kunci**, lalu baru melepasnya. Di antara membaca dan melepas, worker lain membaca daftar yang sama. Masalah yang sama dengan langkah 5, sekarang di worker.

Solusinya `SELECT ... FOR UPDATE SKIP LOCKED`:

| Bagian | Artinya |
| --- | --- |
| `FOR UPDATE` | kunci baris booking yang diambil, seperti langkah 6 |
| `SKIP LOCKED` | baris yang sedang dikunci transaksi lain **dilewati**, bukan ditunggu |

Seperti dua kasir yang mengambil nomor antrean: yang sudah dipanggil kasir satu tidak akan dipanggil kasir dua.

## Langkah 15: idenya

```anim
{
  "title": "Dua worker membagi booking dengan SKIP LOCKED",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "worker A"},
    {"id": "db", "label": "booking lewat waktu", "sub": "500 baris"},
    {"id": "b", "label": "worker B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ta", "label": "ambil 100, kunci"},
    {"from": "b", "to": "db", "id": "tb", "label": "lewati yang terkunci"},
    {"from": "db", "to": "b", "id": "gb", "label": "100 yang lain", "dashed": true},
    {"from": "a", "to": "db", "id": "ca", "label": "lepas, COMMIT"},
    {"from": "b", "to": "db", "id": "cb", "label": "lepas, COMMIT"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ta"], "token": {"edge": "ta", "label": "A"}, "text": "Worker A mengambil 100 booking pertama dan menguncinya dengan FOR UPDATE."},
    {"nodes": ["b", "db"], "edges": ["tb"], "token": {"edge": "tb", "label": "B"}, "text": "Worker B mencari di saat yang sama. SKIP LOCKED membuatnya melewati 100 baris yang dipegang A, tanpa menunggu."},
    {"nodes": ["db", "b"], "edges": ["gb"], "token": {"edge": "gb", "label": "100"}, "text": "B mendapat 100 booking berikutnya. Tidak ada satu pun yang sama dengan milik A."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A melepas kursinya dan COMMIT. Booking-nya sekarang expired, jadi tidak akan terambil lagi."},
    {"nodes": ["b", "db"], "edges": ["cb"], "token": {"edge": "cb", "label": "B"}, "text": "B juga selesai. Setiap booking dilepas tepat satu kali, dan sold dikurangi tepat satu kali."}
  ]
}
```

Kenapa tidak cukup `FOR UPDATE` saja? Tanpa `SKIP LOCKED`, worker B **menunggu** 100 baris milik A, lalu mendapati semuanya sudah `expired`. Aman, tapi B membuang waktu menunggu, dan kedua worker selalu mengerjakan baris yang sama.

## Langkah 15: ExpireDue versi baru

Di `internal/repository/booking.go`: tambah 15 baris, ubah 14 baris, hapus 7 baris.

**Lokasi:** method `BookingGorm.ExpireDue`, method `BookingGorm.release`, fungsi `release` · baris 105–134

**Sebelum**

```go:del=3,6-7,10-14,19,21-32
}

// ExpireDue (versi sederhana): cari booking yang lewat waktu, lalu lepas satu per satu
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).
		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
	if err != nil {
		return 0, err
	}
	for _, b := range due {
		if err := r.release(ctx, b); err != nil {
			return 0, err
		}
	}
	return len(due), nil
}

// release: kembalikan tiket, hapus kursi, tandai expired; dalam satu transaksi.
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
		if err != nil {
			return err
		}
		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
			return err
		}
		return tx.Model(&b).Update("status", model.StatusExpired).Error
	})
}
```

**Sesudah**

```go:add=3-5,8-22,29,31-40
}

// ExpireDue mengambil paling banyak 100 booking yang lewat waktu, lalu melepasnya, dalam satu transaksi.
// FOR UPDATE SKIP LOCKED: baris yang sedang dikunci worker lain dilewati, jadi dua worker
// tidak pernah memproses booking yang sama, dan tidak saling menunggu.
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
			Where("status = ? AND expires_at < ?", model.StatusPending, now).
			Order("event_id, id"). // event dikunci urut dari id kecil: dua worker tidak saling deadlock
			Limit(100).Find(&due).Error
		if err != nil {
			return err
		}
		for _, b := range due {
			if err := release(tx, b); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		return 0, err
	}
	return len(due), nil
}

// release: kembalikan tiket, hapus kursi, tandai expired.
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func release(tx *gorm.DB, b model.Booking) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", model.StatusExpired).Error
}
```

- Mencari dan melepas sekarang terjadi di **satu transaksi**, jadi kuncinya dipegang sampai semua booking itu selesai dilepas.
- `release` sekarang menerima `tx`, bukan membuka transaksi sendiri.

## Langkah 15: Limit dan Order

| Bagian | Gunanya |
| --- | --- |
| `Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"})` | `FOR UPDATE SKIP LOCKED` di akhir `SELECT` |
| `Limit(100)` | paling banyak 100 booking per putaran, supaya transaksinya tidak terlalu lama; sisanya diambil di putaran berikutnya |
| `Order("event_id, id")` | semua worker mengunci dengan urutan yang sama (pelajaran langkah 11) |

## Langkah 15: jalankan dan coba

Percobaan yang sama persis: dua server, 30 booking `paid`, 500 booking `pending` yang lewat waktu bersamaan.

```text
A released: 355
B released: 145
```

```text
 sold | seats_taken
------+-------------
   30 |          30
```

```text
 status  | count
---------+-------
 expired |   500
 paid    |    30
```

- 355 + 145 = 500: setiap booking dilepas tepat sekali, dibagi oleh dua worker.
- `sold` sama dengan jumlah kursi terisi (30, milik booking yang sudah dibayar).
- Tidak ada satu pun error di log.

## Langkah 15: log kedua server

Potongan log server A dan B, perhatikan jamnya:

```text
2026/12/29 15:32:09 expirer: released 100 booking(s)
2026/12/29 15:32:14 expirer: released 4 booking(s)
2026/12/29 15:32:15 expirer: released 100 booking(s)
```

```text
2026/12/29 15:32:14 expirer: released 15 booking(s)
2026/12/29 15:32:15 expirer: released 34 booking(s)
2026/12/29 15:32:16 expirer: released 96 booking(s)
```

Pada detik yang sama (15:32:14 dan 15:32:15), kedua server bekerja bersamaan, tapi masing-masing mendapat booking yang berbeda. Tidak ada yang menunggu yang lain.

## Langkah 15: tapi masih ada kekurangan

Kursi sekarang ditahan dan dilepas dengan benar. Tapi pembeli yang **ingin** membayar tidak bisa:

```bash
curl -i -X POST localhost:8080/bookings/1/pay
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 18

404 page not found
```

Belum ada cara membayar. Setiap booking pasti berakhir `expired`.

**Sekarang API kita bisa** menjalankan banyak server sekaligus, dan worker-nya membagi pekerjaan tanpa bentrok.

## Langkah 16: membayar booking (simulasi)

Di langkah ini kamu akan membuat `POST /bookings/:id/pay`, yang mengubah booking menjadi `paid`.

**Masalah:** tidak ada cara membayar, jadi setiap booking berakhir `expired`.

**Kegunaan:** kita mulai dengan **simulasi**: uangnya dianggap langsung diterima. Payment gateway sungguhan (layanan yang memproses kartu atau transfer, misalnya Midtrans atau Xendit) baru masuk di langkah 18. Yang penting sekarang: ada tabel pembayaran dan alurnya.

```sql
-- +goose Up
CREATE TABLE payments (
    id         BIGSERIAL PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    amount     BIGINT      NOT NULL,
    status     TEXT        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE payments;
```

```go
// Status pembayaran
const (
	PaymentSucceeded = "succeeded" // uang sudah diterima
)

// Payment: satu pembayaran untuk satu booking
type Payment struct {
	ID        int64     `json:"id"`
	BookingID int64     `json:"booking_id"`
	Amount    int64     `json:"amount"` // harga tiket x jumlah kursi, dalam rupiah
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
}

// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
var ErrNotPayable = errors.New("booking cannot be paid")
```

## Langkah 16: alur bayar

```anim
{
  "title": "POST /bookings/1/pay, versi simulasi",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request bayar", "sub": "booking 1"},
    {"id": "check", "label": "cek booking", "sub": "pending? belum lewat?"},
    {"id": "price", "label": "hitung total", "sub": "harga x kursi"},
    {"id": "save", "label": "simpan payment", "sub": "succeeded"},
    {"id": "paid", "label": "booking paid", "sub": "kursi milik pembeli"}
  ],
  "edges": [
    {"from": "req", "to": "check"},
    {"from": "check", "to": "price"},
    {"from": "price", "to": "save"},
    {"from": "save", "to": "paid"}
  ],
  "steps": [
    {"nodes": ["req"], "text": "Pembeli menekan Bayar untuk booking 1 (kursi 10 dan 11)."},
    {"nodes": ["req", "check"], "edges": ["req>check"], "text": "Booking harus masih pending dan expires_at belum lewat. Kalau tidak, jawabannya 409 not_payable."},
    {"nodes": ["check", "price"], "edges": ["check>price"], "text": "Total diambil dari harga event di database: 2 x 150000 = 300000. Tidak pernah dari request."},
    {"nodes": ["price", "save"], "edges": ["price>save"], "text": "Simulasi: pembayaran langsung disimpan dengan status succeeded."},
    {"nodes": ["save", "paid"], "edges": ["save>paid"], "text": "Booking diubah menjadi paid. Kursinya sekarang milik pembeli, worker tidak akan melepasnya."}
  ]
}
```

## Langkah 16: service Pay

```go
// Pay (versi sederhana): cek booking, "tarik" uangnya, lalu tandai lunas.
// Uangnya pura-pura: belum ada payment gateway sungguhan.
func (s *PaymentService) Pay(ctx context.Context, bookingID int64) (model.Payment, error) {
	// 1. booking harus masih pending dan belum lewat batas waktu
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, model.ErrNotPayable
	}
	// 2. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, err
	}
	// 3. simulasi: anggap uangnya langsung diterima
	p := model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	if err := s.payments.Create(ctx, &p); err != nil {
		return model.Payment{}, err
	}
	// 4. booking lunas
	return p, s.bookings.SetStatus(ctx, b.ID, model.StatusPaid)
}
```

- Booking hanya bisa dibayar kalau masih `pending` dan belum lewat `expires_at`.
- Total dihitung dari harga event dikali jumlah kursi. Harga **selalu** diambil dari database, tidak pernah dari request (client bisa saja mengirim harga palsu).
- `SetStatus` adalah method baru di `BookingRepository`. Handler-nya hanya `parseID`, panggil `Pay`, lalu `201`. `ErrNotPayable` dijawab `409 not_payable`.

## Langkah 16: jalankan dan coba (1/2)

Kita mulai dari database baru (tabel `payments` dibuat saat start):

```text
2026/12/30 10:07:48 migrate: OK    up 00007_create_payments.sql (9.69ms)
```

Mulai langkah ini, curl dijalankan dengan `-s -w ' [%{http_code}]\n'`, jadi status HTTP ikut tercetak di akhir, misalnya `[201]`.

Booking 1 berisi kursi 10 dan 11 di Konser Senja (2 x 150000):

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/1/pay` | 201 | `{"id":1,"booking_id":1,"amount":300000,"status":"succeeded",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[10,11],"status":"paid",...}` |
| `POST /bookings/1/pay` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |
| `POST /bookings/99/pay` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  1 |          1 | 300000 | succeeded
```

- `amount` 300000: dihitung server dari harga di database.
- Membayar lagi ditolak `409`, karena booking 1 sudah bukan `pending`.

## Langkah 16: jalankan dan coba (2/2)

Bagaimana kalau pembeli membayar **setelah** batas waktu, tapi worker belum sempat lewat? Server dijalankan dengan kursi ditahan 3 detik dan worker hanya setiap 1 menit:

```bash
APP_BOOKING_HOLD_TTL=3s APP_BOOKING_EXPIRE_EVERY=1m go run ./cmd/api
```

| Waktu | Request | Status | Response |
| --- | --- | --- | --- |
| 10:07:52 | `POST /events/1/bookings` `{"seats":[25]}` | 201 | `{"id":3,...,"status":"pending","expires_at":"2026-12-30T10:07:55.648297169+07:00",...}` |
| 10:07:56 | `POST /bookings/3/pay` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |

Booking 3 masih `pending` (worker belum berjalan), tapi `expires_at` 10:07:55 sudah lewat. Pengecekan `time.Now().After(*b.ExpiresAt)` di `Pay` menolaknya. Jadi kita tidak bergantung pada kapan worker lewat.

## Langkah 16: tapi masih ada kekurangan

Pembeli dengan sinyal lemah menekan tombol "Bayar" dua kali. Dua request untuk booking 2 (kursi 20) berangkat hampir bersamaan:

```bash
( curl -s -X POST localhost:8080/bookings/2/pay &
  curl -s -X POST localhost:8080/bookings/2/pay & wait )
```

```text
{"id":2,"booking_id":2,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:50.045688734+07:00"} [201]
{"id":3,"booking_id":2,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:50.04971791+07:00"} [201]
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  2 |          2 | 150000 | succeeded
  3 |          2 | 150000 | succeeded
```

Dua pembayaran (nomor 2 dan 3), selisih 4 milidetik. **Uang pembeli ditarik dua kali** untuk satu kursi.

## Langkah 16: kenapa bisa dua kali?

```anim
{
  "title": "Dua klik membaca booking yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "k1", "label": "klik 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "k2", "label": "klik 2"}
  ],
  "edges": [
    {"from": "k1", "to": "db", "id": "r1", "label": "baca booking 2"},
    {"from": "k2", "to": "db", "id": "r2", "label": "baca booking 2"},
    {"from": "db", "to": "k1", "id": "a1", "label": "pending", "dashed": true},
    {"from": "db", "to": "k2", "id": "a2", "label": "pending", "dashed": true},
    {"from": "k1", "to": "db", "id": "w1", "label": "payment 2, paid"},
    {"from": "k2", "to": "db", "id": "w2", "label": "payment 3, paid"}
  ],
  "steps": [
    {"nodes": ["k1", "db"], "edges": ["r1"], "token": {"edge": "r1", "label": "?"}, "text": "Klik pertama membaca booking 2."},
    {"nodes": ["k2", "db"], "edges": ["r2"], "token": {"edge": "r2", "label": "?"}, "text": "Beberapa milidetik kemudian, klik kedua juga membaca booking 2. Belum ada yang menulis apa pun."},
    {"nodes": ["db", "k1", "k2"], "edges": ["a1", "a2"], "text": "Keduanya melihat status pending, jadi keduanya lolos pengecekan."},
    {"nodes": ["k1", "db"], "edges": ["w1"], "token": {"edge": "w1", "label": "Rp"}, "text": "Klik pertama menyimpan pembayaran 2 dan menandai booking paid."},
    {"nodes": ["k2", "db"], "edges": ["w2"], "token": {"edge": "w2", "label": "Rp"}, "text": "Klik kedua menyimpan pembayaran 3. Ia sudah lolos pengecekan, jadi tidak tahu booking-nya baru saja dibayar."}
  ]
}
```

Masalah baca-cek-tulis lagi (seperti langkah 5), kali ini dengan uang.

**Sekarang API kita bisa** menerima pembayaran, dan booking yang dibayar menjadi `paid`.

## Langkah 17: Idempotency-Key

Di langkah ini kamu akan membuat request bayar yang dikirim berkali-kali tetap hanya membayar **satu kali**.

**Masalah:** klik dua kali atau retry otomatis membuat dua pembayaran.

**Kegunaan:** client membuat satu **key** unik untuk satu niat membayar (misalnya UUID), lalu mengirimnya di header `Idempotency-Key`. Klik ulang dan retry memakai key yang **sama**. Server mencatat key itu bersama pembayarannya. Request berikutnya dengan key yang sama tidak membayar lagi, tapi menerima **salinan jawaban pertama**. Request seperti ini disebut **idempotent**. Pola ini dipakai Stripe dan banyak payment gateway lain.

| Request | Key | Yang terjadi |
| --- | --- | --- |
| klik pertama | `7f3a9c1e-klik` | bayar, simpan key + pembayaran |
| klik kedua, retry | `7f3a9c1e-klik` | tidak bayar lagi, kirim salinan |
| niat bayar lain | key baru | dianggap permintaan baru |

## Langkah 17: tabel idempotency_keys

```sql
-- +goose Up
-- satu baris = satu Idempotency-Key yang pernah dipakai, dan pembayaran yang dibuatnya
CREATE TABLE idempotency_keys (
    key        TEXT PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    payment_id BIGINT      REFERENCES payments (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE idempotency_keys;
```

`key TEXT PRIMARY KEY`: satu key hanya bisa disimpan sekali. Inilah yang menjaga dari request bersamaan, dengan cara yang sama seperti UNIQUE di langkah 10.

## Langkah 17: menyimpan key dan pembayaran bersama

```go
func (r *PaymentGorm) CreateWithKey(ctx context.Context, key string, p *model.Payment) (bool, error) {
	replayed := false
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT key ... ON CONFLICT DO NOTHING.
		//    Kalau transaksi lain baru saja memasukkan key yang sama, PostgreSQL menunggu sampai transaksi itu selesai.
		res := tx.Clauses(clause.OnConflict{DoNothing: true}).
			Create(&model.IdempotencyKey{Key: key, BookingID: p.BookingID})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // key sudah ada: kembalikan pembayaran yang dibuat request itu
			old, found, err := findByKey(tx, key)
			if err != nil {
				return err
			}
			if !found {
				return model.ErrKeyReused
			}
			*p, replayed = old, true
			return nil
		}
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini
		if err := tx.Create(p).Error; err != nil {
			return err
		}
		if err := tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error; err != nil {
			return err
		}
		// 3. booking lunas
		return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
	})
	return replayed, err
}
```

- `clause.OnConflict{DoNothing: true}` membuat `INSERT ... ON CONFLICT DO NOTHING`: kalau key sudah ada, tidak error, hanya `RowsAffected == 0`.
- Kalau dua transaksi memasukkan key yang sama bersamaan, PostgreSQL membuat yang kedua **menunggu** sampai yang pertama selesai. Setelah itu, yang kedua melihat key sudah ada, lalu mengambil pembayaran yang dibuat transaksi pertama.
- Key, pembayaran, dan status `paid` disimpan dalam **satu transaksi**. Tidak mungkin ada key tanpa pembayaran, atau pembayaran tanpa key.

## Langkah 17: service

```go
// Pay membayar booking satu kali untuk satu key. Request ulang dengan key yang sama
// mendapat pembayaran yang sama (replayed = true), tanpa membayar lagi.
func (s *PaymentService) Pay(ctx context.Context, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. key ini pernah dipakai? kirim ulang hasil pertama
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 2. booking harus masih pending dan belum lewat batas waktu
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 3. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 4. simulasi: anggap uangnya langsung diterima; key, pembayaran, dan status lunas disimpan bersama
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: satu key hanya untuk satu booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}
```

- Langkah 1 adalah jalan cepat: key sudah pernah dipakai, langsung kirim hasil lamanya.
- `sameBooking`: satu key hanya untuk satu booking. Key yang dipakai untuk booking lain dijawab `422 idempotency_key_reused`.

## Langkah 17: handler

```go
func (h *PaymentHandler) pay(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	// key unik buatan client (misalnya UUID); klik ulang atau retry memakai key yang sama
	key := c.GetHeader("Idempotency-Key")
	if key == "" || len(key) > 100 {
		writeError(c, http.StatusBadRequest, "idempotency_key_required", "header Idempotency-Key (1-100 characters) is required")
		return
	}
	p, replayed, err := h.svc.Pay(c.Request.Context(), key, id)
	if err != nil {
		fail(c, err)
		return
	}
	if replayed {
		c.Header("Idempotent-Replayed", "true") // jawaban ini salinan dari request pertama
	}
	c.JSON(http.StatusCreated, p)
}
```

Header `Idempotent-Replayed: true` memberi tahu client bahwa jawaban ini salinan, bukan pembayaran baru.

## Langkah 17: idenya

```anim
{
  "title": "Klik dua kali dengan Idempotency-Key yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "c1", "label": "klik 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "c2", "label": "klik 2"}
  ],
  "edges": [
    {"from": "c1", "to": "db", "id": "k1", "label": "INSERT key"},
    {"from": "c2", "to": "db", "id": "k2", "label": "INSERT key: tunggu"},
    {"from": "c1", "to": "db", "id": "p1", "label": "bayar, COMMIT"},
    {"from": "db", "to": "c2", "id": "r2", "label": "key ada: pembayaran 4", "dashed": true},
    {"from": "c2", "to": "c2", "id": "same", "label": "201, Replayed: true"}
  ],
  "steps": [
    {"nodes": ["c1", "db"], "edges": ["k1"], "token": {"edge": "k1", "label": "key"}, "text": "Klik pertama memasukkan key 7f3a9c1e-klik di dalam transaksi."},
    {"nodes": ["c2", "db"], "edges": ["k2"], "token": {"edge": "k2", "label": "key"}, "text": "Klik kedua memasukkan key yang sama. Karena PRIMARY KEY, PostgreSQL menyuruhnya menunggu transaksi pertama."},
    {"nodes": ["c1", "db"], "edges": ["p1"], "token": {"edge": "p1", "label": "Rp"}, "text": "Klik pertama menyimpan pembayaran 4, mencatatnya di key, lalu COMMIT."},
    {"nodes": ["db", "c2"], "edges": ["r2"], "token": {"edge": "r2", "label": "4"}, "text": "Klik kedua lanjut: key sudah ada (0 baris), jadi ia mengambil pembayaran 4, bukan membuat yang baru."},
    {"nodes": ["c2"], "edges": ["same"], "text": "Kedua klik menerima pembayaran yang sama. Uang hanya ditarik satu kali."}
  ]
}
```

## Langkah 17: jalankan dan coba (1/2)

Booking 4 (kursi 30). Tanpa header, request ditolak:

```text
$ curl -X POST localhost:8080/bookings/4/pay
{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}} [400]
```

Dua klik bersamaan dengan key yang sama:

```bash
( curl -s -X POST localhost:8080/bookings/4/pay -H 'Idempotency-Key: 7f3a9c1e-klik' &
  curl -s -X POST localhost:8080/bookings/4/pay -H 'Idempotency-Key: 7f3a9c1e-klik' & wait )
```

```text
{"id":4,"booking_id":4,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.33443464+07:00"} [201]
{"id":4,"booking_id":4,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.334434+07:00"} [201]
```

Keduanya pembayaran **nomor 4**. Perhatikan `created_at`: yang pertama lebih panjang (`.33443464`, jam dari Go saat pembayaran dibuat). Yang kedua hanya 6 angka (`.334434`): dibaca dari PostgreSQL, berarti ini pembayaran yang sudah tersimpan, bukan yang baru.

## Langkah 17: jalankan dan coba (2/2)

Retry beberapa saat kemudian, dengan `curl -i` untuk melihat header:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Idempotent-Replayed: true
Date: Wed, 30 Dec 2026 03:07:59 GMT
Content-Length: 108

{"id":4,"booking_id":4,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.334434+07:00"}
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  4 |          4 | 150000 | succeeded

      key      | booking_id | payment_id
---------------+------------+------------
 7f3a9c1e-klik |          4 |          4
```

Tiga request, satu pembayaran. Kasus salah pakai:

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/5/pay` key `7f3a9c1e-klik` | 422 | `{"error":{"code":"idempotency_key_reused","message":"this Idempotency-Key was used for another booking"}}` |
| `POST /bookings/4/pay` key `key-baru` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |

Key baru tidak membuat booking yang sudah `paid` bisa dibayar lagi: pengecekan dari langkah 16 tetap berlaku.

## Langkah 17: tapi masih ada kekurangan

Pembayaran kita masih **pura-pura**. Pembeli dengan kartu tanpa saldo membayar booking 5 (kursi 31):

```bash
curl -X POST localhost:8080/bookings/5/pay -H 'Idempotency-Key: kartu-kosong-1'
```

```text
{"id":5,"booking_id":5,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.412294181+07:00"} [201]
```

```text
$ curl localhost:8080/bookings/5
{"id":5,"event_id":1,"quantity":1,"seats":[31],"status":"paid",...} [200]
```

Langsung `succeeded`, dan booking 5 menjadi `paid`. Di dunia nyata, API kita tidak tahu apakah uangnya masuk. Yang tahu adalah payment gateway, dan jawabannya sering datang **beberapa detik atau menit kemudian** (misalnya setelah pembeli transfer lewat m-banking).

**Sekarang API kita bisa** menerima klik ganda dan retry tanpa pernah menarik uang dua kali.

## Langkah 18: webhook dari payment gateway

Di langkah ini kamu akan menerima hasil pembayaran dari payment gateway lewat **webhook**.

**Masalah:** API kita memutuskan sendiri bahwa pembayaran berhasil.

**Kegunaan:** **webhook** adalah alamat di API kita yang dipanggil oleh **server lain** saat sesuatu terjadi. Di sini: payment gateway memanggil `POST /webhooks/payments` saat uang masuk atau ditolak. Alurnya menjadi dua tahap:

1. `POST /bookings/:id/pay` membuat pembayaran berstatus `pending`. (Di aplikasi sungguhan, di sini kita juga meminta payment gateway membuat tagihan.)
2. Saat uang masuk atau ditolak, payment gateway memanggil webhook kita: "pembayaran 6 `succeeded`".

## Langkah 18: alur webhook

```anim
{
  "title": "Bayar dalam dua tahap",
  "layout": "sequence",
  "nodes": [
    {"id": "u", "label": "pembeli"},
    {"id": "api", "label": "API kita"},
    {"id": "pg", "label": "gateway", "sub": "Midtrans, Xendit"}
  ],
  "edges": [
    {"from": "u", "to": "api", "id": "pay", "label": "POST /pay"},
    {"from": "api", "to": "u", "id": "pend", "label": "201 pending", "dashed": true},
    {"from": "u", "to": "pg", "id": "money", "label": "transfer uang"},
    {"from": "pg", "to": "api", "id": "hook", "label": "webhook succeeded"},
    {"from": "api", "to": "api", "id": "mark", "label": "payment + booking"},
    {"from": "api", "to": "pg", "id": "ok", "label": "200", "dashed": true}
  ],
  "steps": [
    {"nodes": ["u", "api"], "edges": ["pay"], "token": {"edge": "pay", "label": "6"}, "text": "Pembeli menekan Bayar untuk booking 6. API membuat pembayaran 6 berstatus pending."},
    {"nodes": ["api", "u"], "edges": ["pend"], "text": "Jawabannya 201 dengan status pending. Booking 6 juga masih pending."},
    {"nodes": ["u", "pg"], "edges": ["money"], "token": {"edge": "money", "label": "Rp"}, "text": "Pembeli membayar di payment gateway: kartu, transfer, atau dompet digital. Bisa makan waktu beberapa menit."},
    {"nodes": ["pg", "api"], "edges": ["hook"], "token": {"edge": "hook", "label": "6"}, "text": "Uang masuk. Payment gateway memanggil POST /webhooks/payments di API kita."},
    {"nodes": ["api"], "edges": ["mark"], "text": "API mengubah pembayaran 6 menjadi succeeded dan booking 6 menjadi paid."},
    {"nodes": ["api", "pg"], "edges": ["ok"], "text": "Jawaban 200 memberi tahu payment gateway bahwa webhook sudah diterima."}
  ]
}
```

## Langkah 18: model pembayaran

Di `internal/model/payment.go`: tambah 8 baris.

**Lokasi:** bagian `const` · baris 10

**Sesudah**

```go:add=3,5
// Status pembayaran
const (
	PaymentPending   = "pending"   // menunggu kabar dari payment gateway
	PaymentSucceeded = "succeeded" // uang sudah diterima
	PaymentFailed    = "failed"    // ditolak, misalnya saldo kurang
)
```

**Lokasi:** struct `WebhookEvent` baru · sisipkan setelah baris 29

**Sesudah**

```go:add=3-8
}

// WebhookEvent: isi webhook dari payment gateway
type WebhookEvent struct {
	PaymentID int64  `json:"payment_id" binding:"required,gt=0"`
	Status    string `json:"status" binding:"required,oneof=succeeded failed"`
}

var (
	// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
```

`oneof=succeeded failed`: status selain dua itu ditolak validasi.

## Langkah 18: Pay membuat pembayaran pending

Di `internal/service/payment.go`: tambah 5 baris, ubah 2 baris.

**Lokasi:** method `PaymentService.Pay` · baris 46–47

**Sebelum**

```go:del=3-4
		return model.Payment{}, false, err
	}
	// 4. simulasi: anggap uangnya langsung diterima; key, pembayaran, dan status lunas disimpan bersama
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
```

**Sesudah**

```go:add=3-4
		return model.Payment{}, false, err
	}
	// 4. pembayaran menunggu kabar dari payment gateway; key dan pembayaran disimpan bersama
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentPending}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
```

**Lokasi:** method `PaymentService.HandleWebhook` baru · sisipkan setelah baris 61

**Sesudah**

```go:add=3-7
	return p, replayed, nil
}

// HandleWebhook mencatat hasil pembayaran yang dikirim payment gateway
func (s *PaymentService) HandleWebhook(ctx context.Context, ev model.WebhookEvent) (model.Payment, error) {
	return s.payments.Confirm(ctx, ev.PaymentID, ev.Status)
}
```

## Langkah 18: Confirm

`CreateWithKey` tidak lagi mengubah booking menjadi `paid`. Yang mengubahnya sekarang `Confirm`, versi paling sederhana dulu:

```go
// Confirm (versi sederhana): langsung ikuti isi webhook
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.Payment, error) {
	var p model.Payment
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.First(&p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if err := tx.Model(&p).Update("status", status).Error; err != nil {
			return err
		}
		if status == model.PaymentSucceeded { // uang masuk: booking lunas
			return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
		}
		return nil
	})
	return p, err
}
```

## Langkah 18: handler webhook

```go
// webhook: dipanggil payment gateway saat pembayaran berhasil atau gagal
func (h *PaymentHandler) webhook(c *gin.Context) {
	var ev model.WebhookEvent
	if err := c.ShouldBindJSON(&ev); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

Route-nya didaftarkan di `Register`: `r.POST("/webhooks/payments", h.webhook)`.

## Langkah 18: jalankan dan coba

Booking 6 (kursi 40 dan 41):

| Langkah | Status | Response |
| --- | --- | --- |
| `POST /bookings/6/pay` key `bayar-6` | 201 | `{"id":6,"booking_id":6,"amount":300000,"status":"pending",...}` |
| `GET /bookings/6` | 200 | `{"id":6,...,"seats":[40,41],"status":"pending",...}` |
| webhook `{"payment_id":6,"status":"succeeded"}` | 200 | `{"id":6,"booking_id":6,"amount":300000,"status":"succeeded",...}` |
| `GET /bookings/6` | 200 | `{"id":6,...,"seats":[40,41],"status":"paid",...}` |

Setelah bayar, booking masih `pending`. Baru setelah webhook datang, booking menjadi `paid`. Webhook yang salah:

| Webhook | Status | Response |
| --- | --- | --- |
| `{"payment_id":6,"status":"refunded"}` | 400 | `{"error":{"code":"validation_failed","fields":{"status":"oneof=succeeded failed"},"message":"input is not valid"}}` |
| `{"payment_id":999,"status":"succeeded"}` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

Webhook dikirim dengan curl biasa, misalnya:

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -d '{"payment_id":6,"status":"succeeded"}'
```

## Langkah 18: tapi masih ada kekurangan

Perintah curl di atas bisa diketik **siapa saja**. Orang iseng memesan kursi 50 (booking 7), menekan Bayar (pembayaran 7 `pending`), lalu **tidak membayar**, tapi mengirim webhook sendiri:

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -d '{"payment_id":7,"status":"succeeded"}'
```

```text
{"id":7,"booking_id":7,"amount":150000,"status":"succeeded",...} [200]
```

```text
$ curl localhost:8080/bookings/7
{"id":7,"event_id":1,"quantity":1,"seats":[50],"status":"paid",...} [200]
```

Kursi 50 lunas **tanpa uang sepeser pun**. Di log server, webhook palsu ini tidak bisa dibedakan dari webhook asli:

```text
[GIN] 2026/12/30 - 10:08:02 | 200 |    3.7ms |       127.0.0.1 | POST     "/webhooks/payments"
[GIN] 2026/12/30 - 10:08:02 | 400 | 82.657µs |       127.0.0.1 | POST     "/webhooks/payments"
[GIN] 2026/12/30 - 10:08:02 | 404 |   1.64ms |       127.0.0.1 | POST     "/webhooks/payments"
[GIN] 2026/12/30 - 10:08:02 | 200 |    3.3ms |       127.0.0.1 | POST     "/webhooks/payments"
```

Baris pertama dari "payment gateway", baris terakhir dari orang iseng. Keduanya sama persis.

**Sekarang API kita bisa** menerima hasil pembayaran dari payment gateway, dan booking baru `paid` setelah uangnya benar-benar masuk.

## Langkah 19: tanda tangan HMAC

Di langkah ini kamu akan membuat webhook palsu ditolak, dengan **tanda tangan**.

**Masalah:** siapa saja bisa memanggil webhook dan menandai pembayaran berhasil.

**Kegunaan:** **HMAC-SHA256** adalah cara membuat tanda tangan dari sebuah teks dengan sebuah **secret** (rahasia) yang hanya diketahui payment gateway dan API kita. Payment gateway mengirim tanda tangan itu di header `X-Webhook-Signature`. API kita menghitung ulang dari body yang diterima. Cocok berarti pengirimnya tahu secret, dan body-nya tidak diubah di jalan.

| Yang dikirim | Tanpa secret, bisa dibuat? |
| --- | --- |
| body `{"payment_id":8,"status":"succeeded"}` | bisa, siapa saja |
| tanda tangan yang cocok untuk body itu | tidak bisa |

## Langkah 19: idenya

```anim
{
  "title": "Tanda tangan dibuat dan dicek dengan secret yang sama",
  "layout": "flow",
  "nodes": [
    {"id": "body", "label": "body webhook", "sub": "payment 8 succeeded"},
    {"id": "sign", "label": "HMAC-SHA256", "sub": "di gateway"},
    {"id": "sig", "label": "signature", "sub": "7c5db55c..."},
    {"id": "check", "label": "hitung ulang", "sub": "di API kita"},
    {"id": "ok", "label": "cocok?", "sub": "ya: proses, tidak: 401"}
  ],
  "edges": [
    {"from": "body", "to": "sign", "label": "+ secret"},
    {"from": "sign", "to": "sig"},
    {"from": "sig", "to": "check", "label": "header"},
    {"from": "check", "to": "ok"}
  ],
  "steps": [
    {"nodes": ["body"], "text": "Payment gateway menyiapkan body: pembayaran 8 succeeded."},
    {"nodes": ["body", "sign"], "edges": ["body>sign"], "text": "Body dan secret dimasukkan ke HMAC-SHA256. Secret hanya diketahui payment gateway dan API kita."},
    {"nodes": ["sign", "sig"], "edges": ["sign>sig"], "text": "Hasilnya 64 huruf hex. Satu huruf saja di body diubah, hasilnya berubah total."},
    {"nodes": ["sig", "check"], "edges": ["sig>check"], "text": "Body dan tanda tangan dikirim bersama. API kita menghitung ulang HMAC dari body yang diterima, dengan secret yang sama."},
    {"nodes": ["check", "ok"], "edges": ["check>ok"], "text": "Sama: webhook asli, diproses. Beda: 401 bad_signature, dan body tidak disentuh sama sekali."}
  ]
}
```

## Langkah 19: Sign dan Verify

```go
// Sign membuat tanda tangan webhook: HMAC-SHA256(secret, body), ditulis sebagai hex.
// Hanya yang tahu secret yang bisa membuatnya. Dipakai payment gateway (dan cmd/fakepay).
func Sign(secret string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify dipakai API kita: hitung ulang tanda tangan dari body, lalu bandingkan dengan yang dikirim
func Verify(secret, signature string, body []byte) error {
	if Sign(secret, body) != signature {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
```

- `Sign` dipakai pengirim (payment gateway). `Verify` dipakai penerima (API kita). Keduanya memakai fungsi yang sama, jadi hasilnya pasti sama kalau secret dan body-nya sama.
- `hex.EncodeToString`: 32 byte hasil SHA-256 ditulis sebagai 64 huruf `0-9a-f`, supaya bisa dikirim di header.
- Package baru `internal/payment`: urusan tanda tangan bukan urusan handler atau database.

## Langkah 19: config secret

Di `config.yaml`: tambah 2 baris.

**Lokasi:** bagian `payment:` · sisipkan setelah baris 8

**Sesudah**

```yaml:add=3-4
  hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
  expire_every: 30s # seberapa sering worker mencari booking yang kedaluwarsa
payment:
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # di production isi lewat env APP_PAYMENT_WEBHOOK_SECRET
```

Di `internal/config/config.go`: tambah 9 baris.

**Lokasi:** struct `BookingConfig` dan struct `PaymentConfig` · sisipkan setelah baris 31

**Sesudah**

```go:add=3-6
	HoldTTL     time.Duration `mapstructure:"hold_ttl"` // "10m" otomatis menjadi 10 * time.Minute
	ExpireEvery time.Duration `mapstructure:"expire_every"`
}

type PaymentConfig struct {
	WebhookSecret string `mapstructure:"webhook_secret"` // kunci rahasia bersama payment gateway
}
```

**Lokasi:** `const exampleSecret` baru · sisipkan setelah baris 54

**Sesudah**

```go:add=3-5
}

// exampleSecret: nilai contoh di config.yaml. Semua orang bisa membacanya, jadi tidak boleh dipakai.
const exampleSecret = "ganti-dengan-rahasia-webhook-panjang"

// Validate memeriksa setiap nilai. Semua kesalahan dikumpulkan dulu,
// supaya bisa diperbaiki sekaligus, bukan satu per satu.
```

**Lokasi:** method `Config.Validate` · sisipkan setelah baris 68

**Sesudah**

```go:add=3-4
	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
	check(c.Booking.ExpireEvery >= time.Second, "booking.expire_every must be at least 1s (got %s)", c.Booking.ExpireEvery)
	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```

Server **menolak jalan** kalau secret masih contoh dari `config.yaml` atau terlalu pendek. Secret asli diisi lewat env, tidak pernah ditulis di file yang masuk git. Membuat secret acak: `openssl rand -hex 32`.

## Langkah 19: handler webhook

```go
// webhook: cek tanda tangan dulu, baru percaya isinya
func (h *PaymentHandler) webhook(c *gin.Context) {
	// tanda tangan dihitung dari byte body yang persis, jadi body dibaca mentah dulu (maks. 64 KiB)
	body, err := io.ReadAll(io.LimitReader(c.Request.Body, 64<<10))
	if err != nil {
		writeError(c, http.StatusBadRequest, "bad_request", "cannot read body")
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Signature"), body)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
		writeError(c, http.StatusUnauthorized, "bad_signature", "invalid webhook signature")
		return
	}
	var ev model.WebhookEvent
	if err := binding.JSON.BindBody(body, &ev); err != nil { // JSON + validasi tag binding
		failBind(c, err)
		return
	}
	p, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

- Body dibaca **mentah** dulu dengan `io.ReadAll`, karena tanda tangan dihitung dari byte yang persis. Satu spasi berbeda, tanda tangannya berbeda. `io.LimitReader` membatasinya 64 KiB.
- Baru setelah tanda tangan cocok, body diubah menjadi struct dengan `binding.JSON.BindBody` (JSON + validasi tag `binding`).
- Tanda tangan salah dijawab `401`, dan alasannya hanya ditulis di log. `NewPaymentHandler` sekarang menerima `cfg.Payment`.

## Langkah 19: payment gateway palsu

Untuk mencoba tanpa payment gateway sungguhan, kita membuat program kecil `cmd/fakepay` yang mengirim webhook bertanda tangan, persis seperti payment gateway:

```go
func main() {
	url := flag.String("url", "http://localhost:8080/webhooks/payments", "alamat webhook API")
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // secret yang sama dengan API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	answer, _ := io.ReadAll(resp.Body)
	fmt.Printf("sent %s -> %d %s\n", body, resp.StatusCode, answer)
}
```

Ia memakai `payment.Sign` dan env `APP_PAYMENT_WEBHOOK_SECRET` yang sama dengan server.

## Langkah 19: jalankan dan coba (1/3)

Tanpa secret, server menolak jalan:

```text
$ go run ./cmd/api
2026/12/30 10:08:03 config: invalid config:
payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET
exit status 1
```

Dengan secret (`export APP_PAYMENT_WEBHOOK_SECRET=$(openssl rand -hex 32)`, di terminal server **dan** terminal fakepay). Booking 8 (kursi 60):

| Langkah | Hasil |
| --- | --- |
| `POST /bookings/8/pay` key `bayar-8` | 201 `{"id":8,"booking_id":8,"amount":150000,"status":"pending",...}` |
| `go run ./cmd/fakepay -payment 8 -status succeeded` | `sent {"payment_id":8,"status":"succeeded"} -> 200 {"id":8,...,"status":"succeeded",...}` |
| `GET /bookings/8` | 200 `{"id":8,...,"seats":[60],"status":"paid",...}` |

Webhook asli tetap diterima seperti di langkah 18.

## Langkah 19: jalankan dan coba (2/3)

Tanda tangan bukan sihir. `openssl` bisa membuat tanda tangan yang sama, **kalau** tahu secret-nya:

```bash
echo -n '{"payment_id":8,"status":"succeeded"}' | openssl dgst -sha256 -hmac "$APP_PAYMENT_WEBHOOK_SECRET"
```

```text
SHA2-256(stdin)= 7c5db55c261572fb84748b2662c52b2d90624a1e7c6c7fd772a29f5afc65bc30
```

Inilah yang dikirim fakepay di header `X-Webhook-Signature`. Tanpa secret, tidak ada cara menebaknya.

## Langkah 19: jalankan dan coba (3/3)

Sekarang orang iseng mencoba lagi. Booking 9 (kursi 61), pembayaran 9 `pending`:

| Percobaan | Status | Response |
| --- | --- | --- |
| header `X-Webhook-Signature: 1234abcd`, body pembayaran 8 | 401 | `{"error":{"code":"bad_signature","message":"invalid webhook signature"}}` |
| tanpa header tanda tangan | 401 | `{"error":{"code":"bad_signature",...}}` |
| tanda tangan asli milik pembayaran 8, body diubah menjadi `"payment_id":9` | 401 | `{"error":{"code":"bad_signature",...}}` |

```text
2026/12/30 10:08:05 webhook rejected: invalid webhook signature: signature mismatch
2026/12/30 10:08:05 webhook rejected: invalid webhook signature: signature mismatch
2026/12/30 10:08:05 webhook rejected: invalid webhook signature: signature mismatch
```

```text
$ curl localhost:8080/bookings/9
{"id":9,"event_id":1,"quantity":1,"seats":[61],"status":"pending",...} [200]
```

Percobaan ketiga paling penting: tanda tangan **asli** yang pernah dilihat orang, tapi body-nya diubah sedikit, tetap ditolak. Booking 9 masih `pending`.

## Langkah 19: tapi masih ada kekurangan (1/2)

Tanda tangan membuktikan "body ini pernah dibuat payment gateway". Tapi **tidak** membuktikan **kapan**. Contoh: pembayaran 9 memakai satu tagihan. Pembeli mencoba kartu pertama (ditolak), lalu kartu kedua (berhasil). Payment gateway mengirim dua webhook asli:

```text
$ go run ./cmd/fakepay -payment 9 -status failed
sent {"payment_id":9,"status":"failed"} -> 200 {"id":9,"booking_id":9,"amount":150000,"status":"failed",...}
$ go run ./cmd/fakepay -payment 9 -status succeeded
sent {"payment_id":9,"status":"succeeded"} -> 200 {"id":9,"booking_id":9,"amount":150000,"status":"succeeded",...}
```

Booking 9 sekarang `paid`. Tapi seseorang sempat **merekam** webhook pertama (body dan header-nya), misalnya dari log proxy:

```bash
echo -n '{"payment_id":9,"status":"failed"}' | openssl dgst -sha256 -hmac "$APP_PAYMENT_WEBHOOK_SECRET"
```

```text
SHA2-256(stdin)= 8672dc6292cd742e199ae2b6543a1ec70bea308f142a97db8fd42968b8be9766
```

## Langkah 19: tapi masih ada kekurangan (2/2)

Satu menit kemudian (10:08:05 → 10:09:05), rekaman itu dikirim ulang **persis sama**:

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -H 'X-Webhook-Signature: 8672dc6292cd742e199ae2b6543a1ec70bea308f142a97db8fd42968b8be9766' \
  -d '{"payment_id":9,"status":"failed"}'
```

```text
{"id":9,"booking_id":9,"amount":150000,"status":"failed",...} [200]
```

```text
 booking_id | booking_status | payment_id | payment_status
------------+----------------+------------+----------------
          9 | paid           |          9 | failed
```

Diterima, karena tanda tangannya memang asli. Data kita sekarang bertentangan: booking `paid`, tapi pembayarannya `failed`. Mengirim ulang rekaman seperti ini disebut **replay attack**, dan rekaman itu berlaku **selamanya**.

**Sekarang API kita bisa** menolak webhook palsu dan webhook yang body-nya diubah.

## Langkah 20: timestamp melawan replay

Di langkah ini kamu akan membuat rekaman webhook lama tidak bisa dikirim ulang.

**Masalah:** tanda tangan langkah 19 berlaku selamanya, jadi webhook yang direkam bisa dikirim ulang kapan saja.

**Kegunaan:** payment gateway menambahkan **jam kirim** (timestamp, dalam detik sejak 1970) di header `X-Webhook-Timestamp`, dan jam itu **ikut ditandatangani**: yang di-HMAC sekarang `timestamp + "." + body`. API kita menolak webhook yang umurnya lebih dari **tolerance** (di sini 5 menit). Cara ini dipakai Stripe, Slack, dan banyak layanan lain.

| Perekam mencoba | Hasil |
| --- | --- |
| kirim ulang rekaman lama apa adanya | umurnya lewat tolerance: ditolak |
| ganti timestamp dengan jam sekarang | tanda tangan tidak cocok lagi: ditolak |

## Langkah 20: idenya

```anim
{
  "title": "Rekaman webhook kedaluwarsa",
  "layout": "sequence",
  "nodes": [
    {"id": "pg", "label": "gateway"},
    {"id": "api", "label": "API kita", "sub": "tolerance 10 detik"},
    {"id": "rec", "label": "perekam"}
  ],
  "edges": [
    {"from": "pg", "to": "api", "id": "send", "label": "ts 10:09:08 + sig"},
    {"from": "api", "to": "pg", "id": "ok", "label": "200", "dashed": true},
    {"from": "rec", "to": "api", "id": "old", "label": "rekaman, 10:09:20"},
    {"from": "api", "to": "rec", "id": "no1", "label": "401: terlalu tua", "dashed": true},
    {"from": "rec", "to": "api", "id": "newts", "label": "ts diganti"},
    {"from": "api", "to": "rec", "id": "no2", "label": "401: sig salah", "dashed": true}
  ],
  "steps": [
    {"nodes": ["pg", "api"], "edges": ["send"], "token": {"edge": "send", "label": "ts"}, "text": "Payment gateway mengirim webhook dengan timestamp 1798600148 (10:09:08) dan tanda tangan atas timestamp + body."},
    {"nodes": ["api", "pg"], "edges": ["ok"], "text": "Umurnya 0 detik, tanda tangannya cocok: diterima."},
    {"nodes": ["rec", "api"], "edges": ["old"], "token": {"edge": "old", "label": "ts"}, "text": "Perekam mengirim rekaman yang sama 12 detik kemudian."},
    {"nodes": ["api", "rec"], "edges": ["no1"], "text": "Umurnya 12 detik, lebih dari tolerance 10 detik: 401, tanpa menyentuh data."},
    {"nodes": ["rec", "api"], "edges": ["newts"], "token": {"edge": "newts", "label": "ts"}, "text": "Perekam mengganti header timestamp dengan jam sekarang, tapi tanda tangannya tetap yang lama."},
    {"nodes": ["api", "rec"], "edges": ["no2"], "text": "Tanda tangan dihitung dari timestamp yang baru, jadi tidak cocok: 401. Tanpa secret, perekam tidak bisa membuat yang baru."}
  ]
}
```

## Langkah 20: Sign dan Verify versi baru

```go
// Sign membuat tanda tangan webhook: HMAC-SHA256(secret, timestamp + "." + body), ditulis sebagai hex.
// Hanya yang tahu secret yang bisa membuatnya. Dipakai payment gateway (dan cmd/fakepay).
func Sign(secret, timestamp string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write([]byte(timestamp + "."))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify dipakai API kita: tanda tangan harus cocok, dan timestamp tidak boleh terlalu lama
// (supaya webhook lama yang direkam orang tidak bisa dikirim ulang).
func Verify(secret, timestamp, signature string, body []byte, now time.Time, tolerance time.Duration) error {
	sec, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return fmt.Errorf("%w: bad timestamp", model.ErrBadSignature)
	}
	if age := now.Sub(time.Unix(sec, 0)); age > tolerance || age < -tolerance {
		return fmt.Errorf("%w: timestamp too old or in the future", model.ErrBadSignature)
	}
	want := Sign(secret, timestamp, body)
	// hmac.Equal membandingkan dengan waktu yang sama panjang, jadi tidak membocorkan berapa huruf yang cocok
	if !hmac.Equal([]byte(want), []byte(signature)) {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
```

- `Sign` menulis `timestamp + "."` dulu, baru body. Timestamp ikut ditandatangani, jadi tidak bisa diganti.
- Webhook yang lebih tua (atau lebih "masa depan") dari `tolerance` ditolak. Batas ke masa depan menjaga kalau jam kedua server sedikit berbeda.
- Timestamp yang bukan angka (atau tidak ada) ditolak dengan alasan `bad timestamp`.

## Langkah 20: hmac.Equal, bukan ==

Perhatikan baris terakhir: `hmac.Equal`, bukan `!=` seperti di langkah 19.

| Tebakan penyerang | `==` berhenti di | Lama membandingkan |
| --- | --- | --- |
| `0000...` | huruf ke-1 | paling cepat |
| `7c00...` | huruf ke-3 | sedikit lebih lama |
| `7c5d...` | huruf ke-5 | lebih lama lagi |

`==` berhenti di huruf pertama yang berbeda. Penyerang yang mengirim jutaan tebakan dan mengukur lama jawaban bisa menebak tanda tangan **huruf demi huruf**. Ini disebut **timing attack**. `hmac.Equal` selalu membandingkan semua huruf, jadi lama jawabannya sama untuk tebakan apa pun. Aturannya mudah: membandingkan rahasia (tanda tangan, token) selalu dengan `hmac.Equal`.

## Langkah 20: config

Di `config.yaml`: tambah 1 baris.

**Lokasi:** bagian `payment:` · sisipkan setelah baris 10

**Sesudah**

```yaml:add=3
payment:
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # di production isi lewat env APP_PAYMENT_WEBHOOK_SECRET
  webhook_tolerance: 5m # webhook yang lebih tua dari ini ditolak
```

Di `internal/config/config.go`: tambah 2 baris, ubah 1 baris.

**Lokasi:** struct `PaymentConfig` · baris 36

**Sebelum**

```go:del=2
type PaymentConfig struct {
	WebhookSecret string `mapstructure:"webhook_secret"` // kunci rahasia bersama payment gateway
}
```

**Sesudah**

```go:add=2-3
type PaymentConfig struct {
	WebhookSecret    string        `mapstructure:"webhook_secret"` // kunci rahasia bersama payment gateway
	WebhookTolerance time.Duration `mapstructure:"webhook_tolerance"`
}
```

**Lokasi:** method `Config.Validate` · sisipkan setelah baris 78

**Sesudah**

```go:add=3
	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```

## Langkah 20: handler

Di `internal/handler/payment.go`: tambah 1 baris, ubah 1 baris.

**Lokasi:** method `PaymentHandler.webhook` · baris 61

**Sebelum**

```go:del=3
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Signature"), body)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
```

**Sesudah**

```go:add=3-4
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Timestamp"),
		c.GetHeader("X-Webhook-Signature"), body, time.Now(), h.cfg.WebhookTolerance)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
```

`time.Now()` dikirim dari handler, bukan dipanggil di dalam `Verify`. Dengan begitu `Verify` mudah dites dengan jam berapa pun.

## Langkah 20: fakepay

Di `cmd/fakepay/main.go`: tambah 3 baris, ubah 1 baris.

**Lokasi:** fungsi `main` · baris 23–30

**Sebelum**

```go:del=10
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // secret yang sama dengan API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
```

**Sesudah**

```go:add=3,8,12-13
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	age := flag.Duration("age", 0, "buat webhook seolah-olah dikirim selama ini yang lalu, contoh 10m")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // secret yang sama dengan API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})
	ts := strconv.FormatInt(time.Now().Add(-*age).Unix(), 10)

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Timestamp", ts)
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, ts, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
```

`-age 10m` membuat webhook seolah-olah dikirim 10 menit lalu, untuk mencoba penolakan webhook lama.

## Langkah 20: jalankan dan coba (1/3)

Supaya tidak menunggu 5 menit, server dijalankan dengan tolerance 10 detik:

```bash
APP_PAYMENT_WEBHOOK_TOLERANCE=10s go run ./cmd/api
```

Pertama, rekaman dari langkah 19 ("pembayaran 9 failed", tanpa timestamp) dikirim lagi:

```text
{"error":{"code":"bad_signature","message":"invalid webhook signature"}} [401]
```

Lalu alur normal. Booking 10 (kursi 62), pembayaran 10:

| Langkah | Hasil |
| --- | --- |
| `go run ./cmd/fakepay -payment 10 -status succeeded` | `sent {"payment_id":10,"status":"succeeded"} -> 200 {"id":10,...,"status":"succeeded",...}` |
| `GET /bookings/10` | 200 `{"id":10,...,"seats":[62],"status":"paid",...}` |
| `go run ./cmd/fakepay -payment 10 -status failed -age 10m` | `sent {"payment_id":10,"status":"failed"} -> 401 {"error":{"code":"bad_signature",...}}` |

Webhook baru diterima. Webhook "10 menit lalu" ditolak, dan booking 10 tetap `paid`.

## Langkah 20: jalankan dan coba (2/3)

Sekarang kita yang merekam. Webhook dibuat dengan tangan pada 10:09:08 (timestamp `1798600148`):

```bash
printf '%s.%s' '1798600148' '{"payment_id":10,"status":"succeeded"}' | openssl dgst -sha256 -hmac "$APP_PAYMENT_WEBHOOK_SECRET"
```

```text
SHA2-256(stdin)= a8d37baa2490a12bc96f467ce8deab7c337f7814257ba566643753d883653df1
```

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -H 'X-Webhook-Timestamp: 1798600148' \
  -H 'X-Webhook-Signature: a8d37baa2490a12bc96f467ce8deab7c337f7814257ba566643753d883653df1' \
  -d '{"payment_id":10,"status":"succeeded"}'
```

| Jam | Dikirim | Status |
| --- | --- | --- |
| 10:09:08 | rekaman, langsung | 200 |
| 10:09:20 | rekaman yang sama persis | 401 |
| 10:09:20 | rekaman, tapi `X-Webhook-Timestamp: 1798600160` (jam sekarang) | 401 |

## Langkah 20: jalankan dan coba (3/3)

Alasan setiap penolakan ada di log server:

```text
2026/12/30 10:09:08 webhook rejected: invalid webhook signature: bad timestamp
2026/12/30 10:09:08 webhook rejected: invalid webhook signature: timestamp too old or in the future
2026/12/30 10:09:20 webhook rejected: invalid webhook signature: timestamp too old or in the future
2026/12/30 10:09:20 webhook rejected: invalid webhook signature: signature mismatch
```

| Baris log | Dari percobaan |
| --- | --- |
| `bad timestamp` | rekaman langkah 19, tanpa header timestamp |
| `timestamp too old` (10:09:08) | fakepay `-age 10m` |
| `timestamp too old` (10:09:20) | rekaman, 12 detik kemudian |
| `signature mismatch` | rekaman dengan timestamp diganti |

Client tetap hanya melihat `401 bad_signature`. Penyerang tidak diberi tahu bagian mana yang salah.

## Langkah 20: tapi masih ada kekurangan (1/2)

Payment gateway sungguhan **sering mengirim webhook lebih dari sekali** (kalau jawaban kita lambat, mereka mengirim ulang), dan urutannya **tidak dijamin**. Semua ini webhook asli dengan timestamp baru, jadi lolos pemeriksaan. Booking 11 (kursi 63), pembayaran 11:

```text
$ go run ./cmd/fakepay -payment 11 -status succeeded
sent {"payment_id":11,"status":"succeeded"} -> 200 {"id":11,"booking_id":11,"amount":150000,"status":"succeeded",...}
$ go run ./cmd/fakepay -payment 11 -status succeeded
sent {"payment_id":11,"status":"succeeded"} -> 200 {"id":11,"booking_id":11,"amount":150000,"status":"succeeded",...}
$ go run ./cmd/fakepay -payment 11 -status failed
sent {"payment_id":11,"status":"failed"} -> 200 {"id":11,"booking_id":11,"amount":150000,"status":"failed",...}
```

```text
{"id":11,"event_id":1,"quantity":1,"seats":[63],"status":"paid",...} [200]
```

```text
 id | booking_id | status
----+------------+--------
 11 |         11 | failed
```

Booking `paid`, tapi pembayarannya `failed`. Kekacauan yang sama seperti replay di langkah 19, kali ini dari webhook yang sah.

## Langkah 20: tapi masih ada kekurangan (2/2)

Kasus kedua, server dijalankan dengan kursi ditahan 5 detik (`APP_BOOKING_HOLD_TTL=5s APP_BOOKING_EXPIRE_EVERY=1s`). Pembeli memesan kursi 64 (booking 12) dan membayar (pembayaran 12), tapi uangnya baru masuk setelah batas waktu:

| Urutan | Hasil |
| --- | --- |
| booking 12, kursi 64, bayar | pembayaran 12 `pending` |
| 8 detik kemudian, `GET /bookings/12` | `{"id":12,...,"seats":[],"status":"expired",...}` |
| orang lain memesan kursi 64 | `{"id":13,...,"seats":[64],"status":"pending",...}` |
| `fakepay -payment 12 -status succeeded` | `-> 200 {"id":12,...,"status":"succeeded",...}` |
| `GET /bookings/12` | `{"id":12,...,"seats":[],"status":"paid",...}` |
| `GET /bookings/13` | `{"id":13,...,"seats":[64],"status":"pending",...}` |

Booking 12 menjadi `paid` **tanpa kursi**, karena kursi 64 sudah milik booking 13. Pembeli pertama membayar dan tidak mendapat apa-apa. `Confirm` mengikuti isi webhook begitu saja, tanpa melihat status saat ini.

**Sekarang API kita bisa** menolak webhook palsu, webhook yang diubah, dan rekaman webhook lama.

## Langkah 21: state machine

Di langkah ini kamu akan menulis **aturan perpindahan status**: dari status mana ke status mana yang boleh.

**Masalah:** webhook dobel, terlambat, atau datang setelah booking expired merusak status.

**Kegunaan:** booking dan pembayaran adalah **state machine** (mesin status): setiap status hanya boleh pindah ke status tertentu. Booking `paid` tidak boleh kembali ke apa pun. Pembayaran `failed` tidak boleh menjadi `succeeded`. Semua perubahan status lewat **satu pemeriksaan yang sama**.

| Dari | Boleh ke | Siapa yang memindahkan |
| --- | --- | --- |
| booking `pending` | `paid`, `expired` | webhook, worker |
| booking `paid` / `expired` | tidak ada | status akhir |
| pembayaran `pending` | `succeeded`, `failed`, `refund_needed` | webhook |
| pembayaran lainnya | tidak ada | status akhir |

## Langkah 21: status booking

```anim
{
  "title": "Status booking dan perpindahannya",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "kursi ditahan"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "label": "worker"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "Booking baru selalu pending: kursinya ditahan sampai expires_at."},
    {"nodes": ["pending", "paid"], "edges": ["pending>paid"], "text": "Webhook succeeded memindahkannya ke paid."},
    {"nodes": ["pending", "expired"], "edges": ["pending>expired"], "text": "Kalau tidak dibayar tepat waktu, worker memindahkannya ke expired dan melepas kursinya."},
    {"nodes": ["paid", "expired"], "text": "Dua status ini adalah status akhir: tidak ada panah keluar. Booking 12 di langkah 20 (expired lalu paid) tidak mungkin terjadi lagi."}
  ]
}
```

## Langkah 21: status pembayaran

```anim
{
  "title": "Status pembayaran dan perpindahannya",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "menunggu webhook"},
    {"id": "succeeded", "label": "succeeded", "kind": "end"},
    {"id": "failed", "label": "failed", "kind": "end"},
    {"id": "refund", "label": "refund_needed", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "succeeded", "label": "uang masuk"},
    {"from": "pending", "to": "failed", "label": "ditolak"},
    {"from": "pending", "to": "refund", "label": "telat"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "Pembayaran dibuat pending oleh POST /pay."},
    {"nodes": ["pending", "succeeded"], "edges": ["pending>succeeded"], "text": "Uang masuk dan booking masih pending: pembayaran succeeded, booking paid."},
    {"nodes": ["pending", "failed"], "edges": ["pending>failed"], "text": "Kartu ditolak: pembayaran failed. Booking tetap pending, pembeli boleh mencoba lagi."},
    {"nodes": ["pending", "refund"], "edges": ["pending>refund"], "text": "Uang masuk, tapi booking sudah expired: pembayaran refund_needed. Uangnya harus dikembalikan, booking tidak disentuh."},
    {"nodes": ["succeeded", "failed", "refund"], "text": "Tiga status akhir. Webhook succeeded kedua, atau failed yang terlambat, tidak bisa mengubahnya lagi."}
  ]
}
```

## Langkah 21: aturan booking di model

Di `internal/model/booking.go`: tambah 12 baris.

**Lokasi:** bagian `import` · sisipkan setelah baris 4

**Sesudah**

```go:add=3
import (
	"errors"
	"slices"
	"time"
)
```

**Lokasi:** `var bookingFlow` baru dan fungsi `CanMove` baru · sisipkan setelah baris 13

**Sesudah**

```go:add=3-13
	StatusExpired = "expired" // tidak dibayar tepat waktu; kursinya sudah dilepas
)

// bookingFlow: ke status mana booking boleh pindah dari setiap status (state machine).
// paid dan expired adalah status akhir: tidak bisa pindah ke mana pun.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired},
}

// CanMove: bolehkah booking pindah dari status from ke status to?
func CanMove(from, to string) bool {
	return slices.Contains(bookingFlow[from], to)
}

// Booking: satu pesanan tiket untuk satu event
```

Aturannya hanya **data** (map dari status ke daftar tujuan). Menambah status baru nanti cukup mengubah map ini.

## Langkah 21: aturan pembayaran di model

Di `internal/model/payment.go`: tambah 19 baris.

**Lokasi:** bagian `import` · sisipkan setelah baris 4

**Sesudah**

```go:add=3
import (
	"errors"
	"slices"
	"time"
)
```

**Lokasi:** bagian `const`, `var paymentFlow` baru, fungsi `CanMovePayment` baru · baris 13

**Sesudah**

```go:add=3-4,6-15
	PaymentSucceeded = "succeeded" // uang sudah diterima
	PaymentFailed    = "failed"    // ditolak, misalnya saldo kurang
	// PaymentRefundNeeded: uang masuk, tapi bookingnya sudah expired: uang harus dikembalikan
	PaymentRefundNeeded = "refund_needed"
)

// paymentFlow: state machine pembayaran. Hanya pending yang boleh berubah.
var paymentFlow = map[string][]string{
	PaymentPending: {PaymentSucceeded, PaymentFailed, PaymentRefundNeeded},
}

// CanMovePayment: bolehkah pembayaran pindah dari status from ke status to?
func CanMovePayment(from, to string) bool {
	return slices.Contains(paymentFlow[from], to)
}

// Payment: satu pembayaran untuk satu booking
```

**Lokasi:** struct `WebhookResult` baru · sisipkan setelah baris 31

**Sesudah**

```go:add=3-8
}

// WebhookResult: jawaban untuk payment gateway. Result "ignored" = webhook ulangan atau terlambat.
type WebhookResult struct {
	Result  string  `json:"result"`
	Payment Payment `json:"payment"`
}

// WebhookEvent: isi webhook dari payment gateway
type WebhookEvent struct {
```

`WebhookResult` memberi tahu payment gateway apakah webhook ini mengubah sesuatu (`updated`) atau tidak (`ignored`).

## Langkah 21: Confirm mengikuti state machine

```go
// Confirm mengikuti state machine. Baris pembayaran dan booking dikunci (FOR UPDATE),
// jadi dua webhook untuk pembayaran yang sama diproses satu per satu.
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error) {
	var out model.WebhookResult
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		p := &out.Payment
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// webhook ulangan, atau datang setelah status akhir: tidak mengubah apa pun
		if !model.CanMovePayment(p.Status, status) {
			out.Result = "ignored"
			return nil
		}
		if status == model.PaymentSucceeded {
			var b model.Booking
			if err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, p.BookingID).Error; err != nil {
				return err
			}
			if !model.CanMove(b.Status, model.StatusPaid) {
				status = model.PaymentRefundNeeded // booking sudah expired: kursinya mungkin sudah milik orang lain
			} else if err := tx.Model(&b).Update("status", model.StatusPaid).Error; err != nil {
				return err
			}
		}
		out.Result = "updated"
		return tx.Model(p).Update("status", status).Error
	})
	return out, err
}
```

- Baris pembayaran dikunci `FOR UPDATE` (langkah 6). Dua webhook untuk pembayaran yang sama diproses **satu per satu**, dan yang kedua melihat status yang sudah diubah yang pertama.
- `CanMovePayment` gagal (misalnya `succeeded` → `succeeded`, atau `succeeded` → `failed`): tidak ada yang diubah, jawabannya `"ignored"`. Tetap `200`, supaya payment gateway berhenti mengirim ulang.
- Uang masuk untuk booking yang tidak bisa lagi menjadi `paid`: pembayaran ditandai `refund_needed`, bukan `succeeded`. Booking-nya tidak disentuh.

`Pay` juga memakai aturan yang sama (`model.CanMove(b.Status, model.StatusPaid)`), dan handler webhook sekarang mengirim `WebhookResult`.

## Langkah 21: jalankan dan coba (1/2)

Server dengan kursi ditahan 8 detik (`APP_BOOKING_HOLD_TTL=8s APP_BOOKING_EXPIRE_EVERY=1s`). Booking 14 (kursi 70), pembayaran 13. Webhook yang sama dikirim dua kali, lalu "failed" yang terlambat:

```text
sent {"payment_id":13,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":13,...,"status":"succeeded",...}}
sent {"payment_id":13,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":13,...,"status":"succeeded",...}}
sent {"payment_id":13,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":13,...,"status":"succeeded",...}}
```

```text
{"id":14,"event_id":1,"quantity":1,"seats":[70],"status":"paid",...} [200]
```

Hanya webhook pertama yang mengubah data (`updated`). Dua lainnya `ignored`: pembayaran 13 tetap `succeeded`, booking 14 tetap `paid`. Bandingkan dengan pembayaran 11 di langkah 20, yang berakhir `failed`.

## Langkah 21: jalankan dan coba (2/2)

Uang yang datang terlambat: booking 15 (kursi 71), pembayaran 14, lalu ditunggu 11 detik:

```text
$ curl localhost:8080/bookings/15
{"id":15,"event_id":1,"quantity":1,"seats":[],"status":"expired",...} [200]
$ go run ./cmd/fakepay -payment 14 -status succeeded
sent {"payment_id":14,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":14,"booking_id":15,"amount":150000,"status":"refund_needed",...}}
$ curl localhost:8080/bookings/15
{"id":15,"event_id":1,"quantity":1,"seats":[],"status":"expired",...} [200]
```

Booking 15 tetap `expired` dengan `"seats":[]`, tidak menjadi `paid` tanpa kursi seperti booking 12. Pembayarannya ditandai `refund_needed`, jadi tim keuangan tahu uang siapa yang harus dikembalikan.

## Langkah 21: tapi masih ada kekurangan

Pertama, pembeli yang berubah pikiran **tidak bisa membatalkan**. Ia memesan kursi 72 dan 73 (booking 16):

```text
$ curl -X POST localhost:8080/bookings/16/cancel
404 page not found [404]
```

Kursinya tetap tertahan sampai `expires_at` (di production 10 menit), padahal orang lain mungkin ingin membelinya.

Kedua, aturan status hanya ada di **kode Go**. Dari `psql` (atau dari kode lain yang lupa memanggil `CanMove`), status apa pun diterima, termasuk yang tidak ada:

```sql
UPDATE bookings SET status = 'refunded' WHERE id = 14;
```

```text
UPDATE 1
```

```text
$ curl localhost:8080/bookings/14
{"id":14,"event_id":1,"quantity":1,"seats":[70],"status":"refunded",...} [200]
```

`refunded` tidak ada di state machine kita. Booking 14 sekarang tidak bisa dipindahkan ke mana pun, tapi juga bukan status akhir yang kita kenal.

**Sekarang API kita bisa** menerima webhook dobel, terlambat, atau tidak berurutan tanpa merusak status.

## Langkah 22: batal, dan CHECK untuk status

Di langkah ini kamu akan menambah status `cancelled` lewat `POST /bookings/:id/cancel`, dan membuat database ikut menjaga daftar status.

**Masalah:** pembeli tidak bisa membatalkan, dan database menerima status sembarangan.

**Kegunaan:** karena aturannya sudah berupa state machine, menambah `cancelled` cukup **satu baris** di `bookingFlow`. Pemeriksaannya otomatis ikut. Lalu seperti langkah 9, `CHECK` di database menjadi penjaga terakhir untuk siapa pun yang menulis langsung.

## Langkah 22: status booking lengkap

```anim
{
  "title": "Status booking, sekarang dengan cancelled",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "kursi ditahan"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"},
    {"id": "cancelled", "label": "cancelled", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "label": "worker"},
    {"from": "pending", "to": "cancelled", "label": "pembeli batal"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "Booking baru selalu pending: kursinya ditahan sampai expires_at."},
    {"nodes": ["pending", "paid"], "edges": ["pending>paid"], "text": "Webhook succeeded memindahkannya ke paid."},
    {"nodes": ["pending", "expired"], "edges": ["pending>expired"], "text": "Kalau tidak dibayar tepat waktu, worker memindahkannya ke expired dan melepas kursinya."},
    {"nodes": ["pending", "cancelled"], "edges": ["pending>cancelled"], "text": "Baru: pembeli bisa membatalkan sendiri selama masih pending. Kursinya langsung dilepas."},
    {"nodes": ["paid", "cancelled"], "text": "Tidak ada panah dari paid ke cancelled: membatalkan booking yang sudah dibayar ditolak 409 invalid_transition."},
    {"nodes": ["cancelled"], "text": "Begitu juga cancelled ke cancelled: membatalkan dua kali ditolak. Tiga status akhir, tidak ada panah keluar."}
  ]
}
```

## Langkah 22: aturan baru

Di `internal/model/booking.go`: tambah 3 baris, ubah 5 baris.

**Lokasi:** bagian `const` dan `var bookingFlow` · baris 11–19

**Sebelum**

```go:del=3-5,9,11
// Status booking
const (
	StatusPending = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
	StatusPaid    = "paid"
	StatusExpired = "expired" // tidak dibayar tepat waktu; kursinya sudah dilepas
)

// bookingFlow: ke status mana booking boleh pindah dari setiap status (state machine).
// paid dan expired adalah status akhir: tidak bisa pindah ke mana pun.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired},
}
```

**Sesudah**

```go:add=3-6,10,12
// Status booking
const (
	StatusPending   = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
	StatusPaid      = "paid"
	StatusExpired   = "expired"   // tidak dibayar tepat waktu; kursinya sudah dilepas
	StatusCancelled = "cancelled" // dibatalkan pembeli; kursinya sudah dilepas
)

// bookingFlow: ke status mana booking boleh pindah dari setiap status (state machine).
// paid, expired, dan cancelled adalah status akhir: tidak bisa pindah ke mana pun.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
}
```

**Lokasi:** bagian `var` · sisipkan setelah baris 55

**Sesudah**

```go:add=3-4
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
	// ErrInvalidTransition: perpindahan status yang tidak ada di bookingFlow, misalnya paid -> cancelled
	ErrInvalidTransition = errors.New("status change not allowed")
)
```

## Langkah 22: Cancel di repository

```go
// Cancel: kunci booking, cek state machine, lalu lepas kursinya
func (r *BookingGorm) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, id).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if !model.CanMove(b.Status, model.StatusCancelled) { // misalnya sudah paid atau expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: kembalikan tiket, hapus kursi, lalu ganti status (expired atau cancelled).
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func release(tx *gorm.DB, b model.Booking, status string) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", status).Error
}
```

- `release` sekarang menerima status tujuan, jadi dipakai bersama oleh worker (`expired`) dan pembatalan (`cancelled`).
- Booking dikunci `FOR UPDATE` dulu, supaya worker dan pembatalan tidak melepas kursi yang sama dua kali.
- `ErrInvalidTransition` dijawab `409 invalid_transition`.

## Langkah 22: CHECK untuk status

```sql
-- +goose Up
-- penjaga terakhir: status hanya boleh salah satu dari daftar ini
ALTER TABLE bookings
    ADD CONSTRAINT bookings_status_check CHECK (status IN ('pending', 'paid', 'expired', 'cancelled'));
ALTER TABLE payments
    ADD CONSTRAINT payments_status_check CHECK (status IN ('pending', 'succeeded', 'failed', 'refund_needed'));

-- +goose Down
ALTER TABLE payments DROP CONSTRAINT payments_status_check;
ALTER TABLE bookings DROP CONSTRAINT bookings_status_check;
```

Daftar di `CHECK` sama dengan daftar status di model. Kalau nanti ada status baru, keduanya diubah bersama: model di kode, CHECK lewat migration baru.

## Langkah 22: jalankan dan coba (1/3)

Server langkah 22 dinyalakan di database yang sama:

```text
$ go run ./cmd/api
2026/12/30 10:09:46 migrate: partial migration error (type:sql,version:9): ERROR: check constraint "bookings_status_check" of relation "bookings" is violated by some row (SQLSTATE 23514)
exit status 1
```

**Gagal**, dan ini pelajaran langkah 9 lagi: `CHECK` tidak bisa dipasang selama ada baris yang melanggarnya. Baris mana?

```sql
SELECT id, status FROM bookings WHERE status NOT IN ('pending', 'paid', 'expired', 'cancelled');
```

```text
 id |  status
----+----------
 14 | refunded
```

Booking 14 yang kita rusak dengan `psql` di langkah 21. Kembalikan ke status aslinya:

```sql
UPDATE bookings SET status = 'paid' WHERE id = 14;
```

```text
UPDATE 1
```

Lalu start lagi:

```text
2026/12/30 10:09:47 migrate: OK    up 00009_add_status_checks.sql (3.29ms)
```

Migration yang gagal tidak tercatat, jadi goose mencobanya lagi, dan kali ini berhasil. Di production, data selalu dicek dulu sebelum menambah `CHECK`.

## Langkah 22: jalankan dan coba (2/3)

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[74,75]}` | 201 | `{"id":17,...,"seats":[74,75],"status":"pending",...}` |
| `POST /bookings/17/cancel` | 200 | `{"id":17,...,"seats":[],"status":"cancelled",...}` |
| `POST /bookings/17/cancel` | 409 | `{"error":{"code":"invalid_transition","message":"this booking cannot change to that status"}}` |
| `POST /bookings/14/cancel` (sudah `paid`) | 409 | `{"error":{"code":"invalid_transition",...}}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[10,11,20,30,31,40,41,50,60,61,62,63,70,72,73]}` |

- Kursi 74 dan 75 tidak ada di daftar `taken`: langsung kembali kosong.
- Membatalkan dua kali, atau membatalkan booking `paid`, ditolak oleh `CanMove` yang sama.

## Langkah 22: jalankan dan coba (3/3)

Dari `psql`, percobaan yang di langkah 21 berhasil sekarang ditolak database:

```sql
UPDATE bookings SET status = 'refunded' WHERE id = 14;
UPDATE payments SET status = 'done' WHERE booking_id = 14;
```

```text
ERROR:  new row for relation "bookings" violates check constraint "bookings_status_check"
DETAIL:  Failing row contains (14, 1, 1, 2026-12-30 10:09:34.02581+07, refunded, 2026-12-30 10:09:42.023193+07).
ERROR:  new row for relation "payments" violates check constraint "payments_status_check"
DETAIL:  Failing row contains (13, 14, 150000, done, 2026-12-30 10:09:34.04896+07).
```

Kode Go menjaga **perpindahan** (dari mana ke mana). `CHECK` menjaga **nilai** (status yang dikenal saja). Keduanya saling melengkapi.

## Langkah 22: tapi masih ada kekurangan

Pembeli membuka halaman bayar di **dua tab**. Setiap tab membuat Idempotency-Key sendiri (`tab-1` dan `tab-2`), jadi menurut langkah 17 keduanya permintaan berbeda. Booking 18 (kursi 80):

```text
{"id":15,"booking_id":18,"amount":150000,"status":"pending",...} [201]
{"id":16,"booking_id":18,"amount":150000,"status":"pending",...} [201]
```

Pembeli membayar di kedua tab, dan payment gateway mengirim dua webhook:

```text
sent {"payment_id":15,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":15,...,"status":"succeeded",...}}
sent {"payment_id":16,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":16,...,"status":"refund_needed",...}}
```

```text
 id | booking_id | amount |    status
----+------------+--------+---------------
 15 |         18 | 150000 | succeeded
 16 |         18 | 150000 | refund_needed
```

State machine mencegah data rusak (pembayaran kedua ditandai `refund_needed`), tapi uangnya **sudah ditarik dua kali**. Lebih baik pembayaran kedua tidak pernah dibuat.

**Sekarang API kita bisa** membatalkan booking, dan database menolak status yang tidak dikenal.

## Langkah 23: satu pembayaran aktif per booking

Di langkah ini kamu akan membuat database menolak pembayaran kedua selama yang pertama masih berjalan atau sudah berhasil.

**Masalah:** dua tab dengan dua key membuat dua pembayaran untuk satu booking.

**Kegunaan:** **partial unique index**: aturan UNIQUE yang hanya berlaku untuk sebagian baris. Di sini: `booking_id` harus unik **di antara pembayaran yang `pending` atau `succeeded`**. Pembayaran `failed` tidak dihitung, jadi pembeli tetap bisa mencoba lagi setelah gagal.

| Pembayaran booking 19 | Dihitung index? |
| --- | --- |
| `pending` | ya: hanya boleh satu |
| `succeeded` | ya: hanya boleh satu |
| `failed`, `refund_needed` | tidak: boleh berapa saja |

```sql
-- +goose Up
-- data lama: kalau satu booking punya lebih dari satu pembayaran aktif, yang pertama dibiarkan,
-- sisanya ditandai refund_needed (uangnya harus dikembalikan)
UPDATE payments p
SET status = 'refund_needed'
WHERE p.status IN ('pending', 'succeeded')
  AND EXISTS (
    SELECT 1 FROM payments q
    WHERE q.booking_id = p.booking_id AND q.status IN ('pending', 'succeeded') AND q.id < p.id
  );

-- satu booking hanya boleh punya satu pembayaran yang sedang berjalan atau sudah berhasil
CREATE UNIQUE INDEX payments_one_active_per_booking
    ON payments (booking_id) WHERE status IN ('pending', 'succeeded');

-- +goose Down
DROP INDEX payments_one_active_per_booking;
```

Bagian pertama membereskan data lama dulu (pelajaran dari langkah 9 dan 22: index tidak bisa dibuat selama ada data yang melanggarnya).

## Langkah 23: menerjemahkan error

Di `internal/repository/payment.go`: tambah 5 baris, ubah 2 baris.

**Lokasi:** method `PaymentGorm.CreateWithKey` · baris 71–72

**Sebelum**

```go:del=3-4
			return nil
		}
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini
		if err := tx.Create(p).Error; err != nil {
			return err
		}
```

**Sesudah**

```go:add=3-9
			return nil
		}
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini.
		//    Index payments_one_active_per_booking menolak pembayaran aktif kedua untuk booking yang sama.
		err := tx.Create(p).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrPaymentExists // ROLLBACK: key ini juga batal, jadi boleh dipakai lagi
		}
		if err != nil {
			return err
		}
```

`ErrPaymentExists` dijawab `409 payment_exists`. Karena transaksinya ROLLBACK, key yang dipakai juga ikut batal, jadi boleh dipakai lagi nanti.

## Langkah 23: jalankan dan coba (1/2)

Saat start, migration membereskan data lama. Booking 2 dari langkah 16 (klik dua kali) punya dua pembayaran `succeeded`:

```text
2026/12/30 10:09:50 migrate: OK    up 00010_one_active_payment.sql (14.77ms)
```

```text
 id | booking_id |    status
----+------------+---------------
  2 |          2 | succeeded
  3 |          2 | refund_needed
```

Yang pertama dibiarkan, yang kedua ditandai `refund_needed`. Uang dobel dari langkah 16 akhirnya tercatat untuk dikembalikan.

## Langkah 23: jalankan dan coba (2/2)

Dua tab untuk booking 19 (kursi 90):

| Langkah | Hasil |
| --- | --- |
| `POST /bookings/19/pay` key `tab-a` | 201 `{"id":17,"booking_id":19,"amount":150000,"status":"pending",...}` |
| `POST /bookings/19/pay` key `tab-b` | 409 `{"error":{"code":"payment_exists","message":"this booking already has a payment in progress or paid"}}` |
| `fakepay -payment 17 -status failed` | `-> 200 {"result":"updated","payment":{"id":17,...,"status":"failed",...}}` |
| `POST /bookings/19/pay` key `tab-b` | 201 `{"id":19,"booking_id":19,"amount":150000,"status":"pending",...}` |
| `fakepay -payment 19 -status succeeded` | `-> 200 {"result":"updated","payment":{"id":19,...,"status":"succeeded",...}}` |
| `GET /bookings/19` | 200 `{"id":19,...,"seats":[90],"status":"paid",...}` |

```text
 id | booking_id |  status
----+------------+-----------
 17 |         19 | failed
 19 |         19 | succeeded
```

Tab kedua ditolak selama pembayaran pertama masih berjalan. Setelah pembayaran pertama gagal, mencoba lagi boleh, dan berhasil. (Nomor 18 terlewat karena `INSERT` yang di-ROLLBACK tetap memakai satu nomor dari `BIGSERIAL`.)

## Langkah 23: dicoba langsung di psql

Penjaganya ada di database, bukan di Go. Buktinya: di database baru dengan migration langkah 23 (`booking_s23`), booking 1 sudah punya pembayaran `succeeded`. Lalu kita menulis langsung dengan psql, tanpa melewati API:

```bash
psql "postgres://booking:booking@127.0.0.1:15434/booking_s23" \
  -c "INSERT INTO payments (booking_id, amount, status) VALUES (1, 150000, 'pending')"
```

```text
ERROR:  duplicate key value violates unique constraint "payments_one_active_per_booking"
DETAIL:  Key (booking_id)=(1) already exists.
```

| Status yang ditulis | Hasil |
| --- | --- |
| `pending` | `ERROR: duplicate key ... "payments_one_active_per_booking"` |
| `failed` | `INSERT 0 1` |
| `refund_needed` | `INSERT 0 1` |

Index ini hanya berlaku untuk baris `pending` dan `succeeded` (`WHERE status IN (...)`). Pembayaran yang gagal atau harus dikembalikan boleh ada berapa pun.

## Langkah 23: tapi masih ada kekurangan

Alur booking dan pembayaran sudah aman. Sekarang lihat **siapa** yang memakainya. Pembeli memesan kursi 95 dan 96 (booking 20). Orang lain, cukup dengan menebak nomor:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/20` | 200 | `{"id":20,...,"seats":[95,96],"status":"pending",...}` |
| `POST /bookings/20/cancel` | 200 | `{"id":20,...,"seats":[],"status":"cancelled",...}` |
| `POST /events` `{"name":"Konser Palsu",...,"price":1000,"quota":5}` | 201 | `{"id":3,"name":"Konser Palsu",...,"price":1000,"quota":5,"sold":0,"version":1}` |

Orang asing bisa melihat dan **membatalkan** booking milik orang lain, dan siapa pun bisa membuat event. API kita tidak tahu **siapa** yang mengirim request.

**Sekarang API kita bisa** memastikan satu booking hanya punya satu pembayaran yang berjalan atau berhasil.

## Langkah 24: register dan login

Di langkah ini kamu akan membuat akun user: daftar dengan email dan password, lalu login untuk mendapat **token**.

**Masalah:** API tidak tahu siapa yang memesan, jadi siapa pun bisa melihat dan membatalkan booking orang lain.

**Kegunaan:** caranya sama dengan [API Toko Online](#dari-nol--slides) langkah 29 sampai 32. Penjelasan lengkapnya ada di [JWT: Pengantar](#jwt--pengantar). Ringkasnya:

| Bagian | Gunanya |
| --- | --- |
| hash **bcrypt** | password tidak pernah disimpan apa adanya; yang disimpan hanya hasil acakannya |
| token **JWT** | "kartu tanda masuk" dari server: berisi id user dan jam kedaluwarsa, ditandatangani dengan HMAC seperti webhook di langkah 19 |

Di langkah ini kita membuat akun dan tokennya dulu. Memakai token untuk menjaga route baru di langkah 25.

## Langkah 24: tabel users

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```

`email ... UNIQUE`: satu email hanya untuk satu akun, dijaga database seperti kursi di langkah 10.

## Langkah 24: model user

```go
// User: akun pembeli
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	PasswordHash string    `json:"-"` // hash bcrypt; tidak pernah dikirim ke client
	CreatedAt    time.Time `json:"created_at"`
}

// RegisterInput: bcrypt hanya membaca 72 byte pertama, jadi password dibatasi 72
type RegisterInput struct {
	Email    string `json:"email" binding:"required,email,max=254"`
	Password string `json:"password" binding:"required,min=8,max=72"`
}

type LoginInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required"`
}

var (
	ErrEmailTaken = errors.New("email already registered")
	ErrBadLogin   = errors.New("wrong email or password")
)
```

- `json:"-"`: hash password tidak pernah ikut dikirim ke client.
- `max=72`: bcrypt hanya membaca 72 byte pertama. Password lebih panjang ditolak, supaya tidak ada yang mengira sisanya ikut dicek.

## Langkah 24: AuthService

```go
func (s *AuthService) Register(ctx context.Context, in model.RegisterInput) (model.User, error) {
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(strings.TrimSpace(in.Email)), PasswordHash: string(hash)}
	err = s.users.Create(ctx, &u)
	return u, err
}

// Login mengembalikan token kalau email dan password cocok
func (s *AuthService) Login(ctx context.Context, in model.LoginInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(strings.TrimSpace(in.Email)))
	if errors.Is(err, model.ErrNotFound) {
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password)) // kerja yang sama, hasil dibuang
		return "", model.ErrBadLogin
	}
	if err != nil {
		return "", err
	}
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", model.ErrBadLogin
	}
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // id user
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(s.secret)
}
```

- Email dirapikan (`ToLower`, `TrimSpace`) sebelum disimpan dan dicari, jadi `Budi@Example.com` dan `budi@example.com` dianggap sama.
- Email yang tidak terdaftar tetap menjalankan `bcrypt` dengan hash palsu (`dummyHash`). Tanpa ini, login dengan email tidak terdaftar menjawab jauh lebih cepat, dan penyerang bisa menebak email mana yang terdaftar.
- Token berisi `sub` (id user), `iat` (jam dibuat), dan `exp` (kedaluwarsa, 15 menit), ditandatangani dengan HMAC-SHA256.

## Langkah 24: config

Di `config.yaml`: tambah 3 baris.

**Lokasi:** bagian `auth:` · sisipkan setelah baris 11

**Sesudah**

```yaml:add=3-5
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # di production isi lewat env APP_PAYMENT_WEBHOOK_SECRET
  webhook_tolerance: 5m # webhook yang lebih tua dari ini ditolak
auth:
  secret: "ganti-dengan-rahasia-jwt-yang-panjang" # di production isi lewat env APP_AUTH_SECRET
  token_ttl: 15m # token berlaku 15 menit
```

Di `internal/config/config.go`: tambah 3 baris.

**Lokasi:** method `Config.Validate` · sisipkan setelah baris 80

**Sesudah**

```go:add=3-5
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
	check(c.Auth.Secret != exampleJWTSecret, "auth.secret is still the example from config.yaml: set APP_AUTH_SECRET")
	check(len(c.Auth.Secret) >= 32, "auth.secret must be at least 32 characters (got %d)", len(c.Auth.Secret))
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```

`auth.secret` diperiksa saat start seperti secret webhook: minimal 32 karakter, bukan contoh dari `config.yaml`. Isi lewat `APP_AUTH_SECRET`.

## Langkah 24: handler dan route

```go
func (h *AuthHandler) Register(r *gin.Engine) {
	r.POST("/auth/register", h.register)
	r.POST("/auth/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.RegisterInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, u)
}

func (h *AuthHandler) login(c *gin.Context) {
	var in model.LoginInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	token, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"token": token}) // client mengirim token ini di header Authorization
}
```

`UserGorm.Create` menerjemahkan pelanggaran UNIQUE (`23505`) menjadi `ErrEmailTaken`, dan `fail` menjawabnya `409 email_taken`. Login yang salah dijawab `401 bad_login`.

## Langkah 24: jalankan dan coba (1/3)

Database baru. Dengan kode langkah 23, satu booking dibuat dulu (booking 1, kursi 1), sebelum ada akun. Lalu server langkah 24, tanpa secret:

```text
$ go run ./cmd/api
2026/12/30 10:20:24 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
exit status 1
```

Dengan `export APP_AUTH_SECRET=$(openssl rand -hex 32)`:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `budi@example.com`, `rahasia123` | 201 | `{"id":1,"email":"budi@example.com","created_at":"2026-12-30T10:20:25.838342092+07:00"}` |
| `POST /auth/register` `Budi@Example.com`, `lainlagi99` | 409 | `{"error":{"code":"email_taken","message":"email is already registered"}}` |
| `POST /auth/register` `ani@example.com`, `pendek` | 400 | `{"error":{"code":"validation_failed","fields":{"password":"min=8"},...}}` |
| `POST /auth/register` `bukan-email`, `rahasia123` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email"},...}}` |
| `POST /auth/register` `ani@example.com`, `rahasiaani` | 201 | `{"id":3,"email":"ani@example.com",...}` |

Baris kedua: huruf besar tetap dianggap email budi. Ani mendapat id 3: id 2 terpakai oleh `INSERT` yang ditolak UNIQUE.

## Langkah 24: jalankan dan coba (2/3)

Yang tersimpan di database:

```sql
SELECT id, email, left(password_hash, 29) AS hash_awal, length(password_hash) AS panjang FROM users ORDER BY id;
```

```text
 id |      email       |           hash_awal           | panjang
----+------------------+-------------------------------+---------
  1 | budi@example.com | $2a$10$VPstECo92DVdaFpV0Ttbve |      60
  3 | ani@example.com  | $2a$10$XoqJP1lbkwQQSCfuOuJXv. |      60
```

Tidak ada `rahasia123` di mana pun. `$2a$` = bcrypt, `10` = tingkat kesulitan (`DefaultCost`), lalu garam acak dan hasilnya, total 60 karakter.

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjAxNzI2LCJpYXQiOjE3OTg2MDA4MjZ9.kGXHXcluAYjVVrj_d4Lf2aRSxijo-5A4D4cFaXRfiaM"}` |

Token terdiri dari tiga bagian dipisah titik. Bagian tengah hanya base64, bisa dibaca siapa saja:

```text
$ echo '<token>' | cut -d. -f2 | tr '_-' '/+' | base64 -d
{"sub":"1","exp":1798601726,"iat":1798600826}
```

`exp - iat` = 900 detik = 15 menit, sesuai `token_ttl`. Karena isinya bisa dibaca, token tidak boleh berisi rahasia. Yang membuatnya aman adalah bagian ketiga: tanda tangan.

## Langkah 24: jalankan dan coba (3/3)

Apakah penyerang bisa tahu email mana yang terdaftar dari lama jawaban login? Tiga kali password salah untuk budi, lalu tiga kali email yang tidak ada:

```bash
for i in 1 2 3; do curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah123"}'; done
```

| Email | Percobaan 1 | Percobaan 2 | Percobaan 3 |
| --- | --- | --- | --- |
| `budi@example.com` (terdaftar) | 401, 0.049885s | 401, 0.052460s | 401, 0.051010s |
| `tidakada@example.com` | 401, 0.053663s | 401, 0.052616s | 401, 0.053080s |

Jawaban dan lamanya sama (sekitar 50 ms, waktu bcrypt). Itu hasil kerja `dummyHash`.

## Langkah 24: tapi masih ada kekurangan

Token sudah dibuat, tapi **tidak ada yang memeriksanya**:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[2]}` tanpa token | 201 | `{"id":2,"event_id":1,"quantity":1,"seats":[2],"status":"pending",...}` |
| sama, `{"seats":[3]}` dengan token budi | 201 | `{"id":3,"event_id":1,"quantity":1,"seats":[3],"status":"pending",...}` |
| sama, `{"seats":[4]}` dengan `Authorization: Bearer ngawur` | 201 | `{"id":4,"event_id":1,"quantity":1,"seats":[4],"status":"pending",...}` |

Ketiganya sama persis. Booking 3 tidak tercatat milik budi, dan token ngawur pun diterima. Bahkan tidak ada kolom untuk mencatat pemilik booking.

**Sekarang API kita bisa** mendaftarkan user dengan password yang aman, dan memberi token saat login.

## Langkah 25: wajib login untuk memesan

Di langkah ini kamu akan mewajibkan token yang sah untuk memesan, melihat, membatalkan, dan membayar booking, dan mencatat **pemilik** setiap booking.

**Masalah:** token diabaikan, dan booking tidak punya pemilik.

**Kegunaan:** **middleware** memeriksa token sebelum handler berjalan. Kalau tidak sah, request berhenti di situ dengan `401`. Kalau sah, id user dititipkan ke context, dan service mencatatnya di booking.

```anim
{
  "title": "Token dipakai di setiap request",
  "layout": "sequence",
  "nodes": [
    {"id": "c", "label": "client"},
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "c", "to": "mw", "id": "req", "label": "Bearer token"},
    {"from": "mw", "to": "mw", "id": "chk", "label": "tanda tangan, exp"},
    {"from": "mw", "to": "c", "id": "no", "label": "401", "dashed": true},
    {"from": "mw", "to": "h", "id": "ok", "label": "userID = 1"},
    {"from": "h", "to": "c", "id": "res", "label": "201, user_id 1", "dashed": true}
  ],
  "steps": [
    {"nodes": ["c", "mw"], "edges": ["req"], "token": {"edge": "req", "label": "JWT"}, "text": "Client mengirim token dari login di header Authorization: Bearer <token>."},
    {"nodes": ["mw"], "edges": ["chk"], "text": "Middleware menghitung ulang tanda tangan dengan auth.secret, lalu memeriksa exp."},
    {"nodes": ["mw", "c"], "edges": ["no"], "text": "Tanda tangan salah, token kedaluwarsa, atau tidak ada token: berhenti di sini dengan 401. Handler tidak pernah berjalan."},
    {"nodes": ["mw", "h"], "edges": ["ok"], "token": {"edge": "ok", "label": "1"}, "text": "Token sah: id user (sub) dititipkan dengan c.Set, lalu c.Next() menjalankan handler."},
    {"nodes": ["h", "c"], "edges": ["res"], "text": "Handler membaca id itu dengan middleware.UserID(c), dan booking baru tercatat milik user 1."}
  ]
}
```

## Langkah 25: kolom pemilik

```sql
-- +goose Up
-- pemilik booking; NULL untuk booking lama yang dibuat sebelum ada login
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
```

`user_id` boleh `NULL`, untuk booking lama yang dibuat sebelum ada login.

Di `internal/model/booking.go`: tambah 1 baris.

**Lokasi:** struct `Booking` · sisipkan setelah baris 31

**Sesudah**

```go:add=3
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	UserID    *int64     `json:"user_id"`        // pemilik booking; nil untuk booking lama
	Quantity  int        `json:"quantity"`       // jumlah tiket di pesanan ini
	Seats     []int      `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
```

## Langkah 25: ParseToken dan middleware

```go
// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id user
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

- `WithValidMethods([]string{"HS256"})` menolak token dengan algoritma lain, termasuk `none` (token tanpa tanda tangan).
- `WithExpirationRequired` menolak token tanpa `exp`.

```go
// RequireLogin: route di belakangnya hanya untuk request dengan header Authorization: Bearer <token> yang valid
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
		c.Set("userID", id) // dibaca handler lewat UserID(c)
		c.Next()
	}
}

// UserID: id user yang sedang login (diisi RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
```

`strings.CutPrefix` memisahkan kata `Bearer ` dari tokennya. Header tanpa `Bearer ` juga ditolak.

## Langkah 25: route di belakang middleware (1/2)

Di `internal/handler/booking.go`: tambah 2 baris, ubah 5 baris.

**Lokasi:** bagian `import` · sisipkan setelah baris 7

**Sesudah**

```go:add=3
	"github.com/gin-gonic/gin"

	"booking/internal/middleware"
	"booking/internal/model"
	"booking/internal/service"
```

**Lokasi:** method `BookingHandler.Register` · baris 20–24

**Sebelum**

```go:del=3-4,6-7
}

func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings/:id", h.get)
	r.POST("/bookings/:id/cancel", h.cancel)
}
```

**Sesudah**

```go:add=3-5,7-8
}

// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth)
func (h *BookingHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings/:id", auth, h.get)
	r.POST("/bookings/:id/cancel", auth, h.cancel)
}
```

**Lokasi:** method `BookingHandler.book` · baris 37

**Sebelum**

```go:del=3
		return
	}
	b, err := h.svc.Book(c.Request.Context(), eventID, in)
	if err != nil {
		fail(c, err)
```

**Sesudah**

```go:add=3
		return
	}
	b, err := h.svc.Book(c.Request.Context(), middleware.UserID(c), eventID, in)
	if err != nil {
		fail(c, err)
```

## Langkah 25: route di belakang middleware (2/2)

Di `cmd/api/main.go`: tambah 2 baris, ubah 3 baris.

**Lokasi:** fungsi `main` · baris 52–60

**Sebelum**

```go:del=3,10-11
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
	auth := handler.NewAuthHandler(service.NewAuthService(repository.NewUserGorm(db), cfg.Auth))
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)

	handler.JSONFieldNames()
	r := gin.Default()
	auth.Register(r)
	events.Register(r)
	bookings.Register(r)
	payments.Register(r)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

**Sesudah**

```go:add=3-4,9,12-13
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
	authSvc := service.NewAuthService(repository.NewUserGorm(db), cfg.Auth)
	auth := handler.NewAuthHandler(authSvc)
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)

	handler.JSONFieldNames()
	r := gin.Default()
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
	events.Register(r)
	bookings.Register(r, requireLogin)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

`PaymentHandler.Register` mendapat middleware yang sama, dan `Book` di service menerima `userID` lalu mengisi `Booking.UserID`. `GET /events/:id/seats` tetap terbuka: siapa saja boleh melihat kursi kosong.

## Langkah 25: jalankan dan coba (1/3)

Saat start, migration menambah kolom. Booking lama tidak punya pemilik:

```text
2026/12/30 10:20:28 migrate: OK    up 00012_add_booking_owner.sql (3.62ms)
```

```text
 id | user_id | status
----+---------+---------
  1 |         | pending
  2 |         | pending
  3 |         | pending
  4 |         | pending
```

Budi login, lalu memesan kursi 10:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `POST /events/1/bookings` token budi | 201 | `{"id":5,"event_id":1,"user_id":1,"quantity":1,"seats":[10],"status":"pending",...}` |
| `GET /bookings/5` token budi | 200 | `{"id":5,"event_id":1,"user_id":1,...,"seats":[10],...}` |
| `GET /events/1/seats` tanpa token | 200 | `{"event_id":1,"taken":[1,2,3,4,10]}` |

Booking 5 tercatat milik user 1 (`"user_id":1`).

## Langkah 25: jalankan dan coba (2/3)

Token yang salah, semua untuk `GET /bookings/5`:

| Header `Authorization` | Status |
| --- | --- |
| tidak ada | 401 |
| token budi, tanpa kata `Bearer ` | 401 |
| `Bearer xxx.yyy.zzz` | 401 |
| `Bearer` + token buatan sendiri: isi `{"sub":"1",...}`, ditandatangani dengan secret tebakan | 401 |
| `Bearer` + token `{"alg":"none"}` tanpa tanda tangan | 401 |

Semua dijawab `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}`. Baris keempat paling penting: isi token bisa ditulis siapa saja (`sub` 1 = budi), tapi tanpa `auth.secret` tanda tangannya tidak cocok. Baris kelima ditolak oleh `WithValidMethods`.

## Langkah 25: jalankan dan coba (3/3)

Token yang kedaluwarsa. Server dijalankan dengan token berlaku 3 detik:

```bash
APP_AUTH_TOKEN_TTL=3s go run ./cmd/api
```

| Waktu | Request (token baru budi) | Status |
| --- | --- | --- |
| langsung setelah login | `GET /bookings/5` | 200 |
| 4 detik kemudian | `GET /bookings/5` | 401 |

Token yang sama, ditolak setelah `exp` lewat. Pembeli harus login lagi.

## Langkah 25: tapi masih ada kekurangan

Login saja tidak cukup. Ani login dengan akunnya sendiri (token sah), lalu membuka booking budi:

| Request (token ani) | Status | Response |
| --- | --- | --- |
| `GET /bookings/5` | 200 | `{"id":5,"event_id":1,"user_id":1,...,"seats":[10],"status":"pending",...}` |
| `POST /bookings/5/cancel` | 200 | `{"id":5,"event_id":1,"user_id":1,...,"seats":[],"status":"cancelled",...}` |
| `GET /bookings/1` | 200 | `{"id":1,"event_id":1,"user_id":null,...,"seats":[1],...}` |

Ani **membatalkan booking budi**, padahal jawabannya sendiri menulis `"user_id":1`. API kita tahu **siapa** yang mengirim request, tapi belum memeriksa apakah booking itu **miliknya**.

**Sekarang API kita bisa** menolak request tanpa token yang sah, dan mencatat pemilik setiap booking baru.

## Langkah 26: hanya pemilik booking

Di langkah ini kamu akan membuat booking hanya bisa dilihat, dibatalkan, dan dibayar oleh pemiliknya.

**Masalah:** ani bisa membatalkan booking budi.

**Kegunaan:** pemeriksaan **kepemilikan**: apakah booking **ini** milik user **ini**? Middleware tidak bisa menjawabnya, karena harus membaca booking-nya dulu dari database. Jadi tempatnya di service.

| Request | Pemeriksa | Pertanyaan |
| --- | --- | --- |
| semua route booking | middleware (langkah 25) | sudah login? |
| `GET`, `cancel`, `pay` satu booking | service (langkah ini) | booking ini miliknya? |

## Langkah 26: kepemilikan di service

Di `internal/service/booking.go`: tambah 15 baris, ubah 3 baris.

**Lokasi:** method `BookingService.Get`, method `BookingService.Get` baru, method `BookingService.ListMine`, … · baris 30–35

**Sebelum**

```go:del=3-4,8
}

func (s *BookingService) Get(ctx context.Context, id int64) (model.Booking, error) {
	return s.bookings.Get(ctx, id)
}

// Cancel: hanya booking pending yang boleh dibatalkan (lihat model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	return s.bookings.Cancel(ctx, id)
}
```

**Sesudah**

```go:add=3-16,20-23
}

// Get: booking milik orang lain dijawab "tidak ada" (404), supaya tidak bocor apakah id itu dipakai
func (s *BookingService) Get(ctx context.Context, userID, id int64) (model.Booking, error) {
	b, err := s.bookings.Get(ctx, id)
	if err != nil {
		return model.Booking{}, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

func (s *BookingService) ListMine(ctx context.Context, userID int64) ([]model.Booking, error) {
	return s.bookings.ListByUser(ctx, userID)
}

// Cancel: hanya booking pending yang boleh dibatalkan (lihat model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
	if _, err := s.Get(ctx, userID, id); err != nil { // hanya pemiliknya
		return model.Booking{}, err
	}
	return s.bookings.Cancel(ctx, id)
}
```

- Booking milik orang lain dijawab **404**, bukan 403. Dengan 403, penyerang tahu bahwa booking nomor itu ada.
- Booking lama (`user_id` `NULL`) tidak punya pemilik, jadi tidak bisa dibuka siapa pun lewat API.
- `Cancel` memanggil `Get` dulu, jadi aturan kepemilikannya hanya ditulis sekali.

## Langkah 26: Pay

`Pay` di `PaymentService` mendapat pemeriksaan yang sama di langkah pertamanya:

Di `internal/service/payment.go`: tambah 8 baris, ubah 2 baris.

**Lokasi:** method `PaymentService.Pay` · baris 24–25

**Sebelum**

```go:del=3-4
// Pay membuat pembayaran (status pending) satu kali untuk satu key. Request ulang dengan key yang sama
// mendapat pembayaran yang sama (replayed = true). Hasilnya datang nanti lewat webhook.
func (s *PaymentService) Pay(ctx context.Context, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. key ini pernah dipakai? kirim ulang hasil pertama
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
```

**Sesudah**

```go:add=3-12
// Pay membuat pembayaran (status pending) satu kali untuk satu key. Request ulang dengan key yang sama
// mendapat pembayaran yang sama (replayed = true). Hasilnya datang nanti lewat webhook.
func (s *PaymentService) Pay(ctx context.Context, userID int64, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. hanya pemilik booking yang boleh membayarnya
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Payment{}, false, model.ErrNotFound
	}
	// 2. key ini pernah dipakai? kirim ulang hasil pertama
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
```

## Langkah 26: daftar booking

Route baru `GET /bookings`: daftar booking milik user yang login.

```go
func (r *BookingGorm) ListByUser(ctx context.Context, userID int64) ([]model.Booking, error) {
	list := []model.Booking{}
	if err := r.db.WithContext(ctx).Where("user_id = ?", userID).Order("id DESC").Find(&list).Error; err != nil {
		return nil, err
	}
	// semua kursi dalam satu query (bukan satu query per booking)
	var seats []model.Seat
	ids := make([]int64, len(list))
	for i, b := range list {
		ids[i] = b.ID
	}
	if err := r.db.WithContext(ctx).Where("booking_id IN ?", ids).Order("seat_no").Find(&seats).Error; err != nil {
		return nil, err
	}
	for i := range list {
		list[i].Seats = []int{}
		for _, s := range seats {
			if s.BookingID == list[i].ID {
				list[i].Seats = append(list[i].Seats, s.SeatNo)
			}
		}
	}
	return list, nil
}
```

Kursi semua booking diambil dalam **satu** query (`WHERE booking_id IN ...`), bukan satu query per booking. Dengan 50 booking, itu 2 query, bukan 51.

## Langkah 26: jalankan dan coba

Budi memesan kursi 20 dan 21 (booking 6), ani memesan kursi 30 (booking 7):

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/6` token ani | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/6/cancel` token ani | 404 | `{"error":{"code":"not_found",...}}` |
| `POST /bookings/6/pay` token ani | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/999` token ani | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/1` token budi (booking lama) | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/6` token budi | 200 | `{"id":6,"event_id":1,"user_id":1,"quantity":2,"seats":[20,21],...}` |
| `GET /bookings` token ani | 200 | `[{"id":7,"event_id":1,"user_id":3,"quantity":1,"seats":[30],...}]` |
| `GET /bookings` token budi | 200 | `[{"id":6,...,"seats":[20,21],...},{"id":5,...,"seats":[],"status":"cancelled",...}]` |

Bandingkan baris pertama dan keempat: booking budi dan booking yang tidak ada mendapat jawaban **sama persis**. Untuk ani, booking budi seolah-olah tidak ada. Daftar budi juga memuat booking 5 yang dibatalkan ani di langkah 25: kerusakan itu sudah terjadi.

## Langkah 26: tapi masih ada kekurangan

Booking sudah aman. Tapi lihat route event. Tanpa token sama sekali:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' \
  -d '{"name":"Konser Palsu","starts_at":"2027-06-01T19:00:00+07:00","price":1,"quota":5}'
```

```text
{"id":3,"name":"Konser Palsu","starts_at":"2027-06-01T19:00:00+07:00","price":1,"quota":5,"sold":0,"version":1} [201]
```

Lebih parah, ani (pembeli biasa) mengubah harga Konser Senja dari 150000 menjadi 1000:

| Request | Status | Response |
| --- | --- | --- |
| `PUT /events/1` token ani, `"price":1000,"version":1` | 200 | `{"id":1,"name":"Konser Senja",...,"price":1000,"quota":100,"sold":7,"version":2}` |

Pembeli berikutnya membayar 1000 rupiah per kursi. (Harganya kita kembalikan ke 150000, juga tanpa token, dan juga berhasil.) Siapa pun bisa membuat dan mengubah event.

**Sekarang API kita bisa** menjaga setiap booking hanya untuk pemiliknya.

## Langkah 27: admin

Di langkah ini kamu akan membuat hanya **admin** yang boleh membuat dan mengubah event.

**Masalah:** pembeli biasa, bahkan tanpa login, bisa membuat event dan mengubah harga.

**Kegunaan:** **role** (peran): user `customer` atau `admin`. Berbeda dengan kepemilikan, role berlaku untuk **seluruh route**, tidak perlu membaca data apa pun. Jadi tempatnya di middleware, tepat setelah `RequireLogin`.

```sql
-- +goose Up
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
    CONSTRAINT users_role_check CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```

Kolom `role` dengan nilai awal `customer`. `CHECK` menolak role selain `customer` dan `admin`.

## Langkah 27: model user

Di `internal/model/user.go`: tambah 7 baris, ubah 1 baris.

**Lokasi:** struct `User` dan bagian `const` baru · baris 8–11

**Sebelum**

```go:del=3
)

// User: akun pembeli
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	PasswordHash string    `json:"-"` // hash bcrypt; tidak pernah dikirim ke client
	CreatedAt    time.Time `json:"created_at"`
```

**Sesudah**

```go:add=3-9,13
)

// Role user
const (
	RoleCustomer = "customer" // pembeli: hanya mengurus booking miliknya sendiri
	RoleAdmin    = "admin"    // pengelola: boleh membuat dan mengubah event
)

// User: akun pembeli atau admin
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	Role         string    `json:"role" gorm:"default:customer"`
	PasswordHash string    `json:"-"` // hash bcrypt; tidak pernah dikirim ke client
	CreatedAt    time.Time `json:"created_at"`
```

## Langkah 27: role di dalam token

Di `internal/service/auth.go`: tambah 7 baris, ubah 9 baris.

**Lokasi:** struct `claims` baru · sisipkan setelah baris 16

**Sesudah**

```go:add=3-8
	"booking/internal/repository"
)

// claims: isi token. Role ikut disimpan, jadi middleware tidak perlu bertanya ke database.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// AuthService: register, login, dan token JWT
```

**Lokasi:** method `AuthService.Login` dan method `AuthService.ParseToken` · baris 55–71

**Sebelum**

```go:del=3,7-8,11-14,17,19
	}
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // id user
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(s.secret)
}

// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id user
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

**Sesudah**

```go:add=3,7-8,11-14,17,19-20
	}
	now := time.Now()
	c := claims{Role: u.Role, RegisteredClaims: jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // id user
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(s.secret)
}

// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id dan role user
func (s *AuthService) ParseToken(token string) (int64, string, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, "", err
	}
	id, err := strconv.ParseInt(c.Subject, 10, 64)
	return id, c.Role, err
}
```

Role ikut disimpan di token, jadi middleware tidak perlu membaca database di setiap request. Akibatnya: kalau role user diubah, token lamanya masih membawa role lama sampai ia login lagi.

## Langkah 27: RequireAdmin

```go
// RequireAdmin dipasang setelah RequireLogin: user yang bukan admin mendapat 403
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": gin.H{
				"code": "forbidden", "message": "admin only",
			}})
			return
		}
		c.Next()
	}
}
```

Di `internal/handler/event.go`: tambah 1 baris, ubah 3 baris.

**Lokasi:** method `EventHandler.Register` · baris 20–24

**Sebelum**

```go:del=3,6-7
}

func (h *EventHandler) Register(r *gin.Engine) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", h.create)
	r.PUT("/events/:id", h.update)
}
```

**Sesudah**

```go:add=3-4,7-8
}

// Register: membaca event boleh siapa saja; membuat dan mengubah hanya admin
func (h *EventHandler) Register(r *gin.Engine, login, admin gin.HandlerFunc) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", login, admin, h.create)
	r.PUT("/events/:id", login, admin, h.update)
}
```

## Langkah 27: urutan middleware

```anim
{
  "title": "POST /events melewati dua middleware",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "POST /events"},
    {"id": "login", "label": "RequireLogin", "sub": "token sah? 401"},
    {"id": "admin", "label": "RequireAdmin", "sub": "role admin? 403"},
    {"id": "h", "label": "create", "sub": "201"}
  ],
  "edges": [
    {"from": "req", "to": "login"},
    {"from": "login", "to": "admin", "label": "role"},
    {"from": "admin", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "text": "Request membuat event masuk ke route POST /events."},
    {"nodes": ["req", "login"], "edges": ["req>login"], "text": "RequireLogin memeriksa token. Tanpa token yang sah: 401, berhenti."},
    {"nodes": ["login", "admin"], "edges": ["login>admin"], "text": "Token sah: id dan role dititipkan ke context. RequireAdmin membaca role itu. Bukan admin: 403, berhenti."},
    {"nodes": ["admin", "h"], "edges": ["admin>h"], "text": "Hanya admin yang sampai ke handler. Urutannya penting: RequireAdmin butuh role yang diisi RequireLogin."}
  ]
}
```

## Langkah 27: jalankan dan coba (1/2)

Setelah migration, semua user menjadi `customer`:

```text
 id |      email       |   role
----+------------------+----------
  1 | budi@example.com | customer
  3 | ani@example.com  | customer
```

Budi login (token lama), lalu dijadikan admin lewat `psql`. Role yang tidak dikenal ditolak CHECK:

```sql
UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';
UPDATE users SET role = 'superadmin' WHERE email = 'ani@example.com';
```

```text
UPDATE 1
ERROR:  new row for relation "users" violates check constraint "users_role_check"
```

| Request `POST /events` "Festival Kopi" | Status | Response |
| --- | --- | --- |
| token ani | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| tanpa token | 401 | `{"error":{"code":"unauthorized",...}}` |
| token lama budi | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| token budi setelah login lagi | 201 | `{"id":4,"name":"Festival Kopi",...,"price":50000,"quota":200,"sold":0,"version":1}` |
| `PUT /events/1` token ani, `"price":1000` | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |

## Langkah 27: jalankan dan coba (2/2)

Kenapa token lama budi ditolak? Isi kedua tokennya:

```text
token lama:            {"role":"customer","sub":"1","exp":1798601739,"iat":1798600839}
token setelah login:   {"role":"admin","sub":"1","exp":1798601739,"iat":1798600839}
```

Ini catatan di slide sebelumnya: role dibaca dari token, bukan dari database. Paling lama 15 menit (`token_ttl`), token lama habis sendiri.

Admin juga **tidak** otomatis boleh membuka booking orang lain. Ani memesan kursi 40 (booking 8):

```text
$ curl localhost:8080/bookings/8 -H 'Authorization: Bearer <token admin budi>'
{"error":{"code":"not_found","message":"not found"}} [404]
```

Role mengatur **event**. Kepemilikan dari langkah 26 tetap mengatur **booking**.

## Langkah 27: tapi masih ada kekurangan

Halaman detail event dibuka terus oleh calon pembeli: setiap orang yang memilih kursi memanggil `GET /events/1` berkali-kali. Kita hitung berapa kali PostgreSQL membaca tabel `events` (statistik bawaan PostgreSQL):

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'events';
```

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 32 |
| setelah 200 kali `GET /events/1` | 232 |

200 request = **200 kali membaca database**, untuk data yang sama persis. Saat penjualan tiket dibuka, ribuan orang membuka halaman yang sama, dan semuanya mengantre di database yang juga sedang sibuk melayani booking.

(Statistik ini dikirim PostgreSQL dengan sedikit jeda, jadi sebelum setiap pengukuran kita menunggu 12 detik.)

**Sekarang API kita bisa** membedakan admin dan pembeli: hanya admin yang mengelola event.

## Langkah 28: Redis cache untuk detail event

Di langkah ini kamu akan menyimpan salinan detail event di **Redis**, supaya request berikutnya tidak perlu ke database.

**Masalah:** setiap `GET /events/:id` membaca database.

**Kegunaan:** **Redis** adalah database kecil yang menyimpan data di memori, jadi sangat cepat. Polanya **cache-aside**, sama dengan [API Toko Online](#dari-nol--slides) langkah 16 sampai 18 (penjelasan lengkap di [Caching: Cache-Aside](#caching--cache-aside)):

| Langkah | Kalau ada di Redis (HIT) | Kalau tidak ada (MISS) |
| --- | --- | --- |
| 1 | kirim salinan dari Redis | baca dari PostgreSQL |
| 2 | selesai, database tidak disentuh | simpan salinannya ke Redis, dengan umur (TTL) 5 detik |

Kita mulai dengan versi paling sederhana: salinan hanya hilang saat umurnya habis.

## Langkah 28: idenya

```anim
{
  "title": "GET /events/1 dengan cache-aside",
  "layout": "sequence",
  "nodes": [
    {"id": "api", "label": "API"},
    {"id": "r", "label": "Redis"},
    {"id": "db", "label": "PostgreSQL"}
  ],
  "edges": [
    {"from": "api", "to": "r", "id": "get1", "label": "GET key"},
    {"from": "r", "to": "api", "id": "nil", "label": "kosong: MISS", "dashed": true},
    {"from": "api", "to": "db", "id": "sel", "label": "SELECT event 1"},
    {"from": "api", "to": "r", "id": "set", "label": "SET key, 5 detik"},
    {"from": "api", "to": "r", "id": "get2", "label": "GET key lagi"},
    {"from": "r", "to": "api", "id": "hit", "label": "ada: HIT", "dashed": true}
  ],
  "steps": [
    {"nodes": ["api", "r"], "edges": ["get1"], "token": {"edge": "get1", "label": "?"}, "text": "Request pertama: API bertanya ke Redis dengan key booking:event:v1:1."},
    {"nodes": ["r", "api"], "edges": ["nil"], "text": "Belum ada. Ini MISS."},
    {"nodes": ["api", "db"], "edges": ["sel"], "token": {"edge": "sel", "label": "SQL"}, "text": "API membaca event 1 dari PostgreSQL seperti biasa."},
    {"nodes": ["api", "r"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "Hasilnya disimpan ke Redis sebagai JSON, dengan umur 5 detik."},
    {"nodes": ["api", "r"], "edges": ["get2"], "token": {"edge": "get2", "label": "?"}, "text": "Request berikutnya, dalam 5 detik: API bertanya ke Redis lagi."},
    {"nodes": ["r", "api"], "edges": ["hit"], "text": "Ada. Ini HIT: jawaban langsung dari memori, PostgreSQL tidak disentuh."}
  ]
}
```

## Langkah 28: config Redis

```bash
go get github.com/redis/go-redis/v9
```

Di `config.yaml`: tambah 4 baris.

**Lokasi:** bagian `redis:` dan bagian `cache:` · sisipkan setelah baris 14

**Sesudah**

```yaml:add=3-6
  secret: "ganti-dengan-rahasia-jwt-yang-panjang" # di production isi lewat env APP_AUTH_SECRET
  token_ttl: 15m # token berlaku 15 menit
redis:
  addr: "localhost:6379"
cache:
  event_ttl: 5s # pendek, karena jumlah tiket terjual terus berubah
```

## Langkah 28: client Redis di main.go

Di `cmd/api/main.go`: tambah 11 baris, ubah 1 baris.

**Lokasi:** fungsi `main` · baris 48–50

**Sebelum**

```go:del=5
	}

	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
```

**Sesudah**

```go:add=3-13,16
	}

	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Redis.Addr,
		// cache hanya mempercepat: lebih baik cepat menyerah lalu ke database
		DialTimeout: time.Second, ReadTimeout: 200 * time.Millisecond, WriteTimeout: 200 * time.Millisecond,
	})
	defer rdb.Close()
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
	}
	cache := service.NewEventCache(rdb, cfg.Cache)

	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo, cache))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
```

- Batas waktu dibuat pendek (200 ms). Cache hanya mempercepat: kalau Redis lambat, lebih baik cepat menyerah lalu ke database.
- `Ping` saat start: kalau Redis tidak bisa dihubungi sama sekali, server menolak jalan, supaya salah alamat langsung ketahuan.

## Langkah 28: EventCache

```go
// EventCache: salinan detail event di Redis (pola cache-aside).
// Umurnya pendek: setelah EventTTL, Redis menghapusnya sendiri.
type EventCache struct {
	rdb *redis.Client
	cfg config.CacheConfig
}

func NewEventCache(rdb *redis.Client, cfg config.CacheConfig) *EventCache {
	return &EventCache{rdb: rdb, cfg: cfg}
}

// key: awalan nama app + versi bentuk data, contoh "booking:event:v1:7"
func eventKey(id int64) string {
	return fmt.Sprintf("booking:event:v1:%d", id)
}

// Get: ok = false kalau tidak ada di cache (MISS). Redis bermasalah juga dianggap MISS.
func (c *EventCache) Get(ctx context.Context, id int64) (model.Event, bool) {
	var e model.Event
	data, err := c.rdb.Get(ctx, eventKey(id)).Bytes()
	if err != nil {
		if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
			log.Printf("cache get %d: %v", id, err)
		}
		return e, false
	}
	return e, json.Unmarshal(data, &e) == nil
}

func (c *EventCache) Set(ctx context.Context, e model.Event) {
	data, err := json.Marshal(e)
	if err == nil {
		err = c.rdb.Set(ctx, eventKey(e.ID), data, c.cfg.EventTTL).Err()
	}
	if err != nil {
		log.Printf("cache set %d: %v", e.ID, err) // cache gagal tidak membuat request gagal
	}
}
```

- Key memakai awalan nama app dan versi (`booking:event:v1:7`). Kalau bentuk `Event` berubah, ganti ke `v2`, dan salinan lama otomatis tidak terbaca.
- Redis bermasalah = dianggap MISS dan dicatat di log. Request tetap dilayani dari database.

## Langkah 28: memakai cache di service

Di `internal/service/event.go`: tambah 10 baris, ubah 5 baris.

**Lokasi:** struct `EventService` dan fungsi `NewEventService` · baris 13–17

**Sebelum**

```go:del=3,6-7
// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo repository.EventRepository
}

func NewEventService(repo repository.EventRepository) *EventService {
	return &EventService{repo: repo}
}
```

**Sesudah**

```go:add=3-4,7-8
// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo  repository.EventRepository
	cache *EventCache
}

func NewEventService(repo repository.EventRepository, cache *EventCache) *EventService {
	return &EventService{repo: repo, cache: cache}
}
```

**Lokasi:** method `EventService.Get` · baris 24–25

**Sebelum**

```go:del=3-4
}

func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
	return s.repo.Get(ctx, id)
}
```

**Sesudah**

```go:add=3-13
}

// Get: cek Redis dulu (hit = true), kalau tidak ada baru ke database lalu disimpan ke Redis
func (s *EventService) Get(ctx context.Context, id int64) (e model.Event, hit bool, err error) {
	if cached, ok := s.cache.Get(ctx, id); ok {
		return cached, true, nil
	}
	e, err = s.repo.Get(ctx, id)
	if err != nil {
		return e, false, err
	}
	s.cache.Set(ctx, e)
	return e, false, nil
}
```

## Langkah 28: header X-Cache

Di `internal/handler/event.go`: tambah 5 baris, ubah 1 baris.

**Lokasi:** method `EventHandler.get` · baris 42–46

**Sebelum**

```go:del=3
		return
	}
	e, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, e)
}
```

**Sesudah**

```go:add=3,8-12
		return
	}
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
	source := "MISS" // dari database
	if hit {
		source = "HIT" // dari Redis
	}
	c.Header("X-Cache", source)
	c.JSON(http.StatusOK, e)
}
```

Header `X-Cache: HIT` atau `MISS` membuat kita bisa melihat dari mana jawabannya.

## Langkah 28: jalankan dan coba (1/3)

Redis harus jalan dulu. Dengan alamat yang salah, server menolak jalan:

```text
$ APP_REDIS_ADDR=127.0.0.1:16399 go run ./cmd/api
redis: 2026/12/30 10:24:06 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16399: i/o timeout
2026/12/30 10:24:06 redis: dial tcp 127.0.0.1:16399: i/o timeout
exit status 1
```

Dengan Redis yang benar, dua request berturut-turut:

```bash
curl -s -D - localhost:8080/events/1 | grep -E 'X-Cache|"id"'
```

```text
X-Cache: MISS
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":8,"version":3}
X-Cache: HIT
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":8,"version":3}
```

Isi Redis setelah request pertama:

```text
$ redis-cli GET booking:event:v1:1
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":8,"version":3}
$ redis-cli TTL booking:event:v1:1
5
```

`TTL` 5: Redis akan menghapusnya sendiri 5 detik lagi.

## Langkah 28: jalankan dan coba (2/3)

Hitungan baca database yang sama seperti langkah 27:

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 233 |
| setelah 200 kali `GET /events/1` | 234 |

200 request, hanya **1 kali** membaca database. Sisanya HIT dari Redis.

## Langkah 28: jalankan dan coba (3/3)

Bagaimana kalau Redis mati **saat** server berjalan? Kita matikan Redis sebentar:

```text
$ redis-cli PING
Could not connect to Redis at 127.0.0.1:16391: Connection refused
```

```text
X-Cache: MISS
{"id":1,"name":"Konser Senja",...,"sold":8,"version":3}
```

```text
2026/12/30 10:24:35 cache get 1: dial tcp 127.0.0.1:16391: connect: connection refused
2026/12/30 10:24:35 cache set 1: dial tcp 127.0.0.1:16391: connect: connection refused
```

Pembeli tetap mendapat jawaban (dari database), dan masalahnya tercatat di log. Setelah Redis dinyalakan lagi, request berikutnya `MISS` lalu `HIT` seperti biasa, tanpa restart server.

## Langkah 28: tapi masih ada kekurangan

Pukul 10:24:42, salinan baru dibuat (`MISS`, `sold` 8). Detik yang sama, ani memesan kursi 50, lalu admin budi menaikkan harga menjadi 175000:

| Urutan (10:24:42) | Hasil |
| --- | --- |
| `GET /events/1` | `MISS`, `"price":150000,...,"sold":8` |
| ani: `POST /events/1/bookings` `{"seats":[50]}` | 201, booking 9 |
| `GET /events/1` | `HIT`, `"price":150000,...,"sold":8` |
| budi: `PUT /events/1` `"price":175000` | 200 `{...,"price":175000,"quota":100,"sold":9,"version":4}` |
| `GET /events/1` | `HIT`, `"price":150000,...,"sold":8` |

Jawaban `PUT` sendiri sudah menulis `"sold":9` dan harga baru, tapi halaman event masih menampilkan **harga lama dan sold lama**. Baru pukul 10:24:48, setelah umurnya habis:

```text
X-Cache: MISS
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"sold":9,"version":4}
```

Selama 5 detik, pembeli melihat harga yang salah. Memperpendek TTL mengurangi masalahnya, tapi juga mengurangi gunanya cache.

**Sekarang API kita bisa** melayani detail event dari Redis, tanpa membebani database.

## Langkah 29: hapus salinan saat data berubah

Di langkah ini kamu akan menghapus salinan di Redis **setiap kali** event atau jumlah tiket terjualnya berubah.

**Masalah:** setelah booking atau edit harga, halaman event menampilkan data lama sampai TTL habis.

**Kegunaan:** yang mengubah data tahu persis kapan datanya berubah. Jadi setelah berhasil mengubah, ia langsung **membuang** salinan lama (invalidation). Request berikutnya pasti MISS dan membaca data baru. TTL tetap dipasang sebagai jaring pengaman.

| Yang mengubah | Dibuang setelah |
| --- | --- |
| `BookingService.Book` | booking berhasil (`sold` naik) |
| `BookingService.Cancel` | pembatalan berhasil (`sold` turun) |
| `Expirer` | booking dilepas worker (`sold` turun) |
| `EventService.Update` | admin mengedit event |

Yang penting: cache hanya untuk **menampilkan**. Keputusan "masih ada kursi?" tetap diambil database di dalam `UPDATE` bersyarat (langkah 7). Cache yang basi tidak akan pernah membuat tiket terjual melebihi kuota.

## Langkah 29: idenya

```anim
{
  "title": "Booking membuang salinan event",
  "layout": "sequence",
  "nodes": [
    {"id": "u", "label": "ani"},
    {"id": "api", "label": "API"},
    {"id": "db", "label": "database"},
    {"id": "r", "label": "Redis"}
  ],
  "edges": [
    {"from": "u", "to": "api", "id": "book", "label": "pesan kursi 51"},
    {"from": "api", "to": "db", "id": "tx", "label": "sold 9 jadi 10"},
    {"from": "api", "to": "r", "id": "del", "label": "DEL key"},
    {"from": "u", "to": "api", "id": "get", "label": "GET /events/1"},
    {"from": "api", "to": "db", "id": "sel", "label": "MISS: SELECT"},
    {"from": "api", "to": "r", "id": "set", "label": "SET sold 10"}
  ],
  "steps": [
    {"nodes": ["u", "api"], "edges": ["book"], "token": {"edge": "book", "label": "51"}, "text": "Ani memesan kursi 51 di event 1. Salinan event 1 (sold 9) sedang ada di Redis."},
    {"nodes": ["api", "db"], "edges": ["tx"], "token": {"edge": "tx", "label": "tx"}, "text": "Transaksi booking COMMIT: sold di PostgreSQL menjadi 10. Salinan di Redis sekarang basi."},
    {"nodes": ["api", "r"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "Tepat setelah booking berhasil, BookingService memanggil Forget: key booking:event:v1:1 dihapus."},
    {"nodes": ["u", "api"], "edges": ["get"], "text": "Siapa pun yang membuka halaman event berikutnya..."},
    {"nodes": ["api", "db"], "edges": ["sel"], "token": {"edge": "sel", "label": "SQL"}, "text": "...mendapat MISS, karena key sudah tidak ada. Data dibaca dari PostgreSQL: sold 10."},
    {"nodes": ["api", "r"], "edges": ["set"], "text": "Salinan baru (sold 10) disimpan. Request sesudahnya HIT dengan angka yang benar."}
  ]
}
```

## Langkah 29: Forget

Di `internal/service/cache.go`: tambah 11 baris, ubah 1 baris.

**Lokasi:** struct `EventCache` · baris 17

**Sebelum**

```go:del=2
// EventCache: salinan detail event di Redis (pola cache-aside).
// Umurnya pendek: setelah EventTTL, Redis menghapusnya sendiri.
type EventCache struct {
	rdb *redis.Client
```

**Sesudah**

```go:add=2
// EventCache: salinan detail event di Redis (pola cache-aside).
// Umurnya pendek, dan dihapus setiap kali jumlah tiket terjual berubah.
type EventCache struct {
	rdb *redis.Client
```

**Lokasi:** method `EventCache.Forget` baru · sisipkan setelah baris 53

**Sesudah**

```go:add=3-13
	}
}

// Forget menghapus salinan event; dipanggil setiap kali sold atau isi event berubah
func (c *EventCache) Forget(ctx context.Context, ids ...int64) {
	keys := make([]string, len(ids))
	for i, id := range ids {
		keys[i] = eventKey(id)
	}
	if err := c.rdb.Del(ctx, keys...).Err(); err != nil {
		log.Printf("cache forget %v: %v", ids, err)
	}
}
```

`DEL` dengan key yang tidak ada tidak error, jadi aman dipanggil kapan saja.

## Langkah 29: siapa yang memanggil Forget (1/3)

Di `internal/service/event.go`: tambah 3 baris, ubah 2 baris.

**Lokasi:** method `EventService.Update` · baris 46–47

**Sebelum**

```go:del=3-4
func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	err := s.repo.Update(ctx, &e)
	return e, err
}
```

**Sesudah**

```go:add=3-7
func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	if err := s.repo.Update(ctx, &e); err != nil {
		return e, err
	}
	s.cache.Forget(ctx, id) // isi event berubah: salinan lama dibuang
	return e, nil
}
```

## Langkah 29: siapa yang memanggil Forget (2/3)

Di `internal/service/booking.go`: tambah 7 baris, ubah 3 baris.

**Lokasi:** method `BookingService.Book` · baris 26–27

**Sebelum**

```go:del=3-4
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	err := s.bookings.Book(ctx, &b, in.Seats)
	return b, err
}
```

**Sesudah**

```go:add=3-7
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
		return model.Booking{}, err
	}
	s.cache.Forget(ctx, eventID) // sold berubah
	return b, nil
}
```

**Lokasi:** method `BookingService.Cancel` · baris 51

**Sebelum**

```go:del=3
		return model.Booking{}, err
	}
	return s.bookings.Cancel(ctx, id)
}
```

**Sesudah**

```go:add=3-7
		return model.Booking{}, err
	}
	b, err := s.bookings.Cancel(ctx, id)
	if err == nil {
		s.cache.Forget(ctx, b.EventID) // sold berubah
	}
	return b, err
}
```

`Forget` dipanggil **setelah** perubahan berhasil, tidak sebelumnya. Kalau dibuang sebelum COMMIT, request lain bisa sempat membaca data lama dan menyimpannya lagi ke Redis.

## Langkah 29: siapa yang memanggil Forget (3/3)

Worker juga: `ExpireDue` sekarang mengembalikan booking yang dilepas, dan `Expirer` membuang salinan event-nya:

Di `internal/worker/expirer.go`: tambah 5 baris, ubah 3 baris.

**Lokasi:** method `Expirer.Run` · baris 32–36

**Sebelum**

```go:del=3,6-7
			return
		case <-ticker.C: // waktunya bekerja
			n, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
			} else if n > 0 {
				log.Printf("expirer: released %d booking(s)", n)
			}
		}
```

**Sesudah**

```go:add=3,6-12
			return
		case <-ticker.C: // waktunya bekerja
			released, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
				continue
			}
			if len(released) > 0 {
				log.Printf("expirer: released %d booking(s)", len(released))
				for _, b := range released {
					x.cache.Forget(ctx, b.EventID) // sold event ini berubah
				}
			}
		}
```

## Langkah 29: jalankan dan coba (1/2)

| Urutan | `X-Cache` | Isi |
| --- | --- | --- |
| `GET /events/1` | MISS | `"price":175000,...,"sold":9` |
| `GET /events/1` | HIT | `"price":175000,...,"sold":9` |
| ani memesan kursi 51 (booking 10, 201) | | |
| `redis-cli EXISTS booking:event:v1:1` | | `0` |
| `GET /events/1` | MISS | `"sold":10` |
| `GET /events/1` | HIT | `"sold":10` |
| budi (admin) mengubah harga kembali ke 150000 (200) | | |
| `GET /events/1` | MISS | `"price":150000,...,"sold":10,"version":5` |
| ani membatalkan booking 10 (200) | | |
| `GET /events/1` | MISS | `"sold":9` |

`EXISTS` 0: key sudah dihapus tepat setelah booking. Setiap perubahan langsung terlihat, tanpa menunggu 5 detik.

## Langkah 29: jalankan dan coba (2/2)

Cache tetap bekerja untuk data yang tidak berubah:

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 251 |
| setelah 200 kali `GET /events/1` | 252 |

Tetap **1 kali** membaca database untuk 200 request.

## Langkah 29: tapi masih ada kekurangan

Event "Festival Kopi" (id 4) punya 200 kursi, belum ada yang terjual. Ani menulis skrip kecil yang mengirim 100 request booking, satu kursi per request, 10 sekaligus:

```bash
time (seq 1 100 | xargs -P 10 -I{} curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
  -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[{}]}' | sort | uniq -c)
```

```text
    100 201
real	0m0.550s
```

```text
{"id":4,"name":"Festival Kopi",...,"quota":200,"sold":100,"version":1}
```

Dalam **0,55 detik**, satu orang menahan **setengah** kursi konser. Semua booking sah (ia login, kursinya kosong), tapi pembeli lain tidak punya kesempatan. Inilah cara kerja calo dengan bot.

**Sekarang API kita bisa** melayani detail event dari Redis, dan halaman event selalu menampilkan angka terbaru.

## Langkah 30: rate limit per user

Di langkah ini kamu akan membatasi berapa kali satu user boleh memesan per menit.

**Masalah:** satu user dengan skrip bisa menahan ratusan kursi dalam hitungan detik.

**Kegunaan:** **rate limit**: paling banyak 10 request booking per menit per user. Kelebihannya dijawab **429 Too Many Requests**. Hitungannya disimpan di Redis (library `redis_rate`), jadi tetap benar walaupun API berjalan di beberapa server. Dasar-dasarnya sama dengan API Toko Online langkah 28 dan 34 ([Rate Limit: Middleware](#rate-limit--middleware)). Di sini limitnya **per user**, karena route booking sudah wajib login.

```anim
{
  "title": "Jatah 10 booking per menit, per user",
  "layout": "sequence",
  "nodes": [
    {"id": "ani", "label": "bot ani"},
    {"id": "mw", "label": "limit"},
    {"id": "r", "label": "Redis"},
    {"id": "budi", "label": "budi"}
  ],
  "edges": [
    {"from": "ani", "to": "mw", "id": "a10", "label": "request 1-10"},
    {"from": "mw", "to": "r", "id": "cnt", "label": "user:3 dihitung"},
    {"from": "mw", "to": "ani", "id": "ok", "label": "10 x 201", "dashed": true},
    {"from": "ani", "to": "mw", "id": "a90", "label": "request 11-100"},
    {"from": "mw", "to": "ani", "id": "no", "label": "90 x 429", "dashed": true},
    {"from": "budi", "to": "mw", "id": "b1", "label": "1 request"},
    {"from": "mw", "to": "budi", "id": "bok", "label": "201, sisa 9", "dashed": true}
  ],
  "steps": [
    {"nodes": ["ani", "mw"], "edges": ["a10"], "token": {"edge": "a10", "label": "10"}, "text": "Bot ani mengirim request booking. Middleware limit berjalan setelah RequireLogin, jadi tahu ini user 3."},
    {"nodes": ["mw", "r"], "edges": ["cnt"], "text": "Setiap request dicatat di Redis dengan key rate:booking:book:user:3."},
    {"nodes": ["mw", "ani"], "edges": ["ok"], "text": "Sepuluh request pertama masih dalam jatah: diteruskan ke handler, 201."},
    {"nodes": ["ani", "mw"], "edges": ["a90"], "token": {"edge": "a90", "label": "90"}, "text": "Sisanya datang di menit yang sama."},
    {"nodes": ["mw", "ani"], "edges": ["no"], "text": "Jatah habis: 429, dengan Retry-After. Handler tidak pernah berjalan, kursinya tidak tersentuh."},
    {"nodes": ["budi", "mw"], "edges": ["b1"], "token": {"edge": "b1", "label": "1"}, "text": "Budi memesan di saat yang sama. Key-nya berbeda: rate:booking:book:user:1."},
    {"nodes": ["mw", "budi"], "edges": ["bok"], "text": "Jatah budi masih penuh: 201, sisa 9. Bot ani tidak mengganggu pembeli lain."}
  ]
}
```

## Langkah 30: config

```bash
go get github.com/go-redis/redis_rate/v10
```

Di `config.yaml`: tambah 2 baris.

**Lokasi:** bagian `rate:` · sisipkan setelah baris 18

**Sesudah**

```yaml:add=3-4
cache:
  event_ttl: 5s # pendek, karena jumlah tiket terjual terus berubah
rate:
  book_per_minute: 10 # satu user paling banyak 10 request booking per menit
```

## Langkah 30: middleware rate limit

```go
// RateLimitPerUser: satu user paling banyak perMinute request per menit untuk route ini.
// Dipasang setelah RequireLogin, karena butuh id user. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun API berjalan di beberapa server.
func RateLimitPerUser(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := fmt.Sprintf("booking:%s:user:%d", name, UserID(c)) // redis_rate menambah awalan "rate:"
		res, err := limiter.Allow(c.Request.Context(), key, redis_rate.PerMinute(perMinute))
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis bermasalah: request tetap dilayani
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik lagi boleh mencoba (dibulatkan ke atas)
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests, try again later",
			}})
			return
		}
		c.Next()
	}
}
```

- Key per route dan per user, misalnya `booking:book:user:3`.
- Redis bermasalah: request tetap dilayani (**fail-open**). Rate limit melindungi, tapi tidak boleh membuat seluruh booking mati hanya karena Redis.
- `X-RateLimit-Remaining` memberi tahu sisa jatah, `Retry-After` kapan boleh mencoba lagi.

## Langkah 30: memasang middleware (1/2)

Dipasang setelah `RequireLogin`, karena butuh id user:

Di `internal/handler/booking.go`: tambah 1 baris, ubah 3 baris.

**Lokasi:** method `BookingHandler.Register` · baris 21–23

**Sebelum**

```go:del=3-5
}

// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth)
func (h *BookingHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings", auth, h.listMine)
```

**Sesudah**

```go:add=3-6
}

// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth).
// Memesan juga dibatasi per user (middleware limit).
func (h *BookingHandler) Register(r *gin.Engine, auth, limit gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, limit, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings", auth, h.listMine)
```

## Langkah 30: memasang middleware (2/2)

Di `cmd/api/main.go`: tambah 1 baris, ubah 1 baris.

**Lokasi:** fungsi `main` · baris 74

**Sebelum**

```go:del=3
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
	bookings.Register(r, requireLogin)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

**Sesudah**

```go:add=3-4
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
	bookLimit := middleware.RateLimitPerUser(redis_rate.NewLimiter(rdb), "book", cfg.Rate.BookPerMinute)
	bookings.Register(r, requireLogin, bookLimit)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

## Langkah 30: jalankan dan coba (1/2)

Budi (admin) membuat event "Festival Teh" (id 5, 200 kursi). Skrip ani yang sama:

```text
     10 201
     90 429
real	0m0.207s
```

```text
{"id":5,"name":"Festival Teh",...,"quota":200,"sold":10,"version":1}
```

Ani hanya mendapat 10 kursi. Request berikutnya, dengan `curl -i`:

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 6
X-Ratelimit-Remaining: 0
Date: Wed, 30 Dec 2026 03:25:26 GMT
Content-Length: 80

{"error":{"code":"rate_limited","message":"too many requests, try again later"}}
```

Budi memesan di detik yang sama, dan tidak terpengaruh:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 9
```

Key di Redis (`redis-cli --scan --pattern 'rate:*'`), satu per user. `redis_rate` menambah awalan `rate:` sendiri:

```text
rate:booking:book:user:3
rate:booking:book:user:1
```

## Langkah 30: jalankan dan coba (2/2)

Ani menunggu sesuai `Retry-After` (7 detik), lalu mencoba dua kali:

| Jam | Request | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- | --- |
| 10:25:33 | kursi 152 | 201 | 0 | |
| 10:25:33 | kursi 153 | 429 | 0 | 5 |

10 per menit artinya jatah terisi lagi **satu setiap 6 detik**, bukan 10 sekaligus setiap awal menit. Jadi bot tidak bisa menunggu pergantian menit lalu memborong lagi.

Lalu Redis dimatikan sebentar. Ani memesan kursi 154:

```text
{"id":123,"event_id":5,"user_id":3,"quantity":1,"seats":[154],"status":"pending",...} [201]
```

```text
2026/12/30 10:25:34 rate limit: dial tcp 127.0.0.1:16391: connect: connection refused
```

Fail-open: booking tetap jalan, masalah Redis tercatat di log.

## Langkah 30: tapi masih ada kekurangan

Fitur API kita sudah lengkap. Sekarang bayangkan pukul 2 pagi, database bermasalah, dan pembeli melapor "error". Kita matikan PostgreSQL sebentar, lalu dua pembeli membuka dua halaman (`GET /events/2` dan `GET /events`). Keduanya menerima:

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

Log server:

```text
2026/12/30 10:25:41 /home/jason/golang-development/dari-nol-wip/booking-v2/run/step30/internal/repository/event.go:39 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[0.770ms] [rows:0] SELECT * FROM "events" WHERE "events"."id" = 2 ORDER BY "events"."id" LIMIT 1
2026/12/30 10:25:41 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/30 - 10:25:41 | 500 |   2.25ms |       127.0.0.1 | GET      "/events/2"
2026/12/30 10:25:41 /home/jason/golang-development/dari-nol-wip/booking-v2/run/step30/internal/repository/event.go:33 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[0.390ms] [rows:0] SELECT * FROM "events" ORDER BY id
2026/12/30 10:25:41 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/30 - 10:25:41 | 500 | 484.813µs |       127.0.0.1 | GET      "/events"
```

Masalahnya:

- Response ke pembeli tidak membawa nomor apa pun yang bisa ia laporkan.
- Baris log tidak punya penanda request. Dengan ratusan request per detik, mustahil tahu baris error mana milik pembeli yang mana.
- Tiga jenis log bercampur (GORM, `log.Printf`, Gin), masing-masing dengan bentuk sendiri, susah dicari dengan alat.

**Sekarang API kita bisa** membatasi jumlah booking per user, sehingga bot tidak bisa memborong kursi.

## Langkah 31: request ID dan slog

Di langkah ini kamu akan memberi setiap request sebuah **ID**, dan menulis semua log dalam **satu bentuk** yang membawa ID itu.

**Masalah:** error 500 tidak bisa dilacak ke request mana, dan log bercampur dalam tiga bentuk.

**Kegunaan:** caranya sama dengan [API Toko Online](#dari-nol--slides) langkah 21 sampai 24.

| Bagian | Tugasnya |
| --- | --- |
| `middleware.RequestID` | memberi ID (dari header `X-Request-ID` atau dibuat baru), dan mengirimnya di response |
| `slog` | log bawaan Go: setiap baris berbentuk `key=value`, mudah dicari dengan `grep` atau alat lain |
| `middleware.Logger` + `internal/logging` | satu baris per request, dan logger yang membawa `request_id` dititipkan ke context |

Pembeli yang melihat error cukup melaporkan ID-nya. Kita mencari ID itu di log.

## Langkah 31: request ID

```go
// validID: ID dari client hanya dipakai kalau pendek dan aman ditulis ke log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID memberi setiap request satu ID. ID dari header X-Request-ID dipakai kalau ada
// (misalnya dari load balancer), kalau tidak dibuat baru. ID ikut dikirim di response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 huruf acak
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```

ID dari client hanya dipakai kalau aman ditulis ke log (huruf, angka, `_`, `-`, paling panjang 64). Kalau tidak, dibuat baru dengan `rand.Text()` (Go 1.24 ke atas). Load balancer sering sudah membuat ID sendiri, jadi ID yang sama bisa dilacak dari load balancer sampai ke API.

## Langkah 31: logger di dalam context (1/2)

```go
type ctxKey struct{}

// With menitipkan logger ke context. Semua kode yang menerima ctx ini bisa memakainya.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From mengambil logger dari context. Kalau tidak ada, pakai logger bawaan (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
```

```go
// Logger mencatat satu baris per request. Logger yang sudah membawa request_id dititipkan
// ke context request, jadi log dari service dan repository ikut membawa request_id yang sama.
func Logger(base *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		l := base.With("request_id", c.GetString("requestID"))
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), l))

		c.Next()

		l.Info("request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"status", c.Writer.Status(),
			"latency", time.Since(start),
		)
	}
}
```

## Langkah 31: logger di dalam context (2/2)

`logging.From(ctx)` mengambil logger itu kembali di mana pun ada `ctx`: di service, di worker, di handler webhook. Semua baris log dari satu request membawa `request_id` yang sama. Contohnya di `fail`:

Di `internal/handler/response.go`: ubah 1 baris.

**Lokasi:** fungsi `fail` · baris 80

**Sebelum**

```go:del=3
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
```

**Sesudah**

```go:add=3
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		logging.From(c.Request.Context()).Error("request failed", "error", err) // detail hanya untuk log, client menerima pesan umum
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
```

## Langkah 31: main.go (1/2)

Di `cmd/api/main.go`: tambah 14 baris, ubah 4 baris.

**Lokasi:** fungsi `fatal` baru dan fungsi `main` · baris 29–47

**Sebelum**

```go:del=6,12,16,21
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	defer sqlDB.Close()
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}
```

**Sesudah**

```go:add=3-8,10-13,16,20-23,26,30,35
)

// fatal: catat error lalu berhenti (dipakai saat start, sebelum server jalan)
func fatal(msg string, err error) {
	slog.Error(msg, "error", err)
	os.Exit(1)
}

func main() {
	// log key=value; juga dipasang sebagai logger bawaan, jadi log.Printf ikut lewat sini
	logger := slog.New(slog.NewTextHandler(os.Stdout, nil))
	slog.SetDefault(logger)

	cfg, err := config.Load("config.yaml")
	if err != nil {
		fatal("config", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
		// log GORM lewat slog juga: hanya query error dan query yang lebih lambat dari 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		fatal("open database", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		fatal("database", err)
	}
	defer sqlDB.Close()
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		fatal("migrate", err)
	}
```

- `slog.SetDefault`: `log.Printf` lama (misalnya di cache) ikut ditulis lewat `slog`, jadi bentuknya sama.
- Log GORM diarahkan ke `slog` juga, hanya query error dan query lebih lambat dari 200 ms.

## Langkah 31: main.go (2/2)

Di `cmd/api/main.go`: tambah 2 baris, ubah 1 baris.

**Lokasi:** fungsi `main` · baris 71

**Sebelum**

```go:del=2
	handler.JSONFieldNames()
	r := gin.Default()
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

**Sesudah**

```go:add=2-4
	handler.JSONFieldNames()
	r := gin.New()
	// urutan penting: RequestID dulu, karena Logger butuh ID-nya
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

`gin.Default()` diganti `gin.New()`: tanpa logger bawaan Gin, karena kita memasang logger sendiri. `gin.Recovery()` tetap dipasang, supaya panic di handler tidak mematikan server.

## Langkah 31: jalankan dan coba (1/2)

```bash
curl -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: A4UIGNOUONU2DFMWAUKSLNHY2F
Date: Wed, 30 Dec 2026 03:28:44 GMT
Content-Length: 118
```

| Header `X-Request-ID` yang dikirim | `X-Request-Id` di response |
| --- | --- |
| tidak ada | `A4UIGNOUONU2DFMWAUKSLNHY2F` (dibuat baru) |
| `dari-load-balancer-42` | `dari-load-balancer-42` (dipakai) |
| `ada spasi; rm -rf` | `EYWEFTU7KPMRGKK27FQ3KYWBFF` (ditolak, dibuat baru) |

## Langkah 31: jalankan dan coba (2/2)

PostgreSQL dimatikan, lalu `GET /events/2`:

```text
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
X-Request-Id: L43J4EROWKOCI5OPXQWG36IYM2

{"error":{"code":"internal","message":"something went wrong"}}
```

Log server, satu bentuk `key=value`:

```text
time=2026-12-30T10:28:44.221+07:00 level=INFO msg=request request_id=A4UIGNOUONU2DFMWAUKSLNHY2F method=GET path=/events/1 status=200 latency=2.809486ms
time=2026-12-30T10:28:44.233+07:00 level=INFO msg=request request_id=dari-load-balancer-42 method=GET path=/events/1 status=200 latency=661.59µs
time=2026-12-30T10:28:44.243+07:00 level=INFO msg=request request_id=EYWEFTU7KPMRGKK27FQ3KYWBFF method=GET path=/events/1 status=200 latency=1.010361ms
time=2026-12-30T10:28:50.358+07:00 level=ERROR msg="SQL executed" trace.duration=1.124ms trace.sql="SELECT * FROM \"events\" WHERE \"events\".\"id\" = 2 ORDER BY \"events\".\"id\" LIMIT 1" trace.rows=0 trace.error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
time=2026-12-30T10:28:50.359+07:00 level=ERROR msg="request failed" request_id=L43J4EROWKOCI5OPXQWG36IYM2 error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
time=2026-12-30T10:28:50.359+07:00 level=INFO msg=request request_id=L43J4EROWKOCI5OPXQWG36IYM2 method=GET path=/events/2 status=500 latency=1.598094ms
```

Pembeli melaporkan `L43J4EROWKOCI5OPXQWG36IYM2`, dan `grep L43J4EROWKOCI5OPXQWG36IYM2` langsung menemukan penyebabnya: database tidak bisa dihubungi. Baris dari GORM (`SQL executed`) belum membawa `request_id`, karena GORM memakai logger-nya sendiri, tapi baris `request failed` tepat di bawahnya membawa.

## Langkah 31: tapi masih ada kekurangan

Route yang tidak ada:

```text
$ curl -i localhost:8080/tidak-ada
HTTP/1.1 404 Not Found
Content-Type: text/plain
X-Request-Id: 6APK64OWNM7KYPCG445RH4A7KW
Content-Length: 18

404 page not found
```

Semua error lain berbentuk JSON `{"error":{...}}`, tapi yang ini **teks biasa**. Aplikasi client yang selalu membaca JSON akan gagal di sini.

Lalu, di mana saja error ditulis ke response?

```text
$ grep -rn 'fail(c\|failBind(c\|writeError(c\|AbortWithStatusJSON' internal --include=*.go | grep -v 'func ' | wc -l
40
```

40 tempat, tersebar di 7 file (`handler/auth.go`, `event.go`, `booking.go`, `payment.go`, `response.go`, `middleware/auth.go`, `ratelimit.go`). Setiap handler harus ingat memanggil `fail(...)` lalu `return`. Satu yang lupa, error-nya hilang tanpa jejak.

**Sekarang API kita bisa** dilacak: setiap request punya ID, dan semua log satu bentuk.

## Langkah 32: error di satu tempat

Di langkah ini kamu akan menjawab semua error di **satu** middleware.

**Masalah:** 40 tempat menulis error sendiri-sendiri, dan route yang tidak ada dijawab teks biasa.

**Kegunaan:** handler cukup menitipkan error dengan `c.Error(err)` lalu `return`. Middleware `ErrorHandler` berjalan **setelah** handler selesai, melihat error yang dititipkan, lalu memilih status dan JSON-nya. Caranya sama dengan [API Toko Online](#dari-nol--slides) langkah 25 dan 26.

| Bagian | Tugasnya |
| --- | --- |
| `internal/apperror` | `AppError`: error yang lahir di sisi HTTP (token salah, header kurang, id bukan angka), lengkap dengan status dan code-nya |
| `middleware.ErrorHandler` | satu-satunya tempat yang mengubah error menjadi response |
| `middleware.NotFound` | route yang tidak ada dijawab JSON juga |

## Langkah 32: ErrorHandler

```go
// known: error dari model, dan jawabannya untuk client. Yang cocok pertama dipakai.
var known = []struct {
	err     error
	status  int
	code    string
	message string
}{
	{model.ErrNotFound, http.StatusNotFound, "not_found", "not found"},
	{model.ErrEmailTaken, http.StatusConflict, "email_taken", "email is already registered"},
	{model.ErrBadLogin, http.StatusUnauthorized, "bad_login", "wrong email or password"},
	{model.ErrConflict, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry"},
	{model.ErrQuotaBelowSold, http.StatusConflict, "quota_below_sold", "quota cannot be lower than tickets sold"},
	{model.ErrSoldOut, http.StatusConflict, "sold_out", "not enough tickets left"},
	{model.ErrSeatTaken, http.StatusConflict, "seat_taken", "seat is already taken"},
	{model.ErrNotPayable, http.StatusConflict, "not_payable", "booking is not pending or its hold has expired"},
	{model.ErrPaymentExists, http.StatusConflict, "payment_exists", "this booking already has a payment in progress or paid"},
	{model.ErrKeyReused, http.StatusUnprocessableEntity, "idempotency_key_reused", "this Idempotency-Key was used for another booking"},
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
}

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler dan middleware lain cukup memanggil c.Error(err) lalu return (atau c.Abort()).
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau response sudah ditulis
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
			return
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
			return
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, body kosong
			writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
			return
		}
		for _, k := range known {
			if errors.Is(last.Err, k.err) {
				writeError(c, k.status, k.code, k.message)
				return
			}
		}
		// 4. error lain: detailnya hanya ke log (request_id ikut otomatis), client menerima pesan umum
		logging.From(c.Request.Context()).Error("request failed", "error", last.Err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}
```

- `known`: tabel error dari `model` dan jawabannya. Dulu isinya tersebar di `switch` panjang di `fail`. Menambah error baru = menambah satu baris.
- Error yang tidak dikenal: detailnya ditulis ke log **bersama request_id**, client hanya menerima pesan umum.

## Langkah 32: handler jadi lebih pendek (1/2)

Di `internal/handler/event.go`: ubah 2 baris.

**Lokasi:** method `EventHandler.list` · baris 31

**Sebelum**

```go:del=3
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		fail(c, err)
		return
	}
```

**Sesudah**

```go:add=3
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		_ = c.Error(err)
		return
	}
```

**Lokasi:** method `EventHandler.get` · baris 44

**Sebelum**

```go:del=3
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
```

**Sesudah**

```go:add=3
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
```

`fail` dan `failBind` di `handler/response.go` dihapus. Yang tersisa hanya `JSONFieldNames`, `badInput`, dan `parseID`.

## Langkah 32: handler jadi lebih pendek (2/2)

Middleware auth juga ikut memakai jalur yang sama:

Di `internal/middleware/auth.go`: ubah 2 baris, hapus 1 baris.

**Lokasi:** fungsi `RequireLogin` · baris 19–21

**Sebelum**

```go:del=3-5
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
```

**Sesudah**

```go:add=3-4
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			_ = c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", "login required: send a valid Bearer token", err))
			c.Abort()
			return
		}
```

## Langkah 32: memasang ErrorHandler

Di `cmd/api/main.go`: tambah 1 baris, ubah 2 baris.

**Lokasi:** fungsi `main` · baris 87–88

**Sebelum**

```go:del=3-4
	handler.JSONFieldNames()
	r := gin.New()
	// urutan penting: RequestID dulu, karena Logger butuh ID-nya
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

**Sesudah**

```go:add=3-5
	handler.JSONFieldNames()
	r := gin.New()
	// urutan penting: RequestID dulu (Logger butuh ID-nya), ErrorHandler sebelum Recovery
	r.Use(middleware.RequestID(), middleware.Logger(logger), middleware.ErrorHandler(), middleware.Recovery())
	r.NoRoute(middleware.NotFound)
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

`ErrorHandler` dipasang **sebelum** `Recovery`: panic yang ditangkap `Recovery` juga dijawab lewat jalur yang sama.

## Langkah 32: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `GET /tidak-ada` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |
| `POST /auth/login` `{"email":"x"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"required"},"message":"input is not valid"}}` |
| `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |
| `POST /events/1/bookings` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `POST /bookings/1/pay` token `x` | 401 | `{"error":{"code":"unauthorized",...}}` |

Sekarang `GET /tidak-ada` juga JSON. Lalu PostgreSQL dimatikan, dan `GET /events`:

```text
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
X-Request-Id: F5GAHDCPDSTVIYXG7V2VEM7IUH

{"error":{"code":"internal","message":"something went wrong"}}
```

```text
time=2026-12-30T10:29:03.389+07:00 level=ERROR msg="request failed" request_id=F5GAHDCPDSTVIYXG7V2VEM7IUH error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
time=2026-12-30T10:29:03.389+07:00 level=INFO msg=request request_id=F5GAHDCPDSTVIYXG7V2VEM7IUH method=GET path=/events status=500 latency=1.481277ms
```

Jawaban dan log yang sama seperti langkah 31, tapi sekarang ditulis dari **satu** tempat.

## Langkah 32: tapi masih ada kekurangan

Lihat `main.go`:

```text
$ wc -l cmd/api/main.go
120 cmd/api/main.go
```

120 baris yang membuat logger, database, Redis, empat repository, lima service, empat handler, worker, router, dan server, **dengan urutan yang harus benar**, lalu menjalankan server dan worker, lalu mematikannya. Semua tugas itu bercampur di satu fungsi `main`, dan setiap fitur baru menambah baris di sini.

**Sekarang API kita bisa** menjawab semua error dengan bentuk yang sama, dari satu tempat.

## Langkah 33: perakitan dan App

Di langkah ini kamu akan memecah `main.go` menjadi bagian-bagian yang tugasnya jelas.

**Masalah:** `main.go` 120 baris mencampur pembuatan koneksi, perakitan komponen, dan menjalankan server.

**Kegunaan:** setiap komponen punya fungsi pembuat (**provider**). Satu fungsi `InitializeApp` memanggil semuanya berurutan. Menjalankan server, worker, dan shutdown dipindah ke tipe `App`. Kita menulis perakitannya **dengan tangan** dulu, supaya terlihat apa yang nanti dikerjakan Wire.

```text
internal/
├── platform/platform.go   logger, database (+ migration), Redis, rate limiter
├── server/router.go       middleware global + semua route
├── server/app.go          http.Server dengan batas waktu, App.Run: server + worker + shutdown
└── di/di.go               InitializeApp: panggil semua provider berurutan
```

## Langkah 33: platform

```go
// NewLogger: key=value saat debug, JSON saat release. Juga dipasang sebagai logger bawaan,
// jadi log.Printf ikut ditulis lewat logger ini.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // mudah diolah program pengumpul log
		gin.SetMode(gin.ReleaseMode)
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB membuka PostgreSQL, mengatur pool, lalu menjalankan migration.
// Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig, logger *slog.Logger) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
		// log GORM lewat slog juga: hanya query error dan query yang lebih lambat dari 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}
```

- `server.mode` (baru di config, `debug` atau `release`): saat `release`, log ditulis sebagai JSON, mudah diolah program pengumpul log.
- Provider yang membuka koneksi mengembalikan fungsi **cleanup** (menutup koneksi).

## Langkah 33: http.Server dan App

```go
// NewHTTPServer: http.Server dengan batas waktu, supaya client yang lambat
// atau nakal tidak bisa menahan koneksi selamanya.
func NewHTTPServer(cfg config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // batas membaca header request
		ReadTimeout:       10 * time.Second, // batas membaca seluruh request
		WriteTimeout:      15 * time.Second, // batas menulis response
		IdleTimeout:       60 * time.Second, // koneksi keep-alive yang menganggur
	}
}

// App: semua yang berjalan terus selama aplikasi hidup: server HTTP dan worker
type App struct {
	HTTP    *http.Server
	Expirer *worker.Expirer
}

func NewApp(srv *http.Server, expirer *worker.Expirer) *App {
	return &App{HTTP: srv, Expirer: expirer}
}
```

- Batas waktu di `http.Server`: client yang lambat atau nakal tidak bisa menahan koneksi selamanya.
- `App` hanya menyimpan dua hal yang berjalan terus selama aplikasi hidup: server HTTP dan worker.

## Langkah 33: App.Run

```go
// Run menjalankan server dan worker sampai ctx batal (Ctrl+C / SIGTERM), lalu berhenti dengan rapi:
// berhenti menerima request baru, tunggu request yang sedang berjalan, tunggu worker selesai.
func (a *App) Run(ctx context.Context) error {
	ctx, stop := context.WithCancel(ctx) // supaya worker juga bisa dihentikan saat server gagal jalan
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { a.Expirer.Run(ctx) }) // worker berhenti sendiri saat ctx batal

	errc := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", a.HTTP.Addr)
		if err := a.HTTP.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			errc <- err // contoh: port sudah dipakai
		}
	}()

	var err error
	select {
	case <-ctx.Done(): // sinyal berhenti
	case err = <-errc: // server gagal jalan
	}
	slog.Info("shutting down")
	stop() // worker ikut berhenti, apa pun penyebabnya
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if serr := a.HTTP.Shutdown(shutdownCtx); serr != nil {
		slog.Error("shutdown", "error", serr)
	}
	wg.Wait() // tunggu worker
	return err
}
```

- `Run` menunggu salah satu dari dua hal: sinyal berhenti, atau server gagal jalan (misalnya port terpakai).
- Setelah itu: `stop()` membatalkan `ctx` milik worker, `Shutdown`, lalu tunggu worker. Tanpa `stop()`, saat port terpakai worker tidak pernah berhenti dan `wg.Wait()` menunggu selamanya.

## Langkah 33: urutan berhenti

```anim
{
  "title": "App.Run: dua cara berhenti, satu urutan",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "main"},
    {"id": "app", "label": "App.Run"},
    {"id": "srv", "label": "server"},
    {"id": "wk", "label": "worker"}
  ],
  "edges": [
    {"from": "app", "to": "srv", "id": "start", "label": "ListenAndServe"},
    {"from": "app", "to": "wk", "id": "go", "label": "wg.Go(Run)"},
    {"from": "main", "to": "app", "id": "sig", "label": "Ctrl+C / gagal"},
    {"from": "app", "to": "wk", "id": "stop", "label": "stop(): ctx batal"},
    {"from": "app", "to": "srv", "id": "shut", "label": "Shutdown"},
    {"from": "wk", "to": "app", "id": "wait", "label": "wg.Wait() lewat", "dashed": true},
    {"from": "app", "to": "main", "id": "ret", "label": "return", "dashed": true}
  ],
  "steps": [
    {"nodes": ["app", "srv"], "edges": ["start"], "text": "Run menyalakan server di goroutine. Kalau gagal (misalnya port terpakai), errornya dikirim lewat channel."},
    {"nodes": ["app", "wk"], "edges": ["go"], "text": "Worker dijalankan dengan wg.Go, memakai ctx milik App."},
    {"nodes": ["main", "app"], "edges": ["sig"], "token": {"edge": "sig", "label": "!"}, "text": "Run menunggu salah satu: sinyal berhenti dari main, atau error dari server."},
    {"nodes": ["app", "wk"], "edges": ["stop"], "token": {"edge": "stop", "label": "ctx"}, "text": "Apa pun penyebabnya, stop() membatalkan ctx. Worker keluar dari loop-nya: log expirer stopped."},
    {"nodes": ["app", "srv"], "edges": ["shut"], "text": "Shutdown: berhenti menerima koneksi baru, request yang sedang jalan diselesaikan."},
    {"nodes": ["wk", "app"], "edges": ["wait"], "text": "wg.Wait() memastikan worker benar-benar selesai, tidak terputus di tengah transaksi."},
    {"nodes": ["app", "main"], "edges": ["ret"], "text": "Run kembali ke main. Baru setelah itu cleanup menutup Redis lalu database."}
  ]
}
```

## Langkah 33: InitializeApp dengan tangan

```go
// InitializeApp merakit seluruh aplikasi dengan tangan: panggil setiap provider berurutan,
// teruskan hasilnya ke provider berikutnya. cleanup menutup koneksi yang sudah dibuka.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	logger := platform.NewLogger(cfg.Server)
	db, closeDB, err := platform.NewDB(cfg.Database, logger)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // database sudah terbuka: tutup dulu sebelum menyerah
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)

	// repository
	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	paymentRepo := repository.NewPaymentGorm(db)
	userRepo := repository.NewUserGorm(db)

	// service
	cache := service.NewEventCache(rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	eventSvc := service.NewEventService(eventRepo, cache)
	bookingSvc := service.NewBookingService(bookingRepo, cache, cfg.Booking)
	paymentSvc := service.NewPaymentService(bookingRepo, eventRepo, paymentRepo)

	// handler, router, server, worker
	r := server.NewRouter(logger, authSvc, limiter, cfg.Rate,
		handler.NewAuthHandler(authSvc),
		handler.NewEventHandler(eventSvc),
		handler.NewBookingHandler(bookingSvc),
		handler.NewPaymentHandler(paymentSvc, cfg.Payment),
	)
	srv := server.NewHTTPServer(cfg.Server, r)
	expirer := worker.NewExpirer(bookingRepo, cache, cfg.Booking)
	app := server.NewApp(srv, expirer)

	cleanup := func() {
		closeRedis() // urutan terbalik dari saat dibuka
		closeDB()
	}
	return app, cleanup, nil
}
```

- Urutannya kita yang menentukan: database sebelum repository, cache sebelum service yang memakainya.
- Kalau Redis gagal dibuka, database yang sudah terbuka ditutup dulu (`closeDB()`), baru menyerah.
- `cleanup` menutup koneksi dengan urutan terbalik dari saat dibuka.

## Langkah 33: main.go yang baru

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		slog.Error("config", "error", err)
		os.Exit(1)
	}
	app, cleanup, err := di.InitializeApp(cfg) // dirakit dengan tangan di internal/di/di.go
	if err != nil {
		slog.Error("init", "error", err)
		os.Exit(1)
	}
	defer cleanup() // tutup koneksi (urutannya diatur di.go)

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	if err := app.Run(ctx); err != nil {
		slog.Error("server", "error", err)
		cleanup()
		os.Exit(1)
	}
	slog.Info("stopped")
}
```

```text
$ wc -l cmd/api/main.go internal/di/di.go internal/server/*.go internal/platform/*.go
  37 cmd/api/main.go
  57 internal/di/di.go
  71 internal/server/app.go
  31 internal/server/router.go
  76 internal/platform/platform.go
 272 total
```

Dari 120 baris di satu file menjadi 37 baris di `main.go`. Totalnya lebih banyak, tapi setiap file punya **satu** tugas.

## Langkah 33: jalankan dan coba (1/2)

Server jalan, satu request, lalu Ctrl+C:

```text
time=2026-12-30T10:29:12.281+07:00 level=INFO msg=listening addr=:18080
time=2026-12-30T10:29:12.323+07:00 level=INFO msg=request request_id=SQAZKD23JC25UYFCBZNPKGVRWT method=GET path=/events/1 status=200 latency=2.167132ms
time=2026-12-30T10:29:12.326+07:00 level=INFO msg="shutting down"
time=2026-12-30T10:29:12.327+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T10:29:12.327+07:00 level=INFO msg=stopped
```

Urutannya sama dengan gambar: berhenti menerima request, worker berhenti, baru program selesai. Dengan `APP_SERVER_MODE=release`, log yang sama dalam JSON:

```text
{"time":"2026-12-30T10:29:14.638235183+07:00","level":"INFO","msg":"listening","addr":":18080"}
{"time":"2026-12-30T10:29:14.684975407+07:00","level":"INFO","msg":"request","request_id":"TJPXW6HSAIKVRFQVG72UV3OJ7R","method":"GET","path":"/events/1","status":200,"latency":468397}
```

Dengan `APP_SERVER_MODE=prod` (salah ketik), server menolak jalan:

```text
2026/12/30 10:29:15 ERROR config error="invalid config:\nserver.mode must be debug or release (got \"prod\")"
exit=1
```

## Langkah 33: jalankan dan coba (2/2)

Server kedua dijalankan saat port 18080 sudah dipakai server pertama:

```text
time=2026-12-30T10:29:17.080+07:00 level=INFO msg=listening addr=:18080
time=2026-12-30T10:29:17.102+07:00 level=INFO msg="shutting down"
time=2026-12-30T10:29:17.102+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T10:29:17.102+07:00 level=ERROR msg=server error="listen tcp :18080: bind: address already in use"
exit=1
```

Server gagal, tapi worker tetap dihentikan dengan rapi (`expirer stopped`), dan program keluar dengan `exit=1`. Ini jalan kedua di gambar urutan berhenti.

## Langkah 33: tapi masih ada kekurangan

`di.go` ditulis dengan tangan, jadi bisa salah. Misalnya saat merapikan, baris pembuat worker tertukar dengan deklarasi kosong:

```text
49:	var expirer *worker.Expirer // lupa dibuat
50:	app := server.NewApp(srv, expirer)
```

```text
$ go build ./... && go vet ./... && echo build ok
build ok
```

Compiler dan `go vet` tidak keberatan. Baru saat dijalankan:

```text
time=2026-12-30T10:30:39.482+07:00 level=INFO msg=listening addr=:18080
panic: runtime error: invalid memory address or nil pointer dereference [recovered, repanicked]
[signal SIGSEGV: segmentation violation code=0x1 addr=0x18 pc=0x158da24]

goroutine 25 [running]:
...
booking/internal/worker.(*Expirer).Run(0x0, {0x19a99a0, 0x36f93742e320})
	.../internal/worker/expirer.go:26 +0x44
booking/internal/server.(*App).Run.func1()
	.../internal/server/app.go:47 +0x25
exit=2
```

`Run(0x0, ...)`: worker-nya `nil`. Program mati sesaat setelah start, dan kesalahan seperti ini hanya ketahuan kalau programnya dijalankan.

**Sekarang API kita bisa** dirakit di satu tempat, dan `App` menjalankan server serta worker lalu menghentikan keduanya dengan rapi.

## Langkah 34: Wire

Di langkah ini kamu akan membiarkan **Wire** menulis `di.go` untuk kita.

**Masalah:** perakitan dengan tangan bisa salah, dan kesalahannya baru ketahuan saat program jalan.

**Kegunaan:** caranya sama dengan [API Toko Online](#dari-nol--slides) langkah 43 sampai 45 (penjelasan lengkap di [Wire: Pengantar](#wire--pengantar)). Kita hanya menulis **daftar** provider. Wire membaca jenis input dan output setiap provider, lalu menulis kode pemanggilannya dengan urutan yang benar. Bahan yang kurang ketahuan saat kode **dibuat**, bukan saat program jalan.

| | `di.go` (langkah 33) | Wire (langkah ini) |
| --- | --- | --- |
| yang kita tulis | setiap pemanggilan, berurutan | daftar provider |
| provider lupa | compile lolos, panic saat jalan | `wire` gagal, kode tidak dibuat |

## Langkah 34: wire.go

```go
// InitializeApp hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Booking", "Payment", "Auth", "Redis", "Cache", "Rate"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		// repository: struct GORM dipakai sebagai interface-nya
		repository.NewEventGorm, wire.Bind(new(repository.EventRepository), new(*repository.EventGorm)),
		repository.NewBookingGorm, wire.Bind(new(repository.BookingRepository), new(*repository.BookingGorm)),
		repository.NewPaymentGorm, wire.Bind(new(repository.PaymentRepository), new(*repository.PaymentGorm)),
		repository.NewUserGorm, wire.Bind(new(repository.UserRepository), new(*repository.UserGorm)),
		service.NewEventCache,
		service.NewEventService,
		service.NewBookingService,
		service.NewPaymentService,
		service.NewAuthService,
		handler.NewEventHandler,
		handler.NewBookingHandler,
		handler.NewPaymentHandler,
		handler.NewAuthHandler,
		worker.NewExpirer,
		server.NewRouter,
		server.NewHTTPServer,
		server.NewApp,
	)
	return nil, nil, nil
}
```

- `wire.FieldsOf`: setiap bagian `Config` menjadi bahan tersendiri, jadi provider cukup meminta bagian yang ia perlukan (`config.BookingConfig`, bukan seluruh `Config`).
- `wire.Bind`: service meminta interface `repository.BookingRepository`, dan Wire memberinya `*repository.BookingGorm`.
- `di.go` dihapus. `main.go` tidak berubah, karena nama fungsinya tetap `InitializeApp`.

## Langkah 34: Wire mencari urutannya sendiri

```anim
{
  "title": "Dari daftar bahan ke urutan panggil",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "NewDB", "sub": "*gorm.DB"},
    {"id": "repo", "label": "NewBookingGorm", "sub": "repository"},
    {"id": "svc", "label": "NewBookingService", "sub": "service"},
    {"id": "h", "label": "NewBookingHandler", "sub": "handler"},
    {"id": "app", "label": "NewApp", "sub": "*server.App"}
  ],
  "edges": [
    {"from": "db", "to": "repo"},
    {"from": "repo", "to": "svc"},
    {"from": "svc", "to": "h"},
    {"from": "h", "to": "app"}
  ],
  "steps": [
    {"nodes": ["app"], "text": "InitializeApp harus mengembalikan *server.App. Wire mencari provider yang membuatnya: NewApp."},
    {"nodes": ["h", "app"], "edges": ["h>app"], "text": "NewApp butuh *http.Server, server butuh router, router butuh handler. Wire terus mundur mencari siapa yang membuat setiap bahan."},
    {"nodes": ["svc", "h"], "edges": ["svc>h"], "text": "NewBookingHandler butuh *service.BookingService, dibuat NewBookingService."},
    {"nodes": ["repo", "svc"], "edges": ["repo>svc"], "text": "NewBookingService butuh interface BookingRepository. wire.Bind bilang: pakai *BookingGorm dari NewBookingGorm."},
    {"nodes": ["db", "repo"], "edges": ["db>repo"], "text": "NewBookingGorm butuh *gorm.DB dari NewDB. Di wire_gen.go urutannya ditulis dari sini ke atas: db dulu, App terakhir."}
  ]
}
```

Kalau satu bahan tidak punya provider, Wire berhenti dengan error `no provider found` (dicoba di slide "tapi masih ada kekurangan").

## Langkah 34: membuat wire_gen.go

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

```text
wire: booking/internal/di: wrote .../internal/di/wire_gen.go
```

`wire_gen.go` berisi pemanggilan semua provider dengan urutan yang benar, termasuk menutup koneksi yang sudah dibuka kalau provider berikutnya gagal. Jalankan ulang perintah ini setiap kali `wire.go` atau provider-nya berubah.

```text
$ wc -l cmd/api/main.go internal/di/wire.go internal/di/wire_gen.go
  37 cmd/api/main.go
  47 internal/di/wire.go
  64 internal/di/wire_gen.go
```

## Langkah 34: jalankan dan coba

Sekarang kesalahan yang sama seperti langkah 33: satu provider lupa ditulis. Kali ini `server.NewHTTPServer` terhapus dari `wire.Build`:

```text
$ go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
wire: .../internal/di/wire.go:19:1: inject InitializeApp: no provider found for *net/http.Server
	needed by *booking/internal/server.App in provider "NewApp" (.../internal/server/app.go:36:6)
wire: booking/internal/di: generate failed
wire: at least one generate failure
exit status 1
```

Wire menolak membuat kode, dan menyebut persis apa yang kurang: `*http.Server`, dibutuhkan oleh `NewApp`. Kesalahan ketahuan **sebelum** program pernah jalan.

Dengan `wire.go` yang benar, server berjalan dan berhenti persis seperti langkah 33:

```text
time=2026-12-30T10:29:35.618+07:00 level=INFO msg=listening addr=:18080
time=2026-12-30T10:29:35.668+07:00 level=INFO msg=request request_id=K5GVHL45UTOMCNUIZN4SGFODVQ method=GET path=/events/1 status=200 latency=2.41788ms
time=2026-12-30T10:29:35.672+07:00 level=INFO msg="shutting down"
time=2026-12-30T10:29:35.672+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T10:29:35.672+07:00 level=INFO msg=stopped
```

## Langkah 34: tapi masih ada kekurangan

Di production, **load balancer** membagi request ke beberapa server. Ia perlu tahu server mana yang sehat. Kita matikan PostgreSQL saat server jalan:

| Request | Status | Response |
| --- | --- | --- |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...}` (dari cache Redis) |
| `GET /events` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /healthz` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |

Prosesnya tetap hidup dan port-nya tetap terbuka, jadi load balancer terus mengirim pembeli ke server ini, dan mereka mendapat 500. Tidak ada cara bagi load balancer untuk bertanya "kamu siap?".

**Sekarang API kita bisa** dirakit otomatis oleh Wire, dan perakitan yang salah ketahuan sebelum program jalan.

## Langkah 35: /healthz dan /readyz

Di langkah ini kamu akan membuat dua endpoint untuk load balancer dan orchestrator (misalnya Kubernetes).

**Masalah:** load balancer tidak bisa tahu server mana yang siap melayani.

**Kegunaan:** dua pertanyaan yang berbeda, dua endpoint:

| Endpoint | Pertanyaan | Kalau gagal |
| --- | --- | --- |
| `/healthz` (liveness) | "apakah prosesnya masih hidup?" | proses di-restart |
| `/readyz` (readiness) | "boleh dikirimi pembeli sekarang?" | tidak dikirimi request dulu, tapi tidak di-restart |

`/healthz` sengaja **tidak** mengecek database. Kalau database mati, me-restart semua server API tidak menolong, malah membuat semuanya restart bersamaan.

## Langkah 35: saat database mati

```anim
{
  "title": "Database mati: hidup, tapi tidak siap",
  "layout": "sequence",
  "nodes": [
    {"id": "orc", "label": "k8s"},
    {"id": "lb", "label": "balancer"},
    {"id": "api", "label": "API"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "orc", "to": "api", "id": "h", "label": "GET /healthz"},
    {"from": "api", "to": "orc", "id": "h200", "label": "200 ok", "dashed": true},
    {"from": "lb", "to": "api", "id": "r", "label": "GET /readyz"},
    {"from": "api", "to": "db", "id": "ping", "label": "ping"},
    {"from": "api", "to": "lb", "id": "r503", "label": "503", "dashed": true}
  ],
  "steps": [
    {"nodes": ["orc", "api"], "edges": ["h"], "token": {"edge": "h", "label": "?"}, "text": "Database dimatikan. Orchestrator (di sini k8s, singkatan Kubernetes) bertanya: apakah proses API masih hidup?"},
    {"nodes": ["api", "orc"], "edges": ["h200"], "text": "/healthz tidak mengecek database, jadi tetap 200. Proses tidak di-restart."},
    {"nodes": ["lb", "api"], "edges": ["r"], "token": {"edge": "r", "label": "?"}, "text": "Load balancer bertanya: boleh dikirimi pembeli?"},
    {"nodes": ["api", "db"], "edges": ["ping"], "text": "/readyz mencoba ping database dengan batas 1 detik. Gagal."},
    {"nodes": ["api", "lb"], "edges": ["r503"], "text": "Jawabannya 503 dengan database down. Pembeli tidak dikirim ke server ini sampai database hidup lagi dan /readyz kembali 200."}
  ]
}
```

Hasil aslinya ada di slide "jalankan dan coba": saat PostgreSQL mati, `/healthz` `200`, `/readyz` `503`.

## Langkah 35: HealthHandler

```go
// HealthHandler menjawab pertanyaan load balancer / orchestrator:
// "apakah proses ini hidup?" (/healthz) dan "boleh dikirimi request?" (/readyz)
type HealthHandler struct {
	db  *gorm.DB
	rdb *redis.Client
}

func NewHealthHandler(db *gorm.DB, rdb *redis.Client) *HealthHandler {
	return &HealthHandler{db: db, rdb: rdb}
}

func (h *HealthHandler) Register(r gin.IRouter) {
	r.GET("/healthz", h.live)
	r.GET("/readyz", h.ready)
}

// live: cukup "proses masih menjawab". Sengaja TIDAK mengecek database:
// kalau database mati, me-restart aplikasi tidak menolong.
func (h *HealthHandler) live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}
```

`live` hanya menjawab `200`, tanpa mengecek apa pun. Pertanyaannya cuma "apakah proses ini masih menjawab?".

## Langkah 35: pengecekan /readyz

```go
// ready: cek ketergantungan dengan batas waktu pendek.
// Database wajib (tanpa itu semua request gagal) -> 503.
// Redis tidak wajib (cache dan rate limit sudah fail-open) -> tetap 200, status "degraded".
func (h *HealthHandler) ready(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), time.Second)
	defer cancel()
	log := logging.From(ctx)

	checks := gin.H{"database": "ok", "redis": "ok"}
	status, code := "ok", http.StatusOK

	sqlDB, err := h.db.DB()
	if err == nil {
		err = sqlDB.PingContext(ctx)
	}
	if err != nil {
		log.Error("readiness: database", "error", err) // detail hanya di log, bukan di response
		checks["database"] = "down"
		status, code = "unavailable", http.StatusServiceUnavailable
	}
	if err := h.rdb.Ping(ctx).Err(); err != nil {
		log.Warn("readiness: redis", "error", err)
		checks["redis"] = "down"
		if code == http.StatusOK {
			status = "degraded"
		}
	}
	c.JSON(code, gin.H{"status": status, "checks": checks})
}
```

- Database **wajib**: tanpa database hampir semua request gagal, jadi `503`.
- Redis **tidak wajib**: cache dan rate limit sudah fail-open (langkah 28 dan 30). Server tetap bisa melayani, hanya lebih lambat, jadi tetap `200` dengan status `degraded`.
- Detail error hanya ditulis ke log. Response hanya `ok` atau `down`, supaya tidak membocorkan alamat database ke publik.
- `context.WithTimeout(..., time.Second)`: pengecekan tidak boleh menggantung lebih dari 1 detik.

## Langkah 35: memasang dengan Wire (1/2)

Di `internal/di/wire.go`: tambah 1 baris.

**Lokasi:** fungsi `InitializeApp` · sisipkan setelah baris 36

**Sesudah**

```go:add=3
		service.NewPaymentService,
		service.NewAuthService,
		handler.NewHealthHandler,
		handler.NewEventHandler,
		handler.NewBookingHandler,
```

## Langkah 35: memasang dengan Wire (2/2)

Di `internal/server/router.go`: tambah 1 baris, ubah 1 baris.

**Lokasi:** fungsi `NewRouter` · baris 17

**Sebelum**

```go:del=3
// NewRouter memasang middleware global lalu route setiap handler
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**Sesudah**

```go:add=3
// NewRouter memasang middleware global lalu route setiap handler
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**Lokasi:** fungsi `NewRouter` · sisipkan setelah baris 25

**Sesudah**

```go:add=3
	requireLogin := middleware.RequireLogin(authSvc)
	bookLimit := middleware.RateLimitPerUser(limiter, "book", rate.BookPerMinute)
	health.Register(r)
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
```

Satu baris di `wire.go`, lalu `wire` dijalankan ulang. Wire sendiri yang tahu `NewHealthHandler` butuh `*gorm.DB` dan `*redis.Client`, dan meneruskannya.

## Langkah 35: jalankan dan coba

| Keadaan | `/healthz` | `/readyz` |
| --- | --- | --- |
| semua hidup | 200 `{"status":"ok"}` | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |
| Redis mati | | 200 `{"checks":{"database":"ok","redis":"down"},"status":"degraded"}` |
| PostgreSQL mati | 200 `{"status":"ok"}` | 503 `{"checks":{"database":"down","redis":"ok"},"status":"unavailable"}` |
| PostgreSQL hidup lagi | | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |

Saat PostgreSQL mati, proses tetap dianggap hidup (tidak di-restart), tapi tidak siap (tidak dikirimi pembeli). Saat Redis mati, `GET /events/1` tetap menjawab `200` dengan `X-Cache: MISS` (dari database). Log-nya:

```text
time=2026-12-30T10:29:47.652+07:00 level=WARN msg="readiness: redis" request_id=RDFFFHVUG3X4NEDANF4GRCSL66 error="dial tcp 127.0.0.1:16391: connect: connection refused"
time=2026-12-30T10:29:49.104+07:00 level=ERROR msg="readiness: database" request_id=K2RE7SUEJA2FVF6JXCD7MSLVY4 error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
```

## Langkah 35: tapi masih ada kekurangan

Semua percobaan di slide ini kita lakukan dengan tangan: menjalankan curl, menghitung `201` dan `409`, membaca database. Kalau suatu hari ada yang "merapikan" `Book` dan tanpa sadar mengembalikan celah race condition dari langkah 5, tidak ada yang memberi tahu:

```text
$ go test ./...
?   	booking/cmd/api	[no test files]
?   	booking/cmd/fakepay	[no test files]
?   	booking/internal/apperror	[no test files]
?   	booking/internal/config	[no test files]
?   	booking/internal/di	[no test files]
?   	booking/internal/handler	[no test files]
?   	booking/internal/logging	[no test files]
?   	booking/internal/middleware	[no test files]
?   	booking/internal/migrations	[no test files]
?   	booking/internal/model	[no test files]
?   	booking/internal/payment	[no test files]
?   	booking/internal/platform	[no test files]
?   	booking/internal/repository	[no test files]
?   	booking/internal/server	[no test files]
?   	booking/internal/service	[no test files]
?   	booking/internal/worker	[no test files]
```

16 package, semuanya `[no test files]`. Kode yang paling berbahaya kalau rusak, yaitu perebutan kursi, tidak dijaga apa pun.

**Sekarang API kita bisa** memberi tahu load balancer kapan ia hidup, kapan ia siap, dan kapan ia berjalan tanpa Redis.
## Langkah 36: test dengan database sungguhan

Di langkah ini kamu akan menulis test yang menjalankan 100 booking bersamaan terhadap PostgreSQL sungguhan, persis seperti percobaan curl di langkah 5 sampai 11.

**Masalah:** perebutan kursi hanya dicek dengan tangan.

**Kegunaan:** race condition, `UNIQUE`, `CHECK`, dan transaksi adalah perilaku **database**. Test dengan repository palsu tidak bisa membuktikannya. Test seperti ini disebut **integration test**: kode kita diuji bersama database sungguhan. Penjelasan dasar testing di Go ada di [Dasar Go: Testing](#dasar-go--testing).

Aturannya:

- Database **khusus test** (`booking_test`), alamatnya dari env `APP_TEST_DATABASE_DSN`. Jangan pernah database development atau production.
- Tanpa env itu, test **dilewati** (`SKIP`), jadi `go test ./...` tetap jalan di laptop siapa pun.
- Setiap test membuat event sendiri, jadi test tidak saling mengganggu dan tidak perlu menghapus data.

## Langkah 36: persiapan test

```go
// testDB membuka database KHUSUS tes (jangan database development/production).
// Tanpa APP_TEST_DATABASE_DSN, tes dilewati (SKIP), jadi `go test ./...` tetap jalan di mana saja.
func testDB(t *testing.T) *gorm.DB {
	t.Helper()
	dsn := os.Getenv("APP_TEST_DATABASE_DSN")
	if dsn == "" {
		t.Skip("APP_TEST_DATABASE_DSN is not set")
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true,
		Logger:         gormlogger.Discard, // error yang sengaja dipancing tidak perlu dicetak
	})
	if err != nil {
		t.Fatal(err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		t.Fatal(err)
	}
	sqlDB.SetMaxOpenConns(20) // seperti database.max_open_conns: 100 goroutine berbagi 20 koneksi
	t.Cleanup(func() { sqlDB.Close() })
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		t.Fatal(err)
	}
	return db
}

// newEvent: setiap tes membuat event sendiri, jadi tes tidak saling mengganggu
func newEvent(t *testing.T, db *gorm.DB, quota int) model.Event {
	t.Helper()
	e := model.Event{Name: t.Name(), StartsAt: time.Now().Add(24 * time.Hour), Price: 50000, Quota: quota}
	if err := NewEventGorm(db).Create(context.Background(), &e); err != nil {
		t.Fatal(err)
	}
	return e
}

func pending(eventID int64) *model.Booking {
	expires := time.Now().Add(10 * time.Minute)
	return &model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
}
```

- `t.Skip`: test ditandai dilewati, bukan gagal.
- `gormlogger.Discard`: error yang memang sengaja dipancing (kursi bentrok) tidak perlu memenuhi layar.
- `SetMaxOpenConns(20)`: tanpa batas ini, 100 goroutine bisa membuka 100 koneksi, padahal PostgreSQL hanya menerima 100 (`max_connections`, beberapa disisihkan untuk superuser). Test jadi kadang gagal dengan `remaining connection slots are reserved` (hasil asli).
- `migrations.Up`: database test selalu punya tabel terbaru.
- `t.Helper()`: kalau gagal, Go menunjuk baris di test yang memanggil, bukan baris di dalam helper.

## Langkah 36: 100 goroutine memperebutkan 10 kursi

```go
// 100 request bersamaan memperebutkan 10 kursi (setiap kursi diincar 10 orang).
// Yang boleh terjadi: tepat 10 berhasil, sisanya ErrSeatTaken atau ErrSoldOut, dan sold = 10.
func TestBookConcurrent(t *testing.T) {
	db := testDB(t)
	repo := NewBookingGorm(db)
	e := newEvent(t, db, 10)

	var wg sync.WaitGroup
	var mu sync.Mutex
	ok, rejected := 0, 0
	for i := range 100 {
		wg.Go(func() {
			err := repo.Book(context.Background(), pending(e.ID), []int{i%10 + 1})
			mu.Lock()
			defer mu.Unlock()
			switch {
			case err == nil:
				ok++
			case errors.Is(err, model.ErrSeatTaken), errors.Is(err, model.ErrSoldOut):
				rejected++
			default:
				t.Errorf("unexpected error: %v", err)
			}
		})
	}
	wg.Wait()

	if ok != 10 || rejected != 90 {
		t.Errorf("ok=%d rejected=%d, want ok=10 rejected=90", ok, rejected)
	}
	var got model.Event
	db.First(&got, e.ID)
	var seats int64
	db.Model(&model.Seat{}).Where("event_id = ?", e.ID).Count(&seats)
	if got.Sold != 10 || seats != 10 {
		t.Errorf("sold=%d seats=%d, want 10 and 10", got.Sold, seats)
	}
}
```

- `wg.Go`: 100 goroutine memanggil `repo.Book` bersamaan. Setiap kursi diincar 10 goroutine.
- `mu` menjaga hitungan `ok` dan `rejected`, karena 100 goroutine menulisnya bersamaan.
- Yang diperiksa: tepat 10 berhasil, 90 ditolak dengan error yang **dikenal**, dan isi database cocok (`sold` = 10, kursi = 10).

`TestBookAllOrNothing` (di file yang sama) memeriksa langkah 11: memesan `[2,3]` saat kursi 2 sudah terisi harus gagal, dan kursi 3 tetap kosong.

## Langkah 36: jalankan dan coba (1/2)

Pertama tanpa env, seperti di laptop orang yang belum menyiapkan database test:

```bash
go test ./internal/repository/ -v -count=1
```

```text
=== RUN   TestBookConcurrent
    booking_test.go:64: APP_TEST_DATABASE_DSN is not set
--- SKIP: TestBookConcurrent (0.00s)
=== RUN   TestBookAllOrNothing
    booking_test.go:102: APP_TEST_DATABASE_DSN is not set
--- SKIP: TestBookAllOrNothing (0.00s)
PASS
ok  	booking/internal/repository	0.004s
```

Kedua test `SKIP`, tapi hasil akhirnya tetap `ok`. `-count=1` mematikan cache hasil test, jadi test benar-benar dijalankan.

## Langkah 36: jalankan dan coba (2/2)

Database `booking_test` dibuat (milik user `booking`), lalu env diisi:

```bash
export APP_TEST_DATABASE_DSN="postgres://booking:booking@127.0.0.1:15434/booking_test?sslmode=disable"
go test ./internal/repository/ -v -count=1
```

```text
=== RUN   TestBookConcurrent
2026/12/30 10:33:18 migrate: OK    up 00001_create_events.sql (21.06ms)
...
2026/12/30 10:33:18 migrate: OK    up 00013_add_user_role.sql (2.94ms)
--- PASS: TestBookConcurrent (0.26s)
=== RUN   TestBookAllOrNothing
--- PASS: TestBookAllOrNothing (0.02s)
PASS
ok  	booking/internal/repository	0.288s
```

Ketiga belas migration jalan di database test, lalu 100 goroutine selesai dalam 0,26 detik. Dengan `-race` (detektor race condition di kode Go) juga lulus:

```text
$ go test -race ./internal/repository/ -count=1
ok  	booking/internal/repository	1.191s
```

## Langkah 36: tanpa SetMaxOpenConns

Di salinan langkah 36, baris `sqlDB.SetMaxOpenConns(20)` dihapus dari test, lalu test dijalankan tiga kali:

```bash
go test ./internal/repository/ -count=1 -run TestBookConcurrent
```

```text
--- FAIL: TestBookConcurrent (0.24s)
    booking_test.go:81: unexpected error: failed to connect to `user=booking database=booking_test`: 127.0.0.1:15434 (127.0.0.1): server error: FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)
    booking_test.go:81: unexpected error: failed to connect to ...: FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)
    booking_test.go:88: ok=10 rejected=88, want ok=10 rejected=90
FAIL
```

| Percobaan | Koneksi ditolak | `rejected` |
| --- | --- | --- |
| 1 | 2 | 88 |
| 2 | 1 | 89 |
| 3 | 2 | 88 |

PostgreSQL di percobaan ini menerima 100 koneksi, 3 di antaranya disisihkan untuk superuser. 100 goroutine tanpa batas pool meminta lebih dari sisa itu. Hasilnya berubah setiap kali dijalankan: test seperti ini disebut **flaky** (kadang lulus, kadang gagal). Dengan batas 20, goroutine lain menunggu giliran koneksi, dan test selalu lulus.

## Langkah 36: test ini benar-benar menjaga

Untuk membuktikannya, di folder `try-race-test` (salinan langkah 36, bukan bagian dari langkah) `UPDATE` bersyarat di `Book` diganti dengan cara langkah 5: baca event, cek di Go, tulis `sold` baru.

Di `internal/repository/booking.go`: tambah 3 baris, ubah 6 baris, hapus 2 baris.

**Lokasi:** method `BookingGorm.Book` · baris 43–51

**Sebelum**

```go:del=3-8,10-11
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. simpan booking
```

**Sesudah**

```go:add=3-6,8-12
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// "disederhanakan": baca, cek di Go, lalu tulis (seperti langkah 5)
		var e model.Event
		if err := tx.First(&e, eventID).Error; err != nil {
			return err
		}
		if e.Sold+n > e.Quota {
			return model.ErrSoldOut
		}
		if err := tx.Model(&e).Update("sold", e.Sold+n).Error; err != nil {
			return err
		}
		// 2. simpan booking
```

```text
--- FAIL: TestBookConcurrent (0.17s)
    booking_test.go:96: sold=3 seats=10, want 10 and 10
FAIL
FAIL	booking/internal/repository	0.192s
```

`UNIQUE` masih menjaga kursi (10 kursi terisi), tapi `sold` hanya 3: tulisan saling menimpa. Test langsung menangkapnya, dengan angka yang menunjukkan apa yang rusak.

## Langkah 36: tapi masih ada kekurangan

Test ini menjaga repository. Bagaimana dengan **aturan bisnis** di service? Di folder `try-pay-bug` (juga salinan langkah 36) pemeriksaan batas waktu di `PaymentService.Pay` dihapus:

Di `internal/service/payment.go`: ubah 1 baris.

**Lokasi:** method `PaymentService.Pay` · baris 42

**Sebelum**

```go:del=3
	}
	// 3. booking harus masih bisa menjadi paid, dan belum lewat batas waktu
	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
```

**Sesudah**

```go:add=3
	}
	// 3. booking harus masih bisa menjadi paid, dan belum lewat batas waktu
	if !model.CanMove(b.Status, model.StatusPaid) {
		return model.Payment{}, false, model.ErrNotPayable
	}
```

Artinya booking yang sudah lewat waktu tetap bisa dibayar. Hasil test, dengan database:

```text
$ go test ./... -count=1
ok  	booking/internal/repository	0.117s
```

**Lulus.** Tidak ada test yang memeriksa aturan "lewat batas waktu tidak boleh dibayar", juga "hanya pemilik yang boleh membayar", "satu key untuk satu booking", atau tanda tangan webhook. Menulis integration test untuk setiap aturan itu lambat dan butuh database.

**Sekarang API kita bisa** dibuktikan aman dari perebutan kursi secara otomatis, setiap kali test dijalankan.

## Langkah 37: test service dengan repository palsu

Di langkah ini kamu akan menguji aturan bisnis **tanpa database**, dengan repository palsu di memori.

**Masalah:** aturan di service dan model tidak dijaga test apa pun.

**Kegunaan:** inilah gunanya service bergantung pada **interface** repository sejak langkah 2. Di test, kita memberinya struct buatan sendiri yang menyimpan data di map. Test seperti ini disebut **unit test**: cepat (milidetik), tidak butuh apa pun selain Go, jadi bisa dijalankan setiap kali menyimpan file.

Tiga file test baru:

| File | Yang diuji |
| --- | --- |
| `internal/model/booking_test.go` | `CanMove`: perpindahan status yang boleh dan tidak |
| `internal/payment/signature_test.go` | `Verify`: tanda tangan benar, secret salah, body diubah, terlalu lama |
| `internal/service/payment_test.go` | `Pay`: pemilik, batas waktu, sudah lunas, key yang sama, key untuk booking lain |

## Langkah 37: dua lapis test

```anim
{
  "title": "Dua lapis test",
  "layout": "flow",
  "nodes": [
    {"id": "unit", "label": "unit test", "sub": "tanpa database"},
    {"id": "svc", "label": "service", "sub": "repository palsu"},
    {"id": "integ", "label": "integration test", "sub": "env DSN"},
    {"id": "repo", "label": "repository", "sub": "query asli"},
    {"id": "db", "label": "database", "sub": "booking_test"}
  ],
  "edges": [
    {"from": "unit", "to": "svc"},
    {"from": "integ", "to": "repo"},
    {"from": "repo", "to": "db"}
  ],
  "steps": [
    {"nodes": ["unit", "svc"], "edges": ["unit>svc"], "text": "Unit test memanggil service dengan repository palsu di memori. Hasilnya keluar dalam beberapa milidetik."},
    {"nodes": ["integ", "repo"], "edges": ["integ>repo"], "text": "Integration test memanggil repository yang asli. Tanpa env APP_TEST_DATABASE_DSN, test ini SKIP."},
    {"nodes": ["repo", "db"], "edges": ["repo>db"], "text": "Repository menjalankan query di database booking_test, jadi UNIQUE, CHECK, dan transaksi ikut diuji."}
  ]
}
```

Unit test menjaga **aturan** (siapa boleh membayar, kapan). Integration test menjaga **perilaku database** (perebutan kursi). Keduanya saling melengkapi.

## Langkah 37: test tabel

```go
// Tabel berisi semua kasus penting; satu baris = satu kasus
func TestCanMove(t *testing.T) {
	tests := []struct {
		from, to string
		want     bool
	}{
		{StatusPending, StatusPaid, true},
		{StatusPending, StatusExpired, true},
		{StatusPending, StatusCancelled, true},
		{StatusPaid, StatusCancelled, false}, // sudah lunas tidak bisa dibatalkan
		{StatusExpired, StatusPaid, false},   // pembayaran terlambat
		{StatusCancelled, StatusPending, false},
	}
	for _, tt := range tests {
		if got := CanMove(tt.from, tt.to); got != tt.want {
			t.Errorf("CanMove(%q, %q) = %v, want %v", tt.from, tt.to, got, tt.want)
		}
	}
}
```

Satu baris di tabel = satu kasus. Menambah kasus cukup menambah satu baris. Pola ini disebut **table-driven test**, dan paling umum di Go.

## Langkah 37: subtest

```go
func TestVerify(t *testing.T) {
	const secret = "rahasia-untuk-tes-saja-panjang-sekali"
	now := time.Unix(1_800_000_000, 0)
	ts := strconv.FormatInt(now.Unix(), 10)
	body := []byte(`{"payment_id":1,"status":"succeeded"}`)
	good := Sign(secret, ts, body)

	tests := []struct {
		name      string
		secret    string
		timestamp string
		signature string
		body      []byte
		wantErr   bool
	}{
		{"valid", secret, ts, good, body, false},
		{"wrong secret", "rahasia-lain", ts, good, body, true},
		{"body changed", secret, ts, good, []byte(`{"payment_id":2,"status":"succeeded"}`), true},
		{"too old", secret, strconv.FormatInt(now.Add(-6*time.Minute).Unix(), 10), good, body, true},
		{"not a number", secret, "kemarin", good, body, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := Verify(tt.secret, tt.timestamp, tt.signature, tt.body, now, 5*time.Minute)
			if tt.wantErr && !errors.Is(err, model.ErrBadSignature) {
				t.Errorf("err = %v, want ErrBadSignature", err)
			}
			if !tt.wantErr && err != nil {
				t.Errorf("err = %v, want nil", err)
			}
		})
	}
}
```

`t.Run(tt.name, ...)` membuat **subtest**: setiap kasus punya nama sendiri di output, dan bisa dijalankan sendirian.

## Langkah 37: menjalankan satu subtest

Saat satu kasus gagal, cukup jalankan kasus itu saja. Nama test dan nama subtest dipisah `/`:

```bash
go test ./internal/payment/ -run TestVerify/too_old -v -count=1
```

```text
=== RUN   TestVerify
=== RUN   TestVerify/too_old
--- PASS: TestVerify (0.00s)
    --- PASS: TestVerify/too_old (0.00s)
PASS
ok  	booking/internal/payment	0.002s
```

Hanya `too_old` yang jalan. Empat kasus lain (`valid`, `wrong_secret`, `body_changed`, `not_a_number`) dilewati.

## Langkah 37: repository palsu

```go
// Repository palsu di memori: tes service jadi cepat dan tidak butuh database.
// Interface-nya di-embed, jadi kita cukup menulis method yang dipakai Pay;
// method lain yang tidak ditulis akan panic kalau terpanggil (tanda tesnya salah).
type fakeBookings struct {
	repository.BookingRepository
	rows map[int64]model.Booking
}

func (f *fakeBookings) Get(_ context.Context, id int64) (model.Booking, error) {
	b, ok := f.rows[id]
	if !ok {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

type fakeEvents struct {
	repository.EventRepository
}

func (f *fakeEvents) Get(_ context.Context, id int64) (model.Event, error) {
	return model.Event{ID: id, Price: 150000}, nil
}

type fakePayments struct {
	repository.PaymentRepository
	byKey map[string]model.Payment
}

func (f *fakePayments) FindByKey(_ context.Context, key string) (model.Payment, bool, error) {
	p, ok := f.byKey[key]
	return p, ok, nil
}

func (f *fakePayments) CreateWithKey(_ context.Context, key string, p *model.Payment) (bool, error) {
	p.ID = int64(len(f.byKey) + 1)
	f.byKey[key] = *p
	return false, nil
}
```

Trik **embedding interface**: `fakeBookings` berisi `repository.BookingRepository` (bernilai nil), jadi otomatis memenuhi interface itu. Kita cukup menulis method yang benar-benar dipakai `Pay`. Kalau service memanggil method lain, test langsung panic, tanda test-nya perlu diperbarui.

## Langkah 37: test Pay

```go
func TestPay(t *testing.T) {
	ani, budi := int64(1), int64(2)
	later, earlier := time.Now().Add(5*time.Minute), time.Now().Add(-time.Minute)
	bookings := &fakeBookings{rows: map[int64]model.Booking{
		10: {ID: 10, EventID: 1, UserID: &ani, Quantity: 2, Status: model.StatusPending, ExpiresAt: &later},
		11: {ID: 11, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPending, ExpiresAt: &earlier},
		12: {ID: 12, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPaid, ExpiresAt: &later},
	}}
	svc := NewPaymentService(bookings, &fakeEvents{}, &fakePayments{byKey: map[string]model.Payment{}})
	ctx := context.Background()

	// urutan baris penting: baris "same key again" memakai key dari baris pertama
	tests := []struct {
		name         string
		user         int64
		key          string
		booking      int64
		wantErr      error
		wantReplayed bool
	}{
		{"owner pays", ani, "key-1", 10, nil, false},
		{"same key again", ani, "key-1", 10, nil, true},
		{"same key, other booking", ani, "key-1", 12, model.ErrKeyReused, false},
		{"not the owner", budi, "key-2", 10, model.ErrNotFound, false},
		{"hold expired", ani, "key-3", 11, model.ErrNotPayable, false},
		{"already paid", ani, "key-4", 12, model.ErrNotPayable, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			p, replayed, err := svc.Pay(ctx, tt.user, tt.key, tt.booking)
			if !errors.Is(err, tt.wantErr) {
				t.Fatalf("err = %v, want %v", err, tt.wantErr)
			}
			if replayed != tt.wantReplayed {
				t.Errorf("replayed = %v, want %v", replayed, tt.wantReplayed)
			}
			if err == nil && p.Amount != 300000 { // 2 kursi x 150000
				t.Errorf("amount = %d, want 300000", p.Amount)
			}
		})
	}
}
```

Booking 10 masih bisa dibayar, booking 11 sudah lewat waktu, booking 12 sudah lunas. Baris "same key again" memakai key dari baris pertama, jadi urutan baris di tabel ini penting (tertulis di komentar).

## Langkah 37: jalankan dan coba (1/3)

Tanpa database sama sekali (env `APP_TEST_DATABASE_DSN` kosong):

```bash
go test ./... -count=1
```

```text
ok  	booking/internal/model	0.003s
ok  	booking/internal/payment	0.003s
ok  	booking/internal/repository	0.018s
ok  	booking/internal/service	0.003s
```

Baris `[no test files]` tidak ditampilkan. Bandingkan dengan akhir langkah 35: tadinya 16 package tanpa test, sekarang 4 package punya test. `repository` lulus karena test database-nya `SKIP`.

## Langkah 37: jalankan dan coba (2/3)

```bash
go test ./internal/service/ ./internal/model/ ./internal/payment/ -v -count=1 -run 'TestPay|TestCanMove|TestVerify'
```

```text
=== RUN   TestPay
...
--- PASS: TestPay (0.00s)
    --- PASS: TestPay/owner_pays (0.00s)
    --- PASS: TestPay/same_key_again (0.00s)
    --- PASS: TestPay/same_key,_other_booking (0.00s)
    --- PASS: TestPay/not_the_owner (0.00s)
    --- PASS: TestPay/hold_expired (0.00s)
    --- PASS: TestPay/already_paid (0.00s)
PASS
ok  	booking/internal/service	0.004s
=== RUN   TestCanMove
--- PASS: TestCanMove (0.00s)
...
--- PASS: TestVerify (0.00s)
    --- PASS: TestVerify/valid (0.00s)
    --- PASS: TestVerify/wrong_secret (0.00s)
    --- PASS: TestVerify/body_changed (0.00s)
    --- PASS: TestVerify/too_old (0.00s)
    --- PASS: TestVerify/not_a_number (0.00s)
PASS
ok  	booking/internal/payment	0.002s
```

Setiap baris tabel muncul dengan namanya sendiri. Spasi di nama kasus diganti `_` oleh Go.

## Langkah 37: jalankan dan coba (3/3)

Perubahan yang sama seperti `try-pay-bug` (pemeriksaan batas waktu dihapus), sekarang di salinan langkah 37:

```text
$ go test ./... -count=1
ok  	booking/internal/model	0.003s
ok  	booking/internal/payment	0.004s
ok  	booking/internal/repository	0.007s
--- FAIL: TestPay (0.00s)
    --- FAIL: TestPay/hold_expired (0.00s)
        payment_test.go:84: err = <nil>, want booking cannot be paid
FAIL
FAIL	booking/internal/service	0.007s
FAIL
```

Di langkah 36 bug ini lolos. Sekarang tertangkap dalam 7 milidetik, dan nama kasusnya (`hold_expired`) langsung menjelaskan aturan mana yang rusak. Semua test bersama database dan `-race` juga lulus:

```text
$ go test -race ./... -count=1
ok  	booking/internal/model	1.014s
ok  	booking/internal/payment	1.012s
ok  	booking/internal/repository	1.161s
ok  	booking/internal/service	1.017s
```

**Sekarang API kita bisa** dijaga dua lapis test: integration test untuk perilaku database, unit test untuk aturan bisnis.
## Penutup: struktur akhir

```text
booking/
├── config.yaml
├── cmd/
│   ├── api/main.go             baca config, minta Wire merakit, jalankan App sampai Ctrl+C
│   └── fakepay/main.go         payment gateway tiruan: mengirim webhook bertanda tangan
└── internal/
    ├── config/config.go        Viper: config.yaml + env APP_..., lalu Validate
    ├── migrations/             file SQL goose (00001 sampai 00013), ikut masuk ke program
    ├── model/                  Event, Booking, Payment, User, CanMove, sentinel error (+ test)
    ├── apperror/apperror.go    AppError: error yang membawa status dan kode
    ├── logging/logging.go      logger di dalam context (With dan From)
    ├── payment/signature.go    Sign dan Verify: HMAC + timestamp (+ test)
    ├── repository/             query GORM: UPDATE bersyarat, FOR UPDATE, SKIP LOCKED (+ test dengan database)
    ├── service/                aturan booking, bayar, auth, cache Redis (+ test dengan repository palsu)
    ├── handler/                route dan handler, cukup c.Error(err) saat gagal
    ├── middleware/             request ID, logger, error, auth + role, rate limit
    ├── worker/expirer.go       melepas kursi yang tidak dibayar
    ├── platform/platform.go    membuka database (+ migration), Redis, limiter, logger
    ├── server/                 router Gin, http.Server, App (server + worker + shutdown)
    └── di/                     wire.go + wire_gen.go
```

Ada 57 file di langkah 37: 13 migration, 4 file test, dan sisanya kode Go.

## Penutup: kenapa folder `internal/`

Semua package kita ada di bawah `internal/`. Go punya aturan khusus untuk nama folder ini: package di dalamnya **hanya boleh di-import dari module yang sama**.

Kami coba dari module lain bernama `luar`, yang meng-import `booking/internal/model` dari kode langkah 37:

```bash
go build .
```

```text
package luar
	main.go:6:2: use of internal package booking/internal/model not allowed
```

**Compiler** (program yang mengubah kode Go menjadi program jadi) menolaknya: `use of internal package ... not allowed`. Jadi isi `internal/` boleh kita ubah kapan saja tanpa takut merusak program orang lain. Yang memakainya hanya kode di module `booking` sendiri.

## Penutup: arah dependency

**Dependency** di sini artinya "package yang dipakai". Siapa meng-import siapa, dari `go list` pada kode langkah 37 (hanya package milik project). Tanda `→` artinya "meng-import":

```text
cmd/api      → config, di
cmd/fakepay  → payment
di           → config, platform, repository, service, handler, server, worker
server       → config, handler, middleware, service, worker
handler      → service, middleware, model, payment, apperror, config, logging
middleware   → service, model, apperror, logging
worker       → service, repository, config
service      → repository, model, config, logging
platform     → config, migrations
payment      → model
repository   → model
model, apperror, config, logging, migrations → tidak ada
```

Arahnya selalu **ke bawah**: `cmd/api → di → server → handler → service → repository → model`. Lapisan bawah tidak pernah meng-import lapisan atas. Karena itu setiap lapisan bisa dites atau diganti sendiri, seperti repository palsu di test langkah 37.

## Penutup: kalau arahnya dilanggar

Untuk percobaan, di salinan kode langkah 37 kami tambahkan `import _ "booking/internal/service"` ke `repository/user.go`. Repository jadi meng-import service, padahal service sudah meng-import repository:

```bash
go build ./...
```

```text
package booking/cmd/api
	imports booking/internal/di from main.go
	imports booking/internal/handler from wire_gen.go
	imports booking/internal/middleware from booking.go
	imports booking/internal/service from auth.go
	imports booking/internal/repository from auth.go
	imports booking/internal/service from user.go: import cycle not allowed
```

Baca dari atas: `service` meng-import `repository`, lalu `repository` meng-import `service` lagi. Ini disebut **import cycle** (import yang berputar). Go **tidak mengizinkan import yang berputar**. Kalau repository butuh sesuatu dari service, itu tanda kodenya ada di lapisan yang salah. Pindahkan ke `model` (misalnya sentinel error seperti `ErrSeatTaken`), yang boleh dipakai semua lapisan.

## Penutup: apa ditaruh di mana

| Folder | Tugasnya | Tidak boleh |
| --- | --- | --- |
| `handler` | baca dan validasi input, panggil service, kirim JSON, `c.Error(err)` saat gagal | query database, menulis JSON error sendiri |
| `service` | aturan bisnis (pemilik, batas waktu, status), cache | memakai `gin.Context` atau apa pun soal HTTP |
| `repository` | simpan dan ambil data; aturan uang dan kursi dijaga di query (`UPDATE` bersyarat, `FOR UPDATE`) | tahu soal HTTP |
| `model` | struct data, input, `CanMove`, sentinel error | meng-import package project lain |
| `payment` | membuat dan memeriksa tanda tangan webhook | tahu soal HTTP atau database |
| `apperror` | tipe `AppError` | meng-import package project lain |
| `logging` | menitipkan dan mengambil logger lewat context | meng-import package project lain |
| `migrations` | file SQL yang mengubah tabel, urut dari nomor terkecil | kode Go selain `embed` |
| `middleware` | kode untuk banyak route: request ID, log, error, auth, rate limit | aturan bisnis satu fitur |
| `worker` | pekerjaan di belakang layar (melepas kursi) | menerima request HTTP |
| `platform` | membuka koneksi: database (lalu migration), Redis, limiter, logger | route atau aturan bisnis |
| `server` | router, `http.Server`, `App` yang menjalankan dan mematikan semuanya | logika handler |
| `di` | merakit semuanya (Wire) | logika apa pun selain merakit |
| `config` | membaca `config.yaml` dan env, lalu memeriksa nilainya | meng-import package project lain |

## Penutup: di mana setiap urusan tinggal

| Urusan | Di mana | Langkah |
| --- | --- | --- |
| Tiket tidak terjual melebihi kuota | `UPDATE ... WHERE sold + n <= quota` di `repository/booking.go` + `CHECK` di migration 00004 | 7, 9 |
| Satu kursi satu pembeli | `UNIQUE (event_id, seat_no)` di migration 00005 | 10 |
| Semua kursi atau tidak sama sekali | satu transaksi + satu `INSERT` banyak baris | 11 |
| Tidak deadlock | urutan kunci yang sama: baris event dulu, baru kursi | 11, 15 |
| Edit event tidak saling menimpa | kolom `version` | 8 |
| Kursi tidak ditahan selamanya | `pending` + `expires_at`, `worker/expirer.go` | 12, 13 |
| Berhenti tanpa memutus pekerjaan | graceful shutdown server dan worker | 14, 33 |
| Beberapa server, satu pekerjaan | `FOR UPDATE SKIP LOCKED` | 15 |
| Klik dua kali bayar sekali | tabel `idempotency_keys` | 17 |
| Webhook tidak bisa dipalsukan | `payment/signature.go` (HMAC, lalu timestamp) | 19, 20 |
| Status tidak rusak | `CanMove` / `CanMovePayment` + `FOR UPDATE` + `CHECK` | 21, 22 |
| Satu pembayaran aktif | partial unique index, migration 00010 | 23 |
| Siapa boleh apa | `middleware/auth.go` (login, role), service (pemilik) | 25, 26, 27 |
| Cepat dan tahan bot | `service/cache.go`, `middleware/ratelimit.go` | 28, 29, 30 |
| Bisa dilacak | `RequestID`, `Logger`, `ErrorHandler` | 31, 32 |
| Dirakit dan dijalankan | `server/app.go`, `di/wire.go`, `/healthz`, `/readyz` | 33, 34, 35 |
| Dijaga otomatis | `*_test.go` | 36, 37 |

Pola besarnya: **aturan yang menyangkut uang dan kursi selalu dijaga database** (`UPDATE` bersyarat, `UNIQUE`, `CHECK`, kunci baris). Kode Go membuat pesan error yang ramah, tapi tidak pernah menjadi satu-satunya penjaga.

## Penutup: latihan menambah fitur daftar tunggu

Bagaimana struktur ini dipakai saat menambah fitur? Contoh: **daftar tunggu**. Kalau tiket sudah habis, pembeli bisa mendaftar dengan `POST /events/:id/waitlist` dan mendapat nomor urut.

Aturannya:

- Harus login.
- Hanya boleh kalau tiket **sudah habis**. Kalau masih ada, jawabannya `409 tickets_left` (pesan saja tiketnya).
- Satu user hanya sekali per event: `409 already_waiting`.

Ini **latihan tambahan**, bukan bagian dari langkah 37. Kodenya ada di `examples/booking-dari-nol/extra-waitlist`: salinan langkah 37 ditambah fitur ini. Urutannya dari bawah ke atas, sama seperti arah dependency:

| No | File | Yang dilakukan |
| --- | --- | --- |
| 1 | `migrations/00014_create_waitlist.sql` (baru) | tabel `waitlist`, satu user sekali per event |
| 2 | `model/waitlist.go` (baru) | struct `WaitlistEntry`, sentinel `ErrAlreadyWaiting` dan `ErrTicketsLeft` |
| 3 | `repository/waitlist.go` (baru) | `INSERT` bersyarat, lalu hitung nomor urut |
| 4 | `service/waitlist.go` (baru) | user yang login masuk daftar tunggu |
| 5 | `handler/waitlist.go` (baru) | route, `c.Error` |
| 6 | `server/router.go` | daftarkan route dengan middleware login |
| 7 | `middleware/errors.go` | dua baris baru di tabel `known` |
| 8 | `di/wire.go` | tambah tiga provider, lalu jalankan `wire` |

## Penutup: daftar tunggu, tabel

```sql
-- +goose Up
-- daftar tunggu event yang tiketnya habis; satu user hanya sekali per event
CREATE TABLE waitlist (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT NOT NULL REFERENCES events (id),
    user_id    BIGINT NOT NULL REFERENCES users (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (event_id, user_id)
);

-- +goose Down
DROP TABLE waitlist;
```

`UNIQUE (event_id, user_id)` membuat PostgreSQL menolak user yang sama dua kali, sama seperti `UNIQUE` kursi di langkah 10.

## Penutup: daftar tunggu, model

```go
package model

import (
	"errors"
	"time"
)

// WaitlistEntry: satu user di daftar tunggu satu event
type WaitlistEntry struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	UserID    int64     `json:"user_id"`
	Position  int64     `json:"position" gorm:"-"` // urutan di daftar tunggu, dihitung saat dibaca
	CreatedAt time.Time `json:"created_at"`
}

// TableName: nama tabel dari migration 00014 (GORM menebak "waitlist_entries")
func (WaitlistEntry) TableName() string { return "waitlist" }

var (
	ErrAlreadyWaiting = errors.New("already on the waiting list")
	ErrTicketsLeft    = errors.New("event still has tickets left")
)
```

- `gorm:"-"`: `Position` tidak ada di tabel. Nilainya dihitung saat dibaca.
- `TableName`: tanpa method ini, GORM mencari tabel bernama `waitlist_entries`.

## Penutup: daftar tunggu, repository

```go
// Join: masuk daftar tunggu, hanya kalau tiket event sudah habis
func (r *WaitlistGorm) Join(ctx context.Context, w *model.WaitlistEntry) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT bersyarat: syarat "tiket habis" dicek database di perintah yang sama,
		// seperti UPDATE bersyarat di Book (langkah 7)
		res := tx.Exec(`INSERT INTO waitlist (event_id, user_id)
			SELECT id, ? FROM events WHERE id = ? AND sold >= quota`, w.UserID, w.EventID)
		if errors.Is(res.Error, gorm.ErrDuplicatedKey) { // UNIQUE (event_id, user_id)
			return model.ErrAlreadyWaiting
		}
		if res.Error != nil {
			return res.Error
		}
		// 2. tidak ada baris masuk: event tidak ada, atau tiketnya masih ada
		if res.RowsAffected == 0 {
			var n int64
			if err := tx.Model(&model.Event{}).Where("id = ?", w.EventID).Count(&n).Error; err != nil {
				return err
			}
			if n == 0 {
				return model.ErrNotFound
			}
			return model.ErrTicketsLeft
		}
		if err := tx.Where("event_id = ? AND user_id = ?", w.EventID, w.UserID).First(w).Error; err != nil {
			return err
		}
		// 3. urutan = berapa orang yang masuk lebih dulu, ditambah dirinya sendiri
		return tx.Model(&model.WaitlistEntry{}).
			Where("event_id = ? AND id <= ?", w.EventID, w.ID).
			Count(&w.Position).Error
	})
}
```

Sama seperti `UPDATE` bersyarat di langkah 7: syarat `sold >= quota` diperiksa database **di perintah yang sama** dengan `INSERT`. Tidak ada jeda antara "cek tiket habis" dan "masuk daftar". Kalau tidak ada baris yang masuk (`RowsAffected == 0`), baru dicari tahu kenapa: event tidak ada (404) atau tiketnya masih ada (409).

## Penutup: daftar tunggu, tiga kemungkinan

```anim
{
  "title": "POST /events/:id/waitlist",
  "layout": "graph",
  "nodes": [
    {"id": "ins", "label": "INSERT bersyarat", "sub": "sold >= quota"},
    {"id": "dup", "label": "409", "sub": "already_waiting", "kind": "end"},
    {"id": "zero", "label": "0 baris masuk", "kind": "decision"},
    {"id": "nf", "label": "404", "sub": "not_found", "kind": "end"},
    {"id": "left", "label": "409", "sub": "tickets_left", "kind": "end"},
    {"id": "ok", "label": "201", "sub": "position", "kind": "end"}
  ],
  "edges": [
    {"from": "ins", "to": "dup", "label": "23505"},
    {"from": "ins", "to": "zero", "label": "0 baris"},
    {"from": "zero", "to": "nf", "label": "event tidak ada"},
    {"from": "zero", "to": "left", "label": "tiket masih ada"},
    {"from": "ins", "to": "ok", "label": "1 baris"}
  ],
  "steps": [
    {"nodes": ["ins"], "text": "Satu perintah INSERT ... SELECT. Barisnya hanya masuk kalau event ada dan sold >= quota."},
    {"nodes": ["ins", "ok"], "edges": ["ins>ok"], "text": "Satu baris masuk: nomor urut dihitung, jawabannya 201."},
    {"nodes": ["ins", "dup"], "edges": ["ins>dup"], "text": "User yang sama mendaftar lagi: UNIQUE menolak dengan kode 23505, repository mengubahnya menjadi ErrAlreadyWaiting."},
    {"nodes": ["ins", "zero"], "edges": ["ins>zero"], "text": "Tidak ada baris yang masuk. Repository mencari tahu sebabnya."},
    {"nodes": ["zero", "nf", "left"], "edges": ["zero>nf", "zero>left"], "text": "Event tidak ada: 404. Event ada tapi tiketnya belum habis: 409 tickets_left."}
  ]
}
```

## Penutup: daftar tunggu, service

```go
// WaitlistService: aturan daftar tunggu
type WaitlistService struct {
	waitlist repository.WaitlistRepository
}

func NewWaitlistService(waitlist repository.WaitlistRepository) *WaitlistService {
	return &WaitlistService{waitlist: waitlist}
}

// Join: userID masuk daftar tunggu eventID. Hasilnya membawa urutannya (Position).
func (s *WaitlistService) Join(ctx context.Context, userID, eventID int64) (model.WaitlistEntry, error) {
	w := model.WaitlistEntry{EventID: eventID, UserID: userID}
	if err := s.waitlist.Join(ctx, &w); err != nil {
		return model.WaitlistEntry{}, err
	}
	return w, nil
}
```

Service-nya tipis: aturan "tiket habis" dan "sekali per event" sudah dijaga database.

## Penutup: daftar tunggu, handler

```go
// Register: masuk daftar tunggu harus login (middleware auth)
func (h *WaitlistHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/waitlist", auth, h.join)
}

func (h *WaitlistHandler) join(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	w, err := h.svc.Join(c.Request.Context(), middleware.UserID(c), eventID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, w)
}
```

Bentuknya sama dengan `BookingHandler`: baca id, panggil service dengan `middleware.UserID(c)`, kirim JSON. Saat gagal cukup `c.Error(err)` lalu `return`.

## Penutup: daftar tunggu, router

Route didaftarkan di router, dengan middleware login yang sama:

Di `internal/server/router.go`: tambah 1 baris, ubah 1 baris.

**Lokasi:** fungsi `NewRouter` · baris 17

**Sebelum**

```go:del=3
// NewRouter memasang middleware global lalu route setiap handler
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**Sesudah**

```go:add=3
// NewRouter memasang middleware global lalu route setiap handler
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler, waitlist *handler.WaitlistHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**Lokasi:** fungsi `NewRouter` · sisipkan setelah baris 30

**Sesudah**

```go:add=3
	bookings.Register(r, requireLogin, bookLimit)
	payments.Register(r, requireLogin)
	waitlist.Register(r, requireLogin)
	return r
}
```

## Penutup: daftar tunggu, tabel error

Dua sentinel baru ditambahkan ke tabel `known` di `ErrorHandler`, supaya dijawab `409` dengan kode sendiri:

Di `internal/middleware/errors.go`: tambah 2 baris.

**Lokasi:** `var known` · sisipkan setelah baris 33

**Sesudah**

```go:add=3-4
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
	{model.ErrAlreadyWaiting, http.StatusConflict, "already_waiting", "you are already on the waiting list"},
	{model.ErrTicketsLeft, http.StatusConflict, "tickets_left", "tickets are still available, book instead"},
}
```

Kalau lupa, kedua error itu jatuh ke baris terakhir `ErrorHandler`: `500 internal`, seperti yang terjadi pada error yang tidak dikenal di langkah 32.

## Penutup: daftar tunggu, Wire

Di `internal/di/wire.go`: tambah 3 baris.

**Lokasi:** fungsi `InitializeApp` · sisipkan setelah baris 31

**Sesudah**

```go:add=3
		repository.NewPaymentGorm, wire.Bind(new(repository.PaymentRepository), new(*repository.PaymentGorm)),
		repository.NewUserGorm, wire.Bind(new(repository.UserRepository), new(*repository.UserGorm)),
		repository.NewWaitlistGorm, wire.Bind(new(repository.WaitlistRepository), new(*repository.WaitlistGorm)),
		service.NewEventCache,
		service.NewEventService,
```

**Lokasi:** fungsi `InitializeApp` · sisipkan setelah baris 36

**Sesudah**

```go:add=3
		service.NewPaymentService,
		service.NewAuthService,
		service.NewWaitlistService,
		handler.NewHealthHandler,
		handler.NewEventHandler,
```

**Lokasi:** fungsi `InitializeApp` · sisipkan setelah baris 41

**Sesudah**

```go:add=3
		handler.NewPaymentHandler,
		handler.NewAuthHandler,
		handler.NewWaitlistHandler,
		worker.NewExpirer,
		server.NewRouter,
```

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

```text
wire: booking/internal/di: wrote .../internal/di/wire_gen.go
```

Wire menemukan sendiri urutannya. Di `wire_gen.go` yang baru ada tiga baris tambahan, lalu `waitlistHandler` diberikan ke `server.NewRouter`:

```go
	waitlistGorm := repository.NewWaitlistGorm(db)
	waitlistService := service.NewWaitlistService(waitlistGorm)
	waitlistHandler := handler.NewWaitlistHandler(waitlistService)
	engine := server.NewRouter(logger, authService, limiter, rateConfig, healthHandler, authHandler, eventHandler, bookingHandler, paymentHandler, waitlistHandler)
```

## Penutup: daftar tunggu, jalankan dan coba (1/2)

Tabelnya dibuat file migration baru. Tidak ada perintah tambahan: saat server start, goose menjalankan file yang belum pernah jalan:

```text
time=2026-12-30T10:38:43.664+07:00 level=INFO msg="migrate: OK    up 00014_create_waitlist.sql (17.59ms)"
```

Admin (budi, `$ADM`) membuat event dengan 2 tiket. `$ANI` adalah token ani:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/6/waitlist \
  -H "Authorization: Bearer $ANI"
```

```text
{"error":{"code":"tickets_left","message":"tickets are still available, book instead"}} [409]
```

Tiketnya masih ada, jadi ani ditolak. Lalu budi memesan kursi 1 dan 2 (booking 124). Sekarang tiketnya habis.

## Penutup: daftar tunggu, jalankan dan coba (2/2)

| Percobaan | Status | Response |
| --- | --- | --- |
| tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `$ANI` | 201 | `{"id":1,"event_id":6,"user_id":3,"position":1,"created_at":"2026-12-30T10:38:44.020132+07:00"}` |
| `$ADM` | 201 | `{"id":2,"event_id":6,"user_id":1,"position":2,"created_at":"2026-12-30T10:38:44.03217+07:00"}` |
| `$ANI` lagi | 409 | `{"error":{"code":"already_waiting","message":"you are already on the waiting list"}}` |
| event 999 | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| event `abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |

Yang membuktikan strukturnya bekerja: tanpa mengubah `RequireLogin`, `RequestID`, atau `Logger`, fitur baru langsung mendapat login (401), bentuk error yang sama (400, 404, 409), dan log dengan `request_id`:

```text
time=2026-12-30T10:38:44.023+07:00 level=INFO msg=request request_id=ETRUDRJWLPDV7YYKXI23RI4TVW method=POST path=/events/6/waitlist status=201 latency=4.062527ms
```

## Penutup: daftar tunggu, satu jebakan

Versi pertama repository kami memakai `tx.Raw("INSERT ... RETURNING id, created_at").Scan(w)`. Hasilnya (hasil asli):

```text
{"id":1,"event_id":0,"user_id":0,"position":0,"created_at":"2026-12-30T10:38:13.300545+07:00"} [201]
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

- `Scan` mengisi ulang struct dari hasil query. Kolom yang tidak dikembalikan (`event_id`, `user_id`) menjadi 0.
- Error duplikat dari `Raw(...).Scan` **tidak** diterjemahkan menjadi `gorm.ErrDuplicatedKey`, jadi `errors.Is` gagal dan user yang mendaftar dua kali mendapat `500`.

Dengan `tx.Exec` lalu `RowsAffected` (pola yang sama dengan langkah 7), keduanya beres. Pelajarannya: setiap jalur error dicoba sungguhan, jangan hanya jalur yang berhasil.

## Penutup: dari langkah 1 ke langkah 37

| Percobaan | Awalnya | Langkah 37 |
| --- | --- | --- |
| 100 request bersamaan, kuota 10 | langkah 5: 100 berhasil, `sold` = 2 | 10 berhasil, 90 `409` |
| 50 orang, kursi yang sama | (belum ada kursi) | 1 berhasil, 49 `409 seat_taken` |
| kursi tidak dibayar | langkah 12: ditahan selamanya | dilepas worker setelah 10 menit |
| klik bayar dua kali | langkah 16: dua pembayaran | satu pembayaran, `Idempotent-Replayed: true` |
| webhook palsu | langkah 18: booking jadi `paid` | `401 bad_signature` |
| webhook lama dikirim ulang | langkah 19: diterima | `401 bad_signature` (timestamp terlalu lama) |
| uang masuk setelah expired | langkah 20: booking `paid` tanpa kursi | `refund_needed`, kursi orang lain aman |
| siapa pun mengubah harga event | langkah 26: bisa, tanpa token | hanya admin, lainnya `401` atau `403` |
| bot 100 request | langkah 29: 100 kursi dalam 0,55 detik | 10 kursi, sisanya `429` |
| database mati | langkah 30: `500` tanpa jejak | `500` dengan `X-Request-Id`, `/readyz` `503` |
| `main.go` | langkah 32: 120 baris dirakit tangan | 37 baris, perakitan oleh Wire |
| test | tidak ada | 4 package, termasuk 100 goroutine terhadap PostgreSQL |

## Penutup: langkah berikutnya

API ini sudah layak dipakai sungguhan. Kalau ingin melanjutkan sebagai latihan:

| Ide | Gunanya |
| --- | --- |
| Daftar tunggu yang dipanggil otomatis | saat booking `expired` atau `cancelled`, worker memberi tahu orang nomor 1 di `waitlist` |
| Integrasi payment gateway sungguhan (mode sandbox) | ganti `cmd/fakepay` dengan webhook dari Midtrans atau Xendit |
| Worker pengembalian dana | proses pembayaran `refund_needed` secara otomatis, dengan pola `SKIP LOCKED` dari langkah 14 |
| Email tiket setelah `paid` (pola **outbox**) | catat "kirim email" di tabel dalam transaksi yang sama, lalu worker yang mengirimnya; email tidak hilang walaupun server mati |
| Refresh token + logout | seperti [API Toko Online](#dari-nol--slides) |
| Kategori kursi (VIP, reguler) dengan harga berbeda | tabel `seat_classes`, total dihitung per kursi |
| Metrics dan tracing (Prometheus, OpenTelemetry) | melihat berapa booking per detik dan query mana yang lambat |
| `/readyz` menjawab 503 saat shutdown dimulai | load balancer berhenti mengirim request sebelum server berhenti |

## Project jadi

Kode langkah 37 juga bisa dibaca **file demi file**, lengkap dengan penjelasan setiap file, popup untuk setiap nama di kode, dan diagram alurnya. Buka **[Project Jadi](#booking-project--readme-md)** di menu, di bawah "API Booking Tiket".

Di sana juga ada `docs/curl.md`: semua endpoint dengan contoh request dan response asli dari kode langkah 37.
